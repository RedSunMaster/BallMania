"""Polar Shuffle on the HUD frame (23 December 2026): a meter to the ice breaking, held ICE BREAKS IN 3, who hit whom as an alert
or a feed line. WBP_PSh_HUD is now only the speed bar, with the wind's arrow at its end; WBP_PSh_Ring (the stop ring over a ball)
steps aside for your own ball. The game mode, game state, ball, stone and map are untouched. Stays disabled in the catalogue.

    python Tools/hud/games/polar_shuffle.py --apply            the graphs and class defaults
    python Tools/hud/games/polar_shuffle.py --layout --apply   the speed bar's parts first (throws away hand edits to WBP_PSh_HUD)"""
from kit import *
from kit import _dsl

for n, t, rep in (("Knocks", "[]Integer", True), ("KnockSeen", "[]Integer", False), ("KnockShown", INT, False), ("KnockWho", INT, False),
                  ("KnockStone", INT, False), ("KnockNear", FLOAT, False), ("IceTime", FLOAT, False), ("IceLast", FLOAT, False)): var("IPC", n, t, rep)
for n, t in (("TextSize", FLOAT), ("BarEms", FLOAT), ("BarHighEms", FLOAT), ("TopSpeed", FLOAT), ("GapEms", FLOAT), ("BarWide", FLOAT), ("BarHigh", FLOAT),
             ("BarY", FLOAT), ("RestY", FLOAT), ("GoalY", FLOAT), ("Entry", FLOAT), ("Edges", "[]" + FLOAT), ("bShow", BOOL), ("bShown", BOOL), ("WindSeen", FLOAT)): var("IHUD", n, t)
var("IRING", "bOwn", BOOL)

