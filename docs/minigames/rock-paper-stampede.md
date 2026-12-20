# Rock Paper Stampede

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#3-rock-paper-stampede); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Chase the type you beat, run from the type that beats you; whoever catches you makes you one of theirs |
| Three words | Chase, flee, convert |
| Format | Three shifting sides, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 5 to 9) |
| Cost | S. Reuses Zombie Tag's distance tag and AI chaser; first game with sides |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/RockPaperStampede` |
| Theme | A giant school desk by day: wood grain, pencils, erasers, stacked books, a pencil pot, sticky notes; the balls are marbles |

## Rules

1. **Three types.** Rock beats scissors, scissors beat paper, paper beats rock. Each ball has one type at a time (`Kind` 0 rock, 1 paper, 2 scissors).
2. **Sides at the start.** Players sorted by `BallIndex` are dealt round the types in turn (rock, paper, scissors, rock...), then AI balls fill the smallest types (see Player counts). Each type starts on its own sticky note, three corners of a triangle round the pencil pot. Types are dealt in `StageBall`, so the ready check and intro already show them.
3. **Catching.** Every 0.05 s the host checks each hunter against each ball of the type it beats. A catch is a centre-to-centre distance within `CatchRange` (70) at any point of the tick: both balls' paths over the tick are swept (closest approach of the two segments), because a boost at about 1300 crosses 65 cm a tick. Shielded and frozen balls neither catch nor are caught.
4. **A caught ball:**
   - turns into the catcher's type at once;
   - is launched clear, away from the catcher (`FlingOut` 800 horizontal, `FlingUp` 350);
   - is shielded for `ShieldSeconds` (3.0 s, longer than the 2.5 s boost cooldown): it can't catch or be caught, and shimmers white;
   - loses its catch streak. It loses no points.
5. **Points.** A catch pays `CatchPay` (2) plus one for each catch earlier in the current streak, at most `StreakMax` (3) extra: 2, 3, 4, 5, 5, 5... The streak ends when you are caught.
6. **No type dies out.** If the caught ball is one of only `MinPerType` balls left of its type (1 with 6 or fewer bodies, 2 with more), the catch still pays, but the catcher and the caught **swap** types: the caught ball becomes the catcher's type and the catcher becomes the caught ball's old type. The caught ball is shielded as usual and the catcher gets `SwapShield` (1.5 s). Type counts stay the same, and the catcher is suddenly prey for the ball it just caught.
7. **A player who leaves** can empty a type. Then one random unshielded ball from the largest type becomes that type, shielded for `ShieldSeconds`.
8. **The squeeze.** From `SqueezeAtLeft` (25 s left, so 50 s), two giant rulers slide in from the desk's long sides over `SqueezeSeconds` (10 s), each stopping `SqueezeInset` (0.3) of the play area's depth in, so the last 15 s are played in the middle 40%.
   - The rulers have no collision. Every 0.05 s the host launches any ball on the outer side of a ruler's line inward (`RulerPush` 700 horizontal, 250 up), at most once every 0.25 s per ball.
   - The trigger reads the clock's time left, so the dev menu's CLOCK TO 10 SECONDS starts it at once.
9. **Nobody falls off.** The desk edge has invisible Pawn-only walls, 800 high. There is no fall zone.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep shows the pencil pot and the three sticky notes with a type on each; every ball already wears its type |
| 0 to 5 s | The types meet in the middle. The first catch shows the flip and the fling |
| 5 to 48 s | Herds grow and shrink. A big type is a big herd for the type that beats it |
| 48 s | A school bell rings twice: the warning |
| 50 s | Shout "RULERS!"; the rulers start in; the music turns intense |
| 60 to 75 s | Everyone in the middle 40%: catches every second or two |
| 75 s | Results by score |

## Tuning

