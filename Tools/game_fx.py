"""Effects the minigames share or own (22 December 2026): explosion, liquid splash, flame, dust devil. Run with no PIE, then
Tools/game_fx_wire.py puts them in the games:

    python Tools/mp_test/run.py Tools/game_fx.py

Effects/Burst/M_ToonBlast    fire blobs that cool into smoke, sparks, a flash and a shockwave on the ground.
Effects/Burst/M_ToonSplash   a thick liquid crown with drops, a jet and ripples. Only for real liquid: sea and milk (Richard, 22 December 2026).
Effects/Burst/M_FireJet      Meltdown: fire coughed up out of the hole.   M_ZombieBite  Zombie Tag: jaws and mist.
Effects/Burst/M_PaperScraps  Rock Paper Stampede: torn paper.   These three also run on BP_Splash: set its Card's material first.
Effects/Burst/M_ToonFlame    a live flame along the component's own Z axis (Length and Width in cm, before its scale).
Effects/Burst/M_ToonTwister  a dust devil that takes its size and spin from the component's transform.
Effects/Burst/BP_Splash      one splash on this machine, never replicated: spawn it, call Go(Tint, Size, Glow), and it ends itself.
All are drawn on one camera-facing card and tested against the scene's depth per pixel, so floors and balls cover them.
Blast and splash custom primitive data: 0 age (seconds), 1 size (cm a unit), 2 seed, 3..5 colour, 6 glow, 7 ground height (cm).
"""
B = '/Game/BallMania/Effects/'
R = B + 'Burst/'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not worlds(), 'stop PIE first'
OT, MP = u.CustomMaterialOutputType, u.MaterialProperty
src = open('G:/Documents/Projects/BallMania/Tools/ball_fx.py', encoding='utf-8').read()
exec(src[src.index('def material('):src.index('def puff(')])          # the same material builder, card settings and node helpers

# a camera-facing card of half width HALF units (a unit is Size cm); rd is this pixel's ray, ro the camera, both in units round Centre
FRAME = """
float S = max(Size, 1.0), Half = %s;
float3 f = Cam - Centre;
float dist = max(length(f), 1.0);
f /= dist;
float3 r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*2.0*Half;
float3 mid = %s;
float3 at = mid + r*p.x + up*p.y;
"""
WPO = "return Centre + at*S - Here;"
RAY = """
float3 ro = (Cam - Centre)/S, rd = normalize(at - ro);
float fw = max(dot(rd, ResolvedView.ViewForward), 0.05), zmax = SceneZ/(fw*S);      // how far this ray runs before the scene
float px = max(length(ddx(p)), length(ddy(p)))/max(length(at - ro), 0.01);           // a pixel's width one unit away
float3 sun = normalize(float3(-0.45, -0.35, 0.82));
"""
HASH = "static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }"
# distance from a ray to a line piece, and how far along the ray that is
SEG = """
static float2 seg(float3 ro, float3 rd, float3 a, float3 b, out float k) {
    float3 ba = b - a, oa = ro - a;
    float bb = dot(ba, ba), bd = dot(ba, rd), bo = dot(ba, oa), od = dot(oa, rd), den = max(bb - bd*bd, 1e-5);
    k = saturate((bo - bd*od)/den);
    float t = max(dot(a + ba*k - ro, rd), 0.0);
    return float2(length(ro + rd*t - a - ba*k), t);
}
"""

