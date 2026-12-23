"""Lightning Rod "payday" rules (22 December 2026), built on the graphs as they were (Saved/LightningRod/payday/before).

Height pays only when the lightning strikes: every ball is paid for the band it is in, struck balls get half (the rest
drops as sparks). Half, not nothing: with two players one is always struck, and at nothing diving low won every time.
BandPays keep half of a band >= all of the band below (rounded down), so leaving a band to dodge never gains. Strikes keep one steady rhythm and the last one, about a second before time, pays double.
Run with no PIE:  python Tools/mp_test/run.py Tools/lightning_rod_payday.py
"""
R = '/Game/BallMania/Minigames/LightningRod/'
CORE = '/Game/BallMania/Minigames/Core/'
BT, DSL = 'BlueprintToolsets.BlueprintToolset', 'BlueprintToolsets.BlueprintDslToolset'
SRC = 'G:/Documents/Projects/BallMania/Saved/LightningRod/payday/before/'
assert not L.is_in_play_in_editor(), 'stop PIE first'
lib = u.BlueprintEditorLibrary
GSV, GMV, MGS, MPS = '`' + R + 'BP_LR_GS.', '`self.', '`' + CORE + 'BP_Minigame_GS.', '`' + CORE + 'BP_Minigame_PS.'


async def add(name, kinds, replicated=False):
    bp = u.load_asset(R + name)
    cdo = u.get_default_object(u.load_class(None, R + name + '.' + name + '_C'))
    for v, kind, array in kinds:
        t = lib.get_basic_type_by_name(kind)
        if array: t = lib.get_array_type(t)
        lib.add_member_variable(bp, v, t)
        if replicated:
            await call_tool(BT + '.SetVariableReplication', blueprint=dict(refPath=bp.get_path_name()), variableName=v, replication='Replicated')
    lib.compile_blueprint(bp)


async def write(name, text):
    await call_tool(DSL + '.Write', assetPath=R + name, dsl=text)


def old(name): return open(SRC + name + '.bp', encoding='utf-8').read()


def entry(text, name):
    a = text.index('(event `%s`' % name); b = text.find('\n(', a + 1)
    return text[a:b if b > 0 else None].rstrip()


def sub(text, a, b):
    assert text.count(a) == 1, (text.count(a), a)
    return text.replace(a, b)


await add('BP_LR_GS', [('PayZs', 'real', True), ('PayAmts', 'int', True), ('PayFloorZ', 'real', False), ('bLastStrike', 'bool', False)], True)
await add('BP_MG_LightningRod_GM', [('LastMult', 'int', False), ('StrikesLeft', 'int', False), ('MissPay', 'int', False), ('StrikeGains', 'int', True)])
await add('BP_LR_PC', [('PayNow', 'int', False)])

gm_ = old('BP_MG_LightningRod_GM')
out = []
CASTGS = '  (bind (_gs _ok) (cast `' + R + 'BP_LR_GS` (`GameplayStatics.GetGameState`) :!pure true))\n'

# same number of bolts all round
e = entry(gm_, 'PickRods')
i = e.index('(+ _count (`KismetMathLibrary.SelectInt` 2'); j = e.index(' 1 (`KismetMathLibrary.Max` (/ (`self.RodPool`) 2) 1)', i)
e = e[:i] + '_count' + e[j:]
e = sub(e, '  (bind _timeleft (`' + CORE + 'BP_Minigame_GS.TimeLeft` _asbp_lr_gs))\n', '')
out.append(e)

