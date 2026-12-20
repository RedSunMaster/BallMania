# Crate Expectations

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#17-crate-expectations); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Climb the crates the crane drops, stay above the tide, and don't be under the next one |
| Three words | Climb the crates |
| Format | Free-for-all, score by height on a timer, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. A fixed camera and up to about 60 crate actors. Uses the zone pay helper, fun log and per-player pop from Lightning Rod, and head-count scaling and the telegraph kit from High and Dry |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/CrateExpectations` |
| Theme | A stone dry dock flooding through its gates: a yellow gantry crane, wooden crates, painted height bands on the walls, a harbour behind |

## Rules

1. Balls start on the dry floor of the dock (12 `BP_MinigameSpawn` markers), among a starting layout of crate stacks.
2. **Crates** sit on a grid of 150 cells. A crate is 150 x 150 and 160 tall, so a stack of k crates has its top at 160k. One jump (about 250) climbs one crate; two crates (320) can't be climbed in one jump, even with the 45 step height. A tower top holds two balls comfortably and three only in a line.
3. **Height pays.** Every 1 s the host pays each ball by the **level it last stood on**: level = round((last ground height - floor) / 160), pay = min(level, `PayCap` 5). A jump doesn't count: you are paid for where you stand, not where you fly.
4. **The crane drops crates:**
   - First drop lands at `FirstDropAt` (4 s), then one drop every `DropEvery` (3 s).
   - Each drop is `PerPlayers(6)` crates: 1 for 2 to 6 players, 2 for 7 to 12.
   - Each crate's cell is marked by a striped square telegraph on top of that cell's stack for `TelegraphSeconds` (1.5 s) while the crane swings over it. The crate falls in the last 0.4 s and lands on the stack.
   - Several crates in one drop land 0.6 s apart.
5. **Where the crane aims:**
   - Every eligible cell is scored: for each ball within two cells (on both axes), 1 + that ball's level; +2 more for each ball standing on the cell itself; then times a random 0.8 to 1.2. The best cell wins. So the crane goes where the crowd is, and where the high balls are.
   - With chance `RandomDrop` (0.25) it picks instead a random eligible cell next to an existing stack, to grow new routes.
   - **Eligible:** no crate already falling there; the new height is at most `MaxLevel` (6); and the new height is at most one more than the tallest of its four neighbours (the floor counts as 0). The last rule keeps every tower climbable: no spikes.
   - Extra crates in one drop pick the next best cells at least two cells from the first.
6. **Bonk:** 0.1 s before a crate lands, the host launches every ball standing in that cell's column (centre within 95 of the cell centre on both axes, below the new top plus 60) out from the cell centre (`BonkOut` 700, `BonkUp` 450). The crate's collision turns on `CollideDelay` (0.25 s) after landing, on every machine. Being bonked costs no points, only your perch, and the crate makes that tower taller for whoever climbs it next.
7. **The tide:**
   - The water starts at 40 below the floor.
   - From `TideStartAt` (10 s) it rises at `TideRate` (6 a second), and from `FastAt` (45 s) at `TideRateFast` (9 a second): about 25 at 21 s, 170 at 45 s, 290 at 58 s.
   - So the floor floods at about 22 s, and level-1 tops at about 47 s.
8. **Splash:** a ball whose centre is more than 5 below the water is out. It splashes and is hidden. After `DrownSeconds` (2) the crane's hook lowers it onto the lowest dry tower top with no ball within 100 of its centre (dry = top at least 30 above the water). If none is free, it goes on the lowest dry top anyway. It earns nothing while out.
9. **The last 15 s:** from `FastAt` (45 s) the tide speeds up, drops come every `DropEveryFast` (2.5 s), and each drop has one more crate.
10. **The horn:** at `FinalAt` (58 s) every ball freezes. The highest ball (by last ground height; balls within 20 share it) earns `HornBonus` (10). The finale camera swoops to it (`FinalePoint`), `bFinale` clears at 59.5 and the Timer ends the game at 60.
11. **Nobody falls out.** The dock walls are solid, with invisible Pawn-only walls (2000 high) in front of them. The water is the only way to lose time.

Changes from the ideas doc:

- The horn bonus is 10, not 5, because the top level already pays 5 a second, so 5 would be one second's worth.
- Pay is by the level you last stood on, not the band your centre is level with, so jumping on the floor doesn't earn the first band.
- The "one higher than a neighbour" rule is added so the crane can't build towers nobody can climb.
- Crates per drop scale with players to keep the total near the ideas doc's 60.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the dock, the painted bands and the crane; the crane drops one crate onto an empty corner during the countdown, so the striped shadow is learned before play |
| 0 to 10 s | Dry floor. Everyone climbs the starting stacks; the first drops land in the crowd |
| 10 s | "TIDE'S COMING IN!": water pours through the gates |
| About 22 s | The floor floods. From here, the floor is out |
| 22 to 45 s | Climbing, bonks, splashes, hook returns; towers grow where the crowd is |
| 45 s | "FASTER TIDE!" Drops every 2.5 s with an extra crate; the music switches to its intense version |
| About 47 s | Level-1 tops flood |
| 58 s | The horn: freeze, highest ball +10, finale camera |
| 60 s | Results by score |

## Tuning

All on `BP_MG_CrateExpectations_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `PayCap` | 5 | Reward the very top more | Calm the leader's lead |
| `FirstDropAt`, `DropEvery`, `DropEveryFast` | 4, 3, 2.5 | Fewer crates (if the dock clogs) | More crates (if there are too few dry tops late on) |
| `TelegraphSeconds` | 1.5 | Easier to dodge a bonk | Harder |
| `RandomDrop` | 0.25 | More new routes, a less predictable crane | A crane that always hunts the crowd |
| `MaxLevel` | 6 | Taller towers | |
| `BonkOut`, `BonkUp` | 700, 450 | Bonks throw further (often into the water) | Bonks drop you a level or two |
| `TideStartAt`, `TideRate`, `TideRateFast` | 10, 6, 9 | Sooner or faster pressure to climb | More time on the floor |
| `DrownSeconds` | 2 | | Quicker return |
| `HornBonus` | 10 | Make the last climb matter more | |
| `FinalAt` | 58 | | |
| `BumpScale` | 0.8 | Tops change hands more | Tops are easier to hold |

