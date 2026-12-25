"""The boost trails a player can pick (24 December 2026): one material each, on BP_Character.StreakCard. Run with no PIE:

    python Tools/mp_test/run.py Tools/ball_trails.py

Effects/Ball/Trails/M_Trail_<Name>, menu order = NAMES. Index 0 is WIND, today's M_BoostStreaks (Tools/ball_fx.py), not built here.
Each is drawn live on the same camera-facing card as the streaks: real points in the world behind the ball, tested against the
scene's depth, so ball, hats, floor and walls cover them. HEAD is shared; BANDS sweeps a strip along the tail, BITS lays small
shapes along it, and a trail adds only its own motion and shape.
Custom primitive data: 0 amount, 1..3 flow, 4..6 ball colour (in place of a pale trim), 7 seed, 8..10 trim colour, 11..13 slow flow,
14 metres rolled while it shows (Run). Speed is read from what is left behind, so everything here streams by Run, never by Time.
The HLSL keeps to what Tools/ball_trails_preview.py can turn into GLSL (floats written as floats, no implicit float3 from a
number, helpers only as Tr:: functions that don't call each other). Run that after any change: it compiles and draws every trail.
"""
FRAME = """
float3 f = Cam - Centre;
float dist = max(length(f), 1.0);
f /= dist;
float3 r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
float Half = 340.0;
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*2.0*Half;
"""
WPO = FRAME + "return Centre + r*p.x + up*p.y - Here;"

HEAD = """
struct Tr {
    static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }
    static float2 turn(float2 q, float a) { float c = cos(a), s = sin(a); return float2(q.x*c + q.y*s, q.y*c - q.x*s); }
    static float seg(float2 q, float2 a, float2 b) { float2 e = b - a; return length(q - a - e*saturate(dot(q - a, e)/dot(e, e))); }
    static float star(float2 q) {
        float an = 0.628319, bn = frac(atan2(q.x, q.y)/(2.0*an))*2.0*an - an;
        float2 ac = float2(0.809017, 0.587785), ec = float2(0.4384, 0.8988), g = length(q)*float2(cos(bn), abs(sin(bn))) - ac;
        g += ec*clamp(-dot(g, ec), 0.0, ac.y/ec.y);
        return length(g)*sign(g.x);
    }
    static float heart(float2 q) {
        q = float2(abs(q.x), q.y + 0.92)*0.6;
        if (q.x + q.y > 1.0) return (length(q - float2(0.25, 0.75)) - 0.353553)/0.6;
        float m = 0.5*max(q.x + q.y, 0.0);
        return min(length(q - float2(0.0, 1.0)), length(q - float2(m, m)))*sign(q.x - q.y)/0.6;
    }
};
""" + FRAME + """
float px = max(length(ddx(p)), length(ddy(p)));
float L = length(Flow);
if (L < 20.0 || Amount < 0.1) return float4(0,0,0,0);
// the boost amount eases out over a second: hold the whole trail, then shrink it away inside 0.4 s
float grow = smoothstep(0.1, 0.3, Amount)*smoothstep(20.0, 60.0, L);
// 0 at a stroll, 1 at a full boost: the tail gets longer, straighter and more smeared with it
float fast = smoothstep(50.0, 140.0, L);
float3 F = Flow*min(1.2 + 0.35*fast, 270.0/L), S = length(Slow) < 20.0 ? F : Slow*min(1.2 + 0.35*fast, 270.0/length(Slow));
L = length(F);
float3 dir = F/L, side = cross(float3(0,0,1), dir);
side = dot(side, side) < 0.01 ? float3(0,1,0) : normalize(side);
float3 top = cross(dir, side);
// from here on everything is measured from the camera. ball = the ball's centre, ray = this pixel on the card
float3 ball = -f*dist, ray = r*p.x + up*p.y - f*dist;
// never over the ball or a hat, also when the tail comes between them and the camera
float2 body = float2(p.x, p.y - clamp(p.y, 0.0, 26.0*up.z));
float clear = smoothstep(25.3, 27.0, length(body));
if (clear <= 0.0) return float4(0,0,0,0);
// a pale trim (cream is the first one everybody has) is lost on the pale floors and the dust: the ball's own colour then takes its place
float most = max(Trim0.x, max(Trim0.y, Trim0.z)), least = min(Trim0.x, min(Trim0.y, Trim0.z));
float3 Trim = lerp(Trim0, Tint, smoothstep(0.62, 0.45, (most - least)/max(most, 0.01))*smoothstep(0.3, 0.5, most));
// and when the ball is as pale (a white one with cream trim), the same colour in shadow
most = max(Trim.x, max(Trim.y, Trim.z)); least = min(Trim.x, min(Trim.y, Trim.z));
Trim *= lerp(1.0, 0.42, smoothstep(0.62, 0.45, (most - least)/max(most, 0.01))*smoothstep(0.3, 0.5, most));
float lum = dot(Trim, float3(0.3, 0.6, 0.1));
float3 White = float3(1,1,1), Light = lerp(Trim, White, 0.55), Deep = Trim*0.6;
float3 Rim = lum > 0.09 ? Trim*min(0.2, 0.035/lum) : lerp(Trim, White, 0.5);          // so it shows on a floor of its own colour
float4 best = float4(0,0,0,0);
"""
# a point of the tail: leaves the ball along Flow and bends towards where it was going a moment ago
TAIL = 'ball - F*({0}) - (S - F)*0.5*({0})*({0})'

