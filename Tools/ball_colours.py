"""The 40 ball colours, any of them as main or trim, and the metres rolled that boost trails stream by. Run with no PIE:

    python Tools/mp_test/run.py Tools/ball_colours.py

Safe to run again: it adds what is missing and leaves what is there. Rules: docs/customise.md.
  BP_Minigame_PS.BallIndex, BP_Character.ColorIndex   the seat, 0 to 11, never shared: keys, spawn slots, saves
  BP_Minigame_PS.LookMain                             the colour that player chose, a place in DA_Looks.Colours, never shared either
BFL_Look (Tools/customise_wear/BFL_Look.bp) turns one into the other: MainOf(player), SeatMain(state, seat), SeatColours(state, ink).
More colours: add rows to NEW (never in between: saved looks store the place) and run this.
"""
T_ = open('G:/Documents/Projects/BallMania/Tools/customise_wear.py', encoding='utf-8').read()
exec(T_[:T_.index('\nSTEPS = dict(')])
MG, UI = B + 'Minigames/', B + 'UI/'
GM, HUD, FRAME, ROW, MENU = MG + 'Core/BP_Minigame_GM', UI + 'WBP_MinigameHUD', UI + 'Widgets/WBP_HudFrame', UI + 'Widgets/WBP_HudScoreRow', UI + 'WBP_MainMenu'
BHUD, EMBER, ZT = B + 'Board/UI/WBP_BoardHUD', MG + 'Meltdown/BP_MD_Ember', MG + 'ZombieTag/BP_ZT_Ball'
BI, CRATE, CEB, DR, SHU, PVB = MG + 'ButtonIt/BP_BI_Ball', MG + 'CrateExpectations/BP_CE_Crate', MG + 'CrateExpectations/BP_CE_Ball', MG + 'DucksInARow/BP_DR_Ball', MG + 'Shunt/BP_MG_Shunt_GM', MG + 'PinsVsBalls/BP_PvB_Character'
TOKENS.update({'@FRAME.': FRAME + '.', '@BGS.': BGS + '.'})
# four to a row in the menu, each row a family
NEW = (('CANDY', 1, .40, .62), ('MAGENTA', .75, .015, .45), ('CORAL', 1, .22, .18), ('CRIMSON', .36, .005, .03),
       ('PEACH', 1, .52, .34), ('CARAMEL', .50, .17, .035), ('GOLD', .62, .32, .03), ('SAND', .62, .44, .24),
       ('NEON', .42, 1, .05), ('MINT', .32, .80, .50), ('SEAFOAM', .10, .50, .32), ('FOREST', .012, .13, .045),
       ('CYAN', .03, .72, .85), ('COBALT', .01, .36, 1), ('DENIM', .07, .17, .36), ('OLIVE', .20, .19, .015),
       ('LILAC', .52, .40, .90), ('VIOLET', .20, .06, .85), ('PLUM', .13, .012, .10), ('MAUVE', .36, .15, .25),
       ('SILVER', .50, .52, .56), ('STEEL', .24, .32, .42), ('GREY', .16, .16, .18), ('COCOA', .13, .06, .04))
# how the first twelve have always been written on white cards; the others are darkened to the same reading weight
INK = ((.02, .16, .75), (.8, .02, .02), (.02, .36, .04), (.85, .38, 0), (.28, .03, .52), (0, .3, .4), (.85, .05, .28), (.85, .14, 0), (.16, .4, 0), (.02, .02, .14), (.2, .07, .02), (.03, .03, .03))
# Ducks in a Row: how much each colour's bandana is darkened against the water and the yellow ducks, by colour
BAND = [1, 1, .55, .6, 1, .45, 1, 1, 1, 1, 1, .2,  1, 1, .45, .6] + [1, 1, 1, 1,  1, 1, .7, .8,  .7, .7, .5, 1,  .5, 1, 1, 1,  1, 1, 1, 1,  1, 1, 1, .6]

_kind = kind
def kind(t): return lib.get_struct_type(u.LinearColor.static_struct()) if t == 'colour' else _kind(t)