All on `BP_MG_RockPaperStampede_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `CatchRange` | 70 | More catches, less precise | Demand contact |
| `CatchPay` | 2 | | |
| `StreakMax` | 3 | Reward hot streaks (pulls the leader away) | Flatten the scores |
| `ShieldSeconds` | 3.0 s | Fewer chain catches after a flip | More chaos. Keep above `BoostCooldown` |
| `SwapShield` | 1.5 s | Protect the catcher after a swap | |
| `FlingOut`, `FlingUp` | 800, 350 | Separate the caught ball more | Keep it near the fight |
| `MinPerType` | 1 (2 above 6 bodies) | Fewer runaway herds | |
| `SqueezeAtLeft`, `SqueezeSeconds` | 25 s, 10 s | Start squeezing sooner | Leave more open play |
| `SqueezeInset` | 0.3 | A tighter end | A gentler end |
| `RulerPush` | 700 | | |
| `BotSpeed` | 560 | Harder AI | Easier AI |
| `BotFleeRadius` | 600 | AI runs earlier | AI greedier |
| `BotAimLead` | 0.6 | AI cuts corners more | AI chases tails |

## Player counts

Bodies are players plus AI. AI fill rounds the bodies up to a multiple of three, never past half the bodies. Read from `PlayersAtStart` (the head-count scaling piece).

| Players | AI | Bodies | Desk | Notes |
|---|---|---|---|---|
| 2 | 2 | 4 (2 / 1 / 1) | Small | The players start on rock and paper, so they hunt each other; both AI are scissors. With 4 bodies the swap rule fires often: it is a three-way duel |
| 3 | 3 | 6 (2 / 2 / 2) | Small | One player per type |
| 4 | 2 | 6 | Small | |
| 5 to 8 | 1, 0, 2, 1 | 6, 6, 9, 9 | Small to 6 players, large (`BP_ArenaExtension`, `MinPlayers` 7) from 7 | `MinPerType` 2 from 7 bodies |
| 9 to 12 | 0, 2, 1, 0 | 9, 12, 12, 12 | Large | Three herds of three or four |

AI balls have no player state, so they are not on the results card and take no place.

## Finishing order

The Score module ranks players by total. Ties share a place. AI balls are left out of the Score module (they have no controller) and the game tracks their catches only for the fun log. `ResultText` is "`N` points". Check how the Score module breaks ties before building; if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_RPS_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 620 | Quick enough to chase across the small desk in about 4 s |
| `JumpZ` | 500 | A hop of about 128: clears pencils and erasers, not books or the pot, so tall props still break a chase |
| `bCanBoost` | on, "BOOST" | A lunge to catch, or a burst to escape |
| `BoostPower` | 3.0 | About 1300 |
| `BoostCooldown` | 2.5 | `ShieldSeconds` must stay above it |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0. The bounce is kept (unlike Zombie Tag's push), so a same-type ball can body-block a hunter for its herd.

**Every state against every button:** all three types have the same moves, so the restrictions are by state.

| State | Move | Jump | Boost | Catches | Can be caught |
|---|---|---|---|---|---|
| Frozen (before the round) | No | No | No (shared rule) | No | No |
| Hunting (any type) | Yes | Yes | Yes | Yes, the type it beats | Yes, by the type that beats it |
| Shielded (after being caught or a swap) | Yes | Yes | Yes | No | No |
| Under a ruler's push | Air control only | No (airborne) | Yes | Yes | Yes |

Check each with a test player and from a client, while turning, reversing and with nothing held.

## Arena

Units are cm, relative to the desk top (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the pencil pot's centre at desk height. `ViewScale` 1.2 (1.5 with the large desk). The desk's long sides run along X.

```
          top view, large desk 4000 x 2800 (small 2600 x 1800 inside it)
   +--------------------------------------------------------------+
   |  lamp          sticky note: ROCK                              |
   |      pencil          ____                  eraser             |
   |   +------------+    | ruler band (outer 30% of depth): only  |
   |   | books      |    | low props here, under 55 high          |
   |   +------------+     ...........................              |
   |          eraser     :  inner 40%: books, pot, case  :         |
   |   sticky note:      :         ( POT )             :  sticky   |
   |   PAPER             :  books            books     :  note:    |
   |                     :.............................:  SCISSORS |
   |   pencil      eraser                     pencil               |
   +--------------------------------------------------------------+
          rulers start at the long edges and slide in to the dotted lines
