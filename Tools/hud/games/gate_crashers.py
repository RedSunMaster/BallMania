"""Gate Crashers on the HUD frame: a meter to the next gate, tagged with the gate's number, and pass and crash words as
alerts for every player (they used to reach only the host's own screen). WBP_GC_HUD keeps only the NEXT GATE arrow. Stays
disabled in the catalogue."""
from kit import *

for n, t in (("FirstAt", FLOAT), ("Lead", FLOAT), ("Period", FLOAT), ("GoldFrom", INT)): var("GGS", n, t, True)
var("GPC", "CueWord", STR, True)
var("GPC", "CueShown", INT)

event("GGM", """
(event `ShowPlan`
  ; HUD frame: the timetable, so every machine can fill the meter to the next gate by itself
  (bind (_gs _ok) (cast `@GGS` (~state) :!pure true))
  (if _ok
    (set `@GGS.FirstAt` _gs (+ (`self.roundStarted`) (`self.FirstGateAt`)))
    (set `@GGS.Lead` _gs (`self.FirstGateAt`))
    (set `@GGS.Period` _gs (`self.GatePeriod`))
    (set `@GGS.GoldFrom` _gs (`self.GoldFrom`))))
""")
edit("GGM", "self.StartRound", ("(`self.SyncWidth`)", "(`self.SyncWidth`)\n  (`self.ShowPlan`)"))
edit("GGM", "Pass",
     ("  (`@PC.Pop` P (~selS \"GOLD GATE!\" \"THROUGH!\" _returnvalue_3) (~col 1.0 0.85 (~selF 0.1 1.0 _returnvalue_3)))\n",
      "  (set `@GPC.CueWord` P (~selS \"GOLD GATE!\" \"THROUGH!\" _returnvalue_3))\n"))
edit("GGM", "Crash",
     ("(`self.Cue` P 3)", "(set `@GPC.CueWord` P Reason)\n  (`self.Cue` P 3)"),
     ("  (`@PC.Pop` P Reason (~col 1.0 0.12 0.03))\n", ""))

event("GPC", """
(event `FeedGate`
  (params %(F)s (State :type "@GGS Object Reference"))
  ; HUD frame: fills until the next gate opens, gold when that one pays double; the tag says which gate this is. Nothing
  ; after the last gate, which has its own shout
  (bind _gate (`@GGS.GateIndex` State))
  (bind _since (- (~now) (`@GGS.FirstAt` State)))
  (bind _period (~max (`@GGS.Period` State) 1.0))
  (bind _share (~selF (+ 1.0 (/ _since (~max (`@GGS.Lead` State) 0.5))) (/ (- _since (* (~dbl (- _gate 1)) _period)) _period) (< _since 0.0)))
  (if (and (== (`@GS.Phase` State) 1) (> (`@GGS.FirstAt` State) 0.0) (or (< _gate 9) (< _since 0.0)))
    (`@FR.SetMeter` Frame (~clamp _share 0.0 1.0) (~selC %(GOLD)s %(BLUE)s (>= (+ _gate (~selI 0 1 (< _since 0.0))) (`@GGS.GoldFrom` State))) 1 (- 1.0 (/ 1.5 _period)) false)
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_GateGlyph.T_UI_GateGlyph")
    (`@FR.SetMeterTag` Frame (~cat (~cat "GATE " (~str _gate)) (~selS " OF 9  X2" " OF 9" (`@GGS.Gold` State))))
    (else
      (`@FR.HideMeter` Frame))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Gate Crashers adds to the shared frame. Cue: 1 through, 2 through a gold gate, 3 crashed
  (bind (_gs _ok) (cast `@GGS` (~state) :!pure true))
  (if (~valid (~state))
    (if _ok
      (`self.FeedGate` Frame _gs)
      (if (!= (`self.CueShown`) (`self.CueSerial`))
        (set `self.CueShown` (`self.CueSerial`))
        (`@FR.PushAlert` Frame (`self.CueWord`) (~selC %(RED)s (~selC %(GOLD)s %(GREEN)s (== (`self.Cue`) 2)) (== (`self.Cue`) 3)) 2 1.6)))))
""" % dict(F=FRAME, RED=RED, GOLD=GOLD, GREEN=GREEN, BLUE=BLUE))
edit("GPC", "self.ReceiveTick",
     ("(bind _returnvalue (`|CreateWidget` \"%s\" self))\n        (`UserWidget.AddToPlayerScreen` _returnvalue 2)" % cls("GHUD"),
      "(bind _returnvalue (`|CreateWidget` \"%s\" self))\n        (`UserWidget.AddToPlayerScreen` _returnvalue 1)" % cls("GHUD")))

event("GHUD", """
(event `self.Tick`
  (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
  ; HUD frame: only the arrow to the next gate; the gate's number, X2 and the clock to the next one are on the frame's meter
  (bind (_gs _ok) (cast `@GGS` (~state) :!pure true))
  (`self.SetVisibility` (`self.Counter`) "Collapsed")
  (`self.SetVisibility` (`self.Shout`) "Collapsed")
  (if (~valid (~state))
    (if _ok
      (`self.DrawNext` _gs)
      (`self.SetVisibility` (`self.Root`) (~enumphase)))))
""".replace(' (~enumphase)))))', ' "HitTestInvisible")\n      (if (!= (`@GS.Phase` _gs) 1)\n        (`self.SetVisibility` (`self.Root`) "Collapsed")))))'))
delete("GHUD", "GuardNumbers")
# by hand in the Designer: Stack's anchor x 0.035 -> 0.05, the frame's margin
defaults("GPC", bUseHudFrame=True)

if __name__ == "__main__": run()
