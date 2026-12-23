"""Up and Away on the shared HUD frame. See party_common.py for how to run.
The baskets carry their own boards (place, seats free, guard) and the reticle is in the world, so the old panel goes. The
YOU'RE AWAY! and NEEDS 3 PLAYERS cards are the controller's own card, which the frame draws."""
from party_common import *

G = MG + "UpAndAway/"
GS, BALL, PC, GM = G + "BP_UA_GS", G + "BP_UA_Ball", G + "BP_UA_PC", G + "BP_MG_UpAndAway_GM"
CLOCK = "(`self.HillClock`)"
DARK = col(0.06, 0.07, 0.12)

EVENTS = feed("FeedLift", "FeedSeat", "FeedAway")(GS) + f"""
(event `FeedLift`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; towards the next balloon leaving, in its colour, with the place it pays beside it. LiftFrom is when this one became next
  (bind _clock (`{GS}.Clock` State))
  (set `self.HillClock` _clock)
  (if (!= (`{GS}.NextLiftAt` State) (`self.LiftNext`))
    (set `self.LiftNext` (`{GS}.NextLiftAt` State))
    (set `self.LiftFrom` (`@KM.FMax` {CLOCK} 0.0)))
  (set `self.LiftSpan` (`@KM.FMax` (- (`self.LiftNext`) (`self.LiftFrom`)) 0.5))
  ; the bar holds full until the next balloon's time arrives, and goes when the last one leaves (ClosingAt)
  ; nobody scores here: the card lists the players, and FeedAway writes where each one is
  (`@FR.SetBoardMode` Frame 4)
  (if (and (== (`@GS.Phase` State) 1) (>= {CLOCK} 0.0) (< (`self.LiftNext`) 900.0) (< {CLOCK} (`{GS}.ClosingAt` State)))
    (bind _caption (`{GS}.LabelFor` State (`{GS}.NextPlace` State)))
    (bind _tint (`{GS}.Tint` State (`{GS}.NextId` State)))
    (`@FR.SetMeterIcon` Frame "{UI}T_UI_SeatGlyph.T_UI_SeatGlyph")
    (`@FR.SetMeterTag` Frame {cat('"FOR "', "_caption")})
    (`@FR.SetMeter` Frame (`@KM.FClamp` (/ (- {CLOCK} (`self.LiftFrom`)) (`self.LiftSpan`)) 0.0 1.0) _tint 1 (`@KM.FClamp` (- 1.0 (/ (`{GS}.WarnSeconds` State) (`self.LiftSpan`))) 0.0 0.95) false)
    (else
      (`@FR.HideMeter` Frame))))

(event `FeedSeat`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; bottom centre: aim and drop while you ride with a sandbag. Bottom right: only why you can't board yet; a seat or a
  ; ride is plain to see, and your row in the list says it
  (bind (_ball _isball) (cast `{BALL}` (`self.K2_GetPawn`) :!pure true))
  (set `self.SeatWord` "")
  (if (and _isball (== (`@GS.Phase` State) 1) (< {CLOCK} (`{GS}.ClosingAt` State)))
    (bind _flying (`{BALL}.bInFlight` _ball))
    (set `self.SeatWord` {pick(f"(and (not _flying) (or (`{BALL}.NeedsClear` _ball) (< (+ (`{GS}.Epoch` State) {CLOCK}) (`{BALL}.RetryAt` _ball))))", '"CLEAR THE RIM"', '""')})
    (`@FR.SetControls` Frame {pick("(`self.Aiming`)", '"Aim"', pick("_flying", '"-"', '""'))} {pick("_flying", '"-"', '""')} {pick("(`self.Aiming`)", '"Drop"', pick("_flying", '"-"', '""'))})
    (`@FR.SetBoost` Frame (`@KM.SelectFloat` 1.0 -1.0 _flying) false (and _flying (not (`self.Aiming`))))
    (else
      (`@FR.SetControls` Frame "" "" "")
      (`@FR.SetBoost` Frame -1.0 false false)))
  (`@FR.SetStatus` Frame (`self.SeatWord`) {DARK}))

(event `FeedAway`
  (params (Frame :type "@FR Object Reference") (State :type "{GS} Object Reference"))
  ; top left: each player's row says AWAY 4TH or SEATED in the balloon's colour, nothing while on the hill. The feed says
  ; once that somebody else has left
  (for _each (`GameStateBase.PlayerArray` State)
    (bind (_ps _isps) (cast `@PS` _each :!pure true))
    (bind (_ball _isball) (cast `{BALL}` (`PlayerState.GetPawn` _each) :!pure true))
    (if (and _isps _isball (== (`@GS.Phase` State) 1))
      (bind _place (`{GS}.LabelFor` State (`{BALL}.RankNo` _ball)))
      (bind _tint (`{GS}.Tint` State (`{BALL}.SeatedIn` _ball)))
      (`@FR.SetRowNote` Frame (`@PS.BallIndex` _ps) {pick(f"(`{BALL}.bInFlight` _ball)", cat('"AWAY "', "_place"), pick(f"(> (`{BALL}.SeatedIn` _ball) 0)", '"SEATED"', '""'))} _tint)
      (if (!= _each (`self.PlayerState`))
        (`self.FeedNews` Frame State (`@PS.BallIndex` _ps) (`{BALL}.bInFlight` _ball) {cat('"AWAY "', "_place")})))))

""" + NEWS + POP.replace("Msg Col 2 1.4", "Msg %s (`@KM.SelectInt` 3 2 (`@KS.StartsWith` Msg \"AWAY\")) 1.4" % pickcol('(== Msg "SEATED!")', col(0.05, 0.6, 0.2), "Col"))   # SEATED! comes in white, lost on the white outline. AWAY! takes over from it at once