# ---- the controller: the host's copy works out who was hit, its owner's copy tells
event("IPC", """
(event `AddKnock`
  (params (Hitter :type "@IB Object Reference"))
  ; HUD frame: a stone remembers its hitter, or was knocked just now right beside it (a client's hit is a whole
  ; frame old when this runs, so a long frame needs a longer window); for a ball it is the other half of the referee's last pair, or the nearest ball
  (set `self.KnockWho` -1)
  (set `self.KnockStone` 0)
  (set `self.KnockNear` 100000.0)
  (for _each (~all "%(STONE)s")
    (bind (_stone _isstone) (cast `@IST` _each :!pure true))
    (if _isstone
      (if (or (and (== (`@IST.HitBy` _stone) Hitter) (< (- (`GameplayStatics.GetTimeSeconds`) (`@IST.HitAt` _stone)) (+ 0.15 (* 2.0 (`GameplayStatics.GetWorldDeltaSeconds`)))))
              (and (== (`@IST.Stage` _stone) 1) (< (- (~now) (`@IST.StageAt` _stone)) (+ 0.15 (* 2.0 (`GameplayStatics.GetWorldDeltaSeconds`)))) (< (`KismetMathLibrary.Vector_Distance2D` (`@IST.Home` _stone) (`Actor.K2_GetActorLocation` Hitter)) 100.0)))
        (set `self.KnockWho` (`@IST.OwnerIndex` _stone))
        (set `self.KnockStone` 1))))
  (bind (_ref _isref) (cast `@REF` (`GameplayStatics.GetActorOfClass` "%(REFC)s") :!pure true))
  (if (and _isref (< (`self.KnockWho`) 0))
    (if (and (== (`@REF.LastA` _ref) Hitter) (~valid (`@REF.LastB` _ref)))
      (set `self.KnockWho` (`@CH.ColorIndex` (`@REF.LastB` _ref)))
      (elif (and (== (`@REF.LastB` _ref) Hitter) (~valid (`@REF.LastA` _ref)))
        (set `self.KnockWho` (`@CH.ColorIndex` (`@REF.LastA` _ref))))))
  (if (< (`self.KnockWho`) 0)
    (for _other (~all "%(BALL)s")
      (bind (_ball _isball) (cast `@IB` _other :!pure true))
      (if (and _isball (!= _other Hitter))
        (bind _far (`KismetMathLibrary.Vector_Distance2D` (`Actor.K2_GetActorLocation` _other) (`Actor.K2_GetActorLocation` Hitter)))
        (if (< _far (`self.KnockNear`))
          (set `self.KnockNear` _far)
          (set `self.KnockWho` (`@CH.ColorIndex` _ball))))))
  (if (>= (`self.KnockWho`) 0)
    (`KismetArrayLibrary.Array_Add` (`self.Knocks`) (+ (+ (* (`@CH.ColorIndex` Hitter) 1000) (* (`self.KnockWho`) 10)) (`self.KnockStone`)))))

(event `TellKnocks`
  ; HUD frame: on the host, each player's controller watches the balls for a knock-out that paid and sends its own player
  ; who hit whom: hitter x 1000 + owner x 10 + 1 for a stone
  (if (< (`KismetArrayLibrary.Array_Length` (`self.KnockSeen`)) 12)
    (`KismetArrayLibrary.Array_Resize` (`self.KnockSeen`) 12))
  (bind _balls (~all "%(BALL)s"))
  (for _each _balls
    (bind (_ball _isball) (cast `@IB` _each :!pure true))
    (if _isball
      (bind _at (mod (`KismetMathLibrary.Max` (`@CH.ColorIndex` _ball) 0) 12))
      (if (!= (`@IB.HitCount` _ball) (`|GetArrayItem` (`self.KnockSeen`) _at))
        (if (and (> (`@IB.HitCount` _ball) (`|GetArrayItem` (`self.KnockSeen`) _at)) (> (`@IB.HitPay` _ball) 0))
          (`self.AddKnock` _ball))
        (`KismetArrayLibrary.Array_Set` (`self.KnockSeen`) _at (`@IB.HitCount` _ball) true)))))

(event `TellNews`
  (params %(F)s (Msg :type String) (Col :type "LinearColor Structure"))
  ; HUD frame: news about you. While the ice is counting down the alert's place is taken, so it goes in the feed instead of
  ; turning up three seconds late
  (if (~inrange (`self.IceTime`) -3.2 0.0)
    (`@FR.PushFeed` Frame Msg Col)
    (else
      (`@FR.PushAlert` Frame Msg Col 2 1.5))))

(event `TellNotice`
  ; HUD frame: the host's word to this player. +N is the frame's own, and a knock-out comes with its names in Knocks
  (bind (_frame _isframe) (cast `@FR` (`self.HudFrame`) :!pure true))
  (if _isframe
    (if (== (`self.Notice`) "SPLASH")
      (`self.TellNews` _frame "SPLASH!" %(BLUE)s)
      (elif (== (`self.Notice`) "TOO SHORT")
        (`@FR.PushValue` _frame "TOO SHORT" %(ORANGE)s)))))

(event `ShowKnock`
  (params %(F)s (State :type "@IGS Object Reference") (Pack :type Integer))
  ; HUD frame: a hit you gave or took is an alert, the rest a feed line, so nobody reads it twice. Losing a stone costs nothing: the feed
  (bind _by (/ Pack 1000))
  (bind _who (/ (mod Pack 1000) 10))
  (bind _stone (== (mod Pack 10) 1))
  (bind (_mine _isps) (cast `@PS` (`self.PlayerState`) :!pure true))
  (bind _byname (`@GS.BallName` State _by))
  (bind _whoname (`@GS.BallName` State _who))
  (bind _bycol (`@FR.BallColour` Frame _by))
  (if _isps
    (if (== (`@PS.BallIndex` _mine) _by)
      (`self.TellNews` Frame (~selS "YOU HIT A STONE!" (~cat "YOU HIT " (~cat _whoname "!")) _stone) %(GOLD)s)
      (elif (and (== (`@PS.BallIndex` _mine) _who) (not _stone))
        (`self.TellNews` Frame (~cat _byname " HIT YOU!") %(RED)s)
        (elif (== (`@PS.BallIndex` _mine) _who)
          (`@FR.PushFeed` Frame (~cat _byname " HIT YOUR STONE") _bycol)
          (else
            (`@FR.PushFeed` Frame (~cat _byname (~cat " HIT " (~cat _whoname (~selS "'S STONE" "" _stone)))) _bycol)))))))

(event `FeedIce`
  (params %(F)s (State :type "@IGS Object Reference"))
  ; HUD frame: fills until the floe breaks off, then goes for the rest of the round. IceTime counts up to 0 at the break
  (set `self.IceLast` (`self.IceTime`))
  (set `self.IceTime` (~selF (- (- (~now) (`@IGS.Epoch` State)) (`@IGS.BreakTime` State)) -99.0 (and (== (`@GS.Phase` State) 1) (>= (`@IGS.Epoch` State) 0.0))))
  (if (~inrange (`self.IceTime`) -90.0 0.6)
    (`@FR.SetMeter` Frame (~clamp (+ 1.0 (/ (`self.IceTime`) (~max (`@IGS.BreakTime` State) 1.0))) 0.0 1.0) %(ICE)s 1 (- 1.0 (/ 3.0 (~max (`@IGS.BreakTime` State) 1.0))) false)
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_IceCrackGlyph.T_UI_IceCrackGlyph")
    (else
      (`@FR.HideMeter` Frame)))
  (`@FR.SetHeldUrgent` Frame true)
  (`@FR.SetHeldAlert` Frame (~selS (~cat "ICE BREAKS IN " (~str (~ceil (~abs (`self.IceTime`))))) "" (and (> (`self.IceTime`) -3.0) (< (`self.IceTime`) 0.0))) %(ORANGE)s)
  (if (and (>= (`self.IceTime`) 0.0) (~inrange (`self.IceLast`) -5.0 0.0))
    (if (< (`self.IceLast`) 0.0)
      (`@FR.PushAlert` Frame "ICE BROKEN!" %(RED)s 3 1.6)))
  ; the game mode's own shout at the same moment would say it twice
  (if (== (`@GS.Callout` State) "THE ICE IS CRACKING!")
    (set `@FR.LastCallout` Frame (`@GS.CalloutId` State))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Polar Shuffle adds to the shared frame. The speed bar is the game's own widget, WBP_PSh_HUD
  (bind (_gs _isgs) (cast `@IGS` (~state) :!pure true))
  (if _isgs
    (`@FR.SetControls` Frame "" "-" "-")
    (`self.FeedIce` Frame _gs)
    (if (== (`@GS.Phase` _gs) 1)
      (for _next (range (- (`KismetArrayLibrary.Array_Length` (`self.Knocks`)) (`self.KnockShown`)))
        (`self.ShowKnock` Frame _gs (`|GetArrayItem` (`self.Knocks`) (+ (`self.KnockShown`) _next)))))
    (set `self.KnockShown` (`KismetArrayLibrary.Array_Length` (`self.Knocks`)))))
""".replace("~inrange", "`KismetMathLibrary.InRange_FloatFloat`") % dict(F=FRAME, RED=RED, ORANGE=ORANGE, GOLD=GOLD, BLUE=BLUE, ICE="(~col 0.05 0.45 0.95)", BALL=cls("IB"), STONE=cls("IST"), REFC=cls("REF")))
edit("IPC", "SoundAndNews", ("(`self.Pop` (`self.Notice`) (`KismetMathLibrary.MakeColor` 1.0 0.72 0.08))", "(`self.TellNotice`)"))
edit("IPC", "self.ReceiveTick", ("(`parent.ReceiveTick` DeltaSeconds)", "(if (`self.HasAuthority`)\n    (`self.TellKnocks`))\n  (`parent.ReceiveTick` DeltaSeconds)"))
defaults("IPC", bUseHudFrame=True, HowCardText="")

