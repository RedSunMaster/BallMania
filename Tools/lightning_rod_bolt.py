"""Lightning Rod's bolt (22 December 2026), drawn live by two materials instead of stretched meshes. Run with no PIE:

    python Tools/mp_test/run.py Tools/lightning_rod_bolt.py

BP_LR_Bolt.BoltCard (M_LR_Bolt): an upright card facing the camera round its vertical axis. A thin leader races down over
the 0.3 s lock and touches the ball exactly at the strike; then a forked bolt from moving noise, one flicker into a new
shape at 0.11 s, and a break-up by 0.5 s, with a flash and droplets at the foot.
BP_LR_Bolt.Mark (M_LR_BoltMark): a decal, so it follows the hills: cracks shoot out, glow and cool, over a soft scorch.
BP_LR_Ball.RodMarker (M_LR_RodMark): the bolt sign over the highest ball, filling with the charge, buzzing near the end, pink
for the last strike. Custom primitive data: 0 charge 0..1, 1 last strike. lightning_rod_effects.py feeds it.
BoltCard custom primitive data: 0 seconds since the strike, 1 seed, 2 power (1.6 for the last strike).
"""
R = '/Game/BallMania/Minigames/LightningRod/'
SRC = 'G:/Documents/Projects/BallMania/Saved/LightningRod/bolt/before/'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not L.is_in_play_in_editor(), 'stop PIE first'

