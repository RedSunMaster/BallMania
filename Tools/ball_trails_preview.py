"""Draws the boost trails without the editor, from the very HLSL in Tools/ball_trails.py, and their menu tiles:

    python Tools/ball_trails_preview.py check            compile each as real HLSL with the Windows SDK (dxc and fxc), with instruction counts
    python Tools/ball_trails_preview.py sheets [Name..]  Saved/Customise2/sheets/trails_*.png
    python Tools/ball_trails_preview.py motion|cover     seven frames 50 ms apart; area covered against today's streaks, and game size
    python Tools/ball_trails_preview.py icons            Imports/UI/Trails/T_Trail_<Name>.png, 256 x 256, transparent. Reframe first: the longer trails
                                                         of 25 December 2026 run out of the tile, so the tiles in use are the ones drawn before

The HLSL is turned into GLSL by a few word swaps and run in headless Chrome over a small made-up scene (floor, ball, hat) that hands
it a true depth. The tone curve here is a plain sRGB one, so Unreal's colours come out a little softer.
"""
import base64, glob, io, json, math, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
src = open(ROOT + '/Tools/ball_trails.py').read()
T = {}; exec(src[:src.index('# ---- the editor half')], T)
fx = open(ROOT + '/Tools/ball_fx.py').read(); W = {}; exec(fx[fx.index('FRAME = """'):fx.index('IMPACT_WPO')], W)
CODE = dict(Wind=W['STREAK'], **{k: v[1] for k, v in T['TRAILS'].items()})
FONT = lambda n: ImageFont.truetype(ROOT + '/Imports/UI/LilitaOne-Regular.ttf', n)

SPEED = 6.667       # metres a second for each 100 of flow (BP_Character.FxStreaks: flow = speed x 0.15)
ARGS = 'float2 UV, float3 Centre, float3 Cam, float Time, float Amount, float3 Flow, float Seed, float3 Trim0, float3 Slow, float SceneZ, float3 Tint, float Run'


def glsl(code):
    code = code.replace('float3 col = 0;', 'float3 col = float3(0,0,0);').replace('return 0;', 'return float4(0,0,0,0);').replace('lerp(Tint, 1.0, 0.7)', 'lerp(Tint, float3(1,1,1), 0.7)') \
        .replace('St::h(i', 'St::h(float(i)').replace('(i + 0.8*h1)', '(float(i) + 0.8*h1)').replace('float(i) *', 'float(i)*')      # today's streaks were written looser
    a = code.index('struct '); z = code.index('\n};', a) if '\n};' in code[a:a + 2500] and code[a:].split('\n')[0].count('}') == 0 else None
    if z is None: z = code.index('};', a); lib, rest = code[a:z], code[z + 2:]
    else: lib, rest = code[a:z], code[z + 3:]
    tag = re.match(r'struct (\w+)', lib).group(1)
    lib = re.sub(r'static (\w+) (\w+)\(', r'\1 %s_\2(' % tag, lib[lib.index('{') + 1:])
    out = lib + '\nvec4 trail(' + ARGS + ') {' + rest + '}\n'
    out = out.replace(tag + '::', tag + '_').replace('[loop]', '').replace('[unroll]', '').replace('ResolvedView.ViewForward', 'uFwd')
    for a, b in (('float2', 'vec2'), ('float3', 'vec3'), ('float4', 'vec4'), ('lerp', 'mix'), ('frac', 'fract'), ('ddx', 'dFdx'), ('ddy', 'dFdy'), ('atan2', 'atan')):
        out = re.sub(r'\b%s\b' % a, b, out)
    return out