# ---- the speed bar
event("IHUD", """
(event `DrawZones`
  (params (bBroken :type Boolean))
  ; HUD frame: Edges are the speeds at the red line that stop on each mark (speed squared = 280 x distance), by the sheet in force
  (set `self.Edges` (`|MakeArray`
    (`KismetMathLibrary.Sqrt` (* 280.0 (~selF 700.0 800.0 bBroken)))
    (`KismetMathLibrary.Sqrt` (* 280.0 (~selF 1500.0 1800.0 bBroken)))
    (`KismetMathLibrary.Sqrt` (* 280.0 (~selF 2300.0 2600.0 bBroken)))
    (`KismetMathLibrary.Sqrt` (* 280.0 (~selF 2800.0 3200.0 bBroken)))
    (`KismetMathLibrary.Sqrt` (* 280.0 (~selF 3225.0 3625.0 bBroken)))
    (`self.TopSpeed`)))
  (for _index (range 5)
    (bind _chip (`|GetArrayItem` (`|MakeArray` (`self.Zone1`) (`self.Zone2`) (`self.Zone3`) (`self.Zone5`) (`self.ZoneSea`)) _index))
    (bind _mark (`|GetArrayItem` (`|MakeArray` (`self.Tick1`) (`self.Tick2`) (`self.Tick3`) (`self.Tick5`) (`self.TickSea`)) _index))
    (bind _from (`|GetArrayItem` (`self.Edges`) _index))
    (bind _to (`|GetArrayItem` (`self.Edges`) (+ _index 1)))
    (bind _mid (`KismetMathLibrary.MakeVector2D` (* (`self.BarWide`) (- (/ (+ _from _to) (* 2.0 (`self.TopSpeed`))) 0.5)) 0.0))
    (bind _here (and (>= (`self.Entry`) _from) (or (< (`self.Entry`) _to) (== _index 4))))
    (`Image.SetDesiredSizeOverride` _chip (`KismetMathLibrary.MakeVector2D` (- (* (`self.BarWide`) (/ (- _to _from) (`self.TopSpeed`))) 3.0) (* (`self.BarHigh`) 0.78)))
    (`self.SetRenderTranslation` _chip _mid)
    (`self.SetRenderTranslation` _mark _mid)
    ; the band you would stop in stands out
    (`self.SetRenderOpacity` _chip (~selF 1.0 0.5 _here))
    (`self.SetRenderScale` _mark (`KismetMathLibrary.MakeVector2D` (~selF 1.2 0.9 _here) (~selF 1.2 0.9 _here)))))

(event `self.PreConstruct`
  (params (IsDesignTime :type Boolean))
  ; HUD frame: the speed bar's parts, measured in TextSize like the frame's own meter
  (set `self.BarWide` (* (`self.TextSize`) (`self.BarEms`)))
  (set `self.BarHigh` (* (`self.TextSize`) (`self.BarHighEms`)))
  (`Image.SetBrush` (`self.Base`) (`@UI.MakePillLayer` (~col 0.023 0.01 0.05) 0.5))
  (`Image.SetDesiredSizeOverride` (`self.Base`) (`KismetMathLibrary.MakeVector2D` (+ (`self.BarWide`) (`self.BarHigh`)) (`self.BarHigh`)))
  (`Image.SetBrush` (`self.Needle`) (`@UI.MakePillLayer` (~col 1.0 1.0 1.0) 3.0 7.0))
  (`Image.SetBrush` (`self.NeedleRim`) (`@UI.MakePillLayer` (~col 0.023 0.01 0.05) 0.5 7.0))
  (`Image.SetDesiredSizeOverride` (`self.Needle`) (`KismetMathLibrary.MakeVector2D` (* (`self.TextSize`) 0.6) (* (`self.BarHigh`) 1.3)))
  (`Image.SetDesiredSizeOverride` (`self.NeedleRim`) (`KismetMathLibrary.MakeVector2D` (* (`self.TextSize`) 0.6) (* (`self.BarHigh`) 1.3)))
  (for _index (range 5)
    (`Image.SetBrush` (`|GetArrayItem` (`|MakeArray` (`self.Zone1`) (`self.Zone2`) (`self.Zone3`) (`self.Zone5`) (`self.ZoneSea`)) _index) (`@UI.MakePillLayer` (~col 1.0 1.0 1.0) 0.5 6.0)))
  (`self.DrawZones` false)
  (if IsDesignTime
    (`self.SetVisibility` (`self.Row`) "HitTestInvisible")
    (else
      (`self.SetVisibility` (`self.Row`) "Collapsed"))))

(event `DrawWind`
  (params (State :type "@IGS Object Reference"))
  ; HUD frame: the wind you will slide through, at the bar's end, turning with the flags 3 s before it changes; nothing when calm.
  ; Its angle follows the camera, so it always points the way the ball will be pushed on the screen
  (set `self.WindSeen` (~selF (`@IGS.WindNext` State) (`@IGS.WindNow` State) (and (< (`@IGS.WindChangeAt` State) 75.0) (>= (- (~now) (`@IGS.Epoch` State)) (- (`@IGS.WindChangeAt` State) 3.0)))))
  (if (> (~abs (`self.WindSeen`)) 0.01)
    (`self.SetVisibility` (`self.Wind`) "HitTestInvisible")
    (`self.SetRenderTransformAngle` (`self.Wind`) (- (~selF 180.0 0.0 (< (`self.WindSeen`) 0.0)) (.yaw (`Controller.GetControlRotation` (`self.GetOwningPlayer`)))))
    (`self.SetRenderScale` (`self.Wind`) (`KismetMathLibrary.MakeVector2D` (+ 0.5 (* 3.3 (~abs (`self.WindSeen`)))) (+ 0.5 (* 3.3 (~abs (`self.WindSeen`))))))
    (else
      (`self.SetVisibility` (`self.Wind`) "Hidden"))))

(event `PlaceBar`
  (params (DeltaTime :type "Float (double-precision)"))
  ; HUD frame: stands on the controls pill, wherever that is and however tall; when the pill has faded it comes down to
  ; where the pill stood
  (bind (_pc _ispc) (cast `@PC` (`self.GetOwningPlayer`) :!pure true))
  (if _ispc
    (bind (_frame _isframe) (cast `@FR` (`@PC.HudFrame` _pc) :!pure true))
    (if _isframe
      (bind _geo (`self.GetCachedGeometry` (`@FR.ZoneControls` _frame)))
      (bind _size (`SlateBlueprintLibrary.GetLocalSize` _geo))
      (bind (_x _top) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.AbsoluteToLocal` (`self.GetCachedGeometry` (`self.Root`)) (`SlateBlueprintLibrary.LocalToAbsolute` _geo (`KismetMathLibrary.MakeVector2D` 0.0 0.0)))))
      (bind (_wide _high) (`KismetMathLibrary.BreakVector2D` _size))
      (bind (_rootwide _roothigh) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.GetLocalSize` (`self.GetCachedGeometry` (`self.Root`)))))
      (if (and (`Widget.IsVisible` (`@FR.ZoneControls` _frame)) (> _high 1.0))
        (set `self.RestY` (+ _top _high))
        (set `self.GoalY` (- _top (* (`self.TextSize`) (`self.GapEms`))))
        (else
          (set `self.GoalY` (~selF (`self.RestY`) (* 0.95 _roothigh) (> (`self.RestY`) 0.0)))))))
  (set `self.BarY` (~selF (`KismetMathLibrary.FInterpTo` (`self.BarY`) (`self.GoalY`) DeltaTime 9.0) (`self.GoalY`) (`self.bShown`)))
  (`CanvasPanelSlot.SetPosition` (`WidgetLayoutLibrary.SlotAsCanvasSlot` (`self.Row`)) (`KismetMathLibrary.MakeVector2D` 0.0 (`self.BarY`))))

(event `self.Tick`
  (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
  ; HUD frame: only the speed bar now, on the snow run-up: which band you would stop in if you let go now. Gone past the red line
  (bind (_ball _isball) (cast `@IB` (`self.GetOwningPlayerPawn`) :!pure true))
  (bind (_gs _isgs) (cast `@IGS` (~state) :!pure true))
  (set `self.bShow` false)
  (if (and _isball _isgs)
    (bind _run (- (.x (`Actor.K2_GetActorLocation` _ball)) (`@IGS.RedLineX` _gs)))
    (set `self.bShow` (and (== (`@GS.Phase` _gs) 1) (< _run 0.0)))
    (if (`self.bShow`)
      (bind _speed (`KismetMathLibrary.VSizeXY` (`Actor.GetVelocity` _ball)))
      (set `self.Entry` (`KismetMathLibrary.Sqrt` (~max (+ (* _speed _speed) (* 280.0 _run)) 0.0)))
      (`self.DrawZones` (and (>= (`@IGS.Epoch` _gs) 0.0) (>= (- (~now) (`@IGS.Epoch` _gs)) (`@IGS.BreakTime` _gs))))
      (bind _needle (`KismetMathLibrary.MakeVector2D` (* (`self.BarWide`) (- (~clamp (/ (`self.Entry`) (`self.TopSpeed`)) 0.0 1.0) 0.5)) 0.0))
      (`self.SetRenderTranslation` (`self.Needle`) _needle)
      (`self.SetRenderTranslation` (`self.NeedleRim`) _needle)
      (`self.DrawWind` _gs)
      (`self.PlaceBar` InDeltaTime)))
  (if (`self.bShow`)
    (`self.SetVisibility` (`self.Row`) "HitTestInvisible")
    (else
      (`self.SetVisibility` (`self.Row`) "Collapsed")))
  (set `self.bShown` (`self.bShow`)))
""")