# the strike: pay everyone who is not a target, then hit the targets
e = entry(gm_, 'DoStrike')
i = e.index('    (if (not (`self.bFinaleStarted`))'); j = e.index('    (`self.ForceNetUpdate`', i)
e = e[:i] + '    (if (not (`' + R + 'BP_LR_GS.bLastStrike` _asbp_lr_gs))\n      (`KismetSystemLibrary.K2_SetTimer` self "NextCharge" (`self.RestSeconds`)))\n' + e[j:]
e = sub(e, '    (set `self.StrikeIdx` 0)\n', '    (`self.PaySafe`)\n    (set `self.StrikeIdx` 0)\n')
out.append(e)
out.append('''(event `PaySafe`
  ; payday: every ball the lightning did not pick is paid in full for the band it is in as the bolt lands
''' + CASTGS + '''  (if _ok
    (bind _balls (`GameplayStatics.GetAllActorsOfClass` "''' + R + '''BP_LR_Ball.BP_LR_Ball_C"))
    (for _ball _balls
      (bind (_pawn _ok2) (cast `Pawn` _ball :!pure true))
      (bind (_ps _ok3) (cast `''' + CORE + '''BP_Minigame_PS` (`Pawn.PlayerState` _pawn) :!pure true))
      (bind _ctl (`Pawn.GetController` _pawn))
      (if (and _ok2 (and _ok3 (`KismetSystemLibrary.IsValid` _ctl)))
        (if (not (`KismetArrayLibrary.Array_Contains` (''' + GSV + '''StrikeBalls` _gs) _ball))
          (`self.PayFor` (.z (`self.K2_GetActorLocation` _ball)))
          (`self.FunLog` "payday" (''' + MPS + '''BallIndex` _ps) (`KismetStringLibrary.Conv_IntToString` (`self.MissPay`)))
          (if (> (`self.MissPay`) 0)
            (`''' + CORE + '''BP_MGModule_Score.AddScore` (`self.Score`) _ctl (`self.MissPay`))))))))''')
out.append('''(event `PayFor`
  (params (WorldZ :type "Float (double-precision)"))
  ; what this height earns at the current strike, doubled on the last one
''' + CASTGS + '''  (bind (_pay _band) (`''' + CORE + '''BP_MGModule_ZonePay.PayForZ` (`self.ZonePay`) WorldZ))
  (set `self.MissPay` (* _pay (`KismetMathLibrary.SelectInt` (`self.LastMult`) 1 (''' + GSV + '''bLastStrike` _gs)))))''')

# a target's missed pay is what its bolt shows and what it drops as sparks
e = entry(gm_, 'LockStrike')
i = e.index('          (`KismetArrayLibrary.Array_Add` (`' + R + 'BP_LR_GS.StrikeLosses`'); j = e.index('    (set `' + R + 'BP_LR_GS.StrikeSeq`')
e = e[:i] + '          (`self.PayFor` (.z (`self.K2_GetActorLocation` _array_element)))\n          (`KismetArrayLibrary.Array_Add` (' + GSV + 'StrikeLosses` _asbp_lr_gs) (- (`self.MissPay`) (/ (`self.MissPay`) 2)))\n          (`KismetArrayLibrary.Array_Add` (`self.StrikeGains`) (/ (`self.MissPay`) 2)))))\n' + e[j:]
e = sub(e, '    (bind _outactors ', '    (`KismetArrayLibrary.Array_Clear` (`self.StrikeGains`))\n    (bind _outactors ')
out.append(e)
e = entry(gm_, 'StrikeBall')
e = sub(e, '(set `self.StrikeLoss` (`KismetMathLibrary.Clamp` Loss 0 (`' + CORE + 'BP_Minigame_PS.Points` _asbp_minigame_ps)))', '(set `self.StrikeLoss` Loss)')
i = e.index('        (`' + CORE + 'BP_MGModule_Score.AddScore`'); j = e.index('        (`self.SpawnSparks`')
e = e[:i] + e[j:]
e = sub(e, '      (if (> (`self.StrikeLoss`) 0)\n', '      (if (> (`|GetArrayItem` (`self.StrikeGains`) (`self.StrikeIdx`)) 0)\n        (`' + CORE + 'BP_MGModule_Score.AddScore` (`self.Score`) _returnvalue_5 (`|GetArrayItem` (`self.StrikeGains`) (`self.StrikeIdx`))))\n      (if (> (`self.StrikeLoss`) 0)\n')
out.append(e)

# rhythm: whole cycles fitted into the time left, the last bolt landing 1 to 2 s before time
out.append('''(event `BeginNext`
  ; as many equal cycles as fit the time left; the last one ends the round and pays double
''' + CASTGS + '''  (if _ok
    (set `self.StrikesLeft` (`KismetMathLibrary.Max` (`KismetMathLibrary.Round` (/ (+ (- (`KismetMathLibrary.Conv_IntToDouble` (''' + MGS + '''TimeLeft` _gs)) 2.0) (`self.RestSeconds`)) (+ (`self.ChargeSeconds`) (`self.RestSeconds`)))) 1))
    (set ''' + GSV + '''bLastStrike` _gs (<= (`self.StrikesLeft`) 1))
    (if (<= (`self.StrikesLeft`) 1)
      (`self.Shout` "LAST STRIKE! DOUBLE"))
    (`self.BeginCharge` (- (/ (+ (- (`KismetMathLibrary.Conv_IntToDouble` (''' + MGS + '''TimeLeft` _gs)) 2.0) (`self.RestSeconds`)) (`KismetMathLibrary.Conv_IntToDouble` (`self.StrikesLeft`))) (`self.RestSeconds`)))))''')
