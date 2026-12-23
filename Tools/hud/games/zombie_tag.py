"""Zombie Tag on the HUD frame: role in the status pill, ZOMBIE on the rows, bites in the feed, a meter to the next horde.

It also ends the errors logged when travel is forced away from the map: BP_ZT_PC.ReceiveTick cast the game state and read
its Phase to create WBP_ZT_HUD, and a cast passes on an object that is pending kill. That block goes, and FeedHud asks
IsValid first."""
from kit import *

for n in ("HordeFrom", "HordeAt"): var("ZGS", n, FLOAT, True)
var("ZB", "bRoleSeen", BOOL)
var("ZPC", "LivingN", INT)
var("ZPC", "bCorner", BOOL)
var("ZPC", "BittenAt", FLOAT)

event("ZGM", """
(event `ShowHorde`
  (params (bMore :type Boolean))
  ; HUD frame: when the next AI zombie rises, in server time for every machine; 0 when no more will come
  (bind (_gs _ok) (cast `@ZGS` (~state) :!pure true))
  (if _ok
    (set `@ZGS.HordeFrom` _gs (~now))
    (set `@ZGS.HordeAt` _gs (~selF (+ (~now) (`self.HordeEvery`)) 0.0 bMore))))
""")
NEXT = "(set `self.NextHorde` (+ (`GameplayStatics.GetTimeSeconds`) (`self.HordeEvery`)))"
edit("ZGM", "self.StartRound", (NEXT, NEXT + "\n  (`self.ShowHorde` true)"))
edit("ZGM", "HordeStep", ('(`self.Shout` "THE DEAD MULTIPLY!")', '(`self.Shout` "MORE ZOMBIES!")'))
ONE = "(set `self.HordeRaised` (+ (`self.HordeRaised`) 1))"
edit("ZGM", "HordeStep", (ONE, ONE + "\n        (`self.ShowHorde` (< (`self.HordeRaised`) (`self.HordeMax`)))"))
# the round is 120 s and a fourth zombie would be due as it ends: no bar for it, and it doesn't come
SHOW = "(`self.ShowHorde` (< (`self.HordeRaised`) (`self.HordeMax`)))"
edit("ZGM", "HordeStep", (SHOW, SHOW + """
        (if (< (~dbl (`@GS.TimeLeft` (cast `@GS` (~state)))) (+ (`self.HordeEvery`) 1.5))
          ; HUD frame: the round is over before another could rise
          (set `self.NextHorde` 0.0)
          (`self.ShowHorde` false))"""))
edit("ZGM", "StartFinale", ("(set `self.bEnding` true)", "(set `self.bEnding` true)\n  (`self.ShowHorde` false)"))
edit("ZGM", "self.ResetArena", ("(set `self.bEnding` false)", "(set `self.bEnding` false)\n  (`self.ShowHorde` false)"))
edit("ZGM", "Infect",
     ("  (bind _asbp_minigame_gs (cast `@GS` (~state)))\n", ""),
     ("\n  (`self.Shout` (~cat (`@GS.BallName` _asbp_minigame_gs (`@CH.ColorIndex` Victim)) \" WAS INFECTED!\"))", ""))

