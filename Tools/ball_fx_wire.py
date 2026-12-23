"""Puts the shared ball effects (Tools/ball_fx.py) on BP_Character, for every ball in every game. Run with no PIE:

    python Tools/mp_test/run.py Tools/ball_fx_wire.py

Safe to run again. The old look (tumbling floor chunks, ghost copies) is only switched off: NS_Rolling, BP_BoostGhost and the
RollingDirt component stay, because BP_Lobby_PC and the child balls refer to them.
"""
B = '/Game/BallMania/'
C = B + 'Core/Characters/BP_Character'
FX = B + 'Effects/Ball/BP_BallFX'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not worlds(), 'stop PIE first'
bp = u.load_asset(C)
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary


def names():
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


have = names()
if 'StreakCard' not in have:
    h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=have['CollisionCylinder'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
    sub.rename_subobject(h, u.Text('StreakCard')); have = names()
o = have['StreakCard'][1]
o.set_static_mesh(u.load_asset(B + 'Effects/Ball/SM_StreakCard')); o.set_material(0, u.load_asset(B + 'Effects/Ball/M_BoostStreaks'))
o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for k, v in dict(cast_shadow=False, visible=False, receives_decals=False).items(): o.set_editor_property(k, v)
have['RollingDirt'][1].set_editor_property('auto_activate', False)
for v, kind in dict(FxRoll='real', FxFall='real', bFxAir='bool', bFxStreak='bool').items(): lib.add_member_variable(bp, v, lib.get_basic_type_by_name(kind))
lib.add_member_variable(bp, 'FxFlow', lib.get_struct_type(u.Vector.static_struct()))
lib.add_member_variable(bp, 'FxPool', lib.get_object_reference_type(u.load_object(None, FX + '.BP_BallFX_C')))
lib.compile_blueprint(bp)

t = (await call_tool(DSL + '.Read', assetPath=C))['dsl']
was = t.count('\n  ;') + t.count('\n    ;')


def cut(t, a, z, new):
    if a not in t: return t                     # already wired
    assert t.count(a) == 1, (t.count(a), a)
    i = t.index(a); j = t.index(z, i)
    return t[:i] + new + t[j:]


def swap(t, a, b):
    if b in t: return t
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)


K_, P_ = '`KismetMathLibrary.', '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.StreakCard`) '
PUFF = '(`' + FX + '.Puff` (`self.FxPool`) '
# boost: no more ghosts
t = cut(t, '  (set `self.BoostTrailUntil`', '  (set `self.BounceSquash` (`KismetMathLibrary.FMax`', '')
t = cut(t, '  ; boost trail: drop a fading copy', '(event `RideStart`', '  (`self.FxStreaks` DeltaSeconds))\n\n')
t = t.replace('"Intensity" (`KismetMathLibrary.FClamp` (+ (* (`self.SpeedFeel`) 1.0) (* (`self.BoostFX`) 0.9)))))\n  (`self.FxStreaks`',
              '"Intensity" (`KismetMathLibrary.FClamp` (+ (* (`self.SpeedFeel`) 1.0) (* (`self.BoostFX`) 0.9))))\n    (`MaterialInstanceDynamic.SetVectorParameterValue` (`self.SpeedLinesMID`) "Flow" (`KismetMathLibrary.Conv_VectorToLinearColor` (`KismetMathLibrary.Normal` (`self.FxFlow`)))))\n  (`self.FxStreaks`')