## Player counts

| Players | Dock | Crates per drop (last 15 s) | Starting crates | About total | Notes |
|---|---|---|---|---|---|
| 2 | Small, 8 x 8 cells (12 m) | 1 (2) | 12 | 38 | A climbing duel. The crane hunts the higher ball, so the leader is the one being bonked. No AI |
| 3 to 4 | Small | 1 (2) | 12 | 38 | Two to a top: someone is always pushed down |
| 5 to 6 | Small | 1 (2) | 12 | 38 | Crowded; check enough dry tops at 50 s |
| 7 to 12 | Large, 10 x 10 cells (15 m) (`BP_ArenaExtension`, `MinPlayers` 7) | 2 (3) | 16 | 62 | Two crates a drop; the ideas doc's load check applies here |

The crate count per drop comes from `PerPlayers(6)` on `PlayersAtStart`.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". If the Score module doesn't share places on a tie, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_CE_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 600 | Tops are 150 across: a little slower helps stop on one |
| `JumpZ` | 0 (keep 700) | Apex about 250: one crate (160) yes, two (320) no |
| `bCanBoost` | on, "BOOST" | Ram a rival off a top, or cross a gap between towers |
| `BoostPower` | 2.5 | Gentler than default: a full boost would fly off any top |
| `bCanDraft`, `bSlopeSpeed` | off | |

Movement is relative to the fixed camera (below), so up on the stick is always into the dock.

`BumpScale` on the game mode: 0.8.

## Arena

Units are cm, relative to the dock floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the centre of the floor. The camera looks from -Y. `ViewScale` 1.3.

```
          side view from the camera (not to scale)
   wall bands  6 |                                   | gold
   (every 160) 5 |         [ ]                       | pink
               4 |      [ ][ ]      [ ]               | purple
               3 |      [ ][ ][ ]   [ ][ ]            | yellow
               2 |   [ ][ ][ ][ ][ ][ ][ ]   [ ]      | mint
               1 |~~~[ ][ ][ ][ ][ ][ ][ ][ ][ ]~~~~~~| pale blue
   floor       0 |___________________________________| water rising
```

