"""Mole in One: tees, hold to charge, the putter's swing (25 December 2026; docs/minigames/mole-in-one.md, "Putting").

Run in the editor's execute_python with no Play In Editor session, by exec so it finds call_tool:

    exec(open("G:/Documents/Projects/BallMania/Tools/mole_in_one_putt.py").read())
    await art()      # meshes from Tools/blender/assets/garden_putt.py
    await wire()     # variables, components, graphs, replication, class defaults. Safe to run again
    await graphs()   # the event graphs. Drops ';' comment lines from other events: put them back afterwards
    tees()           # the twelve tee mats, in the open MoleInOne map

How it works. BP_MO_PC (owner) reads the held boost button through TryBoost, which the shared input calls on every frame
it is down. Held and at rest: the charge runs. Let go: Swing on the ball, Server_Swing to the host, and SwingSeconds
later, as the club meets the ball, the SHARED boost runs (parent.TryBoost), so prediction, refusals and bumps stay the
shared ones. BP_MO_Ball draws the club, the peg and the arrow on every machine from what it sees.
"""
import unreal

MIO = "/Game/BallMania/Minigames/MoleInOne/"
KITP = "/Game/BallMania/Art/Stylised/Kit/"
PBT = "BlueprintToolsets.BlueprintToolset"
PDSL = "BlueprintToolsets.BlueprintDslToolset"
PCB = "/Game/BallMania/Core/Engine/BP_PlayerController_Base"
CHR = "/Game/BallMania/Core/Characters/BP_Character"
MPC = "/Game/BallMania/Minigames/Core/BP_Minigame_PC"
MGS = "/Game/BallMania/Minigames/Core/BP_Minigame_GS"
D, B, VEC = "Float (double-precision)", "Boolean", "Vector Structure"

# name, type, replicated, default
VARS = {
    "BP_MO_Ball": [
        ("bCharging", B, True, None), ("bOnTee", B, True, None), ("TeeSpot", VEC, True, None),
        ("bOwnCharge", B, False, None), ("bShowCharge", B, False, None), ("ChargeAt", D, False, -1.0), ("ChargeShown", D, False, 0.0),
        ("SwingAt", D, False, -100.0), ("SwingPower", D, False, 1.0), ("PutterYaw", D, False, 0.0), ("PutterBase", VEC, False, None),
        ("PutterFor", D, False, 0.0), ("bTeeOn", B, False, None), ("bTeeWas", B, False, None), ("TeeNow", D, False, 0.0), ("TeeKickAt", D, False, -100.0),
        ("PegFrom", VEC, False, None), ("AimWay", VEC, False, None), ("AimUp", VEC, False, None),
        ("ChargeSeconds", D, False, 1.4), ("SwingSeconds", D, False, 0.1), ("TeeLift", D, False, 20.0),
        ("PutterLen", D, False, 115.0), ("PutterLean", D, False, 36.0), ("PutterBack", D, False, 74.0), ("HitSeconds", D, False, 1.5)],
    "BP_MO_PC": [
        ("bPuttHeld", B, False, None), ("bPuttDown", B, False, None), ("bPuttReady", B, False, None), ("PuttPower", D, False, 0.0),
        ("PuttYaw", D, False, 0.0), ("SwingDueAt", D, False, -1.0), ("SettleSpeed", D, False, 250.0), ("KnockSpeed", D, False, 420.0),
        ("MinPutt", D, False, 220.0), ("DevHold", D, False, -1.0), ("DevMole", "Actor Object Reference", False, None)],
}
EVENTS = {"BP_MO_Ball": [("Swing_Multicast", "Multicast")], "BP_MO_PC": [("Server_Charge", "RunOnServer"), ("Server_Swing", "RunOnServer")]}

