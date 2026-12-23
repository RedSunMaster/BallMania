"""The effects every ball has (22 December 2026): materials, cards and the shared puff pool. Run with no PIE, then
Tools/ball_fx_wire.py puts them on BP_Character:

    python Tools/mp_test/run.py Tools/ball_fx.py

Effects/Ball/M_BallPuff      toon dust puffs. Each reads the lit floor off the screen under its own root, so any floor works.
Effects/Ball/BP_BallFX       one per machine, never replicated: a ring buffer of puffs in one instanced mesh.
Effects/Ball/M_BoostStreaks  wind streaks behind a fast ball, real 3D lines tested against the scene's depth per pixel, so
                             ball, hat, floor and walls cover them properly. On BP_Character.StreakCard.
Effects/Bounce/M_ImpactSprite, Effects/Speed/M_SpeedLines   redrawn in place, same parameters (M_SpeedLines gains Flow).
Puff instance data: 0 birth (world seconds), 1 life, 2 size cm, 3 seed, 4..6 drift cm/s.
Streak custom primitive data: 0 amount, 1..3 flow (tail length in cm, along the velocity), 4..6 colour, 7 seed.
"""
B = '/Game/BallMania/Effects/'
R = B + 'Ball/'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
POOL = 160
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not worlds(), 'stop PIE first'
OT, MP = u.CustomMaterialOutputType, u.MaterialProperty

PUFF_WPO = """
float t = max(Time - Birth, 0.0), a = t/max(Life, 0.01);
float size = a < 1.0 ? Size*(0.7 + 0.3*(1.0 - pow(1.0 - a, 3.0))) : 0.0;
float3 at = Root + Drift*(1.0 - exp(-5.0*t))/5.0 + float3(0, 0, size*0.45);
float2 q = (UV - 0.5)*2.6*size;
return at + ResolvedView.ViewRight*q.x - ResolvedView.ViewUp*q.y - Here;
"""
# the floor is read a little nearer the camera than the puff, where the ball that made it cannot be in the way
NEAR = """
float2 to = Cam.xy - Root.xy;
float3 at = Root + float3(to/max(length(to), 1.0)*38.0, 0.0);
"""
PUFF_UV = NEAR + """
float4 c = mul(float4(at + ResolvedView.TranslatedWorldCameraOrigin - Cam, 1), ResolvedView.TranslatedWorldToClip);
return clamp(c.xy/max(c.w, 1.0)*float2(0.5, -0.5) + 0.5, 0.002, 0.998);
"""
PUFF = """
struct Pf { static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); } };
float a = saturate((Time - Birth)/max(Life, 0.01));
float2 p = (UV - 0.5)*2.6; p.y = -p.y;
float px = max(length(ddx(p)), length(ddy(p)));
// a few round lobes; as it dies each shrinks at its own pace, so it breaks up instead of fading
float d = 9.0, lit = 9.0;
[unroll] for (int i = 0; i < 5; ++i) {
    float n = i + Seed*61.0, an = i*1.2566 + Pf::h(n)*0.9;
    float2 c = i == 0 ? 0 : float2(cos(an), 0.8*sin(an))*(0.42 + 0.16*Pf::h(n + 3.1));
    float rad = (i == 0 ? 0.62 : 0.34 + 0.16*Pf::h(n + 7.7))*(1.0 - smoothstep(0.25 + 0.3*Pf::h(n + 1.9), 1.0, a));
    float e = rad > 0.02 ? length(p - c) - rad : 9.0;
    d = min(d, e);
    lit = min(lit, rad > 0.02 ? length(p - c - float2(-0.10, 0.16)) - rad*0.86 : 9.0);
}
// the floor's own lit colour, unless something stands in front of it
float3 base = FloorZ > RootZ - 14.0 && FloorZ < RootZ + 60.0 ? Floor.rgb : float3(0.62, 0.60, 0.57);
base = min(base, 0.9);
float3 cool = float3(0.70, 0.71, 0.82);                          // a shaded side and a thin edge, or it is lost on a floor of its own colour
float edge = max(0.075, 1.3*px);
float3 col = d > -edge ? base*cool*0.72 : (lit < 0.0 ? base*1.3 + 0.07 : base*cool);
return float4(col, smoothstep(px, -px, d)*0.95);
"""

