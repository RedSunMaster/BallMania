# Ball in Play

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#24-ball-in-play); build with the [playbook](README.md). **The one L-cost game on the slate: stage 1 is a lag test on a cheap grey-box first, with a stop rule, before any rules beyond the basics and before any table art.**

## At a glance

| | |
|---|---|
| Pitch | You are the pinball: bounce off bumpers to feed the jackpot, then be the one who sinks it |
| Three words | Be the pinball |
| Format | Free-for-all, score on a timer, nobody goes out (a drain costs time and a point) |
| Length | 90 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | L. Many host launches per ball per minute (the rubber-band case), the pull piece, and a large art kit |
| Modules | Score (`Unit` "points"), Timer (`Duration` 90) |
| Folder | `Content/BallMania/Minigames/BallInPlay` |
| Theme | Inside a giant pinball table: a glowing playfield under glass, chrome rails, pop bumpers, a backglass with the jackpot |

## Rules

1. Balls start in a row across the top of the table (12 `BP_MinigameSpawn` markers).
2. **The table pulls.** Every ball is pulled down-table (toward the flippers and the drain) by `TablePull` (0.4 of full input), added as owner input. Pressing straight up-table nets 0.6; letting go drifts you down at about 280.
3. **Pop bumpers:** touching one knocks you away and scores `BumperPay` (1). The same ball can't score the same bumper again for `BumperRepeat` (0.5 s).
4. **Targets:** five drop targets in a row. Rolling through a standing one drops it and scores `TargetPay` (1). When all five are down (by anyone), the **saucer** opens for `SaucerOpen` (8 s) and the targets reset when it closes.
5. **The jackpot pot** starts at `PotStart` (5). Every bumper or target point anyone scores adds 1 to it. A drain adds the drainer's `DrainLoss` (1) to it.
6. **The saucer:** the first ball into the open saucer (within `SaucerRadius` 70 of its centre) takes the whole pot. It is held for `SaucerHold` (1 s), then kicked out down-table. The pot goes back to `PotStart`.
7. **Flippers** at the bottom fire every `FlipPeriod` (1.6 s), and launch every ball on them up-table.
   - A **floor button** beside each flipper fires that flipper at once when any ball rolls onto it (then `FlipCooldown`, 1.2 s, before it can fire again). Fire it early, and a rival rolling down onto it finds it spent.
8. **The drain** is the gap between the flippers. A drained ball loses `DrainLoss` (1, not below 0) to the pot, waits `DrainSeconds` (1.5 s), and is fired back up the **plunger lane** on the right.
9. **Slingshots** above each flipper kick balls back across the table. They pay nothing.
10. **The end:** from `MultiAt` (75 s) the pot pays double ("JACKPOT x2!") and the saucer stays open until it is taken. At 90 s results by score.

## Round timeline

| Time | What happens |
|---|---|
| Intro | A sweep from the backglass (showing the pot) down the table to the flippers |
| 0 to 10 s | Balls fall from the top through the bumpers: lots of points, the pot climbs fast |
| 10 to 30 s | The first targets fall; the first saucer opening; a race up the table |
| 30 to 75 s | Three or four more pots. Drains and plunger returns; button tricks at the flippers |
| 75 s | Shout "JACKPOT x2!"; the music switches to its intense version |
| 75 to 90 s | One last pot worth double: everyone goes for the targets and the saucer |
| 90 s | Results by score |

## Tuning

All on `BP_MG_BallInPlay_GM`, category `Tune`, except `TablePull`, which is on `BP_Pin_GS` (every machine reads it for the pull). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `TablePull` (GS) | 0.4 | More drains, more flipper play | More free roaming up top |
| `BumperPay`, `TargetPay` | 1, 1 | | |
| `BumperRepeat` | 0.5 s | Stop farming one bumper | |
| `PotStart` | 5 | Make the first pot worth chasing | |
| `SaucerOpen`, `SaucerRadius`, `SaucerHold` | 8 s, 70, 1 s | Make the pot easier to take | Make it a real race |
| `FlipPeriod`, `FlipCooldown` | 1.6 s, 1.2 s | Fewer saves | More saves |
| `FlipUp`, `FlipLift` | 1700, 250 | Throw balls higher up the table | |
| `BumperKnock`, `BumperLift` | 900, 300 (on each `BP_Race_Hazard`) | Livelier bumpers (more launches, more lag risk) | Calmer |
| `DrainLoss`, `DrainSeconds` | 1, 1.5 s | Punish drains | |
| `MultiAt` | 75 s | | |
| `LaunchBudget` (stop rule) | 20 launches per ball per minute | | Cut launches if the lag test fails |