SCENE = """#version 300 es
precision highp float; precision highp int;
uniform vec2 uRes; uniform vec3 uCam, uFwd, uRt, uUp, uCentre, uFlow, uSlow, uTrim, uTint, uFloor, uFloor2; uniform float uTan, uTime, uAmount, uMode, uRun, uHalf;
out vec4 frag;
float saturate(float x) { return clamp(x, 0.0, 1.0); }  vec3 saturate(vec3 x) { return clamp(x, 0.0, 1.0); }
%s
vec3 srgb(vec3 c) { c = clamp(c, 0.0, 1.0); return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
void main() {
    vec2 s = (gl_FragCoord.xy/uRes*2.0 - 1.0)*vec2(uRes.x/uRes.y, 1.0)*uTan;
    vec3 rd = normalize(uFwd + uRt*s.x + uUp*s.y), ro = uCam;
    float z = 1e6; vec3 col = vec3(0.35, 0.62, 0.8), key = normalize(vec3(-0.3, 0.45, 0.85)); float solid = 0.0;
    if (rd.z < 0.0 && uMode < 0.5) {
        float t = (uCentre.z - 25.0 - ro.z)/rd.z; vec3 h = ro + rd*t; vec2 g = floor(h.xy/60.0);
        z = t*dot(rd, uFwd); col = mix(uFloor, uFloor2, mod(g.x + g.y, 2.0));
        vec2 sh = h.xy - uCentre.xy + key.xy/key.z*25.0*vec2(1.0); col *= length(sh) < 25.0 ? 0.45 : 1.0;
    }
    vec3 m = ro - uCentre; float b = dot(m, rd), c = dot(m, m) - 625.0, D = b*b - c;
    if (D > 0.0) { float t = -b - sqrt(D); if (t > 0.0 && t*dot(rd, uFwd) < z) { vec3 n = (m + rd*t)/25.0; z = t*dot(rd, uFwd); solid = 1.0;
        col = uTint*(dot(n, key) > 0.1 ? 1.0 : 0.62); if (uMode > 0.5) col = vec3(0.8, 0.8, 0.84)*(dot(n, key) > 0.55 ? 1.0 : dot(n, key) > -0.1 ? 0.72 : 0.45); if (n.x*n.y*n.z > 0.0 && uMode < 0.5) col = uTrim*(dot(n, key) > 0.1 ? 1.0 : 0.62); } }
    if (uMode < 0.5) { vec3 a = uCentre + vec3(0, 0, 52);                                  // a party hat
        vec3 o = ro - a; float k = 0.30, A = rd.x*rd.x + rd.y*rd.y - k*rd.z*rd.z, B = o.x*rd.x + o.y*rd.y - k*o.z*rd.z, C = o.x*o.x + o.y*o.y - k*o.z*o.z, E = B*B - A*C;
        if (E > 0.0) { float t = (-B - sqrt(E)*sign(A))/A; vec3 h = o + rd*t; if (h.z < 0.0 && h.z > -31.0 && t*dot(rd, uFwd) < z) { z = t*dot(rd, uFwd);
            col = (sin(h.z*0.55) > 0.0 ? uTrim : vec3(0.95))*(dot(normalize(h.xy), key.xy) > 0.0 ? 1.0 : 0.7); } } }
    vec3 f = uCam - uCentre; float dist = length(f); f /= dist;
    vec3 r = normalize(cross(vec3(0, 0, 1), f)), up = cross(f, r), at = rd*(dist/-dot(rd, f)) + f*dist;
    vec2 UV = vec2(dot(at, r)/uHalf + 0.5, 0.5 - dot(at, up)/uHalf);
    vec4 T = abs(UV.x - 0.5) > 0.5 || abs(UV.y - 0.5) > 0.5 ? vec4(0) : trail(UV, uCentre, uCam, uTime, uAmount, uFlow, 0.3, uTrim, uSlow, z, uTint, uRun);
    if (uMode > 0.5) { if (solid < 0.5 && length(at) < 27.0) { solid = 1.0; col = vec3(0.024, 0.01, 0.05); } float a = max(solid, T.a); frag = vec4(srgb(mix(col*solid/max(a, 0.001)*1.0, T.rgb, T.a/max(a, 0.001))), a); return; }
    if (uMode < -0.5) { frag = vec4(vec3(T.a), 1); return; }
    frag = vec4(srgb(mix(col, T.rgb, T.a)), 1);
}"""
PAGE = """<pre id=o></pre><script>
const J = %s, out = [];
const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', {preserveDrawingBuffer: true, antialias: false, premultipliedAlpha: false, alpha: true});
const P = {};
function prog(k) {
  if (P[k]) return P[k];
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, `#version 300 es\\nin vec2 a; void main() { gl_Position = vec4(a, 0, 1); }`], [gl.FRAGMENT_SHADER, J.src[k]]]) {
    const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h);
    if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) { const e = gl.getShaderInfoLog(h), m = e.match(/0:(\\d+)/); throw k + ': ' + e + '\\n' + (m ? s.split('\\n')[m[1] - 1] : ''); }
    gl.attachShader(p, h);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw k + ' link ' + gl.getProgramInfoLog(p);
  return P[k] = p;
}
try {
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  for (const j of J.jobs) {
    const p = prog(j.k); gl.useProgram(p); cv.width = j.w; cv.height = j.h; gl.viewport(0, 0, j.w, j.h);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); const l = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    for (const [n, v] of Object.entries(j.u)) { const q = gl.getUniformLocation(p, n); if (Array.isArray(v)) v.length == 2 ? gl.uniform2fv(q, v) : gl.uniform3fv(q, v); else gl.uniform1f(q, v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3); out.push(cv.toDataURL('image/png').slice(22));
  }
  document.getElementById('o').textContent = 'OK ' + out.join(' ');
} catch (e) { document.getElementById('o').textContent = 'ERR ' + e; }
</script>"""


