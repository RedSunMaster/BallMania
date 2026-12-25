# Demolition Day

**Status:** spec only, written 20 December 2026, scoring rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#18-demolition-day), whose version is older; build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Roll until you glow, smash bricks out of a numbered wall, and knock out more of it than anybody else |
| Three words | Take the wall |
| Format | Free-for-all, a few numbered walls at a time, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. New: numbered walls that remember who knocked out what. Uses the flattened state and head-count scaling |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/DemolitionDay` |
| Theme | A building site on a sunny morning: packed-earth yard, blue hoardings, a crawler crane with a wrecking ball, a three-storey concrete block with a gold top floor |

## Rules

1. Balls start round the yard (12 `BP_MinigameSpawn` markers on a square ring 2200 out from the tower's centre), facing it.
2. **The tower** is one solid block that never moves. At ground level it has 16 walls, four a side. Everyone stays in the yard: there is no way in or up.
3. **Numbered walls.** Only a wall showing a number can be broken.
   - Lit at once (`LiveWalls`), by players at the start: 1 for 2 players, 2 for 3 or 4, 3 for 5 to 8, 4 for 9 to 12. Never two on the same side.
   - When one breaks, another lights `RelightDelay` (1.5 s) later on the opposite side of the tower, so the winner has to travel too. If that side already has a number, it goes to a free side other than the one just broken. With four lit there is no other free side, so it goes to the wall furthest along the same side.
4. **The glow.** Roll `RunUpFull` (1500) without hitting a wall and your ball glows, on every screen. The run-up empties, and the glow goes out, when:
   - you hit any wall;
   - you nearly stop (under 150 for 0.5 s);
   - a boosting rival rams you (rule 8).
5. **A hit** is touching a wall (centre within 25 + `HitReach`, 15, of its face) with a speed toward it of at least `HitMinSpeed` (300). A slower touch is a graze and does nothing.
   - **Glowing, on a numbered wall:** 3 bricks (`HitBricks`) fly out, and you score 1 point for each.
   - **Not glowing, or on a plain wall:** a dull thud. Nothing breaks and nothing pays.
   - Either way you bounce back (`HitBounce` 350 along the wall's normal, 150 up). The same ball can't hit the same wall again for `HitCooldown` (0.6 s).
6. **Taking the number.** Every numbered wall is `WallBricks` (12) bricks, so four good hits break it. What is left of the wall is its health bar.
   - When it breaks, the ball that knocked out the **most** of its bricks scores the number.
   - On equal bricks, the ball that hit that wall most recently is ahead. So at 6 bricks each the last hit takes it.
   - The wall always shows who is ahead: its number wears that ball's colour and badge.
   - Hits that reach the host within `TogetherTime` (0.15 s) of each other count as together, and their order is drawn at random.
7. **The falling wall.** A broken wall leans out for `TipWarn` (1.2 s) over its red shadow, then falls. Every ball in the shadow (4 x 4 m, with 25 to spare) is flattened (`Flatten(FlattenSeconds, 2)`: 1.5 s flat, then safe for 2 s), including the one that broke it. No points are lost. The rubble has no collision and sinks away after 3 s.
8. **Spoiling a run.** Boost into a rival (a touch within `RamWindow`, 0.8 s, of your boost starting) and its run-up empties. It scores nothing by itself. Two balls that ram each other both lose their run-ups.
9. **The tower comes down.** At 25 s and 50 s (`FloorTimes`), after a 3 s horn, the tower drops one storey into the dust and the next storey's walls arrive at ground level.
   - As it drops, each unfinished number pays the ball that is ahead on it. A wall nobody hit pays nobody.
   - New numbers light 2 s later (`DropRelight`).
   - The drop is scenery behind a face that never moves. Balls in the yard feel nothing.
10. **The numbers** (`WallPays`) rise with the storeys:

    | Storey | Time | Number | Wall in all (12 bricks + number) |
    |---|---|---|---|
    | Grey block | 0 to 25 s | 5 | 17 |
    | Red brick | 25 to 50 s | 7 | 19 |
    | Gold | 50 to 75 s | 10 | 22 |

    At a steady pace that is about 29%, 33% and 38% of the points, so the end matters most without swamping the start.
11. **The wrecking ball** swings on a fixed arc through the east side of the yard (`SwingPeriod` 6 s, 50 degrees each way), 1000 clear of the tower. From 9 players a second one swings on the west side. It has no collision. Any ball within 125 of its centre is thrown away from it (`WreckSpeed` 1500, 300 up) with its run-up full, so it glows.
12. **The end.** The last three seconds tick aloud. At 75 s scoring stops and each unfinished number pays the ball that is ahead on it. Then balls freeze for `FinaleSeconds` (2.5 s) while the charges blow what is left of the tower outward in dust, and the results come up. Nothing pays in the explosion, and nothing is doubled.
13. **Nobody falls out.** The yard is closed by hoardings with invisible Pawn-only walls (800 high).

### Scoring, 25 December 2026

The first version scored each ball's damage (speed times run-up) on one tower with 42 walls, plus a shared bonus for clearing the gold floor. Players scored side by side on walls of their own, the fault Richard found in the races. Nothing could be taken off a rival, the damage was a sum nobody could read, and the bonus went to nearly everybody. The replacements were compared on paper only:

| Option | Verdict |
|---|---|
| **Most bricks takes the wall** (12 bricks, glowing hits only) | **Chosen.** Every good hit pays, each wall is a fight, and the wall shows who is winning it |
| Last brick takes the wall | Close second. The number goes to whoever arrives last, so the best plan is to circle and wait |
| Damage race (the first version) | Everyone scores alone, and there is no way back |
| Hardest hit wins the wall | Too close to Button It, and good players all reach full power and tie |
| Drop walls on rivals | Button It's flattening again. The shadow warns everyone, so scores would be low and lucky |
| Guard your own wall | Last one standing again, and guarding means sitting still |

**What this gives up:** going inside the tower, the scaffolds, and the shared goal of flattening it together. Decided: Richard said to go with the best option from the review (25 December 2026).

**What it keeps:** the run-up, the falling walls, the wrecking ball and the final explosion.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the tower and the crane swinging; it ends with the gold top floor catching the sun |
| 0 to 3 s | The first numbers light. Everyone rolls to build a glow |
| 3 to 22 s | Grey walls, worth 5. Bricks fly, the numbers change colour, the first wall flattens somebody |
| 22 s | The horn: "TOWER DROPPING!" |
| 25 s | Unfinished numbers pay out; the tower drops; red walls, worth 7, light at 27 s |
| 47 s | The horn again |
| 50 s | Unfinished numbers pay out; the gold floor lands: "GOLD PAYS 10!" The music switches to its intense version |
| 72 to 75 s | The last three seconds tick aloud |
| 75 s | Unfinished numbers pay out, the charges blow the tower, results by score |

## Tuning

All on `BP_MG_DemolitionDay_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `RunUpFull` | 1500 | Make each good hit take longer, and spoiling matter more | Get more hits in |
| `HitMinSpeed` | 300 | Turn weak touches into grazes | Make every touch cost the glow |
| `HitReach` | 15 | More forgiving contact | Stricter contact |
| `HitBricks` | 3 | Fewer hits a wall (keep 12 a multiple of it) | More hits a wall |
| `WallBricks` | 12 | Longer fights over each wall | More of a race to it |
| `HitCooldown` | 0.6 s | | |
| `HitBounce` | 350 | Push balls further off the wall | Let them stay close |
| `TogetherTime` | 0.15 s | Fairer to laggy players, more decided by chance | Favours the host |
| `LiveWalls` (2, 3 to 4, 5 to 8, 9 to 12 players) | 1, 2, 3, 4 | Fewer balls on each wall | More fighting over each |
| `RelightDelay`, `DropRelight` | 1.5 s, 2 s | More time to build a glow between walls | Quicker play |
| `WallPays` | 5, 7, 10 | Being ahead matters more than bricks | Bricks matter more |
| `FloorTimes` | 25, 50 s | | |
| `RamWindow` | 0.8 s | Easier to spoil a run | Harder |
| `TipWarn` | 1.2 s | Easier to dodge falling walls | Harder |
| `FlattenSeconds` | 1.5 s | Bigger penalty (keep under 3 s) | Smaller |
| `SwingPeriod` | 6 s | A slower, easier ball to ride | A busier crane |
| `WreckSpeed` | 1500 | Throw balls further | Throw them less |
| `FinaleSeconds` | 2.5 s | A longer explosion | |