out.append('''(event `NextCharge`
''' + CASTGS + '''  (if (and _ok (== (''' + MGS + '''Phase` _gs) 1))
    (`self.BeginNext`)))''')
out.append('''(event `StormTick`
''' + CASTGS + '''  (if (and _ok (and (== (''' + MGS + '''Phase` _gs) 1) (== (`self.StormPhase`) 1)))
    ; the clock was moved on (dev menu): fit a new last charge in
    (if (and (> (''' + MGS + '''TimeLeft` _gs) 3) (> (- (`self.PhaseEndsAt`) (`GameStateBase.GetServerWorldTimeSeconds` _gs)) (+ (`KismetMathLibrary.Conv_IntToDouble` (''' + MGS + '''TimeLeft` _gs)) 0.5)))
      (`self.BeginNext`))
    (`self.PickRods`)
    (set ''' + GSV + '''StormCharge` _gs (`KismetMathLibrary.FClamp` (/ (- (`GameStateBase.GetServerWorldTimeSeconds` _gs) (`self.PhaseStartAt`)) (`KismetMathLibrary.FMax` (- (`self.PhaseEndsAt`) (`self.PhaseStartAt`)) 0.1))))))''')

e = entry(gm_, 'PayTick').replace('(event `PayTick`', '(event `LeadTick`\n  ; playtest log only: who is in which band and who leads, once a second')
e = sub(e, ' (not (`self.bFinaleStarted`))', ' true')
i = e.index('        (if (> _pay 0)'); j = e.index('        (if (> _points')
out.append(e[:i] + e[j:])

e = entry(gm_, 'self.StartRound')
e = sub(e, '"PayTick"', '"LeadTick"')
e = sub(e, '  (set `self.bFastAnnounced` false)\n  (set `self.bFinaleStarted` false)\n', '  (set ' + GSV + 'PayZs` _asbp_lr_gs (`self.BandZs`))\n  (set ' + GSV + 'PayAmts` _asbp_lr_gs (`self.BandPays`))\n  (set ' + GSV + 'PayFloorZ` _asbp_lr_gs (`self.FloorZ`))\n')
e = sub(e, '(`self.BeginCharge` (`self.ChargeSeconds`))', '(`self.BeginNext`)')
out.append(e)
e = entry(gm_, 'self.ResetArena')
e = sub(e, '"PayTick"', '"LeadTick"')
for t in ('FinaleStrike', 'FinaleEnd'): e = sub(e, '  (`KismetSystemLibrary.K2_ClearTimer` self "%s")\n' % t, '')
e = sub(e, '  (set `self.bFinaleStarted` false)\n  (set `self.bFastAnnounced` false)\n', '')
e = sub(e, '    (set `' + CORE + 'BP_Minigame_GS.bFinale` _asbp_lr_gs false)', '    (set ' + GSV + 'bLastStrike` _asbp_lr_gs false)')
out.append(e)
out += ['(event `%s` :!delete)' % n for n in ('PayTick', 'StartFinale', 'FinaleStrike', 'FinaleEnd')]
await write('BP_MG_LightningRod_GM', '\n\n'.join(out))

# HUD: bottom right says what the next strike is worth to you where you are now
pc = old('BP_LR_PC')
e = entry(pc, 'FeedStatus')
i = e.index('      (else')
e = e[:i] + '''      (elif (or (== (''' + GSV + '''StormPhase` State) 1) (== (''' + GSV + '''StormPhase` State) 2))
        (`self.ReadPay` State)
        (if (`KismetArrayLibrary.Array_Contains` (''' + GSV + '''Rods` State) (`self.PlayerState`))
          (`/Game/BallMania/UI/Widgets/WBP_HudFrame.SetStatus` _aswbp_hud_frame (`KismetStringLibrary.Concat_StrStr` "HIGHEST: +" (`KismetStringLibrary.Conv_IntToString` (/ (`self.PayNow`) 2))) (`KismetMathLibrary.MakeColor` 0.95 0.12 0.22))
          (elif (> (`self.PayNow`) 0)
            (`/Game/BallMania/UI/Widgets/WBP_HudFrame.SetStatus` _aswbp_hud_frame (`KismetStringLibrary.Concat_StrStr` "NEXT STRIKE: +" (`KismetStringLibrary.Conv_IntToString` (`self.PayNow`))) (`KismetMathLibrary.MakeColor` 0.1 0.55 0.2))
            (else
              (`/Game/BallMania/UI/Widgets/WBP_HudFrame.SetStatus` _aswbp_hud_frame "TOO LOW: +0" (`KismetMathLibrary.MakeColor` 0.25 0.25 0.3)))))
        (else
          (`/Game/BallMania/UI/Widgets/WBP_HudFrame.SetStatus` _aswbp_hud_frame "" (`KismetMathLibrary.MakeColor` 0.95 0.12 0.22)))))))'''