BALL = r'''
(event `Swing`
  (params (Power :type "Float (double-precision)") (Yaw :type "Float (double-precision)"))
  ; the club comes down: the ball leaves SwingSeconds from now (BP_MO_PC.PuttImpact). For show only
  (set `self.SwingPower` (`KismetMathLibrary.FClamp` Power 0.0 1.0))
  (set `self.PutterYaw` Yaw)
  (set `self.PutterBase` (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`self.TeeNow`))))
  (set `self.SwingAt` (`GameplayStatics.GetTimeSeconds`)))

(event `Swing_Multicast`
  (params (Power :type "Float (double-precision)") (Yaw :type "Float (double-precision)"))
  ; the putting player's own machine already swung when the button was let go
  (if (not (`self.IsLocallyControlled`))
    (`self.Swing` Power Yaw)))

(event `PutterTick`
  (params (Dt :type "Float (double-precision)"))
  ; the club, on every machine: pulled back while the button is held, down on the ball, through, and gone
  (set `self.bShowCharge` (or (`self.bOwnCharge`) (and (`self.bCharging`) (not (`self.IsLocallyControlled`)))))
  (set `self.PutterFor` (- (`GameplayStatics.GetTimeSeconds`) (`self.SwingAt`)))
  (if (< (`self.PutterFor`) (+ (`self.SwingSeconds`) 0.36))
    (set `self.ChargeAt` -1.0)
    (set `self.ChargeShown` 0.0)
    (`self.PutterSwing` (/ (`self.PutterFor`) (`self.SwingSeconds`)) (- (`self.PutterFor`) (`self.SwingSeconds`)))
    (elif (`self.bShowCharge`)
      (`self.PutterCharge` Dt)
      (else
        (set `self.ChargeAt` -1.0)
        (set `self.ChargeShown` 0.0)
        (`SceneComponent.SetVisibility` (`self.Putter`) false false)))))

(event `PutterCharge`
  (params (Dt :type "Float (double-precision)"))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (bind _yaw (`KismetMathLibrary.SelectFloat` (`self.OwnYaw`) (`self.AimYaw`) (`self.IsLocallyControlled`)))
  ; your own club turns with your camera at once; the others' views arrive in steps, so theirs are smoothed
  (set `self.PutterYaw` (+ (`self.PutterYaw`) (* (`KismetMathLibrary.NormalizeAxis` (- _yaw (`self.PutterYaw`))) (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.FClamp` (* Dt 14.0) 0.0 1.0) (or (`self.IsLocallyControlled`) (< (`self.ChargeAt`) 0.0))))))
  (set `self.ChargeAt` (`KismetMathLibrary.SelectFloat` (`self.ChargeAt`) _now (>= (`self.ChargeAt`) 0.0)))
  (set `self.ChargeShown` (`KismetMathLibrary.FClamp` (/ (- _now (`self.ChargeAt`)) (`KismetMathLibrary.FMax` (`self.ChargeSeconds`) 0.05)) 0.0 1.0))
  (set `self.PutterBase` (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`self.TeeNow`))))
  ; at full power the club strains a little
  (`self.PosePutter` (- (* -1.0 (`self.PutterAngle` (`self.ChargeShown`))) (`KismetMathLibrary.SelectFloat` (* 0.9 (`KismetMathLibrary.Sin` (* _now 45.0))) 0.0 (>= (`self.ChargeShown`) 1.0))) (`KismetMathLibrary.FClamp` (/ (- _now (`self.ChargeAt`)) 0.12) 0.05 1.0)))

(event `PutterSwing`
  (params (Down :type "Float (double-precision)") (After :type "Float (double-precision)"))
  ; Down 0 to 1 is the way down, faster and faster; After is seconds since the club met the ball
  (`self.PosePutter` (`KismetMathLibrary.SelectFloat` (* (* -1.0 (`self.PutterAngle` (`self.SwingPower`))) (- 1.0 (* Down Down))) (* (+ 12.0 (* 38.0 (`self.SwingPower`))) (`KismetMathLibrary.DegSin` (* 90.0 (`KismetMathLibrary.FClamp` (/ After 0.2) 0.0 1.0)))) (< Down 1.0)) (`KismetMathLibrary.FClamp` (- 1.0 (/ (- After 0.24) 0.12)) 0.05 1.0)))

(event `PosePutter`
  (params (Pitch :type "Float (double-precision)") (Size :type "Float (double-precision)"))
  (bind _turn (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.PutterYaw`)))
  ; the grip is the pivot: above and to the left of the line, the club leaning PutterLean, its face touching the back of the ball at pitch 0
  (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Putter`) (+ (`self.PutterBase`) (`KismetMathLibrary.GreaterGreater_VectorRotator` (`KismetMathLibrary.MakeVector` -30.0 (* (* -1.0 (`self.PutterLen`)) (`KismetMathLibrary.DegSin` (`self.PutterLean`))) (- (* (`self.PutterLen`) (`KismetMathLibrary.DegCos` (`self.PutterLean`))) 8.0)) _turn)) (`KismetMathLibrary.ComposeRotators` (`KismetMathLibrary.MakeRotator` 0.0 Pitch 0.0) (`KismetMathLibrary.MakeRotator` (* -1.0 (`self.PutterLean`)) 0.0 (`self.PutterYaw`))) false true)
  (`SceneComponent.SetWorldScale3D` (`self.Putter`) (`KismetMathLibrary.MakeVector` Size Size Size))
  (`SceneComponent.SetVisibility` (`self.Putter`) true false))

(event `TeePose`
  (params (Dt :type "Float (double-precision)"))
  ; on the tee only the look is raised: the ball itself rests on the lawn, so moves, bumps and the network see nothing new
  (set `self.bTeeWas` (`self.bTeeOn`))
  (set `self.bTeeOn` (and (`self.bOnTee`) (< (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) 60.0) (< (`KismetMathLibrary.Vector_Distance2D` (`self.K2_GetActorLocation`) (`self.TeeSpot`)) 15.0)))
  (if (and (`self.HasAuthority`) (`self.bOnTee`) (not (`self.bTeeOn`)))
    (set `self.bOnTee` false))
  (if (and (`self.bTeeWas`) (not (`self.bTeeOn`)))
    (set `self.TeeKickAt` (`GameplayStatics.GetTimeSeconds`)))
  (if (or (`self.bTeeOn`) (> (`self.TeeNow`) 0.0))
    (set `self.TeeNow` (`KismetMathLibrary.SelectFloat` (`self.TeeLift`) (`KismetMathLibrary.FMax` (- (`self.TeeNow`) (* 160.0 Dt)) 0.0) (`self.bTeeOn`)))
    (`SceneComponent.K2_SetRelativeLocation` (`self.Ball`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`self.TeeNow`)) false true)
    (`SceneComponent.K2_SetRelativeLocation` (`self.HatPivot`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`self.TeeNow`)) false true))
  (`self.PegPose` (- (`GameplayStatics.GetTimeSeconds`) (`self.TeeKickAt`))))

(event `PegPose`
  (params (Gone :type "Float (double-precision)"))
  ; the peg stands under the ball, and flips out of the ground when the ball goes
  (`SceneComponent.SetVisibility` (`self.TeePeg`) (or (`self.bTeeOn`) (< Gone 0.6)) false)
  (if (`self.bTeeOn`)
    (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.TeePeg`) (- (`self.TeeSpot`) (0.0 0.0 25.0)) (struct) false true)
    (elif (< Gone 0.6)
      (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.TeePeg`) (+ (- (`self.TeeSpot`) (0.0 0.0 25.0)) (+ (* (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.PutterYaw`))) (* 90.0 Gone)) (`KismetMathLibrary.MakeVector` 0.0 0.0 (- (* 330.0 Gone) (* 560.0 (* Gone Gone)))))) (`KismetMathLibrary.MakeRotator` (* 240.0 Gone) (* -700.0 Gone) (`self.PutterYaw`)) false true))))

(event `TeeUp`
  ; host: this ball starts on the tee under it
  (set `self.TeeSpot` (`self.K2_GetActorLocation`))
  (set `self.bOnTee` true)
  (`self.ForceNetUpdate`))

(event `self.PlayBoostFX`
  ; a gentle putt is a tap; the whoosh and the wind come in with the power
  (if (> (`self.SwingPower`) 0.4)
    (`parent.PlayBoostFX`))
  (set `self.BounceSquash` (`KismetMathLibrary.FMax` (`self.BounceSquash`) (* 0.7 (`self.SwingPower`))))
  (set `self.BoostFX` (`KismetMathLibrary.Lerp` 0.1 1.0 (`self.SwingPower`)))
  (`GameplayStatics.PlaySoundAtLocation` "/Game/BallMania/Audio/S_Garden_Putt.S_Garden_Putt" (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.Lerp` 0.45 1.0 (`self.SwingPower`)) (`KismetMathLibrary.Lerp` 1.15 0.92 (`self.SwingPower`)))
  (`self.PuttPunch`)
  (if (`self.HasAuthority`)
    ; hitting the hard hat counts for as long as the putt carries, not only the shared 0.45 s: nobody can roll up close any more
    (set `self.BoostHitUntil` (+ (`GameplayStatics.GetTimeSeconds`) (+ 0.45 (* (`self.HitSeconds`) (`self.SwingPower`)))))
    (set `self.BankUntil` (+ (`GameplayStatics.GetTimeSeconds`) (`self.BankSeconds`)))
    (set `self.PuttFrom` (`self.K2_GetActorLocation`))
    (set `self.PuttAt` (`GameplayStatics.GetTimeSeconds`))
    (bind _asbp_minigame_gm (cast `/Game/BallMania/Minigames/Core/BP_Minigame_GM` (`GameplayStatics.GetGameMode`)))
    (bind _asbp_minigame_ps (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PS` (`Pawn.PlayerState` self)))
    (`/Game/BallMania/Minigames/Core/BP_Minigame_GM.FunLog` _asbp_minigame_gm "putt" (`/Game/BallMania/Minigames/Core/BP_Minigame_PS.BallIndex` _asbp_minigame_ps) (`KismetStringLibrary.Conv_DoubleToString` (`self.SwingPower`)))))

(event `PuttPunch`
  (bind (_asplayer_controller _bsuccess) (cast `PlayerController` (`self.GetController` self) :!pure true))
  (if (and (`self.IsLocallyControlled`) (> (`self.SwingPower`) 0.25))
    (if _bsuccess
      (`PlayerController.ClientStartCameraShake` _asplayer_controller "/Game/BallMania/Minigames/MoleInOne/CS_MO_SinkPunch.CS_MO_SinkPunch_C" (* 0.45 (`self.SwingPower`)) "CameraLocal" (struct)))))

(event `Aim`
  (bind (_bblockinghit _bwalkablefloor _blinetrace _floordist _linedist _hitresult) (break `FindFloorResult` (`CharacterMovementComponent.CurrentFloor` (`self.CharacterMovement`))))
  (bind (_bblockinghit_2 _binitialoverlap _time _distance _location _impactpoint _normal _impactnormal) (`GameplayStatics.BreakHitResult` _hitresult))
  (`SceneComponent.SetVisibility` (`self.PuttGuide`) false false)
  ; the arrow: where the camera looks is where the putt goes. It shows when you may putt and grows with the charge, but never says where the ball stops
  (if (and (`self.IsLocallyControlled`) (`KismetSystemLibrary.IsValid` (`self.GetController` self)))
    (bind _asbp_mo_pc (cast `/Game/BallMania/Minigames/MoleInOne/BP_MO_PC` (`self.GetController` self)))
    (if (or (`self.bOwnCharge`) (`/Game/BallMania/Minigames/MoleInOne/BP_MO_PC.bPuttReady` _asbp_mo_pc))
      (set `self.AimUp` (`KismetMathLibrary.SelectVector` _impactnormal (0.0 0.0 1.0) _bblockinghit_2))
      (set `self.AimWay` (`KismetMathLibrary.Normal` (`KismetMathLibrary.ProjectVectorOnToPlane` (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.OwnYaw`))) (`self.AimUp`))))
      (`SceneComponent.K2_SetWorldLocation` (`self.PuttGuide`) (+ (+ (`self.K2_GetActorLocation`) (0.0 0.0 -20.0)) (* (`self.AimWay`) 48.0)) false true)
      (`SceneComponent.K2_SetWorldRotation` (`self.PuttGuide`) (`KismetMathLibrary.MakeRotFromXZ` (`self.AimWay`) (`self.AimUp`)) false true)
      (`SceneComponent.SetWorldScale3D` (`self.PuttGuide`) (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.Lerp` 0.5 1.05 (`self.ChargeShown`)) (`KismetMathLibrary.Lerp` 0.5 0.75 (`self.ChargeShown`)) 1.0))
      (`SceneComponent.SetVisibility` (`self.PuttGuide`) true false))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _returnvalue (`GameplayStatics.GetGameState`))
  (`parent.ReceiveTick` DeltaSeconds)
  (if (`KismetSystemLibrary.IsValid` _returnvalue)
    (`self.TeePose` DeltaSeconds)
    (`self.SinkPose` (`GameStateBase.GetServerWorldTimeSeconds` _returnvalue))
    (`self.PutterTick` DeltaSeconds)
    (`self.Aim`)
    (`self.HatLook`)
    (if (and (`self.IsLocallyControlled`) (`KismetSystemLibrary.IsValid` (`self.GetController` self)))
      (`self.LocalPops`))))
'''