# ---- the stop ring
event("IRING", """
(event `DrawStop`
  (params (fraction :type "Float (double-precision)") (pay :type Integer) (bonus :type Boolean))
  ; HUD frame: over somebody else's ball it keeps clear of your own; over yours it stays, without the +N the frame shows beside it. Nothing over a ball that stopped short: TOO SHORT says it
  (`ProgressBar.SetPercent` (`self.Fill`) fraction)
  (`TextBlock.SetText` (`self.Label`) (`KismetTextLibrary.Conv_StringToText` (~cat (~selS "+" "BAND  " bonus) (~str pay))))
  (`self.SetVisibility` (`self.Fill`) "HitTestInvisible")
  (if bonus
    (`self.SetVisibility` (`self.Fill`) "Collapsed"))
  (bind (_ball _isball) (cast `@IB` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (set `self.bOwn` false)
  (if _isball
    (set `self.bOwn` (== (`WidgetComponent.GetUserWidgetObject` (`@IB.Glass` _ball)) self)))
  (`self.SetRenderOpacity` (`self.Root`) (~selF 0.0 1.0 (or (and bonus (`self.bOwn`)) (<= pay 0))))
  (bind (_pc _ispc) (cast `@PC` (`GameplayStatics.GetPlayerController` 0) :!pure true))
  (if _ispc
    (bind (_frame _isframe) (cast `@FR` (`@PC.HudFrame` _pc) :!pure true))
    (if (and _isframe (not (`self.bOwn`)))
      ; its lower edge on the frame's own canvas: Root is what moves, so its own place never feeds back
      (bind _geo (`self.GetCachedGeometry` self))
      (bind (_wide _high) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.GetLocalSize` _geo)))
      (bind (_x _y) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.AbsoluteToLocal` (`self.GetCachedGeometry` (`@FR.Root` _frame)) (`SlateBlueprintLibrary.LocalToAbsolute` _geo (`KismetMathLibrary.MakeVector2D` (* 0.5 _wide) _high)))))
      (bind (_outx _outy) (`@FR.KeepClear` _frame _x _y))
      (`self.SetRenderTranslation` (`self.Root`) (`KismetMathLibrary.MakeVector2D` (~selF (- _outx _x) 0.0 (> _wide 1.0)) (~selF (- _outy _y) 0.0 (> _wide 1.0))))
      (else
        (`self.SetRenderTranslation` (`self.Root`) (`KismetMathLibrary.MakeVector2D` 0.0 0.0))))))
""")