BLAST_FRAME = FRAME % ('3.6', 'float3(0, 0, 0.9)')
BLAST = "struct Bl { " + HASH + SEG + " };" + BLAST_FRAME + RAY + """
float t = Age, sd = Seed*37.0;
float3 col = 0; float alpha = 0.0;
// shockwave: only where the scene really is the ground
float hz = (Ground/S - ro.z)/rd.z;
if (rd.z < -0.01 && t < 0.5 && abs(hz - zmax)*abs(rd.z)*S < 18.0) {
    float3 g = ro + rd*hz; float gr = length(g.xy), R = 3.3*(1.0 - exp(-7.0*t)), w = 0.42*pow(saturate(1.0 - t/0.5), 1.5);
    float gp = max(px*hz/abs(rd.z), 0.002), m = smoothstep(gp, -gp, abs(gr - R) - w)*step(0.004, w);
    col = gr > R - w*0.1 ? float3(1.0, 0.93, 0.72) : float3(1.0, 0.66, 0.22); alpha = m*0.9;
}
// blobs: thrown out fast, each cooling from white through yellow, orange and red into smoke that curls up and shrinks away
float best = 1e5; float3 N = 0, C = 0; float heat = 0, cover = 0.0;
[loop] for (int i = 0; i < 22; ++i) {
    float n = i + sd, h1 = Bl::h(n), h2 = Bl::h(n + 71.3), h3 = Bl::h(n + 143.9);
    float z = 0.02 + 0.98*(i + 0.5)/22.0, an = i*2.39996 + sd, q = sqrt(1.0 - z*z);
    float late = i < 7 ? 0.0 : 0.05 + 0.10*h3;                                       // the outer smoke follows the fire
    float a = t - late; if (a <= 0.0) continue;
    float far = (i < 7 ? 0.62 : 0.95 + 0.55*h1)*(1.0 - exp(-8.0*a));
    float3 c = float3(cos(an)*q, sin(an)*q, z*0.95)*far + float3(0, 0, 0.55*a + 0.35*a*a*h2);
    float rad = (0.34 + 0.42*h2*h2 + (i < 7 ? 0.16 : 0.0))*(1.0 - exp(-16.0*a))*(1.0 - smoothstep(0.45 + 0.35*h3, 1.15 + 0.35*h1, t));
    if (rad < 0.01) continue;
    float3 oc = c - ro; float b = dot(oc, rd), d = sqrt(max(dot(oc, oc) - b*b, 0.0));
    float e = max(px*b, 0.002), m = smoothstep(e, -e, d - rad);
    if (m <= 0.0) continue;
    float k = b - sqrt(max(rad*rad - d*d, 0.0));
    if (k < 0.05 || k > zmax) continue;
    cover = max(cover, m);
    if (k < best) { best = k; N = normalize(ro + rd*k - c); C = ro + rd*k; heat = 1.0 - a/(0.24 + 0.34*h1) - 0.18*z; }
}
if (cover > 0.0) {
    float face = dot(N, -rd), wob = sin(C.x*9.0 + sd)*sin(C.y*8.0 + 2.0)*sin(C.z*9.0 - 5.0*t);
    float k = heat + 0.42*face - 0.22 + 0.16*wob;
    float lit = dot(N, sun) + 0.12*wob;
    float3 smoke = lit > 0.45 ? float3(0.40, 0.36, 0.40) : (lit > -0.05 ? float3(0.25, 0.22, 0.27) : float3(0.13, 0.11, 0.16));
    float3 body = k > 0.92 ? float3(1.35, 1.25, 0.85) : k > 0.62 ? float3(1.25, 0.80, 0.10) : k > 0.34 ? float3(1.15, 0.36, 0.02) : k > 0.14 ? float3(0.62, 0.08, 0.02) : smoke;
    if (face < 0.26) body *= 0.62;                                                   // a drawn edge between blobs
    col = lerp(col*step(0.01, alpha) + body*step(alpha, 0.01), body, cover); alpha = max(alpha, cover);
}
// sparks: short bright strokes that arc over and drop
if (t < 0.75) [loop] for (int j = 0; j < 13; ++j) {
    float n = j*3.1 + sd + 300.0, an = (j + 0.7*Bl::h(n))/13.0*6.2832, life = 0.35 + 0.4*Bl::h(n + 5.0);
    if (t > life) continue;
    float3 v = float3(cos(an), sin(an), 0.55 + 1.3*Bl::h(n + 9.0))*(3.4 + 2.6*Bl::h(n + 2.0));
    float t0 = max(t - 0.055, 0.0); float3 g = float3(0, 0, -4.5);
    float k; float2 q = Bl::seg(ro, rd, v*t0*(1.0 - 0.35*t0) + g*t0*t0, v*t*(1.0 - 0.35*t) + g*t*t, k);
    float w = 0.052*k*sqrt(saturate(1.0 - t/life)), e = max(px*q.y, 0.002), m = smoothstep(e, -e, q.x - w)*saturate(w/e);
    if (m <= 0.0 || q.y > zmax || (cover > 0.5 && q.y > best)) continue;
    col = lerp(col, q.x < w*0.5 ? float3(1.4, 1.3, 0.9) : float3(1.3, 0.62, 0.05), m); alpha = max(alpha, m);
}
// the first instant: a drawn star
if (t < 0.10) {
    float2 q = float2(dot(at, r), dot(at, up)); float an = atan2(q.y, q.x), ar = length(q), a = t/0.10;
    float spike = abs(frac(an/6.2832*9.0 + Seed) - 0.5)*2.0, R = lerp(0.62, 2.0, pow(spike, 2.2)*(0.7 + 0.3*Bl::h(floor(an/6.2832*9.0 + Seed + 0.5) + sd)))*(1.0 - 0.75*a*a);
    float e = max(px*length(at - ro), 0.002)*2.0, m = smoothstep(e, -e, ar - R);
    if (dist/S < zmax*fw + 2.4) { col = lerp(col, ar < R*0.72 ? float3(1.5, 1.45, 1.2) : float3(1.3, 0.85, 0.15), m); alpha = max(alpha, m); }
}
return float4(col, alpha);
"""

