"""High and Dry on the shared HUD frame. See party_common.py for how to run."""
from party_common import *

G = MG + "HighAndDry/"
GS, BALL, PC, GM = G + "BP_HD_GS", G + "BP_HD_Ball", G + "BP_HD_PC", G + "BP_MG_HighAndDry_GM"
TEAL, ORANGE, GOLD, BLUE = col(0.05, 0.8, 0.77), col(1.0, 0.25, 0.09), col(1.0, 0.62, 0.03), col(0.1, 0.65, 1.0)
LEFT = "(- (`%s.WaveAt` State) (`GameStateBase.GetServerWorldTimeSeconds` State))" % GS

EVENTS = feed("FeedTide", "FeedPerch", "FeedWaves", "FeedSwept")(GS) + f"""
(event `FeedTide`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; the bar fills over the 15 s to the next wave, pulses for the last five, and holds while the water is up
  (bind _phase (`{GS}.WavePhase` State))
  (if (and (== (`@GS.Phase` State) 1) (> (`{GS}.WaveAt` State) 0.0))
    (`@FR.SetMeterIcon` Frame "{UI}T_UI_WaveGlyph.T_UI_WaveGlyph")
    (`@FR.SetMeterTag` Frame {cat(num(f"(`{GS}.WaveIndex` State)"), '"/4"')})
    (`@FR.SetMeter` Frame (`@KM.SelectFloat` 0.0 (`@KM.FClamp` (- 1.0 (/ {LEFT} 15.0)) 0.0 1.0) (== _phase 4)) {pickcol("(> _phase 0)", ORANGE, TEAL)} 1 0.6667 (or (== _phase 2) (== _phase 3)))
    (else
      (`@FR.HideMeter` Frame))))

(event `FeedPerch`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; bottom right: only the starfish (the perch says its own number). The held warning is for the wave's last three
  ; seconds, while you are still on the sand; until then the bar says it
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (bind _phase (`{GS}.WavePhase` State))
  (if _isball
    (bind _low (and (== (`{BALL}.PerchValue` _ball) 0) (not (`{BALL}.Swept` _ball))))
    (`@FR.SetStatus` Frame {pick(f"(`{BALL}.HasStar` _ball)", '"STARFISH  x2"', '""')} {GOLD})
    (`@FR.SetHeldAlert` Frame {pick(f"(and _low (or (== _phase 1) (== _phase 2)) (> {LEFT} 0.0) (<= {LEFT} 3.0))", cat(pick(f"(< (`{GS}.WaveIndex` State) 4)", '"GET UP HIGH  "', '"TO THE TOWER  "'), num(f"(`@KM.FCeil` {LEFT})")), '""')} {ORANGE})
    (else
      (`@FR.SetStatus` Frame "" {GOLD})
      (`@FR.SetHeldAlert` Frame "" {ORANGE}))))

(event `FeedWaves`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; a banked starfish: the points and the starfish leaving can arrive in either order, so remember having it for a moment.
  ; The frame shows the +N itself
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (bind (_ps _isps) (cast `@PS` (`self.PlayerState`) :!pure true))
  (if (and _isball _isps)
    (set `self.Gained` (- (`@PS.Points` _ps) (`self.PaidPoints`)))
    (set `self.PaidPoints` (`@PS.Points` _ps))
    (if (`{BALL}.HasStar` _ball)
      (set `self.StarUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.8)))
    (if (and (> (`self.Gained`) 0) (< (`GameplayStatics.GetTimeSeconds`) (`self.StarUntil`)) (== (`@GS.Phase` State) 1))
      (`@FR.PushAlert` Frame "STARFISH x2!" {GOLD} 1 1.4)
      (set `self.StarUntil` 0.0))))

(event `FeedSwept`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; Swept is on every machine: yours is an alert, everybody else's a line in the feed
  (for _each (`GameStateBase.PlayerArray` State)
    (bind (_ps _isps) (cast `@PS` _each :!pure true))
    (bind (_ball _isball) (cast `{BALL}` (`PlayerState.GetPawn` _each) :!pure true))
    (if (and _isps _isball)
      (if (== _each (`self.PlayerState`))
        (if (!= (`{BALL}.Swept` _ball) (`self.WasSwept`))
          (set `self.WasSwept` (`{BALL}.Swept` _ball))
          (if (`self.WasSwept`)
            (`@FR.PushAlert` Frame "SWEPT!" {BLUE} 2 1.4)))
        (else
          (`self.FeedNews` Frame State (`@PS.BallIndex` _ps) (`{BALL}.Swept` _ball) "SWEPT"))))))
""" + NEWS

GAME = dict(graphs={
    PC: dict(vars=[("StarUntil", "Float (double-precision)"), ("PaidPoints", "Integer"), ("Gained", "Integer"), ("WasSwept", "Boolean"), ("NewsBalls", "Array of Integer")],
             events=EVENTS,
             # the old HUD; the surf sound beside it stays
             edits=[("drop", "(bind _returnvalue (`|CreateWidget` \"%sWBP_HD_HUD" % G), ("drop", "(`UserWidget.AddToPlayerScreen` _returnvalue 2)")]),
    # these two only ever reached the host's own screen (Pop isn't networked); the frame works them out on every machine
    GM: dict(edits=[("drop", "(`@PC.Pop` _asbp_minigame_pc \"SWEPT!\""), ("drop", "(`@PC.Pop` _asbp_minigame_pc (`@KS.Concat_StrStr` \"+\" ("),
                    ("swap", '"THE TOWER\'S OPEN!"', '"TOWER OPEN!"')]),   # one line in the alert zone
}, defaults={PC: {"bUseHudFrame": True}})

if __name__ == "__main__":
    run(GAME)
