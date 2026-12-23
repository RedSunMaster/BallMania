"""Puts Tools/game_fx.py's effects into the minigames (22 December 2026). Run it after that script, with no PIE:

    python Tools/mp_test/run.py Tools/game_fx_wire.py

A splash is only for real liquid: sea and milk (Richard, 22 December 2026). Other games get a burst of their own, drawn by
another material on the same BP_Splash actor. Can be run again. Nothing here adds network traffic: every splash is spawned by each machine from state it already has, and the
bomb blast and milk splash stay the host's replicated actors with one card in place of about 35 meshes.
"""
import re
B = '/Game/BallMania/'
R = B + 'Effects/Burst/'
DSL = 'BlueprintToolsets.BlueprintDslToolset'
SPL = R + 'BP_Splash'
lib, E = u.BlueprintEditorLibrary, u.EditorAssetLibrary
assert not worlds(), 'stop PIE first'
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary
done = {}



def names(bp):
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


def splash(where, tint, size, glow=0.0, name='_splash', mat=None, ground=None):
    """DSL for one splash on this machine. mat: another burst material instead of the liquid; ground: how far below it the floor is."""
    more = ''
    if mat: more += '(`PrimitiveComponent.SetMaterial` (`%s.Card` %s) 0 "%s.%s")\n      ' % (SPL, name, R + mat, mat)
    if ground is not None: more += '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`%s.Card` %s) 7 %s)\n      ' % (SPL, name, ground)
    return '''(bind _spawned (`|SpawnActorFromClass` "%s.BP_Splash_C" (`KismetMathLibrary.MakeTransform` %s) "AlwaysSpawn" "MultiplyWithRoot" null null))
      (bind %s (cast `%s` _spawned))
      %s(`%s.Go` %s %s %s %s)''' % (SPL, where, name, SPL, more, SPL, name, tint, size, glow)


def reburst(t, new):
    """Put `new` in place of the one burst a document already has, keeping the brackets that close the code round it."""
    m = re.findall(r'\(bind \w+ \(`\|SpawnActorFromClass` "[^"]*BP_Splash_C".*?BP_Splash\.Go`[^\n]*', t, re.S); assert len(m) == 1, len(m)
    go = m[0].rsplit('\n', 1)[1]; extra = go.count(')') - go.count('('); return t.replace(m[0], new + ')'*extra)


async def read(path): return (await call_tool(DSL + '.Read', assetPath=path))['dsl']


async def write(path, text):
    bp = u.load_asset(path)
    r = await call_tool(DSL + '.Write', assetPath=path, dsl=text)
    lib.compile_blueprint(bp); done[path.rsplit('/', 1)[1]] = [E.save_loaded_asset(bp, False), str(r['warnings'])[:160]]


def event(text, name):
    """One whole event out of a document."""
    a = text.index('(event `%s`' % name); z = text.find('\n(event ', a + 5); y = text.find('\n(fn ', a + 5)
    ends = [k for k in (z, y) if k > 0]
    return text[a:min(ends) if ends else len(text)].rstrip()


def var(bp, name, kind):
    if lib.add_member_variable(bp, name, kind): lib.compile_blueprint(bp)


