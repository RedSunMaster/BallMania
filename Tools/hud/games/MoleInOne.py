"""Mole in One on the shared HUD frame. See party_common.py for how to run.
WBP_MO_HUD stays for the cup signs and their edge pointers; the ring shows the putt by itself (the shared cooldown, and the
definition already calls the boost Putt)."""
from party_common import *

G = MG + "MoleInOne/"
GS, BALL, PC, HUD = G + "BP_MO_GS", G + "BP_MO_Ball", G + "BP_MO_PC", G + "WBP_MO_HUD"
GOLD, RED = col(1.0, 0.7, 0.03), col(1.0, 0.22, 0.02)

EVENTS = feed("FeedHat", "FeedGold")(GS) + f"""
(event `FeedHat`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; the leader's hard hat: winning or losing it is an alert (you wear it, so no status), the feed says who has it now
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (bind (_ps _isps) (cast `@PS` (`self.PlayerState`) :!pure true))
  (bind _wearer (`{GS}.HatColour` State))
  (bind _name (`@GS.BallName` State _wearer))
  (if (and _isball _isps)
    (if (!= (`{GS}.HatSerial` State) (`self.SeenHat`))
      (set `self.SeenHat` (`{GS}.HatSerial` State))
      (if (== (`@GS.Phase` State) 1)
        (if (== _wearer (`@PS.BallIndex` _ps))
          (`@FR.PushAlert` Frame "YOU GOT THE HAT!" {GOLD} 2 1.6)
          (elif (< (`GameplayStatics.GetTimeSeconds`) (`self.HatUntil`))
            (`@FR.PushAlert` Frame "HAT STOLEN!" {RED} 2 1.6)))
        (if (!= _wearer (`@PS.BallIndex` _ps))
          (bind _col (`@FR.BallColour` Frame _wearer))
          (`@FR.PushFeed` Frame {cat("_name", '" TAKES THE HAT"')} _col))))))
  ; the hat and its serial can arrive in either order, so having worn it counts for a moment longer
  (if _isball
    (if (`{BALL}.bHat` _ball)
      (set `self.HatUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.8)))))

(event `FeedGold`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; the golden mole comes up with GoldLeft seconds on the clock (GoldAt 50 of 70 on the game mode)
  (`@FR.SetMeterIcon` Frame "{UI}T_UI_MoleGlyph.T_UI_MoleGlyph")
  (if (and (== (`@GS.Phase` State) 1) (not (`{GS}.bGold` State)))
    (`self.FeedLead` Frame (- (`@GS.TimeLeft` State) (`self.GoldLeft`)) {GOLD} "GOLDEN MOLE")
    (else
      (`@FR.HideMeter` Frame)
      (`@FR.SetHeldAlert` Frame "" {GOLD}))))

(event `MolePop`
  (params (message :type String) (colour :type "LinearColor Structure"))
  ; news about you (TOO FAST!) goes to the frame's alert zone
  (bind (_frame _ok) (cast `@FR` (`self.HudFrame`) :!pure true))
  (if _ok
    (`@FR.PushAlert` _frame message colour 1 1.0)))
""" + LEAD.replace(" Col 0 0.7 false)", " Col 1 0.7 false)")   # one icon at the end

# Mole in One's own pop is older than the shared WBP_WorldPop: it steps aside for the frame in the same way
ASIDE = """
(event `StepAside`
  ; under the clock, the bar and the alert's place, and clear of your own ball: the HUD frame says where. A pop with a lower
  ; Lift sits lower, so a "+N" stays under its LONG SHOT!, and a big one, which starts bigger still, gets more room above
  (bind (_pc _ok) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PC` (`self.GetOwningPlayer`) :!pure true))
  (if _ok
    (bind (_frame _framed) (cast `@FR` (`/Game/BallMania/Minigames/Core/BP_Minigame_PC.HudFrame` _pc) :!pure true))
    (if _framed
      (bind (_fx _floor) (`@FR.KeepClear` _frame (`self.PopX`) 0.0))
      (if (> _floor 0.0)
        (set `self.PopY` (`@KM.FMax` (`self.PopY`) (+ (+ _floor (* 40.0 (`@KM.FMax` 0.0 (- (* 1.6 (`self.Size`)) 1.0)))) (* 0.9 (`@KM.FMax` 0.0 (- 250.0 (`self.Lift`))))))))
      (bind (_outx _outy) (`@FR.KeepClear` _frame (`self.PopX`) (`self.PopY`)))
      (set `self.PopX` _outx)
      (set `self.PopY` _outy))))
"""
# and its cup signs, which stay in line with their cup: beside your ball, where the frame's KeepClear would put them, a sign says nothing
SIGNS = """
(event `SignAside`
  (params (Edge :type Boolean))
  ; a cup's sign keeps just under the alert, by the HUD frame's own measure: 168 is the clock and an alert, more with the bar;
  ; 43 is half a ripe sign and a gap, and an arrow at the screen's edge stands 28 above that
  (bind (_pc _ok) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PC` (`self.GetOwningPlayer`) :!pure true))
  (if _ok
    (bind (_frame _framed) (cast `@FR` (`/Game/BallMania/Minigames/Core/BP_Minigame_PC.HudFrame` _pc) :!pure true))
    (if _framed
      (bind (_lowesty _centrex) (`@FR.TopFloor` _frame))
      (bind (_x _y) (`@KM.BreakVector2D` (`self.GetDesiredSize` (`@FR.ZoneTop` _frame))))
      (if (and (> _lowesty 0.0) (< (`@KM.Abs` (- (`self.DrawX`) _centrex)) 395.0))
        (set `self.DrawY` (`@KM.FMax` (`self.DrawY`) (+ (+ (- _lowesty (`@KM.FMax` 276.0 (+ _y 46.0))) (`@KM.FMax` 168.0 _y)) (`@KM.SelectFloat` 71.0 43.0 Edge))))))))
"""