def draw(jobs):
    """Each job: k trail, w h, u uniforms. Back as images."""
    keys = {j['k'] for j in jobs}
    page = PAGE % json.dumps(dict(src={k: SCENE % glsl(CODE[k]) for k in keys}, jobs=jobs)).replace('</', '<\\/')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        open(d + '/p.html', 'w').write(page)
        r = subprocess.run([CHROME, '--headless=new', '--disable-extensions', '--no-first-run', '--user-data-dir=' + d + '/u', '--virtual-time-budget=60000', '--dump-dom',
                            'file:///' + d.replace('\\', '/') + '/p.html'], capture_output=True, text=True, timeout=110).stdout
    t = re.search(r'<pre id="o">(.*?)</pre>', r, re.S).group(1)
    if not t.startswith('OK'): raise SystemExit(t[:3000])
    return [Image.open(io.BytesIO(base64.b64decode(b))).convert('RGBA') for b in t.split()[1:]]


def look(yaw, pitch, dist, cm, w, h, shift=(0, 0), fov=None, dirv=(1, 0, 0), centre=(1234.0, -871.0, 325.0)):
    """A camera looking at the ball; cm = centimetres a pixel at the ball. yaw 0 = right behind it."""
    y, q = math.radians(yaw), math.radians(pitch); C = np.array(centre)
    back = np.array([-math.cos(q)*math.cos(y), -math.cos(q)*math.sin(y), math.sin(q)])
    cam = C + back*dist; fwd = -back; rt = np.cross(np.array([0, 0, 1.0]), fwd); rt /= np.linalg.norm(rt); up = np.cross(fwd, rt)
    aim = -back*dist + rt*shift[0] + up*shift[1]; fwd = aim/np.linalg.norm(aim); rt = np.cross(np.array([0, 0, 1.0]), fwd); rt /= np.linalg.norm(rt); up = np.cross(fwd, rt)
    return dict(uCam=cam.tolist(), uFwd=fwd.tolist(), uRt=rt.tolist(), uUp=up.tolist(), uCentre=C.tolist(), uTan=h/2*cm/dist, uRes=[w, h])


TEAL, PINK, CREAM, NAVY = [0.01, 0.40, 0.42], [0.85, 0.06, 0.30], [1.0, 0.80, 0.52], [0.02, 0.035, 0.16]
YELLOW, LILAC, RED = [1.0, 0.55, 0.02], [0.42, 0.20, 0.80], [0.75, 0.03, 0.03]
LIGHT, DARK = ([0.74, 0.69, 0.60], [0.66, 0.61, 0.53]), ([0.035, 0.04, 0.075], [0.05, 0.055, 0.10])
own = lambda c: (c, [x*0.88 for x in c])


def flow(deg=0.0, n=145.0): a = math.radians(deg); return [n*math.cos(a), n*math.sin(a), 0.0]


def job(k, view, trim, tint, floor, time, amount=1.0, fl=None, slow=None, mode=0.0, w=300, h=210):
    fl = fl or flow(); u = dict(look(w=w, h=h, **view), uTrim=trim, uTint=tint, uFloor=floor[0], uFloor2=floor[1], uTime=time, uAmount=amount, uRun=time*SPEED*math.hypot(*fl)/100, uHalf=400.0 if k == 'Wind' else 680.0, uFlow=fl, uSlow=slow or fl, uMode=mode)
    return dict(k=k, w=w, h=h, u=u)


BEHIND = dict(yaw=0, pitch=26, dist=430, cm=0.7, shift=(0, -16)); QUARTER = dict(yaw=28, pitch=24, dist=430, cm=0.72, shift=(38, -22))
SIDE = dict(yaw=88, pitch=14, dist=520, cm=0.8, shift=(74, 2)); FRONT = dict(yaw=160, pitch=16, dist=520, cm=0.72, shift=(20, 8))


