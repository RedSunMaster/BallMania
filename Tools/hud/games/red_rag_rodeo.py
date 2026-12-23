"""Red Rag Rodeo on the HUD frame: BULL!/DODGE! as the held alert, WANTED/SAFE/BACK IN (thrown) in the status pill, NO BOOST on the
locked ring, news as alerts. WBP_RRR_HUD keeps only the posters over the other players' rags. Stays disabled in the catalogue."""
from kit import *

for n, t in (("BullPhase", INT), ("BullYaw", FLOAT), ("RagWord", STR), ("GoredTenths", INT)): var("RPC", n, t)

edit("RGM", "Resolve", ('(~cat "STOLE IT! +" (~str (`@RAG.Wanted` _array_element_5)))', '"STOLE IT!"'))
edit("RGM", "Gore", ('(~cat "+" (~cat (~str (`self.LurePay`)) " LURE"))', '"BULL LURED!"'))

event("RPC", """
(event `FeedBull`
  (params %(F)s (State :type "@RGS Object Reference") (Mine :type "@RB Object Reference"))
  ; HUD frame: the bull after your rag: BULL! while it paws (phase 2), DODGE! once it is locked and running (3, 4), with an
  ; arrow when it is off to one side
  (set `self.BullPhase` 0)
  (for _bull (`@RGS.Bulls` State)
    (if (~valid _bull)
      (if (~valid (`@RBULL.Rag` _bull))
        (if (and (== (`@RAG.Holder` (`@RBULL.Rag` _bull)) Mine) (and (> (`@RBULL.Phase` _bull) (~selI (`self.BullPhase`) 1 (> (`self.BullPhase`) 1))) (<= (`@RBULL.Phase` _bull) 4)))
          (set `self.BullPhase` (`@RBULL.Phase` _bull))
          (set `self.BullYaw` (.yaw (`KismetMathLibrary.NormalizedDeltaRotator` (`KismetMathLibrary.FindLookAtRotation` (`Actor.K2_GetActorLocation` Mine) (`Actor.K2_GetActorLocation` _bull)) (`self.GetControlRotation`))))))))
  ; a bull on its way outranks any news
  (`@FR.SetHeldUrgent` Frame true)
  (`@FR.SetHeldAlert` Frame (~selS (~cat (~selS "<  " "" (< (`self.BullYaw`) -40.0)) (~cat (~selS "DODGE!" "BULL!" (>= (`self.BullPhase`) 3)) (~selS "  >" "" (> (`self.BullYaw`) 40.0)))) "" (> (`self.BullPhase`) 0)) (~selC %(RED)s %(ORANGE)s (>= (`self.BullPhase`) 3))))

(event `FeedRag`
  (params %(F)s (State :type "@RGS Object Reference") (Mine :type "@RB Object Reference"))
  ; HUD frame: your own state: thrown (with the time left), or what your rag would pay a thief, or safe from thieves
  (set `self.RagWord` "")
  (for _rag (`@RGS.Rags` State)
    (if (~valid _rag)
      (if (== (`@RAG.Holder` _rag) Mine)
        (set `self.RagWord` (~selS "SAFE" (~cat "WANTED  " (~str (`@RAG.Wanted` _rag))) (> (`@CH.StealImmuneUntil` Mine) (~now)))))))
  (set `self.GoredTenths` (~ceil (* 10.0 (- (`@RB.GoredUntil` Mine) (~now)))))
  (if (> (`self.GoredTenths`) 0)
    (`@FR.SetStatus` Frame (~cat "BACK IN  " %(TENTHS)s) %(RED)s)
    (else
      (`@FR.SetStatus` Frame (`self.RagWord`) (~selC %(GREEN)s %(ORANGE)s (`KismetStringLibrary.EqualEqual_StrStr` (`self.RagWord`) "SAFE")))))
  ; the frame locks the ring by itself (the ball's BoostMode); the word says why
  (`@FR.SetControls` Frame "" "" (~selS "NO BOOST" "" (>= (`@RB.RagIndex` Mine) 0))))

(event `FeedNews`
  (params %(F)s (Mine :type "@RB Object Reference"))
  ; HUD frame: steals, tosses and lures, once each. The frame keeps them waiting under BULL! and DODGE!
  (if (!= (`self.SeenPop`) (`@RB.PopSerial` Mine))
    (set `self.SeenPop` (`@RB.PopSerial` Mine))
    (`@FR.PushAlert` Frame (`@RB.PopText` Mine) (~selC %(GOLD)s %(RED)s (`@RB.Gold` Mine)) 2 1.6)))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Red Rag Rodeo adds to the shared frame
  (bind (_gs _ok) (cast `@RGS` (~state) :!pure true))
  (bind (_ball _isball) (cast `@RB` (`self.K2_GetPawn`) :!pure true))
  (if (and (~valid (~state)) (~valid (`self.K2_GetPawn`)))
    (if (and _ok _isball)
      (`self.FeedBull` Frame _gs _ball)
      (`self.FeedRag` Frame _gs _ball)
      (`self.FeedNews` Frame _ball))
    (else
      (`@FR.SetHeldAlert` Frame "" %(RED)s)
      (`@FR.SetStatus` Frame "" %(RED)s))))
""" % dict(F=FRAME, RED=RED, ORANGE=ORANGE, GOLD=GOLD, GREEN=GREEN, TENTHS=tenths("(`self.GoredTenths`)")))
event("RPC", """
(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (`parent.ReceiveTick` DeltaSeconds)
  ; HUD frame: the panel only holds the posters over the other players' rags now, under the frame (z 2)
  (if (~valid (~state))
    (bind _asbp_rrr_gs (cast `@RGS` (~state)))
    (bind _asbp_rrr_ball (cast `@RB` (`self.K2_GetPawn`)))
    (bind _returnvalue (== (`@GS.Phase` _asbp_rrr_gs) 1))
    (bind _returnvalue_2 (and _returnvalue (> (`@RB.GoredUntil` _asbp_rrr_ball) (~now))))
    (if (and _returnvalue (!= _returnvalue_2 (`self.Stunned`)))
      (if (and _returnvalue_2 (`self.IsLocalPlayerController`))
        (`self.ClientStartCameraShake` "/Game/BallMania/Minigames/HotCookie/BP_BombShake.BP_BombShake_C" 0.29 "CameraLocal" (`KismetMathLibrary.MakeRotator` 0.0)))
      (set `self.Stunned` _returnvalue_2)
      (set `self.bCanMove` (not _returnvalue_2))
      (set `self.bCanJump` (not _returnvalue_2)))
    (if (`self.IsLocalPlayerController` self)
      (if _returnvalue
        (if (not (~valid (`self.Panel`)))
          (bind _returnvalue_3 (`|CreateWidget` "%s" self))
          (bind _returnvalue_4 (`UserWidget.AddToPlayerScreen` _returnvalue_3 1))
          (if _returnvalue_4
            (set `self.Panel` _returnvalue_3)))
        (elif (~valid (`self.Panel`))
          (`Widget.RemoveFromParent` (`self.Panel`))
          (set `self.Panel` (`self.EmptyPanel`)))))))
""" % cls("RHUD"))