SPLASH_FRAME = FRAME % ('2.7', 'float3(0, 0, 0.9)')
SPLASH = "struct Sp { " + HASH + """
float t, sd, R, H, J;
static float smin(float a, float b, float k) { float q = max(k - abs(a - b), 0.0)/k; return min(a, b) - q*q*k*0.25; }
static float cap(float3 q, float3 a, float3 b, float ra, float rb) { float3 pa = q - a, ba = b - a; float k = saturate(dot(pa, ba)/max(dot(ba, ba), 1e-5)); return length(pa - ba*k) - lerp(ra, rb, k); }
void init(float t_, float seed) {
    t = t_; sd = floor(seed*97.0);
    R = 0.24 + 0.82*(1.0 - exp(-3.6*t));
    H = 1.05*sin(3.14159*saturate(t/0.78))*(t < 0.78);
    J = 1.45*sin(3.14159*saturate((t - 0.30)/0.80))*(t < 1.10);
}
float map(float3 q) {
    const float NS = 11.0;
    float rr = length(q.xy), s = atan2(q.y, q.x)/6.28318*NS, id = floor(s);
    float d = 9.0;
    if (H > 0.02) {
        // the crown: a wall leaning outward, thin at the top
        float z = clamp(q.z, 0.0, H*0.62), wall = abs(rr - R - 0.34*z) - (0.085 - 0.05*z/max(H, 0.05));
        d = max(wall*0.92, q.z - H*0.62);
    }
    // its fingers and the drops they let go, this sector's and the nearer neighbour's
    float side = frac(s) > 0.5 ? 1.0 : -1.0;
    [unroll] for (int i = 0; i < 2; ++i) {
        float k = id + i*side; k -= NS*floor(k/NS);
        float n = k*1.7 + sd, h1 = h(n), h2 = h(n + 31.7), an = (id + i*side + 0.5 + 0.3*(h1 - 0.5))/NS*6.28318;
        float2 o = float2(cos(an), sin(an));
        if (H > 0.02) {
            float tall = H*(0.75 + 0.65*h2);
            d = smin(d, cap(q, float3(o*(R + 0.10*H), H*0.25), float3(o*(R + 0.40*tall), tall), 0.085, 0.055), 0.16);
            d = smin(d, length(q - float3(o*(R + 0.40*tall), tall)) - 0.075, 0.08);
        }
        float a = t - 0.05 - 0.12*h1;
        if (a > 0.0) {
            float3 c = float3(o*(0.35 + (0.95 + 0.9*h1)*a), 0.2 + (2.3 + 1.9*h2)*a - 3.6*a*a);
            d = smin(d, length(q - c) - (0.05 + 0.055*h1), 0.07);
        }
    }
    // the jet that answers it, with a bead on top
    if (J > 0.02) {
        d = smin(d, cap(q, float3(0, 0, -0.1), float3(0, 0, J), 0.20, 0.07), 0.12);
        d = smin(d, length(q - float3(0, 0, J + 0.06)) - 0.135, 0.10);
    }
    return d;
}
};
""" + SPLASH_FRAME + RAY + """
float t = Age;
Sp s; s.init(t, Seed);
float3 white = lerp(Tint, 1.0, 0.72), shade = Tint*float3(0.62, 0.66, 0.80), ink = Tint*float3(0.34, 0.38, 0.55);
if (Glow > 0.5) { white = float3(1.35, 0.72, 0.08); shade = float3(1.0, 0.20, 0.01); }
float3 col = 0; float alpha = 0.0;
// ripples and foam, lying on the surface
float hz = (0.03 - ro.z)/rd.z;
if (rd.z < -0.01 && hz*fw*S < SceneZ + 26.0) {
    float3 g = ro + rd*hz; float gr = length(g.xy), gp = max(px*hz/abs(rd.z), 0.003), an = atan2(g.y, g.x);
    [unroll] for (int i = 0; i < 3; ++i) {
        float a = t - 0.05 - 0.22*i; if (a <= 0.0) continue;
        float w = 0.085*saturate(1.0 - a/1.15)*(0.75 + 0.35*sin(an*3.0 + i*2.1 + Seed*20.0)), m = smoothstep(gp, -gp, abs(gr - 0.30 - 1.75*(1.0 - exp(-1.6*a))) - w)*saturate(w/gp);
        if (m > alpha) { alpha = m; col = white; }
    }
    float pool = smoothstep(gp, -gp, gr - s.R*1.02 - 0.05*sin(an*7.0 + Seed*9.0))*step(t, 0.95)*step(0.02, max(s.H, s.J));
    if (pool > alpha) { alpha = pool; col = gr > s.R*0.80 ? white : shade; }
}
// the liquid itself, marched inside a sphere round it
float3 oc = ro - float3(0, 0, 0.7); float b = dot(oc, rd), disc = b*b - dot(oc, oc) + 5.3;
if (disc > 0.0) {
    disc = sqrt(disc);
    float k = max(-b - disc, 0.0), end = min(-b + disc, zmax), near = 1.0, kn = k; bool hit = false;
    [loop] for (int i = 0; i < 46; ++i) {
        if (k > end) break;
        float3 q = ro + rd*k; if (q.z < 0.0 && rd.z < 0.0) break;
        float d = s.map(q);
        if (d < 0.6*px*k) { hit = true; break; }
        if (d/(px*k) < near*2.0) { near = min(near, 0.5*d/(px*k)); kn = k; }
        k += d*0.8;
    }
    float cover = hit ? 1.0 : 1.0 - near;
    if (!hit) k = kn;
    if (cover > 0.02) {
        float3 q = ro + rd*k; float2 e = float2(1, -1)*0.012;
        float3 N = normalize(e.xyy*s.map(q + e.xyy) + e.yyx*s.map(q + e.yyx) + e.yxy*s.map(q + e.yxy) + e.xxx*s.map(q + e.xxx));
        float lit = dot(N, sun), face = dot(N, -rd), spec = dot(reflect(rd, N), sun);
        float3 body = spec > 0.86 ? float3(1.15, 1.15, 1.15) : lit > 0.62 ? white : lit > 0.05 ? Tint : shade;
        if (face < 0.30) body = ink;
        if (Glow > 0.5) {
            // hot at the root and on the faces, crusting toward the tips
            float hot = 1.0 - 0.55*q.z + 0.35*face - 0.55*saturate(t - 0.35);
            body = hot > 0.98 ? float3(1.45, 1.10, 0.35) : hot > 0.62 ? float3(1.35, 0.55, 0.03) : hot > 0.30 ? float3(1.0, 0.18, 0.01) : float3(0.30, 0.04, 0.03);
        }
        col = lerp(alpha > 0.01 ? col : body, body, cover); alpha = max(alpha, cover);
    }
}
return float4(Glow > 0.5 && alpha > 0.0 ? max(col, Tint*0.25) : col, alpha);
"""

