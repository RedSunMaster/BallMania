# Crate Expectations

**Status:** built 25 December 2026, enabled (Richard, 25 December 2026), tested by script only (host and one client at 0 and 150 ms): see [playtest notes](#playtest-notes). Hand-played by Richard once (25 December 2026), then [changed](#calmer-end-no-double-25-december-2026-tested-by-script-only); the changed end is not hand-played yet. From [minigame-ideas.md](../minigame-ideas.md#17-crate-expectations); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | The crane drops gold crates: hold the top of one to crack it, but don't be under it when it lands |
| Three words | Crack the crates |
| Format | Free-for-all, crates cracked on a timer, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. A fixed camera and up to about 75 crate actors. Settles who holds a lid the way Hey Presto settles a light |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/CrateExpectations` |
| Theme | A stone dry dock flooding through its gates: a yellow gantry crane, wooden crates, a harbour behind |

## Rules

1. Balls start on the dry floor round the edge of the dock (12 `BP_MinigameSpawn` markers), among a starting layout of plain crate stacks.
2. **Crates** sit on a grid of 150 cells. A crate is 150 x 150 and 160 tall, so a stack of k crates has its top at 160k. One jump (about 250) climbs one crate; two crates (320) can't be climbed in one jump, even with the 45 step height. A tower top holds two balls comfortably and three only in a line.
3. **Gold lids.** Every crate the crane drops lands with a gold lid showing its points: its level, 1 to 5. Starting crates have none and pay nothing.
4. **Cracking.** The first ball standing on the lid holds it, and the lid fills in that ball's colour. Hold it for `CrackTime` (1.2 s) and it bursts open: the holder scores the number on it, and the crate stays as a plain step.
   - Knock the holder off, or have it jump or roll off for more than `HoldGrace` (0.25 s), and the lid empties. The next ball on it starts from nothing.
   - A second ball on the same lid doesn't stop or slow the holder. It has to shove the holder off. If the holder goes and another ball is already on top, that one holds it next.
   - Being high pays nothing. Only cracking pays.
   - An uncracked lid stays gold until the tide covers it, or until the crane drops another crate on it (allowed after `LidLife`, 10 s).
5. **The crane drops crates:**
   - One demo crate worth 1 lands in the middle (`DemoCell`) during the countdown. It is a real one: the round opens with a dash for it.
   - First drop lands at `FirstDropAt` (4 s), then one drop every `DropEvery` (3 s) to the last at 55 s. From `FastAt` (45 s) the beat is `DropEveryFast`, now also 3 s.
   - Crates per drop by players at the start (`DropCounts`): 1 for 2 players, 2 for 3 to 6, 3 for 7 to 12. With three or more balls there are always at least two lids to go for.
   - Each target cell shows a red and white striped square on top of its stack for `TelegraphSeconds` (2.0 s), with the points it will be worth, while the crane swings over it. The crate falls in the last `FallSeconds` (0.45 s).
   - Several crates in one drop land 0.6 s apart and at least 4 cells apart, so the crowd splits.
6. **Where the crane aims.** At cells people can fight over, never simply at the highest ball.
   - Each ball's arrival time = flat distance / 500 + 1.15 s for each level it must climb.
   - A cell qualifies if at least two balls can arrive within 4 s of the square appearing. The smallest gap between the first and second arrival wins, times a random 0.8 to 1.2. If none qualifies, the cell its second ball reaches soonest is used.
   - On every second drop, cells the score leader would reach first come last. That is the catch-up, and it needs no explaining.
   - Cells with two or more steps up to them are preferred, and cells next to a ball already standing at the new top's height are avoided.
   - **Eligible:** no crate already falling there; no lid younger than `LidLife`; the new height is at most `MaxLevel` (5); and the new height is at most one more than the tallest of its four neighbours (the floor counts as 0). The last rule keeps every tower climbable: no spikes. The crane also never closes in a cell so that a ball down there couldn't jump out, and the new top must stay dry for `DryFor` (4 s) after landing.
7. **Bonk.** When the crate starts to fall, every ball in that cell's column (centre within 75 of the cell centre on both axes, or within 105 if it is below the new top) is thrown out by an open side (`BonkOut` 500, `BonkUp` 450). Walled in on all four sides, it goes straight up (`BonkPop` 650) and lands on top. Jumping on the spot doesn't save it: you have to come from the side. A bonk costs no points, only your place.
8. **The tide:**
   - The water starts at 40 below the floor.
   - From `TideStartAt` (10 s) it rises at `TideRate` (6 a second), and from `FastAt` (45 s) at `TideRateFast` (14 a second): 170 at 45 s, 380 at 60 s.
   - So a ball on the floor splashes at about 22 s, on a level-1 top at about 46 s, and on a level-2 top at about 58 s. (At 12 a second level 2 would flood only as the game ends, and "FASTER TIDE!" would mean little.)
9. **Splash:** a ball whose centre is more than 5 below the water splashes and is hidden. After `DrownSeconds` (2) it drops in from 200 above onto a low dry top with no ball within 100 of its centre (dry = top at least 30 above the water), never onto a live gold lid or a striped square. If no such top turns up in two more seconds, it may share one beside another ball or, when there is no dry top at all, come back on a live lid that nobody holds, so a round can't end with everybody out. It keeps its points and loses only the time.
10. **The last 15 s:** from `FastAt` (45 s) the tide speeds up. The crane keeps its beat and its number of crates: drops land at 46, 49, 52 and 55 s. If the last drop runs out of cells, it may also land on lids nobody holds, oldest first and with the full 2 s warning, and "LAST CRATES!" is shouted only if at least one crate is coming.
11. **The last drop** (55 s) pays like any other. The Timer ends the game at 60. A lid that isn't cracked by then pays nothing. There is no freeze and no bonus for being highest.
12. **Nobody falls out.** The dock walls are solid, with invisible Pawn-only walls (2000 high) in front of them.

### Scoring, 25 December 2026

The first version paid every ball every second for its height, plus 10 to the highest at the end. That is the rule Richard removed from [Lightning Rod](lightning-rod.md): one player sits on top and the rest watch. Six replacements were compared by three independent agents, on paper only:

| Option | Verdict |
|---|---|
| **Crack the crate** (hold the lid for 1.2 s) | **Chosen.** Every drop is a fight. The square you must not be under is the square you want next |
| First touch claims the crate | Close second. A race with one winner and no fight, the fault Richard found in Mole in One: "only feels like first to get in the hole" |
| Crates turn your colour, counted at bells | Busy, but players paint in different corners and rarely meet; 12 colours are hard to tell apart |
| Crates burst into gold bars | Spreads players out, makes height pointless, and is messy to read and to send online |
| Height pays at five bells | Lightning Rod again |
| Last ball dry wins | High and Dry again, with players sat out |

Kept from the comparison: at least two lids from 3 players up, a longer warning (2 s, was 1.5), an aim that favours close races over the leader. The last drop paid double until 25 December 2026; Richard saw no need for it. An extra crate and double points through the whole last 15 s would have put about 70% of the points there.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the dock and the crane; the crane drops one gold crate in the middle during the countdown, so the striped square is learned before play |
| 0 to 10 s | Dry floor. Everyone climbs the starting stacks; the first gold crates land |
| 10 s | "TIDE'S COMING IN!": water pours through the gates |
| About 22 s | The floor floods. From here, the floor is out |
| 22 to 45 s | Climbing, shoving on lids, bonks, splashes, returns; towers grow where the fights are |
| 45 s | "FASTER TIDE!" Level-1 tops flood, and the music switches to its intense version |
| 53 s | "LAST CRATES!" as the last squares appear |
| 60 s | Results by score |

## Tuning

All on `BP_MG_CrateExpectations_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `CrackTime` | 1.2 s | More fighting over each lid; cracks get rare in a crowd | More of a race to be first |
| `HoldGrace` | 0.25 s | Small bounces don't lose the lid | Any slip loses it |
| `LidLife` | 10 s | Lids wait longer for somebody | The crane builds on them sooner |
| `FirstDropAt`, `DropEvery`, `DropEveryFast` | 4, 3, 3 | Fewer crates (if the dock clogs) | More crates (if there are too few dry tops late on) |
| `DropCounts` (2, 3 to 6, 7 to 12 players) | 1, 2, 3 | More lids at once, less fighting | A crowd on every lid |
| `TelegraphSeconds`, `FallSeconds` | 2.0, 0.45 | More balls arrive in time, easier to dodge | Only near balls compete |
| `MaxLevel` | 5 | Taller towers, bigger prizes up top | |
| `BonkOut`, `BonkUp` | 500, 450 | Bonks throw further (often into the water) | Bonks drop you a level or two |
| `TideStartAt`, `TideRate`, `TideRateFast` | 10, 6, 14 | Sooner or faster pressure to climb | More time on the floor |
| `DrownSeconds` | 2 | | Quicker return |
| `BumpScale` | 0.9 | Holders are knocked off more easily | Lids are easier to hold |

## Player counts

| Players | Dock | Crates per drop | Starting crates | About total | Notes |
|---|---|---|---|---|---|
| 2 | Small, 8 x 8 cells (12 m) | 1 | 12 | 30 | A duel over one lid at a time. No AI |
| 3 to 6 | Small | 2 | 12 | 48 | Two lids each drop, so a beaten ball has somewhere to go |
| 7 to 12 | Large, 10 x 10 cells (15 m) (`BP_ArenaExtension`, `MinPlayers` 7) | 3 | 16 | 70 | Up to four balls a lid. Hide crates that are fully under water |

The counts come from `DropCounts` and `PlayersAtStart`.

## Finishing order

The Score module ranks by total. Ties go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_CE_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 600 | Tops are 150 across: a little slower helps stop on one |
| `JumpZ` | 0 (keep 700) | Apex about 250: one crate (160) yes, two (320) no |
| `bCanBoost` | on, "BOOST" | Ram a rival off a top, or cross a gap between towers |
| `BoostPower` | 2.5 | Gentler than default: a full boost would fly off any top, but it still knocks a holder off |
| `bCanDraft`, `bSlopeSpeed` | off | |

Movement is relative to the fixed camera (below), so up on the stick is always into the dock.

`BumpScale` on the game mode: 0.9, so a ram clears a 150 top.

## Arena

Units are cm, relative to the dock floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the centre of the floor. The camera looks from -Y. `ViewScale` 1.3.



- **Floor:** flat stone, a 10 x 10 grid of 150 cells (1500 square) for 7 to 12 players. For 2 to 6, invisible walls (`NoExtensionWall`) close it to the middle 8 x 8 (1200 square), and the crane only aims inside that.
- **Walls:** the dock's stone walls stand at the edge of the large grid, 1200 tall, calm stone with a few thin painted lines and no numbers. Invisible Pawn-only walls, 2000 high, stand just in front. A ball can't climb out. The camera side has no visible wall.
- **Dock gates** in the +X wall, as scenery: water spouts through them from 10 s.
- **Starting layouts:** four hand-made layouts in `StartLayouts` (cell and height lists), one picked at random each round. Each has two or three staircases (heights 1, 2, 3 in a row) and a few single crates, 12 crates for the small dock and 16 for the large. They stand in the middle 4 x 4 cells, so there is always a free cell beside a spawn marker; only the large dock's four extra crates come closer, corner to corner.
- **Spawn markers:** round the edge of the small dock (balls are placed before the players are counted), 92 above the floor.
- **Jump checks:**
  - Floor to level 1 (160): yes. Level k to k+1: yes. Two levels at once (320): no.
  - A jump crosses about 1000 flat, so a ball can jump from one tower to another of the same height up to about six cells away. That is fine: it is the skill route, and a miss drops it to the water.
  - The arena is vertical, so the playbook's "floor twice the jump's reach" check is met by height, not width.
- **Gaps:** cells touch, so towers side by side have no gaps. The eligibility rule keeps a staircase next to every tower.
- **The crane:** a gantry on rails along the tops of the two side walls (y +-850 large, the same rails for small), a beam across Y at 1400 above the floor, and a trolley and hook on the beam. It is for show only: every machine works it out from the crates it knows about and the server clock.
- **Fixed camera:** 60 degrees down, from (0, -1287, 2667) to (0, 80, 300), for both docks. The first idea (45 degrees) hid 10 of 38 tower tops behind near towers; this hides 2 (Blender mock-up, 25 December 2026). The crane's frame would cross the picture, so during play only its hook, cable and shadow show. **How much fits:** the engine keeps the height of the view and works it out from `CamFov` and the camera's own shape, not the screen's. `ShapeSmall` (2.2) and `ShapeLarge` (1.6) on `BP_CE_PC` set that shape; lower shows more. The shared 2.35 cut off the large dock's front row and the top of its back row on every screen. A closer camera that drifts toward your ball was tried and dropped: it loses about 14 of 38 tops on average.

## Blueprints

As built, 25 December 2026. Everything is in `Minigames/CrateExpectations`.

| Blueprint | Job |
|---|---|
| `BP_MG_CrateExpectations_GM` (`BP_Minigame_GM`, modules Score and Timer) | Host: layouts, drops, aim, bonks, lids, splashes, returns. All tuning |
| `BP_CE_GS` (`BP_Minigame_GS`) | Replicated tide times, `Heights` (100 cells), `bLarge`. Water height and grid sums. `Moment`, one reliable multicast for bonk, splash, crack and back in |
| `BP_CE_Crate` (Actor, replicated) | One crate: stripes, fall, box, lid, fill, burst, foam. Ticks only while something happens |
| `BP_CE_Dock` (Actor, placed, local) | For show: the corrected clock (`Now`), crane, water, foam, two loops |
| `BP_CE_Ball` (`BP_Character`) | Which crate it stands on and since when (host), the message below, ring and arrow on your own ball |
| `BP_CE_PC` (`BP_Minigame_PC`) | Fixed camera (view mode 7), the way out of a crate, pops, HUD frame, music |
| `BP_CE_See` (`BP_SeeThroughView`, placed) | The shared [see-through window](../minigame-framework.md#see-through-window), made to work with view mode 7. A round window opens in crates that hide your own ball |

Scripts: `Tools/crate_expectations_import.py` (art), `Tools/crate_expectations_build.py` (map, gallery), `Tools/crate_expectations_layout.py` (where things stand, camera, crane), `Tools/crate_expectations_icon.py`, `Tools/audio/make_drydock_audio.py`. The graphs' source and installer are in `Saved/new_games/2026-12-25/crate/game/` (`plan.md` explains them).

## Networking

- **The host decides** holds, cracks, crane targets, bonks, splashes and returns.
- **Who holds a lid** is settled like a light in [Hey Presto](hey-presto.md): 50 times a second the host judges every lid at one moment in the past, old enough that every ball's news has arrived (0.25 s at most). First on goes by the time on that player's own machine; true ties go by lot. A ball is on a lid when it is walking on that crate with its centre inside the top.
- **A crate turning solid.** No collision ever moves. The box stands at its final place and turns on at `LandAt`, by each machine's own corrected clock (clients add half their ping, 0.25 s at most). In that one step every ball first ignores the crate, the box turns on, and each ball that isn't inside is let go. So the engine never finds a ball stuck in a box and never picks a side to throw it.
- **The ball's own machine decides if it was caught**, and tells the host with one reliable message (`BP_CE_Ball.Server_BoxOn`) as it lets go. Messages and moves arrive in the order they were sent, so the host makes the crate solid for that ball between the same two moves. The host checks the message: only once, only for a crate it is waiting for, not early, not when the ball is deep inside. `WordLog` on the host's ball says why it barred one.
- **A caught ball** (more than 5 cm in from a side, or more than 20 cm down) is steered out by its own controller toward the nearest open side, as ordinary input. It is free within 0.8 s, and can't hold that lid until 1.2 s after landing.
- **The lid** is its own slab, 8 cm thick. When it cracks, everything passes through it from one server time 0.12 s ahead. Its body stays: a client's moves from just before still give the ball's place from the lid, and with no body the host reads that as a place in the world. Nothing ever rises into a ball.
- **Bonks:** the host asks where each ball was at the start of the fall on its own player's screen, then uses the shared launch path. At 150 ms a bonked client sees the crate land on it before it is thrown; that is expected.
- **Returns** bring back a new ball, not a teleported one, 15 cm above the crate (`ReturnLift`). The host's copy falls before its owner has it, so a higher drop is pulled down on the owner's screen. Keep the whole fall under 20 cm.
- **The water is not collision.** Its height comes from the tide times and the server clock on every machine.

## UI

**Definition:**

- `DisplayName` CRATE EXPECTATIONS.
- `Tagline` "Crack the crates".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Stay on a gold crate to crack it open." / "Higher crates pay more points." / "Keep off the stripes and out of the water."
- `Controls`: Move, Jump, Boost.
- `AccentColour` crane yellow (1.0, 0.62, 0.05).
- `Icon`: a stack of three crates over a wavy water line.

**How-to card:** the shared card, with jump and boost rows.

**HUD:** the shared HUD frame (`bUseHudFrame`, filled in `FeedHud`): clock, scores, "HOLD IT!" with a filling bar while you hold a lid, and "BACK IN A MOMENT" after a splash. No widget of this game's own.

**In the world:**

- **Your ball** (the fixed camera rule): a ring under your own ball and a small down arrow above it (`ArrowSize` 1.5, its tip 108 up, so it stands clear of the number you are on), in your colour with a white rim, on your screen only.
- **Crates are plain:** natural wood, some teal or brick red. No numbers or colour bands: a number or gold means "points here", so only lids and the drop square have them.
- **Gold lids:** bright gold with the points in a big number. The holder's colour fills it over `CrackTime`; when it cracks, the planks burst and the crate underneath is plain. Gold means "points here" and nothing else in this map.
- **Crates that hide your ball** get the shared round see-through window, on your screen only (`BP_CE_See`, `WindowRadius` 80). A crate wears its own copies of the kit paints for this (`MI_CE_*`); the installer copies them once and never again. After changing one of those kit paints, delete the `MI_CE_*` copies and run `install.py make` again.
- **Drop warning:** a red and white striped square on top of the target stack with the points it will be worth, and the crane's hook swinging over it.
- **Numbers:** a gold "+4" rises where somebody else cracks a lid; your own shows as "CRACKED! +4".

**Per-player pops:**

All small words beside your ball, never banners, which stand over the far towers:

- "BONKED!" (red).
- "BACK IN!" (green) on return. A splash has no words of its own: the splash and "BACK IN A MOMENT" say it.
- "CRACKED! +4" (gold).

**Shouts** (one at a time, so only for global moments): "TIDE'S COMING IN!" at 10 s, "FASTER TIDE!" at 45 s, "LAST CRATES!" at 53 s. One line each: a longer one wraps and covers the far towers.

**Camera:** the fixed three-quarter camera (see Arena) for play. The shared intro still sweeps in.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/drydock.py`; the dock pieces from `Tools/blender/assets/dock.py` are reused. Import with `Tools/crate_expectations_import.py`; map with `Tools/crate_expectations_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Dock_Crate` (existing) | 1.3 m crate, scaled (1.154, 1.154, 1.231) in the Blueprint to 1.5 x 1.5 x 1.6 m. Origin at its foot | `Wood`, `Frame`: wood, teal or brick red (`crate_paint()` in the layout file) | None (the Blueprint's box collides) |
| `SM_DryDock_Lid` | Gold plank lid on a crate's top, 1.5 x 1.5 m, about 0.08 m thick. Origin at the centre of its underside | `Gold` (`MI_Kit_DryDockGold`), `GoldDark` | None |
| `SM_DryDock_LidNumber1` to `5`, `SM_DryDock_LidX2` | Big flat number for the lid. `LidX2` is no longer used in the game (still in the gallery) | `Number` | None |
| `SM_DryDock_LidShardA`, `B`, `C` | Broken lid planks, 0.4 to 0.7 m, for the burst | `Gold` | None |
| `SM_DryDock_Floor` | 16 x 16 m of stone slabs with two drain grates, 1 m thick. Origin at the centre of the top | `Stone` (`MI_Kit_DryDockStone`), `Wet` (`MI_Kit_DryDockStoneDark`), `Iron` (`MI_Kit_Iron`) | One flat box |
| `SM_DryDock_Wall` | Wall section 4 m long, 12 m tall, stepped stone courses with three thin painted lines. Origin at the bottom centre of the inner face | `Stone`, `StoneDark`, `LineBlue`, `LineOchre`, `LineRust` | None (invisible walls) |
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

This table is the plan. What was made: 32 meshes and 23 materials, with sizes, slots and origins in `Saved/new_games/2026-12-25/crate/art/handover.md`; the script holds the colours. Extra to the plan: `LidFill`, `DropMarker`, `FoamCell`, `FoamEdge`, `GateSpouts`, `Sill`, `Quay`. Six level-band pieces (`CrateBand1` to `5`, `WallNumbered`) were made and dropped as too busy; they are not imported.

**Gold and numbers mean "points here"** and are nowhere but on lids and the drop square. The crane is mustard, not gold.

**Map** (`Tools/crate_expectations_build.py`, safe to rerun):

- floor, walls and corners for the large dock, the gates, the water, rails, crane;
- invisible walls for the large dock and the small one (`NoExtensionWall`), a `BP_ArenaExtension` with `MinPlayers` 7;
- 12 spawn markers on the floor, the fixed camera point;
- quay dressing, sheds, a harbour sea beyond the gates, a bright afternoon sky.

Add a `Gallery/DryDock` group to `KitGallery`, with a crate stack and a gold lid.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_DryDock_Winch` | New, about 1.5 s, chain rattle and winch whine | The drop warning: plays with each telegraph, from the crane. It must be heard |
| `S_DryDock_Thud` | New | A crate landing: a heavy wooden thump |
| `S_DryDock_Crack` | New | A lid bursting: splintering planks and a bright chime |
| `S_DryDock_Bonk` | New | A ball bonked: a comic hollow knock |
| `S_DryDock_Siren` | New, about 2 s | "FASTER TIDE!" at 45 s |
| `S_DryDock_Water` | New, 10 s loop | Water pouring and rising; louder as the tide rises |
| `S_DryDock_Harbour` | New, 20 s loop | Ambient: gulls, creaks, distant bell |
| `S_Music_DryDock`, `S_Music_DryDockIntense` | New, 38 s loops | Music; intense from 45 s |
| `S_Splash` | Existing | A ball going out |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_drydock_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Do lids change hands, or does the first ball nearly always crack them? If so, raise `CrackTime` or `BumpScale`.
2. Can you read the striped square and the lid from the fixed camera, or do near towers hide them?
3. Does a player who splashes get back in time for the next drop?
4. Does the round feel open until the last drop?

**Script:** `Tools/mp_test/crate_expectations_round.py`, host and one client, with a dev-only `ForceCell` (-1 off) to choose the crane's target.

1. Put the client under a forced drop. It is bonked on both windows, and nobody is left inside the box.
2. Put the client on the lid. It cracks after `CrackTime`, and both windows show the same points.
3. Put the client on a lid and knock it off with the host's ball halfway through. The lid empties and the host can hold it.
4. Leave the client on the floor until the tide takes it. It returns on a dry top without a live lid, with its points kept.
5. Play the round out: the last drop pays its level, both windows agree on the results, and a second round starts clean. `Tools/mp_test/crate_expectations_end.py` checks the last 15 seconds.

## Checklist

- [x] Created with `new_minigame`; definition registered, enabled (Richard, 25 December 2026)
- [x] Playable: lids, holds, cracks, bonks, tide and returns
- [x] Returns a finishing order (free play only)
- [ ] Run through a showdown and the board
- [x] Host and one client agree on a full round, 0 and 150 ms
- [x] HUD frame filled; your-ball marker, lids and pops built
- [x] Art in the gallery (`Gallery/DryDock`); map built on the real pieces
- [x] Briefing picture
- [x] Sounds made; [ ] heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- Is your own ball easy enough to find? It is about 28 px, with a ring and arrow. Make those bigger first (`RingSize`, `ArrowSize` on `BP_CE_Ball`).
- A lost message at 150 ms can cost a ball its lid (see the playtest notes). A cure has to let the host lift its copy back out when an honest late message arrives, without letting a hidden ball claim the same. Worth it?
- Is 1.2 s the right hold? It is a guess between a race (0) and Hey Presto's longer stay.
- On the large dock balls are about 25 px at 1080p, a quarter smaller than on the small one. Too small? The shape can't go up far before the back row meets the clock.

## Playtest notes

### Calmer end, no double, 25 December 2026, tested by script only

Richard found the end slightly too intense and the x2 unnecessary. Host and one client, no lag. The changed end is not hand-played yet.

| Last 15 s | Before | After |
|---|---|---|
| Tide | 18 a second, 440 at the end | 14 a second, 380 at the end |
| Drops land at | 45, 47.5, 50, 52.5, 55 s | 46, 49, 52, 55 s |
| Crates (2, 3 to 6, 7 to 12 players) | 10, 15, 15 | 4, 8, 12 |
| A ball two crates up splashes at | 55 s | 58 s |
| Last drop | Double | Pays its level |

- **In Play (`Tools/mp_test/crate_expectations_end.py`, passed):** drops at 46, 49, 52 and 55 s, water 171 at 45 s and 373 at 59.5 s, a last lid of level 4 paid 4, the same 18 crates and the same results on both machines, no x2 anywhere, a second round starts clean. The crate numbers for more players come from the offline rules run only (`logic_test.py`: 18, 36 and 54 crates with 2, 5 and 12 balls).
- **To make the end calmer or harder,** change `TideRateFast` first, then `DropEveryFast`. It counts from the drop at 46 s, so only 2.25, 3 or 4.5 still land the last drop at 55 s; with others it lands at the first beat after.
- **The long rules test** (`crate_expectations_round.py`) first stopped at the ball caught in a crate, because the client's clock ran about 0.09 s ahead of the host's and the test waited on the host's. It now waits for whichever is first, and turns `p.NetShowCorrections` off when it ends.
- **Open, not caused by this change:** three of its runs stopped because a client's ball put on a lid sank into the crate (once on the second lid, twice on the last, about 0.2 s after landing); one full run passed. Likely cause, not proved: the client's clock was 130 ms ahead in the one failure where it was measured and 76 ms in the run that passed, and `OwnerReady` ignores a client's word that comes more than 0.1 s early. Whether it happens in real play is not known.

### Review fixes, 25 December 2026, tested by script only

In the game: the camera's shape, low returns, the lid that keeps its body, small words instead of banners, the smaller arrow, the holder's colour until the burst, and extra crates that follow a joiner or leaver in the countdown. Findings and results: `Saved/new_games/2026-12-25/crate/review-build.md`.

| Corrections at 150 ms | Before | After |
|---|---|---|
| After a lid cracked, landing run | 17 (up to 28.7 m) | 0 |
| After a lid cracked, rules run | 9 (up to 28 m) | 0 in both runs |
| After a ball came back, rules run | 11 (up to 2 m) | 0 in both runs |

- **What is left at 150 ms:** 31 in the landing run, 70 and 44 in the rules runs. The 70 were read one by one: 45 followed the test's own forced moves, 18 the winner being moved at the end, and 7 were under 1 cm. One forced move now gives up to 9 in a row, so the total says little.
- **With no lag** a ball that comes back is often corrected once by 11 to 14 cm.
- **Large dock**, two balls with the walls told to open: front row and five-high back row on both screens, right again in a second round; the small dock too. The winner's view keeps its own shape. 13 crates became 17 on both machines when the walls opened in the countdown.
- **Still covered by the HUD on the large dock:** the controls bar hides most of the front row for the first seconds, then the boost pill hides its two middle squares. While you hold a five-high lid in the middle of the back row, the hold meter and clock cover your ball.
- **Lost packets (150 ms, 2% loss, three landing runs):** no honest ball was barred. Two runs were marked failed: one because a caught ball was 41 cm apart on the two machines a second after landing (limit 30), one because too few jumps came down close enough to count.
- **When the message about a box is itself lost** (forced, every landing), it goes wrong: 7 of the 10 balls had landed safely, and 5 of those were barred, their owners pulled 1.2 to 3.8 m into the crate. The host's copy has already fallen in. When the message arrives, about 0.3 s late, the host has it 52 cm deep and refuses it. **A longer `WordWait` would not cure this**, so nothing was changed.
- One rules run failed at the ball caught in a crate. The likely cause is the test: it put the ball in as the crate landed, 0.06 s ahead at 43 ms a frame. It now does so 0.15 s ahead and says how early it was; both runs since pass.
- One normal round, nothing forced: 16 to 3, both machines agree.

### Build, before the review fixes

Host and one client in one process, `Tools/mp_test/crate_expectations_round.py`. No hand play.

| Check | 0 ms | 150 ms |
|---|---|---|
| Balls coming down on a lid within 0.03 s of the crate landing, ten jumps a run | Both machines agree on all ten, no corrections round the landing | The same; largest jump a player would see 9 cm |
| Lid cracked, bonk, holder shoved off by a boost, lid taken over | Works | Works |
| Ball caught in a landing crate (put there by force) | Out in about 0.4 s | Out in 0.4 s on its own screen, 0.7 s on the host |
| Tide, splash, back after 2 s with points kept | Works | Works |
| Last drop pays double (as it was then), results agree, a second round starts clean | Works | Works |
| A normal round with nothing forced | 12 to 7, agreed | Not run |
| The client leaves while holding a lid | The lid empties, the round goes on | Not run |
| See-through window | Opens for a ball behind a tower three high, shut for one in plain sight | Not run |

- **Forced in the tests:** where balls start, the crane's target, and the start of play. Jumps, holds, the boost, splashes and scoring were real.
- **At 150 ms** the host corrected the client 49 to 133 times a run (5 to 17 with no lag). In the two final runs (49 and 63), 50 of the 112 followed the test moving a ball by force and 19 were under 1.3 cm. The rest a player would get too: 26 after a lid cracked, 11 after a ball came back, and 6 when the winner is moved at the end, hidden by the change of view. The normal round without lag had 17, some of 20 to 43 cm in mid-air at about 10 frames a second, which fits the [long-frame effect](../unreal/networking.md).
- **Not tried:** more than two real players, the large dock (7 or more), split screen. Showdown and board: one short round of each passed on 25 December 2026 (host and one client, no lag, ended by the test after about 10 s). Nobody has heard the sounds.
- **Fixed while looking at pictures:** "BACK IN!" was white on white and is green now; crates could hide your own ball, so they use the see-through window.
- **Pictures:** `Saved/new_games/2026-12-25/crate/game/shots/`. The red and green wire balls are the engine's marks for a correction (`p.NetShowCorrections`, turned on by the test), not part of the game.