## Player counts

| Players | Pop bumpers | Saucers | Notes |
|---|---|---|---|
| 2 | 3 | 1 | A race for the pot; buttons used against the other player. No AI |
| 3 to 4 | 3 | 1 | |
| 5 to 8 | 3 | 1 | The bumper area gets crowded: bumps between balls add to the chaos |
| 9 to 12 | 5 (`BP_ArenaExtension`, `MinPlayers` 9 opens two more) | 1, plus a second target bank and saucer on the right | Two pots at once would split the big moment; check by playing whether one pot is enough |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_Pin_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Climbing against the pull nets 420 |
| `JumpZ` | 0 (keep 700) | Hops over a target or a rival |
| `bCanBoost` | on, "BOOST" | The only way to beat the pull for a moment; aimed from the stick, never from the pull |
| `BoostPower` | 2.5 | A little gentler than default on a busy table |
| `bUsePull` | on | The table's pull |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.8. Ball-on-ball bumps on top of bumper knocks are a lot of launches.

## Arena

Units are cm. The playfield is flat at `FloorZ` 2000. +Y is up-table, away from the flippers. `ArenaCentre` is the middle of the playfield (0, 2600). `ViewScale` 1.4.

```
          top view (not to scale)                       y
   +---------------------------------------------+    5200
   |   spawn row        (S) saucer        |plunger|
   |        (P)      (P)                  | lane  |
   |              (P)                     |       |
   |  T T T T T  targets                  |       |
   |                                      |       |
   |  /sling                    sling\    |       |
   |  btn \__flipper   drain   flipper__/ btn     |
   +-------------------[ gap ]-------------^pad---+    0
        x -1500                 x 0        x 1500
```

- **Playfield:** 3000 wide (x -1500 to 1500) by 5200 long, flat. Rails round it 80 high (solid, low enough to see over) with invisible Pawn-only walls above them to 800.
- **Bottom funnel:** the bottom rails angle in from the side walls at (+/-1500, 900) down to the drain gap at (+/-250, 300), about 26 degrees off horizontal. The flipper zones lie along them; a ball pulled down rolls along the rail toward the gap.
- **Drain:** a gap 500 wide (x -250 to 250) below y 300, over a fall zone 600 below. `PlayerFell` there is the drain, not an elimination.
- **Flippers:** along the funnel, left from (-1100, 710) to (-250, 300) and right from (250, 300) to (1100, 710). Each is a visual bat that swings, over an **overlap-only** zone 850 long and 250 wide. Nothing about a flipper blocks a ball; the funnel rail under it is the static surface.
- **Buttons:** a floor pad 200 across on each inlane, at (-1300, 1050) and (1300, 1050), just above its flipper.
- **Slingshots:** two `SM_Bumper_Bar` bars (4 m long as built; scale X 0.5 for 2 m) at (-800, 1300) and (800, 1300), angled along the inlanes, on `BP_Race_Hazard` with `KnockSpeed` 700, `KnockLift` 150.
- **Pop bumpers:** three `SM_Bumper` (1.9 m across) on `BP_Race_Hazard` with `bBumper` on, at (-500, 3800), (500, 3800), (0, 4400). Large: two more at (-1000, 4300), (1000, 4300), tagged `Extension`.
- **Targets:** five posts 40 x 40 x 120 in a row at y 2600, x -1300 to -500 (200 apart). Overlap only: a ball within 60 drops one (it sinks into the floor, visual only).
- **Saucer:** at (0, 4900), a shallow cup of radius 90 drawn on the floor (no dip: it is flat collision with a lit ring). Closed, it is dark; open, it glows and pulses.
- **Plunger lane:** outside the playfield, x 1500 to 1700, from y 200 to 4700. The table's right rail is its inner wall, with a gap at the top. A `BP_LaunchPad` at its foot launches up the lane (`LaunchVelocity` about (0, 2200, 150), `bOverrideXY` on), and a curved rail at the top turns the ball into the table.
- **Spawn markers:** 12 in a row across the top at y 5000, 92 above the floor, avoiding the saucer.
- **The cabinet:** walls of the cabinet rise outside the rails (scenery); the backglass stands at the top end, 3000 wide and 2000 tall, behind the spawn row. The glass over the table is left out: the camera must see in.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_BallInPlay_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `FlipTick` (0.05 s: auto fire, buttons, cooldowns), `FireFlipper(Side)`, `TableTick` (0.05 s: bumper scoring, targets, saucer), `OnBumperTouched`, `PlayerFell` override (drain), `Plunge(Ball)`, `PayPot`, `LaunchLog`; game-state class `BP_Pin_GS`, controller `BP_Pin_PC` |
| `BP_Pin_GS` | `BP_Minigame_GS` | `TablePull`; overrides `GetPull` (returns (0, -`TablePull`, 0), the same for every ball everywhere on the table except the plunger lane, where it is 0). Replicated: `Pot`, `bSaucerOpen`, `SaucerUntil`, `TargetsDown` (5 bits), `FlipAt` (array: last fire time per flipper), `bMulti`. `bHideCount` on |
| `BP_Pin_PC` | `BP_Minigame_PC` | Movement defaults; `bUsePull` on; table camera (`ChooseView`); creates `WBP_Pin_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_Pin_Flipper` | Actor, placed twice, not replicated | Swings its bat mesh whenever `FlipAt` changes (every machine, from the game state). The overlap zone is a box the host reads; no collision |
| `BP_Pin_Target` | Actor, placed 5 times | `TargetIndex`; drops or stands from `TargetsDown` on every machine |
| `BP_Pin_Saucer` | Actor, placed once | Glows from `bSaucerOpen`; the host checks it |
| `WBP_Pin_HUD` | UserWidget | See UI |
| `DA_MG_BallInPlay` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