# ---- one-game bursts: same card, age and seed as the blast and the splash ----
JET_FRAME = FRAME % ('3.9', 'float3(0, 0, 2.7)')
JET = "struct Bl { " + HASH + SEG + " };" + JET_FRAME + RAY + """
float t = Age, sd = Seed*37.0, best = 1e5, heat = 0, cover = 0.0; float3 N = 0, C = 0, col = 0; float alpha = 0.0;
// fire coughed straight up out of the hole: a column that narrows as it climbs, cools and breaks up
[loop] for (int i = 0; i < 20; ++i) {
    float n = i + sd, h1 = Bl::h(n), h2 = Bl::h(n + 71.3), a = t - 0.022*i, life = 0.42 + 0.30*h1;
    if (a <= 0.0 || a > life) continue;
    float k = a/life, an = i*2.39996 + sd + 2.0*a;
    float3 c = float3(float2(cos(an), sin(an))*(0.36*h2)*(1.0 - 0.45*k), -0.35 + (6.6 + 2.2*h1)*a - 4.0*a*a);
    float rad = (0.30 + 0.20*h2)*saturate(a*14.0)*pow(1.0 - k, 0.65);
    // each tongue is stretched upwards, so they run together into one column
    float3 st = float3(1, 1, 0.42), oc = (c - ro)*st, dr = rd*st; float dd = dot(dr, dr), b = dot(oc, dr)/dd, d = sqrt(max(dot(oc, oc) - b*b*dd, 0.0)), e = max(px*b, 0.002), m = smoothstep(e, -e, d - rad);
    if (m <= 0.0) continue;
    float q = b - sqrt(max(rad*rad - d*d, 0.0)/dd); if (q < 0.05 || q > zmax) continue;
    cover = max(cover, m);
    if (q < best) { best = q; C = ro + rd*q; N = normalize((C - c)*st*st); heat = 0.88 - 0.95*k; }
}
if (cover > 0.0) {
    float face = dot(N, -rd), k = heat + 0.42*face - 0.22 + 0.14*sin(C.x*9.0 + sd)*sin(C.y*8.0 + 2.0)*sin(C.z*9.0 - 9.0*t);
    col = k > 1.03 ? float3(1.35, 1.25, 0.85) : k > 0.62 ? float3(1.30, 0.80, 0.10) : k > 0.32 ? float3(1.15, 0.34, 0.02) : k > 0.05 ? float3(0.62, 0.07, 0.02) : float3(0.17, 0.11, 0.14);
    alpha = cover;
}
[loop] for (int j = 0; j < 14; ++j) {
    float n = j*3.1 + sd + 300.0, an = (j + 0.7*Bl::h(n))/14.0*6.2832, a = t - 0.12*Bl::h(n + 5.0), life = 0.6 + 0.6*Bl::h(n + 7.0);
    if (a <= 0.0 || a > life) continue;
    float3 v = float3(float2(cos(an), sin(an))*(0.5 + 0.9*Bl::h(n + 2.0)), 3.6 + 2.2*Bl::h(n + 9.0)), g = float3(0, 0, -3.4);
    float a0 = max(a - 0.04, 0.0), k; float2 q = Bl::seg(ro, rd, v*a0 + g*a0*a0, v*a + g*a*a, k);
    float w = 0.040*(0.4 + 0.6*k)*sqrt(1.0 - a/life), e = max(px*q.y, 0.002), m = smoothstep(e, -e, q.x - w)*saturate(w/e);
    if (m <= 0.0 || q.y > zmax || (cover > 0.5 && q.y > best)) continue;
    col = lerp(col, float3(1.35, 0.85, 0.15), m); alpha = max(alpha, m);
}
return float4(col, alpha);
"""