def rows(k):
    t = 20.13
    a = [job(k, BEHIND, PINK, TEAL, LIGHT, t), job(k, BEHIND, YELLOW, NAVY, DARK, t + 0.17), job(k, QUARTER, LILAC, YELLOW, own(LILAC), t + 0.34), job(k, QUARTER, CREAM, RED, LIGHT, t + 0.51),
         job(k, dict(BEHIND, pitch=38, shift=(-22, -22)), PINK, TEAL, LIGHT, t, fl=flow(38), slow=flow(-35))]
    b = [job(k, SIDE, PINK, TEAL, LIGHT, t), job(k, FRONT, YELLOW, NAVY, DARK, t + 0.17), job(k, SIDE, NAVY, YELLOW, DARK, t + 0.34), job(k, SIDE, PINK, TEAL, LIGHT, t + 0.51, amount=0.2),
         job(k, dict(SIDE, pitch=50, shift=(60, -10)), YELLOW, TEAL, own(TEAL), t, fl=flow(-30), slow=flow(45))]
    return a + b


HEADS = ('light floor', 'dark floor', 'floor = trim', 'cream, light', 'on a turn')
HEADS2 = ('side, light', 'from the front', 'navy on dark', 'shrinking away', 'turn, above')


def sheets(names):
    names = names or list(CODE); chunk = 4
    groups = [names[i:i + chunk] for i in range(0, len(names), chunk)] if len(names) != len(CODE) else [['Wind']] + [names[1:][i:i + chunk] for i in range(0, 12, chunk)]
    for g in groups:
        pics = draw([j for k in g for j in rows(k)])
        im = Image.new('RGB', (5*304 + 4, len(g)*(2*214 + 30)), (240, 238, 232)); d = ImageDraw.Draw(im); y = 0
        for k in g:
            d.text((8, y + 4), '%d  %s' % (list(CODE).index(k), dict(Wind=('WIND (today)',), **T['TRAILS'])[k][0]), font=FONT(20), fill=(40, 30, 60)); y += 30
            for r_ in range(2):
                for c in range(5):
                    im.paste(pics.pop(0).convert('RGB'), (4 + c*304, y)); d.text((10 + c*304, y + 4), (HEADS, HEADS2)[r_][c], font=FONT(13), fill=(255, 255, 255), stroke_width=2, stroke_fill=(40, 30, 60))
                y += 214
        tag = '0' if g == ['Wind'] else '%02d_%02d' % (list(CODE).index(g[0]), list(CODE).index(g[-1]))
        im.save(ROOT + '/Saved/Customise2/sheets/trails_%s.png' % tag); print('trails_%s.png' % tag, g)