LAYOUT = r'''
exec(open(ROOT + 'Tools/board_hud.py', encoding='utf-8').read())
import unreal
P = '/Game/BallMania/Minigames/PolarShuffle/WBP_PSh_HUD'
W = '/Game/BallMania/UI/Widgets/'
bp = unreal.load_asset(P)
assert not worlds(), 'playing'
MID = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
def slot(w, **kw):
    for k, v in kw.items():
        w.get_editor_property('slot').set_editor_property(k, v)
await _clear(bp)
root = await _add(bp, unreal.CanvasPanel, 'Root')
row = await _add(bp, unreal.HorizontalBox, 'Row', root)
_anchor(row, .5, 0, .5, 1)
async def badge(name, pad):
    b = await _add(bp, unreal.load_class(None, W + 'WBP_Badge.WBP_Badge_C'), name, row)
    b.set_editor_property('Icon', unreal.load_asset('/Game/BallMania/UI/T_UI_WindGlyph'))
    b.set_editor_property('Colour', unreal.LinearColor(0.016, 0.22, 0.89, 1))
    b.set_editor_property('Size', 58.0)
    b.set_visibility(unreal.SlateVisibility.HIDDEN)
    b.set_render_transform_pivot(unreal.Vector2D(.5, .5))
    slot(b, padding=pad, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
# as wide as the arrow, so that the bar stays in the middle of the screen
await badge('Balance', unreal.Margin(0, 0, 8, 0))
pill = await _pill(bp, 'Gauge', row, PAPER, unreal.Margin(11, 6, 11, 6))
slot(pill, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
await badge('Wind', unreal.Margin(8, 0, 0, 0))
track = await _into_pill(bp, unreal.Overlay, 'Track', pill)
async def image(name, colour=None):
    i = await _add(bp, unreal.Image, name, track)
    slot(i, **MID)
    if colour: i.set_editor_property('color_and_opacity', unreal.LinearColor(*colour, 1))
await image('Base')
KEYS = (('1', (.3, .58, 1)), ('2', (.08, .55, .2)), ('3', (.42, .2, .9)), ('5', (1, .58, .04)), ('Sea', (.95, .08, .1)))
for k, c in KEYS:
    await image('Zone' + k, c)
for n in ('NeedleRim', 'Needle'):
    await image(n)
for k, c in KEYS:
    t = await _add(bp, unreal.TextBlock, 'Tick' + k, track)
    _text(t, k.upper(), 24, WHITE, 3, 'Center')
    t.set_render_transform_pivot(unreal.Vector2D(.5, .5))
    slot(t, **MID)
str([str(w['widget']['refPath']).split('.')[-1] for w in (await call_tool(WSUB + 'GetWidgets', widgetBlueprint=bp))['widgets']])
'''
DEFAULTS = dict(TextSize=27.0, BarEms=24.0, BarHighEms=1.35, TopSpeed=1150.0, GapEms=0.45)
defaults("IHUD", **DEFAULTS)