BALL_FN = r'''
(fn `PutterAngle`
  (params (Power :type "Float (double-precision)"))
  (returns (Back :type "Float (double-precision)"))
  ; how far back the club is for a power, in degrees
  (return (`KismetMathLibrary.Lerp` 10.0 (`self.PutterBack`) Power)))

(fn `OwnYaw`
  (returns (Yaw :type "Float (double-precision)"))
  ; the camera's heading, on the machine that plays this ball
  (if (`KismetSystemLibrary.IsValid` (`self.GetController` self))
    (return (.yaw (`Controller.GetControlRotation` (`self.GetController` self))))
    (else
      (return (`self.AimYaw`)))))
'''

PC = r'''
(event `self.TryBoost`
  ; the shared input calls this on every frame the boost button is down. Here that only means "held": PuttTick does the rest
  (set `self.bPuttHeld` true))

(event `PuttTick`
  (bind (_ball _bsuccess) (cast `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball` (`self.K2_GetPawn`) :!pure true))
  ; owner only. Hold to charge, let go to swing, and the ball leaves when the club reaches it (SwingSeconds)
  (set `self.bPuttDown` (and (`self.bPuttHeld`) (not (`self.PauseOpen`))))
  (set `self.bPuttHeld` false)
  (if _bsuccess
    (set `self.bPuttReady` (`self.CanPutt` _ball))
    (`self.DevPutt` _ball)
    (if (>= (`self.SwingDueAt`) 0.0)
      (`self.PuttImpact` _ball)
      (else
        (`self.PuttCharge` _ball)))
    (else
      (set `self.bPuttReady` false)
      (set `self.SwingDueAt` -1.0))))

(event `PuttCharge`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (if (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bOwnCharge` Ball)
    (if (or (not (`self.bPuttReady`)) (`self.PauseOpen`))
      ; knocked, sunk or paused: the charge is lost, and starts again once the ball rests if the button is still down
      (`self.SetCharge` Ball false)
      (elif (not (`self.bPuttDown`))
        (`self.ReleasePutt` Ball)))
    (elif (and (`self.bPuttDown`) (`self.bPuttReady`))
      (`self.SetCharge` Ball true))))

(event `SetCharge`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference") (On :type Boolean))
  (set `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bOwnCharge` Ball On)
  (`self.Server_Charge` Ball On))

(event `ReleasePutt`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (set `self.PuttPower` (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.ChargeShown` Ball))
  (set `self.PuttYaw` (.yaw (`self.GetControlRotation`)))
  (set `self.SwingDueAt` (+ (`GameplayStatics.GetTimeSeconds`) (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.SwingSeconds` Ball)))
  (set `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bOwnCharge` Ball false)
  (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.Swing` Ball (`self.PuttPower`) (`self.PuttYaw`))
  (`self.Server_Swing` Ball (`self.PuttPower`) (`self.PuttYaw`)))

(event `PuttImpact`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (if (>= (`GameplayStatics.GetTimeSeconds`) (`self.SwingDueAt`))
    (set `self.SwingDueAt` -1.0)
    ; a ball knocked away during the swing is missed
    (if (`self.bPuttReady`)
      (`parent.TryBoost`))))

(event `self.BoostAim`
  (params (Ball :type "/Game/BallMania/Core/Characters/BP_Character Object Reference"))
  ; always the way the camera faced when the button was let go: never the roll, never the stick
  (set `self.BoostVel` (* (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.PuttYaw`))) (`self.BoostSpeedFor`)))
  (set `self.bBoostStarted` false)
  (`self.DoBoost` (`self.BoostVel`))
  (if (`self.bBoostStarted`)
    (set `self.bCanBoost` false)
    (set `self.BoostReadyAt` (+ (`GameplayStatics.GetTimeSeconds`) (`self.BoostCooldown`)))))

(event `Server_Charge`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference") (On :type Boolean))
  ; Run on server, reliable: so the others see the club
  (if (`KismetSystemLibrary.IsValid` Ball)
    (if (== Ball (`self.K2_GetPawn`))
      (set `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bCharging` Ball On)
      (`self.ForceNetUpdate` Ball))))

(event `Server_Swing`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference") (Power :type "Float (double-precision)") (Yaw :type "Float (double-precision)"))
  ; Run on server, reliable, ahead of the Server_Boost it belongs to: the host works out the speed from this power itself (BoostSpeedFor)
  (set `self.PuttPower` (`KismetMathLibrary.FClamp` Power 0.0 1.0))
  (if (`KismetSystemLibrary.IsValid` Ball)
    (if (== Ball (`self.K2_GetPawn`))
      (set `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bCharging` Ball false)
      (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.Swing_Multicast` Ball (`self.PuttPower`) Yaw))))

(event `DevPutt`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (bind (_gs _bsuccess) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_GS` (`GameplayStatics.GetGameState`) :!pure true))
  ; test players (dev menu) only: look roughly at a mole and hold for about the right time
  (if (and _bsuccess (not (`self.HasAuthority`)))
    (if (> (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.DevAuto` _gs) 0)
      (`self.DevPlan` Ball)
      (set `self.bPuttDown` (and (`self.bPuttReady`) (< (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.ChargeShown` Ball) (`self.DevHold`))))
      (set `self.DevHold` (`KismetMathLibrary.SelectFloat` -1.0 (`self.DevHold`) (>= (`self.SwingDueAt`) 0.0))))))

(event `DevPlan`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (if (and (`self.bPuttReady`) (< (`self.DevHold`) 0.0))
    (`self.DevAim` Ball)))

(event `DevAim`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/BallMania/Minigames/MoleInOne/BP_MO_Mole.BP_MO_Mole_C"))
  (set `self.DevHold` (`KismetMathLibrary.RandomFloatInRange` 0.2 0.8))
  (for _mole _outactors
    (set `self.DevMole` _mole))
  (if (`KismetSystemLibrary.IsValid` (`self.DevMole`))
    (`self.SetControlRotation` (`KismetMathLibrary.MakeRotator` 0.0 (.pitch (`self.GetControlRotation`)) (+ (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation` Ball) (`self.K2_GetActorLocation` (`self.DevMole`)))) (`KismetMathLibrary.RandomFloatInRange` -5.0 5.0))))
    (set `self.DevHold` (`KismetMathLibrary.FClamp` (* (/ (`KismetMathLibrary.Vector_Distance2D` (`self.K2_GetActorLocation` Ball) (`self.K2_GetActorLocation` (`self.DevMole`))) 2750.0) (`KismetMathLibrary.RandomFloatInRange` 0.9 1.2)) 0.05 0.98))))

(event `self.FeedHud`
  (params (Frame :type "/Game/BallMania/UI/Widgets/WBP_HudFrame Object Reference"))
  (bind (_asbp_mo_gs _bsuccess) (cast `/Game/BallMania/Minigames/MoleInOne/BP_MO_GS` (`GameplayStatics.GetGameState`) :!pure true))
  (if _bsuccess
    ; the hat and its serial can arrive in either order, so having worn it counts for a moment longer
    (`self.FeedPutt` Frame)
    (`self.FeedHat` Frame _asbp_mo_gs)
    (`self.FeedGold` Frame _asbp_mo_gs)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (`parent.ReceiveTick` DeltaSeconds)
  (if (and (`self.IsLocalPlayerController` self) (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetGameState`)))
    (`self.PuttTick`)
    (for _index (range (`GameplayStatics.GetNumLocalPlayerControllers`))
      (if (== (`GameplayStatics.GetPlayerController` _index) self)
        (`self.GardenHUD`)))))

(event `FeedPutt`
  (params (Frame :type "/Game/BallMania/UI/Widgets/WBP_HudFrame Object Reference"))
  (bind (_ball _bsuccess) (cast `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball` (`self.K2_GetPawn`) :!pure true))
  ; the ring round the button: full when you may putt, filling with the charge while you hold, empty while the ball rolls
  (if _bsuccess
    (`/Game/BallMania/UI/Widgets/WBP_HudFrame.SetBoost` Frame (`KismetMathLibrary.SelectFloat` (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.ChargeShown` _ball) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.bPuttReady`)) (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bOwnCharge` _ball)) false false)))
'''

