"""Lightning Rod effects for the payday rules (22 December 2026). Run with no PIE, after lightning_rod_payday.py:

    python Tools/mp_test/run.py Tools/lightning_rod_effects.py

One camera-facing card per ball (BP_LR_Ball.FxCard, M_LR_BallFX) draws both ball effects: electricity round the live
outline of the highest ball and its hat, growing with the charge, and the payday burst on every ball that is paid. The
outline search is Shade Parade's (shade_parade_fire.OUTLINE), so any hat works. All of it is worked out on each machine
from the storm times and pay bands the game state already replicates: nothing new goes over the network.
A struck ball crackles too, for as long as it is stunned. Also: the bar turns pink with a x2 beside it for the last charge.
The bolt itself is Tools/lightning_rod_bolt.py.

Custom primitive data: 5 charge (0 off, 1 full, more for the jump to a new ball), 6 seed, 7 a hat shows, 14 stencil number,
15 and 16 hat height and half width in ball radii, 17 burst age 0..1, 18..20 burst colour, 21 burst size.
"""
B_ = '/Game/BallMania/'
R = B_ + 'Minigames/LightningRod/'
W = B_ + 'UI/Widgets/'
SRC = 'G:/Documents/Projects/BallMania/Saved/LightningRod/effects/before/'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not L.is_in_play_in_editor(), 'stop PIE first'
fire = {}; exec(open('G:/Documents/Projects/BallMania/Tools/shade_parade_fire.py', encoding='utf-8').read(), fire)

BOX = """
bool hat = HatOn > 0.5;
bool burst = Age >= 0.0 && Age < 1.0;
float2 lo = -1.6, hi = 1.6, tip = 0;
if (hat) {
    tip = float2(dot(HatUp, r), dot(HatUp, up));
    float2 edge = tip*HatTop;
    lo = min(lo, edge - HatWide - 0.6);
    hi = max(hi, edge + HatWide + 0.6);
}
if (burst) { float far = 1.8 + 3.0*Size; lo = min(lo, -far); hi = max(hi, far); }
float2 p = lerp(float2(lo.x, hi.y), float2(hi.x, lo.y), UV);
"""
# facing the camera and a little nearer to it than the ball, along the same lines of sight, so a slope doesn't cut it
WPO = fire['FRAME'] + BOX + """
float3 at = Centre + (r*p.x + up*p.y) * Radius * grow;
float k = min(65.0, 0.5*dist)/dist;
return at + (Cam - at)*k - Here;
"""
FX = """
struct Fx {
    static float h2(float2 c) { return frac(sin(dot(c, float2(127.1, 311.7)) + 11.7)*43758.5453); }
    // straight lines between random heights: zigzags, not waves
    static float zig(float2 q) {
        float2 b = floor(q), f = q - b;
        return lerp(lerp(h2(b), h2(b + float2(1,0)), f.x), lerp(h2(b + float2(0,1)), h2(b + 1.0), f.x), f.y);
    }
};
""" + fire['FRAME'] + BOX + """
float px = max(length(ddx(p)), length(ddy(p)));
float away = length(p), d = away - 1.0, shut = d < 0.0 ? 0.0 : 1.0;
float2 root = p/max(away, 0.0001);
float3 col = 0; float alpha = 0.0;
if (hat) {
    Outline o;
    o.init(Centre - Cam, r*Radius*grow, up*Radius*grow, StencilId);
    o.flow = float2(0, 1);
    float2 mid = tip*(0.5*HatTop + 0.25);
    if (Charge > 0.0 && length(p - mid) < length(float2(HatWide, 0.5*HatTop)) + 0.9) {
        float2 at = p;
        float dh = o.nearest(p, 0.6, px, at);
        if (dh <= 0.0) shut = 0.0;
        if (dh < d) { d = dh; root = at; }
    }
    else if (o.on(p)) shut = 0.0;
}
if (Charge > 0.0) {
    float t = Time + Seed*17.0, c1 = saturate(Charge);
    [unroll] for (int i = 0; i < 2; ++i) {
        float k = floor(t*13.0 + i*0.37), g = floor(t*7.0 + i*0.61);
        float off = 0.10 + lerp(0.16, 0.46, c1)*Fx::zig(root*(3.4 + i) + k*float2(3.7, 9.1) + i*13.0);
        // only pieces of the edge are lit at a time, more of them as the charge grows
        float lit = Fx::zig(root*1.25 + g*float2(5.3, 2.9) + i*29.0) - lerp(0.55, 0.26, saturate(Charge/1.4));
        float w = lerp(0.04, 0.07, c1)*saturate(lit*7.0);
        float gap = abs(d - off);
        float edge = smoothstep(px, -px, gap - w - 0.10)*step(0.0001, w);
        float core = smoothstep(px, -px, gap - w)*step(0.0001, w);
        col = lerp(col, Edge.rgb, edge*(1.0 - alpha));
        col = lerp(col, Core.rgb, core);
        alpha = max(alpha, max(edge, core));
    }
}
if (burst) {
    float e = 1.0 - pow(1.0 - Age, 3.0), left = 1.0 - Age;
    float3 tint = Tint;
    float ring = abs(away - (1.1 + 1.5*Size*e)), thick = 0.30*Size*left, rim = 0.055*saturate(left*4.0);
    float a = smoothstep(px, -px, ring - thick - rim);
    float3 ink = tint*0.18;
    col = lerp(col, ring > thick ? ink : (ring < thick*0.3 ? 1.0 : tint), a);
    alpha = max(alpha, a);
    int n = int(4.0 + 8.0*Size);
    [loop] for (int j = 0; j < 14; ++j) {
        if (j >= n) break;
        float rnd = Fx::h2(float2(j, Seed*91.0)), an = (j + 0.6*rnd)/n*6.2832;
        float2 q = abs(p - float2(sin(an), cos(an))*(1.15 + (1.5 + 0.8*rnd)*Size*e));
        float s = 0.75*Size*sqrt(left)*(0.7 + 0.6*rnd);
        float star = sqrt(q.x) + sqrt(q.y) - sqrt(max(s, 0.0001));
        if (star < 0.0) { col = star > -0.16*sqrt(s) ? ink : (star < -0.5*sqrt(s) ? 1.0 : tint); alpha = 1.0; }
    }
}
return float4(col, alpha*shut);
"""


