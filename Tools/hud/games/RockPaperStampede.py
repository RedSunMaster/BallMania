"""Rock Paper Stampede on the shared HUD frame. See party_common.py for how to run.
WBP_RPS_HUD stays for what sits on the balls (green and red rings, edge arrows, shield bar, other players' +N)."""
from party_common import *

G = MG + "RockPaperStampede/"
GS, BALL, PC, GM, HUD = G + "BP_RPS_GS", G + "BP_RPS_Ball", G + "BP_RPS_PC", G + "BP_MG_RockPaperStampede_GM", G + "WBP_RPS_HUD"
WORD = pick("(== _kind 0)", '"ROCK"', pick("(== _kind 1)", '"PAPER"', '"SCISSORS"'))
TINT = pickcol("(== _kind 0)", col(1.0, 0.28, 0.03), pickcol("(== _kind 1)", col(0.035, 0.44, 1.0), col(0.53, 0.13, 0.92)))
NOW = "(`GameStateBase.GetServerWorldTimeSeconds` State)"

EVENTS = feed("FeedType", "FeedRulers")(GS) + f"""
(event `FeedType`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; bottom right: what you are. A change in play is news, said once
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (if _isball
    (bind _kind (`{BALL}.Kind` _ball))
    (`@FR.SetStatus` Frame {cat('"YOU ARE "', WORD)} {TINT})
    (set `self.KindWas` (`self.SeenKind`))
    (set `self.SeenKind` _kind)
    (if (and (!= (`self.SeenKind`) (`self.KindWas`)) (== (`@GS.Phase` State) 1) (>= (`self.KindWas`) 0))
      (`@FR.PushAlert` Frame {cat('"NOW "', WORD, '"!"')} {TINT} 2 1.6))
    (else
      (`@FR.SetStatus` Frame "" {col(1.0, 1.0, 1.0)}))))

(event `FeedRulers`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; the rulers start two seconds after the bell (WarnAt), and the bar holds full while they slide
  (`@FR.SetMeterIcon` Frame "{UI}T_UI_RulerGlyph.T_UI_RulerGlyph")
  (if (== (`@GS.Phase` State) 1)
    (if (`{GS}.bSqueeze` State)
      (`@FR.SetHeldAlert` Frame "" {col(1.0, 0.72, 0.08)})
      (if (< {NOW} (+ (`{GS}.SqueezeStart` State) (`{GS}.SlideSeconds` State)))
        (`@FR.SetMeter` Frame 1.0 {col(1.0, 0.72, 0.08)} 1 2.0 true)
        (else
          (`@FR.HideMeter` Frame)))
      (else
        (`self.FeedLead` Frame (- (`@GS.TimeLeft` State) (- (`{GS}.WarnAt` State) 2)) {col(1.0, 0.72, 0.08)} "RULERS")))
    (else
      (`@FR.HideMeter` Frame))))
""" + LEAD.replace(" Col 0 0.7 false)", " Col 1 0.7 false)")   # one icon at the end: 0 is a plain bar, whatever the icon

GAME = dict(graphs={
    PC: dict(vars=[("SeenKind", "Integer"), ("KindWas", "Integer"), ("LeadPct", "Float (double-precision)")],
             events=EVENTS),
    # host-only pops, see HighAndDry.py
    GM: dict(edits=[("drop", "(if (and (not (`%s.bBot` B)) (!= Prefix \"\"))" % BALL),
                    ("drop", "(`@PC.Pop` _asbp_minigame_pc (`@KS.Concat_StrStr` (`@KS.Concat_StrStr` (`@KS.Concat_StrStr` \"CAUGHT \"")]),
    HUD: dict(edits=[("swap", "(`self.DrawStrip` (`%s.Kind` _asbp_rps_ball))" % BALL, "(`self.SetVisibility` (`self.Strip`) \"Collapsed\")"),
                     # your own +N is the frame's
                     ("swap", "(if (and _returnvalue_13 (> (`%s.NumberUntil` B) _returnvalue_16))" % BALL,
                      "(if (and _returnvalue_13 (!= Mine B) (> (`%s.NumberUntil` B) _returnvalue_16))" % BALL)]),
}, defaults={PC: {"bUseHudFrame": True, "SeenKind": -1}})

if __name__ == "__main__":
    run(GAME)
