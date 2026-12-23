"""Hot Bomb on the HUD frame: a new controller child, because the game used the shared one. The meter shows how hot the fuse
looks and never when it blows: FuseTotal holds the random 1 to 7 s, so the host sends Intensity, which ends where today's
panic starts."""
from kit import *

child("HPC", "PC")
var("HB", "Intensity", FLOAT, True)
var("HB", "Washed", INT, True)
var("HB", "WashedSeen", INT)
var("HPC", "HotAt", FLOAT)
for n in ("HotNow", "HotSeen", "HotWait"): var("HPC", n, "@HB Object Reference")

LEVEL = "(~clamp (/ (- (`self.FuseTime`) (`self.FuseLeft`)) (~max (`self.RampTime`) 0.1)) 0.0 1.0)"
PANIC = "(set `@HB.Panic` (`self.HotBall`) (>= (- (`self.FuseTime`) (`self.FuseLeft`)) (`self.RampTime`)))"
TOTAL = "(set `@HB.FuseTotal` (`self.HotBall`) (`self.FuseTime`))"
edit("HGM", "FuseTick", (PANIC, PANIC + "\n      (set `@HB.Intensity` (`self.HotBall`) " + LEVEL + ")"))
edit("HGM", "SyncFuse", (TOTAL, TOTAL + "\n    (set `@HB.Intensity` (`self.HotBall`) " + LEVEL + ")"))
edit("HGM", "self.PlayerFell",
     ("(bind _asbp_character (cast `@CH` Ball))", "(bind _asbp_hot_cookie_ball (cast `@HB` Ball))"),
     ("(`self.Shout` (~cat (`@GS.BallName` _asbp_minigame_gs (`@CH.ColorIndex` _asbp_character)) \" WASHED UP!\"))",
      "(set `@HB.Washed` _asbp_hot_cookie_ball (+ 1 (`@HB.Washed` _asbp_hot_cookie_ball)))"))
edit("HGM", "self.StartRound", ('  (`self.Shout` "HOT BOMB!")\n', ""))
edit("HGM", "SetHot",
     ("  (bind _asbp_minigame_gs (cast `@GS` (~state)))\n", ""),
     ("(`self.SyncFuse`)\n  (`self.Shout` (~cat (`@GS.BallName` _asbp_minigame_gs (`@CH.ColorIndex` Ball)) \" HAS THE BOMB!\"))", "(`self.SyncFuse`)"))
edit("HGM", "Explode", ("      (`self.Shout` (~cat (`@GS.BallName` _asbp_minigame_gs (`@CH.ColorIndex` (`self.HotBall`))) \" BLEW UP!\"))\n", ""))

FEED = """
(event `ReadBall`
  (params %(F)s (State :type "@GS Object Reference") (Ball :type "@HB Object Reference"))
  ; HUD frame: who holds the bomb, and who the sea has just washed up
  (if (!= (`@HB.WashedSeen` Ball) (`@HB.Washed` Ball))
    (set `@HB.WashedSeen` Ball (`@HB.Washed` Ball))
    (if (== Ball (`self.K2_GetPawn`))
      (`@FR.PushAlert` Frame "WASHED UP!" %(BLUE)s 2 1.5)
      (else
        (`@FR.PushFeed` Frame (~cat (`@GS.BallName` State (`@CH.ColorIndex` Ball)) " WASHED UP") (`@FR.BallColour` Frame (`@CH.ColorIndex` Ball))))))
  (if (`@HB.Hot` Ball)
    (set `self.HotNow` Ball)))

(event `FeedBomb`
  (params %(F)s (State :type "@GS Object Reference"))
  ; HUD frame: how hot it looks, never when it blows. Full and steady means it can go at any moment
  (bind _heat (`@HB.Intensity` (`self.HotNow`)))
  (if (~valid (`self.HotNow`))
    (`@FR.SetMeter` Frame _heat (~lerpC %(GOLD)s %(RED)s _heat) 1 2.0 (`@HB.Panic` (`self.HotNow`)))
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_BombGlyph.T_UI_BombGlyph")
    (`@FR.SetHeldAlert` Frame (~selS "PASS THE BOMB!" "" (== (`self.HotNow`) (`self.K2_GetPawn`))) %(RED)s)
    ; the feed names a new holder only when the last one is gone: a bump that passes the bomb on is seen, not read. It waits
    ; 0.4 s, so that X BLEW UP comes before the next name
    (if (!= (`self.HotNow`) (`self.HotSeen`))
      (if (or (~valid (`self.HotSeen`)) (== (`self.HotNow`) (`self.K2_GetPawn`)))
        (set `self.HotSeen` (`self.HotNow`))
        (set `self.HotWait` null)
        (elif (!= (`self.HotNow`) (`self.HotWait`))
          (set `self.HotWait` (`self.HotNow`))
          (set `self.HotAt` (`GameplayStatics.GetTimeSeconds`))
        (elif (> (- (`GameplayStatics.GetTimeSeconds`) (`self.HotAt`)) 0.4)
          (set `self.HotSeen` (`self.HotNow`))
          (set `self.HotWait` null)
          (`@FR.PushFeed` Frame (~cat (`@GS.BallName` State (`@CH.ColorIndex` (`self.HotNow`))) " HAS THE BOMB") (`@FR.BallColour` Frame (`@CH.ColorIndex` (`self.HotNow`))))))))
    (else
      (`@FR.HideMeter` Frame)
      (`@FR.SetHeldAlert` Frame "" %(RED)s))))

(event `FeedRows`
  (params %(F)s)
  ; HUD frame: BOMB on the holder's row
  (for _player (~players (~state))
    (bind (_ps _isps) (cast `@PS` _player :!pure true))
    (if _isps
      (`@FR.SetRowNote` Frame (`@PS.BallIndex` _ps) (~selS "BOMB" "" (and (~valid (`self.HotNow`)) (== (`PlayerState.GetPawn` _player) (`self.HotNow`)))) %(RED)s))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Hot Bomb adds to the shared frame
  (bind (_gs _ok) (cast `@GS` (~state) :!pure true))
  (if (~valid (~state))
    (if _ok
      (set `self.HotNow` null)
      (`@FR.SetOutWords` Frame "BLEW UP")
      (for _actor (~all "%(HBC)s")
        (bind (_ball _isball) (cast `@HB` _actor :!pure true))
        (if _isball
          (`self.ReadBall` Frame _gs _ball)))
      (`self.FeedBomb` Frame _gs)
      (`self.FeedRows` Frame)
      (`self.ForgetHolder` _gs))))
""" % dict(F=FRAME, BLUE=BLUE, RED=RED, GOLD=GOLD, HBC=cls("HB"))
event("HPC", """
(event `ForgetHolder`
  (params (State :type "@GS Object Reference"))
  ; HUD frame: between rounds, so the first holder of the next one is news
  (if (!= (`@GS.Phase` State) 1)
    (set `self.HotSeen` null)
    (set `self.HotWait` null)))
""" + FEED)
defaults("HPC", bUseHudFrame=True)
defaults("HGM", player_controller_class=P["HPC"])

if __name__ == "__main__": run()
