"""Button It on the HUD frame: a meter to the golden yarn, YOUR YARN or BACK IN (squashed) in the status pill, button news as
alerts. The frame hides the boost ring by itself while the ball is flattened. WBP_BI_HUD is no longer created. The game stays
disabled in the catalogue."""
from kit import *

var("BGS", "GoldenFrom", FLOAT, True)
for n, t in (("YarnShare", FLOAT), ("YarnTint", "LinearColor Structure"), ("FlatTenths", INT), ("RivalText", STR), ("RivalTint", "LinearColor Structure"),
             ("RivalNear", FLOAT), ("YarnAway", FLOAT)): var("BPC", n, t)

AT = "(set `@BGS.GoldenAt` _asbp_bi_gs (+ (~now) (`self.GoldenAt`)))"
edit("BGM", "self.StartRound", (AT, AT + "\n  (set `@BGS.GoldenFrom` _asbp_bi_gs (~now))"))
# the points rise from the ball (the frame's +N), so the alert only names the button
edit("BGM", "AwardButton", ('"+4 GOLD BUTTON" "+2 BUTTON"', '"GOLD BUTTON!" "BUTTON!"'))

event("BPC", """
(event `ReadYarn`
  ; HUD frame: the strongest charge left in a yarn that glows for this player
  (set `self.YarnShare` 0.0)
  (for _actor (~all "%(BYC)s")
    (bind (_yarn _isyarn) (cast `@BY` _actor :!pure true))
    (if _isyarn
      (if (~valid (`@BY.GlowOwner` _yarn))
        (if (and (== (`@BY.GlowOwner` _yarn) (`self.PlayerState`)) (> (/ (`@BY.ChargeLeft` _yarn) (`@PUCK.HitMaxImpulse` _yarn)) (`self.YarnShare`)))
          (set `self.YarnShare` (/ (`@BY.ChargeLeft` _yarn) (`@PUCK.HitMaxImpulse` _yarn)))
          (set `self.YarnTint` (`@BY.YarnColour` _yarn)))))))

(event `FeedYarn`
  (params %(F)s)
  ; HUD frame: your own state: squashed (with the time left), or how much of your yarn's charge is left, in fives
  (bind (_ball _ok) (cast `@CH` (`self.K2_GetPawn`) :!pure true))
  (`self.ReadYarn`)
  (`self.ReadRival`)
  (set `self.FlatTenths` 0)
  (if _ok
    (set `self.FlatTenths` (~ceil (* 10.0 (- (`@CH.FlatUntil` _ball) (~now))))))
  (if (> (`self.FlatTenths`) 0)
    (`@FR.SetStatus` Frame (~cat "BACK IN  " %(TENTHS)s) %(RED)s)
    (elif (> (`self.YarnShare`) 0.0)
      (`@FR.SetStatus` Frame (~cat "YOUR YARN  " (~cat (~str (* 5 (~ceil (* 20.0 (~clamp (`self.YarnShare`) 0.0 1.0))))) "%%")) (`self.YarnTint`))
      (else
        (`@FR.SetStatus` Frame (`self.RivalText`) (`self.RivalTint`))))))

(event `FeedGolden`
  (params %(F)s (State :type "@BGS Object Reference"))
  ; HUD frame: fills until the golden yarn drops, and is gone once it has
  (bind _left (- (`@BGS.GoldenAt` State) (~now)))
  (bind _whole (~max (- (`@BGS.GoldenAt` State) (`@BGS.GoldenFrom` State)) 6.0))
  (if (and (> (`@BGS.GoldenAt` State) 0.0) (> _left 0.0) (not (`@BGS.GoldLive` State)))
    (`@FR.SetMeter` Frame (~clamp (- 1.0 (/ _left _whole)) 0.0 1.0) %(GOLD)s 1 (- 1.0 (/ 5.0 _whole)) false)
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_YarnGlyph.T_UI_YarnGlyph")
    (else
      (`@FR.HideMeter` Frame))))

(event `FeedNotice`
  (params %(F)s (State :type "@BGS Object Reference"))
  ; HUD frame: buttons sewn, glow stolen, flattened. Quiet for the first moment of GOLDEN YARN!, as before
  (if (!= (`self.NoticeSeq`) (`self.LastNotice`))
    (set `self.LastNotice` (`self.NoticeSeq`))
    (if (or (not (`@BGS.GoldLive` State)) (> (- (~now) (`@BGS.GoldenAt` State)) 1.3))
      (`@FR.PushAlert` Frame (`self.NoticeText`) (`self.NoticeColour`) 2 1.6))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Button It adds to the shared frame
  (bind (_gs _ok) (cast `@BGS` (~state) :!pure true))
  (bind (_ball _isball) (cast `@BB` (`self.K2_GetPawn`) :!pure true))
  (if (~valid (~state))
    (if _ok
      (`self.FeedYarn` Frame)
      (`self.FeedGolden` Frame _gs)
      (`self.FeedNotice` Frame _gs)
      ; a yarn in front of your ball: the frame's own YOU marker shows where it is
      (if _isball
        (if (`@BB.Obscured` _ball)
          (`@FR.ShowMarker` Frame 0.15))))))
""" % dict(F=FRAME, RED=RED, GOLD=GOLD, BYC=cls("BY"), TENTHS=tenths("(`self.FlatTenths`)")))
event("BPC", """
(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; HUD frame: the game's own HUD used to be made here
  (bind _returnvalue (`self.K2_GetPawn` self))
  (bind (_asspring_arm_component _bsuccess) (cast `SpringArmComponent` (`self.GetComponentByClass` _returnvalue "/Script/Engine.SpringArmComponent") :!pure true))
  (`parent.ReceiveTick` DeltaSeconds)
  (if (`self.IsLocalPlayerController` self)
    ; the yarn is ten balls wide: at the usual arm a near one fills half the view
    (if (~valid _returnvalue)
      (if _bsuccess
        (if (!= (`SpringArmComponent.TargetArmLength` _asspring_arm_component) (`self.ViewArm`))
          (set `SpringArmComponent.TargetArmLength` _asspring_arm_component (`self.ViewArm`)))))))
""")
# the ball's own YOU label would be a second one; Obscured stays, the frame reads it
edit("BB", "self.ReceiveTick",
     ("(`SceneComponent.SetVisibility` (`self.FindMe`) (`self.Obscured`) false)", "(`SceneComponent.SetVisibility` (`self.FindMe`) false false)"),
     ("\n    (if (`self.Obscured`)\n      (if _bsuccess\n        (`/Game/BallMania/Minigames/ButtonIt/WBP_BI_YarnTag.LabelYarn` _aswbp_bi_yarn_tag \"YOU\" (~col 0.12 0.14 0.23))))", ""),
     ("  (bind (_aswbp_bi_yarn_tag _bsuccess) (cast `/Game/BallMania/Minigames/ButtonIt/WBP_BI_YarnTag` (`WidgetComponent.GetUserWidgetObject` (`self.FindMe`)) :!pure true))\n", ""))