BITE_FRAME = FRAME % ('2.9', 'float3(0, 0, 0.0)')
BITE = "struct Bt { " + HASH + " };" + BITE_FRAME + RAY + """
// units: Size is the ball's radius. Mist creeps out along the ground, then a set of jaws snaps shut on the ball
float t = Age, sd = Seed*37.0, best = 1e5, cover = 0.0; float3 N = 0, col = 0; float alpha = 0.0;
[loop] for (int i = 0; i < 13; ++i) {
    float n = i + sd, h1 = Bt::h(n), h2 = Bt::h(n + 71.3), a = t - 0.10 - 0.10*h1, life = 0.75 + 0.45*h2; if (a <= 0.0 || a > life) continue;
    float k = a/life, an = (i + 0.6*h1)/13.0*6.2832 + 0.9*a;
    float3 c = float3(float2(cos(an), sin(an))*(0.9 + 0.75*(1.0 - exp(-4.0*a))), Ground/S + 0.12 + (0.25 + 0.75*h2)*a);
    float rad = (0.34 + 0.26*h2)*saturate(a*9.0)*(1.0 - smoothstep(0.35, 1.0, k));
    float3 oc = (c - ro)*float3(1, 1, 1.5), dr = rd*float3(1, 1, 1.5); float dd = dot(dr, dr), b = dot(oc, dr)/dd, d = sqrt(max(dot(oc, oc) - b*b*dd, 0.0)), e = max(px*b, 0.004), m = smoothstep(e, -e, d - rad);
    if (m <= 0.0) continue;
    float q = b - sqrt(max(rad*rad - d*d, 0.0)/dd); if (q < 0.05 || q > zmax) continue;
    cover = max(cover, m); if (q < best) { best = q; N = normalize((ro + rd*q - c)*float3(1, 1, 2.2)); }
}
if (cover > 0.0) { col = dot(N, sun) > 0.45 ? lerp(Tint, 1.0, 0.45) : lerp(Tint, 1.0, 0.22)*0.85; alpha = cover*0.45*(1.0 - smoothstep(0.5, 1.2, t)); }      // thin, see-through mist
// jaws: two curved gums with pointed teeth, drawn over the ball
if (t < 0.56 && length(at - ro) < zmax + 1.8) {
    float shut = t < 0.13 ? pow(t/0.13, 3.0) : 1.0, gap = lerp(1.05, 0.0, shut) + 0.07*sin(saturate((t - 0.13)/0.12)*6.2832)*(t > 0.13) + 0.9*smoothstep(0.36, 0.56, t), grow = saturate(t*16.0), fade = 1.0 - smoothstep(0.44, 0.56, t);   // lets go and opens away
    if (grow > 0.02) {
        float2 q = p/(1.45*grow); float e = max(px*length(at - ro), 0.002)*1.3/grow, up2 = q.y > 0.0 ? 1.0 : -1.0;
        float y = q.y*up2 - gap/1.45, x = q.x + (up2 > 0.0 ? 0.0 : 0.17), arc = 1.0 - q.x*q.x;            // y: up from this jaw's biting line
        float tooth = abs(frac(x/0.34) - 0.5)*2.0, line_ = 0.44*(1.0 - tooth) - 0.02;                       // points down to the line, gums above it
        float in_ = min(min(y - (up2 > 0.0 ? 0.40 - line_ : 0.40 - line_)*1.0 + 0.02, 1.12*sqrt(saturate(arc)) - y), 0.98 - abs(q.x));
        float gum = min(y - 0.42 - 0.05*cos(x/0.34*6.2832), min(1.12*sqrt(saturate(arc)) - y, 0.98 - abs(q.x)));
        float hole = 0.80*sqrt(saturate(arc)) - y;                                                       // open inside, so the ball still shows between the gums
        float body = max(min(in_, hole + 0.06), gum), m = smoothstep(-e, e, body)*fade;
        if (up2*q.y > 0.0 && m > 0.0) {
            float3 c = gum > 0.0 ? (gum < 0.055 ? Tint*0.16 : Tint*0.62) : (in_ < 0.05 ? float3(0.05, 0.08, 0.05) : float3(1.0, 0.97, 0.82));
            col = lerp(col, c, m); alpha = max(alpha, m);
        }
    }
}
return float4(col, alpha);
"""

SCRAP_FRAME = FRAME % ('3.0', 'float3(0, 0, 0.9)')
SCRAP = "struct Sc { " + HASH + " };" + SCRAP_FRAME + RAY + """
// torn scraps of coloured and lined paper: flung out, then tumbling down slowly. Real tilted quads, so they turn edge-on
float t = Age, sd = Seed*37.0, best = min(zmax, 1e5); float3 col = 0; float alpha = 0.0;
[loop] for (int i = 0; i < 20; ++i) {
    float n = i*1.9 + sd, h1 = Sc::h(n), h2 = Sc::h(n + 31.0), h3 = Sc::h(n + 63.0), an = (i + h1)/20.0*6.2832, life = 0.95 + 0.6*h2;
    if (t > life) continue;
    float out_ = (0.9 + 1.5*h2)*(1.0 - exp(-4.5*t)), z = 0.35 + (0.9 + 1.5*h3)*(1.0 - exp(-5.5*t)) - 1.15*max(t - 0.16, 0.0);
    float sway = 0.20*sin(t*7.0 + n*3.0)*saturate(t*3.0);
    float3 c = float3(cos(an)*out_ - sin(an)*sway, sin(an)*out_ + cos(an)*sway, max(z, 0.04));
    if (z < 0.0) life = min(life, 1.2);
    float r1 = n*5.0 + t*(5.0 + 6.0*h1), r2 = n*3.0 + t*(3.0 + 4.0*h3); if (z < 0.04) { r1 = 0.15; }
    float3 nrm = normalize(float3(sin(r1)*cos(r2), sin(r1)*sin(r2), cos(r1))), tx = normalize(cross(nrm, abs(nrm.x) > 0.9 ? float3(0,1,0) : float3(1,0,0))), ty = cross(nrm, tx);
    float dn = dot(rd, nrm); if (abs(dn) < 0.03) continue;
    float k = dot(c - ro, nrm)/dn; if (k < 0.05 || k > best) continue;
    float3 q3 = ro + rd*k - c; float2 q = float2(dot(q3, tx), dot(q3, ty));
    float sz = (0.17 + 0.13*h1)*saturate(t*14.0)*(1.0 - smoothstep(0.75, 1.0, t/life));
    float2 box = sz*float2(1.0, 0.62 + 0.35*h3); float torn = 0.16*sz*sin(q.y/max(sz, 0.01)*9.0 + n);          // one ragged side
    float d = max(abs(q.x + torn*step(0.0, q.x)) - box.x, abs(q.y + 0.25*q.x*(h2 - 0.5)) - box.y), e = max(px*k/max(abs(dn), 0.15), 0.002), m = smoothstep(e, -e, d);
    if (m <= 0.02) continue;
    bool white_ = h2 > 0.62; float3 paper = white_ ? float3(1.0, 0.98, 0.93) : Tint;
    float lit = abs(dot(nrm, sun)); paper *= lit > 0.55 ? 1.08 : lit > 0.25 ? 0.90 : 0.70;
    if (white_ && frac(q.y/max(sz, 0.01)*2.6) < 0.16) paper = float3(0.45, 0.62, 0.92);                      // ruled lines
    if (d > -0.030) paper *= 0.45;
    col = alpha > 0.0 ? lerp(col, paper, m) : paper; alpha = max(alpha, m); if (m > 0.5) best = k;
}
return float4(col, alpha);
"""