# two can't start this game: the briefing hides Ready and offers the host the lobby (WBP_Briefing.DrawFoot), and the keys match
KEYS = f"""
(event `self.ReadyKeys`
  ; short of players the ready key does nothing and the host's start goes straight back to the lobby
  (bind (_gs _ok) (cast `@GS` (`GameplayStatics.GetGameState`) :!pure true))
  (if (and _ok (and (`@GS.LobbyOpen` _gs) (< (`@KA.Array_Length` (`GameStateBase.PlayerArray` _gs)) (`{CORE}BP_MinigameDefinition.MinPlayers` (`@GS.Definition` _gs)))))
    (if (and (and (`self.HasAuthority`) (not (`self.PauseOpen`))) (or (`self.IsInputKeyDown` self (struct :`KeyName` Enter)) (`self.IsInputKeyDown` self (struct :`KeyName` Gamepad_FaceButton_Left))))
      (set `self.ForceHeld` (+ (`self.ForceHeld`) (`GameplayStatics.GetWorldDeltaSeconds`)))
      (if (> (`self.ForceHeld`) 0.8)
        (set `self.ForceHeld` -1000.0)
        (bind _gi (cast `{CORE}BP_BallMania_GI` (`GameplayStatics.GetGameInstance`)))
        (`@SYS.ExecuteConsoleCommand` (`@KS.Concat_StrStr` "servertravel " (`{CORE}BP_BallMania_GI.LobbyMapPath` _gi))))
      (else
        (set `self.ForceHeld` 0.0)))
    (else
      (`parent.ReadyKeys`))))
"""

GAME = dict(graphs={
    PC: dict(vars=[("HillClock", "Float (double-precision)"), ("LiftNext", "Float (double-precision)"), ("LiftFrom", "Float (double-precision)"),
                   ("LiftSpan", "Float (double-precision)"), ("SeatWord", "String"), ("NewsBalls", "Array of Integer")],
             events=EVENTS + KEYS, replace=("self.Pop",), done="news about you: the frame's alert zone",
             edits=[("drop", "(if (== (`@GS.Phase` _asbp_ua_gs) 1)\n        (if (not (`@SYS.IsValid` (`self.FlightPanel`)))")]),
    # an alert holds about sixteen letters on one line
    GM: dict(edits=[("swap", '" PLACE LEAVING!"', '" LEAVING!"'), ("swap", '"THE TOP BALLOON IS LANDING!"', '"LAST BALLOON!"')]),
}, defaults={PC: {"bUseHudFrame": True}})

if __name__ == "__main__":
    run(GAME)
