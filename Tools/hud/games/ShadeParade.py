"""Shade Parade on the shared HUD frame. See party_common.py for how to run."""
from party_common import *

G = MG + "ShadeParade/"
GS, BALL, PC, GM = G + "BP_SP_GS", G + "BP_SP_Ball", G + "BP_SP_PC", G + "BP_MG_ShadeParade_GM"
NOW = "(`GameStateBase.GetServerWorldTimeSeconds` State)"
GOLD = col(1.0, 0.62, 0.02)

EVENTS = feed("FeedShade", "FeedEye", "FeedThrown")(GS) + f"""
(event `FeedShade`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; bottom right: only being dizzy, which stops you earning. The crown and the burning edge show the rest on the balls
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (set `self.DizzyTenths` 0)
  (if (and _isball (== (`@GS.Phase` State) 1))
    (set `self.DizzyTenths` (`@KM.FCeil` (* 10.0 (- (`{BALL}.DizzyUntil` _ball) {NOW})))))
  (`@FR.SetStatus` Frame {pick("(> (`self.DizzyTenths`) 0)", cat('"DIZZY  "', tenths("DizzyTenths")), '""')} {col(0.95, 0.12, 0.22)}))

(event `FeedEye`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; the last ten seconds before only the bullseyes pay, on the server's clock. The parasols folding is seen on the parasols
  (set `self.EyeLeft` (- (+ (`{GS}.RoundStartTime` State) (`{GS}.BullseyeAfter` State)) {NOW}))
  (bind _on (and (== (`@GS.Phase` State) 1) (not (`{GS}.bBullseyeOnly` State)) (< (`self.EyeLeft`) 10.0)))
  (`@FR.SetHeldAlert` Frame {pick("(and _on (< (`self.EyeLeft`) 3.0))", cat('"BULLSEYE IN "', num("(`@KM.Max` (`@KM.FCeil` (`self.EyeLeft`)) 1)")), '""')} {GOLD})
  (if _on
    (`@FR.SetMeterIcon` Frame "{UI}T_UI_ParasolGlyph.T_UI_ParasolGlyph")
    (`@FR.SetMeter` Frame (`@KM.FClamp` (- 1.0 (/ (`self.EyeLeft`) 10.0)) 0.0 1.0) {GOLD} 1 0.7 false)
    (else
      (`@FR.HideMeter` Frame))))

(event `FeedThrown`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  (for _each (`GameStateBase.PlayerArray` State)
    (bind (_ps _isps) (cast `@PS` _each :!pure true))
    (bind (_ball _isball) (cast `{BALL}` (`PlayerState.GetPawn` _each) :!pure true))
    (if (and _isps _isball (!= _each (`self.PlayerState`)))
      (`self.FeedNews` Frame State (`@PS.BallIndex` _ps) (and (== (`@GS.Phase` State) 1) (> (`{BALL}.DizzyUntil` _ball) {NOW})) "IS DIZZY"))))
""" + NEWS + POP

GAME = dict(graphs={
    GS: dict(vars=[("BullseyeAfter", "Float (double-precision)", True)]),
    GM: dict(edits=[("swap", "(set `%s.EyeRadius` _asbp_sp_gs (`self.BullseyeRadius`))" % GS,
                     "(set `%s.EyeRadius` _asbp_sp_gs (`self.BullseyeRadius`))\n  (set `%s.BullseyeAfter` _asbp_sp_gs (`self.BullseyeAt`))" % (GS, GS))]),
    PC: dict(vars=[("DizzyTenths", "Integer"), ("EyeLeft", "Float (double-precision)"), ("NewsBalls", "Array of Integer")],
             events=EVENTS, replace=("self.Pop",), done="news about you: the frame's alert zone",
             edits=[("drop", "(bind _returnvalue (`|CreateWidget` \"%sWBP_SP_HUD" % G), ("drop", "(set `self.ShadePanel` _returnvalue)"),
                    ("drop", "(`UserWidget.AddToPlayerScreen` _returnvalue 2)")]),
    # Notice reaches every machine: your own win or throw is an alert (the frame adds the +N), a rival's win pops over them.
    # Nothing calls Decorate, so it is left as it was
    BALL: dict(events=CREDIT,
               edits=[("swap", "(`@KS.Concat_StrStr` (`@KS.Concat_StrStr` \"+\" (`@KS.Conv_IntToString` Award)) \" CROWN!\")", "\"CROWN!\""),
                      ("swap", "(bind _foundwidgets (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` \"%sWBP_SP_HUD.WBP_SP_HUD_C\" false))" % G,
                       "(`self.CreditPop` (+ (`self.K2_GetActorLocation`) (0.0 0.0 110.0)) Award)"),
                      ("drop", "(for _array_element _foundwidgets")]),
}, defaults={PC: {"bUseHudFrame": True}})

if __name__ == "__main__":
    run(GAME)