BITS = """
[loop] for (int i = 0; i < %(n)d; ++i) {
    float n = float(i), life = Run*%(rate)s + n/%(n)d.0 + Seed*7.0, k = floor(life), ph = life - k;
    k = n*3.7 + 1.3*(k - 89.0*floor(k/89.0));
    float ha = Tr::h(k), hb = Tr::h(k + 31.7), hc = Tr::h(k + 57.1), odd = frac(n*0.5) > 0.25 ? 1.0 : -1.0;
    float s = 0.24 + 0.82*ph, size = %(size)s*grow*smoothstep(0.0, 0.14, ph)*(1.0 - 0.4*fast*ph)*(1.0 - smoothstep(0.74, 1.0, ph));
    float3 W = """ + TAIL.format('s') + """, U = r, V = up;
""" + "%(move)s" + """
    size *= %(big)s;
    if (size < 0.3) continue;
    float3 back = F + (S - F)*min(s, 1.0);                          // back along the tail where the bit is: on a turn the tail bends
    // the streak it drags: thick at the bit, a point further back
    float zb = -dot(W, f), zc = 0.0, sm = %(smear)s;
    if (sm > 0.0 && fast > 0.02) {
        float3 E = W - back*(0.42 - 0.2*ph)*fast;
        zc = -dot(E, f);
        if (zb > 60.0 && zc > 60.0) {
            float2 pa = float2(dot(W, r), dot(W, up))*dist/zb, e2 = float2(dot(E, r), dot(E, up))*dist/zc - pa;
            float l = saturate(dot(p - pa, e2)/max(dot(e2, e2), 0.01)), l3 = l*zb/max(l*zb + (1.0 - l)*zc, 0.01), zl = lerp(zb, zc, l3);
            float wl = size*sm*(1.0 - l3)*dist/zl, ol = length(p - pa - e2*l), al = smoothstep(px, -px, ol - wl)*saturate(wl/(0.6*px))*0.85;
            if (dot(ray*(zl/dist), ResolvedView.ViewForward) > SceneZ + 2.0) al = 0.0;
            float3 cl = ol < wl*0.35 ? Light : Trim;
            best = float4((cl*al + best.rgb*best.a*(1.0 - al))/max(al + best.a*(1.0 - al), 0.001), al + best.a*(1.0 - al));
        }
    }
    // where this pixel's ray meets the flat bit (centre W, axes U and V)
    float3 N = cross(U, V);
    float nd = dot(ray, N), face = abs(nd)/length(ray);
    if (face < 0.03) continue;
    float t = dot(W, N)/nd;
    if (t*dist < 40.0) continue;
    float3 X = ray*t;
    float2 q = float2(dot(X - W, U), dot(X - W, V))/size;
    // smeared along the way it flies
    float2 fly = float2(dot(back, U), dot(back, V))/max(length(back), 1.0);
    q -= fly*dot(q, fly)/max(dot(fly, fly), 0.0001)*length(fly)*%(stretch)s*fast;
    if (dot(q, q) > 2.2 || dot(X, ResolvedView.ViewForward) > SceneZ + 2.0) continue;
    float e = px*t/(size*max(sqrt(face), 0.35)), d = 9.0, see = 1.0, rim = max(0.15, 1.6*e);
    float3 c = Trim;
""" + "%(shape)s" + """
    float a = smoothstep(e, -e, d)*see;
    c = d > -min(rim, 0.27) ? Rim : c;                              // far away the colour matters more than the edge
    best = float4((c*a + best.rgb*best.a*(1.0 - a))/max(a + best.a*(1.0 - a), 0.001), a + best.a*(1.0 - a));
}
"""
# x of the strip is s, 0 at the ball to 1 at the end; v is across it, -1 to 1; wide is half its width on the card, minus if it shows its back
BANDS = """
float d = 999.0, s = 0.0, v = 0.0, wide = 1.0, ow = 0.0; float2 o = float2(0,0); bool was = false;
float3 across = cross(f, dir + 0.01*up); across = normalize(across);
[loop] for (int j = 0; j < %(n)d; ++j) {
    int m = j < %(per)d ? j : j - %(per)d;
    float t = float(m)/%(per)d.0*%(step)s, w = 0.0, line_ = j < %(per)d ? 0.0 : 1.0;
    float3 W = """ + TAIL.format('(0.1 + 0.95*t)') + """, wv = across;
""" + "%(move)s" + """
    float za = -dot(W, f), big = dist/max(za, 40.0);
    float2 b = float2(dot(W, r), dot(W, up))*big, g = b - o;
    // half the strip's width as this camera sees it, square to its own run
    float len = max(length(g), 0.01), wb = %(wb)s*w*big;
    if (m == 1) ow = wb;
    if (m > 0 && za > 40.0 && was) {
        float l = saturate(dot(p - o, g)/(len*len)), hw = lerp(ow, wb, l), aw = max(abs(hw), %(thin)s*big*saturate(w*3.0));
        float2 z = p - o - g*l;
        float to = length(z) - aw, zz = lerp(-dot(W, f), za, l);
        if (to < d && to < 3.0*px && dot(ray*(zz/dist), ResolvedView.ViewForward) < SceneZ + 2.0) {
            d = to; wide = hw < 0.0 ? -aw : aw; s = (float(m) - 1.0 + l)/%(per)d.0*%(step)s;
            v = clamp((g.x*z.y - g.y*z.x)/(len*max(aw, 0.01)), -1.0, 1.0);
        }
    }
    was = za > 40.0; o = b; ow = wb;
}
if (d < 900.0) {
    float a = smoothstep(px, -px, d)*saturate(abs(wide)/(0.6*px)), edge = max(0.9, min(1.5*px, 0.3*abs(wide)));
    float3 c = Trim;
""" + "%(paint)s" + """
    best = float4(c, a);
}
"""
# the wind itself, under every trail: thin lines in its colour, as WIND has them (Tools/ball_fx.py)
TAIL_END = """
float wind = 0.0; float3 wc = Trim;
[loop] for (int g_ = 0; g_ < 6; ++g_) {
    float n = float(g_), life = Run*(0.36 + 0.16*Tr::h(n + 3.0)) + Tr::h(n + Seed*50.0)*9.0, k = floor(life), ph = life - k;
    k = n*3.7 + 1.3*(k - 89.0*floor(k/89.0));
    float h1 = Tr::h(k + 7.3), h2 = Tr::h(k + 19.9), an = (n + 0.8*h1)/6.0*6.2832;
    float3 A = ball + (side*cos(an) + top*sin(an))*25.0*(0.7 + 0.4*h2) - dir*8.0 - F*ph*0.7, Z = A - F*(0.22 + 0.36*h1)*sin(3.14159*min(ph + 0.12, 1.0));
    float za = -dot(A, f), zz = -dot(Z, f);
    if (za < 60.0 || zz < 60.0) continue;
    float2 pa = float2(dot(A, r), dot(A, up))*dist/za, e = float2(dot(Z, r), dot(Z, up))*dist/zz - pa;
    float t = saturate(dot(p - pa, e)/max(dot(e, e), 0.01)), t3 = t*za/max(t*za + (1.0 - t)*zz, 0.01), zt = lerp(za, zz, t3);
    float w = (1.6 + 1.5*h2)*grow*fast*min(t3*6.0, 1.0)*(1.0 - t3)*dist/zt, o = length(p - pa - e*t), m = smoothstep(px, -px, o - w)*saturate(w/(0.6*px));
    if (m <= wind || dot(ray*(zt/dist), ResolvedView.ViewForward) > SceneZ + 2.0) continue;
    wind = m; wc = o < w*0.35 ? Light : Trim;
}
wind *= 0.8;
best = float4((best.rgb*best.a + wc*wind*(1.0 - best.a))/max(best.a + wind*(1.0 - best.a), 0.001), best.a + wind*(1.0 - best.a));
return float4(best.rgb, best.a*clear*0.95);
"""


