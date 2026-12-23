"""Meltdown on the shared HUD frame. See party_common.py for how to run."""
from party_common import *

G = MG + "Meltdown/"
GS, BALL, PC = G + "BP_MD_GS", G + "BP_MD_Ball", G + "BP_MD_PC"
HEAT, TURN = col(1.0, 0.3, 0.025), col(0.45, 0.25, 1.0)

EVENTS = feed("FeedDrain", "FeedHeat", "FeedSunk")(GS) + f"""
(event `FeedDrain`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; bottom right: only being down the drain, with no boost while you are there. What a ring pays is painted on the floor
  ; and popped beside your ball
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (set `self.DownNow` false)
  (if (and _isball (== (`@GS.Phase` State) 1))
    (bind _drain (`{GS}.InDrain` State (`Actor.K2_GetActorLocation` _ball)))
    (set `self.DownNow` (or (`{BALL}.bSinking` _ball) _drain)))
  (`@FR.SetStatus` Frame {pick("(`self.DownNow`)", '"SUNK"', '""')} {col(0.43, 0.016, 0.04)})
  (`@FR.SetBoost` Frame (`@KM.SelectFloat` 0.0 -1.0 (`self.DownNow`)) true (`self.DownNow`)))

(event `FeedHeat`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; towards the next change of the melt: hotter every StepTime until the third step, and the swirl turning round at TurnTime
  (if (`self.TurnNext`)
    (`@FR.SetMeterIcon` Frame "{UI}T_UI_SwirlGlyph.T_UI_SwirlGlyph")
    (else
      (`@FR.SetMeterIcon` Frame null)))
  (set `self.HeatClock` (- (`GameStateBase.GetServerWorldTimeSeconds` State) (`{GS}.Epoch` State)))
  (set `self.NextStep` (* (`{GS}.StepTime` State) (+ 1.0 (`@KM.Conv_IntToDouble` (`@KM.FFloor` (/ (`@KM.FMax` (`self.HeatClock`) 0.0) (`@KM.FMax` (`{GS}.StepTime` State) 0.1)))))))
  (set `self.TurnNext` (and (< (`self.HeatClock`) (`{GS}.TurnTime` State)) (<= (`{GS}.TurnTime` State) (`self.NextStep`))))
  (bind _on (and (== (`@GS.Phase` State) 1) (> (`{GS}.Epoch` State) 0.0) (<= (`self.NextStep`) (+ 0.1 (* 3.0 (`{GS}.StepTime` State))))))
  (bind _left (- (`{GS}.TurnTime` State) (`self.HeatClock`)))
  (`@FR.SetHeldAlert` Frame {pick("(and _on (`self.TurnNext`) (< _left 3.0))", cat('"REVERSING IN "', num("(`@KM.Max` (`@KM.FCeil` _left) 1)")), '""')} {TURN})
  (if _on
    (`@FR.SetMeterTag` Frame {pick("(`self.TurnNext`)", '""', '"HOTTER"')})
    (`@FR.SetMeter` Frame (`@KM.FClamp` (- 1.0 (/ (- (`self.NextStep`) (`self.HeatClock`)) (`@KM.FMax` (`{GS}.StepTime` State) 0.1))) 0.0 1.0) {pickcol("(`self.TurnNext`)", TURN, HEAT)} 1 0.8 false)
    (else
      (`@FR.HideMeter` Frame))))

(event `FeedSunk`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  (for _each (`GameStateBase.PlayerArray` State)
    (bind (_ps _isps) (cast `@PS` _each :!pure true))
    (bind (_ball _isball) (cast `{BALL}` (`PlayerState.GetPawn` _each) :!pure true))
    (if (and _isps _isball (!= _each (`self.PlayerState`)))
      (`self.FeedNews` Frame State (`@PS.BallIndex` _ps) (and (== (`@GS.Phase` State) 1) (`{BALL}.bSinking` _ball)) "SUNK"))))
""" + NEWS + POP

GAME = dict(graphs={
    PC: dict(vars=[("DownNow", "Boolean"), ("HeatClock", "Float (double-precision)"), ("NextStep", "Float (double-precision)"),
                   ("TurnNext", "Boolean"), ("NewsBalls", "Array of Integer")],
             events=EVENTS, replace=("self.Pop",), done="news about you: the frame's alert zone",
             edits=[("drop", "(bind _returnvalue (`|CreateWidget` \"%sWBP_MD_HUD" % G), ("drop", "(set `self.MeltPanel` _returnvalue)"),
                    ("drop", "(bind _returnvalue_2 (`UserWidget.AddToPlayerScreen` _returnvalue 2))"),
                    ("swap", "(set `self.HasMeltHUD` _returnvalue_2)", "(set `self.HasMeltHUD` true)")]),
    BALL: dict(events=CREDIT,
               edits=[("swap", "(bind _foundwidgets (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` \"%sWBP_MD_HUD.WBP_MD_HUD_C\" false))" % G, "(`self.CreditPop` Point Award)"),
                      ("drop", "(for _array_element _foundwidgets"),
                      # the frame says how many
                      ("swap", "(`@KS.Concat_StrStr` (`@KS.Concat_StrStr` \"+\" _returnvalue) \" SENT DOWN\")", "\"SENT ONE DOWN!\"")]),
}, defaults={PC: {"bUseHudFrame": True}})

if __name__ == "__main__":
    run(GAME)