```

- **Desk top:** a slab 4400 x 3200 with a rounded wooden lip, so the large play area (4000 x 2800) has a border. Invisible Pawn-only walls, 800 high, on the large area's edge (tag `ExtensionWall`).
- **Small desk:** a play area of 2600 x 1800 in the middle, fenced by a ring of upright books 140 high (`SM_Desk_BookRow`, tag `NoExtension`) with invisible walls on its inner face (`NoExtensionWall`). `BP_ArenaExtension` with `MinPlayers` 7 opens the large area. Areas: about 470 m² small (Zombie Tag's small plot is 450) and 1120 m² large (its large plot is 1260).
- **Start notes:** three sticky notes (`SM_Desk_Note`, 300 x 300, flat) on a circle of radius 900 (small) or 1300 (large) round the centre at 90, 210 and 330 degrees, each printed with its type. Four spawn markers on each note (12 in all), 92 above the desk, at least 200 apart. Large-desk notes are tagged `Extension`, small-desk notes `NoExtension`, each with its own markers (24 markers, half switched off by the extension; check that `BP_MinigameSpawn` can be tagged this way, and if not, move the markers in `StartMatch`).
- **Tall props** (walls to loop round, only in the inner 40% of the depth so the rulers never cross them):
  - the pencil pot in the middle (radius 80, 240 high);
  - two book stacks (300 x 220 x 160) either side of the pot at x -900 and +900 (small) or -1300 and +1300 (large);
  - a pencil case (300 x 100 x 100) in the large area only.
- **Low props** (anywhere, under 55 high, so a ruler passes over them): pencils lying flat (400 long, 32 across; a ball rolls over them under the 45 step height) and erasers (120 x 60 x 50; a hop or a detour). About 6 pencils and 4 erasers small, 10 and 6 large.
- **Rulers:** standing on edge, their lower edge 60 above the desk on bulldog clips that run along the desk's lip at each end. They start at the play area's long edges and stop `SqueezeInset` of the depth in.
- **Jump check:** a 128 hop with the ball at 620 covers about 650 flat; the small desk is 2600 x 1800, so position still matters (more than twice the jump's reach, as level-design.md asks).
- **Colour language:** the wood desk is the pale safe floor; the rulers have red ends (will move); the type colours glow on the balls only; nothing on the desk is hidden as "out".

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_RockPaperStampede_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `FloorZ`; `Deal` (in `StageBall`), `SpawnBots` (in `StartMatch`, after the lobby closes), `CatchTick` (0.05 s), `Catch(Hunter, Prey)`, `Swap(Hunter, Prey)`, `RefillType`, `BotTick` (0.1 s), `SqueezeTick` (0.05 s), `ResetArena`; streaks (`Streak` map by player state); game-state class `BP_RPS_GS`, controller `BP_RPS_PC`, pawn `BP_RPS_Ball` |
| `BP_RPS_GS` | `BP_Minigame_GS` | Replicated: `TypeCounts` (three ints, for the HUD), `SqueezeStart` (server time, 0 before), `bSqueeze`. `bHideCount` on |
| `BP_RPS_PC` | `BP_Minigame_PC` | Movement defaults; `HowCardTitle` / `HowCardText` from its ball's `Kind`; creates `WBP_RPS_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_RPS_Ball` | `BP_Character` | Replicated `Kind` (RepNotify: swaps the cap and icon, plays the flip sound and puff on every machine), `ShieldUntil` (server time), `bBot`. Components `TypeCap` (replaces the hat during this game), `TypeIcon` (floating 100 above the ball, doesn't roll). AI: `Run Physics with No Controller` on, as in Zombie Tag |
| `BP_RPS_Ruler` | Actor, replicated, no collision | `Side` (expose on spawn). Every machine places it from `SqueezeStart` and the server clock |
| `WBP_RPS_HUD` | UserWidget | See UI |
| `DA_MG_RockPaperStampede` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Copied from Zombie Tag:**

- The tag check: `BP_MG_ZombieTag_GM.TagTick` (distance on the host on a timer), made swept and run for each hunter against the type it beats.
- The AI: the same character with no controller, steered by the game mode, from `BP_MG_ZombieTag_GM.Chase` (nearest target, a bonus for the current target, a penalty for a target another AI already chases, a trace ahead to slide along props, a sidestep when stuck). Added here:
  - **Flee:** if the nearest hunter is within `BotFleeRadius` and nearer than the nearest prey, steer away from the weighted hunters, bent toward the centre within 400 of a wall.
  - **Lead:** aim where the prey will be (`BotAimLead` x its velocity x the time to reach it), from Pins vs Balls' giant ball.
  - **Speed:** `BotSpeed`, set as the AI ball's `MaxWalkSpeed` on the host when it spawns; AI input is always length 1 (input scale also scales top speed). AI doesn't jump or boost.
  - AI never catches a shielded ball and ignores players of its own type.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log** (Lightning Rod). Events: `score`, `lead`, `catch` (value = points), `caught`, `swap`, `streak` (value = streak length), `types` (every 5 s: the three counts as one value, e.g. 433), `ruler` (a push).
- **Per-player pop** (Lightning Rod). This game sends the most pops at once: up to two per catch.
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets the AI count, `MinPerType` and the desk.

## Networking

- The host decides catches, types, swaps, streaks, scores, AI movement and ruler pushes. Nothing is judged on a client.
- Catches are a swept distance check on the host, so they come out the same whichever machine saw the bump, for AI and players alike.
- `Kind` and `ShieldUntil` replicate on the ball, and each machine applies the cap, icon, shimmer and sound from them (no multicast). Call `ForceNetUpdate` on both balls after a catch or swap.
- The fling and the ruler push use `LaunchCharacter` through the shared launch path, so `TrustUntil` covers them. Count corrections at 150 ms during a catch.
- The rulers carry no collision and move from `SqueezeStart` and the server clock on every machine.
- The HUD's prey and hunter markers are worked out by each player's HUD from the replicated `Kind`s, so each split-screen view marks balls relative to its own player.

## UI

**Definition:**

- `DisplayName` ROCK PAPER STAMPEDE.
- `Tagline` "Chase, flee, convert".
- `HowToPlay` "Chase prey, flee hunters!" (25 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` pencil yellow (1.0, 0.72, 0.1).
- `Icon`: the three type glyphs in a triangle of arrows.