FRAME = """
float3 f = Cam - Centre;
float dist = max(length(f), 1.0);
f /= dist;
float3 r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
float Half = 200.0;
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*2.0*Half;
"""
STREAK_WPO = FRAME + "return Centre + r*p.x + up*p.y - Here;"
STREAK = """
struct St { static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); } };
""" + FRAME + """
float px = max(length(ddx(p)), length(ddy(p)));
float L = length(Flow);
if (L < 1.0 || Amount < 0.01) return 0;
float3 dir = Flow/L;
float3 a1 = normalize(cross(dir, abs(dir.z) > 0.9 ? float3(1,0,0) : float3(0,0,1))), a2 = cross(dir, a1);
float best = 0.0; float3 col = 0;
[loop] for (int i = 0; i < 9; ++i) {
    float life = Time*(3.2 + 1.6*St::h(i + 3.0)) + St::h(i + Seed*50.0)*9.0;
    float k = floor(life), ph = life - k, h1 = St::h(i*3.7 + k*1.3), h2 = St::h(i*5.9 + k*2.1);
    float an = (i + 0.8*h1)/9.0*6.2832;
    float3 A = Centre + (cos(an)*a1 + sin(an)*a2)*25.0*(0.72 + 0.36*h2) - dir*(8.0 + ph*L*0.75);
    float3 Z = A - dir*L*(0.30 + 0.45*h1)*sin(3.14159*min(ph + 0.12, 1.0));
    // both ends on the card's plane, as this camera sees them
    float za = -dot(A - Cam, f), zz = -dot(Z - Cam, f);
    if (za < 40.0) continue;
    if (zz < 40.0) { Z = lerp(A, Z, (za - 40.0)/(za - zz)); zz = 40.0; }
    float2 pa = float2(dot(A - Cam, r), dot(A - Cam, up))*dist/za, pz = float2(dot(Z - Cam, r), dot(Z - Cam, up))*dist/zz;
    float2 e = pz - pa; float t = saturate(dot(p - pa, e)/max(dot(e, e), 0.01));
    float t3 = t*za/max(t*za + (1.0 - t)*zz, 0.01);                 // the same point along the line in the world
    float w = (2.6 + 2.2*h2)*sqrt(Amount)*min(t3*6.0, 1.0)*(1.0 - t3)*dist/lerp(za, zz, t3);
    float o = length(p - pa - e*t);
    float m = smoothstep(px, -px, o - w)*saturate(w/(0.6*px));
    if (m <= best) continue;
    float3 W = lerp(A, Z, t3);
    if (dot(W - Cam, ResolvedView.ViewForward) > SceneZ + 2.0) continue;     // behind the ball, a hat, the floor
    best = m; col = o < w*0.28 ? lerp(Tint, 1.0, 0.7) : Tint;
}
return float4(col, best*0.9);
"""

IMPACT_WPO = "return Delta + (ResolvedView.ViewRight*(UV.x-0.5) - ResolvedView.ViewUp*(UV.y-0.5))*Size - ResolvedView.ViewForward*35;"
IMPACT = """
// one arc on the side the hit throws the ball: quick out, then thins away from its ends. Seen along the hit it is a ring
float2 p = UV*2 - 1;
float px = max(length(ddx(p)), length(ddy(p)));
float2 sd = float2(dot(Dir, ResolvedView.ViewRight), -dot(Dir, ResolvedView.ViewUp));
float len = length(sd), facing = smoothstep(0.2, 0.65, len), r = length(p);
float c = dot(p/max(r, 0.001), sd/max(len, 0.001));
float P = saturate(Progress), left = 1.0 - P;
float open = lerp(0.30, 0.62, P);                                    // the ends draw in
float side = saturate((c - open)/(1.0 - open)), back = saturate((-c - open)/(1.0 - open))*(1.0 - One);
float taper = lerp(0.55, sqrt(max(side, back)), facing);
float R = lerp(0.34, 0.84, 1.0 - pow(left, 4.0));
float th = lerp(0.06, 0.13, Force)*taper*pow(left, 0.7);
float o = abs(r - R + 0.35*th);
float a = smoothstep(px, -px, o - th)*saturate(th/(1.2*px));
float3 body = lerp(float3(1.0, 0.62, 0.12), float3(1.0, 0.27, 0.03), saturate(Force*1.2 - 0.1));
return float4(o < th*0.45 ? float3(1.15, 1.12, 1.05) : body, a*lerp(0.75, 0.95, Force));
"""