def swap_card(path, mat, keep):
    """Replace every mesh of an old mesh-puff actor with the one card."""
    bp = u.load_asset(path); n = names(bp); rootc = n['DefaultSceneRoot'][0]
    old = [h for k, (h, o) in n.items() if isinstance(o, u.StaticMeshComponent) and k not in keep + ('Card',)]
    if old: sub.delete_subobjects(rootc, old, bp)
    if 'Card' not in names(bp):
        h, _ = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names(bp)['DefaultSceneRoot'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
        sub.rename_subobject(h, u.Text('Card'))
    o = names(bp)['Card'][1]
    o.set_static_mesh(u.load_asset(R + 'SM_BurstCard')); o.set_material(0, u.load_asset(R + mat)); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    for k, v in dict(cast_shadow=False, receives_decals=False).items(): o.set_editor_property(k, v)
    lib.compile_blueprint(bp); return bp


CP = '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Card`) %d %s)'
RATE = '(* DeltaSeconds (`KismetMathLibrary.SelectFloat` %s 1.0 (`self.Slow`)))'

# ---- Hot Bomb: the explosion ----
p = B + 'Minigames/HotCookie/BP_BombBlast'; swap_card(p, 'M_ToonBlast', ())
await write(p, '''(event `self.ReceiveBeginPlay`
  ; fire, smoke, sparks and shockwave are all drawn by M_ToonBlast on one card, from its age
  (`GameplayStatics.PlaySound2D` "/Game/BallMania/Audio/S_Bomb_Boom.S_Bomb_Boom")
  (`GameplayStatics.PlayWorldCameraShake` "/Game/BallMania/Minigames/HotCookie/BP_BombShake.BP_BombShake_C" (`self.K2_GetActorLocation`) 600.0 3500.0)
  %s
  %s
  %s)

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.Age` (+ (`self.Age`) %s))
  %s
  (`LightComponent.SetIntensity` (`self.Flash`) (* 4000.0 (`KismetMathLibrary.FClamp` (- 1.0 (/ (`self.Age`) 0.35))))))''' % (
    CP % (1, '125.0'), CP % (2, '(`KismetMathLibrary.RandomFloat`)'), CP % (7, '-27.0'), RATE % '0.35', CP % (0, '(`self.Age`)')))

# ---- Cookie Crumble: the finale's splash ----
p = B + 'Core/Gamemodes/CookieCrumble/BP_MilkSplash'; bp = swap_card(p, 'M_ToonSplash', ())
fl = names(bp).get('Flash')
if fl: fl[1].set_editor_property('intensity', 0.0)
SEA, TIDE = '(0.10 0.56 0.80)', '(0.10 0.56 0.66)'
await write(p, '''(event `self.ReceiveBeginPlay`
  ; the milk crown is drawn by M_ToonSplash on one card, from its age
  (`GameplayStatics.PlaySound2D` "/Game/BallMania/Audio/S_Milk_Splash.S_Milk_Splash")
  %s
  %s
  %s
  %s
  %s)

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.Age` (+ (`self.Age`) %s))
  %s)''' % (CP % (1, '105.0'), CP % (2, '(`KismetMathLibrary.RandomFloat`)'), CP % (3, '0.90'), CP % (4, '0.80'), CP % (5, '0.68'), RATE % '0.6', CP % (0, '(`self.Age`)')))

# ---- Any ball that falls into the sea or milk (Sumo, Cookie Crumble): on every machine, where the splash sound already plays ----
p = B + 'Core/Characters/BP_Character'; bp = u.load_asset(p); t = await read(p); vec = lib.get_struct_type(u.Vector.static_struct())
var(bp, 'SplashTint', vec)
u.get_default_object(bp.generated_class()).set_editor_property('SplashTint', V(0.90, 0.80, 0.68))
new = event(t, 'self.ReceiveEndPlay')
if 'BP_Splash' not in new:
    new = '''(event `self.ReceiveEndPlay`
  (params (EndPlayReason :type "EEndPlayReason Enum" :default "Destroyed"))
  ; eliminated below the course: a splash in this game's liquid (SplashTint). Not while the level itself is closing
  (if (and (< (.z (`self.K2_GetActorLocation`)) 800.0) (== EndPlayReason 0))
    (`GameplayStatics.PlaySoundAtLocation` (`self.SplashSound`) (`KismetMathLibrary.MakeVector` (.x (`self.K2_GetActorLocation`)) (.y (`self.K2_GetActorLocation`)) 470.0) (`KismetMathLibrary.MakeRotator` 0.0) 1.0 (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1))
    ''' + splash('(`KismetMathLibrary.MakeVector` (.x (`self.K2_GetActorLocation`)) (.y (`self.K2_GetActorLocation`)) 473.0)', '(`self.SplashTint`)', 85.0) + '))'
    await write(p, t.replace(event(t, 'self.ReceiveEndPlay'), new))
sb = u.load_asset(B + 'Core/Gamemodes/Sumo/BP_Sumo_Ball'); u.get_default_object(sb.generated_class()).set_editor_property('SplashTint', V(0.10, 0.56, 0.80)); done['sumo ball'] = E.save_loaded_asset(sb, False)

# ---- Sumo: each falling ring piece ----
p = B + 'Core/Gamemodes/Sumo/BP_SumoSegment'; t = await read(p)
if 'BP_Splash' not in t:
    bp = u.load_asset(p); var(bp, 'Splashed', lib.get_basic_type_by_name('bool'))
    fall = event(t, 'Fall')
    t = t.replace(fall, fall.replace('(if (< (.z _returnvalue_2) 400.0)', """; it goes under where its middle is: the actor's origin is the centre of the ring
    (if (and (< (.z _returnvalue_2) 500.0) (not (`self.Splashed`)))
      (set `self.Splashed` true)
      (bind (_origin _boxextent) (`self.GetActorBounds` false))
      %s)
    (if (< (.z _returnvalue_2) 400.0)""" % splash('(`KismetMathLibrary.MakeVector` (.x _origin) (.y _origin) 473.0)', SEA, 150.0)))
    t = t.replace("(event `Restore`", "(event `Restore`\n  (set `self.Splashed` false)")
    await write(p, t)

# ---- High and Dry: a ball the wave takes ----
p = B + 'Minigames/HighAndDry/BP_HD_Ball'
if 'BP_Splash' not in await read(p):
    bp = u.load_asset(p); var(bp, 'SweptSeen', lib.get_basic_type_by_name('bool'))
    await write(p, """(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (`parent.ReceiveTick` DeltaSeconds)
  ; every machine, from the replicated Swept: the splash where the wave took it (it is hidden from here on)
  (if (!= (`self.Swept`) (`self.SweptSeen`))
    (set `self.SweptSeen` (`self.Swept`))
    (if (`self.Swept`)
      (`GameplayStatics.PlaySoundAtLocation` (`self.SplashSound`) (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0) 0.9 (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1))
      %s)))""" % splash('(+ (`self.K2_GetActorLocation`) (0.0 0.0 24.0))', TIDE, 90.0))

# ---- Meltdown: the hole coughs up fire when a ball sinks, and the coal it comes back as kicks up dust where it lands ----
p = B + 'Minigames/Meltdown/BP_MD_Ball'; t = await read(p)
MDGS = '/Game/BallMania/Minigames/Meltdown/BP_MD_GS.HoleCentre'
new = splash('(`KismetMathLibrary.MakeVector` (.x (`%s` _asbp_md_gs)) (.y (`%s` _asbp_md_gs)) (- (.z (`self.K2_GetActorLocation`)) 10.0))' % (MDGS, MDGS), '(1.0 0.3 0.02)', 130.0, 1.0, mat='M_FireJet')
k = '(`self.SetActorHiddenInGame` (`self.bSinking`))\n      (if (`self.bSinking`)'; assert t.count(k) == 1
await write(p, reburst(t, new) if 'BP_Splash' in t else t.replace(k, k + "\n        " + new))
p = B + 'Minigames/Meltdown/BP_MD_Ember'; t = await read(p); bp = u.load_asset(p)


def flame(o, sc):
    o.set_static_mesh(u.load_asset(R + 'SM_FlameCard'))
    for i in range(max(1, o.get_num_materials())): o.set_material(i, u.load_asset(R + 'M_ToonFlame'))
    o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION); o.set_editor_property('cast_shadow', False); o.set_editor_property('receives_decals', False); o.set_editor_property('relative_scale3d', sc)


