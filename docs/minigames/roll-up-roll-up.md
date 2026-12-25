# Roll Up, Roll Up

**Status:** spec only, written 20 December 2026, rules rewritten as a horse derby 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#21-roll-up-roll-up); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | The pier derby: roll balls into holes to move your horse along the track, and pass a rival's horse to make it stumble back |
| Three words | Win the derby |
| Format | Free-for-all on private alleys with one shared horse race, furthest horse when time runs out, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 12) |
| Cost | M. First user of the owner-judged result; a local physics shot like the old Bowling lanes |
| Modules | Score (`Unit` "steps"), a child of Timer (`BP_RU_Timer`, `Duration` 60) that waits for balls still rolling |
| Folder | `Content/BallMania/Minigames/RollUp` |
| Theme | Seaside pier arcade: a row of twelve roll-up alleys on a boardwalk over the sea, striped awnings, bulb signs, a horse derby track |

## Rules

1. Every player has their own alley in a row of twelve, and a **horse** on the derby track above the target boards. The horses run in parallel lanes, so every player sees all of them all the time. Your ball (the **shot**) waits at the top of your alley. It is a local physics ball, not your pawn (see [Networking](#networking)).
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

7. **The shot settles** when it has been inside a cup's trigger below `SettleSpeed` (20) for `SettleSeconds` (0.4), or falls below the board into the sea. Its owner reports the result; the host checks it and moves the horse. A new shot appears at the top `ReturnSeconds` (0.8) later. A shot takes about 5 to 6 s.
8. **Your horse** moves as many steps as the hole's number: 1, 2, 3 or 5. A splash or a soft shot moves it 0. Your place on the track is your score.
9. **Passing:** when your horse moves from level with or behind a rival's to in front of it, that rival's horse stumbles back `KnockBack` (2) steps, never below the start.
   - One shot knocks back **one** horse at most: the front-most rival it passed. If several are level there, one is drawn by lot.
   - Drawing level is not passing. A horse that is pushed back doesn't count as somebody else passing it.
   - A horse that has stumbled can't stumble again until its own next scoring shot, and never within `StumbleSafe` (3 s). It blinks meanwhile. If the front-most rival you pass is blinking, nobody stumbles.
10. **The light:** one hole is lit on every board at once. It moves every `LightDwell` (8 s) between the 3 and the two 5s, never the same hole twice running, with no dark gap, to the end of the round.
    - A ball in the lit hole moves your horse `LightBonus` (2) extra steps: a 3 gives 5 and a 5 gives 7. Being first into it means nothing.
    - A horse **alone in front** gets no bonus. Horses level for first do.
    - Both are settled as your ball leaves the ramp: was the hole lit, and were you alone in front? Nothing that happens while the ball is in the air changes it.
11. **The order of results:** the host holds each result for `ResultHold` (0.25 s), then settles them by the time they happened, so the host's own shots don't go first.
12. **The end:** at 45 s the shout is "FINAL STRETCH!"; the rules stay the same. At 60 s no new shot appears. A ball that is already rolling may finish, for up to `LateGrace` (6 s), and still moves its horse. Then the game ends. The furthest horse wins.

Why it holds together: whoever is alone in front has nobody to pass and gets no bonus, so must keep hitting plain 5s. Everybody behind has a horse to pass, and a lit 3 that is worth as much as the leader's 5. There is no other catch-up rule. Expect 9 to 11 shots each, so very roughly 20 to 40 steps.

### Scoring, 25 December 2026

The first version was twelve solo games side by side: holes paid points, a seagull chosen by the game blocked the next player up, the first ball into a moving light took 5 more, and a high tide spoiled control for the last 15 s. Too many rules, no contest you could see, and a jackpot that was a race to be first in a hole, the fault Richard found in Mole in One. Compared on paper only:

| Option | Verdict |
|---|---|
| **Pier derby** | **Chosen.** The real pier game this is based on. Everybody watches one track, and the gap to the next horse tells you which hole you need |
| Points, gulls, jackpot and tide (the old rules) | Solo play with a race for a light |
| Same hole, no points, in volleys | With 12 players and five holes nearly everybody clashes, and a good shot earns nothing for reasons you couldn't see |
| One shared board, real balls knock each other out | The most contact, but twelve physics balls must agree on every machine, and it is close to Polar Shuffle's stones |
| Sink a rival's colour to take their points | Everybody picks on the leader or on a child, and twelve colours on five holes can't be read |

After a second look the lit hole became 2 extra steps instead of double, because double made second place better than first. One shot knocks back one horse instead of all it passed, or a full field would stand still. The speed bar lost its hole markers and its preview of the kick: Richard had the same thing removed from Polar Shuffle.

## Round timeline

| Time | What happens |
|---|---|
| Intro | A sweep along the row of alleys to the boards and the derby track, with the hole numbers on screen, ending behind your own alley |
| 0 to 6 s | First shot. All horses start level, so everybody may use the light. Most players roll at full speed and land a 2 |
| 6 to 45 s | About 7 shots each. Horses pass and stumble; the light moves every 8 s |
| 45 s | Shout "FINAL STRETCH!"; the music switches to its intense version |
| 45 to 60 s | Two or three more shots |
| 60 s | "LAST BALLS!": balls already rolling finish, up to 66 s |
| End | Results by steps |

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
| `KnockBack` | 2 steps | Passing matters more | Holes matter more |
| `StumbleSafe` | 3 s | Fewer stumbles in a big field | More |
| `LightDwell` | 8 s | More time to aim at the lit hole | A light that moves before a shot can use it |
| `LightBonus` | 2 steps | Easier to catch the leader, until sitting second becomes the best plan | The light matters less |
| `ResultHold` | 0.25 s | | Risks the host's shots going first |
| `LateGrace` | 6 s | | A ball started at 60 s may not get to finish |
| `MinShotSeconds` (sanity check) | 3.0 s | | Only if real shots are refused |

## Player counts

One light at every size. Lanes are only drawn for the horses in play.

| Players | Alleys used | Notes |
|---|---|---|
| 2 | The middle two (6 and 7) | The best size for it: one horse is in front, the other has the bonus and a horse to pass. No AI |
| 3 to 4 | The middle ones | |
| 5 to 8 | The middle ones | Neighbours' shots are visible either side of your own |
| 9 to 12 | All but the outer ones as needed | A bunched field. A horse loses 2 at most for each scoring shot of its own |

Unused alleys stay in the map with their shutters down and a "CLOSED" board. Players take the middle alleys first so the camera always has neighbours in view.

## Finishing order

The Score module ranks by steps. Horses level on the track share a place and go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` steps". The score goes down when a horse stumbles: `AddScore` takes a negative amount (Lightning Rod already took points that way). Never take more steps than the horse has.

## Controls

`BP_RU_PC` (child of `BP_Minigame_PC`) drives the shot itself, so the pawn's movement settings don't matter while play is on. It sets `bCustomMove` (it handles `IA_Move` itself).

| Property | Value | Why |
|---|---|---|
| `bCustomMove` | on | Move steers the shot, not the pawn |
| `bCanJump` | off | No jump in an alley; the briefing hides the row |
| `bCanBoost` | on, "KICK" | So the briefing and the HUD show a KICK row. The shared boost itself does nothing here: the pawn is `Frozen`, and the boost is refused while frozen |
| `IA_Boost` | bound again on `BP_RU_PC` | The kick, once per shot, applied to the local shot (Blueprint input bindings in a parent and a child both run). The HUD's boost ring shows whether it is left (`SetBoost`), not the shared cooldown |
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
- **Each cup** has a trigger box under its rim (`HoleIndex` 1, 2, 3, 4 for 5 left, 5 for 5 right; 0 is the sea) and a lamp ring round the rim for the light.
- **Dividers** between alleys are 200 wide and 120 high, so a shot can't cross, and a neighbour's board is visible from your camera.
- **The sea** is a plane 600 below the deck; a shot under z 1700 counts as a splash.
- **Derby track:** above and behind the target boards, inside every player's fixed camera view. It is drawn on each machine behind that player's own alley, because the row is 60 m wide and one track in the middle would be off the screen from the outer alleys. Every copy shows the same positions.
  - 60 steps of 40 (24 m along Y) from a start gate to a winning post, centred on the alley, at x 2900. A horse past step 60 stays on the last step on screen but its steps still count.
  - Up to 12 lanes, each 50 higher and 20 further back than the one in front, the lowest about 450 above the deck. Lane order is alley order.
  - These are starting sizes. Check with captures from an alley in the middle and one at the end, with 2 and 12 horses, that every horse shows and no shot in flight hides it.
- **Camera space:** the row is 6000 wide, under open sky, for the intro sweep; nothing taller than the track and its sign near the row.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_RollUp_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and `BP_RU_Timer`) | Tune variables; `AssignAlleys` (in `StageBall`: middle alleys first), `JudgeResult` (the sanity checks, below), `HoldResult` and `SettleResults` (in time order), `MoveHorse` (steps, bonus, passing and the stumble), `LightTick` (0.1 s), `CloseAlleys`; game-state class `BP_RU_GS`, controller `BP_RU_PC`, player state `BP_RU_PS` |
| `BP_RU_GS` | `BP_Minigame_GS` | Replicated: `LitHole` (3, 4 or 5), `LitUntil`, `bClosed`. `bHideCount` on |
| `BP_RU_PS` | `BP_Minigame_PS` | Replicated: `AlleyIndex`, `Steps`, `StumbleSafeUntil`, `bShotSinceStumble`, `ShotId`, `ShotLipVel`, `ShotLipAt`, `bShotBonus` (whether this shot may use the light), `ShotHole` (with RepNotify, for ghosts). `ForceNetUpdate` after each change |
| `BP_RU_PC` | `BP_Minigame_PC` | Shot handling Tune values; `SpawnShot` (local), `ShotTick`, `OnLip`, `OnSettle`, `KickUsed`; spawns the local `BP_RU_Track` behind its own alley; camera (`ChooseView`); `bUseHudFrame` and `FeedHud` |
| `BP_RU_Shot` | Actor, **not replicated** (`SetReplicates false` in `BeginPlay`) | A sphere (radius 25) simulating physics, physics material `PM_RU_Shot` (friction 0.4, restitution 0.35), mass 5 kg. `Phase` 0 rolling (velocity set by the PC every tick), 1 flying (free physics), 2 settled. Copies the materials of the owner's `Ball` mesh at spawn; no hat |
| `BP_RU_Ghost` | Actor, not replicated | Another player's shot, drawn on every machine but that player's. Flies the arc from `ShotLipVel` and `ShotLipAt`, then eases into `ShotHole` over 0.4 s and drops. No collision |
| `BP_RU_Track` | Actor, not replicated, one per machine | The derby track with a `BP_RU_Horse` per player in play. Scenery only |
| `BP_RU_Horse` | Actor, not replicated | A horse on its lane, in its player's ball colour with its lane number. Eases to `Steps` in a gallop, rears and slides back on a stumble, blinks until it can stumble again |
| `BP_RU_Alley` | Actor placed 12 times in the map | `AlleyIndex`; the cup triggers, the lamps (from `LitHole`), shutter (`bClosed`) and the "CLOSED" board; scenery the same on every machine |
| `BP_RU_Timer` | `BP_MGModule_Timer` | At zero, calls `CloseAlleys`; finishes when no player's ball is still rolling and every held result is settled, or after `LateGrace` |
| `DA_MG_RollUp` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (first needed here; specified in full below).
- **Fun log** (built by Lightning Rod). Events: `score`, `lead`, `shot` (value = hole value, 0 for a splash or too soft), `bonus`, `pass` (value = the victim's index), `reject` (value = the check that failed), `idle`.
- **World pop** (`UI/Widgets/WBP_WorldPop`), for "+5" over a cup.

### The owner-judged result (shared piece)

Goes on `BP_Minigame_PC` and `BP_Minigame_GM`, so every later game that judges on the owner (Leaf It Late, Drum Roll) uses the same path. Update [minigame-framework.md](../minigame-framework.md) when it is built.

- **On the owning machine:** `BP_Minigame_PC.ReportResult(Seq, Kind, Value, Data, At)`, **Run on Server, reliable**:
  - `Seq` (integer): counts up from 1 per controller. The owner keeps `NextResultSeq`.
  - `Kind` (name): what is being reported (`lip`, `hole` here).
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
- **`JudgeResult` checks** (each refusal has a code for the log):
  1. `lip`: speed no more than `RollMax` + `KickSpeed` + 5%; at least `MinShotSeconds` (3.0) since this player's last `lip`; the player is in play.
  2. `hole`: follows a `lip` from this player within 0.3 to 6 s (`At` minus the lip's `At`); `HoleIndex` 0 to 5.
  3. `hole`: the lip speed could reach it. The flat range of the lip velocity, v² sin(2 x `LipAngle`) / 980, must be at least the hole's distance past the lip minus 250 (a slow shot can't reach a far cup; a fast one can roll back into a near one, so there is no upper bound).
- **On an accepted `lip`** the host works out the bonus and keeps it for this shot: which hole was lit at `At`, and whether this horse was alone in front then. It writes `bShotBonus` on the player state.
- **An accepted `hole`** waits `ResultHold` (0.25 s). `SettleResults` then takes the waiting results in order of `At`: it moves the horse, adds the bonus if the hole is the one that was lit at the lip, finds the front-most rival it passed and knocks that horse back if it can stumble, then sets `ShotHole` on the player state. Two results at the same moment go by lot.

## Networking

- **Owner-judged.** Each shot is simulated by physics on its owner's machine only. Nothing about it is replicated while it rolls; the host scores the results it is sent, after the checks above. This is the old Bowling trust pattern, and the host trusts the physics.
- **The pawn never moves during play**, so there are no movement corrections from this game's own systems.
- **Everything shared is host data read on every machine:**
  - the light: `LitHole` and `LitUntil` on the game state, timed from the server clock;
  - the horses: `Steps` and `StumbleSafeUntil` on each player state. Every machine draws them on its own track.
- **The bonus on your own alley** shows at the lip from your machine's own copy of the light and the horses. The host's answer replaces it if they differ, which can happen when two shots cross.
- **How others see your shots:** the `lip` report sets `ShotId`, `ShotLipVel` and `ShotLipAt` on your player state. Every other machine spawns a `BP_RU_Ghost` at your alley's lip and flies the parabola from `ShotLipAt` against `GetServerWorldTimeSeconds`. When `ShotHole` arrives, the ghost eases into that cup (or splashes). The ghost only shows the shot from the lip on; the approach isn't shown. Ghosts never collide and never score.
- **A player leaving:** their alley's shutter comes down and their ghost is removed; their horse leaves the track and they are unranked as usual.
- **Late reports:** a ball that was already rolling at 60 s still counts. `BP_RU_Timer` waits for it, up to `LateGrace`.

## UI

**Definition:**

- `DisplayName` ROLL UP, ROLL UP.
- `Tagline` "Win the derby".
- `WinRule` "Furthest horse wins".
- `HowToPlay`, three lines: "Each hole moves your horse that many steps." / "Pass a rival and they fall back 2." / "Lit hole: 2 extra steps, unless you're first."
- `Controls`: Move "Roll", Boost "Kick".
- `AccentColour` seaside teal (0.1, 0.65, 0.7).
- `Icon`: a galloping horse over a ringed cup.

**Briefing:** the shared screen, with move and boost rows (Roll, Kick). Jump is off.

**HUD:** the shared HUD frame (`bUseHudFrame`, filled in `FeedHud`). No HUD widget of this game's own.

- **Speed:** `SetMeter`, a plain bar of the shot's current speed. No hole numbers, bands or markers on it, and nothing that shows what a kick would do: players learn that by watching the ball.
- **The kick:** the boost ring under its KICK label (`SetBoost`), full while unused and empty after.
- **The gap to the next horse:** `SetStatus`, "3 BEHIND BLUE", "LEVEL WITH BLUE", or "FIRST BY 2" in gold.
- **Scores:** the frame's own list, in steps, with places.

**In the world:**

- **Hole numbers** are printed on the board itself in big white figures with dark purple outlines (1, 2, 3, 5), so they read in the intro.
- **The lamp ring** round the lit cup in every alley: a gold bulb ring that chases round. Shape plus colour. On your own alley it turns dim and still while you are alone in front, and while your ball is in the air it stays on the cup that was lit when you left the ramp.
- **The derby track:** each horse in its ball's colour with a big lane number, the same number that is on the player's arch. Your own horse has a white outline and a small arrow over it.
- **Your alley:** an arch over the start with your ball colour and name on it, and a white ring on the floor under your shot (the "your ball" marker; the camera is fixed). Ghosts are drawn at 70% opacity with no ring.
- **Numbers:** a white "+3" rises from a cup when a shot settles in it, on every alley (from `ShotHole`); gold "+5" or "+7" with the bonus.

**Your own news:**

- "SPLASH!" (blue), "TOO SOFT" (Slate).
- "PASSED BLUE!" (gold, `PushAlert`) when your shot makes a horse stumble.
- "RED PASSED YOU!" (Slate, `PushAlert`) with "BACK 2!" (red) when yours stumbles.

The frame's own "+N" follows your pawn, which is hidden behind the start. Check where it lands, and turn it off or move it to the shot if it looks lost.

**Shouts** (global moments only): "FINAL STRETCH!" at 45 s, "LAST BALLS!" at 60 s.

**Camera:** `BP_RU_PC.ChooseView` during play (`SetViewMode` 10): behind and above the start of your alley, at (x -450, z 380 above the floor) looking at the board's middle (x 2200), with the derby track in the upper part of the view. `CamGoal` follows the shot's X, clamped from -450 to 700, so the camera dollies a little as you roll. The intro and the winner camera are the shared ones; the intro needs a custom `ChooseView` too, because the shared orbit is framed for a round arena (the Pins vs Balls lesson): a sweep along the row from one end to your alley.

**Results:** "`N` steps".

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
| `SM_Pier_Track` | Derby track 26 m along Y with 12 stepped lanes, 6 m from the lowest to the highest, a mark every 5 steps, a start gate and a winning post. Origin at the start line, bottom of the front lane | `Turf` (`MI_Kit_PierTurf`), `Lane` (`MI_Kit_Cream`), `Trim` (`MI_Kit_CandyRed`), `Bulb` | None |
| `SM_Pier_Horse` | Painted wooden pier horse in a gallop with a small ball rider, 1 m long, 0.9 m tall, facing +Y. Origin at its feet | `Horse` and `Ball` (tinted to the player's colour), `Mane` (`MI_Kit_MilkWhite`) | None |
| `SM_Pier_LaneNumber_1` to `_12` | Flat numbers 0.4 m tall for the horse's saddlecloth and the player's arch. Origin at the centre | `Numeral` (`MI_Kit_MilkWhite`) | None |
| `SM_Pier_Awning` | Striped awning 6 m wide, 2 m deep, over the backs of the boards, below the derby track (lower than 4.3 m). Origin at the wall edge | `Stripe` (`MI_Kit_CandyRed`), `Canvas` (`MI_Kit_Sail`) | None |
| `SM_Pier_Piling` | Pier leg 0.6 m across, 8 m tall, barnacles at the waterline. Origin at deck height | `Wood` (`MI_Kit_DockWoodDark`) | None |
| `SM_Pier_Rail` | 4 m of seaside railing, white posts. Origin at the foot | `Rail` (`MI_Kit_MilkWhite`) | None (invisible walls block) |
| `SM_Pier_Sign` | Big "ROLL UP" bulb sign 8 m wide over the middle of the row, higher than the top lane of the derby track. Origin at its foot | `Sign` (`MI_Kit_PierCabinet`), `Bulb` | None |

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
| `MI_Kit_PierTurf` | Race green (0.2, 0.5, 0.22) | `Variation` 0.08. Dark enough for every ball colour to show |
| `MI_Kit_PierSea` | Sea green-blue (0.05, 0.35, 0.45) | `Variation` 0.2, `VariationScale` 600, roughness 0.3 |

**Map** (`Tools/rollup_build.py`, safe to rerun): the deck tiles, twelve `BP_RU_Alley` actors (each placing an alley, a board, numerals and lamps) with dividers between, arches (the derby track is spawned by each machine, not placed), the "ROLL UP" sign, awnings, pilings and railings, the sea plane, invisible Pawn-only walls round the deck, twelve spawn markers (one per alley at x -150, 92 above the deck), and a bright seaside sky with the sun behind the players.

Add a `Gallery/Pier` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Pier_Roll` | New, 1 s loop | The shot rolling on felt; pitch from speed |
| `S_Pier_Kick` | New | The kick: a wooden thunk |
| `S_Pier_Cup` | New, one per value (1, 2, 3, 5) | A shot dropping in; the 5 is a bell. Pitch rises with value |
| `S_Pier_Light` | New | A bright bell run when your ball drops in the lit hole with the bonus |
| `S_Pier_Hooves` | New, about 1 s | A short gallop as a horse moves; louder for your own |
| `S_Pier_Stumble` | New | A whinny and a wooden clatter when a horse falls back. It tells you that you were passed, so it must be heard |
| `S_Pier_Waves` | New, 20 s loop | Ambient sea under the pier |
| `S_Music_Pier`, `S_Music_PierIntense` | New, 32 s loops | A cheerful arcade organ; intense from 45 s |
| `S_Splash` | Existing | A shot over the back into the sea |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_pier_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Do you look at the track, and notice being passed? If not, it is solitaire again. The next thing to try is pairs of alleys sharing one board, so shots collide.
2. Does the gap to the next horse change which hole you go for?
3. Is the 5 a real gamble against a safe 2 or 3?
4. Is leading still worth it, or is it better to sit second and take the light?
5. Is it clear why a ball in the lit hole did or didn't get the bonus?
6. Does the race feel open until the last ball? Holding forward with no kick should lose.

**Script:** `Tools/mp_test/rollup_round.py`, host and one client.

1. On the client, fire shots at lip speeds of 650, 820 and 940, the last aimed at a corner. They settle in the 2, the 3 and a 5 (or what the calibration table says), and the horse moves the same steps on both windows. The host saw a ghost for each.
2. Pass the host's horse from level and from behind: it stumbles 2, once, and not again until it has scored.
3. Sink a lit 3 from behind (5 steps) and alone in front (3 steps). Move the light while the ball is in the air: the bonus still counts.
4. Two shots settle within 0.1 s of each other, the client's first: the client's goes first.
5. Send a `hole` of 5 with no `lip` before it. It is refused.
6. A ball rolling at 60 s still counts. Both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Roll Up, Roll Up to the board with Tools/board.py (status Ready to build, priority
Medium, pitch "Win the derby"). In its body link docs/minigames/roll-up-roll-up.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Roll Up, Roll Up grey-box from docs/minigames/roll-up-roll-up.md, following docs/minigames/README.md
(stage 1), docs/minigame-framework.md (Turn-based games and custom pieces) and the Bowling (deleted) section of
docs/implementation.md.
- Create it with Tools/new_minigame.py ("RollUp", "ROLL UP, ROLL UP", modules ["Score", "Timer"]), then replace
  the Timer with a child BP_RU_Timer that waits for balls still rolling.
- Build twelve alleys from engine cubes and wedges at the sizes in the Arena section (cups as cylinders cut
  into a tilted slab, or a slab with cylinder holes made of boxes), with dividers, invisible walls and one
  spawn marker per alley, from a rerunnable Tools/rollup_build.py.
- Write the local shot (BP_RU_Shot, not replicated), BP_RU_PC's speed model, kick, lip and settle, ghosts,
  the derby track and horses (cube placeholders), and every rule with the Tune variables as defaults.
- Build the shared owner-judged result (ReportResult on BP_Minigame_PC, JudgeResult on BP_Minigame_GM, the
  generic checks) exactly as the spec describes, and the game's own sanity checks. Check the RPC with
  BlueprintToolset.GetEventReplication. Skip PosHistory: no game needs it yet.
- Write Tools/rollup_calibrate.py and move the cups until the calibration table holds.
- Use the shared HUD frame (bUseHudFrame, FeedHud): plain speed bar and the gap to the next horse. Fill
  DA_MG_RollUp and leave it disabled until Richard has played it.
Then play one full round with a host and one client and check every rule once.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't start
art or custom UI.
```

**Stage 2: network**

```
Network-test Roll Up, Roll Up (docs/minigames/roll-up-roll-up.md, Networking and What to check sections). Write
Tools/mp_test/rollup_round.py as the spec describes and run it with a host and one client,
including the forged report and the two close results. Check every horse, ghost and stumble from the client side
as well as the host. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md (the owner-judged result is a shared piece: document how to use it there and mark
it built in docs/minigames/README.md).
```

**Stage 3: UI**

```
Build the Roll Up, Roll Up UI from the UI section of docs/minigames/roll-up-roll-up.md and the UI style in
docs/unreal/conventions-and-resources.md, on the shared HUD frame: the plain speed bar (no hole marks, no kick
preview), the kick ring, the gap to the next horse, the numbers over the cups, the your-ball ring, the lamp's
dim state, the outline on your own horse and the alerts, and the row-sweep intro camera.
Check it by screenshot on host and client.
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
them: the roll loop pitched by speed, the kick, a cup sound per value, the light's bells, hooves, the
stumble, waves, and the intense music from 45 s. Tell me which ones I need to listen to.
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
- [ ] Created with `new_minigame`; definition registered; Richard enables it after playing
- [ ] Grey-box playable; owner-judged result built; cups calibrated
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round; forged report refused; horses and ghosts match
- [ ] HUD frame filled; track, horses, numbers, ring and alerts built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces and recalibrated
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: the ball in your alley is a local shot, not your pawn, and the kick is once per shot. The ideas doc said "boost up the ramp"; a boost on a predicted pawn every 6 s for 12 players is the rubber-band case, and a local shot needs no networking.
- Do players look at the track while they aim? If not, try it lower or bigger before adding a rule.
- Is a speed bar needed at all, or is watching the ball enough?
- Is 2 extra steps for the lit hole enough to matter?
- Is the ghost from the lip on enough, or do players want to see neighbours' approaches too (a second `roll` report at the kick)?

## Playtest notes

None yet.