def cover():
    """Card area each trail covers (square cm at the ball), averaged over 12 moments, against today's streaks; plus one sheet at game size."""
    out = {}
    names = list(CODE)
    for i in range(0, len(names), 5):
        part = names[i:i + 5]
        pics = draw([job(k, v, PINK, TEAL, LIGHT, 20.0 + 0.13*m, mode=-1.0, w=260, h=200) for k in part for v in (dict(BEHIND, cm=1.0), dict(SIDE, cm=1.0)) for m in range(12)])
        for k in part:
            a = [float(np.asarray(p.convert('L'), float).sum()/255) for p in pics[:24]]; pics = pics[24:]; out[k] = (round(sum(a[:12])/12), round(sum(a[12:])/12))
    print('covered cm2 behind, side:'); [print('  %-8s %5d %5d' % (k, *v)) for k, v in out.items()]
    a = [job(k, dict(BEHIND, cm=1.0 if s else 0.55, shift=(0, -10)), t, b, fl, 20.4, w=170, h=130) for s in (0, 1) for t, b, fl in ((PINK, TEAL, LIGHT),) for k in names]
    pics = draw(a); im = Image.new('RGB', (13*174, 2*134), (240, 238, 232))
    for i, p in enumerate(pics): im.paste(p.convert('RGB'), ((i % 13)*174 + 2, (i//13)*134 + 2))
    im.save(ROOT + '/Saved/Customise2/sheets/trails_game_size.png')


def motion():
    """Seven frames 50 ms apart, side on, so the movement itself can be judged."""
    names = list(CODE)[1:]; pics = []
    for i in range(0, 12, 6): pics += draw([job(k, dict(SIDE, cm=1.25, shift=(95, 0)), PINK, TEAL, LIGHT, 31.0 + 0.05*m, w=210, h=100) for k in names[i:i + 6] for m in range(7)])
    im = Image.new('RGB', (7*214, 12*104), (240, 238, 232))
    for i, p in enumerate(pics): im.paste(p.convert('RGB'), ((i % 7)*214 + 2, (i//7)*104 + 2))
    im.save(ROOT + '/Saved/Customise2/sheets/trails_motion.png')


ICON = dict(Wind=(20.0, 1.0), Ribbon=(20.63, 2.2), Rainbow=(20.14, 1.9), Puffs=(20.35, 2.1), Petals=(20.28, 1.5), Ghosts=(20.42, 1.6), Bubbles=(20.0, 1.35), Pixels=(20.0, 1.0))     # moment, how much thicker


def icons():
    """The same shaders on a clear background, curling round a turn and drawn thicker, so they still read at 70 px."""
    was = dict(CODE); pics = []; ks = list(CODE); folder = ROOT + '/Imports/UI/Trails'; os.makedirs(folder, exist_ok=True)
    CODE.update({k: c.replace('float grow = ', 'float grow = %.2f*' % ICON.get(k, (0, 1.45))[1]).replace('cell = 6.0', 'cell = 9.0').replace('(2.6 + 2.2*h2)', '(6.0 + 4.0*h2)') for k, c in was.items()})
    for i in range(0, 13, 7):
        pics += draw([job(k, dict(yaw=0, pitch=64, dist=900, cm=0.285, shift=(-28, -32)), [0.36, 0.12, 0.72], [0.36, 0.12, 0.72], LIGHT,
                          ICON.get(k, (20.0, 0))[0], fl=flow(42, 112) if k == 'Wind' else flow(78, 150), slow=flow(0, 150), mode=1.0, w=512, h=512) for k in ks[i:i + 7]])
    CODE.update(was); sheet = Image.new('RGB', (13*132, 214), (225, 222, 245))
    for i, (k, p) in enumerate(zip(ks, pics)):
        a = np.asarray(p, float); a[..., :3] *= a[..., 3:]/255; q = Image.fromarray(a.round().astype('uint8'), 'RGBA').resize((256, 256), Image.BOX)
        b = np.asarray(q, float); b[..., :3] = np.where(b[..., 3:] > 0, b[..., :3]*255/np.maximum(b[..., 3:], 1), 0).clip(0, 255); q = Image.fromarray(b.astype('uint8'), 'RGBA')
        q.save(folder + '/T_Trail_%s.png' % k)
        for size, x, y in ((128, 2, 2), (70, 31, 138)): s = q.resize((size, size), Image.LANCZOS); sheet.paste(s, (i*132 + x, y), s)
    sheet.save(ROOT + '/Saved/Customise2/sheets/trails_icons.png')


def check():
    from concurrent.futures import ThreadPoolExecutor
    kit = 'C:/Program Files (x86)/Windows Kits/10/bin/'; bin_ = sorted(glob.glob(kit + '10.*/x64'))[-1]

    def one(job_):
        k, code = job_
        text = 'cbuffer B { float3 Centre, Cam, Flow, Trim, Slow, Tint, uFwd; float Time, Amount, Seed, Run; };\nTexture2D<float> Depth;\nstruct RV { float3 ViewForward; };\n' \
               'float4 Body(%s) {\n RV ResolvedView; ResolvedView.ViewForward = uFwd;\n%s}\nfloat4 main(float4 at : SV_Position, float2 UV : TEXCOORD0) : SV_Target { return Body(UV, Centre, Cam, Time, Amount, Flow, Seed, Trim, Slow, Depth[uint2(at.xy)], Tint, Run); }\n' % (ARGS, code)
        f = tempfile.gettempdir() + '/trail_%s.hlsl' % k; open(f, 'w').write(text)
        a = subprocess.run([bin_ + '/dxc.exe', '-T', 'ps_6_6', '-HV', '2021', '-Fc', f + '.txt', f], capture_output=True, text=True)
        b = subprocess.run([bin_ + '/fxc.exe', '/nologo', '/T', 'ps_5_0', '/O3', f], capture_output=True, text=True)
        n = re.search(r'Approximately (\d+)', b.stdout, re.I)
        return '%-8s dxc %s  fxc %s instructions\n%s' % (k, 'ok' if not a.returncode else 'FAILED', n.group(1) if n else 'FAILED', (a.stderr + b.stderr)[:1200])
    with ThreadPoolExecutor(4) as pool: [print(r, end='') for r in pool.map(one, CODE.items())]


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'sheets'
    {'check': check, 'cover': cover, 'motion': motion, 'icons': icons, 'sheets': lambda: sheets(sys.argv[2:])}[what]()