def material():
    name = 'M_LR_BallFX'
    mat = u.load_asset(R + name) if E.does_asset_exist(R + name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name, R[:-1], u.Material, u.MaterialFactoryNew())
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True,
                     translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items(): mat.set_editor_property(k, v)
    M.delete_all_material_expressions(mat)

    def node(cls, x, y, **attrs):
        e = M.create_material_expression(mat, getattr(u, 'MaterialExpression' + cls), x, y)
        for k, v in attrs.items(): e.set_editor_property(k, v)
        return e

    def join(a, b, pin=''):
        assert M.connect_material_expressions(a, '', b, pin), pin
    PS, VS = u.MaterialPositionTransformSource, u.MaterialVectorCoordTransformSource
    uv, zero = node('TextureCoordinate', -1100, -300), node('Constant3Vector', -1300, 700)
    centre = node('TransformPosition', -1100, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD)
    join(zero, centre)
    here = node('WorldPosition', -1100, 850, world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    cam, time = node('CameraPositionWS', -1100, 1000), node('Time', -1100, 250)
    radius = node('ScalarParameter', -1100, 1150, parameter_name='Radius', default_value=25.0)
    axis = node('Constant3Vector', -1700, 700, constant=u.LinearColor(0, 0, 1, 1))
    turned = node('Transform', -1500, 700, transform_source_type=VS.TRANSFORMSOURCE_LOCAL, transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    hat_up = node('Normalize', -1300, 850); join(axis, turned); join(turned, hat_up, 'VectorInput')
    cpd = {k: node('ScalarParameter', -1500, 110*i, parameter_name=k, use_custom_primitive_data=True, primitive_data_index=n, default_value=0.0)
           for i, (k, n) in enumerate(dict(Charge=5, Seed=6, HatOn=7, StencilId=14, HatTop=15, HatWide=16, Age=17, TintR=18, TintG=19, TintB=20, Size=21).items())}
    rg, tint = node('AppendVector', -1300, 900), node('AppendVector', -1200, 900)
    join(cpd.pop('TintR'), rg, 'A'); join(cpd.pop('TintG'), rg, 'B'); join(rg, tint, 'A'); join(cpd.pop('TintB'), tint, 'B')
    cols = {k: node('VectorParameter', -1900, 220*i, parameter_name=k, default_value=u.LinearColor(*c, 1))
            for i, (k, c) in enumerate(dict(Core=(1.0, 0.95, 0.55), Edge=(0.24, 0.02, 0.95)).items())}
    buf = {k: node('SceneTexture', -1900, 500 + 100*i, scene_texture_id=v) for i, (k, v) in enumerate(
        dict(PixelStencil=u.SceneTextureId.PPI_CUSTOM_STENCIL, PixelCustomZ=u.SceneTextureId.PPI_CUSTOM_DEPTH).items())}

    def custom(code, out, srcs, y, desc):
        ins = []
        for k in srcs:
            i = u.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
        c = node('Custom', -600, y, inputs=ins, code=code, output_type=out, description=desc)
        for k, e in srcs.items(): join(e, c, k)
        return c
    base = dict(UV=uv, Centre=centre, Cam=cam, HatUp=hat_up, Radius=radius)
    body = custom(fire['OUTLINE'] + FX, u.CustomMaterialOutputType.CMOT_FLOAT4, dict(Time=time, Tint=tint, **base, **cpd, **cols, **buf), 0, 'Crackle and payday')
    wpo = custom(WPO, u.CustomMaterialOutputType.CMOT_FLOAT3, dict(Here=here, **base, **{k: cpd[k] for k in ('HatOn', 'HatTop', 'HatWide', 'Age', 'Size')}), 800, 'Face the camera')
    for rgb, pin in ((True, u.MaterialProperty.MP_EMISSIVE_COLOR), (False, u.MaterialProperty.MP_OPACITY)):
        m = node('ComponentMask', -300, 0 if rgb else 200, r=rgb, g=rgb, b=rgb, a=not rgb); join(body, m)
        assert M.connect_material_property(m, '', pin)
    assert M.connect_material_property(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    M.recompile_material(mat); E.save_loaded_asset(mat, False)
    return mat


def card(mat):
    path = R + 'SM_LR_FxCard'
    if not E.does_asset_exist(path): E.duplicate_asset('/Engine/BasicShapes/Plane', path)
    mesh = u.load_asset(path)
    for k in ('positive_bounds_extension', 'negative_bounds_extension'): mesh.set_editor_property(k, u.Vector(90, 90, 140))
    E.save_loaded_asset(mesh, False)
    bp = u.load_asset(R + 'BP_LR_Ball')
    sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary

    def names():
        d = {}
        for h in sub.k2_gather_subobject_data_for_blueprint(bp):
            o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
            if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
        return d
    if 'FxCard' not in names():
        h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names()['HatPivot'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
        sub.rename_subobject(h, u.Text('FxCard'))
    o = names()['FxCard'][1]
    o.set_static_mesh(mesh); o.set_material(0, mat); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    for k, v in dict(cast_shadow=False, visible=False, use_attach_parent_bound=False, receives_decals=False).items(): o.set_editor_property(k, v)


def add(path, kinds):
    bp = u.load_asset(path)
    for v, kind in kinds.items(): lib.add_member_variable(bp, v, lib.get_basic_type_by_name(kind))
    lib.compile_blueprint(bp)


def old(name): return open(SRC + name + '.bp', encoding='utf-8').read()


def entry(text, name):
    a = text.index('(event `%s`' % name); b = text.find('\n(', a + 1)
    return text[a:b if b > 0 else None].rstrip()


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)


async def write(path, text): await call_tool(DSL + '.Write', assetPath=path, dsl=text)

# sound
t = u.AssetImportTask()
for k, v in dict(filename='G:/Documents/Projects/BallMania/Imports/Audio/Final/S_Storm_Pay.wav', destination_path=B_ + 'Audio', automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
snd = u.load_asset(B_ + 'Audio/S_Storm_Pay'); snd.set_editor_property('sound_class_object', u.load_asset(B_ + 'Audio/SCL_Effects')); E.save_loaded_asset(snd, False)

card(material())
add(R + 'BP_LR_Ball', dict(FxId='int', FxAmt='real', FxPulse='real', FxRod='bool', FxHat='int', FxOn='bool', PaySeen='int', PayAt='real', FxAge='real', FxBand='int'))
add(W + 'WBP_HudMeter', dict(Tag='string'))

S_, G_, Y_, P_ = '`' + R + 'BP_LR_GS.', '`' + B_ + 'Minigames/Core/BP_Minigame_GS.', '`KismetSystemLibrary.', '`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.FxCard`)'
K_, A_ = '`KismetMathLibrary.', '`KismetArrayLibrary.'
tick = sub1(entry(old('BP_LR_Ball'), 'self.ReceiveTick'), '    (`self.ApplyStun` (< _returnvalue_2 (`self.StunUntil`)))', '    (`self.FxLook` _asbp_lr_gs _returnvalue_2 DeltaSeconds)\n    (`self.ApplyStun` (< _returnvalue_2 (`self.StunUntil`)))')
ball = '''(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  ; a stencil number no other ball in this world is using: the electricity finds this ball's hat on screen by it
  (bind _all (`GameplayStatics.GetAllActorsOfClass` "%(R)sBP_LR_Ball.BP_LR_Ball_C"))
  (set `self.FxId` 0)
  (for _one _all
    (bind _ball (cast `%(R)sBP_LR_Ball` _one))
    (set `self.FxId` (%(K)sMax` (`self.FxId`) (`%(R)sBP_LR_Ball.FxId` _ball))))
  (set `self.FxId` (+ (mod (`self.FxId`) 255) 1))
  (set `self.FxHat` -1)
  (`PrimitiveComponent.SetCustomDepthStencilValue` (`self.Hat`) (`self.FxId`))
  (%(P)s 6 (%(K)sRandomFloat`))
  (%(P)s 14 (%(K)sConv_IntToDouble` (`self.FxId`))))

(event `FxLook`
  (params (Gs :type "%(R)sBP_LR_GS Object Reference") (Clock :type "Float (double-precision)") (Dt :type "Float (single-precision)"))
  ; cosmetic, on every machine, from replicated storm times: electricity round the highest ball while it charges, with a
  ; jump when a ball becomes the highest, and a burst in the band's colour on a ball that is paid as the bolt lands
  (bind _hot (and (`self.bIsRod`) (and (== (%(G)sPhase` Gs) 1) (or (== (%(S)sStormPhase` Gs) 1) (== (%(S)sStormPhase` Gs) 2)))))
  (if (!= _hot (`self.FxRod`))
    (if _hot
      (set `self.FxPulse` 1.0))
    (set `self.FxRod` _hot))
  (set `self.FxPulse` (%(K)sFInterpTo_Constant` (`self.FxPulse`) 0.0 Dt 3.5))
  (set `self.FxAmt` (%(K)sFInterpTo_Constant` (`self.FxAmt`) (%(K)sSelectFloat` (+ 0.15 (* 0.85 (%(S)sLocalCharge` Gs))) (%(K)sSelectFloat` 1.0 0.0 (< Clock (`self.StunUntil`))) _hot) Dt 6.0))
  (if (and (!= (%(S)sStrikeSeq` Gs) (`self.PaySeen`)) (>= Clock (%(S)sStrikeAt` Gs)))
    (set `self.PaySeen` (%(S)sStrikeSeq` Gs))
    (if (and (< (- Clock (%(S)sStrikeAt` Gs)) 0.5) (not (%(A)sArray_Contains` (%(S)sStrikeBalls` Gs) self)))
      (`self.PayBurst` Gs Clock)))
  (set `self.FxAge` (%(K)sSelectFloat` (/ (- Clock (`self.PayAt`)) 0.7) 2.0 (> (`self.PayAt`) 0.0)))
  (bind _on (or (> (`self.FxAmt`) 0.0) (< (`self.FxAge`) 1.0)))
  (if (!= _on (`self.FxOn`))
    (`SceneComponent.SetVisibility` (`self.FxCard`) _on false)
    (`PrimitiveComponent.SetRenderCustomDepth` (`self.Hat`) _on)
    (set `self.FxOn` _on))
  (if (`self.FxOn`)
    (%(P)s 5 (* (`self.FxAmt`) (+ 1.0 (* 0.8 (`self.FxPulse`)))))
    (%(P)s 17 (`self.FxAge`))
    (`self.FxHatSize`)))

(event `FxHatSize`
  (bind (_min _max) (`StaticMeshComponent.GetLocalBounds` (`self.Hat`)))
  (bind _hat (%(K)sSelectInt` (`self.LookHat`) 0 (`SceneComponent.IsVisible` (`self.Hat`))))
  (if (!= _hat (`self.FxHat`))
    (%(P)s 7 (%(K)sConv_IntToDouble` _hat))
    (%(P)s 15 (/ (.z _max) 25.0))
    (%(P)s 16 (/ (%(K)sFMax` (%(K)sFMax` (.x _max) (.y _max)) (- (%(K)sFMin` (.x _min) (.y _min)))) 25.0))
    (set `self.FxHat` _hat)))

(event `PayBurst`
  (params (Gs :type "%(R)sBP_LR_GS Object Reference") (Clock :type "Float (double-precision)"))
  (bind _z (- (.z (`self.K2_GetActorLocation`)) (%(S)sPayFloorZ` Gs)))
  (set `self.FxBand` 0)
  (for _edge (%(S)sPayZs` Gs)
    (if (>= _z _edge)
      (set `self.FxBand` (+ (`self.FxBand`) 1))))
  (if (and (> (`self.FxBand`) 0) (<= (`self.FxBand`) 4))
    (set `self.PayAt` Clock)
    ; the colours painted on the hills, strong enough to read against them: blue, lilac, rose, gold
    (`PrimitiveComponent.SetCustomPrimitiveDataVector3` (`self.FxCard`) 18 (`|GetArrayItem` (`|MakeArray` (%(K)sMakeVector` 0.01 0.3 1.0) (%(K)sMakeVector` 0.3 0.05 0.9) (%(K)sMakeVector` 1.0 0.03 0.25) (%(K)sMakeVector` 1.0 0.45 0.0)) (- (`self.FxBand`) 1)))
    (%(P)s 21 (* (+ 0.42 (* 0.17 (%(K)sConv_IntToDouble` (`self.FxBand`)))) (%(K)sSelectFloat` 1.25 1.0 (%(S)sbLastStrike` Gs))))
    (if (`self.IsLocallyControlled`)
      (`GameplayStatics.PlaySound2D` "/Game/BallMania/Audio/S_Storm_Pay.S_Storm_Pay" 0.7 (+ 0.85 (* 0.08 (%(K)sConv_IntToDouble` (`self.FxBand`))))))))''' % dict(R=R, K=K_, P=P_, G=G_, S=S_, A=A_)
# the bolt's ground mark is a decal: keep it off this game's balls. Ball and Hat are inherited, so ask for this Blueprint's
# own override: get_object would hand back BP_Character's component and change every game
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary
lr = u.load_asset(R + 'BP_LR_Ball')
for h in sub.k2_gather_subobject_data_for_blueprint(lr):
    d = sub.k2_find_subobject_data_from_handle(h); c = sl.get_object(d)
    if c and c.get_name() in ('Ball_GEN_VARIABLE', 'Hat_GEN_VARIABLE'):
        c = sl.get_object_for_blueprint(d, lr)
        assert 'BP_LR_Ball' in c.get_path_name(), c.get_path_name()
        c.set_editor_property('receives_decals', False)
# gone once the bolt has landed, back when the next charge starts
tick = sub1(tick, '(`SceneComponent.SetVisibility` (`self.RodMarker`) _returnvalue false)',
            '(`SceneComponent.SetVisibility` (`self.RodMarker`) (and _returnvalue (and (>= _returnvalue_2 (`self.StunUntil`)) (> (' + S_ + 'LocalCharge` _asbp_lr_gs) 0.0))) false)')
# the can't-be-hit-again blink waits until the stun is over, so a struck ball stays in sight
tick = sub1(tick, '(< _returnvalue_2 (`self.ImmuneUntil`))', '(and (>= _returnvalue_2 (`self.StunUntil`)) (< _returnvalue_2 (`self.ImmuneUntil`)))')
# the marker over the highest ball (M_LR_RodMark, made by lightning_rod_bolt.py) fills with the charge instead of spinning
tick = sub1(tick, '(`SceneComponent.K2_AddLocalRotation` (`self.RodMarker`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (* DeltaSeconds 210.0)) false false)',
            '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.RodMarker`) 0 (' + S_ + 'LocalCharge` _asbp_lr_gs))\n      (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.RodMarker`) 1 (`KismetMathLibrary.SelectFloat` 1.0 0.0 (' + S_ + 'bLastStrike` _asbp_lr_gs)))')
await write(R + 'BP_LR_Ball', ball + '\n\n' + tick)

# a word beside the bar's icons
await write(W + 'WBP_HudMeter', '''(event `SetTag`
  (params (Msg :type String))
  ; a short word after the end icons ("x2"); empty puts the count rule back
  (if (not (`KismetStringLibrary.EqualEqual_StrStr` Msg (`self.Tag`)))
    (set `self.Tag` Msg)
    (`TextBlock.SetText` (`self.CountText`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` Msg (`KismetStringLibrary.Conv_IntToString` (`self.SeenCount`)) (> (`KismetStringLibrary.Len` Msg) 0))))
    (`self.ShowPart` (`self.CountText`) (or (> (`KismetStringLibrary.Len` Msg) 0) (> (`self.SeenCount`) (`self.MaxEnds`))))))''')
lib.compile_blueprint(u.load_asset(W + 'WBP_HudMeter'))
await write(W + 'WBP_HudFrame', '''(event `SetMeterTag`
  (params (Msg :type String))
  ; a short word beside the meter, such as x2 when what it sets off counts double
  (`''' + W + '''WBP_HudMeter.SetTag` (`self.Meter`) Msg))''')
lib.compile_blueprint(u.load_asset(W + 'WBP_HudFrame'))
ff = entry(old('BP_LR_PC'), 'FeedFrame')
ff = sub1(ff, '(`KismetMathLibrary.MakeColor` 1.0 0.62 0.03)', '(`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 1.0 0.043 0.216) (`KismetMathLibrary.MakeColor` 1.0 0.62 0.03) (' + S_ + 'bLastStrike` State))')
i = ff.index('    (`' + W + 'WBP_HudFrame.SetHeldAlert`')
ff = ff[:i] + '    (`' + W + 'WBP_HudFrame.SetMeterTag` _aswbp_hud_frame (`KismetMathLibrary.SelectString` "  x2" "" (' + S_ + 'bLastStrike` State)))\n' + ff[i:]
await write(R + 'BP_LR_PC', ff)
res = {}
for p in (R + 'BP_LR_Ball', W + 'WBP_HudMeter', W + 'WBP_HudFrame', R + 'BP_LR_PC'):
    lib.compile_blueprint(u.load_asset(p)); res[p.split('/')[-1]] = E.save_loaded_asset(u.load_asset(p), False)
res['hud'] = [w for w in [str(gp(u.get_default_object(u.load_class(None, R + 'BP_LR_Ball.BP_LR_Ball_C')), 'FxAmt'))]]
res