## Player counts

| Players | Numbers lit | Cranes | Notes |
|---|---|---|---|
| 2 | 1 | 1 | Both are always at the same wall. Spoiling the other's run matters most here. No AI |
| 3 to 4 | 2 | 1 | The design point: a choice of wall, and a rival on each |
| 5 to 8 | 3 | 1 | Two or three balls a wall |
| 9 to 12 | 4 | 2 (a west crane tagged `Extension`, `BP_ArenaExtension` `MinPlayers` 9) | About three balls a wall; the second wrecking ball keeps the west side moving |

Every wall is 12 bricks at every count. The number of lit walls comes from `PlayersAtStart`.

## Finishing order

The Score module ranks by total. Ties go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_DD_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 750 | 1500 of run-up takes 2 to 2.5 s |
| `JumpZ` | 0 (keep 700) | Hop round crowds; jumping into a wall still counts if the speed toward it is high enough |
| `bCanBoost` | on, "BOOST" | Ram a rival to spoil its run, or finish your own run sooner |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | The yard is flat |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the yard floor (`FloorZ`; put the yard at z 2000 like the template). `ArenaCentre` is the tower's centre at yard height. North is +Y. `ViewScale` 1.4.

```
            top view (not to scale)
   +----------------------- hoarding, 3000 out -----------------------+
   |                                                                   |
   |                                                                   |
   |               +---[ 1 ][ 2 ][ 3 ][ 4 ]------+                     |
   |               |                             |        crane pivot  |
   |  spawn ring   |   TOWER 1600 x 1600         |  (1800, 0, z 1300)  |
   |  2200 out     |   solid, four walls         |     o~~~ swing      |
   |               |   on each side              |        N-S, 1000    |
   |               +-----------------------------+        clear of the |
   |                                                      east face    |
   |                                                                   |
   +-------------------------------------------------------------------+
```