NOISE = """
struct Zz {
    static float h(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }
    // whole-number hash: a sine hash rounds differently either side of a joint, which tears the bolt sideways there
    static float hi(int i) { uint n = uint(i)*747796405u + 2891336453u; n = ((n >> ((n >> 28u) + 4u)) ^ n)*277803737u; return float(((n >> 22u) ^ n) & 0xFFFFu)/65535.0; }
    static float zig(float x) { float b = floor(x); return lerp(hi(int(b)), hi(int(b) + 1), x - b); }
    // how far sideways the bolt is at height y (metres above the ball): still at the foot, wild higher up
    static float path(float y, float s) {
        float e = 1.0 - exp(-max(y + 0.25, 0.0)*0.8);
        return e*((zig(y*0.42 + s) - 0.5)*2.6 + (zig(y*1.35 + s*3.1) - 0.5)*1.1 + (zig(y*4.1 + s*7.7) - 0.5)*0.42);
    }
};
"""
FRAME = """
float3 c = Cam - Centre;
float dist = max(length(c), 1.0);
float3 r = cross(float3(0,0,1), c/dist);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float Tall = 32.0;
float2 p = float2((UV.x - 0.5)*9.0, lerp(Tall, -1.4, UV.y));
"""
WPO = FRAME + """
float3 at = Centre + (r*p.x + float3(0,0,1)*p.y)*100.0;
return at + (Cam - at)*min(65.0, 0.5*dist)/dist - Here;
"""
BOLT = NOISE + FRAME + """
float px = max(length(ddx(p)), length(ddy(p)));
float s = Seed*50.0 + (Dt < 0.11 ? 0.0 : 17.3);
float3 col = 0; float alpha = 0.0;
float best = -9.0, wide = 0.0;                    // how deep inside the nearest strand, and that strand's half width
bool pre = Dt < 0.0;
float w = pre ? 0.028 : 0.095*Power*(Dt < 0.11 ? 1.0 - 0.35*Dt/0.11 : 0.8*saturate(1.0 - (Dt - 0.11)/0.39));
w = max(w, 2.2*px);
float front = pre ? lerp(Tall, -0.25, saturate(1.0 + Dt/0.3)) : -0.25;
float y = p.y;
if (y > front && Dt < 0.5) {
    float slope = (Zz::path(y + 0.04, s) - Zz::path(y - 0.04, s))/0.08;
    float mw = w*lerp(1.0, 0.72, saturate(y/12.0));
    best = mw - abs(p.x - Zz::path(y, s))/sqrt(1.0 + slope*slope);
    wide = mw;
    if (!pre) [loop] for (int j = 0; j < 9; ++j) {
        float a = Zz::h(j*3.7 + s), b = Zz::h(j*5.9 + s);
        float yj = 1.1 + 2.4*j + 1.8*a, len = min(1.2 + 2.2*b, yj - 0.5), run = yj - y;
        if (run <= 0.0 || run >= len) continue;
        float side = Zz::h(j*8.3 + s) < 0.5 ? -1.0 : 1.0, lean = 0.45 + 0.75*a;
        float x = Zz::path(yj, s) + side*lean*run + ((Zz::zig(run*2.6 + j*9.0 + s) - 0.5)*0.75 + (Zz::zig(run*6.5 + j*4.0 + s) - 0.5)*0.25)*saturate(run*2.5);
        float fw = w*0.6*(1.0 - run/len);
        float v = fw - abs(p.x - x)/sqrt(1.0 + lean*lean);
        if (v > best) { best = v; wide = fw; }
    }
}
// breaking up at the end: pieces go out one by one
float lit = Dt < 0.22 ? 1.0 : step(saturate((Dt - 0.22)/0.27), Zz::zig(y*1.6 + s*1.7)*0.98);
if (best > -8.0) {
    float edge = max(pre ? 0.03 : 0.05*sqrt(Power), 1.2*px)*saturate(wide/(0.3*w));   // forks end in a point
    float glow = pre ? 0.0 : 0.38*exp(min(best, 0.0)*3.2/Power)*saturate(1.0 - Dt/0.3);
    col = Edge.rgb; alpha = glow;
    if (best > -edge) { col = best > wide*0.35 ? 1.5 : (best > 0.0 ? Body.rgb : Edge.rgb); alpha = 1.0; }
    alpha *= lit;
}
// the flash where it lands
if (Dt >= 0.0 && Dt < 0.17) {
    float2 q = p + float2(0.0, 0.1);
    float ang = atan2(q.x, q.y)/6.2832 + 0.5, cell = ang*9.0, k = floor(cell), f = abs(frac(cell) - 0.5)*2.0;
    float R = Power*(0.42 + (0.25 + 0.6*Zz::h(k + s))*(1.0 - f)*(1.0 - f))*(1.0 - 0.8*Dt/0.17), a = length(q);
    if (a < R + 0.05) { col = a < R*0.7 ? 1.5 : (a < R - 0.05 ? Body.rgb : Edge.rgb); alpha = 1.0; }
}
// droplets of light thrown up from the foot
if (Dt >= 0.0) [loop] for (int i = 0; i < 9; ++i) {
    float a = (Zz::h(i + Seed*90.0) - 0.5)*2.6, v = (3.6 + 3.6*Zz::h(i*2.7 + Seed*70.0))*sqrt(Power);
    float2 vel = float2(sin(a), cos(a))*v, at = vel*Dt + float2(0.0, -5.5*Dt*Dt);
    vel.y -= 11.0*Dt;
    float2 n = vel/max(length(vel), 0.01), q = p - at;
    float size = 0.06*sqrt(Power)*saturate(1.0 - Dt/0.6)*step(0.05, Dt);
    float d = abs(dot(q, n))*0.38 + abs(dot(q, float2(n.y, -n.x)));
    if (size > 0.004 && d < size + 0.03) { col = d < size*0.45 ? 1.5 : (d < size ? Body.rgb : Edge.rgb); alpha = 1.0; }
}
return float4(col, alpha);
"""
MARK = NOISE + """
float2 q = (UV - 0.5)*2.0;
float r = length(q), ang = atan2(q.y, q.x), s = Seed*50.0;
float px = max(length(ddx(q)), length(ddy(q)));
float reach = 1.0 - pow(1.0 - saturate(Dt/0.12), 3.0), heat = saturate(1.0 - (Dt - 0.1)/1.1);
float vein = -1.0;
[loop] for (int j = 0; j < 9; ++j) {
    float a = (j + 0.75*Zz::h(j + s))*6.2832/9.0, len = (0.5 + 0.45*Zz::h(j*3.3 + s))*reach;
    float2 d = float2(cos(a), sin(a)), n = float2(-d.y, d.x);
    float along = dot(q, d);
    if (along <= 0.0 || along >= len) continue;
    float w = 0.052*(1.0 - along/max(len, 0.01)) + 0.004;
    float off = (Zz::zig(along*8.0 + j*7.0 + s) - 0.5)*0.24*saturate(along*5.0);
    vein = max(vein, 1.0 - abs(dot(q, n) - off)/w);
    // a side crack
    float t = along - len*0.4, side = Zz::h(j*6.1 + s) < 0.5 ? -1.0 : 1.0;
    float base = (Zz::zig(len*0.4*8.0 + j*7.0 + s) - 0.5)*0.24;
    if (t > 0.0 && t < len*0.35) vein = max(vein, 1.0 - abs(dot(q, n) - base - side*t*0.8)/(0.03*(1.0 - t/(len*0.35)) + 0.002));
}
float rim = 0.17 + 0.11*Zz::zig((ang/6.2832 + 0.5)*16.0 + s);
float dark = 0.55*smoothstep(rim*2.0, rim*0.5, r)*reach;
float fade = saturate((4.0 - Dt)/1.4);
float3 col = Edge.rgb*0.10; float alpha = dark;
if (vein > 0.0) {
    float3 hot = vein > 0.45 ? lerp(Body.rgb, 1.5, heat*heat) : Edge.rgb;
    col = lerp(Edge.rgb*0.16, hot, saturate(heat*1.6)); alpha = lerp(0.75, 1.0, heat);
}
// the shock wave, hugging the slope
float g = saturate(Dt/0.42), at = 0.12 + 0.82*(1.0 - pow(1.0 - g, 2.5)), th = 0.055*(1.0 - g);
float o = abs(r - at);
if (g < 1.0 && o < th + 0.012) { col = o < th*0.4 ? 1.5 : Edge.rgb; alpha = 1.0; }
return float4(col, alpha*fade*step(r, 0.99));
"""
SIGN_FRAME = """
float3 c = Cam - Centre;
float dist = max(length(c), 1.0);
float3 f = c/dist, r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
float2 p = float2(UV.x - 0.5, 0.5 - UV.y)*3.2;
float near = saturate((Charge - 0.8)*5.0);
"""
# bigger with distance, so everyone can see who is highest
SIGN_WPO = SIGN_FRAME + """
float size = 30.0*clamp(dist/1400.0, 1.0, 2.2)*(1.0 + 0.10*near*sin(Time*38.0));
float3 at = Centre + (r*p.x + up*p.y)*size;
return at + (Cam - at)*min(65.0, 0.5*dist)/dist - Here;
"""
SIGN = NOISE + SIGN_FRAME + """
float px = max(length(ddx(p)), length(ddy(p)));
float2 v[6] = { float2(0.24,1.0), float2(-0.62,-0.14), float2(-0.06,-0.14), float2(-0.24,-1.0), float2(0.62,0.2), float2(0.08,0.2) };
float d = dot(p - v[0], p - v[0]), sgn = 1.0;
[loop] for (int i = 0; i < 6; ++i) {
    int j = i == 0 ? 5 : i - 1;
    float2 e = v[j] - v[i], q = p - v[i], b = q - e*saturate(dot(q, e)/dot(e, e));
    d = min(d, dot(b, b));
    bool3 k = bool3(p.y >= v[i].y, p.y < v[j].y, e.x*q.y > e.y*q.x);
    if (all(k) || !any(k)) sgn = -sgn;
}
d = sgn*sqrt(d) - 0.05;
float rim = max(0.13, 2.0*px);
float level = lerp(-1.1, 1.15, saturate(Charge)) + (Zz::zig(p.x*5.0 + floor(Time*9.0)*3.0) - 0.5)*0.22;
float3 full = lerp(float3(1.0, 0.62, 0.03), float3(1.0, 0.05, 0.25), Last);
if (near > 0.0 && frac(Time*9.0) < 0.5*near) full = 1.5;
float3 col = p.y < level - 0.12 ? full : (p.y < level ? 1.5 : Edge.rgb*0.35);
if (d > 0.0) col = Edge.rgb*0.55;
return float4(col, smoothstep(px, -px, d - rim));
"""
BODY, EDGE = (1.0, 0.9, 0.38), (0.24, 0.02, 0.95)