# rolling dust: the Niagara feed goes, FxDust takes its place
t = cut(t, '      (if (and (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`))) (> _returnvalue_3 50.0))', '\n\n(event `ApplyFrozen`', '      (`self.FxDust` DeltaSeconds))))')
if True:
    if '(event `FxStreaks`' in t: t = t[:t.index('(event `FxStreaks`')]      # last run's, always at the end
    t = t.rstrip() + '''

(event `FxStreaks`
  (params (Dt :type "Float (single-precision)"))
  ; wind streaks behind a boosting ball, or one knocked flying; the material draws them from these numbers
  (set `self.FxFlow` (%(K)sVInterpTo` (`self.FxFlow`) (`self.GetVelocity`) Dt 9.0))
  (bind _amount (%(K)sFClamp` (%(K)sFMax` (`self.BoostFX`) (* (- (`self.SpeedFeel`) 0.75) 2.0)) 0.0 1.0))
  (bind _tail (* (%(K)sClampVectorSize` (`self.FxFlow`) 0.0 1500.0) 0.15))
  (bind (_r _g _b _a) (%(K)sBreakColor` (`|GetArrayItem` (`self.BallColours`) (mod (%(K)sMax` (`self.ColorIndex`) 0) 12))))
  (set `self.bFxStreak` (> _amount 0.05))
  (`SceneComponent.SetVisibility` (`self.StreakCard`) (`self.bFxStreak`) false)
  (if (`self.bFxStreak`)
    %(P)s0 _amount)
    %(P)s1 (.x _tail))
    %(P)s2 (.y _tail))
    %(P)s3 (.z _tail))
    %(P)s4 _r)
    %(P)s5 _g)
    %(P)s6 _b)
    %(P)s7 (/ (%(K)sConv_IntToDouble` (`self.ColorIndex`)) 13.0))))

(event `FxFindPool`
  ; the puffs live in one actor per machine, made by the first ball that needs it
  (if (not (`KismetSystemLibrary.IsValid` (`self.FxPool`)))
    (bind _pool (cast `%(FX)s` (`GameplayStatics.GetActorOfClass` "%(FX)s.BP_BallFX_C") :!pure true))
    (set `self.FxPool` _pool)
    (if (not (`KismetSystemLibrary.IsValid` (`self.FxPool`)))
      (bind _new (`|SpawnActorFromClass` "%(FX)s.BP_BallFX_C" (%(K)sMakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))
      (set `self.FxPool` _new))))

(event `FxRing`
  (params (Push :type "Float (double-precision)") (Size :type "Float (double-precision)"))
  ; a jump or a landing: six puffs pushed outward along the ground
  (for _i (`|MakeArray` 0.0 60.0 120.0 180.0 240.0 300.0)
    (bind _way (%(K)sGetForwardVector` (%(K)sMakeRotator` 0.0 0.0 (+ _i (%(K)sRandomFloatInRange` -20.0 20.0)))))
    (set `self.FxWay` _way)
    %(U)s(+ (- (`self.K2_GetActorLocation`) (%(K)sMakeVector` 0.0 0.0 23.0)) (* (`self.FxWay`) 14.0)) (+ (* (`self.FxWay`) Push) (%(K)sMakeVector` 0.0 0.0 25.0)) (* Size (%(K)sRandomFloatInRange` 0.8 1.2)) (%(K)sRandomFloatInRange` 0.35 0.5))))

(event `FxDust`
  (params (Dt :type "Float (single-precision)"))
  ; every machine works out its own dust from the ball it sees: nothing here goes over the network
  (bind _air (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))
  (bind _v (`self.GetVelocity`))
  (bind _speed (%(K)sVSizeXY` _v))
  (`self.FxFindPool`)
  (if (and (`KismetSystemLibrary.IsValid` (`self.FxPool`)) (not (`self.bHidden`)))
    (if (and (and _air (not (`self.bFxAir`))) (> (.z _v) 350.0))
      (`self.FxRing` 90.0 9.0))
    (if (and (and (not _air) (`self.bFxAir`)) (> (`self.FxFall`) 420.0))
      (`self.FxRing` (%(K)sMapRangeClamped` (`self.FxFall`) 420.0 1400.0 130.0 330.0) (%(K)sMapRangeClamped` (`self.FxFall`) 420.0 1400.0 10.0 20.0)))
    (if (and (not _air) (> _speed 420.0))
      (set `self.FxRoll` (+ (`self.FxRoll`) (* _speed Dt)))
      (if (> (`self.FxRoll`) (%(K)sSelectFloat` 24.0 34.0 (> (`self.BoostFX`) 0.3)))
        (set `self.FxRoll` (%(K)sRandomFloatInRange` -14.0 14.0))
        (set `self.FxWay` (%(K)sNormal` (%(K)sMakeVector` (.x _v) (.y _v) 0.0)))
        %(U)s(+ (- (- (`self.K2_GetActorLocation`) (%(K)sMakeVector` 0.0 0.0 23.0)) (* (`self.FxWay`) 16.0)) (* (%(K)sRandomUnitVector`) (%(K)sMakeVector` 12.0 12.0 0.0))) (+ (+ (* (`self.FxWay`) (* _speed 0.28)) (* (%(K)sRandomUnitVector`) (%(K)sMakeVector` 45.0 45.0 0.0))) (%(K)sMakeVector` 0.0 0.0 35.0)) (* (%(K)sMapRangeClamped` _speed 420.0 1300.0 10.0 18.0) (%(K)sRandomFloatInRange` 0.65 1.3)) (%(K)sRandomFloatInRange` 0.24 0.42)))))
  (set `self.FxFall` (%(K)sSelectFloat` (%(K)sFMax` (`self.FxFall`) (* (.z _v) -1.0)) 0.0 _air))
  (set `self.bFxAir` _air))
''' % dict(K=K_, P=P_, FX=FX, U=PUFF)
lib.add_member_variable(bp, 'FxWay', lib.get_struct_type(u.Vector.static_struct()))
lib.compile_blueprint(bp)
open('G:/Documents/Projects/BallMania/Saved/BallFX/wired.bp', 'w', encoding='utf-8').write(t)
r = await call_tool(DSL + '.Write', assetPath=C, dsl=t)
lib.compile_blueprint(bp)
n = (await call_tool(DSL + '.Read', assetPath=C))['dsl']
open('G:/Documents/Projects/BallMania/Saved/BallFX/readback.bp', 'w', encoding='utf-8').write(n)