- **Yard:** a flat square 6000 x 6000, pale packed earth, closed by hoardings at 3000 out with invisible Pawn-only walls in front of them. There is 2200 of open ground between the tower and the hoardings, enough for a straight run-up from anywhere.
- **Tower:** 1600 x 1600, centred on `ArenaCentre`, three storeys of 400.
  - Its collision is **one static box**, 1620 x 1620 (level with the outside of the walls) and 1200 tall, which never moves and never switches off. It ignores the camera.
  - Each side has four walls, 400 wide and 370 high.
  - A wall's panel is 30 thick, but 20 of it sits inside the block. So once bricks are out, or the wall has fallen, the concrete you see is never more than 10 behind the face your ball meets.
- **Wrecking ball:** a crawler crane at (2600, 0) with its pivot at (1800, 0, 1300). Chain 1210, ball radius 80, so the ball's centre is 90 off the yard at the bottom of the swing. It swings north to south, so it sweeps about 930 each way.
- **Spawn markers:** a square ring 2200 out from the centre, 12 of them, none on the east side within 1200 of the crane's arc, 92 above the yard.
- **Props:** cones, barriers, a skip and a portable office round the edges, as scenery outside the play space.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DemolitionDay_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `RunUps` (ball to distance), `VelHistory` (last 0.2 s of velocity per ball), `Tallies` (per lit wall: ball to bricks, and the time of its last hit); `HitTick` (0.05 s: run-ups, wall hits, wrecking ball), `NoteRam` (spoiled runs), `HitWall(Ball, Wall)`, `Ahead(Wall)`, `BreakWall(Wall)`, `LandWall(Wall)` (flatten check), `LightWall(After)`, `DropStorey`, `PayUnfinished`, `StartFinale`, `ResetArena`; game-state class `BP_DD_GS`, controller `BP_DD_PC`, pawn `BP_DD_Ball` |
| `BP_DD_GS` | `BP_Minigame_GS` | Replicated: `Storey` (0 to 2), `DropAt` (server time of the current drop, so every machine plays it together) |
| `BP_DD_PC` | `BP_Minigame_PC` | Movement defaults; `bUseHudFrame` and `FeedHud` |
| `BP_DD_Ball` | `BP_Character` | Replicated: `RunUp` (owner only, rounded to 10, every 0.1 s) for the meter; `bGlowing` (everyone). Reports boosted touches as Red Rag Rodeo's ball does |
| `BP_DD_Wall` | Actor, 16 placed, replicated | `Side`, `Slot`. Replicated: `Number` (0 when plain), `BricksOut` (12 bits), `AheadPlayer`, `BrokenAt` (server time: every machine plays the lean, fall and sink from it). No collision |
| `BP_DD_Tower` | Actor, placed | The one collision box, and the storeys above as scenery, posed from `Storey` and `DropAt` |
| `BP_DD_Wreck` | Actor, placed, not replicated | Crane, chain and ball. Every machine sets the swing angle from `GetServerWorldTimeSeconds` (sine, `SwingPeriod`, phase 0 at the round start); the game mode asks it for the ball's centre at any time |
| `DA_MG_DemolitionDay` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Flattened state with immunity** (`BP_Character.Flatten(Seconds, ImmuneAfter)`, built for [Button It](button-it.md#shared-flattened-state-bp_characterflatten)), for balls under a falling wall.
- **Warning shadow:** the `SM_Telegraph_SquareStriped` mesh at 4 x 4 m, driven by the wall itself from `BrokenAt`.
- **Boosted touch** ([Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only)), for spoiling a run.
- **Head-count scaling** (`PlayersAtStart`), for the number of lit walls.
- **Fun log.** Events: `score`, `lead`, `hit` (value = bricks, 0 for a thud), `ahead` (a wall changes hands), `take` (value = the number), `spoil`, `wreck`, `flat`.

## Networking

- The host decides every hit, brick, number, flattening and wrecking-ball throw, by distance on its 0.05 s tick. The only thing a client reports is a boosted touch.
- **Speed at a hit** is read from the host's velocity history 0.1 s before contact, so a ball already stopped by the wall still hits at the speed it arrived with.
- **The deciding hit waits.** When a hit would knock out the last bricks, the host waits `TogetherTime` (0.15 s) for others. Hits in that time are put in random order; once the bricks are gone, the rest are thuds. Earlier hits count at once, but two within 0.15 s of each other still have their "most recent" drawn at random. This stops the host's own ball winning every close finish.
- **Spoiled runs:** the rammer's own machine sees the touch within 0.8 s of its boost, and the host accepts it only if the two balls were near each other at that time, as in Red Rag Rodeo.
- **What a player sees:** your own hit thuds and puffs dust at once. Bricks, points and the wall's colour come only from the host. `bGlowing` is the host's answer too, so a ball never glows before the host agrees.
- **The end:** the Timer module calls `FinishMinigame` at zero. Override it: the first call runs `PayUnfinished` and `StartFinale`, and the parent `FinishMinigame` is called `FinaleSeconds` later. Check that the clock stays at 0 and that no hit scores in between.
- **No collision ever changes.** The tower is one static box. Walls, falling panels, rubble and storeys are drawn only.
- The bounce back and the wrecking-ball throw go through `LaunchCharacter_Multicast`, the shared launch hand-off ([networking](../unreal/networking.md#movement-and-bouncing)).
- The wrecking ball isn't replicated: every machine computes its angle from the server clock, and the host's distance check uses the same function.
- `AheadPlayer` is a player state, not a pawn, so it survives anything that happens to the ball. If the player ahead leaves, the next most bricks is ahead.
- Call `ForceNetUpdate` on a wall when its bricks or number change.

## UI

**Definition:**

- `DisplayName` DEMOLITION DAY.
- `Tagline` "Take the wall".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Roll until you glow, then ram a numbered wall." / "Each good hit knocks out three bricks." / "Most bricks knocked out wins the number."
- `Controls`: Move, Jump, Boost.
- `AccentColour` site orange (1.0, 0.5, 0.05).
- `Icon`: a wrecking ball hitting a brick wall.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Meter:** your run-up (`SetMeter`, `RunUp` / `RunUpFull`), pink while it fills and held bright gold with the tag "GLOWING" when full.
- **Alerts:** the shouts below, "RUN SPOILED!" when a rival rams you, "FLATTENED!".
- **Feed:** "TEAL TAKES A WALL".
- The clock, scores and "+N" beside your ball come by themselves.

**In the world:**

- **Numbers** on lit walls: big and bright, on a round plate that stays put while the bricks fall out round it. White until somebody hits it; then the colour of the ball ahead, with that ball's badge beside it. If it is you, a solid ring and a tick go round the number on your screen, so it reads without colour.
- **The glow:** a gold rim and a short trail of sparks on a ball with a full run-up, on every machine.
- **Bricks** left in the wall are its health bar. There are no cracks and no damage numbers.
- **Falling-wall shadow:** a dark striped square with a red edge that fills inward over `TipWarn`, shape plus colour.
- **"WALL! +7"** (`WBP_WorldPop`) over the wall when a number is taken, for everybody.
- **Flattened ball:** the shared flattened look (a squashed disc), with stars circling it.

**Shouts** (one at a time, so only for global moments): "TOWER DROPPING!" at 22 and 47 s, "GOLD PAYS 10!" at 50 s, "DEMOLISHED!" in the explosion.

**Camera:** the default follow camera, with `ViewScale` 1.4. A flattened player gets a short camera shake. The explosion uses `FinalePoint`.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/building_site.py`; import with `Tools/demolition_day_import.py`; map with `Tools/demolition_day_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Site_Yard` | Square 62 x 62 m (past the 60 m hoarding line), 1 m thick, tyre ruts and a few puddle patches. Origin at the centre of the top | `Dirt` (`MI_Kit_SiteDirt`), `Mud` (`MI_Kit_SiteMud`) | One flat convex box |
| `SM_Site_Storey` | One storey of the block: 16 x 16 x 4 m of bare concrete with a column at each corner. Origin at the foot centre | `Concrete` (`MI_Kit_SiteConcrete`) | None (one box in the Blueprint) |
| `SM_Site_Roof` | Flat roof 16 x 16 m, 0.3 m thick, with rebar stubs and a small lift hut. Origin at the centre of its underside | `Concrete`, `Stripe` (`MI_Kit_SiteStripe`), `MI_Kit_Iron` | None |
| `SM_Site_Panel_Block` | Breeze-block wall, 4 m wide, 3.7 m high, 0.3 m thick, with its bricks modelled in, for a plain wall. Origin at the bottom outer edge centre (the tipping hinge), outside face toward +X | `Block` (`MI_Kit_SiteBlock`), `Mortar` (`MI_Kit_SiteConcrete`) | None |
| `SM_Site_Panel_Brick` | The same in red brick | `Brick` (`MI_Kit_SiteBrick`), `Mortar` | None |
| `SM_Site_Panel_Gold` | The same in gold tiles | `Gold` (`MI_Kit_Gold`), `Mortar` | None |
| `SM_Site_Backing` | The same panel without its bricks and with an orange edge trim all round (the "will break" warm edge), for a numbered wall. This is what leans out and falls. Origin as the panels | `Mortar`, `Edge` (`MI_Kit_SiteEdge`) | None |
| `SM_Site_LooseBrick` | One of a numbered wall's 12 bricks (four across, three up), 0.96 x 1.2 x 0.1 m, chipped edges. Origin at its centre. The storey sets its material | `Brick` | None |
| `SM_Site_Number5`, `SM_Site_Number7`, `SM_Site_Number10` | Big number, 1.2 m tall, on a round steel plate 1.8 m across bolted to the wall's middle, 5 cm proud of the bricks. Origin at the plate's centre | `Number` (`MI_Kit_MilkWhite`; tinted to the ball ahead at run time), `Plate` (`MI_Kit_SiteStripe`) | None |
| `SM_Site_Crane` | Crawler crane: tracks, cab and a lattice boom reaching 8 m out at 13 m high. Origin at the foot centre, boom along -X | `Yellow` (`MI_Kit_SiteYellow`), `Stripe`, `MI_Kit_Iron` | One box round the tracks and cab |
| `SM_Site_WreckBall` | Iron ball, radius 0.8 m, with a yellow and black band and a shackle on top. Origin at the centre | `MI_Kit_BombIron`, `Yellow`, `Stripe` | None |
| `SM_Site_Chain` | Chain, 1 m unit along -Z, scaled on Z to length. Origin at the top | `MI_Kit_Iron` | None |
| `SM_Site_Hoarding` | 4 m plywood fence panel, 2.4 m high, with a painted stripe and feet. Origin at the foot centre | `Hoarding` (`MI_Kit_SiteHoarding`), `Stripe` | None (invisible walls block) |
| `SM_Site_Cone`, `SM_Site_Barrier`, `SM_Site_Skip`, `SM_Site_Office` | Traffic cone 0.7 m; barrier 2 m; skip 4 x 2 m; portable office 6 x 2.5 m. Origin at the foot | `MI_Kit_SiteEdge`, `MI_Kit_Cream`, `Yellow`, `Hoarding`, `MI_Kit_Iron` | None (outside the play space) |
| `SM_Site_Plunger` | Detonator box with a T-handle, 0.8 m, on the office steps for the finale shot. Origin at the foot | `MI_Kit_SiteEdge`, `MI_Kit_Iron` | None |

Dust from falling walls, the tower's drops and the finale reuses `SM_Blast_Puff` with a new dust tint (`MI_Kit_SiteDust`), and `SM_Blast_Ring` for the shockwave, in the `BP_BombBlast` style.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_SiteDirt` | Pale ochre earth (0.6, 0.48, 0.32) | `Variation` 0.2, `VariationScale` 400 |
| `MI_Kit_SiteMud` | Darker earth (0.32, 0.24, 0.16) | |
| `MI_Kit_SiteConcrete` | Pale warm grey (0.62, 0.6, 0.56) | `Variation` 0.12 |
| `MI_Kit_SiteBlock` | Cool grey (0.45, 0.47, 0.52) | |
| `MI_Kit_SiteBrick` | Brick red (0.6, 0.2, 0.1) | `Variation` 0.15 |
| `MI_Kit_SiteEdge` | Hazard orange (1.0, 0.4, 0.02) | |
| `MI_Kit_SiteYellow` | Plant yellow (1.0, 0.7, 0.02) | |
| `MI_Kit_SiteStripe` | Charcoal (0.05, 0.05, 0.06) | |
| `MI_Kit_SiteHoarding` | Site blue (0.1, 0.3, 0.6) | Emissive 0.3 (= colour) so the backs facing away from the sun don't go dark |
| `MI_Kit_SiteDust` | Pale dust (0.75, 0.68, 0.55) | |

**Map** (`Tools/demolition_day_build.py`, safe to rerun):

- yard, `BP_DD_Tower`, 16 `BP_DD_Wall` actors with their side and slot set;
- the east `BP_DD_Wreck`, and a west one tagged `Extension` with a `BP_ArenaExtension` at `MinPlayers` 9;
- hoardings round the yard with invisible walls (Pawn only, 800 high), props outside the play space, 12 spawn markers;
- a bright morning sun from the south-east, so the walls are lit from the yard.

Add a `Gallery/Site` group to `KitGallery`, with each wall shown plain, and numbered with half its bricks out.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Site_Thud` | New, three takes | A hit without a glow, or on a plain wall: a dull thud that sounds like nothing happened |
| `S_Site_Glow` | New, short | Your run-up filling: a bright ping, on your machine only |
| `S_Site_Bricks` | New, or `S_CookieCrack_01` to `04` if they don't sound like biscuits | A good hit: bricks bursting out. It must sound nothing like the thud |
| `S_Site_Take` | New | A number taken: a bell and a till |
| `S_Site_Creak` | New | A broken wall leaning out. It is the warning; it must be heard |
| `S_Site_Crash` | New | A wall landing: a slab slap and rubble |
| `S_Site_Squash` | New, or the flattened sound from Button It if it exists | A ball flattened |
| `S_Site_Chain` | New, loop | The wrecking ball's chain creak and whoosh, volume from its swing speed |
| `S_Site_Clang` | New | A ball hit by the wrecking ball |
| `S_Site_Horn` | New | The site horn, 3 s before each drop. A warning; it must be heard |
| `S_Site_Drop` | New | The tower dropping a storey: a long rumble and a boom |
| `S_Site_Blow` | New, or `S_Bomb_Boom` | The finale charges |
| `S_Site_Ambient` | New, 20 s loop | Far machinery, a radio, birds |
| `S_Music_Site`, `S_Music_SiteIntense` | New, 38 s loops | Music: brassy and bouncy; intense from 50 s |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_site_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Do players roll for a glow, and is it plain why a hit without one does nothing?
2. Can you tell at a glance who is ahead on a wall, and does being behind make you go back for one more hit?
3. Does spoiling a run happen, and does it feel clever or only annoying?
4. Does a number lit just before the horn go too cheaply, for one hit?
5. Is the wrecking ball a fun way to get a glow, or the only way anybody uses?

**Script:** `Tools/mp_test/demolition_round.py`, host and one client.

1. Roll the client 1600 into a numbered wall. It glows on both windows before the hit; 3 bricks go, it scores 3, its run-up empties and the number takes its colour.
2. Roll it 500 into the same wall. A thud: no bricks, no points.
3. On a fresh wall, hit once with the client, twice with the host, then once with the client. At 6 bricks each the client, which hit last, takes the number on both windows.
4. Fill the client's run-up and ram it with a boosting host. The glow goes out on both windows.
5. Stand a ball in a falling wall's shadow. It is flattened on both windows.
6. Leave a wall with 3 bricks out until the tower drops. The number pays the ball ahead, and the new storey's numbers light.
7. Put the client in the wrecking ball's path. It is thrown clear and glows on both windows.
8. Play the round out: the last numbers pay before the explosion, both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Demolition Day to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Take the wall"). In its body link docs/minigames/demolition-day.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Demolition Day grey-box from docs/minigames/demolition-day.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("DemolitionDay", "DEMOLITION DAY", modules ["Score", "Timer"]).
- Build the yard, the solid tower and the crane from engine cubes, cylinders and existing kit pieces at the
  sizes in the Arena section, with invisible walls, BP_ArenaExtension for the west crane and 12 spawn markers,
  from a rerunnable Tools/demolition_day_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_DD_GS,
  BP_DD_PC, BP_DD_Ball, BP_DD_Wall (12 cube bricks each), BP_DD_Tower and BP_DD_Wreck. Only a glowing ball
  breaks bricks. The number goes to the ball with the most bricks, never simply to the last hit.
- Use the shared pieces the spec lists (flattened state, boosted touch, head-count scaling, fun log). Launch
  only through LaunchCharacter_Multicast.
- Use the shared HUD frame, with the run-up meter, and plain text numbers on the walls for now.
- Fill DA_MG_DemolitionDay and enable it.
Then run the lazy tests in docs/minigames/README.md with dev-mode test players and play one full round with a
client. Report what you saw against the spec's What to check list. Save as you go. Restart the editor before
trusting a play test after editing graphs by script. Don't start art.
```

**Stage 2: network**

```
Network-test Demolition Day (docs/minigames/demolition-day.md, Networking and What to check sections). Write
Tools/mp_test/demolition_round.py as the spec describes and run it with a host and one client, once at 0 and
once at 150 ms of lag. Check every hit, taken number, spoiled run, flattening and wrecking-ball throw from the
client side as well as the host. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Demolition Day wall numbers and glow from the UI section of docs/minigames/demolition-day.md and the
UI style in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/PromptsKenney): three options for the wall
number and its "ahead" marker, and for the glow, shown over a screenshot of the grey-box at 8 balls, and stop
for me to pick.
After I pick: build them, fill the shared HUD frame from FeedHud (no widget of this game's own), and build the
pops and the falling-wall shadow. Check it by screenshot on host and client, near a wall and across the yard.
```

**Stage 4: art**

```
Make the Demolition Day art from the Art section of docs/minigames/demolition-day.md, following
docs/art-kit.md. Write Tools/blender/assets/building_site.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, UCX collision as listed, wall origins on the tipping hinge), build it with build_kit.py, import
with a new Tools/demolition_day_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_
instances after checking the names are free), and add a Gallery/Site group to KitGallery. Show me captures of
each piece in the lit gallery before placing them. After I approve, switch Tools/demolition_day_build.py from
grey-box to the real pieces, set the sun, and check the intro sweep has open sky with captures along its path
and the follow camera isn't blocked by the tower.
```

**Stage 5: sound**

```
Make the Demolition Day sounds from the Sound section of docs/minigames/demolition-day.md with a new
Tools/audio/make_site_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the thud and the brick burst (they must not be confused), the creak before a wall falls, the crash, the
wrecking ball's chain from its swing speed, the horn 3 s before each drop, the drop, and the intense music from
50 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Demolition Day has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md
and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Playable: glow, bricks, numbers, falling walls, spoiled runs, tower drops and wrecking ball
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round
- [ ] HUD frame filled; wall numbers, glow and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; the creak and the horn heard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should no new number light in the last few seconds before a drop, so it can't be won with one hit?
- Should a hit count the speed toward the wall (as written) or the full speed? Toward the wall rewards square hits but may feel stingy on angled runs.

## Playtest notes

None yet.