GAME = dict(graphs={
    PC: dict(vars=[("SeenHat", "Integer"), ("HatUntil", "Float (double-precision)"), ("GoldLeft", "Integer"), ("LeadPct", "Float (double-precision)")],
             events=EVENTS, replace=("MolePop",), done="goes to the frame's alert zone",
             edits=[("drop", "(if (!= (`%s.HatSerial` _asbp_mo_gs) (`self.ShownHat`))" % GS)]),
    # the plain +N at the cup is for everybody else: yours is beside your ball. Words such as LONG SHOT! stay for all
    BALL: dict(edits=[("swap", "      (if (`Controller.IsLocalPlayerController` _returnvalue)\n",
                       "      (if (and (`Controller.IsLocalPlayerController` _returnvalue) (or (!= (`Controller.K2_GetPawn` _returnvalue) self) (`@KS.Contains` Msg \" \")))\n")]),
    G + "WBP_MO_SinkPop": dict(vars=[("PopX", "Float (double-precision)"), ("PopY", "Float (double-precision)")], events=ASIDE,
        edits=[("swap", "    (`CanvasPanelSlot.SetPosition` _returnvalue (`@KM.MakeVector2D` (`@KM.FClamp` _x_2 (* 0.08 _x) (* 0.92 _x)) (`@KM.FClamp` _y_2 (+ (* 0.2 _y) (* 0.9 (`@KM.FMax` 0.0 (- 250.0 (`self.Lift`))))) (* 0.86 _y)))))",
                "    (set `self.PopX` (`@KM.FClamp` _x_2 (* 0.08 _x) (* 0.92 _x)))\n    (set `self.PopY` (`@KM.FClamp` _y_2 (+ (* 0.2 _y) (* 0.9 (`@KM.FMax` 0.0 (- 250.0 (`self.Lift`))))) (* 0.86 _y)))\n    (`self.StepAside`)\n    (`CanvasPanelSlot.SetPosition` _returnvalue (`@KM.MakeVector2D` (`self.PopX`) (`self.PopY`))))")]),
    # "hold back to brake" sat where the controls are
    HUD: dict(events=SIGNS, edits=[("drop", "(if (and (== _phase 0) (not (`@GS.LobbyOpen` _asbp_mo_gs)))"),
                     # cup signs keep below the alert zone and clear of the score card, both wider than the old HUD's
                     ("swap", "(if (and (< (`self.DrawY`) 179.0) (< (`@KM.Abs` (- (`self.DrawX`) _returnvalue_7)) 162.0))\n    (set `self.DrawX` (+ _returnvalue_7 (`@KM.SelectFloat` 172.0 -172.0 (>= (`self.DrawX`) _returnvalue_7)))))",
                      "(`self.SignAside` Edge)"),
                     ("swap", "(if (and (< (`self.DrawX`) (* (`self.Wide`) 0.23)) (< (`self.DrawY`) (* (`self.Tall`) 0.65)))\n    (set `self.DrawX` (* (`self.Wide`) 0.26)))",
                      "(if (and (< (`self.DrawX`) (* (`self.Wide`) 0.31)) (< (`self.DrawY`) (* (`self.Tall`) 0.65)))\n    (set `self.DrawX` (* (`self.Wide`) 0.31)))")]),
}, defaults={PC: {"bUseHudFrame": True, "GoldLeft": 20}})

if __name__ == "__main__":
    run(GAME)
