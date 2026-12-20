# Roll Up, Roll Up

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#21-roll-up-roll-up); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Roll down your own alley, fly off the ramp into the highest hole you can, then send a seagull to sit on your rival's best hole |
| Three words | Aim for five |
| Format | Free-for-all on private playfields, score on a timer, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 12) |
| Cost | M. First user of the owner-judged result; a local physics shot like the old Bowling lanes |
| Modules | Score (`Unit` "points"), a child of Timer (`BP_RU_Timer`, `Duration` 60) that waits for shots in flight |
| Folder | `Content/BallMania/Minigames/RollUp` |
| Theme | Seaside pier arcade: a row of twelve roll-up alleys on a boardwalk over the sea, striped awnings, bulb signs, gulls |

## Rules

1. Every player has their own alley in a row of twelve. Your ball (the **shot**) waits at the top of your alley. It is a local physics ball, not your pawn (see [Networking](#networking)).
2. **Rolling:** forward speeds the shot up, back brakes it, left and right steer. It doesn't move unless you push it.
3. **The kick:** boost, once per shot, before the ramp, adds `KickSpeed` (260) to the shot's speed.
4. **The ramp** at the end of the alley throws the shot up at 35 degrees with the speed it arrives at. Slower than `LipMin` (300) and it rolls back: "TOO SOFT", no score.
5. **The target board** rises away from you. A shot comes to rest in one of:
   - the **1 trough** across the foot of the board (where everything that rolls back ends up);
   - the **2 ring** (centre, near);
   - the **3 ring** (centre, further);
   - the two **5 cups** (top corners);
   - **the sea**, over the back edge: "SPLASH", no score.

   A hump between the two 5 cups sends a straight, full-power shot back down the centre into the trough, so the 5s need aim.
6. **Calibration target** (the hole positions are set from this, see Arena):

   | Lip speed | Straight down the middle | Aimed at a corner |
   |---|---|---|
   | Under 300 | Rolls back, 0 | Same |
   | 300 to 600 | 1 | 1 |
   | 600 to 760 | 2 (full speed with no kick lands here) | 1 or 2 |
   | 760 to 880 | 3 (kick from a braked speed) | 2 or 3 |
   | 880 to 1000 | Hump, back to the trough, 1 | 5 |
   | Over 1000 | Can't be reached (`RollMax` 700 + `KickSpeed` 260 = 960) | |

7. **The shot settles** when it has been inside a cup's trigger below `SettleSpeed` (20) for `SettleSeconds` (0.4), or falls below the board into the sea. Its owner reports the result; the host checks it and scores it. A new shot appears at the top `ReturnSeconds` (0.8) later. A shot takes about 5 to 6 s.
8. **The gull:** sink a 5, or three shots in a row worth 3 or more, and you earn a seagull. It lands on the best open hole of the player **one place above you** (if you are first, the player in second; ties go to the tied player with the lowest `BallIndex`).
   - It sits on their highest-value open hole (5 left, then 5 right, then 3) for `GullSeconds` (10).
   - On that player's machine it is solid: a shot that hits it bounces off. Knocking it with a shot shoos it away early ("SHOOED!").
   - At most `GullMax` (2) gulls on one alley; a third is wasted (the next player up gets it instead).
9. **The jackpot light** moves across the same hole in every alley at once (from the server clock):
   - it sits on one of the 2, 3 or 5 holes for `JackpotDwell` (5 s), then moves;
   - the **first** shot to settle in the lit hole (by the time it settled, not by when the report arrived) takes `JackpotPay` (5) on top of the hole's value;
   - then the light goes dark for `JackpotRest` (3 s) and relights on another hole.
10. **High tide** from `TideAt` (45 s): every approach is wet. Braking is `TideBrake` (0.35) of normal and steering builds and fades over 0.4 s instead of at once, so speed control is harder.
11. **The end:** no new shot appears after 60 s. A shot past its lip before 60 s still counts if it settles within `LateGrace` (3 s). The game then finishes.

## Round timeline

| Time | What happens |
|---|---|
| Intro | A sweep along the row of alleys to the boards, with the hole numbers on screen, ending behind your own alley |
| 0 to 6 s | First shot. Most players roll at full speed and land a 2; the first 5 or splash teaches the rest |
| 6 to 45 s | About 7 shots each. Gulls start arriving after the first 5s; the jackpot light moves every 5 s |
| 45 s | Shout "HIGH TIDE!"; the music switches to its intense version |
| 45 to 60 s | Two or three shots on the slick approach |
| 60 s | "LAST BALLS!": shots in flight finish, up to 63 s |
| End | Results by score |

## Tuning

All on `BP_MG_RollUp_GM`, category `Tune`, except the shot's handling, which is on `BP_RU_PC` (category `Tune`) because the shot is simulated on the owner's machine. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `RollMax` (PC) | 700 | Make full speed overshoot the 2 | Make the 2 need a kick |
| `RollAccel`, `BrakeDecel` (PC) | 900, 1400 | Make speed control snappier | Make it heavier |
| `SteerSpeed` (PC) | 220 | Make corner shots easier | Make the 5s rarer |
| `KickSpeed` (PC) | 260 | Make the 5 reachable from a lower speed | Force full speed before kicking |
| `LipMin` (PC) | 300 | Punish timid shots | |
| `LipAngle` (PC) | 35 degrees | Shorter, higher arcs | Flatter, longer shots |
| `SettleSpeed`, `SettleSeconds` (PC) | 20, 0.4 s | | Faster shots per minute |
| `ReturnSeconds` (PC) | 0.8 s | | More shots per minute |
| `TideAt`, `TideBrake` | 45 s, 0.35 | | A harsher tide |
| `GullSeconds`, `GullMax` | 10 s, 2 | Stronger gulls | Weaker gulls |
| `GullStreak` | 3 | Fewer gulls | More gulls |
| `JackpotDwell`, `JackpotRest`, `JackpotPay` | 5 s, 3 s, 5 | More reason to chase the light | Less luck |
| `LateGrace` | 3 s | | |
| `MinShotSeconds` (sanity check) | 3.0 s | | Only if real shots are refused |

## Player counts

| Players | Alleys used | Jackpot lights | Notes |
|---|---|---|---|
| 2 | The middle two (6 and 7) | 1 | A straight duel: every gull goes to the other player. No AI |
| 3 to 4 | The middle ones | 1 | Gulls chase the leader most of the time |
| 5 to 8 | The middle ones | 1 | Neighbours' shots are visible either side of your own |
| 9 to 12 | All but the outer ones as needed | 2 (on different holes) | The race for the light becomes a real race |

Unused alleys stay in the map with their shutters down and a "CLOSED" board. Players take the middle alleys first so the camera always has neighbours in view.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_RU_PC` (child of `BP_Minigame_PC`) drives the shot itself, so the pawn's movement settings don't matter while play is on. It sets `bCustomMove` (it handles `IA_Move` itself).

| Property | Value | Why |
|---|---|---|
| `bCustomMove` | on | Move steers the shot, not the pawn |
| `bCanJump` | off | No jump in an alley; the how-to card hides the row |
| `bCanBoost` | on, "KICK" | So the how-to card shows a KICK row. The shared boost itself does nothing here: the pawn is `Frozen`, and the boost is refused while frozen |
| `IA_Boost` | bound again on `BP_RU_PC` | The kick, once per shot, applied to the local shot (Blueprint input bindings in a parent and a child both run). The speed bar shows it, not the shared boost meter, which the HUD hides |
| Pawn | Frozen and hidden from `StartRound` to the end | The pawn waits on its spawn marker at the head of its alley and is shown again for the winner camera |

The PC adds the input to the shot's own speed model (`RollAccel`, `BrakeDecel`, `SteerSpeed`), not through `CharacterMovementComponent`. This is the one deliberate exception to "every ball uses the shared roll code", for the reason the Bowling lesson gives: a playfield of your own needs no networking only if its playing piece is local.

`BumpScale` doesn't matter: balls never meet.

## Arena

Units are cm. The pier deck is at `FloorZ` 2000 (like the template). Each alley runs along +X from its start; alleys sit side by side along Y, `AlleyPitch` 500 apart (300 of alley, 200 of dividers), alley `i` (0 to 11) centred at y = (i - 5.5) x 500. `ArenaCentre` is the middle of the row at the boards' foot (x 1800, y 0).

```
        one alley, side view (not to scale)
                                         5 cups   back lip
                                    3   _o__o_|
                               2   _o__/  hump \ sea
  start  approach (flat)      _o__/ board rises 15 deg
  [ball]=====================/ramp lip   (x 1800 to 2600)
  x 0                  x 1400  x 1600 gap
```

- **Start:** a pad at x 0, the shot appears there 25 above the floor. Each alley's `BP_MinigameSpawn` marker is at x -150, 92 above the floor, so the pawn waits behind its own shot.
- **Approach:** flat, x 0 to 1400, 300 wide, with side rails 40 high (the shot can't hop out).
- **Ramp:** x 1400 to 1600, rising 60. The lip at x 1600 is a trigger, not a shape: the PC sets the shot's velocity to its speed at `LipAngle` there, so the throw doesn't depend on how the shot bumps up the ramp.
- **Gap:** x 1600 to 1800, open over a catch tray 100 below that tips a shot that falls short back onto the approach ("TOO SOFT").
- **Target board:** from x 1800, 400 wide, 800 long, rising 15 degrees (its far end is about 215 above its foot), with side walls 80 high.
  - 1 trough: across the full width at the foot, x 1800 to 1900, 60 deep.
  - 2 ring: a cup of radius 70 on the centreline, starting near x 2050.
  - 3 ring: radius 55, near x 2250.
  - 5 cups: radius 40 (the shot is 50 across), near x 2450, at y +/- 120 from the centreline.
  - The hump: a rounded ridge between the 5 cups, 40 high, sending balls back down the centre.
  - Back lip at x 2600, 20 high. Over it is open sea.
- **Calibrate before placing holes:** `Tools/rollup_calibrate.py` fires shots in one alley at lip speeds from 300 to 1000 in steps of 20, straight and at +/- 120 aim, and prints where each settles. Move the cups until the table in Rules holds for at least 8 shots in 10.
- **Each cup** has a trigger box under its rim (`HoleIndex` 1, 2, 3, 4 for 5 left, 5 for 5 right; 0 is the sea) and a jackpot lamp ring round the rim.
- **Dividers** between alleys are 200 wide and 120 high, so a shot can't cross, and a neighbour's board is visible from your camera.
- **The sea** is a plane 600 below the deck; a shot under z 1700 counts as a splash.
- **Camera space:** the row is 6000 wide, under open sky, for the shared intro sweep; nothing tall within 2500 of the row's middle.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_RollUp_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and `BP_RU_Timer`) | Tune variables; `AssignAlleys` (in `StageBall`: middle alleys first), `JudgeResult` (the sanity checks, below), `ScoreShot`, `AwardGull`, `JackpotTick` (0.1 s), `CloseAlleys`; game-state class `BP_RU_GS`, controller `BP_RU_PC`, player state `BP_RU_PS` |
| `BP_RU_GS` | `BP_Minigame_GS` | Replicated: `JackpotHoles` (array of hole index, -1 dark), `JackpotUntil`, `bTide`, `bClosed`. `bHideCount` on |
| `BP_RU_PS` | `BP_Minigame_PS` | Replicated: `AlleyIndex`, `Streak`, `Gulls` (array of `HoleIndex` and `Until`), `ShotId`, `ShotLipVel`, `ShotLipAt`, `ShotHole` (with RepNotify, for ghosts). `ForceNetUpdate` after each change |
| `BP_RU_PC` | `BP_Minigame_PC` | Shot handling Tune values; `SpawnShot` (local), `ShotTick`, `OnLip`, `OnSettle`, `KickUsed`; local gull actors for its own alley; camera (`ChooseView`); creates `WBP_RU_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_RU_Shot` | Actor, **not replicated** (`SetReplicates false` in `BeginPlay`) | A sphere (radius 25) simulating physics, physics material `PM_RU_Shot` (friction 0.4, restitution 0.35), mass 5 kg. `Phase` 0 rolling (velocity set by the PC every tick), 1 flying (free physics), 2 settled. Copies the materials of the owner's `Ball` mesh at spawn; no hat |
| `BP_RU_Ghost` | Actor, not replicated | Another player's shot, drawn on every machine but that player's. Flies the arc from `ShotLipVel` and `ShotLipAt`, then eases into `ShotHole` over 0.4 s and drops. No collision |
| `BP_RU_Gull` | Actor, not replicated | The seagull over a cup. Solid (sphere radius 45, blocks `PhysicsBody`) only on the alley owner's machine; scenery elsewhere. Flaps off when shooed or timed out |
| `BP_RU_Alley` | Actor placed 12 times in the map | `AlleyIndex`; the cup triggers, lamps, shutter (`bClosed`) and the "CLOSED" board; scenery the same on every machine |
| `BP_RU_Timer` | `BP_MGModule_Timer` | At zero, calls `CloseAlleys`; finishes when no player's `bShotLive` is set, or after `LateGrace` |
| `WBP_RU_HUD` | UserWidget | See UI |
| `DA_MG_RollUp` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (first needed here; specified in full below).
- **Fun log** (built by Lightning Rod). Events: `score`, `lead`, `shot` (value = hole value, 0 for a splash or too soft), `gull` (value = the victim's index), `shoo`, `jackpot`, `reject` (value = the check that failed), `idle`.
- **Per-player pop** (built by Lightning Rod), for "+5", "JACKPOT +5", "GULL!" and "SHOOED!".

### The owner-judged result (shared piece)

Goes on `BP_Minigame_PC` and `BP_Minigame_GM`, so every later game that judges on the owner (Leaf It Late, Drum Roll) uses the same path. Update [minigame-framework.md](../minigame-framework.md) when it is built.

- **On the owning machine:** `BP_Minigame_PC.ReportResult(Seq, Kind, Value, Data, At)`, **Run on Server, reliable**:
  - `Seq` (integer): counts up from 1 per controller. The owner keeps `NextResultSeq`.
  - `Kind` (name): what is being reported (`lip`, `hole`, `shoo` here).
  - `Value` (float) and `Data` (vector): the game's numbers.
  - `At` (float): the owner's `GetServerWorldTimeSeconds` when the event happened.

  Check it is a real RPC with `BlueprintToolset.GetEventReplication` after writing it (the networking lesson).
- **On the host, in `BP_Minigame_PC` before the game sees it** (the generic checks):
  1. The game is in play, or finished less than `ResultGrace` (3 s, on the game mode) ago.
  2. `Seq` is higher than the last one accepted from this controller (`LastResultSeq`). Duplicates and replays are dropped.
  3. `At` is no later than the host's clock plus 0.1 s, and no earlier than the host's clock minus (the player's ping plus `ResultSlack`, 0.5 s).
  4. Then `BP_Minigame_GM.JudgeResult(Controller, Kind, Value, Data, At)`, which the game overrides and which returns Accepted. The base returns false.

  A refused report prints `FUN|t|reject|player|code` and changes nothing. The owner isn't told.
- **The owner shows its own result at once** (the pop, the sound) without waiting; the score on the scoreboard is the host's. A rare refusal shows as a pop with no score; that is accepted.
- **Position history** (optional part, built with the first game that needs it, Leaf It Late or Drum Roll): on the host, `BP_Character` records its location every 0.05 s for 1.5 s (`PosHistory`), and `PosAt(Time)` returns the nearest sample. Sanity checks that compare a report with where the host saw the ball use it.

### What Roll Up sends and checks

- **At the lip** (the moment the shot leaves the ramp): `ReportResult(Seq, "lip", Speed, LipVelocity, At)`. Others start a ghost from it at once.
- **At settle:** `ReportResult(Seq, "hole", HoleIndex, SettleLocation, At)`, `HoleIndex` 0 for a splash or too soft.
- **After hitting a gull:** `ReportResult(Seq, "shoo", HoleIndex, ShotLocation, At)`.
- **`JudgeResult` checks** (each refusal has a code for the log):
  1. `lip`: speed no more than `RollMax` + `KickSpeed` + 5%; at least `MinShotSeconds` (3.0) since this player's last `lip`; the player is in play.
  2. `hole`: follows a `lip` from this player within 0.3 to 6 s (`At` minus the lip's `At`); `HoleIndex` 0 to 5.
  3. `hole`: the lip speed could reach it. The flat range of the lip velocity, v² sin(2 x `LipAngle`) / 980, must be at least the hole's distance past the lip minus 250 (a slow shot can't reach a far cup; a fast one can roll back into a near one, so there is no upper bound).
  4. `hole`: the hole had no gull on this player's alley at `At` (0.3 s of grace either side, for the gull's arrival and departure crossing the report).
  5. `shoo`: a gull is on that hole now.
- **Accepted `hole`:** `ScoreShot` adds the hole's value with the Score module, updates `Streak`, checks for a gull and the jackpot, and sets `ShotHole` on the player state.
- **The jackpot race:** the host holds jackpot claims for 0.25 s after the first one, then gives it to the earliest `At`, so a client isn't beaten by the host's own zero ping.

## Networking

- **Owner-judged.** Each shot is simulated by physics on its owner's machine only. Nothing about it is replicated while it rolls; the host scores the results it is sent, after the checks above. This is the old Bowling trust pattern, and the host trusts the physics.
- **The pawn never moves during play**, so there are no movement corrections to count from this game's own systems. Still count them at 150 ms over a round: the pass mark is 0.
- **Everything shared is host data read on every machine:**
  - the jackpot light: `JackpotHoles` and `JackpotUntil` on the game state, timed from the server clock;
  - gulls: `Gulls` on each player state; the victim's machine spawns a solid local gull, the rest spawn a visual one;
  - the tide: `bTide`.
- **How others see your shots:** the `lip` report sets `ShotId`, `ShotLipVel` and `ShotLipAt` on your player state. Every other machine spawns a `BP_RU_Ghost` at your alley's lip and flies the parabola from `ShotLipAt` against `GetServerWorldTimeSeconds`. When `ShotHole` arrives, the ghost eases into that cup (or splashes). The ghost only shows the shot from the lip on; the approach isn't shown. Ghosts never collide and never score.
- **Split screen:** every machine already has all twelve alleys as scenery, so each local player plays in their own alley with their own local shot, and there is nothing to offset (the Bowling copies needed 120 m only because each machine had one lane). Each local player's camera frames their own alley. A gull is solid only in its own alley, so it can't touch a neighbour's shot on the same machine.
- **A player leaving:** their alley's shutter comes down and their ghost is removed; their score stays on the board until the end and they are unranked as usual.
- **Late reports:** a shot settling after 60 s is still accepted within `ResultGrace`. `BP_RU_Timer` waits for it.

## UI

**Definition:**

- `DisplayName` ROLL UP, ROLL UP.
- `Tagline` "Aim for five".
- `HowToPlay` "Roll it in the high holes!" (26 characters).
- `ControlHints`: move, boost (as KICK).
- `AccentColour` seaside teal (0.1, 0.65, 0.7).
- `Icon`: a ball dropping into a ringed cup marked 5.

**How-to card:** the shared card, with the boost row only (labelled KICK). Jump is off.

**HUD (`WBP_RU_HUD`, over the shared HUD):**

- **Speed bar**, bottom centre: a horizontal `WBP_Pill` bar (pink fill, dark outline) for the shot's current speed, with four `WBP_Badge` markers along it at the lip-speed bands: 1, 2, 3 and 5 (the 5 badge gold).
  - A pale "ghost" segment past the fill shows where the kick would take you, until the kick is used.
  - Under it, a `WBP_PromptLine`: "{boost} KICK" while unused, greyed after.
  - With the tide on, the bar wobbles slightly and turns sea blue.
- **Streak pips**, beside your score: three small round `WBP_Badge`s that fill (gold) for each shot of 3 or more in a row, and pop when a gull is earned.
- **Gull warning:** when a gull lands on your alley, a pill "GULL ON YOUR 5!" (white text on Slate) above the speed bar for 1.5 s, with the sender's ball colour on the left.
- **Jackpot chip**, top centre under the clock: "JACKPOT 5" on a gold `WBP_Pill` with a lamp glyph, flashing when it moves.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Hole numbers** are printed on the board itself in big white figures with dark purple outlines (1, 2, 3, 5), so they read in the intro.
- **The jackpot lamp ring** round the lit cup in every alley: a gold bulb ring that chases round. Shape plus colour.
- **Your alley:** an arch over the start with your ball colour and name on it, and a white ring on the floor under your shot (the "your ball" marker; the camera is fixed). Ghosts are drawn at 70% opacity with no ring.
- **Gull:** a white bird on the cup, plainly visible. On your own alley it has a red ring under it (it blocks you); on others it doesn't.
- **Numbers:** a white "+3" rises from a cup when a shot settles in it, on every alley (from `ShotHole`); gold "+10" for a jackpot.

**Per-player pops:**

- For the shooter: "+5" (gold), "+3", "+2", "+1" (white), "SPLASH!" (blue), "TOO SOFT" (Slate), "JACKPOT +5" (gold), "GULL SENT!" (white).
- For the victim: "GULL!" (Slate); for a shoo: "SHOOED!" (white).

**Shouts** (global moments only): "HIGH TIDE!" at 45 s, "LAST BALLS!" at 60 s.

**Camera:** `BP_RU_PC.ChooseView` during play (`SetViewMode` 10): behind and above the start of your alley, at (x -450, z 380 above the floor) looking at the board's middle (x 2200). `CamGoal` follows the shot's X, clamped from -450 to 700, so the camera dollies a little as you roll. The intro and the winner camera are the shared ones; the intro needs a custom `ChooseView` too, because the shared orbit is framed for a round arena (the Pins vs Balls lesson): a sweep along the row from one end to your alley.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/pier.py`; import with `Tools/rollup_import.py`; map with `Tools/rollup_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Pier_Deck` | 4 x 4 m boardwalk tile, 0.3 m thick, planks along X. Origin at the centre of the top | `Wood` (`MI_Kit_DockWoodLight`), `Gap` (`MI_Kit_DockWoodDark`) | One flat box |
| `SM_Pier_Alley` | One alley: approach 14 m x 3 m, ramp 2 m rising 0.6 m, gap 2 m with catch tray, all along +X (check the FBX Y flip; the piece is symmetric across X so only the length matters). Origin at the start, centre of the floor | `Felt` (`MI_Kit_PierFelt`), `Rail` (`MI_Kit_PierRail`), `Trim` (`MI_Kit_Brass`) | Boxes for the floor and each rail; a wedge hull for the ramp; a box for the tray |
| `SM_Pier_Board` | Target board: 4 m wide, 8 m long, rising 15 degrees, with the trough, the 2 and 3 rings, two 5 cups, the hump, side walls 0.8 m and the back lip. Origin at the foot, centre | `Board` (`MI_Kit_PierBoard`), `Ring` (`MI_Kit_PierRing`), `Cup` (`MI_Kit_PierCup`), `Trim` | **Complex collision as simple** (the cups are holes; a convex hull would fill them). Check with traces that every cup is open |
| `SM_Pier_Divider` | 2 m wide, 26 m long, 1.2 m high cabinet side between alleys, with a striped top. Origin at the start end, centre of the foot | `Cabinet` (`MI_Kit_PierCabinet`), `Stripe` (`MI_Kit_CandyRed`), `Trim` | One box |
| `SM_Pier_Arch` | Arch over the alley's start, 4 m wide, 3.5 m tall, with a blank sign panel. Origin at the foot, centre | `Cabinet`, `Sign` (`MI_Kit_Cream`), `Bulb` (`MI_Kit_PierBulb`) | None |
| `SM_Pier_Shutter` | Roller shutter closing an alley, 3 m x 1.4 m. Origin at its bottom centre | `Shutter` (`MI_Kit_Iron`), `Board` (`MI_Kit_Cream`) | One box |
| `SM_Pier_Lamp` | Bulb ring for a cup, 0.9 m across (scale for the 2 and 3 rings), 12 bulbs. Origin at the centre | `Bulb` | None |
| `SM_Pier_Numeral_1`, `_2`, `_3`, `_5` | Flat figures 0.6 m tall, 0.05 m thick, made with `Mesh.one_sided` off (they are closed prisms). Origin at the centre | `Numeral` (`MI_Kit_MilkWhite`) | None |
| `SM_Pier_Gull` | Seagull sitting, 0.6 m long, rigid parts: body, two wings (separate meshes `SM_Pier_GullWing_L`/`_R` for the flap). Origin at the feet | `Feather` (`MI_Kit_MilkWhite`), `Wing` (`MI_Kit_PierGrey`), `Beak` (`MI_Kit_Gold`) | None (the Blueprint has its own sphere) |
| `SM_Pier_Awning` | Striped awning 6 m wide, 2 m deep, over the backs of the boards. Origin at the wall edge | `Stripe` (`MI_Kit_CandyRed`), `Canvas` (`MI_Kit_Sail`) | None |
| `SM_Pier_Piling` | Pier leg 0.6 m across, 8 m tall, barnacles at the waterline. Origin at deck height | `Wood` (`MI_Kit_DockWoodDark`) | None |
| `SM_Pier_Rail` | 4 m of seaside railing, white posts. Origin at the foot | `Rail` (`MI_Kit_MilkWhite`) | None (invisible walls block) |
| `SM_Pier_Sign` | Big "ROLL UP" bulb sign 8 m wide over the middle of the row. Origin at its foot | `Sign` (`MI_Kit_PierCabinet`), `Bulb` | None |

Reused: `SM_Dock_Barrel`, `SM_Dock_Crate` and `SM_Dock_Rail` for scenery on the boardwalk; `SM_Magma_Sea` is not a fit (lava palette), so the sea is a plane with `MI_Kit_PierSea`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_PierFelt` | Pale mint felt (0.55, 0.8, 0.7) | `Variation` 0.08. Safe floor: pale and matte |
| `MI_Kit_PierRail` | Cream (0.9, 0.85, 0.72) | |
| `MI_Kit_PierBoard` | Pale sky blue (0.6, 0.78, 0.9) | |
| `MI_Kit_PierRing` | Teal (0.1, 0.6, 0.65) | |
| `MI_Kit_PierCup` | Dark navy (0.05, 0.07, 0.15) | So a cup reads as a hole |
| `MI_Kit_PierCabinet` | Seaside red-brown (0.45, 0.12, 0.08) | |
| `MI_Kit_PierBulb` | Warm white (1.0, 0.85, 0.55) | Emissive strength 3, green below red so it doesn't clip |
| `MI_Kit_PierGrey` | Gull grey (0.55, 0.58, 0.62) | |
| `MI_Kit_PierSea` | Sea green-blue (0.05, 0.35, 0.45) | `Variation` 0.2, `VariationScale` 600, roughness 0.3 |

**Map** (`Tools/rollup_build.py`, safe to rerun): the deck tiles, twelve `BP_RU_Alley` actors (each placing an alley, a board, numerals and lamps) with dividers between, arches, the "ROLL UP" sign, awnings, pilings and railings, the sea plane, invisible Pawn-only walls round the deck, twelve spawn markers (one per alley at x -150, 92 above the deck), and a bright seaside sky with the sun behind the players.

Add a `Gallery/Pier` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Pier_Roll` | New, 1 s loop | The shot rolling on felt; pitch from speed |
| `S_Pier_Kick` | New | The kick: a wooden thunk |
| `S_Pier_Cup` | New, one per value (1, 2, 3, 5) | A shot dropping in; the 5 is a bell. Pitch rises with value |
| `S_Pier_Jackpot` | New | Bells and a coin rush. Plays on every machine for the winner of the light |
| `S_Pier_Gull` | New | A gull's squawk as it lands. It is the warning that one is on your alley; it must be heard |
| `S_Pier_Waves` | New, 20 s loop | Ambient sea under the pier |
| `S_Music_Pier`, `S_Music_PierIntense` | New, 32 s loops | A cheerful arcade organ; intense from 45 s |
| `S_Splash` | Existing | A shot over the back into the sea |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_pier_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Aiming for the 5 is a real choice: it pays more, but misses are common enough that the 2 and 3 are worth taking.
2. The gull and the jackpot make it feel like a contest, not solitaire: players look at each other's alleys and the scoreboard.
3. A shot takes about 5 to 6 s, so nobody waits.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Shots per player per round | 9 to 12 | Under 7: shorten `ReturnSeconds` or the approach |
| Share of a trying player's shots that are 5s | 20 to 45% | Over 60% (too easy) or under 10% (too hard): move the cups |
| Splashes and too-softs, trying players | 10 to 25% of shots | Over 35%: the speed bar isn't readable |
| Gulls per round (4 players) | 2 to 5 | 0 (rule unused) or over 8 (noise) |
| Jackpots taken per round | 4 to 8 | Under 2: raise `JackpotDwell` |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| `reject` events | 0 | Any: a sanity check is wrong, or a real bug |

**Lazy tests:**

- STAND STILL: the shot never moves, last on 0.
- Hold forward the whole round, no kick: every shot a 2, about 20 points. It must lose to a player going for 3s and 5s.
- Hold forward and press the kick every shot, no steering: the hump sends it to the trough, 1 each. Must lose.
- WANDER: random input makes mostly too-softs and 1s.

**Kill criteria:** after two rounds of tuning (cup positions, `KickSpeed` 200 to 320, `SteerSpeed` 160 to 300), either players say they didn't notice anyone else (it still feels like solitaire), or holding forward with no kick is within 20% of the best trying score. Then rework (try alleys that share a target board in pairs, so shots collide) or drop the game.

**Script scenario:** `Tools/mp_test/rollup_round.py`, with 3 windows.

1. On a client, fire shots at fixed lip speeds (by setting the shot's velocity at the lip) of 650, 820 and 940 aimed at a corner.
2. Check:
   - each settles in the hole the calibration table says (2, 3, 5);
   - the score is the same on every machine;
   - the host and the other client each spawned a ghost for every shot, and it ended in the same cup;
   - a 5 sends a gull to the right player, and that player's shot bounces off it on their machine only.
3. Send a forged report from a client (a `hole` of 5 with no `lip` before it, and a `lip` faster than allowed). Check both are refused and logged as `reject`.
4. Two players sink into a lit jackpot cup within 0.1 s of each other (host and client): the earlier `At` wins.
5. Repeat at 150 ms of lag: scores still match, and the server logs no `Server: Error for` lines for any pawn (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Roll Up, Roll Up to the board with Tools/board.py (status Ready to build, priority
Medium, pitch "Aim for five"). In its body link docs/minigames/roll-up-roll-up.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Roll Up, Roll Up grey-box from docs/minigames/roll-up-roll-up.md, following docs/minigames/README.md
(stage 1), docs/minigame-framework.md (Turn-based games and custom pieces) and the Bowling (deleted) section of
docs/implementation.md.
- Create it with Tools/new_minigame.py ("RollUp", "ROLL UP, ROLL UP", modules ["Score", "Timer"]), then replace
  the Timer with a child BP_RU_Timer that waits for shots in flight.
- Build twelve alleys from engine cubes and wedges at the sizes in the Arena section (cups as cylinders cut
  into a tilted slab, or a slab with cylinder holes made of boxes), with dividers, invisible walls and one
  spawn marker per alley, from a rerunnable Tools/rollup_build.py.
- Write the local shot (BP_RU_Shot, not replicated), BP_RU_PC's speed model, kick, lip and settle, ghosts and
  gulls (cube placeholders), and every rule with the Tune variables as defaults.
- Build the shared owner-judged result (ReportResult on BP_Minigame_PC, JudgeResult on BP_Minigame_GM, the
  generic checks) exactly as the spec describes, and the game's own sanity checks. Check the RPC with
  BlueprintToolset.GetEventReplication. Skip PosHistory: no game needs it yet.
- Write Tools/rollup_calibrate.py and move the cups until the calibration table holds.
- Use only the shared HUD plus a plain text speed readout for now. Fill DA_MG_RollUp and enable it.
Then run the fun gate: the lazy tests with dev-mode test players and by hand (hold forward; hold forward and
kick), and five rounds with 3 windows, and report the fun_report numbers against the spec's Fun test table.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't start
art or custom UI.
```

**Stage 2: network**

```
Network-test Roll Up, Roll Up (docs/minigames/roll-up-roll-up.md, Networking and Fun test sections). Write
Tools/mp_test/rollup_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag,
including the forged reports and the jackpot race. Check every score, ghost and gull from the client side as
well as the host. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md (the owner-judged result is a shared piece: document how to use it there and mark
it built in docs/minigames/README.md).
```

**Stage 3: UI**

```
Design the Roll Up, Roll Up HUD from the UI section of docs/minigames/roll-up-roll-up.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the speed bar with
its hole bands and kick ghost, the streak pips and the gull warning, shown over a screenshot of the grey-box
from the alley camera, and stop for me to pick.
After I pick: build WBP_RU_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), the
numbers over the cups, the your-ball ring, the jackpot chip and the pops, and the row-sweep intro camera.
Check it by screenshot on host and client, and in two-player split screen.
```

**Stage 4: art**

```
Make the Roll Up, Roll Up art from the Art section of docs/minigames/roll-up-roll-up.md, following
docs/art-kit.md. Write Tools/blender/assets/pier.py (kit_lib helpers, TUNE values at the top, seeded, coarse
facets, collision as listed; the board uses complex collision as simple), build it with build_kit.py, import
with a new Tools/rollup_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_Pier*
instances after checking the names are free), and add a Gallery/Pier group to KitGallery. Show me captures of
each piece in the lit gallery before placing them.
After I approve, switch Tools/rollup_build.py from grey-box to the real pieces, rerun
Tools/rollup_calibrate.py (the real board's cups must still match the table), trace that every cup is open,
set the seaside sky, and check the intro sweep with captures along its path.
```

**Stage 5: sound**

```
Make the Roll Up, Roll Up sounds from the Sound section of docs/minigames/roll-up-roll-up.md with a new
Tools/audio/make_pier_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the roll loop pitched by speed, the kick, a cup sound per value, the jackpot bells, the gull squawk on
the victim's machine, waves, and the intense music from 45 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Roll Up, Roll Up has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; owner-judged result built; cups calibrated
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms; forged reports refused; scores and ghosts match
- [ ] HUD mock-up picked; HUD, numbers, ring and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces and recalibrated
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: the ball in your alley is a local shot, not your pawn, and the kick is once per shot. The ideas doc said "boost up the ramp"; a boost on a predicted pawn every 6 s for 12 players is the rubber-band case, and a local shot needs no networking.
- Changed: "three in a row" is defined as three shots worth 3 or more, and the gull lands on the best open hole, with a way to shoo it. The ideas doc didn't say what a gull does or how to get rid of one.
- Changed: the tide makes braking weaker rather than making everything faster, so the last 15 s test control, not luck.
- Should a gull on the leader be worth more (the leader gets two)? Only if the leader at 75% wins too often.
- Is the ghost from the lip on enough, or do players want to see neighbours' approaches too (a second `roll` report at the kick)?
- Does the Score module share places on a tie?

## Playtest notes

None yet.