async def once(path, event, mark, *swaps, graph='EventGraph/'):
    """An event with its swaps made, or None when mark is in it already. A swap is (old, new[, times])."""
    t = (await call_tool(DSL + '.Read', assetPath=path, scope=graph + event))['dsl']
    if tok(mark) in t: return None
    for a, b, *n in swaps:
        a, b = tok(a), tok(b)
        assert t.count(a) == (n or [1])[0], (path, event, t.count(a), a)
        t = t.replace(a, b)
    return (path, t)


new = add_vars(CAT, dict(Inks=['colour'])) + add_vars(PS, dict(LookMain='int'), net=True) + add_vars(CHAR, dict(LookMain='int', FxRun='real'))
new += add_vars(STUDIO, dict(MenuMain='int')) + add_vars(STAGE, dict(TrailRun='real')) + add_vars(ROW, dict(SeenCol='colour')) + add_vars(CRATE, dict(HolderMain='int', ShownMain='int'), 'State')
new += add_vars(DIE, dict(FaceWords='string', PaintedWords='string'), 'State')
def cdo(p): return u.get_default_object(u.load_object(None, p + '.' + p.split('/')[-1] + '_C'))
for p, k in ((PS, 'LookMain'), (CHAR, 'LookMain'), (STUDIO, 'MenuMain'), (CRATE, 'ShownMain')): cdo(p).set_editor_property(k, -1)
lib.set_blueprint_variable_tooltip(u.load_asset(PS), 'LookMain', 'The main colour this player chose: its place in DA_Looks.Colours, never the same for two players. -1: not chosen yet, their seat\'s colour (BallIndex). Read it with BFL_Look.MainOf')
lib.set_blueprint_variable_tooltip(u.load_asset(CAT), 'Inks', 'Each colour dark enough to be read on a white card; same order as Colours')

d = u.load_asset(B + 'Customise/DA_Looks')
cols, names = list(d.get_editor_property('Colours')), [str(n) for n in d.get_editor_property('ColourNames')]
assert len(cols) == len(names) >= 16
for i, (n, *c) in enumerate(NEW, 16):                     # short names: a score row cuts one longer than about seven letters beside (YOU)
    if i == len(names): names.append(n); cols.append(None)
    names[i], cols[i] = n, u.LinearColor(*c, 1)
lum = lambda c: .2126*c.r + .7152*c.g + .0722*c.b
def dark(c):
    c = u.LinearColor(*(x**1.8 for x in (c.r, c.g, c.b)), 1) if lum(c) > .26 else c      # purer first, or a pastel goes muddy
    return u.LinearColor(*(x*min(1, .26/lum(c)) for x in (c.r, c.g, c.b)), 1)
for k, v in dict(Colours=cols, ColourNames=names, Inks=[u.LinearColor(*c, 1) for c in INK] + [dark(c) for c in cols[12:]]).items(): d.set_editor_property(k, v)
assert len(BAND) == len(cols)
cdo(DR).set_editor_property('BandK', BAND)