# rate: times round for each metre the ball rolls, so the bits are left behind, and faster the faster it goes. About 0.3 is six tenths of the ball's own
# speed: at all of it a bit is gone in a tenth of a second. big: seen from 5 m behind. smear: half width of the streak a bit drags, in its own sizes
def bits(n, rate, size, move, shape, big='1.35', smear='0.5', stretch='0.3'):
    return BITS % dict(n=n, rate=rate, size=size, move=move, shape=shape, big=big, smear=smear, stretch=stretch)


SEEN = 'dot(float2(dot(wv, r), dot(wv, up)), float2(-g.y, g.x))/len'          # a real strip lying along wv; without it the strip always faces the camera


def bands(per, move, paint, lines=1, thin='0.9', wb='1.0'):
    return BANDS % dict(n=per*lines, per=per, wb=wb, step='%.5f' % (per/(per - 1.0)), move=move, paint=paint, thin=thin)


TRAILS = {}
# one long strip that twists over as it streams out, so you see its lit face and its shaded back in turn
TRAILS['Ribbon'] = ('SILK RIBBON', bands(18, """
    float turn_ = t*6.5 - Run*1.6 + Seed*9.0, taut = 1.0 - 0.45*fast;
    W += side*sin(t*7.0 - Run*1.9)*11.0*t*taut + top*(cos(t*6.0 - Run*1.6)*7.0*t*taut - 5.0);
    wv = side*cos(turn_) + top*sin(turn_);
    w = 9.5*grow*smoothstep(0.0, 0.15, t)*(1.0 - 0.6*t);
""", """
    a *= smoothstep(-0.01, 0.01, 0.9 + 0.09*abs(v) - s);                // a notched end
    c = wide < 0.0 ? Trim*0.72 : Trim;
    float glint = frac(s*2.2 - Run*0.62 + 0.12*abs(v));
    c = glint < 0.3*fast*(1.0 - abs(v)) + 0.05 ? White : (wide > 0.0 && abs(v - 0.3) < 0.17 ? Light : c);
    c = d > -edge || s > 0.885 + 0.09*abs(v) ? Rim : c;
""", wb=SEEN))
# they wind out of the ball in a spiral, each spinning and tumbling
TRAILS['Stars'] = ('STARS', bits(7, '0.32', '(8.0 + 3.0*ha)', """
    float an = n*2.4 + ph*3.0 + Time*1.2, spin = Time*5.0*odd + ha*6.0, tip = 1.15*sin(Time*(5.0 + 2.0*hb) + hc*6.0);          // short of edge-on, which would be a sliver
    W += (side*cos(an) + top*sin(an)*0.8)*(8.0 + 17.0*ph);
    U = r*cos(spin) + up*sin(spin);
    V = up*cos(spin) - r*sin(spin);
    V = V*cos(tip) + f*sin(tip);
""", """
    d = Tr::star(q) - 0.06;
    c = d < -0.3 ? Light : Trim;
""", smear='0.6', stretch='0.15'))
# they let go high up and rock from side to side like falling leaves; the second and fifth are whole blossoms, turning flat to the camera
TRAILS['Petals'] = ('PETALS', bits(7, '0.30', '(8.6 + 1.6*ha)', """
    float whole = abs(abs(n - 2.5) - 1.5) < 0.5 ? 1.0 : 0.0, rock = sin(ph*9.0 + ha*6.0), bend = (whole > 0.5 ? 0.45 : 0.85)*cos(ph*9.0 + ha*6.0);
    float lie = whole > 0.5 ? odd*Time*1.6 + ha*6.0 : rock*0.8 + hc*6.0;
    W += side*((hb - 0.5)*26.0 + rock*11.0) + top*(16.0 - 27.0*ph + 5.0*abs(rock));
    U = r*cos(lie) + up*sin(lie);
    V = cross(f, U)*cos(bend) + f*sin(bend);
""", """
    if (whole > 0.5) {
        float an = (frac(atan2(q.y, q.x)/6.28319*5.0) - 0.5)/5.0*6.28319, l = length(q);
        d = (length((l*float2(cos(an), sin(an)) - float2(0.6, 0.0))*float2(0.88, 1.12)) - 0.4)*0.9;
        c = lerp(lerp(Trim, White, 0.8), Trim, smoothstep(0.3, 0.85, l));
        rim = max(0.12, 1.4*e);
        d = min(d, l - 0.3);
        if (l < 0.3) { c = l > 0.3 - min(rim, 0.1) ? Rim : float3(1.0, 0.45, 0.03); rim = 0.0; }
    } else {
        // a long teardrop on a bent stalk line: a point at the base, round at the tip
        float run = saturate(q.y*0.5 + 0.5), x = q.x - 0.28*q.y*q.y + 0.14;
        d = max((abs(x) - 0.8*pow(run + 0.001, 0.9)*sqrt(max(1.0 - run*run*run, 0.0)))*0.72, abs(q.y) - 1.0);
        c = lerp(lerp(Trim, White, 0.8), Trim, smoothstep(-0.7, 0.45, q.y));
        c = x > 0.0 ? c*0.86 : c;                                       // folded along the middle
    }
""", smear='0.34'))
# bitten chocolate chip cookies with a drizzle of icing in the trim colour, and plain crumbs between them: all hop along the floor, lower every time
TRAILS['Crumbs'] = ('COOKIE CRUMBS', bits(8, '0.31', '(odd > 0.0 ? 7.8 + 1.4*ha : 3.0 + 1.4*ha)', """
    float hop = abs(cos(ph*8.5 + hb*1.5)), roll = -(ph*5.0 + ha*6.0)*(dot(F, r) < 0.0 ? -1.0 : 1.0);
    W += side*((hb - 0.5)*24.0 + (hc - 0.5)*34.0*ph) + top*(hop*30.0*(1.0 - 0.75*ph) - 23.0 + 1.35*size);
    U = r*cos(roll) + up*sin(roll);
    V = up*cos(roll) - r*sin(roll);
""", """
    float an = atan2(q.y, q.x), l = length(q);
    d = l - (odd > 0.0 ? 0.97 : 0.8 + 0.13*sin(an*3.0 + ha*20.0));
    c = float3(0.62, 0.30, 0.09);
    rim = max(0.13, 1.4*e);
    if (odd > 0.0) {
        float2 g = q - float2(0.72, 0.62);
        float bite = min(length(g) - 0.36, min(length(g - float2(-0.36, 0.3)) - 0.27, length(g - float2(0.26, -0.38)) - 0.27));
        d = max(d, -bite);
        c = max(l - 0.78 - 0.04*sin(an*7.0), 0.15 - bite) < 0.0 ? float3(0.80, 0.47, 0.19) : c;
        c = max(max(l - 0.7, 0.2 - bite), abs(q.y + 0.12 - 0.34*sin(q.x*6.0)) - 0.12) < 0.0 ? Trim : c;
        float dots = min(length(q + float2(0.34, 0.2)), min(length(q - float2(0.12, -0.36)), length(q - float2(-0.16, 0.34))));
        c = dots < 0.15 ? float3(0.10, 0.035, 0.012) : c;
    }
"""))
# rings with a glint that rise and wobble, then burst into a few ticks
TRAILS['Bubbles'] = ('BUBBLES', bits(6, '0.29', '(5.6 + 4.4*ha)', """
    float pop = smoothstep(0.8, 1.0, ph);
    size = (5.6 + 4.4*ha)*grow*smoothstep(0.0, 0.2, ph);
    W += side*((hb - 0.5)*30.0 + 5.0*sin(ph*7.0 + hc*6.0)) + top*(28.0*ph*(0.4 + hc) - 9.0);
""", """
    float wob = 0.1*sin(Time*11.0 + hb*6.0);
    float2 g = q*float2(1.0 + wob, 1.0 - wob);
    float l = length(g);
    if (pop <= 0.0) {
        d = l - 0.95;
        float glint = max(abs(l - 0.62) - 0.09, 0.5 - dot(g/max(l, 0.01), float2(-0.6, 0.8)) + 0.3);
        c = glint < 0.0 ? White : (l > 0.7 ? Trim : lerp(Trim, White, 0.3));
        see = glint < 0.0 || l > 0.7 ? 1.0 : 0.22;
    } else {
        float an = (frac(atan2(q.y, q.x)/6.28319*6.0) - 0.5)/6.0*6.28319;
        d = Tr::seg(length(q)*float2(cos(an), sin(an)), float2(0.85 + 0.35*pop, 0.0), float2(1.05 + 0.3*pop, 0.0)) - 0.13*(1.0 - pop);
        rim = 0.0;
    }
""", smear='0.2 - 0.2*pop'))
# two by two, weaving past each other, all beating together
TRAILS['Hearts'] = ('HEARTS', bits(6, '0.30', '6.7', """
    float beat = frac(Time*2.4), lean = 0.3*odd*cos(ph*7.0);
    size *= 1.0 + 0.22*exp(-7.0*beat) + 0.14*exp(-9.0*frac(beat + 0.72));
    W += side*(odd*15.0*sin(ph*7.0 + 0.6)) + top*(4.0 + 6.0*ph - 7.0*(1.0 - ph));
    U = r*cos(lean) + up*sin(lean);
    V = up*cos(lean) - r*sin(lean);
""", """
    d = Tr::heart(q);
    c = length((q - float2(-0.42, 0.32))*float2(1.0, 1.4)) < 0.2 ? White : (d < -0.15 && q.x*0.6 - q.y > 0.35 ? Deep : Trim);
"""))
# three lines of a stave ripple out of the ball, and notes ride the ripple
WAVE = 'across*sin({0}*7.0 - Run*1.9)*9.0*(1.0 - 0.45*fast)*{0} + top*1.0'
TRAILS['Music'] = ('MUSIC', bands(16, """
    W += """ + WAVE.format('t') + """;
    w = 12.0*grow*smoothstep(0.0, 0.1, t);
""", """
    float th = max(0.75, 0.8*px), l = min(abs(v), abs(abs(v) - 0.88))*abs(wide);
    a *= smoothstep(th + px, th - px, l)*(1.0 - smoothstep(0.75, 1.0, s))*0.7;
    c = lerp(Rim, Trim, 0.35);
""") + bits(4, '0.27', '9.5', """
    float x = (s - 0.1)/0.95, lean = 0.22*sin(Time*6.0 + n*2.0);
    W += """ + WAVE.format('x') + """ + across*(ha - 0.5)*9.0;
    U = r*cos(lean) + up*sin(lean);
    V = up*cos(lean) - r*sin(lean);
""", """
    // odd ones are single quavers, even ones a pair under a beam
    float2 g = Tr::turn(q - float2(odd > 0.0 ? -0.25 : -0.58, -0.62), 0.35);
    d = (length(g*float2(1.0, 1.35)) - 0.36)*0.85;
    if (odd > 0.0) {
        d = min(d, Tr::seg(q, float2(0.04, -0.55), float2(0.04, 0.85)) - 0.12);
        d = min(d, Tr::seg(q, float2(0.06, 0.8), float2(0.55, 0.3)) - 0.16);
    } else {
        g = Tr::turn(q - float2(0.5, -0.45), 0.35);
        d = min(d, (length(g*float2(1.0, 1.35)) - 0.36)*0.85);
        d = min(d, min(Tr::seg(q, float2(-0.28, -0.55), float2(-0.28, 0.62)), Tr::seg(q, float2(0.8, -0.4), float2(0.8, 0.8))) - 0.11);
        d = min(d, Tr::seg(q, float2(-0.26, 0.66), float2(0.78, 0.84)) - 0.17);
    }
    d -= 0.07; rim = max(0.1, 1.3*e);
""", smear='0.3', stretch='0.2'))
# an old game's sprite coming apart: squares on a grid that jump, halve and switch off, never slide or fade
TRAILS['Pixels'] = ('PIXELS', bits(14, '0.32', '1.0', """
    float tick = floor(ph*9.0)/9.0, cell = 8.0;
    s = 0.32 + 0.8*tick;
    W = """ + TAIL.format('s') + """ + side*(ha - 0.5)*(30.0 + 16.0*tick) + top*((hb - 0.5)*32.0 + 3.0);
    float za = -dot(W, f), two = tick < 0.4 ? 1.0 : 0.0;
    size = tick > 0.8 && hc > 0.4 ? 0.0 : cell*(two > 0.5 ? 1.0 : 0.5)*za/dist*step(tick + 0.001, grow*1.2);
    float2 at = float2(dot(W, r), dot(W, up))*dist/max(za, 40.0);
    at = two > 0.5 ? floor(at/cell + 0.5)*cell : (floor(at/cell) + 0.5)*cell;
    W = (r*at.x + up*at.y)*za/dist - f*za;
""", """
    d = max(abs(q.x), abs(q.y)) - 1.0;
    rim = max(two > 0.5 ? 0.17 : 0.3, 1.2*e);
    c = hc < 0.3 ? Light : (hc > 0.8 ? Deep : Trim);
""", big='1.0', smear='0.0', stretch='0.0'))
# folded darts that fan out from the ball, rocking their wings
TRAILS['Planes'] = ('PAPER PLANES', bits(5, '0.26', '13.0', """
    float bank = 0.55*sin(Time*4.0 + n*2.1), way = odd*(6.0 + 24.0*ph);
    W += side*way + top*(6.0*sin(ph*6.0 + n*1.7) + 9.0*ph - 2.0);
    U = normalize(dir - side*odd*0.22 + top*0.12*cos(ph*6.0 + n*1.7) + up*0.7*abs(dot(dir, f)));      // and the noses up the screen, seen from behind
    V = normalize(cross(top*0.6 + f*0.8, U));                          // wings lean towards the camera: flat, they would be a line from the side
    V = V*cos(bank) + cross(U, V)*sin(bank);
""", """
    float2 g = float2(q.x, abs(q.y));
    d = max(dot(g - float2(1.1, 0.0), float2(0.34, 0.9404)), dot(g - float2(-0.55, 0.0), float2(-0.9, -0.4359)));
    c = q.y*odd > 0.0 ? Light : Trim;
    c = g.y < 0.1 + 0.05*(1.0 - g.x) && g.x < 0.75 ? Deep : c;
    rim = max(0.09, 1.4*e);
"""))
# a few small ghosts give chase, looking at the ball, their hems rippling
TRAILS['Ghosts'] = ('GHOSTS', bits(4, '0.24', '9.8', """
    float lean = 0.18*sin(Time*5.0 + n*1.9), look = dot(F, r)/L;
    W += side*(odd*13.0 + 5.0*sin(Time*3.5 + n*2.3)) + top*(5.0*sin(Time*5.0 + n*1.9) + 3.0);
    U = r*cos(lean) + up*sin(lean);
    V = up*cos(lean) - r*sin(lean);
""", """
    float2 g = float2(q.x + 0.25*look*min(q.y, 0.0)*q.y*-1.0, q.y);
    d = g.y > 0.2 ? length(g - float2(0.0, 0.2)) - 0.7 : max(abs(g.x) - 0.7, (-0.78 + 0.13*sin(g.x*9.0 + Time*12.0) - g.y)*0.75);
    float2 b = g - float2(0.2*look, 0.22);
    float eye = min(length((float2(abs(b.x), b.y) - float2(0.24, 0.0))*float2(1.5, 1.0)) - 0.2, length(b - float2(0.0, -0.36)) - 0.11);
    c = eye < 0.0 ? Trim*0.08 : lerp(Trim, Light, smoothstep(-0.8, 0.1, g.y));
    see = 0.92;
"""))
# the whole rainbow for every trim, which has the thin line along both edges and the few sparkles that wink round the loose end
ROLL = 'across*sin({0}*7.0 - Run*1.9)*8.0*(1.0 - 0.5*fast)*{0} - top*5.0'
TRAILS['Rainbow'] = ('RAINBOW', bands(18, """
    W += """ + ROLL.format('t') + """;
    w = 9.5*grow*smoothstep(0.0, 0.08, t)*(1.0 - 0.35*t);
""", """
    float bar = clamp(floor((v*0.5 + 0.5)*5.0), 0.0, 4.0);
    c = bar < 0.5 ? float3(0.34, 0.08, 0.80) : (bar < 1.5 ? float3(0.02, 0.38, 0.95) : (bar < 2.5 ? float3(0.08, 0.66, 0.10) : (bar < 3.5 ? float3(1.0, 0.72, 0.02) : float3(0.92, 0.05, 0.05))));
    // each band stops a little later than the one beside it
    float stop = 0.60 + 0.055*bar + 0.09*sin(Run*(2.1 + 0.5*bar) + bar*2.0)*fast;
    a *= smoothstep(0.012, -0.012, s - stop);
    // and light races down it, a little askew
    c = frac(s*2.4 - Run*0.68 + v*0.1) < 0.16*fast ? lerp(c, White, 0.7) : c;
    c = d > -edge ? Trim : c;
""") + bits(4, '0.32', '5.0', """
    s = 0.55 + 0.45*ph;
    float x = (s - 0.1)/0.95;
    W = """ + TAIL.format('s') + ' + ' + ROLL.format('x') + """ + across*odd*(7.0 + 5.0*ha) + top*(hb - 0.3)*8.0;
    size = 6.0*grow*sin(ph*3.14159);
""", """
    float2 g = abs(q);
    d = (sqrt(g.x + 0.001) + sqrt(g.y + 0.001) - 1.0)*0.6;                  // a four-pointed twinkle
    c = length(q) < 0.22 ? lerp(Trim, White, 0.7) : Trim;
    rim = max(0.1, 1.2*e);
"""))
# a toy steam train's chuffs: chunky clouds that pop out behind the ball, swell as they rise and shrink to nothing
TRAILS['Puffs'] = ('PUFFS', bits(6, '0.31', '1.0', """
    size = (9.8 + 1.6*ha)*grow*smoothstep(-0.06, 0.16, ph)*(0.62 + 0.38*smoothstep(0.1, 0.5, ph))*(1.0 - smoothstep(0.62, 1.0, ph));
    float lean = 0.3*sin(ph*6.0 + hb*6.0);
    W += side*(odd*(3.0 + 9.0*ph) + (hc - 0.5)*8.0) + top*(15.0*ph - 5.0);
    U = r*cos(lean) + up*sin(lean);
    V = up*cos(lean) - r*sin(lean);
""", """
    // three lobes, and the same three moved up: what they leave uncovered is the shaded underside
    float2 g = float2(q.x*odd, q.y), lit = g - float2(-0.07, 0.31);
    float lob = 0.06*sin(Time*9.0 + hb*6.0);
    d = min(length(g - float2(0.02, 0.1)) - 0.63 - lob, min(length(g - float2(-0.53, -0.17)) - 0.45 + lob, length(g - float2(0.57, -0.15)) - 0.41));
    float under = min(length(lit - float2(0.02, 0.1)) - 0.63 - lob, min(length(lit - float2(-0.53, -0.17)) - 0.45 + lob, length(lit - float2(0.57, -0.15)) - 0.41));
    c = under > 0.0 ? Trim*lerp(1.0, 0.75, smoothstep(0.4, 0.8, lum)) : White;
    rim = max(0.1, 1.4*e);
"""))
TRAILS = {k: (name, HEAD + code + TAIL_END) for k, (name, code) in TRAILS.items()}
NAMES = ['WIND'] + [name for name, code in TRAILS.values()]