read = '''(event `ReadPay`
  (params (State :type "''' + R + '''BP_LR_GS Object Reference"))
  ; the host's bands, read here so the number follows the ball with no lag
  (set `self.PayNow` 0)
  (bind _z (- (.z (`self.K2_GetActorLocation` (`self.K2_GetPawn`))) (''' + GSV + '''PayFloorZ` State)))
  (for _i (range (`KismetArrayLibrary.Array_Length` (''' + GSV + '''PayZs` State)))
    (if (and (>= _z (`|GetArrayItem` (''' + GSV + '''PayZs` State) _i)) (< _i (`KismetArrayLibrary.Array_Length` (''' + GSV + '''PayAmts` State))))
      (set `self.PayNow` (`|GetArrayItem` (''' + GSV + '''PayAmts` State) _i))))
  (if (''' + GSV + '''bLastStrike` State)
    (set `self.PayNow` (* (`self.PayNow`) 2))))'''
await write('BP_LR_PC', read + '\n\n' + e)

# the bolt: a struck ball gets half pay, it does not lose points
b = old('BP_LR_Bolt')
t1 = entry(b, 'TellStruck'); i = t1.index('(`KismetStringLibrary.Concat_StrStr` "STRUCK! -"'); j = t1.index(' "STRUCK!" (>', i)
t1 = t1[:i] + '"HIT! HALF PAY"' + t1[j:]
t2 = entry(b, 'TellFeed'); i = t2.index('(`KismetMathLibrary.SelectString` (`KismetStringLibrary.Concat_StrStr` " STRUCK  -"'); j = t2.index(') _col', i)
t2 = t2[:i] + '" STRUCK"' + t2[j:]
t3 = entry(b, 'Fire'); i = t3.index('(`KismetMathLibrary.SelectString` (`KismetStringLibrary.Concat_StrStr` "ZAP! -"')
t3 = t3[:i] + '"ZAP!"))'
await write('BP_LR_Bolt', '\n\n'.join((t1, t2, t3)).replace('"ZAP! -N" over', '"ZAP!" over').replace('"STRUCK! -N" on', '"HIT! HALF PAY" on'))

res = {}
for n in ('BP_LR_GS', 'BP_MG_LightningRod_GM', 'BP_LR_PC', 'BP_LR_Bolt', 'BP_MG_LightningSquare_GM'):
    lib.compile_blueprint(u.load_asset(R + n))
c = u.get_default_object(u.load_class(None, R + 'BP_MG_LightningRod_GM.BP_MG_LightningRod_GM_C'))
for k, v in dict(BandPays=[1, 2, 5, 8], LastMult=2, ChargeSeconds=5.5, RestSeconds=2.0, StrikeOut=900.0).items(): c.set_editor_property(k, v)
for n in ('BP_LR_GS', 'BP_MG_LightningRod_GM', 'BP_LR_PC', 'BP_LR_Bolt', 'BP_MG_LightningSquare_GM'):
    res[n] = u.EditorAssetLibrary.save_loaded_asset(u.load_asset(R + n), False)

# walls: 30 m of invisible, balls-only wall instead of 8 m, so nothing thrown off a raised lift clears it
les = u.get_editor_subsystem(u.LevelEditorSubsystem)
w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if w.get_name() != 'LightningRod': les.load_level(R + 'LightningRod')
walls = [a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label().startswith('Wall_')]
assert len(walls) == 24, len(walls)
for a in walls:
    l, s = a.get_actor_location(), a.get_actor_scale3d()
    a.set_actor_location(u.Vector(l.x, l.y, 2000.0 + 1500.0), False, True); a.set_actor_scale3d(u.Vector(s.x, s.y, 30.0))
res['walls'] = len(walls); res['level'] = les.save_current_level()
res