**How-to card:** the shared card, with jump and boost rows. Per player, set on `BP_RPS_PC` from the ball's `Kind`, and refreshed whenever it changes:

| Type | `HowCardTitle` | `HowCardText` |
|---|---|---|
| Rock | YOU'RE ROCK! | Catch scissors. Run from paper. |
| Paper | YOU'RE PAPER! | Catch rocks. Run from scissors. |
| Scissors | YOU'RE SCISSORS! | Catch paper. Run from rocks. |

`bHowCardShow` stays off: the card shows in the ready check and intro only. During play the type line below does the job.

**Type look** (one per type, differing in shape as well as colour; the glyphs are white on a coloured `WBP_Badge` and drawn by `Tools/action_icons.py` like `T_UI_TickGlyph`):

| Type | Colour | Glyph | Cap on the ball |
|---|---|---|---|
| Rock | Orange (1.0, 0.5, 0.1) | `T_UI_RockGlyph`: a faceted lump | A craggy stone helmet |
| Paper | Sky blue (0.25, 0.55, 1.0) | `T_UI_PaperGlyph`: a sheet with a folded corner | A folded paper hat |
| Scissors | Violet (0.6, 0.3, 0.9) | `T_UI_ScissorsGlyph`: open blades | A crest of two open blades |

**HUD (`WBP_RPS_HUD`, over the shared HUD):**

- **Type line**, top centre under the clock, never hidden: a `WBP_Pill` in your type's colour holding "YOU ARE" + your badge + "CHASE" + the prey badge + "RUN FROM" + the hunter badge. It pops 8% and flashes white when your type changes.
- **Type counts**, beside it: three small badges with the number of balls of each type, counted on each machine from the replicated `Kind`s.
- **Prey and hunter markers** (screen space, drawn by each player's HUD from its own player's type, so split screen works):
  - each ball you can catch: a green solid ring round it on screen;
  - each ball that can catch you: a red ring of five triangles pointing in;
  - shielded balls: no marker;
  - only balls within 2500, and an edge arrow (green chevron or red triangle) for the nearest of each when off screen.