for p in (CAT, PS, CHAR, STUDIO, STAGE, CRATE, DIE, DR): await compiled(p)
warn = await write(LOOK, source('BFL_Look'))
GS = '(`GameplayStatics.GetGameState`)'
LAST, MINE = '(- (@ALength` (`@CAT.Colours` _looks)) 1)', '(`|GetArrayItem` (`self.BallColours`) (mod (@KMax` (`self.ColorIndex`)) 12))'
BI_ = '(`@PS.BallIndex` _asbp_minigame_ps)'
NUM = '(`KismetStringLibrary.Conv_IntToString` (`self.%s`))'
KEY = '(+ (* (`self.LookMain`) 100) (`self.ColorIndex`))'
jobs = [
    # who carries it, who gives it
    await once(PS, 'self.ReceiveCopyProperties', 'LookMain', ('  (set `@PS.LookSecondary` _asbp', '  (set `@PS.LookMain` _asbp_minigame_ps (`self.LookMain`))\n  (set `@PS.LookSecondary` _asbp')),
    await once(PC, 'Server_SetLook', 'LookMain', ('(< Colour 12)', '(< Colour (@ALength` (`@CAT.Colours` _looks)))'), ('(!= Colour ' + BI_ + ')', '(!= Colour (`@PS.LookMain` _asbp_minigame_ps))'),
        ('          (set `@PS.BallIndex` _asbp_minigame_ps Colour)\n          (if (@SIsValid` _asbp_character)\n            (set `@CHAR.ColorIndex` _asbp_character Colour)))))\n',
         '          ; the seat (BallIndex) stays: points, spawn places and board saves are kept by it\n          (set `@PS.LookMain` _asbp_minigame_ps Colour))))\n    (if (< (`@PS.LookMain` _asbp_minigame_ps) 0)\n      (set `@PS.LookMain` _asbp_minigame_ps (`@LOOK.FreeMain` ' + GS + ' _asbp_minigame_ps ' + BI_ + ')))\n'),
        ('  (bind _asbp_character (cast `/Game/BallMania/Core/Characters/BP_Character` (`self.K2_GetPawn`) :!pure true))\n', '')),
    await once(PC, 'IsColourFree', 'MainOf', (BI_, '(`@LOOK.MainOf` _array_element)'), ("; host only: true when no other player's ball has this colour", "; host only: true when no other player shows this main colour"), graph=''),
    await once(GM, 'self.K2_OnRestartPlayer', 'LookMain', ('(set `@PS.BallIndex` _asbp_minigame_ps _index))\n', '(set `@PS.BallIndex` _asbp_minigame_ps _index))\n  ; a colour nobody else shows until their own choice arrives (Server_SetLook)\n  (if (< (`@PS.LookMain` _asbp_minigame_ps) 0)\n    (set `@PS.LookMain` _asbp_minigame_ps (`@LOOK.FreeMain` _asbp_minigame_gs _asbp_minigame_ps ' + BI_ + ')))\n')),
    await once(MGS, 'BallName', 'SeatMain', ('(`|GetArrayItem` (`|MakeArray` "BLUE" "RED" "GREEN" "YELLOW" "PURPLE" "TEAL" "PINK" "ORANGE" "LIME" "NAVY" "BROWN" "BLACK") (mod (@KMax` Index) 12))',
        '(`|GetArrayItem` (`@CAT.ColourNames` (`@LOOK.Catalog`)) (`@LOOK.SeatMain` self Index))'), ("the player's Steam name, or its colour", "the player's Steam name, or the colour they chose"), graph=''),
    # the ball
    (CHAR, entries(source('BP_Character'))['ReadBoostLook']),
    await once(CHAR, 'ApplyColour', NUM % 'LookMain', ('  (`self.ReadBoostLook`)\n  ; games', '  ; games'), ('primary colour from ColorIndex; secondary', 'primary colour from LookMain, by way of BallColours[ColorIndex]; secondary'),
        ('(`|MakeArray` ' + NUM % 'ColorIndex', '(`|MakeArray` ' + NUM % 'LookMain' + ' ' + NUM % 'ColorIndex')),
    await once(CHAR, 'FxStreaks', 'FxRun', ('  (if (`self.bFxStreak`)\n', '  ; metres rolled while the streaks show: a trail\'s bits stream past by this, so they fly by as fast as the ball rolls\n  (if (`self.bFxStreak`)\n    (set `self.FxRun` (+ (`self.FxRun`) (* (* (@KVSize` (`self.GetVelocity`)) Dt) 0.01)))\n    ' + CARD + '14 (`self.FxRun`))\n'),
        ('(.z (@KClampVectorSize` (`self.FxSlow`) 0.0 1500.0)) 0.15))', '(.z (@KClampVectorSize` (`self.FxSlow`) 0.0 1500.0)) 0.15))\n    (elif (> (`self.FxRun`) 200.0)\n      (set `self.FxRun` 0.0))')),
    # the lobby, the customise menu, the portraits
    await once(LOBBY, 'OpenCustomise', 'MainOf', ('(`self.Stage`) ' + BI_, '(`self.Stage`) (@KMax` (`@LOOK.MainOf` _asbp_minigame_ps))'), ('(@KClamp` ' + BI_ + ' 0 11)', '(@KMax` (`@LOOK.MainOf` _asbp_minigame_ps))')),
    (STAGE, entries(source('BP_CustomiseStage'))['TrailTick']),
    await once(STAGE, 'SetLook', '(- (@ALength`', ('(@KClamp` Colour 0 11)', '(@KClamp` Colour 0 (- (@ALength` (`@CAT.Colours` (`@LOOK.Catalog`))) 1))')),
    await once(STUDIO, 'Make', 'SeatColours', ('  (if (< (@ALength` (`self.Portraits`)) 12)\n', '  ; its colour is its player\'s choice; on the main menu nobody is seated, so MenuMain says it\n  (set `self.Colours` (`@LOOK.SeatColours` ' + GS + '))\n  (if (>= (`self.MenuMain`) 0)\n    (@ASet` (`self.Colours`) Index (`|GetArrayItem` (`@CAT.Colours` (`@LOOK.Catalog`)) (`self.MenuMain`))))\n  (if (< (@ALength` (`self.Portraits`)) 12)\n'),
        ('(bind _returnvalue (`KismetStringLibrary.Concat_StrStr` (', '(bind _returnvalue (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_ColorToString` (`|GetArrayItem` (`self.Colours`) Index)) ('), ('(`KismetStringLibrary.Conv_IntToString` Extra))))))))', '(`KismetStringLibrary.Conv_IntToString` Extra)))))))))'),
        ('one flat photo of a ball per colour in its', 'one flat photo of a ball per seat in its')),
    await once(MENU, 'TickPortrait', 'MenuMain', ('(`@SAVE.LookColour` _settings) 0 11)', '(`@SAVE.LookColour` _settings) 0 (- (@ALength` (`@CAT.Colours` (`@LOOK.Catalog`))) 1))'),
        ('; the studio keeps one photo per ball colour; the saved main colour is one of the 12 ball colours\n', '; the studio keeps one photo per seat. Nobody is seated here: the first one, in the saved main colour\n      (set `@STUDIO.MenuMain` (`self.StudioRef`) _returnvalue)\n'),
        ('(`self.StudioRef`) _returnvalue (', '(`self.StudioRef`) 0 ('), ('(!= _returnvalue (`self.PortraitIdx`))', '(!= (`self.PortraitIdx`) 7)'), ('(`self.StudioRef`)) _returnvalue))', '(`self.StudioRef`)) 0))'), ('(set `self.PortraitIdx` _returnvalue)', '(set `self.PortraitIdx` 7)'), graph=''),
    # the HUDs: Colours is by seat, filled again from who sits there
    await once(FRAME, 'Refresh', 'SeatColours', ('0.2))\n', '0.2))\n      (set `self.Colours` (`@LOOK.SeatColours` State true))\n')),
    await once(HUD, 'self.Tick', 'SeatColours', ('    (`self.Count` _asbp_minigame_pc _asbp_minigame_gs)\n', '    (set `self.Colours` (`@LOOK.SeatColours` _asbp_minigame_gs true))\n    (`self.Count` _asbp_minigame_pc _asbp_minigame_gs)\n')),
    await once(HUD, 'Draw', 'ColourNames', ('(`|GetArrayItem` (`self.NameList`) (mod (@KMax` ' + BI_ + ') 12))', '(`|GetArrayItem` (`@CAT.ColourNames` (`@LOOK.Catalog`)) (@KMax` (`@LOOK.MainOf` _asbp_minigame_ps)))')),
    await once(ROW, 'Fill', 'SeenCol', ('  (if (!= Ball (`self.SeenBall`))\n', '  (if (or (!= Ball (`self.SeenBall`)) (@KNotEqual_LinearColorLinearColor` BallCol (`self.SeenCol`)))\n    (set `self.SeenCol` BallCol)\n')),
    # a photo is kept by seat, and a seat can pass to somebody else in the middle of a round: the dot stands in until the studio has them
    await once(ROW, 'FindPortrait', 'SeatColours', ('      (if (@SIsValid` (`|GetArrayItem` (`@STUDIO.Portraits` _asbp_ball_studio) Ball))\n',
        '      (if (and (@SIsValid` (`|GetArrayItem` (`@STUDIO.Portraits` _asbp_ball_studio) Ball)) (@KEqualEqual_LinearColorLinearColor` (`|GetArrayItem` (`@STUDIO.Colours` _asbp_ball_studio) Ball) (`|GetArrayItem` (`@LOOK.SeatColours` ' + GS + ') Ball)))\n')),
    # the board (Tools/board/src has the same)
    await once(BHUD, 'HudTick', 'SeatColours', ('  (if (== (`@MGS.Phase` _asbp_board_gs) 0)\n', '  ; each player\'s colour by seat, dark enough for the white cards\n  (set `self.Colours` (`@LOOK.SeatColours` _asbp_board_gs true))\n  (if (== (`@MGS.Phase` _asbp_board_gs) 0)\n')),
    await once(BHUD, 'PaintJarRow', 'MainOf', ('(@KClamp` _ballindex 0', '(@KClamp` (`@LOOK.MainOf` Player) 0')),
    await once(BGS, 'SyncLook', 'MainOf', ('; the colour too: a saved customise colour arrives after the ball is unpossessed, so it changes BallIndex without reaching the piece\n', '; the seat and the chosen colour too: a piece is unpossessed, so it can\'t read them from its player\n    (set `@CHAR.LookMain` _piece (`@LOOK.MainOf` Player))\n')),
    await once(DIE, 'PickFace', 'FaceWords', ('  ; faces: they are painted again when it changes (a new', '  ; faces, and FaceWords the colours on them: they are painted again when either changes (a new'),
        ('  (if (and (!= (`self.FaceKey`) (`self.PaintedKey`)) (or', '  (set `self.FaceWords` ' + NUM % 'FaceKey' + ')\n  (if (> (`self.FaceKey`) 0)\n    (for _who (`@BGS.Order` State)\n      (set `self.FaceWords` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`self.FaceWords`) "/") (`KismetStringLibrary.Conv_IntToString` (`@LOOK.MainOf` _who))))))\n  (if (and (`KismetStringLibrary.NotEqual_StrStr` (`self.FaceWords`) (`self.PaintedWords`)) (or'),
        ('    (set `self.PaintedKey` (`self.FaceKey`))\n', '    (set `self.PaintedWords` (`self.FaceWords`))\n    (set `self.PaintedKey` (`self.FaceKey`))\n')),
    # single games
    await once(EMBER, 'self.ReceiveTick', 'SeatMain', ('    (if (and (!= (`self.Painted`) (`self.BallIndex`)) (>= (`self.BallIndex`) 0) (< (`self.BallIndex`) (@ALength` (`self.EmberRGB`))))\n      (set `self.Painted` (`self.BallIndex`))\n      (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.MarkerLight`) "TeamTint" (`|GetArrayItem` (`self.EmberRGB`) (`self.BallIndex`))))\n',
        '    (if (>= (`self.BallIndex`) 0)\n      (bind _main (`@LOOK.SeatMain` _asbp_md_gs (`self.BallIndex`)))\n      (if (!= (`self.Painted`) _main)\n        (set `self.Painted` _main)\n        (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.MarkerLight`) "TeamTint" (@KConv_LinearColorToVector` (`|GetArrayItem` (`@CAT.Colours` (`@LOOK.Catalog`)) _main)))))\n')),
    await once(ZT, 'ZombieLook', '(- (@ALength`', ('(@KClamp` (`self.LookSecondary`) 0 15)', '(@KClamp` (`self.LookSecondary`) 0 (- (@ALength` (`@CAT.Colours` (`@LOOK.Catalog`))) 1))')),
    await once(ZT, 'MarkerLook', '(`self.AppliedLook`)', ('(`KismetStringLibrary.Concat_StrStr` (`self.TagName`) ' + NUM % 'MarkKeyNow' + ')', '(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`self.TagName`) ' + NUM % 'MarkKeyNow' + ') (`self.AppliedLook`))', 2)),
    await once(BI, 'PaintButton', '@CAT.Colours', ('(`|GetArrayItem` (`self.BallColours`) (mod (@KMax` (`self.LookSecondary`)) 12))', '(`|GetArrayItem` (`@CAT.Colours` (`@LOOK.Catalog`)) (@KMax` (`self.LookSecondary`)))')),
    await once(CRATE, 'DrawFill', 'HolderMain', ('  (if (!= (`self.HolderNo`) (`self.ShownHolder`))\n    (set `self.ShownHolder` (`self.HolderNo`))\n', '  (set `self.HolderMain` -1)\n  (if (>= (`self.HolderNo`) 0)\n    (set `self.HolderMain` (`@LOOK.SeatMain` ' + GS + ' (`self.HolderNo`))))\n  (if (or (!= (`self.HolderNo`) (`self.ShownHolder`)) (!= (`self.HolderMain`) (`self.ShownMain`)))\n    (set `self.ShownHolder` (`self.HolderNo`))\n    (set `self.ShownMain` (`self.HolderMain`))\n')),
    (CRATE, tok('(event `TintFill`\n  ; the colour of whoever holds the lid\n  (if (>= (`self.HolderMain`) 0)\n    (`self.TintWith` (`|GetArrayItem` (`@CAT.Colours` (`@LOOK.Catalog`)) (`self.HolderMain`)))))')),
    await once(CEB, 'ShowMarks', 'LookMain', ('(!= (`self.ColorIndex`) (`self.MarkedFor`))', '(!= ' + KEY + ' (`self.MarkedFor`))'), ('(set `self.MarkedFor` (`self.ColorIndex`))', '(set `self.MarkedFor` ' + KEY + ')')),
    await once(DR, 'ShowLine', 'LookMain', ('(!= (`self.ColorIndex`) (`self.PaintedFor`))', '(!= ' + KEY + ' (`self.PaintedFor`))')),
    await once(DR, 'PaintDucks', 'LookMain', ('(set `self.PaintedFor` (`self.ColorIndex`))', '(set `self.PaintedFor` ' + KEY + ')'), ('(`self.BandK`) (mod (@KMax` (`self.ColorIndex`)) 12))', '(`self.BandK`) (@KSelectInt` (`self.LookMain`) (mod (@KMax` (`self.ColorIndex`)) 12) (>= (`self.LookMain`) 0)))')),
    await once(PVB, 'Dress', 'LookMain', ('(+ (`self.ColorIndex`) 1)', '(+ ' + KEY + ' 1000)', 2)),
    (SHU, tok('''(fn `BotColour`
  (returns (Index :type Integer))
  (locals (Found :type Integer) (Used :type Boolean))
  ; the first seat no ball in the yard has, players and other fillers alike, and (first time round) whose colour nobody shows. FreeColour only knows the players
  (set `local.Found` -1)
  (for _try (range 24)
    (if (< (`local.Found`) 0)
      (set `local.Used` false)
      (for _ball (`self.Balls`)
        (if (or (== (`@CHAR.ColorIndex` _ball) (mod _try 12)) (and (< _try 12) (== (`@LOOK.MainOf` (`Pawn.PlayerState` _ball)) _try)))
          (set `local.Used` true)))
      (if (not (`local.Used`))
        (set `local.Found` (mod _try 12)))))
  (return (@KMax` 0 (`local.Found`))))''')),
]
menu_ = [await once(CUS, 'Refresh', 'MainOf', ('(set `self.Taken` (`|MakeArray` false false false false false false false false false false false false))', '(@AClear` (`self.Taken`))\n  (@AResize` (`self.Taken`) (@ALength` _colours))'),
            ('(if (and (>= ' + BI_ + ' 0) (< ' + BI_ + ' 12))\n            (@ASet` (`self.Taken`) ' + BI_ + ' true))', '(if (>= (`@LOOK.MainOf` _array_element) 0)\n            (@ASet` (`self.Taken`) (`@LOOK.MainOf` _array_element) true))'),
            ('(`|MakeArray` 16 (@ALength` _patterns)', '(`|MakeArray` (@ALength` _colours) (@ALength` _patterns)'), ('one grid of all 16 colours', 'one grid of every colour')),
         await once(CUS, 'self.Construct', '@CAT.Colours', ('(range (@KMax` 16 (', '(range (@KMax` (@ALength` (`@CAT.Colours` (`@LOOK.Catalog`))) (')),
         (CUS, tok("(fn `CanBeMain`\n  (params (Index :type Integer))\n  (returns (bCan :type Boolean))\n  ; any colour that is nobody else's main\n  (return (not (`|GetArrayItem` (`self.Taken`) Index))))")),
         *((CUS, e) for k, e in entries(source('WBP_Customise')).items() if k in ('Equip', 'FillTile', 'ItemLabel'))]
todo, out = {}, {}
for j in jobs + menu_:
    if j: todo.setdefault(j[0], []).append(j[1].strip())
for path, texts in todo.items():
    name = path.split('/')[-1]
    try: out[name] = [w for w in await write(path, '\n\n'.join(texts))] + [E.save_asset(path, False)]
    except Exception as e: out[name] = 'FAILED ' + str(e)[:900]
dict(new=new, warn=warn, colours=len(cols), out=out, saved=[E.save_asset(p, False) for p in (CAT, B + 'Customise/DA_Looks', LOOK, STUDIO, DR, CRATE)])