PC_FN = r'''
(fn `CanPutt`
  (params (Ball :type "/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball Object Reference"))
  (returns (Ready :type Boolean))
  (bind (_gs _bsuccess) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_GS` (`GameplayStatics.GetGameState`) :!pure true))
  ; the round is on, the shared boost would be allowed, and the ball has (nearly) stopped on the ground. Once the club is
  ; out only a real knock (KnockSpeed) puts it away
  (if (not (and _bsuccess (`self.bCanBoost`)))
    (return false)
    (elif (not (== (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.Phase` _gs) 1))
      (return false)
      (elif (not (`self.CanUseBoost` Ball))
        (return false)
        (elif (or (`KismetSystemLibrary.IsValid` (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.SunkIn` Ball)) (not (`NavMovementComponent.IsMovingOnGround` (`Character.CharacterMovement` Ball))))
          (return false)
          (else
            (return (< (`KismetMathLibrary.VSizeXY` (`self.GetVelocity` Ball)) (`KismetMathLibrary.SelectFloat` (`self.KnockSpeed`) (`self.SettleSpeed`) (or (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.bOwnCharge` Ball) (>= (`self.SwingDueAt`) 0.0)))))))))))

(fn `BoostSpeedFor`
  (returns (Speed :type "Float (double-precision)"))
  ; the charge sets how FAR the putt rolls, evenly: a ball rolls speed squared / (2 x Braking), so the speed is the root
  (return (`KismetMathLibrary.Sqrt` (`KismetMathLibrary.Lerp` (* (`self.MinPutt`) (`self.MinPutt`)) (* (`self.BoostFixedSpeed`) (`self.BoostFixedSpeed`)) (`KismetMathLibrary.FClamp` (`self.PuttPower`) 0.0 1.0)))))
'''