AXIS = """
float len = max(length(Axis), 1.0), wide = length(Side);
float3 y = Axis/len, to = normalize(Cam - Centre), x = cross(y, to);
x = dot(x,x) < 0.0004 ? float3(0,1,0) : normalize(x);
float2 q = float2((UV.x - 0.5)*2.6, (1.0 - UV.y)*1.25 - 0.12);                      // across in half widths, along in lengths
"""
FLAME_WPO = AXIS + "return Centre + x*q.x*wide + y*q.y*len - Here;"
FLAME = "struct Fl { " + HASH + """
static float n1(float x) { float i = floor(x), f = x - i; return lerp(h(i), h(i + 1.0), f*f*(3.0 - 2.0*f)); }
// one tongue's half width at height v: round at the root, drawn to a point
static float w(float v, float top) { float k = saturate(v/top); return v < 0.0 || k >= 1.0 ? 0.0 : pow(k + 0.05, 0.42)*pow(1.0 - k, 0.85)*1.62; }
};
""" + AXIS + """
float t = Time*1.0 + Seed*31.0, px = max(length(ddx(q)), length(ddy(q)));
float sway = (Fl::n1(t*3.1 - q.y*2.4) - 0.5)*1.05*q.y*q.y + (Fl::n1(t*9.0 - q.y*6.0 + 40.0) - 0.5)*0.42*q.y;
float d = 1.0; float3 col = 0;
float o = abs(q.x - sway), alpha = 0.0;
float3 c[3] = { float3(1.15, 0.24, 0.01), float3(1.30, 0.66, 0.04), float3(1.45, 1.25, 0.70) };
[unroll] for (int i = 0; i < 3; ++i) {
    float top = (0.92 - 0.27*i)*(0.80 + 0.34*Fl::n1(t*(6.0 + i) + i*17.0)), v = q.y - 0.02*i;
    // the edge ripples upward, out of step on the two sides
    float rip = (Fl::n1(q.y*7.0 - t*8.5 + (q.x > sway ? 0.0 : 23.0)) - 0.5)*0.34*saturate(q.y*3.0);
    float w = Fl::w(v, top)*(0.92 - 0.27*i)*(1.0 + rip), m = smoothstep(px, -px, (o - w)*0.9)*step(0.001, w);
    col = lerp(col, c[i], m); alpha = max(alpha, m);
}
// licks that break off the tip
[unroll] for (int j = 0; j < 3; ++j) {
    float life = t*2.3 + j*0.333, k = floor(life), a = life - k, h1 = Fl::h(k*3.0 + j*7.0);
    float2 at = float2((h1 - 0.5)*0.75 + sway, 0.62 + 0.50*a), e = (q - at)*float2(1.0, len/max(wide, 1.0)*0.55);
    float R = 0.24*sin(3.14159*a)*(0.6 + 0.6*h1), m = smoothstep(px, -px, length(e) + 0.35*e.y - R)*step(0.01, R)*step(0.72, at.y);
    if (m > alpha) { col = c[1]; alpha = m; }
}
return float4(col, alpha);
"""