if 'Trail' not in names(bp):
    h, _ = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names(bp)['DefaultSceneRoot'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
    sub.rename_subobject(h, u.Text('Trail'))
flame(names(bp)['Trail'][1], V(1.7, 1.7, 2.9)); lib.compile_blueprint(bp)
if 'self.Trail' not in t:
    var(bp, 'Landed', lib.get_basic_type_by_name('bool'))
    k = '(`self.K2_SetActorLocation` self (`self.ArcPoint`) false true)'; assert t.count(k) == 1
    t = t.replace(k, "; the flame streams out behind the coal\n    (`SceneComponent.K2_SetWorldRotation` (`self.Trail`) (`KismetMathLibrary.MakeRotFromZ` (- (`self.K2_GetActorLocation`) (`self.ArcPoint`))) false true)\n    " + k)
    k = '(`SceneComponent.SetVisibility` (`self.Coal`) (< _returnvalue 1.0) false)'; assert t.count(k) == 1
    t = t.replace(k, k + "\n    (`SceneComponent.SetVisibility` (`self.Trail`) (and (> _returnvalue 0.0) (< _returnvalue 1.0)) false)\n    (if (and (>= _returnvalue 1.0) (not (`self.Landed`)))\n      (set `self.Landed` true)\n      " + splash('(+ (`self.EndPos`) (0.0 0.0 -22.0))', '(1.0 0.3 0.02)', 60.0, 1.0) + ')')
if 'BP_BallFX' not in t:
    var(bp, 'Dust', lib.get_basic_type_by_name('int')); FX = B + 'Effects/Ball/BP_BallFX'; turn = '(* (`self.Dust`) 0.7854)'
    t = reburst(t, """(bind _pool (`GameplayStatics.GetActorOfClass` "%s.BP_BallFX_C"))
      (if (`KismetSystemLibrary.IsValid` _pool)
        ; a ring of the balls' own dust, in the floor's colour
        (while (< (`self.Dust`) 8)
          (`%s.Puff` (cast `%s` _pool) (+ (`self.EndPos`) (`KismetMathLibrary.MakeVector` (* 14.0 (`KismetMathLibrary.Cos` %s)) (* 14.0 (`KismetMathLibrary.Sin` %s)) -22.0)) (`KismetMathLibrary.MakeVector` (* 95.0 (`KismetMathLibrary.Cos` %s)) (* 95.0 (`KismetMathLibrary.Sin` %s)) 30.0) (`KismetMathLibrary.RandomFloatInRange` 16.0 24.0) (`KismetMathLibrary.RandomFloatInRange` 0.45 0.7))
          (set `self.Dust` (+ (`self.Dust`) 1))))""" % (FX, FX, FX, turn, turn, turn, turn))
    await write(p, t)

# ---- Zombie Tag: jaws snap shut on the ball that was bitten ----
p = B + 'Minigames/ZombieTag/BP_ZT_Ball'; t = await read(p); new = splash('(`self.K2_GetActorLocation`)', '(0.22 0.85 0.10)', 25.0, mat='M_ZombieBite', ground=-25.0)
t = t.replace('; the slime bursts out of the ball that was bitten', '; jaws snap shut on the ball that was bitten')
if 'BP_Splash' in t: await write(p, reburst(t, new))
else:
    k = '(`GameplayStatics.PlaySoundAtLocation` "/Game/BallMania/Audio/S_Zombie_Bite.S_Zombie_Bite"'; a = t.index(k); z = t.index('\n', a); assert t.count(k) == 1
    line = t[a:z]; assert line.endswith('1.1)))'), line[-40:]
    await write(p, t[:a] + line[:-1] + "\n      ; jaws snap shut on the ball that was bitten\n      " + new + ')' + t[z:])

# ---- Rock Paper Stampede: a caught ball changing type sheds torn paper of its new colour ----
p = B + 'Minigames/RockPaperStampede/BP_RPS_Ball'; t = await read(p)
new = splash('(+ (`self.K2_GetActorLocation`) (0.0 0.0 -22.0))', '(`KismetMathLibrary.SelectVector` (1.0 0.42 0.05) (`KismetMathLibrary.SelectVector` (0.12 0.45 1.0) (0.50 0.20 0.90) (== (`self.Kind`) 1)) (== (`self.Kind`) 0))', 54.0, mat='M_PaperScraps')
if 'BP_Splash' in t: await write(p, reburst(t, new))
else:
    a = t.index('(`|SpawnActorFromClass` "/Game/BallMania/Effects/Bounce/BP_ImpactBurst'); z = t.index('\n', a); assert t[a:z].endswith('null)))'), t[z - 30:z]
    await write(p, t[:a] + new + '))' + t[z:])

# ---- Up and Away: the burner. Its code only shows and hides it ----
p = B + 'Minigames/UpAndAway/BP_UA_Basket'; bp = u.load_asset(p); flame(names(bp)['Flame'][1], V(0.85, 0.85, 0.95)); lib.compile_blueprint(bp); done['basket'] = E.save_loaded_asset(bp, False)

# ---- Shade Parade: the dust devil. Its code scales and spins the component, which the material reads ----
p = B + 'Minigames/ShadeParade/BP_SP_Devil'; bp = u.load_asset(p); o = names(bp)['Twister'][1]
o.set_static_mesh(u.load_asset(R + 'SM_BurstCard')); o.set_editor_property('cast_shadow', False)
o.set_editor_property('translucency_sort_priority', 10)      # or the parasols' shade patches draw over it
for i in range(max(1, o.get_num_materials())): o.set_material(i, u.load_asset(R + 'M_ToonTwister'))
lib.compile_blueprint(bp); done['devil'] = E.save_loaded_asset(bp, False)
done