# confetti: each strip tips over as it falls, slower when flat, and shows a light and a dark side
mat = u.load_asset(B + 'Art/Stylised/M_Confetti')
col = M.get_material_property_input_node(mat, u.MaterialProperty.MP_EMISSIVE_COLOR)
if not [e for e in u.ObjectIterator(u.MaterialExpressionCustom) if e.get_outer() == mat and e.get_editor_property('description') == 'Light and dark side']:
    code = [e for e in u.ObjectIterator(u.MaterialExpressionCustom) if e.get_outer() == mat][0]
    ins = {str(i.get_editor_property('input_name')) for i in code.get_editor_property('inputs')}
    assert ins == {'P', 'T'} and isinstance(col, u.MaterialExpressionVectorParameter), (ins, str(col))
    code.set_editor_property('code', '''
float id = floor(P.z/10.0), z = id*10.0 + 5.0;
float spin = T*(3.0 + 4.0*frac(id*0.61)) + id;
float nz = fmod(z - T*(70.0 + 40.0*frac(id*0.37)) + 9.0*sin(2.0*spin) + 40000.0, 500.0);
float turn = T*(0.7 + 0.8*frac(id*0.43)) + id*2.1, wide = 16.0 + 14.0*frac(id*0.29);
float3 o = float3(sin(turn)*wide + 7.0*cos(spin), cos(turn*0.9)*wide, nz - z);
o.z += sin(spin)*(P.z - z);
return o;''')
    T, P = [M.create_material_expression(mat, c, -900, y) for c, y in ((u.MaterialExpressionTime, 500), (u.MaterialExpressionTransformPosition, 650))]
    W = M.create_material_expression(mat, u.MaterialExpressionWorldPosition, -1100, 650)
    W.set_editor_property('world_position_shader_offset', u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    P.set_editor_property('transform_source_type', u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    P.set_editor_property('transform_type', u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    M.connect_material_expressions(W, '', P, '')
    c = M.create_material_expression(mat, u.MaterialExpressionCustom, -500, 450); i2 = []
    for k in ('Col', 'P', 'T'):
        i = u.CustomInput(); i.set_editor_property('input_name', k); i2.append(i)
    for k, v in dict(inputs=i2, description='Light and dark side', output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
                     code='float id = floor(P.z/10.0);\nreturn Col.rgb*(cos(T*(3.0 + 4.0*frac(id*0.61)) + id) > 0.0 ? 1.0 : 0.62);').items(): c.set_editor_property(k, v)
    for k, e in dict(Col=col, P=P, T=T).items(): assert M.connect_material_expressions(e, '', c, k), k
    assert M.connect_material_property(c, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(mat)
dict(comments=(was, n.count('\n  ;') + n.count('\n    ;')), warn=[str(w) for w in r['warnings']], status=str(bp.get_editor_property('status')) if hasattr(bp, 'status') else '',
     saved=(E.save_loaded_asset(bp, False), E.save_loaded_asset(mat, False)))