SPEED = """
// tapered toon lines that stream out of the point the ball is heading for, at the edges only
float3 col = Scene.rgb;
if (Intensity <= 0.02) return col;
float z = dot(Flow, ResolvedView.ViewForward);
float2 to = float2(dot(Flow, ResolvedView.ViewRight), -dot(Flow, ResolvedView.ViewUp))*sign(z + 0.0001)/max(abs(z), 0.5);
float asp = Size.x/max(Size.y, 1.0);
float2 scr = (UV - 0.5)*float2(asp, 1.0), c = scr - clamp(to*0.35, -0.28, 0.28);
float r = length(c), a = (atan2(c.y, c.x)/6.2831853 + 0.5)*Count, seg = floor(a);
float rate = 5.0 + 3.0*frac(sin(seg*3.17)*91.7), life = Time*rate + frac(sin(seg*7.31)*47.3)*5.0, k = floor(life), ph = life - k;
float h1 = frac(sin(seg*12.9898 + k*78.233)*43758.5453), h2 = frac(sin(seg*39.3468 + k*11.135)*24634.6345), h3 = frac(sin(seg*73.156 + k*52.235)*13758.937);
if (h1 > 0.10 + 0.55*Intensity*Intensity) return col;
// each line runs outward through its short life, instead of flickering in place
float edge = length(scr/float2(asp, 1.0))*1.41;                       // 0 in the middle of the screen, 1 in the corner
float from = lerp(0.72, 0.46, Intensity) + 0.16*h2 + 0.22*ph;
float run = saturate((edge - from)/0.4);
float w = 0.24*(0.6 + 0.6*h3)*run*sin(3.14159*ph), o = abs(frac(a) - 0.5 - (h3 - 0.5)*0.4), px = Count/(6.2831853*max(r, 0.05)*Size.y);
float m = smoothstep(px, -px, o - w)*saturate(w/px)*step(0.001, run);
return lerp(col, Tint.rgb, saturate(m*MaxOpacity*saturate(Intensity*1.6)));
"""


def material(path, build, **props):
    folder, name = path.rsplit('/', 1)
    mat = u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    for k, v in props.items(): mat.set_editor_property(k, v)
    M.delete_all_material_expressions(mat)

    def node(cls, x=-900, y=0, **attrs):
        e = M.create_material_expression(mat, getattr(u, 'MaterialExpression' + cls), x, y)
        for k, v in attrs.items(): e.set_editor_property(k, v)
        return e

    def join(a, b, pin=''): assert M.connect_material_expressions(a, '', b, pin), (path, pin)

    def custom(code, out, srcs, y, desc):
        ins = []
        for k in srcs:
            i = u.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
        c = node('Custom', -500, y, inputs=ins, code=code, output_type=out, description=desc)
        for k, e in srcs.items(): join(e, c, k)
        return c

    def vec(parts, y):
        a, b = node('AppendVector', -1000, y), node('AppendVector', -850, y)
        join(parts[0], a, 'A'); join(parts[1], a, 'B'); join(a, b, 'A'); join(parts[2], b, 'B')
        return b

    def split(body):
        for rgb, pin in ((True, MP.MP_EMISSIVE_COLOR), (False, MP.MP_OPACITY)):
            m = node('ComponentMask', -250, 0 if rgb else 200, r=rgb, g=rgb, b=rgb, a=not rgb); join(body, m)
            assert M.connect_material_property(m, '', pin), pin
    build(node, join, custom, vec, split)
    M.recompile_material(mat); E.save_loaded_asset(mat, False)
    return mat


PS = u.MaterialPositionTransformSource
CARD = dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True,
            translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF)
NOOFF = dict(world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)


