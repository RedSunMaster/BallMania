"""Hey Presto on the shared HUD frame (Saved/HUD/before-games/HeyPresto holds what was there before).

    python Tools/hud/games/hey_presto.py [--apply [--nosave]] [--save]

The camera is fixed and the back of the stage sits right under the clock, where alerts stand. So the meter carries the countdown, with the
last three seconds as a number beside its wand, and an alert is only for what you did or what was done to you."""
from kit import *

VIOLET, TEAL, DARK = "(~col 0.36 0.08 0.85)", "(~col 0.02 0.42 0.5)", "(~col 0.12 0.1 0.2)"
FR_STATE = '(params %s (State :type "@GS Object Reference"))' % FRAME

event("HPPC", """
(event `FeedSwap`
  %(p)s
  ; HUD frame: when. The meter fills towards the wand and its number counts the last three seconds: no alert, it would stand on the back row
  (set `self.ToZap` (- (`self.ZapAt`) (`self.Clock`)))
  (if (and (== (`@GS.Phase` State) 1) (> (`self.ZapId`) (`self.SentId`)))
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/Minigames/HeyPresto/T_UI_WandGlyph.T_UI_WandGlyph")
    (`@FR.SetMeterTag` Frame (~selS (~str (`KismetMathLibrary.Clamp` (~ceil (`self.ToZap`)) 1 3)) "" (<= (`self.ToZap`) 3.0)))
    (`@FR.SetMeter` Frame (~clamp (/ (- (`self.Clock`) (`self.ArmedAt`)) (~max (- (`self.ZapAt`) (`self.ArmedAt`)) 0.5)) 0.0 1.0) %(v)s 1 (- 1.0 (/ 3.0 (~max (- (`self.ZapAt`) (`self.ArmedAt`)) 3.0))) false)
    (else
      (`@FR.SetMeterTag` Frame "")
      ; empty for the moment between two swaps, gone when no more are coming
      (if (and (== (`@GS.Phase` State) 1) (> (`@GS.TimeLeft` State) 4))
        (`@FR.SetMeter` Frame 0.0 %(v)s 1 2.0 false)
        (else
          (`@FR.HideMeter` Frame))))))

(event `FeedPartner`
  %(p)s
  ; HUD frame: who, in the corner in their own colour and nowhere else: the line on the stage shows where. In a three, the one who gets my place
  (set `self.TakerBall` -1)
  (if (~valid (`self.Taker`))
    (set `self.TakerBall` (`@PS.BallIndex` (`self.Taker`))))
  (if (>= (`self.TakerBall`) 0)
    (`@FR.SetStatus` Frame (~selS (~cat "PARTNER " (`@GS.BallName` State (`self.TakerBall`))) (~cat (`@GS.BallName` State (`self.TakerBall`)) " GETS YOUR PLACE") (== (`self.Taker`) (`self.Partner`))) (`@FR.BallColour` Frame (`self.TakerBall`)))
    (elif (== (`@GS.Phase` State) 1)
      (`@FR.SetStatus` Frame "NO PARTNER YET" %(d)s)
      (else
        (`@FR.SetStatus` Frame "" %(d)s)))))

(event `FeedNews`
  (params %(f)s (State :type "@GS Object Reference") (Me :type Integer) (Kind :type Integer) (Who :type Integer) (By :type Integer))
  ; HUD frame: news from the host (HP_News). What you did or what was done to you is an alert, the rest a feed line, so nobody reads it twice
  (if (and (== Kind 1) (== Who Me))
    ; the +2 beside your ball, in the ring of light, says it
    (`GameplayStatics.PlaySound2D` (`self.ApplauseSound`) 0.6))
  (if (== Kind 2)
    (if (== By Me)
      (`@FR.PushAlert` Frame "SPLASH!" %(t)s 2 1.3)
      (`GameplayStatics.PlaySound2D` (`self.ApplauseSound`) 0.7)
      (elif (== Who Me)
        (`@FR.PushAlert` Frame (~cat (`@GS.BallName` State By) " GOT YOU!") (`@FR.BallColour` Frame By) 2 1.3)
        (else
          (`@FR.PushFeed` Frame (~cat (~cat (`@GS.BallName` State By) " DUNKED ") (`@GS.BallName` State Who)) (`@FR.BallColour` Frame By))))))
  (if (== Kind 3)
    (if (== Who Me)
      (`@FR.PushAlert` Frame "YOU FELL IN!" %(r)s 2 1.3)
      (`GameplayStatics.PlaySound2D` (`self.TromboneSound`) 0.4)
      (else
        (`@FR.PushFeed` Frame (~cat (`@GS.BallName` State Who) " FELL IN") (`@FR.BallColour` Frame Who)))))
  (if (and (>= Kind 4) (== Who Me))
    (`@FR.PushAlert` Frame (~selS "SPLASH! SAVED!" "NO PARTNER" (== Kind 5)) %(t)s 2 1.3)))
""" % dict(p=FR_STATE, f=FRAME, v=VIOLET, t=TEAL, d=DARK, r=RED))
delete("HPPC", "HoldNothing")      # cleared the held alert, which is never set now

if __name__ == "__main__":
    run()