GM = r'''
(event `self.StageBall`
  (params (NewPlayer :type "Controller Object Reference"))
  (`parent.StageBall` NewPlayer)
  ; every ball starts on a tee: the shared staging has just put it on one of the start markers
  (bind (_ball _bsuccess) (cast `/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball` (`Controller.K2_GetPawn` NewPlayer) :!pure true))
  (if _bsuccess
    (`/Game/BallMania/Minigames/MoleInOne/BP_MO_Ball.TeeUp` _ball)))
'''

PC_DEFAULTS = dict(bCustomMove=True, bBoostSteer=False, BoostCooldown=0.6)
GM_DEFAULTS = dict(SinkSpeed=500.0)


def _putt_ready():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Play In Editor is running")


def _pref(name):
    return dict(refPath=MIO + name + "." + name)


async def _pwrite(name, dsl):
    r = await call_tool(PDSL + ".Write", assetPath=MIO + name + "." + name, dsl=dsl)
    warn = [w for w in (r["warnings"] or []) if "left" not in w and "kept" not in w and "omit" not in w]
    return name, warn[:12]


async def art():
    _putt_ready()
    exec(open("G:/Documents/Projects/BallMania/Tools/kit_import.py").read(), globals())
    return await import_kit("garden_putt")


def _components():
    """The club and the peg: no collision, placed in the world by the ball's tick."""
    bp = unreal.load_asset(MIO + "BP_MO_Ball")
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = {str(lib.get_variable_name(sub.k2_find_subobject_data_from_handle(h))): h
               for h in sub.k2_gather_subobject_data_for_blueprint(bp)}
    made = []
    for name, mesh in (("Putter", "SM_Garden_Putter"), ("TeePeg", "SM_Garden_TeePeg")):
        h = handles.get(name)
        if h is None:
            h, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=sub.k2_gather_subobject_data_for_blueprint(bp)[0], new_class=unreal.StaticMeshComponent, blueprint_context=bp))
            if not unreal.SubobjectDataBlueprintFunctionLibrary.is_handle_valid(h):
                raise RuntimeError(str(why))
            sub.rename_subobject(h, name)
            made.append(name)
        c = lib.get_object(sub.k2_find_subobject_data_from_handle(h))
        c.set_static_mesh(unreal.load_asset(KITP + mesh))
        for k, v in dict(visible=False, absolute_location=True, absolute_rotation=True, absolute_scale=True).items():
            c.set_editor_property(k, v)
        c.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
        c.set_collision_profile_name("NoCollision")
        c.set_editor_property("generate_overlap_events", False)
    return made