def puff(node, join, custom, vec, split):
    zero = node('Constant3Vector', -1500, 700)
    root = node('TransformPosition', -1300, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_INSTANCE, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, root)
    d = [node('PerInstanceCustomData', -1500, 110*i, data_index=i, const_default_value=v) for i, v in enumerate((-100.0, 0.5, 14.0, 0.3, 0.0, 0.0, 0.0))]
    birth, life, size, seed = d[:4]
    uv, cam, time = node('TextureCoordinate', -1500, -300), node('CameraPositionWS', -1300, 1000), node('Time', -1500, -200)
    w = custom(PUFF_WPO, OT.CMOT_FLOAT3, dict(UV=uv, Time=time, Birth=birth, Life=life, Size=size, Root=root, Drift=vec(d[4:], 500), Here=node('WorldPosition', -1300, 850, **NOOFF)), 800, 'Drift and face the camera')
    assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
    at = custom(PUFF_UV, OT.CMOT_FLOAT2, dict(Root=root, Cam=cam), 1200, 'Floor under the puff, on screen')
    floor, fz = node('SceneColor', -700, 300), node('SceneDepth', -700, 420)
    join(at, floor); join(at, fz)
    rz = custom(NEAR + 'return dot(at - Cam, ResolvedView.ViewForward);', OT.CMOT_FLOAT1, dict(Root=root, Cam=cam), 1400, 'How far the floor should be')
    split(custom(PUFF, OT.CMOT_FLOAT4, dict(UV=uv, Time=time, Birth=birth, Life=life, Seed=seed, Floor=floor, FloorZ=fz, RootZ=rz), 0, 'Toon puff'))


def streaks(node, join, custom, vec, split):
    zero = node('Constant3Vector', -1500, 700)
    centre = node('TransformPosition', -1300, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, centre)
    d = [node('ScalarParameter', -1500, 110*i, parameter_name=n, use_custom_primitive_data=True, primitive_data_index=i, default_value=v)
         for i, (n, v) in enumerate((('Amount', 0.0), ('FlowX', 0.0), ('FlowY', 0.0), ('FlowZ', 0.0), ('TintR', 1.0), ('TintG', 1.0), ('TintB', 1.0), ('Seed', 0.3)))]
    base = dict(UV=node('TextureCoordinate', -1500, -300), Centre=centre, Cam=node('CameraPositionWS', -1300, 1000))
    w = custom(STREAK_WPO, OT.CMOT_FLOAT3, dict(Here=node('WorldPosition', -1300, 850, **NOOFF), **base), 800, 'Face the camera')
    assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
    split(custom(STREAK, OT.CMOT_FLOAT4, dict(Time=node('Time', -1500, -200), Amount=d[0], Flow=vec(d[1:4], 200), Tint=vec(d[4:7], 500), Seed=d[7],
                                              SceneZ=node('SceneDepth', -1300, 1150), **base), 0, 'Wind streaks'))


def impact(node, join, custom, vec, split):
    p = {k: node('ScalarParameter', -1100, 110*i, parameter_name=k, default_value=v) for i, (k, v) in enumerate((('Progress', 0.35), ('Force', 0.6), ('OneSided', 1.0), ('Size', 110.0)))}
    way, uv = node('VectorParameter', -1100, 500, parameter_name='Direction', default_value=u.LinearColor(0, 1, 0, 0)), node('TextureCoordinate', -1100, -200)
    here, obj, delta = node('WorldPosition', -1100, 800, **NOOFF), node('ObjectPositionWS', -1100, 950), node('Subtract', -800, 850)
    join(obj, delta, 'A'); join(here, delta, 'B')
    w = custom(IMPACT_WPO, OT.CMOT_FLOAT3, dict(Delta=delta, UV=uv, Size=p['Size']), 800, 'Face the camera')
    assert M.connect_material_property(w, '', MP.MP_WORLD_POSITION_OFFSET)
    split(custom(IMPACT, OT.CMOT_FLOAT4, dict(UV=uv, Dir=way, Progress=p['Progress'], Force=p['Force'], One=p['OneSided']), 0, 'Force arc'))


def speed(node, join, custom, vec, split):
    p = {k: node('ScalarParameter', -1100, 110*i, parameter_name=n, default_value=v) for i, (k, n, v) in enumerate((('Intensity', 'Intensity', 0.0), ('Count', 'LineCount', 84.0), ('MaxOpacity', 'MaxOpacity', 0.5)))}
    size = custom('return ResolvedView.ViewSizeAndInvSize.xy;', OT.CMOT_FLOAT2, {}, 600, 'View size')
    c = custom(SPEED, OT.CMOT_FLOAT3, dict(Scene=node('SceneTexture', -1100, -300, scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0),
        UV=custom('return GetViewportUV(Parameters);', OT.CMOT_FLOAT2, {}, 700, 'Screen'), Size=size, Time=node('Time', -1100, 350),
        Tint=node('VectorParameter', -1100, 450, parameter_name='Tint', default_value=u.LinearColor(1, 1, 1, 1)),
        Flow=node('VectorParameter', -1100, 650, parameter_name='Flow', default_value=u.LinearColor(0, 0, 0, 0)), **p), 0, 'Speed lines')
    assert M.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR)


