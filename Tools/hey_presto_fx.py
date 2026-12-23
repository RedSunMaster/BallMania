"""Hey Presto's own effects, drawn live (23 December 2026). Editor open, no PIE:

    python Tools/mp_test/run.py Tools/hey_presto_fx.py

Minigames/HeyPresto/M_HP_Trail   the glowing line between partners, teal at one ball and violet at the other: a curve worked
                                 out per pixel on one camera-facing card, so it bends and follows without a mesh.
                                 Custom primitive data: 0..2 from, 3..5 to (world cm), 6 mine (1) or not, 7 charge 0..1
Minigames/HeyPresto/M_HP_Spot    a pool of light on the boards. 0 charge, 1 radius in cm. On a 3 m plane, flat
Minigames/HeyPresto/M_HP_Puff    the magician's puff: violet smoke and stars. 0 age, 1 size, 2 seed
"""
R = '/Game/BallMania/Minigames/HeyPresto/'
TRAIL_FRAME = """
float3 A = float3(AX, AY, AZ), B = float3(BX, BY, BZ);
float len = max(length(B - A), 1.0), arc = 70.0 + 0.16*len;
float3 C = (A + B)*0.5 + float3(0, 0, arc*0.5);
float3 f = normalize(Cam - C), r = normalize(cross(float3(0, 0, 1), f)), up = cross(f, r);
float Half = len*0.5 + arc*0.5 + 60.0;
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*2.0*Half;
"""
TRAIL_WPO = TRAIL_FRAME + "return C + r*p.x + up*p.y - Here;"
TRAIL = """
struct Hp {
    static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }
    static float star(float2 q, float s) { q = abs(q)/max(s, 0.01); return pow(q.x, 0.55) + pow(q.y, 0.55) - 1.0; }
};
""" + TRAIL_FRAME + """
float px = max(length(ddx(p)), length(ddy(p)));
float3 K = (A + B)*0.5 + float3(0, 0, 2.0*arc);
// the three points of the curve as this camera sees them, on the card
float2 q0, q1, q2; float dc = dot(C - Cam, f); float3 v;
v = A - Cam; v = v*(dc/dot(v, f)) + Cam - C; q0 = float2(dot(v, r), dot(v, up));
v = K - Cam; v = v*(dc/dot(v, f)) + Cam - C; q1 = float2(dot(v, r), dot(v, up));
v = B - Cam; v = v*(dc/dot(v, f)) + Cam - C; q2 = float2(dot(v, r), dot(v, up));
float d = 1e5, s = 0.0; float2 a = q0;
[loop] for (int i = 1; i <= 24; ++i) {
    float t = i/24.0; float2 b = lerp(lerp(q0, q1, t), lerp(q1, q2, t), t), e = b - a;
    float k = saturate(dot(p - a, e)/max(dot(e, e), 0.01)), m = length(p - a - e*k);
    if (m < d) { d = m; s = (i - 1 + k)/24.0; }
    a = b;
}
float3 teal = float3(0.02, 0.85, 0.80), violet = float3(0.50, 0.10, 1.0), col = lerp(teal, violet, smoothstep(0.15, 0.85, s));
// thicker beads run both ways along it: this is a trade
float run = max(pow(0.5 + 0.5*cos((s*len/140.0 - Time*1.7)*6.2832), 8.0), pow(0.5 + 0.5*cos((s*len/140.0 + Time*1.7 + 0.5)*6.2832), 8.0));
float w = lerp(4.5, 8.0, Mine)*(1.0 + 0.35*run + 0.45*Charge*(0.8 + 0.2*sin(Time*24.0)))*smoothstep(0.0, 0.06, s)*smoothstep(1.0, 0.94, s);
w = max(w, 1.3*px);
float body = smoothstep(px, -px, d - w), core = smoothstep(px, -px, d - w*lerp(0.30, 0.45, Mine));
float halo = exp(-max(d - w, 0.0)/(w*1.8))*lerp(0.16, 0.34, Mine)*(1.0 + Charge);
float3 rgb = lerp(col*1.5, float3(1.7, 1.7, 1.9), core);
float alpha = max(body*lerp(0.62, 1.0, max(Mine, Charge)), halo);
if (body < 0.01) rgb = col*1.4;
// sparkles that twinkle near the line
[loop] for (int j = 0; j < 9; ++j) {
    float life = Time*(0.7 + 0.5*Hp::h(j + 1.0)) + Hp::h(j + 5.0)*7.0, n = floor(life), ph = life - n, t = Hp::h(n*3.1 + j*7.7);
    float2 at = lerp(lerp(q0, q1, t), lerp(q1, q2, t), t) + (float2(Hp::h(n + j*2.3), Hp::h(n + j*4.9)) - 0.5)*52.0 + float2(0, ph*14.0);
    float g = Hp::star(p - at, lerp(9.0, 15.0, Mine)*sin(3.14159*ph)*(1.0 + 0.5*Charge));
    float m = smoothstep(0.12, -0.05, g);
    rgb = lerp(rgb, float3(1.8, 1.7, 1.3), m); alpha = max(alpha, m*lerp(0.7, 1.0, Mine));
}
return float4(rgb, saturate(alpha));
"""
SPOT = """
float2 q = (UV - 0.5)*300.0; float rad = length(q), e = max(fwidth(rad), 0.5), a = atan2(q.y, q.x);
float inside = smoothstep(e, -e, rad - Radius);
float beat = 0.5 + 0.5*sin(Time*lerp(2.0, 16.0, Charge));
float rim = smoothstep(e, -e, abs(rad - Radius + 5.0) - 4.0 - 2.0*Charge*beat);
// short dashes walk round just inside the rim, so it reads as a place to be and not as a lamp
float dash = smoothstep(e, -e, abs(rad - Radius + 20.0) - 2.2)*step(0.5, frac(a/6.2832*18.0 + Time*0.35));
float3 warm = float3(1.0, 0.72, 0.20), hot = float3(1.5, 1.28, 0.75);
float fill = lerp(0.42, 0.26, saturate(rad/Radius)) + 0.16*Charge*beat;
float glow = exp(-max(rad - Radius, 0.0)/9.0)*0.35*(1.0 - inside)*smoothstep(150.0, 135.0, rad);
float3 col = lerp(warm*1.15, hot, max(rim, dash*0.8));
return float4(col, saturate(max(max(fill*inside, rim*0.95), max(dash*inside*0.75, glow))));
"""
PUFF_FRAME = """
float3 f = normalize(Cam - Centre), r = normalize(cross(float3(0, 0, 1), f)), up = cross(f, r);
float Half = Size*1.9;
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*2.0*1.9;
"""
PUFF_WPO = PUFF_FRAME + "return Centre + (r*p.x + up*p.y)*Size - Here;"
PUFF = """
struct Pu {
    static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }
    static float star(float2 q, float s) { q = abs(q)/max(s, 0.001); return pow(q.x, 0.55) + pow(q.y, 0.55) - 1.0; }
};
""" + PUFF_FRAME + """
float px = max(length(ddx(p)), length(ddy(p))), t = Age/0.75, grow = 1.0 - pow(1.0 - saturate(t*2.4), 3.0);
float d = 9.0, lit = 9.0;
// round lobes that burst out, rise and then shrink away one by one, so it breaks up instead of fading
[loop] for (int i = 0; i < 9; ++i) {
    float n = i + Seed*57.0, an = i*0.785 + Pu::h(n)*0.7;
    float2 c = i == 8 ? float2(0, 0.05) : float2(cos(an), sin(an)*0.85)*(0.30 + 0.42*grow)*(0.8 + 0.4*Pu::h(n + 2.0));
    c.y += 0.30*t*t*(0.6 + Pu::h(n + 9.0));
    float rad = (i == 8 ? 0.60 : 0.30 + 0.16*Pu::h(n + 4.0))*(0.45 + 0.55*grow)*(1.0 - smoothstep(0.30 + 0.35*Pu::h(n + 6.0), 0.75 + 0.25*Pu::h(n + 7.0), t));
    if (rad < 0.02) continue;
    d = min(d, length(p - c) - rad); lit = min(lit, length(p - c - float2(-0.08, 0.13)) - rad*0.80);
}
float3 col = d > -max(0.045, 1.4*px) ? float3(0.20, 0.06, 0.46) : (lit < 0.0 ? float3(0.98, 0.92, 1.05) : float3(0.62, 0.42, 0.95));
float alpha = smoothstep(px, -px, d);
// a flash in the first moment and stars thrown out
float fl = Age < 0.10 ? 1.0 - Age/0.10 : 0.0;
col = lerp(col, float3(1.7, 1.6, 1.9), fl*step(d, 0.0));
[loop] for (int j = 0; j < 8; ++j) {
    float n = j*3.3 + Seed*31.0, an = (j + 0.6*Pu::h(n))*0.785, out_ = (0.45 + 1.15*(1.0 - pow(1.0 - saturate(t), 2.0)))*(0.75 + 0.4*Pu::h(n + 1.0));
    float2 c = float2(cos(an), sin(an))*out_ - float2(0, 0.35*t*t);
    float m = smoothstep(0.12, -0.05, Pu::star(p - c, 0.20*(1.0 - saturate(t))*(0.7 + 0.6*Pu::h(n + 5.0))));
    col = lerp(col, j % 2 == 0 ? float3(1.7, 1.35, 0.5) : float3(0.3, 1.6, 1.5), m); alpha = max(alpha, m);
}
return float4(col, alpha);
"""
if 'u' in globals():
    src = open('G:/Documents/Projects/BallMania/Tools/ball_fx.py', encoding='utf8').read()
    lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
    OT, MP, PS = u.CustomMaterialOutputType, u.MaterialProperty, u.MaterialPositionTransformSource
    assert not worlds(), 'stop PIE first'
    exec(src[src.index('def material('):src.index('def puff(')])          # the shared material builder, and CARD and NOOFF

    def data(node, names, x=-1700):
        return {n: node('ScalarParameter', x, 110*i, parameter_name=n, use_custom_primitive_data=True, primitive_data_index=i, default_value=v) for i, (n, v) in enumerate(names)}

    def base(node, join):
        c = node('TransformPosition', -1300, 900, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD)
        join(node('Constant3Vector', -1500, 900), c)
        return dict(UV=node('TextureCoordinate', -1500, -300), Cam=node('CameraPositionWS', -1300, 1000)), c, node('WorldPosition', -1300, 1100, **NOOFF)

    def wpo(custom, code, srcs):
        assert M.connect_material_property(custom(code, OT.CMOT_FLOAT3, srcs, 800, 'Face the camera'), '', MP.MP_WORLD_POSITION_OFFSET)

    def trail(node, join, custom, vec, split):
        b, c, here = base(node, join)
        d = data(node, (('AX', 0.0), ('AY', 0.0), ('AZ', 0.0), ('BX', 300.0), ('BY', 0.0), ('BZ', 0.0), ('Mine', 1.0), ('Charge', 0.0)))
        wpo(custom, TRAIL_WPO, dict(Here=here, **b, **{k: d[k] for k in ('AX', 'AY', 'AZ', 'BX', 'BY', 'BZ')}))
        split(custom(TRAIL, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), **b, **d), 0, 'Partner line'))

    def spot(node, join, custom, vec, split):
        d = data(node, (('Charge', 0.0), ('Radius', 120.0)))
        split(custom(SPOT, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), UV=node('TextureCoordinate', -1500, -300), **d), 0, 'Pool of light'))

    def smoke(node, join, custom, vec, split):
        b, c, here = base(node, join)
        d = data(node, (('Age', 0.15), ('Size', 80.0), ('Seed', 0.3)))
        wpo(custom, PUFF_WPO, dict(Here=here, Centre=c, Size=d['Size'], **b))
        split(custom(PUFF, OT.CMOT_FLOAT4, dict(Centre=c, **b, **d), 0, 'Puff'))

    mats = [material(R + 'M_HP_Trail', trail, **CARD, disable_depth_test=True), material(R + 'M_HP_Spot', spot, **CARD), material(R + 'M_HP_Puff', smoke, **CARD, disable_depth_test=True)]
    # one plane for the cards, its bounds wide enough for a line right across the stage
    card = R + 'SM_HP_Card'
    if not E.does_asset_exist(card): E.duplicate_asset('/Engine/BasicShapes/Plane', card)
    m = u.load_asset(card)
    for k in ('positive_bounds_extension', 'negative_bounds_extension'): m.set_editor_property(k, u.Vector(1300, 1300, 700))
    E.save_loaded_asset(m, False)
    out = [x.get_path_name() for x in mats]
    out