Grey-box stage only: the flippers are `BP_LaunchPad` copies (see the stage 1 prompt) and the bumpers are `BP_Race_Hazard` with `SM_Bumper`. `BP_Pin_Flipper` replaces the pads only after the lag test passes.

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Pull as owner input** (built by Meltdown; see [meltdown.md](meltdown.md)). This game overrides `GetPull` on its game state; the boost aims from `StickInput`, never from the pull.
- **Fun log.** Events: `score`, `lead`, `launch` (value = the source: 0 bumper, 1 flipper, 2 sling, 3 plunger, 4 saucer kick, 5 ball bump), `drain`, `target`, `pot` (value = points), `button`, `idle`. `launch` is what the lag test counts.
- **Per-player pop**, for "+1", "JACKPOT +23!" and "DRAINED".

## Networking

- **The host decides everything:** bumper touches and targets by distance on `TableTick` (0.05 s), the saucer by distance, flipper zones by overlap on the host, drains by the fall zone. Nothing is judged on a client.
- **Every launch goes through the shared launch path** (`LaunchCharacter` on the host, `OnLaunched` sets `TrustUntil` 0.7 s), so the server takes the client's position for the next 0.7 s. **Check this for each source in stage 1**: `BP_Race_Hazard`'s knock, `BP_LaunchPad`, the flipper launch, the saucer kick and the ball-on-ball bounce. Any that launches another way (setting velocity) must set `TrustUntil` itself.
- **No collision moves.** Flippers are overlap zones that launch, with a visual bat on top. Targets drop visually; their overlap is all there is. The saucer is flat floor. The pull is owner input.
- **The known risk.** A ball on a busy table may be launched every 2 or 3 s, so for most of the round it is inside a trust window. That is the rubber-band case the ideas doc warns of: trust windows hide corrections, but a launch decided on the host still reaches the client half a round trip late, and at 150 ms the client sees itself roll on into a bumper and then jump back out. The lag test measures this before anything else is built.
- **Flipper fires** are host events replicated as `FlipAt` times; every machine swings the bat from them. A client sees its own flipper launch about one round trip after the bat swings on its screen at 150 ms. Watch for it in the lag test.
- **Corrections test:** see the stop rule in Fun test.

## UI

**Definition:**