- **Floor:** flat stone, a 10 x 10 grid of 150 cells (1500 square) for 7 to 12 players. For 2 to 6, invisible walls (`NoExtensionWall`) close it to the middle 8 x 8 (1200 square), and the crane only aims inside that.
- **Walls:** the dock's stone walls stand at the edge of the large grid, 1200 tall, with height bands painted every 160 (one per crate level) and the level numbers 1 to 6 on them. Invisible Pawn-only walls, 2000 high, stand just in front. A ball can't climb out: the bands are paint.
- **Dock gates** in the +X wall, as scenery: water spouts through them from 10 s.
- **Starting layouts:** four hand-made layouts in `StartLayouts` (cell and height lists), one picked at random each round. Each has two or three staircases (heights 1, 2, 3 in a row) and a few single crates, 12 crates for the small dock and 16 for the large. No crate within one cell of a spawn marker.
- **Spawn markers:** spread over the floor clear of the starting crates, 92 above the floor.
- **Jump checks:**
  - Floor to level 1 (160): yes. Level k to k+1: yes. Two levels at once (320): no.
  - A jump crosses about 1000 flat, so a ball can jump from one tower to another of the same height up to about six cells away. That is fine: it is the skill route, and a miss drops it to the water.
  - The arena is vertical, so the playbook's "floor twice the jump's reach" check is met by height, not width.
