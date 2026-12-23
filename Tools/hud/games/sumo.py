"""Sumo on the HUD frame: ring-drop meter and warning, knockback in the status pill and on every row, personal SMASH! and
knockout news. WBP_SumoHUD is no longer created."""
from kit import *

for n, t in (("DropFrom", FLOAT), ("DropAt", FLOAT), ("DropStage", INT)): var("SGS", n, t, True)
for n in ("NoteKind", "NoteBall", "NoteSeq"): var("SPC", n, INT, True)
var("SPC", "NoteSeen", INT)
for n, t in (("KnockedAt", FLOAT), ("OutSince", FLOAT), ("bOutTold", BOOL)): var("SPC", n, t)

# first, so the game mode and the ball can name it
event("SPC", """
(event `Note`
  (params (Kind :type Integer) (About :type Integer))
  ; HUD frame: host to one player. 1 smash, 2 you knocked out About, 3 knocked out by About
  (if (`self.HasAuthority`)
    (set `self.NoteKind` Kind)
    (set `self.NoteBall` About)
    (set `self.NoteSeq` (+ (`self.NoteSeq`) 1))
    (`self.ForceNetUpdate`)))
""")

# --- host: when the next ring goes
event("SGM", """
(event `NextDrop`
  (params (Stage :type Integer) (Seconds :type Integer))
  ; HUD frame: the meter counts to the next ring drop on every machine (server times on the game state). Stage 1 outer,
  ; 2 inner, 3 centre, 0 nothing left to drop
  (bind (_gs _ok) (cast `@SGS` (~state) :!pure true))
  (if _ok
    (set `@SGS.DropFrom` _gs (~now))
    (set `@SGS.DropAt` _gs (+ (~now) (~dbl Seconds)))
    (set `@SGS.DropStage` _gs Stage)))

(event `WarnDrop`
  ; HUD frame: SumoClock ticks once a second, so the warning sets the exact end again
  (bind (_gs _ok) (cast `@SGS` (~state) :!pure true))
  (if _ok
    (set `@SGS.DropAt` _gs (+ (~now) (~dbl (`self.WarnSeconds`))))))

(event `TellKnockout`
  (params (Victim :type "Controller Object Reference") (By :type Integer) (Out :type Integer))
  ; HUD frame: both players hear about it; everyone else reads it in the elimination feed
  (bind (_victim _isvictim) (cast `@SPC` Victim :!pure true))
  (if _isvictim
    (`@SPC.Note` _victim 3 By))
  (for _player (~players (~state))
    (bind (_ps _isps) (cast `@PS` _player :!pure true))
    (if _isps
      (if (== (`@PS.BallIndex` _ps) By)
        (bind (_by _isby) (cast `@SPC` (`Actor.GetOwner` _player) :!pure true))
        (if _isby
          (`@SPC.Note` _by 2 Out))))))
""")
edit("SGM", "self.StartRound", ('(`self.Shout` "SUMO!")', "(`self.NextDrop` 1 (`self.OuterDropTime`))"))
edit("SGM", "SumoClock",
     ('(`self.Shout` "OUTER RING!")', "(`self.WarnDrop`)"),
     ("(`self.SetRing` 2 2)", "(`self.SetRing` 2 2)\n      (`self.NextDrop` 2 (- (`self.InnerDropTime`) (`self.OuterDropTime`)))"),
     ('(`self.Shout` "IT\'S SHRINKING!")', "(`self.WarnDrop`)"),
     ("(`self.SetRing` 1 2)", "(`self.SetRing` 1 2)\n      (`self.NextDrop` 3 (- (`self.CentreDropTime`) (`self.InnerDropTime`)))"),
     ('(`self.Shout` "LAST STAND!")', "(`self.WarnDrop`)"),
     ("(`self.SetRing` 3 2)", "(`self.SetRing` 3 2)\n      (`self.NextDrop` 0 0)"))
edit("SGM", "self.ResetArena", ("(`self.SetSuddenDeath` false)", "(`self.SetSuddenDeath` false)\n  (`self.NextDrop` 0 0)"))
SG, SBALL, BIX = "/Game/BallMania/Minigames/Core/BP_Minigame_GS", "@SB", "@CH.ColorIndex"
edit("SGM", "CreditKnockout", (
    "(`self.Shout` (~cat (~cat (`@GS.BallName` _asbp_minigame_gs (`@SB.TaggedBy` _asbp_sumo_ball)) \" knocked out \") (~cat (`@GS.BallName` _asbp_minigame_gs (`@CH.ColorIndex` _asbp_sumo_ball)) \"!\")))",
    "(`self.TellKnockout` Player (`@SB.TaggedBy` _asbp_sumo_ball) (`@CH.ColorIndex` _asbp_sumo_ball))"))

# --- ball: SMASH! goes to the two balls in it, not to all twelve screens
event("SB", """
(event `TellSmash`
  (params (Attacker :type "@CH Object Reference"))
  ; HUD frame: only the two balls in the smash see the word
  (bind (_mine _ismine) (cast `@SPC` (`self.GetController`) :!pure true))
  (bind (_theirs _istheirs) (cast `@SPC` (`Pawn.GetController` Attacker) :!pure true))
  (if _ismine
    (`@SPC.Note` _mine 1 0))
  (if (~valid Attacker)
    (if _istheirs
      (`@SPC.Note` _theirs 1 0))))
""")
edit("SB", "self.ModifyLaunch", ("(`self.Smash`)", "(`self.TellSmash` Attacker)"))
delete("SB", "Smash")