RING = r'''
import unreal
P = '/Game/BallMania/Minigames/PolarShuffle/WBP_PSh_Ring'
bp, bar = unreal.load_asset(P), unreal.find_object(None, P + '.WBP_PSh_Ring:WidgetTree.Bar')
assert not unreal.EditorLevelLibrary.get_pie_worlds(False), 'playing'
bp.modify(); bar.modify()
bar.set_editor_property('RimWidth', 5.0)                        # the content stood on an 8 wide rim with a padding of 5
bar.set_editor_property('ContentPadding', unreal.Margin(20, 9, 20, 12))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
'ring', bar.get_editor_property('ContentPadding').top
'''


def ring():
    import mcp
    print(mcp.py(RING))


def layout():
    import tempfile
    sys.path.insert(0, os.path.join(HERE, "..", "..", "mp_test"))
    import run as editor
    root = os.path.abspath(os.path.join(HERE, "..", "..", "..")).replace("\\", "/") + "/"
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "layout.py")
        open(p, "w").write("ROOT = %r\n" % root + LAYOUT)
        editor.main(p)


PARTS.update("Root Row Balance Gauge Track Base Zone1 Zone2 Zone3 Zone5 ZoneSea NeedleRim Needle Tick1 Tick2 Tick3 Tick5 TickSea Wind".split())

if __name__ == "__main__":
    if "--layout" in sys.argv and "--apply" in sys.argv:
        tick = P["IHUD"] + ":self.Tick"
        now = entries(read(P["IHUD"]))["self.Tick"]
        if MARK not in now and digest(now) not in (BASE.get(tick), BASE.get(tick + "#before")) and "--relayout" not in sys.argv:
            sys.exit("WBP_PSh_HUD's Tick has changed since this was written")
        layout()
        _dsl.clear()
        BASE[tick] = digest(entries(read(P["IHUD"]))["self.Tick"])      # the old text lost its widgets with the layout
    if "--apply" in sys.argv:
        ring()
    run()