TW_FRAME = """
float W = max(length(Side), 0.5), T = max(length(Axis), 0.5);                        // a radius of 1 m and a height of 1 m, scaled
float3 f = Cam - Centre - float3(0, 0, 2.5*T); f = normalize(float3(f.xy, 0.0));
float3 r = cross(float3(0,0,1), f);
float3 at = float3(0, 0, 2.55*T) + r*(UV.x - 0.5)*4.6*W + float3(0, 0, 1)*(0.5 - UV.y)*8.0*T + f*0.0;
"""
TW_WPO = TW_FRAME + "return Centre + at - Here;"
TWISTER = "struct Tw { " + HASH + " };" + TW_FRAME + """
float3 ro = Cam - Centre, rd = normalize(at - ro);
float zmax = SceneZ/max(dot(rd, ResolvedView.ViewForward), 0.05), px = max(length(ddx(at)), length(ddy(at)))/max(length(at - ro), 1.0);
float spin = atan2(Side.y, Side.x), grow = saturate(T/100.0);
float3 sun = normalize(float3(-0.45, -0.35, 0.82));
float best = 1e6, cover = 0.0; float3 N = 0, C = 0; float lv = 0;
// a stack of flattened puffs, wide at the top, swaying round the axis
[loop] for (int i = 0; i < 11; ++i) {
    float v = i/10.0, z = (0.16 + 4.35*v)*T, rad = (0.30 + 0.95*pow(v, 1.35))*W*(0.84 + 0.34*Tw::h(i + 2.0)), hh = (0.30 + 0.20*Tw::h(i + 9.0))*T;
    float2 off = float2(cos(Time*2.3 + v*5.0), sin(Time*2.3 + v*5.0))*W*(0.06 + 0.30*v);
    float3 k3 = float3(1, 1, rad/hh), o = (ro - float3(off, z))*k3, d = rd*k3;
    float a = dot(d, d), b = dot(o, d)/a, m2 = dot(o, o) - a*b*b, m1 = sqrt(max(m2, 0.0)) - rad, e = px*max(-b, 1.0);
    float m = smoothstep(e, -e, m1); if (m <= 0.0) continue;
    float k = -b - sqrt(max(rad*rad - m2, 0.0)/a);
    if (k < 5.0 || k > zmax) continue;
    cover = max(cover, m);
    if (k < best) { best = k; C = ro + rd*k - float3(off, z); N = normalize(C*float3(1, 1, k3.z*k3.z)); lv = v; }
}
float3 col = 0; float alpha = 0.0;
if (cover > 0.0) {
    // bands wound round it: they climb as it turns, so the spin reads
    float an = atan2(C.y, C.x), band = frac((an - spin)/6.2832*3.0 + lv*2.7 + C.z/T*0.7);
    float lit = dot(N, sun);
    float3 body = lit > 0.35 ? Tint.rgb*1.28 : lit > -0.15 ? Tint.rgb : Tint.rgb*float3(0.70, 0.64, 0.66);
    body = band < 0.20 ? lerp(body, float3(1.0, 0.93, 0.76), 0.62) : band > 0.72 ? body*0.80 : body;
    if (dot(N, -rd) < 0.20) body *= 0.70;
    col = body; alpha = cover;
}
// grit flung round it, drawn as short strokes
[loop] for (int j = 0; j < 14; ++j) {
    float n = j*2.3 + 5.0, h1 = Tw::h(n), v = frac(h1 + Time*(0.16 + 0.12*Tw::h(n + 4.0))), an = spin*1.0 + j*2.4 + v*3.0, R = (0.62 + 1.15*v + 0.25*h1)*W;
    float3 a3 = float3(cos(an)*R, sin(an)*R, (0.15 + 4.3*v)*T), b3 = float3(cos(an - 0.30)*R, sin(an - 0.30)*R, a3.z - 0.05*T);
    float3 ba = b3 - a3, oa = ro - a3; float bb = dot(ba, ba), bd = dot(ba, rd), k = saturate((dot(ba, oa) - bd*dot(oa, rd))/max(bb - bd*bd, 1e-3));
    float kt = dot(a3 + ba*k - ro, rd), d = length(ro + rd*kt - a3 - ba*k), w = 0.024*W*(1.0 - k)*sin(3.14159*v), e = px*kt, m = smoothstep(e, -e, d - w)*saturate(w/e);
    if (m <= 0.0 || kt > zmax || (cover > 0.5 && kt > best)) continue;
    col = lerp(alpha > 0.0 ? col : Tint.rgb*0.72, Tint.rgb*0.72, m); alpha = max(alpha, m);
}
return float4(col, alpha);
"""


def root(node, join):
    zero = node('Constant3Vector', -1500, 700)
    c = node('TransformPosition', -1300, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, c)
    return dict(UV=node('TextureCoordinate', -1500, -300), Centre=c, Cam=node('CameraPositionWS', -1300, 1000)), node('WorldPosition', -1300, 850, **NOOFF)