# --- controller
event("SPC", """
(event `FeedDrop`
  (params %(F)s (State :type "@SGS Object Reference"))
  ; HUD frame: the meter fills to the next ring drop; the warning holds while that ring shakes (its last 3 s; the ring shakes for 4)
  (bind _left (- (`@SGS.DropAt` State) (~now)))
  (bind _whole (~max (- (`@SGS.DropAt` State) (`@SGS.DropFrom` State)) 4.5))
  (bind _stage (`@SGS.DropStage` State))
  (if (> _stage 0)
    (`@FR.SetMeter` Frame (~clamp (- 1.0 (/ _left _whole)) 0.0 1.0) %(ORANGE)s 1 (- 1.0 (/ 4.0 _whole)) false)
    (`@FR.SetMeterIcon` Frame "/Game/BallMania/UI/T_UI_RingDropGlyph.T_UI_RingDropGlyph")
    (`@FR.SetHeldAlert` Frame (~selS (~selS "OUTER RING!" (~selS "IT'S SHRINKING!" "LAST STAND!" (== _stage 2)) (== _stage 1)) "" (<= _left 3.0)) %(ORANGE)s)
    (else
      (`@FR.HideMeter` Frame)
      (`@FR.SetHeldAlert` Frame "" %(ORANGE)s))))

(event `FeedHeat`
  (params %(F)s)
  ; HUD frame: how far a knock sends each ball: 100%% is cold, 200%% as hot as it gets. Yours is bottom right, not on your row
  (bind (_mine _ismine) (cast `@SB` (`self.K2_GetPawn`) :!pure true))
  (for _player (~players (~state))
    (bind (_ps _isps) (cast `@PS` _player :!pure true))
    (bind (_ball _isball) (cast `@SB` (`PlayerState.GetPawn` _player) :!pure true))
    (if _isps
      (if (and _isball (`@PS.isPlayerAlive` _ps))
        (`@FR.SetRowNote` Frame (`@PS.BallIndex` _ps) (~selS "" (~cat (~str (~round (* 100.0 (+ 1.0 (`@SB.Heat` _ball))))) "%%") (== _ball (`self.K2_GetPawn`))) (~lerpC %(INK)s %(RED)s (`@SB.Heat` _ball)))
        (else
          (`@FR.SetRowNote` Frame (`@PS.BallIndex` _ps) "" %(INK)s)))))
  (if _ismine
    (`@FR.SetStatus` Frame (~cat "KNOCKBACK  " (~cat (~str (~round (* 100.0 (+ 1.0 (`@SB.Heat` _mine))))) "%%")) (~lerpC %(BLUE)s %(RED)s (`@SB.Heat` _mine)))
    (else
      (`@FR.SetStatus` Frame "" %(BLUE)s))))

(event `FeedNote`
  (params %(F)s (State :type "@SGS Object Reference"))
  ; HUD frame: news about you, once each. Kind is the priority too: who knocked you out goes over YOU'RE OUT!
  (bind _kind (`self.NoteKind`))
  (if (!= (`self.NoteSeen`) (`self.NoteSeq`))
    (set `self.NoteSeen` (`self.NoteSeq`))
    (if (== (`self.NoteKind`) 3)
      (set `self.KnockedAt` (`GameplayStatics.GetTimeSeconds`)))
    (`@FR.PushAlert` Frame (~selS "SMASH!" (~cat (~selS "YOU KNOCKED OUT " "KNOCKED OUT BY " (== _kind 2)) (~cat (`@GS.BallName` State (`self.NoteBall`)) "!")) (== _kind 1)) (~selC %(ORANGE)s %(RED)s (!= _kind 3)) _kind (~selF 0.8 2.0 (== _kind 1)))))

(event `FeedOut`
  (params %(F)s (State :type "@GS Object Reference"))
  ; HUD frame: KNOCKED OUT BY X! says it better than the frame's own YOU'RE OUT!, so that one is off here. Nobody to blame
  ; (no such note within 0.4 s): Sumo says YOU'RE OUT! itself
  (bind (_ps _isps) (cast `@PS` (`self.PlayerState`) :!pure true))
  (`@FR.SetOutAlert` Frame false)
  (if _isps
    (if (and (== (`@GS.Phase` State) 1) (not (`@PS.isPlayerAlive` _ps)))
      (if (<= (`self.OutSince`) 0.0)
        (set `self.OutSince` (`GameplayStatics.GetTimeSeconds`)))
      (if (and (not (`self.bOutTold`)) (< (- (`GameplayStatics.GetTimeSeconds`) (`self.KnockedAt`)) 3.0))
        (set `self.bOutTold` true))
      (if (and (not (`self.bOutTold`)) (> (- (`GameplayStatics.GetTimeSeconds`) (`self.OutSince`)) 0.4))
        (set `self.bOutTold` true)
        (`@FR.PushAlert` Frame "YOU'RE OUT!" (`KismetMathLibrary.MakeColor` 1.0 0.047 0.212) 3 2.0))
      (else
        (set `self.OutSince` 0.0)
        (set `self.bOutTold` false)))))

(event `self.FeedHud`
  (params %(F)s)
  ; HUD frame: what Sumo adds to the shared frame
  (bind (_gs _ok) (cast `@SGS` (~state) :!pure true))
  (if (~valid (~state))
    (if _ok
      (`self.FeedDrop` Frame _gs)
      (`self.FeedHeat` Frame)
      (`self.FeedNote` Frame _gs)
      (`self.FeedOut` Frame _gs))))
""" % dict(F=FRAME, ORANGE=ORANGE, RED=RED, BLUE=BLUE, INK=INK))
delete("SPC", "self.UpdateKeys")
delete("SPC", "self.ReceiveEndPlay")
defaults("SPC", bUseHudFrame=True)

if __name__ == "__main__": run()