sl_was = u.load_asset(B + 'Speed/M_SpeedLines')
old = {n: M.get_material_default_scalar_parameter_value(sl_was, n) for n in ('LineCount', 'MaxOpacity')}
puff_mat = material(R + 'M_BallPuff', puff, **CARD, used_with_instanced_static_meshes=True)
streak_mat = material(R + 'M_BoostStreaks', streaks, **CARD, disable_depth_test=True)
material(B + 'Bounce/M_ImpactSprite', impact, **CARD)
material(B + 'Speed/M_SpeedLines', speed)


def card(name, ext):
    if not E.does_asset_exist(R + name): E.duplicate_asset('/Engine/BasicShapes/Plane', R + name)
    m = u.load_asset(R + name)
    for k in ('positive_bounds_extension', 'negative_bounds_extension'): m.set_editor_property(k, u.Vector(ext, ext, ext))
    E.save_loaded_asset(m, False)
    return m


puff_card, streak_card = card('SM_PuffCard', 20000), card('SM_StreakCard', 220)
path = R + 'BP_BallFX'
if not E.does_asset_exist(path):
    fac = u.BlueprintFactory(); fac.set_editor_property('parent_class', u.Actor)
    u.AssetToolsHelpers.get_asset_tools().create_asset('BP_BallFX', R[:-1], u.Blueprint, fac)
bp = u.load_asset(path)
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary


def names():
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


if 'Puffs' not in names():
    h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names()['DefaultSceneRoot'][0], new_class=u.InstancedStaticMeshComponent, blueprint_context=bp))
    sub.rename_subobject(h, u.Text('Puffs'))
o = names()['Puffs'][1]
o.set_static_mesh(puff_card); o.set_material(0, puff_mat); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for k, v in dict(cast_shadow=False, receives_decals=False, num_custom_data_floats=7).items(): o.set_editor_property(k, v)
for v, kind in dict(Next='int', Fill='int').items(): lib.add_member_variable(bp, v, lib.get_basic_type_by_name(kind))
lib.compile_blueprint(bp)
I_, K_ = '`InstancedStaticMeshComponent.', '`KismetMathLibrary.'
data = '\n'.join('  (%sSetCustomDataValue` (`self.Puffs`) (`self.Next`) %d %s %s)' % (I_, i, v, 'true' if i == 6 else 'false') for i, v in enumerate(
    ('(`GameplayStatics.GetTimeSeconds`)', 'Life', 'Size', '(%sRandomFloat`)' % K_, '(.x Drift)', '(.y Drift)', '(.z Drift)')))
text = '''(event `self.ReceiveBeginPlay`
  ; every puff exists from the start, dead (born at -100): dropping one only moves the oldest
  (while (< (`self.Fill`) %(n)d)
    (%(I)sAddInstance` (`self.Puffs`) (%(K)sMakeTransform` (0.0 0.0 0.0)) false)
    (set `self.Fill` (+ (`self.Fill`) 1))))

(event `Puff`
  (params (Where :type "Vector Structure") (Drift :type "Vector Structure") (Size :type "Float (double-precision)") (Life :type "Float (double-precision)"))
  ; one puff on this machine: the material moves and draws it from here on
  (%(I)sUpdateInstanceTransform` (`self.Puffs`) (`self.Next`) (%(K)sMakeTransform` Where) true false true)
%(d)s
  (set `self.Next` (mod (+ (`self.Next`) 1) %(n)d)))''' % dict(I=I_, K=K_, n=POOL, d=data)
r = await call_tool(DSL + '.Write', assetPath=path, dsl=text)
lib.compile_blueprint(bp)
back = await call_tool(DSL + '.Read', assetPath=path)
stats = {m.get_name(): str(M.get_statistics(m).num_pixel_shader_instructions) for m in (puff_mat, streak_mat)}
dict(old=old, saved=E.save_loaded_asset(bp, False), warn=str(r['warnings']), stats=stats, dsl=back['dsl'])