def material(name, build):
    mat = u.load_asset(R + name) if E.does_asset_exist(R + name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name, R[:-1], u.Material, u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)

    def node(cls, x, y, **attrs):
        e = M.create_material_expression(mat, getattr(u, 'MaterialExpression' + cls), x, y)
        for k, v in attrs.items(): e.set_editor_property(k, v)
        return e

    def join(a, b, pin=''): assert M.connect_material_expressions(a, '', b, pin), pin

    def custom(code, out, srcs, y, desc):
        ins = []
        for k in srcs:
            i = u.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
        c = node('Custom', -600, y, inputs=ins, code=code, output_type=out, description=desc)
        for k, e in srcs.items(): join(e, c, k)
        return c
    cols = {k: node('VectorParameter', -1500, 220*i, parameter_name=k, default_value=u.LinearColor(*c, 1)) for i, (k, c) in enumerate((('Body', BODY), ('Edge', EDGE)))}
    body = build(mat, node, join, custom, cols)
    for rgb, pin in ((True, u.MaterialProperty.MP_EMISSIVE_COLOR), (False, u.MaterialProperty.MP_OPACITY)):
        m = node('ComponentMask', -300, 0 if rgb else 200, r=rgb, g=rgb, b=rgb, a=not rgb); join(body, m)
        assert M.connect_material_property(m, '', pin), pin
        # a decal's glow alone comes out black in this look, so its colour goes in the base colour too
        if rgb and name == 'M_LR_BoltMark': assert M.connect_material_property(m, '', u.MaterialProperty.MP_BASE_COLOR)
    M.recompile_material(mat); E.save_loaded_asset(mat, False)
    return mat