event("ZPC", """
(event `ReadBall`
  (params %(F)s (State :type "@GS Object Reference") (Ball :type "@ZB Object Reference"))
  ; HUD frame: a bite is told once, from the ball itself; a ball that is a zombie as it appears is no news
  (bind _colour (`@CH.ColorIndex` Ball))
  (if (!= (`@ZB.bRoleSeen` Ball) (`@ZB.bZombie` Ball))
    (set `@ZB.bRoleSeen` Ball (`@ZB.bZombie` Ball))
    (if (and (`@ZB.bZombie` Ball) (not (`@ZB.bBot` Ball)) (> (`Actor.GetGameTimeSinceCreation` Ball) 1.0))
      (if (== Ball (`self.K2_GetPawn`))
        (set `self.BittenAt` (`GameplayStatics.GetTimeSeconds`))
        (else
          (`@FR.PushFeed` Frame (~cat (`@GS.BallName` State _colour) " WAS INFECTED") (`@FR.BallColour` Frame _colour)))))))

(event `FeedBite`
  (params %(F)s (State :type "@GS Object Reference"))
  ; HUD frame: your own bite, 0.25 s later, unless it ended the round: then the survivor's name is the news
  (if (and (> (`self.BittenAt`) 0.0) (> (- (`GameplayStatics.GetTimeSeconds`) (`self.BittenAt`)) 0.25))
    (set `self.BittenAt` 0.0)
    (if (not (`@GS.bFinale` State))
      (`@FR.PushAlert` Frame "YOU'RE A ZOMBIE!" %(GREEN)s 2 2.5))))

(event `FeelCorner`
  (params (Ball :type "@ZB Object Reference"))
  ; HUD frame: is this ball behind the role pill, bottom right? Only in a corner of the plot, and only in a window narrower than 16:9
  (bind (_at _onscreen) (`PlayerController.ProjectWorldLocationToScreen` self (`Actor.K2_GetActorLocation` Ball) true))
  (bind (_w _h) (`self.GetViewportSize` self))
  (if (and _onscreen (> _h 0))
    (if (and (> (.y _at) (* 0.85 (~dbl _h))) (> (.x _at) (- (* 0.95 (~dbl _w)) (* 0.275 (~dbl _h)))))
      (set `self.bCorner` true))))

(event `FeedRoles`
  (params %(F)s)
  ; HUD frame: ZOMBIE on the rows of the bitten, your own role bottom right
  (bind (_mine _ismine) (cast `@ZB` (`self.K2_GetPawn`) :!pure true))
  (set `self.LivingN` 0)
  (for _player (~players (~state))
    (bind (_ps _isps) (cast `@PS` _player :!pure true))
    (bind (_ball _isball) (cast `@ZB` (`PlayerState.GetPawn` _player) :!pure true))
    (if _isps
      (if _isball
        (`@FR.SetRowNote` Frame (`@PS.BallIndex` _ps) (~selS "ZOMBIE" "" (`@ZB.bZombie` _ball)) %(GREEN)s)
        (if (not (`@ZB.bZombie` _ball))
          (set `self.LivingN` (+ (`self.LivingN`) 1))))))
  ; a bitten player is still alive to the game state, so the frame is told how many are left
  (`@FR.SetLeftCount` Frame (`self.LivingN`))
  ; the pill steps aside while a ball is behind it
  (if (and _ismine (not (`self.bCorner`)))
    (`@FR.SetStatus` Frame (~selS "ZOMBIE" "SURVIVOR" (`@ZB.bZombie` _mine)) (~selC %(GREEN)s %(BLUE)s (`@ZB.bZombie` _mine)))
    (else
      (`@FR.SetStatus` Frame "" %(BLUE)s))))

(event `FeedHorde`
  (params %(F)s (State :type "@ZGS Object Reference"))
  ; HUD frame: the meter fills until the next AI zombie climbs out, and goes when none are left to come
  (bind _whole (~max (- (`@ZGS.HordeAt` State) (`@ZGS.HordeFrom` State)) 6.0))
  (if (> (`@ZGS.HordeAt` State) 0.0)
    (`@FR.SetMeter` Frame (~clamp (/ (- (~now) (`@ZGS.HordeFrom` State)) _whole) 0.0 1.0) %(GREEN)s 1 (- 1.0 (/ 5.0 _whole)) false)
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_ZombieGlyph.T_UI_ZombieGlyph")
    (`@FR.SetMeterTag` Frame "NEXT ZOMBIE")
    (else
      (`@FR.HideMeter` Frame)
      (`@FR.SetMeterTag` Frame ""))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Zombie Tag adds to the shared frame. At a map change the game state can be pending kill, and a cast
  ; still passes on it, so IsValid comes first
  (bind (_gs _ok) (cast `@ZGS` (~state) :!pure true))
  (if (~valid (~state))
    (if _ok
      (`@FR.SetBoardMode` Frame 1)
      (`@FR.SetOutWords` Frame "-")
      ; the ball wears its own YOU tag all round
      (`@FR.ShowMarker` Frame 0.0)
      (set `self.bCorner` false)
      (for _actor (~all "%(ZBC)s")
        (bind (_ball _isball) (cast `@ZB` _actor :!pure true))
        (if _isball
          (`self.ReadBall` Frame _gs _ball)
          (`self.FeelCorner` _ball)))
      (`self.FeedBite` Frame _gs)
      (`self.FeedRoles` Frame)
      (`self.FeedHorde` Frame _gs))))
""" % dict(F=FRAME, GREEN=GREEN, BLUE=BLUE, ZBC=cls("ZB")))
event("ZPC", """
(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; HUD frame: the game's own HUD used to be made here, reading a game state that could be pending kill
  (`parent.ReceiveTick` DeltaSeconds)
  (`self.FixLook`))
""")
# --- camera: the frame puts its title, clock and meter at the top centre and no card on the left, so the room kept free of
# balls moves from the left side to the top: 27% before GO (title). In play the shot is as close as it was before the frame
# (2.9209 x half-depth) and the view is slid up instead, into the slack under the bottom fence, so that a ball against the
# top fence is just clear of the meter. Its name tag may sit behind the meter (Richard, 23 December 2026)
event("ZPC", """
(event `FitAim`
  (params (Centre :type "Vector Structure"))
  (bind (_sizex _sizey) (`self.GetViewportSize` self))
  ; HUD frame: 60 degree pitch, distance 2.9209 x half-depth, or the width fit at the near edge, whichever is further. The look
  ; point is set so that a ball against the far fence is just under the meter, hat and all; its name tag may be behind
  ; it. Before GO (CardRoom 1) the top 27% is kept clear for the title. Tangent of half the vertical view is 0.3571
  ; this player's seat aspect: two-player split screen is top and bottom (twice as wide), three-player favours the top seat
  (set `self.SeatAspect` (* (~selF (/ (~dbl _sizex) (~dbl (`KismetMathLibrary.Max` _sizey 1))) 1.7778 (and (> _sizex 0) (> _sizey 0))) (~selF 2.0 (~selF (~selF 2.0 1.0 (== (`GameplayStatics.GetPlayerControllerID` self) 0)) 1.0 (== (`GameplayStatics.GetNumLocalPlayerControllers`) 3)) (== (`GameplayStatics.GetNumLocalPlayerControllers`) 2))))
  (set `self.FitD` (~max (* (`KismetMathLibrary.Lerp` 2.9209 3.785 (`self.CardRoom`)) (`self.FolHx`)) (+ (/ (`self.FolHy`) (* 0.95 (* 0.3571 (`self.SeatAspect`)))) (* (`KismetMathLibrary.Lerp` 0.515 0.6034 (`self.CardRoom`)) (`self.FolHx`)))))
  (set `self.CamLook` (+ Centre (`KismetMathLibrary.MakeVector` (+ (`self.FolCx`) (* (`KismetMathLibrary.Lerp` 0.03 0.2067 (`self.CardRoom`)) (`self.FolHx`))) (`self.FolCy`))))
  (set `self.CamGoal` (+ (`self.CamLook`) (* (`KismetMathLibrary.MakeVector` -0.5 0.0 0.866) (`self.FitD`)))))
""")
edit("ZPC", "FitCamera",
     ("""; before GO (ready check and countdown) the shared HUD's title card covers the left fifth of the screen, where
    ; a ball at the path's end starts: leave it room (CardRoom 1), and let it ease away after GO (22 Dec 2026)""",
      """; HUD frame: before GO (ready check and countdown) the title covers the top of the screen, where a ball at the
    ; path's end starts: leave it room (CardRoom 1), and let it ease away after GO (23 Dec 2026)"""))
defaults("ZPC", bUseHudFrame=True)

if __name__ == "__main__": run()