- **Shield bar** under your ball while shielded: a short white `WBP_Pill` bar that empties.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- The type cap on every ball and the type icon (glyph prism in the type's colour, 100 above the ball, turning slowly) on every machine.
- **Shield shimmer:** the ball and its icon flash white at 6 Hz while shielded.
- **Numbers:** a white "+3" over a catcher.

**Per-player pops:**

- Catcher: "CAUGHT A ROCK! +3" (gold); on a streak of 3 or more, "STREAK x3!" under it.
- Caught: "CAUGHT! YOU'RE PAPER NOW" (in the new type's colour).
- Swap, for the catcher: "SWAPPED! YOU'RE ROCK NOW" (in the new type's colour).
- Refilled after a leaver: "YOU'RE SCISSORS NOW".

**Shouts** (global only): "RULERS!" at 25 s left.

**Camera:** the default follow camera. Pins vs Balls' lesson applies: each player is told their side before the round (type dealt in `StageBall`, card in the ready check).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/desk.py`; import with `Tools/kit_import.py` (`await import_kit("desk")`); map with `Tools/rps_build.py`.

**Made on 20 December 2026** (first pass, in `KitGallery` as `Gallery/Desk`; not reviewed by Richard, not on a map). What differs from the table below:

- **Not made, use what exists:** the book stack is `SM_Giant_BookStack` at scale 1.15 (3.45 x 2.3 x 1.61 m); override its materials with `DeskCover`, `DeskPaper` and `CandyRed` to match the book row.
- **Collision is the visual mesh** (complex as simple) on the desk top, pot, pencil, eraser and case. The desk's grain is flush dark strips, not grooves.
- The three glyphs differ in outline (a wide lump, a sheet with a folded corner, an open V with ring handles) and the same outlines make the notes, icons and the scissors cap.
- The clip's body is 0.3 m tall so it sits on the desk's lip with its jaw at the ruler's lower edge. The ruler has ticks but no numbers (they would stretch when X is scaled).
- Weakest pieces: the rock cap (a boulder pile more than a helmet), the paper cap (a plain pyramid) and the scissors cap (thin edge-on). Judge them on moving balls.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Desk_Top` | 44 x 32 m slab, 1 m thick, rounded lip 0.3 m high round the edge, visible grain planks. Origin at the centre of the top | `Wood` (`MI_Kit_DeskWood`), `WoodDark` (`MI_Kit_DeskWoodDark`) for grain and lip | One flat box (the lip needs none: the walls block) |
| `SM_Desk_Leg` | 2.5 m square leg, 30 m long, under the desk for the intro. Origin at the top | `WoodDark` | None |
| `SM_Desk_BookRow` | 6 m row of upright books, 0.6 m deep, 1.4 m high, varied heights and spines. Origin at the foot of the row's centre | `Cover` (`MI_Kit_DeskCover`), `Pages` (`MI_Kit_DeskPaper`), `Spine` (`MI_Kit_CandyRed`) | None (invisible walls block) |
| `SM_Desk_Books` | Stack of three books, 3.0 x 2.2 x 1.6 m, offset. Origin at the foot centre | `Cover`, `Pages`, `Spine` | Box |
| `SM_Desk_PencilPot` | Pot 1.6 m across, 2.4 m tall, with six pencils and a ruler sticking out to 4.5 m. Origin at the foot centre | `Pot` (`MI_Kit_DeskPot`), `Pencil` (`MI_Kit_DeskPencil`), `Lead` (`MI_Kit_BoardCharcoal`), `Wood` | Cylinder hull, radius 0.8 m, 2.4 m |
| `SM_Desk_Pencil` | Six-sided pencil lying flat, 4 m long, 0.32 m across, sharpened tip, pink eraser in a metal band. Origin at the centre, on the desk | `Pencil`, `Wood`, `Lead`, `Eraser` (`MI_Kit_DeskEraser`), `Band` (`MI_Kit_Silver`) | One box, 0.3 m high |
| `SM_Desk_Eraser` | 1.2 x 0.6 x 0.5 m eraser, worn corner. Origin at the foot centre | `Eraser` | Box |
| `SM_Desk_Case` | Zip pencil case, 3.0 x 1.0 x 1.0 m. Origin at the foot centre | `Case` (`MI_Kit_Cloth`), `Band` | Box |
| `SM_Desk_Note` | Sticky note 3 x 3 m, 2 cm thick, curled corner, type glyph printed on it (three meshes: `SM_Desk_NoteRock`, `NotePaper`, `NoteScissors`). Origin at the centre of the bottom | `Note` (`MI_Kit_DeskNote`), `Print` (type material below) | None |
| `SM_Desk_Ruler` | Ruler on edge, 10 m long unit (scale X to the play area), 1.2 m tall, 0.12 m thick, painted marks, red ends. Origin at the centre of the lower edge | `Ruler` (`MI_Kit_DeskRuler`), `Marks` (`MI_Kit_BoardCharcoal`), `Ends` (`MI_Kit_CandyRed`) | None |
| `SM_Desk_Clip` | Bulldog clip 0.8 m, holds a ruler end. Origin at the jaw | `Band`, `Clip` (`MI_Kit_BoardCharcoal`) | None |
| `SM_Desk_Lamp` | Desk lamp, 12 m tall arm, scenery in a far corner outside the walls. Origin at the foot | `Lamp` (`MI_Kit_ChinaBlue`), `Bulb` (`MI_Kit_Sun`) | None |
| `SM_Desk_CapRock`, `SM_Desk_CapPaper`, `SM_Desk_CapScissors` | Type caps for a 0.25 m radius ball, origin at its centre, facing +X (like the hats) | `Type` (the type material below); scissors add `Band` | None |
| `SM_Desk_IconRock`, `SM_Desk_IconPaper`, `SM_Desk_IconScissors` | Glyph prisms 0.5 m tall, 0.1 m thick, origin at the centre | `Type` | None |

**New materials** (instances of `M_Kit_Master`; none of these names exists yet; check again before creating):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_DeskWood` | Pale honey oak (0.78, 0.58, 0.36) | `Variation` 0.12, `VariationScale` 600 |
| `MI_Kit_DeskWoodDark` | Walnut (0.36, 0.22, 0.12) | |
| `MI_Kit_DeskPaper` | Off white (0.94, 0.92, 0.86) | |
| `MI_Kit_DeskCover` | Bottle green (0.15, 0.4, 0.3) | |
| `MI_Kit_DeskPot` | Teal tin (0.2, 0.55, 0.6) | `Roughness` 0.6 |
| `MI_Kit_DeskPencil` | Pencil yellow (1.0, 0.72, 0.08) | |
| `MI_Kit_DeskEraser` | Pink (0.95, 0.5, 0.58) | |
| `MI_Kit_DeskNote` | Pale lemon (1.0, 0.95, 0.55) | |
| `MI_Kit_DeskRuler` | Light wood (0.92, 0.8, 0.5) | |
| `MI_Kit_DeskTypeRock` | Orange (1.0, 0.5, 0.1) | Emissive strength 0.6 |
| `MI_Kit_DeskTypePaper` | Sky blue (0.25, 0.55, 1.0) | Emissive strength 0.6 |
| `MI_Kit_DeskTypeScissors` | Violet (0.6, 0.3, 0.9) | Emissive strength 0.6 |

**Map** (`Tools/rps_build.py`, safe to rerun):

- desk top and legs, book-row fence and invisible walls with extension tags, a `BP_ArenaExtension` with `MinPlayers` 7;
- pot, book stacks, case, pencils and erasers as laid out above; three notes per area with their markers;
- the lamp and a giant chair back and window beyond as backdrop (simple boxes are fine until stage 4);
- a warm morning sun through the window, soft sky light.

Add a `Gallery/Desk` group to `KitGallery`, with the three caps on balls.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_RPS_CatchRock`, `S_RPS_CatchPaper`, `S_RPS_CatchScissors` | New | A catch, by the catcher's type: a stone clunk, a paper rustle-slap, a scissor snip |
| `S_RPS_Flip` | New | The caught ball's flip: a quick pop and whoosh |
| `S_RPS_Near` | New, short | A soft heartbeat-tick for your own ears only when a hunter is within 400 and closing. **A warning; it must be heard** |
| `S_RPS_Bell` | New | The school bell at 48 s, two rings. **The squeeze warning; it must be heard** |
| `S_RPS_Ruler` | New, 2 s loop | Wood scraping while the rulers move |
| `S_Music_Desk`, `S_Music_DeskIntense` | New, 38 s loops | Music; intense from 25 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_desk_audio.py`, modelled on `make_zombie_audio.py`.

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. The bell's strike rate is a guess at an electric school bell and may sound like an alarm clock.

## Fun test

**What has to be true** (stage 1):

1. Players feel pulled both ways at once: chasing one ball while watching another. That is what makes it not Zombie Tag.
2. Everyone always knows what they are and what to chase, even just after flipping.
3. The type counts swing: no type stays the biggest all round.

**Not Zombie Tag.** It shares Zombie Tag's tag check and AI, so check the difference on purpose:

| | Zombie Tag | Rock Paper Stampede |
|---|---|---|
| Your job | Run (or hunt, once bitten) | Run and hunt at the same time |
| Being caught | Permanent: you change side for good | A 3 s reset: you change side and play on |
| Scoring | Survive to the end | Catches, with streaks |
| Moves | No jump, no boost | Jump and boost |
| Bumps | A shove (`ModifyLaunch` override) | The normal bounce |
| Mood | Night, slow dread | Day, frantic |

Measure "both ways at once": the share of play time a player has both a prey ball and a hunter within 800. Healthy is over 30%. Under 15% means it plays as plain tag: shrink the desk or raise the AI count. Ask Richard after the third round: "Did this feel like Zombie Tag?" A yes is a failed gate.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand; repeat one round at 9 with test players):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Catches per player per minute (players trying) | 2 or more | Under 1: raise `CatchRange` or shrink the small desk |
| Seconds with both prey and hunter within 800 | Over 30% | Under 15%: see above |
| Largest type's share of bodies, averaged | Under 55% | Over 65%: one herd runs away; raise `MinPerType` |
| Swaps per round (6 bodies) | 2 to 6 | Over 10: the swap rule decides the round; raise bodies or `MinPerType` |
| Longest streak | 3 to 5 | Over 8: lower `StreakMax` or `ShieldSeconds` |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: last on 0 (it gets caught and never catches).
- WANDER: below anyone trying.
- A ball that only boosts every cooldown must not win.
- Hiding behind a book stack or in a corner scores nothing and is cleared by the rulers.
- A same-type herd riding together must not be safe forever: check that the type that beats it gets a big target, not a wall.

**Kill criteria:** after two rounds of tuning (`CatchRange` 60 to 90, `ShieldSeconds` 2.6 to 4, the small desk 20% smaller or larger), either Richard says it feels like Zombie Tag, or players can't say what they're chasing one second after a flip (ask in a screenshot). Then rework (one type at a time hunts, rotating every 15 s) or drop the game.

**Script scenario:** `Tools/mp_test/rps_round.py`, with 3 windows.

1. Before the round, read every ball's `Kind` on all three machines: they match, and the ready check shows each player's card.
2. In play, steer the host at a ball its type beats (find one, then drive at it, re-aiming every 0.1 s): a catch happens on every machine, the victim's `Kind` changes everywhere, the host's score rises by 2, the victim is shielded.
3. Steer a client at a ball its type beats: the same, judged from the client's side.
4. Make a swap: with 4 bodies, catch the lone scissors: both `Kind`s swap on all machines.
5. Cut the clock to 10 s: the rulers start on every machine and a ball left outside one is pushed in.
6. Repeat 2 and 3 at 150 ms of lag and count `Server: Error for` lines during the fling (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Rock Paper Stampede to the board with Tools/board.py (status Ready to build, priority
High, pitch "Chase, flee, convert"). In its body link docs/minigames/rock-paper-stampede.md. Don't change any
other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Rock Paper Stampede grey-box from docs/minigames/rock-paper-stampede.md, following
docs/minigames/README.md (stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("RockPaperStampede", "ROCK PAPER STAMPEDE", modules ["Score", "Timer"])
  and set the Timer to 75.
- If the fun log, per-player pop or head-count scaling (PlayersAtStart) aren't built yet, build them as the
  playbook describes.
- Build the desk from engine cubes and cylinders and existing kit pieces at the sizes in the Arena section
  (both areas, book-row fence, invisible walls with extension tags, pot, book stacks, pencils, erasers,
  three start notes with markers), from a rerunnable Tools/rps_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_RPS_GS,
  BP_RPS_PC, BP_RPS_Ball and BP_RPS_Ruler. Copy the tag check and AI from BP_MG_ZombieTag_GM (TagTick, Chase)
  as the Blueprints section says, made swept, with the flee and lead rules added. Use a coloured cone, cube
  and cylinder as placeholder type caps.
- Set each player's HowCardTitle and HowCardText from their type, and show a plain text type line.
- Fill DA_MG_RockPaperStampede and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, five rounds with 3 windows and one with 9
bodies, and report the fun_report numbers against the spec's Fun test table, including the "both ways at once"
share. Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't
start art or custom UI.
```

**Stage 2: network**

```
Network-test Rock Paper Stampede (docs/minigames/rock-paper-stampede.md, Networking and Fun test sections).
Write Tools/mp_test/rps_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every catch, swap, type change and ruler push from the client side as well as the host. Fix what fails,
then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Rock Paper Stampede HUD from the UI section of docs/minigames/rock-paper-stampede.md and the UI style
in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the type line, the
type counts and the prey and hunter markers, shown over a screenshot of the grey-box at 9 balls, and stop for
me to pick.
After I pick: build WBP_RPS_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_RockGlyph, T_UI_PaperGlyph and T_UI_ScissorsGlyph with Tools/action_icons.py, and build the markers,
shield bar, pops and numbers over balls. Check it by screenshot on host and client, and in split screen if
it can be started.
```

**Stage 4: art**

```
Make the Rock Paper Stampede art from the Art section of docs/minigames/rock-paper-stampede.md, following
docs/art-kit.md. Write Tools/blender/assets/desk.py (kit_lib helpers, TUNE values at the top, seeded, coarse
facets, collision as listed; caps for a 0.25 m ball like the hats), build it with build_kit.py, import with a
new Tools/desk_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_ instances after
checking the names are free), and add a Gallery/Desk group to KitGallery. Show me captures of each piece in the
lit gallery, and the three caps on balls, before placing them.
After I approve, switch Tools/rps_build.py from grey-box to the real pieces, set the sky and lighting, and
check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Rock Paper Stampede sounds from the Sound section of docs/minigames/rock-paper-stampede.md with a new
Tools/audio/make_desk_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the catch by type, the flip, the near-hunter tick for the local player only, the bell at 48 s, the ruler
scrape and the intense music from 25 s left. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Rock Paper Stampede has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; AI chases and flees
- [ ] Fun gate passed (numbers recorded below), including "doesn't feel like Zombie Tag"
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from catches
- [ ] HUD mock-up picked; HUD, markers and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- **Changed from the ideas doc:**
  - Shield 3.0 s, not 2.5, so it outlasts the 2.5 s boost cooldown.
  - With 2 players, two AI balls (4 bodies), not four. Four AI would be two thirds of the bodies, against the ideas doc's own rule that AI never makes up more than half.
  - The swap rule (catching the last of a type swaps the two balls) is new. Without it a type can die out, its hunters have nothing to chase and its prey have nothing to fear, and the round stalls.
  - The prey and hunter rings are screen-space HUD markers, not world meshes, so each split-screen view marks balls relative to its own player. World meshes would show one view's relations to both.
  - The squeeze is a launch from a moving line with no collision, because a sliding ruler with collision would move collision against predicted balls.
- Do `BP_MinigameSpawn` markers work with extension tags, or must they be moved in `StartMatch`?
- Does the Score module share places on a tie?
- Keep it away from Zombie Tag in playlists. Nothing enforces playlist adjacency yet (design rule 12).

## Playtest notes

None yet.