def axis(node, join, y, **v):
    # a local vector as the world sees it, component scale and rotation included
    VS = u.MaterialVectorCoordTransformSource
    a = node('Constant3Vector', -1700, y, constant=u.LinearColor(*v['to'], 1)); t = node('Transform', -1500, y, transform_source_type=VS.TRANSFORMSOURCE_LOCAL, transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    join(a, t); return t


def burst(frame, code, wpo):
    def build(node, join, custom, vec, split):
        base, here = root(node, join)
        d = {n: node('ScalarParameter', -1500, 110*i, parameter_name=n, use_custom_primitive_data=True, primitive_data_index=i, default_value=v)
             for i, (n, v) in enumerate((('Age', 0.3), ('Size', 100.0), ('Seed', 0.3), ('TintR', 0.9), ('TintG', 0.86), ('TintB', 0.78), ('Glow', 0.0), ('Ground', -25.0)))}
        w = custom(frame + wpo, OT.CMOT_FLOAT3, dict(Here=here, Size=d['Size'], **base), 800, 'Face the camera')
        assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
        split(custom(code, OT.CMOT_FLOAT4, dict(Tint=vec([d['TintR'], d['TintG'], d['TintB']], 500), SceneZ=node('SceneDepth', -1300, 1150),
                                                **{k: d[k] for k in ('Age', 'Size', 'Seed', 'Glow', 'Ground')}, **base), 0, 'Drawn live'))
    return build


def flame(node, join, custom, vec, split):
    base, here = root(node, join)
    p = {n: node('ScalarParameter', -1700, 1300 + 100*i, parameter_name=n, default_value=v) for i, (n, v) in enumerate((('Length', 100.0), ('Width', 30.0), ('Seed', 0.3)))}
    ax = {}
    for k, (to, by, y) in dict(Axis=((0, 0, 1), 'Length', 1700), Side=((1, 0, 0), 'Width', 1900)).items():
        m = node('Multiply', -1200, y); join(axis(node, join, y, to=to), m, 'A'); join(p[by], m, 'B'); ax[k] = m
    w = custom(FLAME_WPO, OT.CMOT_FLOAT3, dict(Here=here, **base, **ax), 800, 'Turn about its own axis')
    assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
    split(custom(FLAME, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), Seed=p['Seed'], **base, **ax), 0, 'Flame'))


def twister(node, join, custom, vec, split):
    base, here = root(node, join)
    ax = dict(Axis=axis(node, join, 1700, to=(0, 0, 100)), Side=axis(node, join, 1900, to=(100, 0, 0)))
    w = custom(TW_WPO, OT.CMOT_FLOAT3, dict(Here=here, **base, **ax), 800, 'Upright, facing the camera')
    assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
    split(custom(TWISTER, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), SceneZ=node('SceneDepth', -1300, 1150),
                                               Tint=node('VectorParameter', -1500, 300, parameter_name='Tint', default_value=u.LinearColor(0.72, 0.50, 0.24, 1)), **base, **ax), 0, 'Dust devil'))


E.make_directory(R[:-1])
mats = [material(R + 'M_ToonBlast', burst(BLAST_FRAME, BLAST, WPO), **CARD, disable_depth_test=True), material(R + 'M_ToonSplash', burst(SPLASH_FRAME, SPLASH, WPO), **CARD, disable_depth_test=True),
        material(R + 'M_FireJet', burst(JET_FRAME, JET, WPO), **CARD, disable_depth_test=True), material(R + 'M_ZombieBite', burst(BITE_FRAME, BITE, WPO), **CARD, disable_depth_test=True),
        material(R + 'M_PaperScraps', burst(SCRAP_FRAME, SCRAP, WPO), **CARD, disable_depth_test=True),
        material(R + 'M_ToonFlame', flame, **CARD), material(R + 'M_ToonTwister', twister, **CARD, disable_depth_test=True)]


def card(name, ext):
    if not E.does_asset_exist(R + name): E.duplicate_asset('/Engine/BasicShapes/Plane', R + name)
    m = u.load_asset(R + name)
    for k in ('positive_bounds_extension', 'negative_bounds_extension'): m.set_editor_property(k, u.Vector(ext, ext, ext))
    E.save_loaded_asset(m, False)
    return m


burst_card, flame_card = card('SM_BurstCard', 700), card('SM_FlameCard', 120)
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary


def names(bp):
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


path = R + 'BP_Splash'
if not E.does_asset_exist(path):
    fac = u.BlueprintFactory(); fac.set_editor_property('parent_class', u.Actor)
    u.AssetToolsHelpers.get_asset_tools().create_asset('BP_Splash', R[:-1], u.Blueprint, fac)
bp = u.load_asset(path)
if 'Card' not in names(bp):
    h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names(bp)['DefaultSceneRoot'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
    sub.rename_subobject(h, u.Text('Card'))
o = names(bp)['Card'][1]
o.set_static_mesh(burst_card); o.set_material(0, mats[1]); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for k, v in dict(cast_shadow=False, receives_decals=False).items(): o.set_editor_property(k, v)
lib.add_member_variable(bp, 'Age', lib.get_basic_type_by_name('real'))
lib.compile_blueprint(bp)
P_ = '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Card`) %d %s)'
text = '''(event `Go`
  (params (Tint :type "Vector Structure") (Size :type "Float (double-precision)") (Glow :type "Float (double-precision)"))
  ; one splash on this machine: call this right after spawning it. The material draws it from its age
  %s
  %s
  %s
  %s
  %s
  %s)

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.Age` (+ (`self.Age`) DeltaSeconds))
  %s
  (if (> (`self.Age`) 1.7)
    (`self.K2_DestroyActor`)))''' % tuple(P_ % x for x in ((1, 'Size'), (2, '(`KismetMathLibrary.RandomFloat`)'), (3, '(.x Tint)'), (4, '(.y Tint)'), (5, '(.z Tint)'), (6, 'Glow'), (0, '(`self.Age`)')))
r = await call_tool(DSL + '.Write', assetPath=path, dsl=text)
lib.compile_blueprint(bp)
back = await call_tool(DSL + '.Read', assetPath=path)
stats = {m.get_name(): M.get_statistics(m).num_pixel_shader_instructions for m in mats}
dict(saved=E.save_loaded_asset(bp, False), warn=str(r['warnings']), stats=stats, dsl=back['dsl'])