event("RHUD", """
(event `self.Tick`
  (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
  ; HUD frame: posters only. The banner, the bull warning and the boost bar are the frame's now
  (bind (_gs _ok) (cast `@RGS` (~state) :!pure true))
  (`self.SetVisibility` (`self.Banner`) "Collapsed")
  (`self.SetVisibility` (`self.Warning`) "Collapsed")
  (`self.SetVisibility` (`self.Award`) "Collapsed")
  (`self.SetVisibility` (`self.Poster0`) "Collapsed")
  (`self.SetVisibility` (`self.Poster1`) "Collapsed")
  (if (~valid (~state))
    (if _ok
      (for _rag (`@RGS.Rags` _gs)
        (if (~valid _rag)
          (if (not (`@RAG.bRetired` _rag))
            (if (== (`@RAG.Index` _rag) 0)
              (`self.PlacePoster` _rag (`self.Poster0`) (`self.Text0`) "RAG")
              (else
                (`self.PlacePoster` _rag (`self.Poster1`) (`self.Text1`) "STAR")))))))))
""")
edit("RHUD", "PlacePoster",
     ("(`self.SetRenderTranslation` Card (`KismetMathLibrary.MakeVector2D` (~clamp _x_2 _returnvalue_2 _returnvalue_3) (~clamp _y_2 (* _y 0.17) _returnvalue_4)))",
      # clear of the scores and the alert (0.37), and the frame moves it off your own ball and its YOU
      "(bind (_frame _isframe) (cast `@FR` (`@PC.HudFrame` (cast `@PC` (`self.GetOwningPlayer`) :!pure true)) :!pure true))\n      (if _isframe\n        (bind (_outx _outy) (`@FR.KeepClear` _frame (~clamp _x_2 _returnvalue_2 _returnvalue_3) (~clamp _y_2 (* _y 0.37) _returnvalue_4)))\n        (`self.SetRenderTranslation` Card (`KismetMathLibrary.MakeVector2D` _outx _outy)))"),
     ("(if (== _holder (`self.GetOwningPlayerPawn`))\n    (`self.SetRenderTranslation` Card (`KismetMathLibrary.MakeVector2D` (* _x 0.5) (* _y 0.695))))",
      "(`self.SetRenderOpacity` Card (~selF 0.0 1.0 (== _holder (`self.GetOwningPlayerPawn`))))"))    # your own is the status pill
delete("RHUD", "self.Destruct")
delete("RHUD", "SetMeter")
defaults("RPC", bUseHudFrame=True)

if __name__ == "__main__": run()