- **Gaps:** cells touch, so towers side by side have no gaps. The eligibility rule keeps a staircase next to every tower.
- **The crane:** a gantry on rails along the tops of the two side walls (y +-850 large, the same rails for small), a beam across Y at 1400 above the floor, and a trolley and hook on the beam. It is cosmetic: it is posed on every machine from the replicated target cell and the server clock.
- **Fixed camera:** outside the -Y wall, 1800 above the floor and 1700 out from the wall, looking at the floor centre 300 up (pitch about -45). The crane's beam runs away from the camera, so it covers only a thin strip. Check the framing with captures for both dock sizes and with a six-high tower nearest the camera.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_CrateExpectations_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer, plus `BP_MGModule_ZonePay`) | Tune variables; `StartLayouts`, `Heights` (per cell, host); `OnPlayersKnown` (dock size, crates per drop, layout), `DropTick` (schedules drops), `PickCells`, `DropCrate(Cell)`, `Bonk(Cell)`, `TideTick` (0.1 s: splashes), `Splash(Ball)`, `ReturnBall(Ball)`, `StartFinale`, `FinaleEnd`, `ResetArena` (destroys crates); game-state class `BP_CE_GS`, controller `BP_CE_PC`, pawn `BP_CE_Ball` |
| `BP_CE_GS` | `BP_Minigame_GS` | Replicated: `TideStartAt`, `FastAt` (the water's height is computed from these and the server clock on every machine), `CraneTarget`, `CraneMoveAt` |
| `BP_CE_PC` | `BP_Minigame_PC` | Movement defaults; the fixed camera (`ChooseView`, a view mode of its own, `SetViewTargetWithBlend` whenever the target isn't `Cam`); creates `WBP_CE_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_CE_Ball` | `BP_Character` | Replicated `bOut`; `LastGroundZ` (host, updated while walking); the "your ball" ring and arrow, shown only on the owning machine |
| `BP_CE_Crate` | Actor, replicated, spawned per crate | Expose on spawn: `Cell`, `Level`, `LandAt`. Every machine poses it (hanging from the hook, then falling the last 0.4 s) from the server clock, and turns its box collision (148 x 148 x 160) on at `LandAt` + `CollideDelay`. It never moves after landing. The band on its top edge shows its level |
| `BP_CE_Crane` | Actor, placed | Gantry, trolley, hook and cable as separate meshes, eased toward `CraneTarget` on every machine by a timeline; no collision |
| `BP_CE_Water` | Actor, placed | The water plane, posed on every machine from the tide variables; no collision |
| `WBP_CE_HUD` | UserWidget | See UI |
| `DA_MG_CrateExpectations` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

Shared pieces used (see the [playbook](README.md#shared-pieces)); build them as their specs describe if they aren't there yet:

- **Zone pay helper** ([lightning-rod.md](lightning-rod.md#blueprints)), `BP_MGModule_ZonePay` in Height mode, bands (`MinZ`, `Pay`) = (140, 1), (300, 2), (460, 3), (620, 4), (780, 5), measured from the floor. This game needs one addition to it: a `HeightSource` setting, ball centre (Lightning Rod) or last ground height (here), read from a `LastGroundZ` on the ball. Add it to the module, not to this game, and skip balls that are out.
- **Telegraph kit** ([high-and-dry.md](high-and-dry.md#blueprints)), `Shape` 2 (striped square), `Size` 75, on top of the target stack, `Lead` = `TelegraphSeconds`, no horn.
- **Head-count scaling** ([high-and-dry.md](high-and-dry.md#blueprints)): `PerPlayers(6)` for crates per drop; `OnPlayersKnown` for the dock size and layout.
- **Fun log** ([lightning-rod.md](lightning-rod.md#blueprints)). Events: `score`, `lead`, `level` (once a second: value = level), `drop` (value = level built), `bonk` (value = level knocked off), `splash`, `back`, `drytops` (once a second: dry tops with no ball).
- **Per-player pop**, for "BONKED!", "SPLASH!" and "+10 HIGHEST!".

## Networking

- The host decides pay, crane targets, bonks, splashes and returns, all by position and height on timers. Nothing is judged on a client.
- **No collision ever moves.** A falling crate has no collision; it is drawn from the server clock. Its collision turns on at a set server time after the host has launched everyone out of its column, on every machine at once. A crate never moves after that. This is the "crates land on grid cells so they rest in the same place on every machine" from the ideas doc.
- **The water is not collision.** It is a plane posed from `TideStartAt`, `FastAt` and the server clock; the host checks heights against the same formula.
- **Bonks** use `LaunchCharacter` through the shared path, so `TrustUntil` covers them. Hook returns teleport the ball: set `TrustUntil` there too.
- **Risk:** a client ball that rolls into a cell in the 0.1 s between the bonk and the collision turning on could end up inside the box. Test it at 150 ms by rolling a client into a cell as a crate lands, and count `Server: Error for` lines. If it happens, have the host bonk again at the collision time, or raise `CollideDelay`.
- **Load:** up to about 62 replicated crates that never move. They are spawned once and replicate once: set their net update frequency low (1 a second) after landing, and turn off their tick once landed.
- `bOut` replicates on the ball; call `ForceNetUpdate` after changing it. `CraneTarget` replicates on the game state.

## UI

**Definition:**

- `DisplayName` CRATE EXPECTATIONS.
- `Tagline` "Climb the crates".
- `HowToPlay` "Climb the crates, stay dry!" (27 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` crane yellow (1.0, 0.62, 0.05).
- `Icon`: a stack of three crates over a wavy water line.

**How-to card:** the shared card, with jump and boost rows.

**HUD (`WBP_CE_HUD`, over the shared HUD):**

- **Level gauge**, down the right edge: a tall `WBP_Pill` with six band colours and numbers, a wavy water fill rising from the bottom, and a marker for your ball's level in your colour. It tells you at a glance how far above the water you are, which the fixed camera hides.
- **Your pay chip**, beside your score: "+3 a second" on that level's band colour, "+0" on Slate; a 6% pop when it changes. "OUT" on blue while you are out.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Your ball** (the fixed camera rule): a ring under your own ball and a down arrow 120 above it, in your colour with a white rim, on your screen only.
- **Crate levels:** each crate's top band is that level's colour, with its number stencilled on all four sides, matching the wall bands. Colour plus number, readable for colour-blind players.
- **Drop warning:** the striped square telegraph on top of the target stack, with the crane's hook swinging over it.
- **Numbers:** a white "+3" rises over each ball every 2 s (not every second: at 12 balls one a second is a blur), and a gold "+10" for the horn bonus.

**Per-player pops:**

- "BONKED!" (red).
- "SPLASH!" (blue), then "BACK IN!" (white) on return.
- "+10 HIGHEST!" (gold).

**Shouts** (one at a time, so only for global moments): "TIDE'S COMING IN!" at 10 s, "FASTER TIDE!" at 45 s, "`NAME` IS HIGHEST!" at 58 s.

**Camera:** the fixed three-quarter camera (see Arena) for play. The shared intro and the finale still sweep in.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/drydock.py`; the dock pieces from `Tools/blender/assets/dock.py` are reused. Import with `Tools/crate_expectations_import.py`; map with `Tools/crate_expectations_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Dock_Crate` (existing) | 1.3 m crate, scaled (1.154, 1.154, 1.231) in the Blueprint to 1.5 x 1.5 x 1.6 m. Origin at its foot | `Wood` (`MI_Kit_DockWoodLight`), `Frame` (`MI_Kit_DockWoodDark`) | None (the Blueprint's box collides) |
| `SM_DryDock_CrateBand1` to `_CrateBand6` | A square band 1.52 m across and 0.25 m tall that wraps the top edge of a crate, with the level number stencilled on all four sides. Origin at the band's top centre | `Band` (level 1 to 5: `MI_Kit_DryDockBand1` to `5`; level 6: `MI_Kit_Gold`), `Number` (`MI_Kit_MilkWhite`) | None |
| `SM_DryDock_Floor` | 16 x 16 m of stone slabs with two drain grates, 1 m thick. Origin at the centre of the top | `Stone` (`MI_Kit_DryDockStone`), `Wet` (`MI_Kit_DryDockStoneDark`), `Iron` (`MI_Kit_Iron`) | One flat box |
| `SM_DryDock_Wall` | Wall section 4 m long, 12 m tall, stepped stone courses, with bands painted every 1.6 m from 0 to 9.6 m. Origin at the bottom centre of the inner face | `Stone`, `StoneDark`, `Band1` to `Band5`, `BandTop` (`MI_Kit_Gold`) | None (invisible walls) |
| `SM_DryDock_WallNumbered` | The same with the numbers 1 to 6 painted large in each band | As above, plus `Number` | None |
| `SM_DryDock_Corner` | Corner block joining two walls, 2 x 2 m, 12 m tall. Origin at the bottom inner corner | `Stone`, `StoneDark` | None |
| `SM_DryDock_Gate` | Pair of wooden mitre gates, 15 m wide, 12 m tall, iron straps, water spouting through the seams. Origin at the bottom centre | `Wood` (`MI_Kit_DockWoodDark`), `Iron`, `Water` (`MI_Kit_DryDockWater`), `Foam` (`MI_Kit_Splash`; check it reads as foam) | None |
| `SM_DryDock_Water` | Faceted water sheet, 20 x 20 m, a few ripple facets. Origin at the centre | `Water` | None |
| `SM_DryDock_Rail` | Crane rail on a sleeper, 4 m along X. Origin at the centre of its base | `Iron` | None |
| `SM_DryDock_CraneLeg` | Gantry leg, an A-frame 14 m tall with a wheeled bogie. Origin at the bogie's base centre | `Crane` (`MI_Kit_DryDockCrane`), `Hazard` (`MI_Kit_DryDockHazard`), `Iron` | None |
| `SM_DryDock_CraneBeam` | Box girder 20 m along Y, 1.2 m deep, hazard stripes at the ends. Origin at its centre | `Crane`, `Hazard` | None |
| `SM_DryDock_Trolley` | Trolley with a winch drum, 2 m. Origin at the bottom centre | `Crane`, `Iron` | None |
| `SM_DryDock_Hook` | Hook block with a four-chain spreader that holds a crate, 1.6 m across. Origin at its top | `Iron`, `Crane` | None |
| `SM_DryDock_Cable` | Cable 1 m long along -Z, scaled on Z to length. Origin at its top | `Iron` | None |
| `SM_DryDock_Bollard` | Quay bollard, 0.6 m. Scenery on the wall tops. Origin at its foot | `Iron` | None |
| `SM_DryDock_Shed` | Harbour shed, 10 x 6 m, 6 m tall, corrugated roof. Scenery beyond the walls. Origin at its foot | `Wood`, `Roof` (`MI_Kit_DuelBlue`), `Stone` | None |
| `SM_Marker_YouRing` | Flat ring, 0.7 m across, 6 cm band, 2 cm thick. Origin at its centre. For any fixed-camera game | `Ring` (`MI_Kit_MilkWhite`; tinted to the player's colour at run time) | None |
| `SM_Marker_YouArrow` | Down arrow, 0.4 m tall, 0.1 m thick. Origin at its tip | `Ring` | None |

On the wall tops, scatter the existing `SM_Dock_Barrel`, `SM_Dock_Crate` and `SM_Dock_Rail` as quay dressing, and `SM_Dock_Mast` beyond the gates for a moored ship's masts. Lone flat faces (the stencils, the marker ring) must use `Mesh.one_sided`.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_DryDockStone` | Pale grey stone (0.6, 0.58, 0.55) | `Variation` 0.15, emissive 0.12 (the walls face away from the sun on one side) |
| `MI_Kit_DryDockStoneDark` | Wet stone (0.32, 0.31, 0.3) | |
| `MI_Kit_DryDockWater` | Harbour green (0.06, 0.3, 0.38) | Roughness 0.4 |
| `MI_Kit_DryDockCrane` | Crane yellow (1.0, 0.62, 0.05) | |
| `MI_Kit_DryDockHazard` | Near black (0.04, 0.04, 0.05) | |
| `MI_Kit_DryDockBand1` | Pale blue (0.4, 0.65, 0.95) | Emissive 0.2, so the bands read from the high camera |
| `MI_Kit_DryDockBand2` | Mint (0.3, 0.85, 0.55) | Emissive 0.2 |
| `MI_Kit_DryDockBand3` | Yellow (1.0, 0.85, 0.2) | Emissive 0.2 |
| `MI_Kit_DryDockBand4` | Purple (0.6, 0.35, 0.95) | Emissive 0.2 |
| `MI_Kit_DryDockBand5` | Pink (1.0, 0.3, 0.55) | Emissive 0.2 |

Level 6 uses the existing `MI_Kit_Gold`. The band colours avoid orange and red, which mean "will break" and "hazard".

**Map** (`Tools/crate_expectations_build.py`, safe to rerun):

- floor, walls and corners for the large dock, the gates, the water, rails, crane;
- invisible walls for the large dock and the small one (`NoExtensionWall`), a `BP_ArenaExtension` with `MinPlayers` 7;
- 12 spawn markers on the floor, the fixed camera point;
- quay dressing, sheds, a harbour sea beyond the gates, a bright afternoon sky.

Add a `Gallery/DryDock` group to `KitGallery`, with a crate stacked to level 6 showing every band.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_DryDock_Winch` | New, about 1.5 s, chain rattle and winch whine | The drop warning: plays with each telegraph, from the crane. It must be heard |
| `S_DryDock_Thud` | New | A crate landing: a heavy wooden thump |
| `S_DryDock_Bonk` | New | A ball bonked: a comic hollow knock |
| `S_DryDock_Siren` | New, about 2 s | "FASTER TIDE!" at 45 s |
| `S_DryDock_Water` | New, 10 s loop | Water pouring and rising; louder as the tide rises |
| `S_DryDock_Harbour` | New, 20 s loop | Ambient: gulls, creaks, distant bell |
| `S_Music_DryDock`, `S_Music_DryDockIntense` | New, 38 s loops | Music; intense from 45 s |
| `S_Splash` | Existing | A ball going out |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_drydock_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. The crane is the comeback: the highest balls are bonked often enough that the lead changes.
2. Players read the striped square from the fixed camera, and either dodge or stand beside it to climb the new crate.
3. The tide forces climbing: nobody can do well on the floor or the first level late in the round.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Bonks on the round's highest ball, against the average ball | 1.5 to 3 times | Under 1: the crane doesn't hunt the lead; lower `RandomDrop`. Over 5: leading is hopeless; raise `TelegraphSeconds` |
| Share of the round a trying player spends out | Under 15% | Over 25%: the tide is too fast or there are too few tops; lower `TideRate` |
| Dry tops with no ball at 50 s, per player | 0.6 or more | Under 0.4: lower `DropEvery` |
| Leader at 45 s (75%) still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |
| Crates alive at the end | Under 65 | Over 75: check frame time and lower the drop rate |

**Lazy tests:**

- STAND STILL on the floor: out at about 22 s, put back on a low top, out again at about 47 s. It must finish last. If the free lift onto a top beats WANDER, return splashed balls to the lowest dry top furthest from the crowd, or for 3 s on the wall top first.
- Jumping on the spot mustn't earn more than standing (pay is by where you stood).
- Holding boost on a top mustn't win: it flies off.
- Hiding in a corner: the crane doesn't build there, the water takes it. It mustn't win.

**Kill criteria:** after two rounds of tuning (`DropEvery` 2 to 4, `TideRate` 4 to 8, `RandomDrop`), either the highest ball can't be shifted (leader at 75% wins over 75% of rounds), or players can't tell where a crate will land from the fixed camera (bonks they say they didn't see coming). Then rework (a high follow camera, or crates that land only on the lowest stacks) or drop the game.

**Script scenario:** `Tools/mp_test/crate_expectations_drop.py`, with 3 windows. Add a dev-only Tune variable `ForceCell` (-1 off) so a scenario can choose the crane's target.

1. Hold the start, then release it. Put the host's ball on top of a level-2 stack and force the next drop onto that cell. Put client 1 on the cell next to it.
2. Check:
   - the host is bonked on every machine;
   - the new crate is at the same cell and level 3 on every machine, with no ball inside its box;
   - client 1 is untouched.
3. Leave client 2 on the floor until the tide takes it. Check it splashes and returns onto a dry top on every machine, and that its score didn't rise while out.
4. Read every player's score on every machine after 5 s of pay: they match.
5. Repeat at 150 ms of lag. Count `Server: Error for` lines during the bonk, the return and client 1 rolling into the cell as the crate lands (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Crate Expectations to the board with Tools/board.py (status Ready to build, priority
Medium, pitch "Climb the crates"). In its body link docs/minigames/crate-expectations.md. Don't change any other
card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Crate Expectations grey-box from docs/minigames/crate-expectations.md, following
docs/minigames/README.md (stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("CrateExpectations", "CRATE EXPECTATIONS", modules ["Score", "Timer"]).
- Build the dock only from engine cubes, planes and existing kit pieces at the sizes in the Arena section
  (crates as 150 x 150 x 160 cubes or the scaled SM_Dock_Crate, walls with painted-band cubes, a plane for the
  water, the crane as cubes), with invisible walls, 12 spawn markers and the fixed camera point, from a
  rerunnable Tools/crate_expectations_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_CE_GS,
  BP_CE_PC (with the fixed camera), BP_CE_Ball, BP_CE_Crate, BP_CE_Crane and BP_CE_Water (placeholders).
- It needs the zone pay helper, fun log and per-player pop from docs/minigames/lightning-rod.md and the
  head-count scaling and telegraph kit from docs/minigames/high-and-dry.md. Build any that aren't there yet as
  those specs describe, and add the HeightSource setting to the zone pay helper.
- Use only the shared HUD, a plain text level readout, and an engine-shape ring over your own ball for now.
- Fill DA_MG_CrateExpectations and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table, with the crate count and frame time at the end of a
round with BIG ARENA on. Stop there if it fails. Save as you go. Restart the editor before trusting a play
test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Crate Expectations (docs/minigames/crate-expectations.md, Networking and Fun test sections).
Write Tools/mp_test/crate_expectations_drop.py as the spec describes and run it with 3 windows at 0 and 150 ms
of lag. Check every drop, bonk, splash, return and pay tick from the client side as well as the host, and
roll a client into a cell as a crate lands. Fix what fails, then record results and lessons in the spec and
in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Crate Expectations HUD from the UI section of docs/minigames/crate-expectations.md and the UI style
in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the level gauge,
pay chip, your-ball ring and arrow, and the crate level bands, shown over a screenshot of the grey-box from the
fixed camera at 8 balls, and stop for me to pick.
After I pick: build WBP_CE_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), the
your-ball marker, the numbers over balls and the pops. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Crate Expectations art from the Art section of docs/minigames/crate-expectations.md, following
docs/art-kit.md. Write Tools/blender/assets/drydock.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, collision as listed: none of these pieces collide; the crate Blueprint and invisible walls do),
build it with build_kit.py, import with a new Tools/crate_expectations_import.py (Nanite off, materials from
manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add a
Gallery/DryDock group to KitGallery with a crate stack showing every band. Show me captures of each piece in
the lit gallery and from the fixed camera's angle, and stop for my review before placing anything. After I
approve, switch Tools/crate_expectations_build.py and BP_CE_Crate from grey-box to the real pieces (reusing
SM_Dock_Crate), set the sky and lighting, and check the intro sweep with captures along its path.
```

**Stage 5: sound**

```
Make the Crate Expectations sounds from the Sound section of docs/minigames/crate-expectations.md with a new
Tools/audio/make_drydock_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the winch with each drop telegraph, the thud and bonk on landing, the siren and intense music at
45 s, the water loop getting louder with the tide, and the harbour loop. Tell me which ones I need to listen
to.
```

**Stage 6: playtest and docs**

```
Crate Expectations has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; zone pay helper has `HeightSource`
- [ ] Fun gate passed (numbers recorded below), including the crate count and frame time at 12
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from bonks, landings or returns
- [ ] HUD mock-up picked; HUD, your-ball marker and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Fixed camera or a high follow camera? The ideas doc says fixed; a tall tower near the camera may hide balls behind it. Try both at the grey-box and keep the one where players can read the drops.
- Should crates nearest the camera fade when they hide the local ball? `M_Kit_Master` is opaque, so it would need a masked variant.
- Is `PayCap` 5 too steep a slope between levels? Pay 1, 1, 2, 2, 3 would make the crane's targeting matter less.
- Does the Score module share places on a tie?

## Playtest notes

None yet.