# who has the yarn when you don't (24 December 2026, with the points for holding it: Saved/playtest24/button-it)
event("BPC", """
(event `ReadRival`
  ; HUD frame: who has the yarn nearest to this player, in that player's colour, or that nobody has it
  (bind (_gs _isgs) (cast `/Game/BallMania/Minigames/ButtonIt/BP_BI_GS` (`GameplayStatics.GetGameState`) :!pure true))
  (set `self.RivalText` "")
  (set `self.RivalNear` 1000000.0)
  (if _isgs
    (if (and (== (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.Phase` _gs) 1) (`KismetSystemLibrary.IsValid` (`self.K2_GetPawn`)))
      (for _each (`GameplayStatics.GetAllActorsOfClass` "/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn.BP_BI_Yarn_C")
        (bind (_yarn _isyarn) (cast `/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn` _each :!pure true))
        (set `self.YarnAway` (`KismetMathLibrary.Vector_Distance2D` (`Actor.K2_GetActorLocation` _each) (`Actor.K2_GetActorLocation` (`self.K2_GetPawn`))))
        (if (and _isyarn (< (`self.YarnAway`) (`self.RivalNear`)))
          (set `self.RivalNear` (`self.YarnAway`))
          (set `self.RivalText` "YARN IS FREE")
          (set `self.RivalTint` (`KismetMathLibrary.MakeColor` 0.17 0.16 0.26))
          (if (`KismetSystemLibrary.IsValid` (`/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn.GlowOwner` _yarn))
            (if (> (`/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn.ChargeLeft` _yarn) 0.0)
              (set `self.RivalText` (`KismetStringLibrary.Concat_StrStr` (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.BallName` _gs (`/Game/BallMania/Minigames/Core/BP_Minigame_PS.BallIndex` (`/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn.GlowOwner` _yarn))) " HAS IT"))
              ; from the holder's ball: the yarn's own YarnColour is repainted a moment after it changes hands, and SetStatus only takes a colour along with new words
              (bind (_ball _isball) (cast `/Game/BallMania/Core/Characters/BP_Character` (`PlayerState.GetPawn` (`/Game/BallMania/Minigames/ButtonIt/BP_BI_Yarn.GlowOwner` _yarn)) :!pure true))
              (if _isball
                (set `self.RivalTint` (`|GetArrayItem` (`/Game/BallMania/Core/Characters/BP_Character.BallColours` _ball) (mod (`KismetMathLibrary.Max` (`/Game/BallMania/Core/Characters/BP_Character.ColorIndex` _ball) 0) 12)))))))))))
""")
defaults("BPC", bUseHudFrame=True)

if __name__ == "__main__": run()