# ---- the editor half: everything above is plain text, which the preview reads up to this line
DIR = '/Game/BallMania/Effects/Ball/Trails/'
DATA = ('Amount', 'FlowX', 'FlowY', 'FlowZ', 'TintR', 'TintG', 'TintB', 'Seed', 'TrimR', 'TrimG', 'TrimB', 'SlowX', 'SlowY', 'SlowZ', 'Run')
E, M = u.EditorAssetLibrary, u.MaterialEditingLibrary
OT, MP = u.CustomMaterialOutputType, u.MaterialProperty
assert not worlds(), 'stop PIE first'
src = open('G:/Documents/Projects/BallMania/Tools/ball_fx.py', encoding='utf-8').read()
exec(src[src.index('def material('):src.index('def puff(')])          # the same material builder, card settings and node helpers


def graph(key, code):
    def build(node, join, custom, vec, split):
        zero = node('Constant3Vector', -1500, 1700)
        centre = node('TransformPosition', -1300, 1700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, centre)
        d = [node('ScalarParameter', -1500, 110*i, parameter_name=n, use_custom_primitive_data=True, primitive_data_index=i,
                  default_value=1.0 if n[:4] in ('Tint', 'Trim') else 0.3 if n == 'Seed' else 0.0) for i, n in enumerate(DATA)]
        base = dict(UV=node('TextureCoordinate', -1500, -300), Centre=centre, Cam=node('CameraPositionWS', -1300, 1850))
        w = custom(WPO, OT.CMOT_FLOAT3, dict(Here=node('WorldPosition', -1300, 2000, **NOOFF), **base), 800, 'Face the camera')
        assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
        split(custom(code, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), Amount=d[0], Flow=vec(d[1:4], 200), Seed=d[7], Trim0=vec(d[8:11], 900), Tint=vec(d[4:7], 550),
                                                Slow=vec(d[11:14], 1250), Run=d[14], SceneZ=node('SceneDepth', -1300, 2150), **base), 0, 'Trail: ' + key))
    return build


def check(mat):
    try:
        st = M.get_statistics(mat)                                   # waits for the shaders, and raises with their errors
        return dict(pixel=st.num_pixel_shader_instructions, vertex=st.num_vertex_shader_instructions)
    except Exception as e:
        return dict(errors=str(e)[:1500])


if not E.does_directory_exist(DIR[:-1]): E.make_directory(DIR[:-1])
mats = {k: material(DIR + 'M_Trail_' + k, graph(k, code), **CARD, disable_depth_test=True) for k, (name, code) in TRAILS.items()}
out = {k: dict(name=TRAILS[k][0], saved=E.save_loaded_asset(m, False), **check(m)) for k, m in mats.items()}
dict(bad=[k for k, v in out.items() if v.get('pixel', 0) < 50], names=NAMES, trails=out)