def bolt(mat, node, join, custom, cols):
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True,
                     translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items(): mat.set_editor_property(k, v)
    PS = u.MaterialPositionTransformSource
    zero = node('Constant3Vector', -1300, 700)
    centre = node('TransformPosition', -1100, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, centre)
    here = node('WorldPosition', -1100, 850, world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    base = dict(UV=node('TextureCoordinate', -1100, -300), Centre=centre, Cam=node('CameraPositionWS', -1100, 1000))
    cpd = {k: node('ScalarParameter', -1100, 110*i, parameter_name=k, use_custom_primitive_data=True, primitive_data_index=i, default_value=v)
           for i, (k, v) in enumerate((('Dt', 0.05), ('Seed', 0.3), ('Power', 1.0)))}
    w = custom(WPO, u.CustomMaterialOutputType.CMOT_FLOAT3, dict(Here=here, **base), 800, 'Upright card')
    assert M.connect_material_property(w, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    return custom(BOLT, u.CustomMaterialOutputType.CMOT_FLOAT4, dict(**base, **cpd, **cols), 0, 'Bolt')


def mark(mat, node, join, custom, cols):
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, material_domain=u.MaterialDomain.MD_DEFERRED_DECAL).items(): mat.set_editor_property(k, v)
    par = {k: node('ScalarParameter', -1100, 110*i, parameter_name=k, default_value=v) for i, (k, v) in enumerate((('Dt', 0.05), ('Seed', 0.3)))}
    return custom(MARK, u.CustomMaterialOutputType.CMOT_FLOAT4, dict(UV=node('TextureCoordinate', -1100, -300), **par, **cols), 0, 'Cracks')


def sign(mat, node, join, custom, cols):
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True,
                     translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items(): mat.set_editor_property(k, v)
    PS = u.MaterialPositionTransformSource
    zero = node('Constant3Vector', -1300, 700)
    centre = node('TransformPosition', -1100, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(zero, centre)
    here = node('WorldPosition', -1100, 850, world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    charge, last = (node('ScalarParameter', -1100, 110*i, parameter_name=k, use_custom_primitive_data=True, primitive_data_index=i, default_value=v) for i, (k, v) in enumerate((('Charge', 0.6), ('Last', 0.0))))
    base = dict(UV=node('TextureCoordinate', -1100, -300), Centre=centre, Cam=node('CameraPositionWS', -1100, 1000), Time=node('Time', -1100, 300), Charge=charge)
    w = custom(SIGN_WPO, u.CustomMaterialOutputType.CMOT_FLOAT3, dict(Here=here, **base), 800, 'Face the camera')
    assert M.connect_material_property(w, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    return custom(SIGN, u.CustomMaterialOutputType.CMOT_FLOAT4, dict(**base, Last=last, Edge=cols['Edge']), 0, 'Bolt sign')


sign_mat = material('M_LR_RodMark', sign)
bolt_mat, mark_mat = material('M_LR_Bolt', bolt), material('M_LR_BoltMark', mark)
path = R + 'SM_LR_BoltCard'
if not E.does_asset_exist(path): E.duplicate_asset('/Engine/BasicShapes/Plane', path)
mesh = u.load_asset(path)
mesh.set_editor_property('positive_bounds_extension', u.Vector(420, 420, 3250)); mesh.set_editor_property('negative_bounds_extension', u.Vector(420, 420, 150))
E.save_loaded_asset(mesh, False)

bp = u.load_asset(R + 'BP_LR_Bolt')
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary


def names():
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


for n, cls in (('BoltCard', u.StaticMeshComponent), ('Mark', u.DecalComponent)):
    if n not in names():
        h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names()['DefaultSceneRoot'][0], new_class=cls, blueprint_context=bp))
        sub.rename_subobject(h, u.Text(n))
have = names()
o = have['BoltCard'][1]
o.set_static_mesh(mesh); o.set_material(0, bolt_mat); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for k, v in dict(cast_shadow=False, receives_decals=False).items(): o.set_editor_property(k, v)
o = have['Mark'][1]
for k, v in dict(decal_material=mark_mat, decal_size=u.Vector(110, 190, 190), hidden_in_game=True).items(): o.set_editor_property(k, v)
have['FlashLight'][1].set_editor_property('light_color', u.Color(r=226, g=214, b=255, a=255))
for v, kind in dict(Power='real', Seed='real').items(): lib.add_member_variable(bp, v, lib.get_basic_type_by_name(kind))
lib.add_member_variable(bp, 'MarkMID', lib.get_object_reference_type(u.MaterialInstanceDynamic))
lib.compile_blueprint(bp)

b = open(SRC + 'BP_LR_Bolt.bp', encoding='utf-8').read()


def entry(name):
    a = b.index('(event `%s`' % name); e = b.find('\n(', a + 1)
    return b[a:e if e > 0 else None].rstrip()


def between(t, a, z, new):
    i = t.index(a); j = t.index(z, i)
    return t[:i] + new + t[j:]


fire = entry('Fire')
fire = between(fire, '  (`SceneComponent.K2_SetRelativeRotation` (`self.Branch1`)', '  (bind (_bblockinghit', '')
fire = between(fire, '    (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Scorch`)', '  (`GameplayStatics.PlaySound2D` "/Game/BallMania/Audio/S_Storm_Thunder', '''    (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Mark`) _impactpoint (`KismetMathLibrary.MakeRotFromX` (* _impactnormal -1.0)) false false)
    (`SceneComponent.SetWorldScale3D` (`self.Mark`) (`KismetMathLibrary.MakeVector` 1.0 (`KismetMathLibrary.Sqrt` (`self.Power`)) (`KismetMathLibrary.Sqrt` (`self.Power`))))
    (`SceneComponent.SetHiddenInGame` (`self.Mark`) false false)
    ; on a lift the cracks ride with it
    (`SceneComponent.K2_AttachToComponent` (`self.Mark`) _hitcomponent "None" "KeepWorld" "KeepWorld" "KeepWorld" false))
''')
arm = entry('Arm')
arm = between(arm, '  (set `self.BoltYaw`', '  (`LocalLightComponent.SetAttenuationRadius`', '''  (set `self.Seed` (`KismetMathLibrary.RandomFloat`))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.BoltCard`) 1 (`self.Seed`))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.BoltCard`) 2 (`self.Power`))
  (bind _mid (`DecalComponent.CreateDynamicMaterialInstance` (`self.Mark`)))
  (set `self.MarkMID` _mid)
  (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.MarkMID`) "Seed" (`self.Seed`))
''')
animate = '''(event `Animate`
  (params (Dt :type "Float (double-precision)") (Now :type "Float (double-precision)"))
  ; both materials draw themselves from the seconds since the strike (below 0: the leader is still on its way down)
  (if (and (not (`self.bFired`)) (`KismetSystemLibrary.IsValid` (`self.Target`)))
    (`self.K2_SetActorLocation` (`self.K2_GetActorLocation` (`self.Target`))))
  (if (and (>= Dt 0.0) (not (`self.bFired`)))
    (`self.Fire`))
  (`SceneComponent.SetHiddenInGame` (`self.BoltCard`) (> Dt 0.62) false)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.BoltCard`) 0 Dt)
  (if (`KismetSystemLibrary.IsValid` (`self.MarkMID`))
    (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.MarkMID`) "Dt" Dt))
  ; the light dips as the bolt flickers into its second shape
  (bind _left (`KismetMathLibrary.FClamp` (- 1.0 (/ Dt 0.45)) 0.0 1.0))
  (`LightComponent.SetIntensity` (`self.FlashLight`) (`KismetMathLibrary.SelectFloat` 1500.0 (* (* 130000.0 (`self.Power`)) (* (* _left _left) (`KismetMathLibrary.SelectFloat` 0.35 1.0 (and (> Dt 0.08) (< Dt 0.12))))) (< Dt 0.0)))
  (if (> Dt 4.1)
    (`self.K2_DestroyActor`)))'''
begin = '(event `self.ReceiveBeginPlay`\n  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.BoltCard`) 0 -1.0))'
r = await call_tool(DSL + '.Write', assetPath=R + 'BP_LR_Bolt', dsl='\n\n'.join((begin, arm, fire, animate, '(event `Zaps` :!delete)')))
lib.compile_blueprint(bp)
have = names()
gone = [have[n][0] for n in ('BoltMesh', 'Branch1', 'Branch2', 'Shock', 'Scorch', 'Zap1', 'Zap2', 'Zap3') if n in have]
if gone: sub.delete_subobjects(have['DefaultSceneRoot'][0], gone, bp)
lib.compile_blueprint(bp)
ball = bp = u.load_asset(R + 'BP_LR_Ball')
o = names()['RodMarker'][1]
was = (o.static_mesh.get_name(), str(o.relative_location), str(o.relative_scale3d))
o.set_static_mesh(u.load_asset(R + 'SM_LR_FxCard')); o.set_material(0, sign_mat)
for k, v in dict(cast_shadow=False, receives_decals=False, relative_scale3d=u.Vector(1, 1, 1)).items(): o.set_editor_property(k, v)
lib.compile_blueprint(ball); E.save_loaded_asset(ball, False)
bp = u.load_asset(R + 'BP_LR_Bolt')
dict(marker=was, saved=E.save_loaded_asset(bp, False), comps=sorted(names()), dsl=str(gp(r, 'warnings') if not isinstance(r, dict) else r.get('warnings')))