- `DisplayName` BALL IN PLAY.
- `Tagline` "Be the pinball".
- `HowToPlay` "Bumpers pay; sink the pot!" (26 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` arcade magenta (0.85, 0.1, 0.7).
- `Icon`: a ball between two flippers with a star over it.

**How-to card:** the shared card, with jump and boost rows.

**HUD (`WBP_Pin_HUD`, over the shared HUD):**

- **Pot counter**, top centre under the clock: the pot in big white figures on a magenta `WBP_Pill` with a star glyph (`T_UI_StarGlyph`, drawn by `Tools/action_icons.py` like `T_UI_TickGlyph`). It pops 6% each time it rises; "x2" badge from 75 s.
- **Saucer chip** under it: five small `WBP_Badge`s for the targets (filled when down); when all are down they merge into "SAUCER OPEN!" with a draining bar for `SaucerOpen`.
- **Drain strip:** when you drain, "DRAINED -1" on a Slate `WBP_Pill` with a bar for the 1.5 s wait.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Backglass:** the pot number as a world-space widget on the backglass, readable from the intro and from the top of the table.
- **Saucer:** dark when closed; open, a gold ring pulses and an arrow on the floor points at it from the targets.
- **Target lights:** a lit insert in the floor in front of each standing target; it goes dark when the target drops.
- **Flipper warning:** each flipper's insert lights for 0.2 s before it auto-fires, so its rhythm can be read.
- **Buttons** glow on the floor with a flipper icon.
- **Your ball:** a white ring under your ball and a small arrow over it (the table camera is high and far).
- **Numbers:** a white "+1" rises over a ball scoring a bumper or target; gold "+23" for the pot.

**Per-player pops:**

- "+1" (white) for bumpers and targets (merged: "+3" if three land within 0.5 s, so the stack doesn't fill).
- "JACKPOT +23!" (gold) for the taker.
- "DRAINED" (Slate).

**Shouts** (global moments only): "SAUCER OPEN!" when it opens, "JACKPOT!" with the taker's name when taken (held 1 s if it would land in the same frame as "SAUCER OPEN!"), "JACKPOT x2!" at 75 s.

**Camera:** `BP_Pin_PC.ChooseView` (`SetViewMode` 12): follows the ball with a **fixed yaw facing up-table**, 900 back and 800 up (about 40 degrees down), so up-table is always up the screen and the pull is always toward the bottom. Eased at 6 a second, faster than default so bumper knocks don't leave the ball off screen. The intro is a custom `ChooseView` too: down the table from the backglass.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/pinball.py`; import with `Tools/ballinplay_import.py`; map with `Tools/ballinplay_build.py`. Nothing here is made until the stop rule and the fun gate have passed.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Pinball_Field` | Playfield 30 x 52 m in 4 m tiles (`SM_Pinball_FieldTile`, 4 x 4 m, 0.2 m thick), artwork as coloured facets. Origin at the centre of the top | `Field` (`MI_Kit_PinballField`), `Art` (`MI_Kit_PinballArt`) | One flat box per tile |
| `SM_Pinball_Insert` | Floor light insert: arrow, circle and star shapes, 0.6 m, 1 cm proud. Origin at the centre | `Insert` (`MI_Kit_PinballInsert`, emissive; lit by a dynamic instance) | None |
| `SM_Pinball_Rail` | Chrome rail 4 m long, 0.8 m high, round top. Origin at the foot, centre | `Chrome` (`MI_Kit_Silver`) | One box |
| `SM_Pinball_RailCurve` | 90-degree rail, radius 4 m, for the plunger lane's top. Origin at the curve centre | `Chrome` | 6 box hulls |
| `SM_Pinball_Flipper` | Flipper bat 8.5 m long, 1.2 m wide at the pivot, tapering, 0.6 m tall, red rubber band. Origin at the pivot | `Bat` (`MI_Kit_MilkWhite`), `Rubber` (`MI_Kit_PinballRubber`) | None (visual only) |
| `SM_Pinball_Sling` | Slingshot: a triangle of posts with a rubber band, 2 m long side. Origin at the foot, centre | `Post` (`MI_Kit_Silver`), `Rubber`, `Plastic` (`MI_Kit_PinballPlastic`) | None (the `BP_Race_Hazard` bar's own collision stays; the mesh is laid over it) |
| `SM_Pinball_Pop` | Pop bumper 1.9 m across (the same footprint as `SM_Bumper`, so it swaps in): a skirt, a lit body, a cap with a star. Origin at the foot | `Cap` (`MI_Kit_PinballCap`), `Body` (`MI_Kit_Sun`), `Skirt` (`MI_Kit_Silver`) | One cylinder hull |
| `SM_Pinball_Target` | Drop target 0.4 x 0.4 x 1.2 m with a face stripe. Origin at the foot | `Target` (`MI_Kit_PinballTarget`), `Stripe` (`MI_Kit_MilkWhite`) | None |
| `SM_Pinball_Saucer` | Saucer ring 1.8 m across with a lit rim, flat inside. Origin at the centre of the top | `Rim` (`MI_Kit_Silver`), `Glow` (`MI_Kit_Gold`) | None |
| `SM_Pinball_Button` | Floor button 2 m across, 0.05 m proud, flipper icon. Origin at the centre | `Button` (`MI_Kit_PinballInsert`), `Icon` (`MI_Kit_MilkWhite`) | None |
| `SM_Pinball_Plunger` | Plunger rod and spring at the lane's foot, 3 m. Origin at its tip | `Chrome`, `Spring` (`MI_Kit_Iron`) | None |
| `SM_Pinball_Cabinet` | Cabinet side wall 54 m long, 8 m tall, with art panels; one each side. Origin at the foot, inner face | `Cabinet` (`MI_Kit_PinballCabinet`), `Art`, `Chrome` | None |
| `SM_Pinball_Backglass` | Backglass box 30 x 2 x 20 m with a lit art panel and a blank score window. Origin at the foot, centre | `Cabinet`, `Glass` (`MI_Kit_PinballInsert`), `Chrome` | None |

Reused: `SM_Bumper` and `SM_Bumper_Bar` on `BP_Race_Hazard` in the grey-box (and `SM_Bumper` stays if `SM_Pinball_Pop` doesn't read better), `SM_Bounce_Jelly` on `BP_LaunchPad` for the plunger in the grey-box, `MI_Kit_Silver`, `MI_Kit_Sun`, `MI_Kit_Gold`, `MI_Kit_Iron`, `MI_Kit_MilkWhite`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_PinballField` | Pale lilac (0.78, 0.74, 0.92) | `Variation` 0.05. Safe floor: pale and matte under bright inserts |
| `MI_Kit_PinballArt` | Soft blue (0.45, 0.55, 0.9) | Artwork facets |
| `MI_Kit_PinballInsert` | White | Emissive 2; dynamic instances set the colour |
| `MI_Kit_PinballRubber` | Red (0.85, 0.1, 0.1) | Roughness 0.8 |
| `MI_Kit_PinballPlastic` | Translucent-looking cyan (0.3, 0.85, 0.95) | Emissive 0.6 |
| `MI_Kit_PinballCap` | Magenta (0.85, 0.1, 0.7) | Emissive 0.5 |
| `MI_Kit_PinballTarget` | Orange (1.0, 0.45, 0.05) | Will move: warm edge |
| `MI_Kit_PinballCabinet` | Deep purple (0.15, 0.05, 0.3) | Emissive 0.3 so the inner faces don't go dark |

**Map** (`Tools/ballinplay_build.py`, safe to rerun): playfield tiles, rails and funnel, the drain fall zone, flippers, buttons, slings, bumpers (three, plus two tagged `Extension` with a `BP_ArenaExtension` at `MinPlayers` 9), targets, saucer, plunger lane, cabinet and backglass, inserts, invisible walls, 12 spawn markers, and dim room lighting with the table lit from above.

Add a `Gallery/Pinball` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Pin_Pop` | New | Pop bumper: a sharp electric thwack, pitch per bumper |
| `S_Pin_Target` | New | A target dropping: a clack |
| `S_Pin_Flip` | New | A flipper firing: a solenoid clunk. Its auto rhythm is the warning for drains; it must be heard |
| `S_Pin_SaucerOpen` | New | A rising chime when the saucer opens. A warning everyone must hear |
| `S_Pin_Jackpot` | New | Bells and a fanfare |
| `S_Pin_Drain` | New | A falling tone |
| `S_Pin_Plunger` | New | A spring launch |
| `S_Music_Pinball`, `S_Music_PinballIntense` | New, 32 s loops | Arcade synth; intense from 75 s |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_pinball_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

Stage 1 has two gates, in order. **Do the lag test first.** Nothing else is built until it passes.

**Gate A: the lag test, with its stop rule.**

Build only the table outline, the pull, three bumpers, two flippers (launch pads switched on for 0.15 s per fire), the drain, the plunger lane and spawn markers. Then, with 3 windows (host and two clients), lag 150 ms, the clients as WANDER test players for 3 minutes, then each client steered into the bumpers by script key presses for 2 minutes:

| Measure | Pass | Fail |
|---|---|---|
| Launches per ball per minute (`launch` in the fun log) | Recorded; under `LaunchBudget` (20) | Over 30: the table is too busy whatever the corrections show |
| `Server: Error for` lines on client pawns per 20 launches | 1 or fewer, none over 50 units | More |
| What a client sees (screenshots with `shot` every 0.1 s around each bumper hit, shown to Richard) | No visible snap back | A snap in more than one hit in ten |
| Corrections at 0 ms (baseline) | 0 | Any: a launch source bypasses `TrustUntil`; fix that first |

**Stop rule:** if gate A fails, do **one** mitigation pass:

1. confirm every launch source goes through `OnLaunched` (fix any that don't);
2. lengthen the trust after a launch to 1.0 s for this game only;
3. halve the launches: `FlipPeriod` 2.5 s, bumpers to `BumperKnock` 600 with no lift.

Run gate A again. **If it still fails, stop.** Record the numbers in Playtest notes, set the ticket to Blocked with the numbers, and don't build the rules, the UI or any art. The game waits for a C++ movement component with saved launch moves (see [networking.md](../unreal/networking.md#movement-and-bouncing)) or is dropped. Don't push past it.

**Gate B: the fun gate** (only after gate A passes): build the targets, saucer, pot, buttons, slings and scoring, then run the playbook's fun gate.

**What has to be true:**

1. Being the pinball is fun on its own: players enjoy the bumpers and flippers even before the pot.
2. The pot makes big moments: a race to the saucer most players join.
3. Buttons get used against rivals.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Pots taken per round | 3 to 6 | Under 2: targets too hard; over 8: too easy |
| Share of pots taken by the player who dropped the last target | Under 60% | Over 80%: the saucer isn't a race |
| Drains per player per round | 1 to 4 | Over 6: lower `TablePull` |
| Buttons pressed while a rival was within 400 of that flipper | Some every round | None: the rule isn't readable |
| Seconds with no score and no control (falling, draining, plunged) | Under 3 at a time | Over 5 |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |

**Lazy tests:**

- STAND STILL: drifts down, drains again and again, loses points to the pot. Last.
- Hold up-table the whole round: sits near the top, scores the odd bumper. Must lose to a player playing the targets and saucer.
- Hold boost: wasted boosts; must lose.
- Park by the saucer: scores nothing until it opens and then only the pot. Check it can't win (the pull drags it down, so it must keep working, which is fair).

**Kill criteria:** gate A's stop rule; and after two rounds of tuning (`TablePull` 0.3 to 0.5, `FlipPeriod`, `SaucerOpen`), either the player who drops the last target nearly always takes the pot, or players say they had no control (bounced about with no choices). Then rework (fewer bumpers, a slower pull) or drop the game.

**Script scenario:** `Tools/mp_test/pinball_lag.py` (gate A), modelled on `pvb_lag.py`, and `Tools/mp_test/pinball_round.py` (gate B), with 3 windows.

1. Gate A: as above; prints launches per ball per minute and corrections per 20 launches, per client, at 0 and 150 ms.
2. Gate B: drive a client through all five targets, then into the saucer. Check:
   - the targets drop on every machine;
   - the saucer opens on every machine;
   - the client takes the pot on every machine;
   - the pot resets.
3. Put the second client on a flipper and press the button with the first: the flipper fires on every machine, and the second client is launched only if it was in the zone on the host.
4. Drain a client: it loses 1, the pot gains 1, and it comes back up the plunger lane.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Ball in Play to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Be the pinball"). In its body link docs/minigames/ball-in-play.md and say that stage 1 starts with a lag
test that can stop the game. Don't change any other card.
```

**Stage 1: lag test, then grey-box and the fun gate**

```
Build the Ball in Play grey-box from docs/minigames/ball-in-play.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. It needs the pull as owner input (docs/minigames/meltdown.md); build
it first if it isn't built, exactly as that spec describes.
Part 1, the lag test (gate A), before anything else:
- Create it with Tools/new_minigame.py ("BallInPlay", "BALL IN PLAY", modules ["Score", "Timer"]), Timer 90.
- From a rerunnable Tools/ballinplay_build.py, build only the playfield from engine cubes, rails, the funnel
  and drain fall zone, three BP_Race_Hazard bumpers with SM_Bumper (bBumper on), two flipper zones made of
  BP_LaunchPad copies that the game mode switches on for 0.15 s per fire on FlipPeriod, the plunger lane with
  a BP_LaunchPad, invisible walls and 12 spawn markers. Override GetPull on BP_Pin_GS.
- Check every launch source goes through BP_Character.OnLaunched (TrustUntil); log each launch to the fun log.
- Write Tools/mp_test/pinball_lag.py and run gate A exactly as the spec's Fun test describes, at 0 and 150 ms.
- If it fails, do the one mitigation pass the stop rule lists and run it again. If it still fails, STOP:
  record the numbers in the spec's Playtest notes, set the ticket to Blocked, and do nothing more.
Part 2, only if gate A passed: build the targets, saucer, pot, buttons, slings, drain loss and scoring with
the Tune variables as defaults, use the shared HUD plus a plain text pot, fill DA_MG_BallInPlay and enable it,
then run the fun gate (lazy tests and five rounds with 3 windows) and report the fun_report numbers against the
spec's Fun test table. Save as you go. Restart the editor before trusting a play test after editing graphs by
script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Ball in Play (docs/minigames/ball-in-play.md, Networking and Fun test sections). Write
Tools/mp_test/pinball_round.py as the spec describes and run it, with pinball_lag.py again, with 3 windows at
0 and 150 ms of lag, now with BP_Pin_Flipper replacing the launch-pad flippers. Check every bumper point,
target, pot, button and drain from the client side as well as the host. Fix what fails, then record results
and lessons in the spec and in docs/minigame-framework.md (this is the busiest launch game: write down what
the trust window did and didn't hide).
```

**Stage 3: UI**

```
Design the Ball in Play HUD from the UI section of docs/minigames/ball-in-play.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the pot counter,
the target and saucer chip and the drain strip, shown over a screenshot of the grey-box from the table camera
at 8 balls, and stop for me to pick.
After I pick: build WBP_Pin_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_StarGlyph with Tools/action_icons.py, and build the backglass pot, floor inserts, your-ball ring, numbers
and pops. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Ball in Play art from the Art section of docs/minigames/ball-in-play.md, following docs/art-kit.md.
It is a large kit: build and review it in three batches (playfield, rails and inserts; flippers, slings, pop
bumper, targets, saucer, button, plunger; cabinet and backglass). Write Tools/blender/assets/pinball.py
(kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX collision as listed), build it with
build_kit.py, import with a new Tools/ballinplay_import.py (Nanite off, materials from manifest.json, create the
listed MI_Kit_Pinball* instances after checking the names are free), and add a Gallery/Pinball group to
KitGallery. Show me captures of each batch in the lit gallery before placing anything.
After I approve, switch Tools/ballinplay_build.py from grey-box to the real pieces, rerun pinball_lag.py (the
pass mark must still hold), and check the intro and table camera with captures.
```

**Stage 5: sound**

```
Make the Ball in Play sounds from the Sound section of docs/minigames/ball-in-play.md with a new
Tools/audio/make_pinball_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: pops, targets, the flipper clunk on every fire, the saucer chime, jackpot, drain, plunger, and the
intense music from 75 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Ball in Play has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Gate A (lag test) passed, numbers recorded below; or stopped and recorded
- [ ] Grey-box playable on launch pads and kit bumpers
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms with the real flippers
- [ ] HUD mock-up picked; HUD, backglass pot, inserts and pops built
- [ ] Art reviewed in the gallery in three batches; map rebuilt on real pieces; lag test rerun
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: flippers fire on their own rhythm as well as from the buttons. With buttons alone, a lone ball near the drain has no way to be saved, and two-player games would drain constantly.
- Changed: a drain costs a point into the pot, so draining has a cost and the pot grows from mistakes as well as bumpers (design rule 5: pay for doing).
- Changed: "the last 15 s pay double" is used here (the pot doubles from 75 s). That spends one of the slate's limited double-points endings (design rule 4); if the slate is over its quarter, end instead on a final saucer that stays open until taken, with no doubling.
- Is one saucer enough at 9 to 12, or does the second bank split the big moment?
- Should balls bump each other at full `BumpScale` on a table this busy? Lower to 0.6 if the lag test passes only narrowly.
- Does the Score module share places on a tie?

## Playtest notes

None yet.
