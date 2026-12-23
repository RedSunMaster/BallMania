# Lightning Rod

> **Current map: the Olympus hills** (`LightningRod`, [Peaks rework](#peaks-rework-22-december-2026-as-built)), **with boost off** (Richard, 22 December 2026). [Clockwork Square](#clockwork-square-22-december-2026-as-built) (`LightningSquare`) is kept but not played; to use it, set `map_path` on `DA_MG_LightningRod`. Boost is `bCanBoost` on `BP_LR_PC`, which both maps share.
>
> Tested by script only, host and one client, no lag: the boost key does nothing on either, the HUD hides BOOST, the summit and west hill are reached by rolling, and the bowl is left in every direction in 0.5 to 6 s. The invisible outer wall is now 30 m high instead of 8 m: a strike on a raised lift used to throw balls over it. Balls thrown at it hard in four directions stayed in.
>
> **The rules changed the same day: read [Payday rules](#payday-rules-22-december-2026-as-built) first.** Pay by the second, losing a third, extra bolts late on and the frozen finale, described further down, are gone.

**Status:** built and enabled. Richard hand-played it with two players on 22 December 2026; the fixes from that playtest (strike timing, at most half the players struck, a visible impact) are tested by script only. After a second playtest the same day the arena was rebuilt as three hills with four pay bands ([Peaks rework](#peaks-rework-22-december-2026-as-built)), also tested by script only. See [Playtest notes](#playtest-notes). The rest of this page began as the 20 December spec; sections marked as built describe what exists. From [minigame-ideas.md](../minigame-ideas.md#1-lightning-rod); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | The higher you are the faster you score, but every bolt hits whoever is highest |
| Three words | Don't be highest |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | S. No new tech; first user of the fun log, per-player pop and zone pay helper |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/LightningRod` |
| Theme | Storm clouds: a domed cloud summit under a black thunderhead, purple sky, gold sparks |

## Rules

1. Balls start spread round the base ring (12 `BP_MinigameSpawn` markers).
2. **Height pays.** Since the peaks rework there are four bands, 1 to 4 points a second, from ball centre 177, 327, 477 and 597 above the floor (`BandZs`, `BandPays`; see [Peaks rework](#peaks-rework-22-december-2026-as-built)). The two-band spec below is what the first build used. Every 1 s the host pays each ball by the height of its centre above the base floor:
   - below `BandMidZ` (200): 0;
   - from `BandMidZ` up: `PayMid` (1);
   - from `BandTopZ` (545) up: `PayTop` (4). That is the gold cap of the dome, from 2.2 m above the dome's base.

   An airborne ball is paid by its height at the tick, so a jump counts.
3. **The storm cycle:**
   - Charge (`ChargeSeconds`, 5 s): the cloud crackles louder. The current rod is always the highest ball and is marked live.
   - Hold: a random 0 to `HoldMax` (1.5) seconds.
   - Strike: a bolt hits the rod(s) at that instant.
   - Rest: `RestSeconds` (2) of quiet, then charge again.
4. **Who is the rod:** the highest ball centre among balls that aren't immune. If two are within 15 cm, the one with the higher score is the rod.
5. **Bolts per strike** = ceil(`PlayersAtStart` / `PlayersPerBolt`), with `PlayersPerBolt` 4: one bolt for 2 to 4 players, two for 5 to 8, three for 9 to 12. With more than one bolt, the top N balls are all rods.
6. **A struck ball:**
   - is launched outward from `ArenaCentre` (`StrikeOut` 1600 horizontal, `StrikeUp` 600 up);
   - loses floor(score x `LossFraction`), with `LossFraction` 0.333;
   - is immune for `ImmuneSeconds` (2): it can't be the rod and shimmers white.

   A ball on 0 points still gets launched.
7. **Sparks:** the lost points scatter as up to `SparkMax` (8) sparks. Each is worth loss / count, rounded down, with the remainder in the first spark.
   - They fly outward and downhill on arcs that land 300 to 900 from the strike.
   - They last `SparkLife` (10 s). Any ball within 80 collects one, including the struck ball.
   - A spark that would land off the arena lands at the base wall instead.
8. **The last 15 s:**
   - From `FastLeft` (15 s left, 45 s in a 60 s round) the cycle is 3 s (2 s charge, no hold, 1 s rest), and every strike adds one bolt (top 2 with one base bolt).
   - From `ThreeLeft` (8 s left) every strike adds two bolts.
   - At `FinalLeft` (3 s left), the final strike: balls freeze, the finale camera swoops to the dome (`FinalePoint`), and the bolts land 1.2 s in. Penalties apply. `bFinale` is cleared 0.5 s before the end and the Timer ends the game at zero.

   All three read the time left, so the dev menu's CLOCK TO 10 SECONDS still reaches the finale.
9. **Nobody falls out.** The base ring is walled with invisible Pawn-only walls (800 high). There is no fall zone.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the dome; the first crackle starts during the countdown, so the sound is learned before play |
| 0 to 5 s | Everyone climbs. The first charge ends around 5 to 6.5 s. The first strike teaches the rule |
| 5 to 45 s | About 5 cycles of 8 s. Shoving on the dome, sparks rolling downhill, struck balls climbing back |
| 45 s | Shout "MORE BOLTS!"; the music switches to its intense version |
| 45 to 57 s | A strike every 3 s on the top 2, then top 3 |
| 57 s | "FINAL STRIKE!" Finale camera, slow bolt, penalties |
| 60 s | Results by score |

## Tuning

All on `BP_MG_LightningRod_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `PayMid` | 1 | Make the middle a safe living | Push everyone up |
| `PayTop` | 4 | Pull more balls onto the dome (if they hover below) | Calm the dome fight |
| `BandMidZ`, `BandTopZ` | 200, 545 | Shrink the paying area | Widen it |
| `ChargeSeconds` | 5 | Give more time to read the rod | Raise tension |
| `HoldMax` | 1.5 | Vary the charge length more | Make it predictable. Since 22 December the random extra is added to the charge itself, so the bar always ends exactly at the strike |
| `LockLead` | 0.3 s | Lock the target earlier (fairer, but easy to dodge) | Lock later (harsher) |
| `StunSeconds` | 1.0 s | Longer stun after a hit (no steering, no jump) | Shorter |
| `RestSeconds` | 2 | Longer reward on the dome after a strike | More strikes |
| `LossFraction` | 0.333 | Hurt leaders more | Protect leaders |
| `SparkMax`, `SparkLife` | 8, 10 s | More comeback | Less chasing downhill |
| `ImmuneSeconds` | 2 | Protect struck balls | |
| `PlayersPerBolt` | 4 | Fewer bolts | More bolts. Whatever this and the late-round extras say, bolts are capped at half the players (rounded down, at least 1) |
| `StrikeOut`, `StrikeUp` | 1600, 600 | Longer climb back | Quicker return |
| `FastLeft`, `ThreeLeft`, `FinalLeft` | 15, 8, 3 s left | Longer frantic ending | Shorter one |

## Player counts

| Players | Bolts | Dome | Notes |
|---|---|---|---|
| 2 | 1 (always) | Small | A duel of sitting just under your rival. No AI |
| 3 to 4 | 1 | Small | One rod, constant shoving for second |
| 5 to 8 | 2, up to 4 late on | Small | Two rods: the dome is never safe |
| 9 to 12 | 3, up to 6 late on | Large (`BP_ArenaExtension`, `MinPlayers` 9) | Several fights for second highest |

**Bolt cap (22 December 2026).** Bolts = `ceil(players / PlayersPerBolt)`, +1 at `FastLeft` and +2 at `ThreeLeft`, then clamped to 1 .. max(1, players / 2). The lowest half is always safe, so a strike never hits everyone; with two players exactly one is struck. Targets go highest first; balls within 15 cm of each other count as level and the higher score is struck; an exact tie falls to an order shuffled once per charge (so it doesn't flicker between them).

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_LR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Ramps must be quick to climb back up |
| `JumpZ` | 0 (keep 700) | A jump reaches about 250 high: enough to make you the rod from the terrace, which is the point |
| `bCanBoost` | off (22 December 2026) | Richard turned boost off for this game |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0. Lower it to 0.8 if the dome can't be held at all.

## Arena

Units are cm, relative to the base floor (`FloorZ`; put the floor at z 2000 like the template so the sky and lighting carry over). `ArenaCentre` is the dome's centre at floor height. `ViewScale` 1.3.

```
          side view (not to scale)
                    ___dome top (z 550, band x4)___
                 __/                               \__
   terrace _____/  dome rim r 700, z 300             \_____ terrace
  (z 300, x1)                                               (r 700 to 1300)
  ramp /                                                      \ ramp
______/  base ring r 1300 to 2540, z 0, pays 0                 \______
|wall                                                                wall|
```

- **Base ring:** flat floor out to radius 2540, with invisible Pawn-only walls at 2540; the floor mesh and its puffy lip run on to 2600 as scenery. Spawn markers on a circle of radius 2300 at 15, 45, 75 degrees and so on (clear of the ramps), 92 above the floor.
- **Terrace:** a solid cloud plateau of radius 1300, 300 high, with steep cloud sides. Its top ring (700 to 1300) is the x1 band; the dome covers the rest.
  - Climbed by four ramps, 400 wide with a 300 rise over 800 (21 degrees), at 0, 90, 180 and 270 degrees. Each runs from radius 2100 up to the terrace edge, leaving 440 to roll round behind it.
  - Four 150-high step blocks halfway between them give a jump route.
- **Dome:** a spherical cap on the terrace's inner edge: base radius 700, height 250, sphere radius 1105. The rim slope is 39 degrees (walkable, but hard to stop on), and the top is flatter.
  - The x4 band (ball centre 545 up) is the gold cap above 220, a disc 512 across (radius 256): room for about 4 to 5 balls jostling. The large dome's gold cap has a radius of 322.
  - Large dome for 9 to 12 players: base radius 900, same height. It swaps in by `BP_ArenaExtension` (`Extension` / `NoExtension` tags).
- **Thunderhead:** a dark cloud ring 3500 up with an open eye about 1200 in radius over the dome, so the intro sweep has open sky. Check with captures along the intro path.
- **Bands are painted** on the floor so a new player reads them: base lilac-grey, terrace pale blue, dome top gold.

### Clockwork Square (22 December 2026, as built)

Richard asked for a new map designed from the rules alone. A hill-top town square in a storm, shaped as a bowl:

- **Low in the middle, high all the way round.** No single summit to crowd, and everyone can see everyone.
- **Levels:** square 0 (pays 0), terraces at 160, 320 and 480 (pay 1, 2, 3). Every wall can be jumped; ten streets (ramps, 36 degrees) are the way up without jumping. Wall radius 1400.
- **Four clock towers** on the rim (`BP_MovingPlatform`, `SM_Square_Tower`) go from 500 to 745-770 on a 20 s cycle (hold 6, rise 4, hold 6, sink 4), a quarter apart, so the highest spot moves round the town. Only a raised tower pays 4. Its top is out of jump reach once up: get on while it is low.
- **Strikes knock balls inwards**, down to the square where the sparks fall. `BP_MG_LightningSquare_GM` (child of the game mode) sets `StrikeOut` -700, `StrikeUp` 500, `SparkMaxR` 1300, `SummitY` 0. The bands are unchanged.
- **Parent game mode change (both maps):** the spark limit is now `SparkMaxR` (default 2350, as before), and a spark that lands on a lift is pulled in towards the middle instead of turned 90 degrees.

**Rebuild:** edit `Tools/blender/assets/clockwork_square.py`, then `python Tools/lightning_square_rebuild.py` (about 15 s, editor open, no PIE). Placement and lighting: `Tools/lightning_square_build.py`. **To go back:** set `map_path` on `DA_MG_LightningRod` to `.../LightningRod/LightningRod`.

**Script results** (`Tools/mp_test/lightning_square.py`, `lightning_square_bots.py`; one process, no lag). All were run before the tower tops were raised from 720-760 to 745-770:

| Balls | Lead changes | Balls per strike | Near another ball (6 m) | Notes |
|---|---|---|---|---|
| 2 | 9 | 1 | 18% | Little contact; a duel of heights |
| 6 | 8 | 2, then 3 | 55% | Parked bots came last |
| about 10 | 10 | 3, then 4 to 5 | 78% | Asked for 12; only 10 windows had loaded |

- Getting from the square to the top terrace took about 9 s by street or by jumping. A ball stayed on top of a tower through its ride. No Blueprint runtime errors.

**Not done** (Richard stopped testing): the raised towers, a true 12 players, lag, showdowns, the board, hand play. The briefing picture and help text describe the hills map, not this one.

**Learned:**

- A bowl spreads players out where a hill gathers them.
- Put detail on a rising platform only where it stays above the ground at its lowest. The first towers had four big clocks that the floor cut through (Richard, 22 December 2026); now one smaller clock faces the square (`CLOCK_Z`, `CLOCK_S`).
- Leave a landing at the top of a ramp. Ramps almost as long as the terrace was wide ended against the next wall and trapped a ball; keep about 1 m or more.
- Many PIE windows at full quality ran at 2 frames a second, so bots steered blind. `lightning_square_bots.py` lowers render quality for the run and restores it (38 at 6 windows).

### Payday rules (22 December 2026, as built)

Richard's playtest: everyone still climbed to the top, ran to the bottom before each bolt and climbed back, and the barrage at the end was a mess nobody could react to. Both came from the rules, not the map: pay ticked every second, so being low at the strike cost almost nothing.

1. **Height pays only when the lightning strikes.** Bands pay 1, 2, 5 and 8 (`BandPays`), nothing below the first.
2. **The highest ball is struck and gets half**, rounded down (0, 1, 2, 4). The other half drops as sparks. Nobody loses points they already have.
3. **One steady rhythm.** 5.5 s charge, 2 s rest, 8 strikes in 60 s (`BeginNext` fits whole cycles into the time left). The number of bolts never rises during a round: 1 for every 4 players, at most half the players.
4. **The last strike pays double**, is announced ("LAST STRIKE! DOUBLE", a few seconds, then a pink bar with "x2"), and lands 1 to 2 s before time. Nobody is frozen.
5. **The HUD says what you stand to get**, bottom right: "NEXT STRIKE: +5", "HIGHEST: +2" or "TOO LOW: +0".
6. A struck ball is thrown 900 instead of 1600 (`StrikeOut`), so it can be back for the next strike.

Script: `Tools/lightning_rod_payday.py` (rewrites the graphs from the backups in `Saved/LightningRod/payday/before`). The briefing and catalogue picture (`T_Card_LightningRod`, staged in `Tools/catalogue_renders.py`) shows the rule: highest ball struck, the one just below safe. Test: `Tools/mp_test/lightning_payday.py`, which plays the old loop against bots that sit just under the highest ball.

**Lesson:** test a "don't be the highest" rule with two players. One of the two is always highest, so when a struck ball got nothing the lower ball won however low it went (8 to 2). Half pay fixes it as long as half of each band is at least all of the band below (rounded down): dropping a band to dodge then never gains. Keep that when tuning `BandPays`.

Tested by script only, 2 and 4 players, no lag. Not tried: hand play, 5 or more players, showdowns, the board, the dev menu's clock jump. Clockwork Square shares these rules but has not been played with them.

### Payday effects (22 December 2026, as built)

Tested by script only, host and one client, no lag; the new sound is unheard. Built by `Tools/lightning_rod_effects.py`, captures from `Tools/mp_test/lightning_effects.py` in `Saved/LightningRod/effects`.

- **One card per ball** (`BP_LR_Ball.FxCard`, material `M_LR_BallFX`) draws two effects. It uses the live outline search from Shade Parade's fire, so any hat works.
  - **Crackle** round the highest ball while the bar fills: grows with the charge and jumps when a different ball becomes the highest.
  - **Payday burst** on every ball that is paid: a ring and stars in the colour of its band, bigger for higher pay and on the last strike, with a chime (`S_Storm_Pay`, own ball only, higher for higher pay).
- **Nothing extra goes over the network.** Each machine works both out from the storm times, struck balls and pay bands on `BP_LR_GS`.
- **Last strike:** the bar is pink with "x2" beside it for the whole charge (`WBP_HudFrame.SetMeterTag`, usable by any game), and the bolt is 1.6 times as big (`BP_LR_Bolt.Power`).
- **Lessons:** the pale hills swallow thin or pale effects. At the normal camera a ball is about 70 px across at 720p, so lines need to be at least a tenth of a ball radius with a dark or strongly coloured edge. The card sits up to 65 cm nearer the camera than the ball, scaled to look the same, so a slope doesn't cut it.

### Bolt and marker redrawn (22 December 2026, as built)

Richard found the strike clunky and dated. Tested by script only, host and one client, no lag. Built by `Tools/lightning_rod_bolt.py`; frame-by-frame captures from `Tools/mp_test/lightning_bolt.py` in `Saved/LightningRod/bolt`.

- **Bolt** (`BP_LR_Bolt.BoltCard`, `M_LR_Bolt`): one upright card drawn live, replacing the stretched meshes. A thin leader races down during the 0.3 s lock and touches the ball exactly at the strike. Then a forked bolt, a flicker into a second shape at 0.11 s, and a break-up by 0.5 s, with a flash and droplets at the foot. Every strike has a new shape.
- **Ground mark** (`BP_LR_Bolt.Mark`, `M_LR_BoltMark`): a decal, so it follows the hills. Cracks glow violet and white, cool, and fade by 4 s; a shock ring runs out over the slope. It rides lifts. Balls and hats don't take decals.
- **Marker over the highest ball** (`BP_LR_Ball.RodMarker`, `M_LR_RodMark`): a flat bolt sign instead of the spinning model. It fills with the charge, buzzes in the last fifth, is pink for the last strike, grows with distance, and is hidden from the strike until the next charge.
- **Struck ball:** crackles while stunned instead of circling stars. The can't-be-hit-again blink starts after the stun, so the ball stays in sight.
- **Script order:** `lightning_rod_payday.py`, `lightning_rod_effects.py`, `lightning_rod_bolt.py`. The payday script rebuilds the old bolt graph, so run the other two after it.
- **Lessons:** noise that must join up needs a whole-number hash; a sine hash rounds differently either side of a joint and tears the line. A decal's glow alone comes out black in this look, so feed its colour to base colour too. A decal's size is read-only in Blueprint: scale the component.

### Living storm cloud (22 December 2026, as built)

Tested by script only, host and one client, no lag. The dark ring (`SM_Storm_Thunderhead`) read as a rocky lid and never reacted; Clockwork Square still uses it. Built by `Tools/blender/assets/storm_cloud.py` and `Tools/lightning_rod_storm.py`; captures from `Tools/mp_test/lightning_cloud.py` in `Saved/LightningRod/cloud`.

- **Mesh** (`SM_Storm_Cloud`, about 9,100 triangles, no collision, no shadow): round puffs in one closed mass, about 48 m in radius, lowest point about 30 m over the floor. The open eye is gone because the intro camera now stays below 25 m, so bolts come out of solid cloud.
- **Look** (`M_LR_StormCloud`, unlit): three flat violet bands from the puffs' smooth normals, slow billowing and a slow turn.
- **Reacts to the round** (`BP_LR_Storm`): flickers inside, more often as the bar fills; a glow that gathers over the highest ball and follows it; a flash from the bolt's exit across the whole cloud at the strike. Pink for the last strike. Each machine works it out from `BP_LR_GS`, so nothing extra goes over the network.

### Peaks rework (22 December 2026, as built)

Richard's second playtest: the map was too flat. Everyone went for the one middle platform, and the wide floor had no point (no pay, and no safety either, since the highest ball is struck even on the floor). The drum, dome, ramps, step blocks and both bowls are gone. The whole floor is now one sculpted mesh, `SM_Olympus_Peaks` (`Tools/blender/assets/olympus_peaks.py`; `PEAKS`, `BOWLS`, `SHAFT_AT` and `BANDS` at its top are the layout):

| Feature | Where (Unreal, from the centre) | Surface height | Top band |
|---|---|---|---|
| Summit | 450 north of centre (0, 450) | 600, flat cap 150 in radius | x4 (gold) |
| West hill | (-1048, -681) | 490 | x3 |
| East hill | (1090, -708) | 370 | x2 |
| Six knolls | radius 1780 to 2000, round the outside | 140 to 260 | x1 (the south one pays nothing) |
| Bowl | (0, -1350), between the west and east hills | -220, 37 degree sides | 0 |
| Two lifts | (1494, 1253) and (-1494, 1253) | -320 to 720 | 0 to x4, and above the summit at the top |
| Flat rim | radius 2300 to the wall at 2545 | 0 | 0 |

- **Slopes, not platforms.** Hills are cones of 24 to 25 degrees with a flat top and a flared foot, so every spot has its own height and a ball can sit just below the rod. A ridge in the x1 band joins the three hills. Steepest ground is 41 degrees (the walkable limit is 55).
- **Painted like a contour map.** Marble stripes every 50 cm below the pay line, then one colour per band (blue, lilac, rose, gold) with a gold line where each band starts. The game mode's band heights are the mesh's `BANDS` plus the ball's 27 cm.
- **Pay:** `BP_MGModule_ZonePay.PayForZ` takes any number of bands (`BandZs` ascending, `BandPays`); the game mode's `BandZs` are 177, 327, 477, 597 and `BandPays` 1, 2, 3, 4. With `BandZs` empty it pays the two old bands, as other games expect.
- **How much is what:** 22% of the floor is flat (the rim with the Greek key and spawns, and the pads round the lifts), against roughly three quarters before. 37% pays: 22% x1, 11% x2, 3% x3, under 1% x4.
- **Lifts** as before, moved to the new shafts; `HighZ` 720 so a rider at the top outranks the summit. The lift top is tinted in the band colours. The finale camera looks at the summit (`SummitX`, `SummitY` on the game mode).
- **No large dome for 9 or more players** and no `BP_ArenaExtension` in the map: three hills and six knolls give 12 players room. Not tried with more than 2.
- Rebuild: `blender --background --python Tools/blender/build_kit.py -- olympus_peaks`, then in the editor `await import_peaks()` (`Tools/lightning_rod_import.py`) and `lightning_rod_build.build()`. The build script reads positions from `olympus_peaks.layout()`.
- Unused now but still in the kit: `SM_Olympus_BasePits`, `MeanderPits`, `Terrace`, `Dome`, `DomeLarge`, `Ramp`, `Step`.

### Height tiers before the peaks rework (22 December 2026, replaced)

The built arena is the Olympus temple (`Tools/lightning_rod_build.py`, kit in `Tools/blender/assets/olympus.py` and `olympus_pits.py`). Richard found too few heights and one shallow low, so it now has five tiers:

| Tier | Where | Ball centre above floor | Pay |
|---|---|---|---|
| Deep refuge | Two marble bowls cut into the base at 135 and 315 degrees, radius 19.8 m out, rim 4.7 m, floor 1.8 m, 220 deep | about -190 | 0 |
| Floor | The base ring | 27 | 0 |
| Terrace | Ring round the dome, by ramps at 0/90/180/270 and step blocks at 45/225 (the ones at 135/315 made way for the bowls) | 200 to 545 | x1 |
| Dome top | The gold cap | 545 and up | x4 |
| Lift top | Two lifts at 45 and 225 degrees, radius 19.5 m | -290 to 650 | 0 down low, x1 mid, x4 at the top (it outranks the dome) |

- **Lifts** are `BP_MovingPlatform` (shared, `Minigames/Core`) on `SM_Olympus_Lift`, in shafts cut into the base. Cycle 18 s: 6 s down (top 320 below the floor, a second refuge), 4 s rise, 4 s up (620 above the floor, higher than the dome, so the rider becomes the rod), 4 s sink. The two lifts run half a cycle apart, so one is always low. A ring on the lift top (scale 2.05, inside the 2.42 m drum edge so the shaft wall never hides it) pulses 1.5 s before each move (gold before rising, blue before sinking) with `S_Olympus_LiftWarn`, and the lift top is tinted by the band it is in (marble, blue, gold).
- **Spawns:** 16 markers at radius 2300, 15/30/60/75 degrees past each quarter, all over plain floor.
- **Shaft walls (22 December 2026):** the hole is cut 6 cm wider than its marble liner (`SHAFT_GAP` in `olympus_pits.py`), with a gold lip over the gap. Cut at the same radius, the hole's own walls and the liner z-fought in jagged patches. Do the same for any boolean hole that gets a liner.

- Room for 12: the base ring, two bowls and two lifts spread the low ground; two players still meet on the dome and lifts.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LightningRod_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StormPhase`, `PhaseEndsAt`, `FloorZ`; `PayTick` (1 s), `StormTick` (0.05 s), `PickRods`, `Strike(Ball)`, `SpawnSparks(Location, Total)`, `SparkTick` (0.1 s), `StartFinale`, `FinaleEnd`, `ResetArena`; game-state class `BP_LR_GS`, controller `BP_LR_PC`, pawn `BP_LR_Ball` |
| `BP_LR_GS` | `BP_Minigame_GS` | Replicated: `Rods` (array of player states), `StormCharge` (0 to 1), `StormPhase`, `BoltCount`, and since 22 December `ChargeStartAt`, `StrikeAt` (server clock), `StrikeSeq`, `StrikeBalls`, `StrikeLosses`, `StunSeconds`; `NetUpdateFrequency` 30. Every machine computes `LocalCharge` in its own tick from the two times, and spawns its own bolts when `StrikeSeq` changes (`PlayStrikes`) |
| `BP_LR_PC` | `BP_Minigame_PC` | Movement defaults; feeds the shared HUD frame (`FeedHud`, `FeedFrame`, `FeedStatus`), which `BP_Minigame_PC` makes |
| `BP_LR_Ball` | `BP_Character` | Replicated `ImmuneUntil`, `StunUntil`. `RodMarker` component shown on every machine when its player state is in `Rods`; immune shimmer from `ImmuneUntil` (on the `Ball` mesh); `ApplyStun` zeroes acceleration and jump while stunned, on the owner and the host alike |
| `BP_LR_Spark` | Actor, replicated | `Value`, `StartPos`, `EndPos`, `StartTime` (expose on spawn). Every machine moves it along the arc from the server clock; the host collects |
| `BP_LR_Bolt` | Actor, **not replicated**, life 4.5 s | Spawned on every machine by `BP_LR_GS.PlayStrikes`. `Arm(Ball, StrikeAt, Loss, Stun)`: a thin flickering leader and a lock zing for the last `LockLead`, then at `StrikeAt` on that machine's server clock `Fire`: fat bolt with two forks, flash light, shock ring, scorch star on the ground (rides a lift), thunder and zap, three sparks circling the stunned ball. The struck player gets a camera punch, a rumble and "STRUCK! -N"; everyone else gets "ZAP! -N" over the ball (`WBP_WorldPop`) |
| `BP_MovingPlatform` (`Minigames/Core`) | Actor, not replicated | Shared lift. See [the framework](../minigame-framework.md#optional-pieces) |
| `WBP_LR_HUD` | UserWidget | Unused since 22 December 2026, kept to go back to |
| `DA_MG_LightningRod` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces first needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `strike` (value = points lost), `spark` (value = points), `rod` (who is rod when the strike lands), `band` (once a second: 0, 1 or 2).
- **Per-player pop**, for "STRUCK! -12" and "+3".
- **Zone pay helper**, `BP_MGModule_ZonePay`. Mode Height, with bands as an array of (`MinZ`, `Pay`). This game is its first user.

## Networking

- The host decides height, rods, strikes, pay and sparks. Nothing is judged on a client.
- The strike launch uses `BP_Character.LaunchCharacter_Multicast` (the owner launches first). Don't set `TrustUntil` before it: that sends it down the old 0.7 s trust path.
- **The strike is scheduled, not sent (22 December 2026).** The host sets `ChargeStartAt` and `StrikeAt` on its world clock when a charge begins, locks targets `LockLead` before (`LockStrike`, which fills `StrikeBalls` and bumps `StrikeSeq`) and strikes at `StrikeAt` (`DoStrike`). Clients draw the bar and fire the bolt from those times on `GetServerWorldTimeSeconds`, so the bar fills, the bolt lands and the host's knock-back happen together on every machine, whatever the lag. Before, a random 0 to 1.5 s hold sat at a full bar, and the bar itself arrived at 10 Hz.
- Sparks don't replicate movement: every machine computes the arc from `StartPos`, `EndPos` and `StartTime` against `GetServerWorldTimeSeconds`.
- `Rods` and `StormCharge` replicate on the game state; the marker and HUD read them. Call `ForceNetUpdate` on the game state at each strike.

## UI

**Definition:**

- `DisplayName` LIGHTNING ROD.
- `Tagline` "Climb high, but not highest".
- `HowToPlay` "The higher you are, the faster you score." / "When the bar fills, the highest ball is struck." / "Struck balls lose points." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: empty (every action the controller allows).
- `AccentColour` storm purple (0.45, 0.25, 0.85).
- `Icon`: a gold bolt over a dome.

**HUD as built (22 December 2026, tested by script only):** the shared [HUD frame](../minigame-framework.md#hud-frame). The bar under the clock fills towards one bolt icon per ball that will be struck, pulses for the last 1.5 s, holds bright for the 0.3 s target lock, flashes as the bolts land and drains. "YOU'RE THE ROD!" is held as the warning, "STRUCK! -N" is an alert, others' strikes go in the feed, stun time shows bottom right and your place top right. The countdown how-to card is not shown here: the briefing has already covered it.

**First HUD (`WBP_LR_HUD`, over the shared HUD), replaced by the frame:**

- **Storm meter**, top centre under the clock: a `WBP_Pill` bar (pink fill, dark outline) that fills over the charge and turns gold for the lock and the strike (white was invisible on the grey track). A `WBP_Badge` beside it shows the bolt count with a bolt glyph.
  - The glyph is `T_UI_BoltGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Your band chip**, beside your score:
  - "+4 a second" on gold, "+1 a second" on pale blue, "+0" on Slate;
  - a 6% pop when it changes.
- **Rod warning:** while you are a rod during a charge, a big pink headline "YOU'RE HIT IN 3" (seconds to the strike, counting down with the bar) with a white outline, gently pulsing. It said "YOU'RE THE ROD!" until 22 December 2026: Richard found that didn't tell a player they were about to be struck, so never show the word "rod" to players. Keep it this short: anything longer wraps (700 design pixels) and covers the bolt marker over the ball. Checked by `Tools/mp_test/lightning_warning.py`.
  - It shows at most once per charge and is hidden while immune.
  - It is the single most important element: a strike must never surprise the player it hits.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Rod marker** (replaced 22 December 2026, see [Bolt and marker redrawn](#bolt-and-marker-redrawn-22-december-2026-as-built)): was `SM_Storm_RodMarker`, a gold bolt spinning 120 cm over each rod ball, with a crackling gold ring under it. It is shape plus colour, readable for colour-blind players.
- **Immune shimmer:** the ball's material flashes white at 6 Hz.
- **Numbers:** a red "-12" rises over a struck ball, and a white "+3" over a spark collector.

**Per-player pops:**

- For the struck player: "STRUCK! -12" (red).
- For a spark collector: "+3 SPARK" (gold).

**Shouts** (one at a time, so only for global moments): "MORE BOLTS!" at 45 s, "FINAL STRIKE!" at 57 s.

**Camera:** the default follow camera. The struck player gets a short camera shake (`BP_BombShake` style, smaller).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/storm.py`; import with `Tools/lightning_rod_import.py`; map with `Tools/lightning_rod_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Storm_Base` | Disc, radius 26 m (past the 25.4 m wall), 1.1 m thick, puffy cloud lip; lilac `BandLow` ring from 13 to 24.9 m. Origin at the centre of the top | `Cloud` (`MI_Kit_StormCloud`), `BandLow` (`MI_Kit_StormBandLow`) | One convex 24-sided prism |
| `SM_Storm_Terrace` | Solid plateau, radius 13 m, 3 m high, lumpy cloud sides, flat top (`BandMid` from 7 to 13 m). Origin at the floor centre | `Cloud`, `BandMid` (`MI_Kit_StormBandMid`) | One convex 24-sided prism |
| `SM_Storm_Ramp` | 4 m wide, rising 3 m over 8 m; built rising toward Blender -Y so it rises along Unreal +Y (FBX Y flip). Origin at the low end, centre | `Cloud`, `BandMid` on the upper half | One wedge hull |
| `SM_Storm_Step` | 3 x 3 m, 1.5 m high puff block. Origin at the foot | `Cloud` | Box |
| `SM_Storm_Dome` | Spherical cap, base radius 7 m, height 2.5 m (sphere radius 11.05 m), about 24 coarse facets round. Origin at the base centre | `BandMid` below 1.25 m, `BandTop` (`MI_Kit_Gold`) above | One convex hull |
| `SM_Storm_DomeLarge` | The same with a 9 m base radius | Same | One convex hull |
| `SM_Storm_Thunderhead` | Two rings of wide, flat, overlapping puffs: open eye about 12 m in radius, out to about 51 m, 9 m thick. Origin at its centre | `CloudDark` (`MI_Kit_StormCloudDark`) | None |
| `SM_Storm_Bolt` | Tapered square tube along a zig-zag, 1 m tall along Z, scaled on Z to length. Origin at the bottom | `Bolt` (`MI_Kit_StormBolt`, emissive) | None |
| `SM_Storm_RodMarker` | Bolt glyph prism, 0.6 m tall, 0.12 m thick. Origin at the centre | `Bolt` | None |
| `SM_Storm_Spark` | Four-point star, 0.35 m across. Origin at the centre | `Bolt` | None |
| `SM_Storm_Pylon` | Copper lightning rod on a cloud puff, 4 m tall, scenery round the base wall (6 of them). Origin at the foot | `MI_Kit_Copper`, `Cloud` | None (the wall blocks) |

**Built 20 December 2026** (first pass, not yet imported or seen in Unreal):

- `Tools/blender/assets/storm.py` builds all eleven pieces, in 16 to 2,500 triangles each.
- They are exported to `Imports/Meshes/Kit` and listed in `manifest.json`.
- Workbench previews are in `Imports/Previews/storm`.
- `Tools/lightning_rod_import.py` makes the materials and imports the meshes. It hasn't been run.
- Rebuild with `blender --background --python Tools/blender/build_kit.py -- storm`.
- Preview with `Tools/blender/preview_kit.py -- storm`.

**Olympus look (20 December 2026).** Richard liked the game but not the storm-cloud scenery, and picked a marble and gold sky temple. The map now uses it; the storm arena pieces stay in the kit, unused.

- `Tools/blender/assets/olympus.py` builds 18 `SM_Olympus_*` pieces. The walkable ones (base, terrace, ramp, step, two domes) keep the storm pieces' sizes and origins, so the height bands and this spec's Arena numbers still hold.
- `Tools/lightning_rod_import.py` (`await import_olympus()`) makes 11 `MI_Kit_Olympus*` materials and imports the meshes. `Tools/lightning_rod_build.py` builds the map. `Tools/blender/olympus_scene.py` renders the set assembled in Blender for review; the map's rim layout has since moved on from it.
- Still used from the storm set: `MI_Kit_StormBandMid` (the x1 blue).
- Tested by script only: a three-player round after the rebuild gave 41, 40 and 34 points, 8 leader changes and no errors.

What was learned:

- **Complex collision means no real stairs.** Every piece a ball touches uses its visual mesh as collision (Richard's rule), so steps would shake a rolling ball. The ramps are smooth and striped to look like treads, with stepped blocks beside them that never rise above the surface.
- **Floor decoration is a separate mesh with no collision.** The Greek key band (`SM_Olympus_Meander`) lies 2 cm above the floor.
- **Nothing stands between a spawn and a ramp.** Arches over the ramp feet looked right in the concept, but the scripted players caught on the pillars and scores fell from about 40 to 17, 4 and 2. The arches now stand on the parapet behind each ramp, outside the wall.
- **Colour still means score.** Gold on a walkable face is only the x4 cap; gold trim is on edges and vertical faces. The dome's sunburst is two golds inside the exact x4 radius.
- **A parapet gives the invisible wall a shape.** The base mesh carries a ring of low blocks from 25.45 m out, and the floor is turned 5 degrees so a tall block sits on each ramp axis.
- **Check a set under real light before importing.** Workbench previews showed white clouds as grey boulders; a Cycles render on the CPU (about 35 seconds a frame) showed the true look.
- **Clouds need glow in Unreal.** With the cel-shaded kit material their shaded sides went grey and violet until the cloud instances got emissive strength 0.55 and 0.35.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_StormCloud` | Pale lilac white (0.82, 0.8, 0.92) | `Variation` 0.15, `VariationScale` 300 |
| `MI_Kit_StormCloudDark` | Deep purple (0.08, 0.05, 0.14) | Emissive 0.15 so it reads |
| `MI_Kit_StormBandLow` | Lilac grey (0.5, 0.48, 0.6) | |
| `MI_Kit_StormBandMid` | Pale blue (0.45, 0.65, 0.95) | |
| `MI_Kit_StormBolt` | Gold (1.0, 0.8, 0.2) | Emissive strength 4, green kept below red so it doesn't clip white |

**Map** (`Tools/lightning_rod_build.py`, safe to rerun):

- base, terrace, four ramps, four steps, both domes tagged `NoExtension` / `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- the thunderhead at z +3500, six pylons;
- invisible walls (a ring of 24 boxes, Pawn only, 800 high), 12 spawn markers;
- a purple sky, and a low warm sun under the cloud.

Add a `Gallery/Storm` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Storm_Crackle` | New, about 2 s, loopable | Plays during the charge, with volume and pitch rising with `StormCharge`. It is the warning; it must be heard |
| `S_Storm_Thunder` | New | The strike: a sharp crack, then a rumble |
| `S_Storm_Spark` | New | Spark pickup: a short bright chime, pitch rising with value |
| `S_Storm_Wind` | New, 20 s loop | Ambient |
| `S_Music_Storm`, `S_Music_StormIntense` | New, 38 s loops | Music; intense from 45 s |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_storm_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Players fight for the dome rather than hovering on the terrace.
2. A struck player knew they were the rod before the bolt hit.
3. Sparks give the players below a real comeback.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Hover ratio (seconds on the terrace / seconds on the dome, players trying) | Under 2 | Over 3: raise `PayTop` or shrink the terrace pay |
| Strikes on the same player (4+ players) | Spread | One player over 60% of strikes: the rule is punishing skill, not greed |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |
| Share of sparks picked up by players who weren't struck | Over 50% | Under 25%: sparks fly too short or too far |

**Lazy tests:**

- STAND STILL at the base: last on 0.
- A ball that sits on the terrace and never climbs mustn't beat one that plays the dome (check with the host doing each in turn).
- Jumping constantly on the dome must lose: it makes you the rod.

**Kill criteria:** after two rounds of tuning (`PayTop` 3 to 6, `LossFraction` 0.25 to 0.5), either the lobby still hovers (ratio over 3), or players can't say who the rod is in a screenshot taken 1 s before a strike. Then rework (try a slippery dome with the pull helper) or drop the game.

**Script scenario:** `Tools/mp_test/lightning_round.py`, with 3 windows.

1. Move the host's ball to the dome top and a client to the terrace.
2. Wait for a strike.
3. Check:
   - the host is the rod on both machines;
   - its score lost a third;
   - the same number of sparks exists on every machine;
   - a client that rolls onto a spark scores it on every machine.
4. Repeat at 150 ms of lag and count `Server: Error for` lines during the strike launch (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Lightning Rod to the board with Tools/board.py (status Ready to build, priority High,
pitch "Don't be highest"). In its body link docs/minigames/lightning-rod.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Lightning Rod grey-box from docs/minigames/lightning-rod.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("LightningRod", "LIGHTNING ROD", modules ["Score", "Timer"]).
- Build the arena from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section
  (dome as a scaled sphere half, terrace as a ring of slabs), with invisible walls and 12 spawn markers,
  from a rerunnable Tools/lightning_rod_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_LR_GS,
  BP_LR_PC, BP_LR_Ball, BP_LR_Spark and BP_LR_Bolt (cube placeholders).
- Build the shared fun log (FunLog on BP_Minigame_GM, bFunLog, Tools/fun_report.py), the zone pay helper
  module (Height mode) and PlayersAtStart (head-count scaling, specified in docs/minigames/high-and-dry.md)
  as the playbook describes, and use them here.
- Use only the shared HUD plus a plain text "YOU'RE HIT IN 3" for now.
- Fill DA_MG_LightningRod and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting a
play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Lightning Rod (docs/minigames/lightning-rod.md, Networking and Fun test sections). Write
Tools/mp_test/lightning_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every strike, score and spark from the client side as well as the host. Fix what fails, then record
results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Lightning Rod HUD from the UI section of docs/minigames/lightning-rod.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the storm meter,
band chip and rod warning, shown over a screenshot of the grey-box at 8 balls, and stop for me to pick.
After I pick: build WBP_LR_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour),
draw T_UI_BoltGlyph with Tools/action_icons.py, build the shared per-player pop (playbook), and the rod
marker and numbers over balls. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Lightning Rod art from the Art section of docs/minigames/lightning-rod.md, following docs/art-kit.md.
Write Tools/blender/assets/storm.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/lightning_rod_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Storm group to KitGallery. Show me captures of each piece in the lit gallery before placing them.
After I approve, switch Tools/lightning_rod_build.py from grey-box to the real pieces, set the sky and lighting,
and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Lightning Rod sounds from the Sound section of docs/minigames/lightning-rod.md with a new
Tools/audio/make_storm_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: crackle volume and pitch from StormCharge, thunder on each strike, the spark chime, and the
intense music from 45 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Lightning Rod has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; fun log and zone pay helper built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from strikes
- [ ] HUD mock-up picked; HUD, rod marker and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should the dome be slippery (a pull toward the rim from the pull helper) so staying up takes work? Only if playtests show balls parking on top.
- Does the Score module share places on a tie?
- Is three bolts at 12 enough, or does the dome need a fourth?

## Playtest notes

### 22 December 2026: HUD frame (tested by script only)

Lightning Rod is the first game on the shared [HUD frame](../minigame-framework.md#hud-frame). Awaiting Richard's review.

- Run at 2 players (also at 150 ms) and 6, host and clients in one process; in a showdown and as a cookie-jar board minigame with 3. No Blueprint runtime errors from Lightning Rod or the frame. High and Dry and Sumo kept their old HUD.
- The 12-row scoreboard was checked with made-up players, not a full lobby.
- Captures in `Saved/HUD/lightning-rod/` (`_6p` = six players) and `Saved/HUD/regression/`. Test players were placed by script, not driven.
- "+N SPARK" never reached remote players (the host called `Pop`); the frame's own "+N" replaces it.
- Not tried: hand play, a gamepad, real two-machine play.
- Open for Richard: YOU shows for the first 4 s and 2 s after a strike; "You are TEAL" is gone (the highlighted score row and YOU say it); boost still works while stunned.

**Second pass, after Richard reviewed the captures (tested by script only, 2 and 6 players):**

| Richard's note | Change |
|---|---|
| Boost bar under the prompt | A small ring on the same line, so the controls pill is shorter |
| "+4 A SECOND" repeats the "+N" by the ball | Removed. The bottom right only shows stun time |
| "MOST POINTS WINS" and the gap | Removed. Only your place, "1ST" |
| The charge bar with "x1" read like a multiplier | The bar fills towards the bolts, one per ball that will be struck (see UI) |

- Captures: `Saved/HUD/lightning-rod/v2_*`, first pass kept beside them. High and Dry and Sumo still show the old HUD; showdown and board run again with 3 players (`Saved/HUD/regression_v2/`).
- Not checked: five or six bolts (10 or more players), which show one icon and a number.

**Third pass (tested by script only, 2 and 6 players):** the controls pill grows to its prompts, text is centred in every pill, and nothing has a fixed size any more ([rule](../minigame-framework.md#hud-frame)). Captures `Saved/HUD/lightning-rod/v3_*`: pad icons, two, four and seven bolts, three-digit scores, 12 rows and long names (`v3_19` to `v3_24` and `v3_16`; bolts, scores and names forced by the test). Pad icons came from a simulated stick, not a real pad.

### 22 December 2026: Richard's second playtest, the flat map (fixes tested by script only)

| Finding | Fix |
|---|---|
| Too flat: everyone goes for the one middle platform | Three hills of different heights, six knolls, four pay bands ([Peaks rework](#peaks-rework-22-december-2026-as-built)) |
| The flat floor has no point: no pay, and the rod is struck there too | Flat ground cut from about three quarters of the floor to 22% (rim and lift pads). **Not changed:** the highest ball is still struck wherever it stands. Open for Richard: make ground below the first band safe from bolts? |
| Jagged patches on the lift shaft walls; warning ring buried in the wall | Shaft cut 6 cm wider than its liner; ring sized to the lift top |
| Boost ring filled its middle when ready | `WBP_HudRing` keeps the middle empty: a full ring is ready |

**Script results** (`Tools/mp_test/lightning_peaks.py`, host and one client, one process, 52 s):

- The host rolled straight from its spawn to the summit in 6.9 s, the client to the west hill top in 11.2 s (both were struck on the way in later legs). No ball got stuck on a slope.
- Pay seen: 4 a second on the summit, 3 on the west hill. The bowl floor read 193 below the floor; a client rode a lift from 106 below to 738 above.
- 8 strikes in the run, no Blueprint runtime errors. Captures in `Saved/LightningRod/peaks/`.

**Not done:** hand play; more than 2 players; lag; showdowns and the board; whether three hills keep 8 to 12 players apart; the follow camera on the far side of a hill.

**Learned:**

- In a game about relative height, flat ground is dead ground. Build slopes so every spot has its own height, and paint height as contour bands so pay reads at a glance.
- One sculpted mesh made from a height function (`olympus_peaks.height`) is easier to retune than a kit of drums and ramps: move a peak in the list and rebuild. Give the map builder the same function (`height_ue`) for spawn heights.
- Cut colour boundaries into the mesh along the contours (`bmesh.ops.bisect_plane` at each level): the facets stay low-poly and the bands stay crisp.
- A hill cut off by a multiplied rim fade becomes a cliff. Cap the ground with a slope down to the rim (`RIM_SLOPE`) instead, and cut a bowl as a cone pit (`min`) for the same reason.

### 22 December 2026: Richard, two players (hand-played)

| Finding | Cause | Fix (tested by script only) |
|---|---|---|
| The bolt didn't land when the bar filled | A random hold of 0 to `HoldMax` s sat at a full bar; the bar replicated at 10 Hz | Hold folded into the charge; bar and bolt run from replicated server-clock times (see Networking) |
| With two players both were struck | Bolts = per-player count + late extras, no cap | Capped at half the players, at least 1 (see Player counts) |
| A hit had little impact; the other player couldn't tell who was struck | The bolt was replicated and 0.6 s long; the server-side pop never reached a remote victim | Local bolt per machine with flash, scorch, shock ring, 1 s stun with circling sparks, camera punch, sounds, "STRUCK!" and "ZAP!" pops |
| Few heights, one shallow low | | Five tiers: bowls, floor, terrace, dome, lifts (see Arena) |
| Wanted moving platforms | | Two lifts on a telegraphed 18 s cycle |

**Script results** (`Tools/mp_test/lightning_rework.py`, listen server in one process, full 60 s rounds):

- 2 players, no lag: 10 to 11 strikes, each with exactly 1 target, including the last 15 s. The bolt fired 0 to 33 ms after `StrikeAt` on host and client (one frame), with the bar at 0.985 to 1.0 on the frame before. Pops on both machines every strike; the stun was set on the host within a frame.
- 2 players, 150 ms lag: the same (0 to 29 ms, bar 0.988 to 1.0). The host and a client each rode a lift through whole cycles (top 1680 to 2620): ball centre stayed 27 to 43 above the lift top on its owner, never fell through. One correction episode (4 frames, up to 64 cm) when a ball left lift 1 in the air.
- 6 players, no lag: every strike 2 or 3 targets with a cap of 3, fired within a frame on all six machines, pops on all six. Lift heights matched between host and clients to within 39 cm (8.6 mean) at one frame in six windows.
- No Blueprint runtime errors after the fix below. Captures in `Saved/LightningRod/rework/` (`arena_pie.png`, `strike_host.png`, `strike_world_after.png`, `lift_pie.png`).

**Bugs found while testing, fixed:** `PickRods` kept a ball that had respawned (pending kill) in its shuffled order and spammed runtime errors; it now skips invalid entries and adds newly spawned balls. The scorch trace hit the struck ball itself and stuck the scorch to it, filling the victim's camera; the trace now ignores the target.

**Not done:** feel (stun length, knock-back 1600/600, the lock lead), the new sounds (`S_Storm_Zap`, `S_Storm_Lock`, `S_Olympus_LiftWarn`, made by `Tools/audio/make_storm_audio.py --new`) and the lift timing are unheard and unplayed by hand. Not run through showdowns or the board. Boost is not blocked during the stun. Real two-machine play not tried.

**Learned:**

- Draw a countdown and fire its payoff from replicated *times* on the server clock, never from a replicated progress value; a 10 Hz float steps and arrives late.
- Choose who is hit a little before the strike (`LockLead`) and send that list; each machine then shows the same victim at the same moment.
- Spawn purely visual actors on each machine from a replicated sequence number instead of replicating them.
- `BP_Minigame_PC.Pop` only shows on the machine it runs on: call it where the player is local, not on the host.
- A trace down from a ball hits the ball first; pass it in `ActorsToIgnore`.