async def wire():
    _putt_ready()
    log = []
    for name, rows in VARS.items():
        have = await call_tool(PBT + ".ListVariables", blueprint=_pref(name))
        have = have if isinstance(have, list) else have["variables"]
        have = {str(v["name"] if isinstance(v, dict) else v) for v in have}
        for var, typ, rep, default in rows:
            if var not in have:
                await call_tool(PBT + ".AddVariable", blueprint=_pref(name), variableName=var, typeName=typ, options={})
                log.append(var)
            if rep:
                await call_tool(PBT + ".SetVariableReplication", blueprint=_pref(name), variableName=var, replication="Replicated")
    log.append(_components())
    for name, fns in (("BP_MO_Ball", ("PutterAngle", "OwnYaw")), ("BP_MO_PC", ("CanPutt", "BoostSpeedFor"))):
        text = (await call_tool(PDSL + ".Read", assetPath=MIO + name + "." + name))["dsl"]
        for f in fns:
            if "(fn `%s`" % f not in text:
                await call_tool(PBT + ".AddFunctionGraph", blueprint=_pref(name), graphName=f)
    for name in ("BP_MO_Ball", "BP_MO_PC"):
        unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(MIO + name))
    return log


async def graphs():
    """Write the events and functions, set the RPCs, compile, set the class defaults, save. Then read the result back."""
    _putt_ready()
    log = [await _pwrite("BP_MO_Ball", BALL_FN + BALL), await _pwrite("BP_MO_PC", PC_FN + PC), await _pwrite("BP_MG_MoleInOne_GM", GM)]
    for name, events in EVENTS.items():
        path = MIO + name + "." + name
        for n in range(80):
            node = unreal.find_object(None, "%s:EventGraph.K2Node_CustomEvent_%d" % (path, n))
            if node is None:
                continue
            info = await call_tool(PBT + ".GetNodeInfos", nodes=[{"refPath": node.get_path_name()}])
            rows = info["returnValue"] if isinstance(info, dict) else info
            for event, rep in events:
                if rows and str(rows[0]["reference"]) == "entry Custom|" + event:
                    ref = {"refPath": node.get_path_name()}
                    await call_tool(PBT + ".SetEventReplication", eventNode=ref, replication=rep, bReliable=True)
                    log.append((event, str(await call_tool(PBT + ".GetEventReplication", eventNode=ref))))
    for name, values in (("BP_MO_Ball", {}), ("BP_MO_PC", PC_DEFAULTS), ("BP_MG_MoleInOne_GM", GM_DEFAULTS)):
        bp = unreal.load_asset(MIO + name)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        for var, _, _, default in VARS.get(name, []):
            if default is not None:
                cdo.set_editor_property(var, default)
        for k, v in values.items():
            cdo.set_editor_property(k, v)
        log.append((name, unreal.EditorAssetLibrary.save_loaded_asset(bp, False), {v: str(cdo.get_editor_property(v)) for v in list(values) + [r[0] for r in VARS.get(name, []) if r[3] is not None]}))
    return log


def tees():
    """Add the twelve tee mats from mole_in_one_build.layout() to the open MoleInOne map, and nothing else. Again: replaces them."""
    import importlib.util
    _putt_ready()
    spec = importlib.util.spec_from_file_location("mio_build", "G:/Documents/Projects/BallMania/Tools/mole_in_one_build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    u, world, actors = b._context(b.MAP)
    for a in actors.get_all_level_actors():
        if a.actor_has_tag(b.OWNER) and a.get_actor_label().startswith("SM_Garden_TeeMat"):
            actors.destroy_actor(a)
    n = 0
    for row in b.layout():
        if row["label"] != "SM_Garden_TeeMat":
            continue
        a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(*row["pos"]), u.Rotator(0, 0, row["yaw"]))
        a.set_actor_label(row["label"])
        a.set_folder_path(row["folder"])
        a.set_editor_property("tags", [b.OWNER])
        c = a.static_mesh_component
        c.set_static_mesh(unreal.load_asset(row["path"]))
        c.set_editor_property("use_default_collision", False)
        c.set_collision_profile_name("NoCollision")
        n += 1
    b._save(b.MAP, world)
    return n
