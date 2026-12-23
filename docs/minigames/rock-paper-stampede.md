# Rock Paper Stampede

**Playable, reviewed 21 December 2026.** Registered and enabled. With a common decision cutoff the host won five of six 150 ms chases and averaged 88.7% more points than the clients. The network and fairness gates remain open. Tested by script only. See [playtest notes](#playtest-notes) for coverage and remaining work. Based on the [pitch](../minigame-ideas.md#3-rock-paper-stampede) and [build playbook](README.md).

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
3. **Catching.** Every 0.05 s the host checks each hunter against each ball of the type it beats. A catch is a centre-to-centre distance within `CatchRange` (70) during a common time interval in the two movement histories. The referee checks first entry because a boost at about 1300 crosses 65 cm a tick. Shielded and frozen balls neither catch nor are caught.
4. **A caught ball:**
   - turns into the catcher's type at once;
   - is launched clear, away from the catcher (`FlingOut` 800 horizontal, `FlingUp` 350);
   - is shielded for `ShieldSeconds` (3.0 s, longer than the 2.5 s boost cooldown): it can't catch or be caught, and flashes its white stripe while retaining the type colour;
   - loses its catch streak. It loses no points.
5. **Points.** A catch pays `CatchPay` (2) plus one for each catch earlier in the current streak, at most `StreakMax` (3) extra: 2, 3, 4, 5, 5, 5... The streak ends when you are caught.
6. **No type dies out.** If the caught ball is one of only `MinPerType` balls left of its type (1 with 6 or fewer bodies, 2 with more), the catch still pays, but the catcher and the caught **swap** types: the caught ball becomes the catcher's type and the catcher becomes the caught ball's old type. The caught ball is shielded as usual and the catcher gets `SwapShield` (1.5 s). Type counts stay the same, and the catcher is suddenly prey for the ball it just caught.
7. **A player who leaves** can empty a type. Then one random unshielded ball from the largest type becomes that type, shielded for `ShieldSeconds`.
8. **The squeeze.** From `SqueezeAtLeft` (25 s left, so 50 s), two giant rulers slide in from the desk's long sides over `SqueezeSeconds` (10 s), each stopping `SqueezeInset` (0.3) of the play area's depth in, so the last 15 s are played in the middle 40%.
   - The rulers have no collision. Every 0.05 s the host launches any ball on the outer side of a ruler's line inward (`RulerPush` 700 horizontal, 250 up), at most once per ball every 0.25 s or estimated round trip plus 0.05 s, whichever is longer.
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
| 2 | 2 | 4 (1 / 1 / 2) | Small | The players start on rock and paper. Paper chases rock, rock chases both AI scissors, and the AI chase paper. |
| 3 | 3 | 6 (2 / 2 / 2) | Small | One player per type |
| 4 | 2 | 6 | Small | |
| 5 to 8 | 1, 0, 2, 1 | 6, 6, 9, 9 | Small to 6 players, large (`BP_ArenaExtension`, `MinPlayers` 7) from 7 | `MinPerType` 2 from 7 bodies |
| 9 to 12 | 0, 2, 1, 0 | 9, 12, 12, 12 | Large | Three herds of three or four |

AI balls have no player state, so they are not on the results card and take no place.

## Finishing order

The Score module ranks players by total and shares places on ties. AI balls have no controller. Their catches count for the fun log only. `ResultText` is "`N` points".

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

The inherited bump scale stays at 1.0. Stampede ignores capsule contact with other pawns. Same-type balls steer apart within 76 cm and cannot hard-block a hunter. Passing through is deliberate (kept after hand play on 21 December 2026) and is now shown: on each machine, a ball within 80 cm of one of that machine's own balls (100 cm to let go) that neither can catch (same type, or either shielded) fades to half and plays `S_RPS_Pass` once a second at most. Shielded balls sit at 0.7. `BP_RPS_Ball.GhostLook` does it from replicated `Kind` and `ShieldUntil`; nothing new is replicated.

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
  - two book stacks (about 355 x 253 x 159) either side of the pot at x -900 and +900 (small) or -1300 and +1300 (large);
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
- **Head-count scaling** (High and Dry): the roster determines AI fill and the desk at thaw. The swap threshold uses current bodies, including AI.

## Networking

- The host decides catches, types, swaps, streaks, scores, AI movement and ruler pushes. Nothing is judged on a client.
- Catches are a swept distance check on the host, so they come out the same whichever machine saw the bump, for AI and players alike.
- `Kind` and `ShieldUntil` replicate on the ball, and each machine applies the cap, icon and stripe shimmer from them. A timestamped reliable multicast delivers each award and its sound. The number sums awards at the same server time. No score history is replayed on relevance. Call `ForceNetUpdate` on both balls after a catch or swap.
- The fling and the ruler push use `LaunchCharacter` through the shared launch path, so `TrustUntil` covers them. Count corrections at 150 ms during a catch.
- The rulers carry no collision and move from `SqueezeStart` and the server clock on every machine.
- The HUD's prey and hunter markers are worked out by each player's HUD from the replicated `Kind`s, so each split-screen view marks balls relative to its own player.

### Fairness experiment applied 21 December 2026

**Acceptance before the rerun.** Use the same twelve full-length, three-window assignments with three AI. Vary both orientations and all three rotations at 0 and 150 ms. At 150 ms no machine may win more than three of six rounds, counting a tie for first as a win for each tied machine. The host's mean must be between 75% and 125% of the pooled client mean. Report all correction counts, peak correction, positional separation, rejections and stalls even if scores pass. The baseline and the build below failed both gates. See [playtest notes](#playtest-notes) for the measured changes.

- **Clock.** The menu calls `NetEmulation.PktLag` on each machine, so 150 means 150 ms outbound in each direction, about 300 ms round trip. A ball at the measured 620 cm/s controller limit covers 93 cm in 150 ms, already farther than the 70 cm catch radius. Raw median owner/server separation grew from 17.81 to 108.21 cm. The 90.40 cm difference is consistent with transport plus frame scheduling. The earlier 150 ms runs had 2,340 correction lines and 101 stalls against other balls.
- **Server referee.** Keep the last ten accepted positions per ball. Stamp a host or AI sample at server time. Estimate a remote sample's age as half the server-side PlayerState ping, capped at 200 ms. Refuse to move the sample clock backward. Every 50 ms, `JudgeWindow` holds the unjudged portion of all trails until the oldest latest valid sample, at most 200 ms behind server time. End every sweep at that common cutoff or its last available point, whichever comes first. Start at the latest of `DecidedThrough`, the histories' oldest available times, both shield expiries and the 250 ms rewind cutoff. On time-up, latch the whistle time, allow 200 ms for final evidence and prohibit any later contact before calling the parent finish event. Skip empty intervals. Interpolate both paths there and solve for the first entry into 70 cm. Check the two paths and line of contact against blocking geometry. No extrapolation, teleport of live actors or client hit claims. This approximates a common clock, not the exact rendered position on a particular screen.
- **History boundaries.** Clear history on spawn, staging, rejection, conversion and shield grant. Changes during resolution still invalidate queued contacts. Use the historical direction for the fling. Order candidates by server contact time and retain the server lottery for ties at the same rounded microsecond. Pay, streaks, minimum and shields stay unchanged.
- **Movement experiment.** Only Stampede capsules ignore Pawn contacts. Solid props, desk and perimeter retain their original responses. Same-kind neighbours within 76 cm steer apart through local movement input, which the owner transmits in ordinary saved moves. This replaces hard body-blocks with soft separation. Unequal types pass through one another physically and the server adjudicates their contact. Catch flings and ruler pushes still use the shared multicast. A repeat ruler push waits the greater of 250 ms or estimated round trip plus 50 ms. The trust ceiling and lockout stay intact.
- **Camera.** Each locally controlled pawn shortens its own 400 cm spring arm near the book fence, raises its pivot and tips the lens down. The calculation uses the selected desk size and that controller's viewing direction. Camera lag is disabled locally so the eye cannot trail beyond the fence. The white outline remains as a fallback.
- **Regression coverage.** The new `rewind` regression injects controlled histories for a stack crossing, stale samples, changed role, active and expired shields, and a valid 175 ms hit. The chase also compares accepted positions to interpolated owner samples at their estimated timestamp. Report this residual separately from simultaneous peer distance. Inspect split captures as well as camera bounds.

## UI

**Definition:**

- `DisplayName` ROCK PAPER STAMPEDE.
- `Tagline` "Chase, flee, switch".
- `HowToPlay` "Rock beats scissors beats paper beats rock." / "Catch the type you beat to score." / "Caught? You switch type." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: empty (every action the controller allows).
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

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/RockPaperStampede.py`), tested by script only. `WBP_RPS_HUD` still draws what sits on the balls: prey and hunter rings, edge arrows, the shield bar and rivals' +N. Its type strip and type counts are gone.

- **Status, bottom right:** "YOU ARE ROCK" in your type's colour.
- **Alert** when your type changes in play: "NOW SCISSORS!" in the new colour, for a catch or a swap alike.
- **Bar under the clock:** the last ten seconds before the rulers move, with a ruler (`Tools/hud/games/party_glyphs.py`), then full and locked while they slide. **Held warning:** "RULERS IN 3".
- **Card** in the countdown: "YOU'RE ROCK!" (below).

**In the world:**

- The type cap on every ball and the type icon (glyph prism in the type's colour, 100 above the ball, turning slowly) on every machine.
- **Shield shimmer:** the stripe and icon flash white at 6 Hz while shielded.
- **Numbers:** a white "+3" over a catcher.

**Per-player pops:**

- Catcher: "CAUGHT A ROCK! +3" (gold); on a streak of 3 or more, "STREAK x3!" under it.
- Caught: "CAUGHT! YOU'RE PAPER NOW" (in the new type's colour).
- Swap, for the catcher: "SWAPPED! YOU'RE ROCK NOW" (in the new type's colour).
- Refilled after a leaver: "YOU'RE SCISSORS NOW".

**Shouts** (global only): "RULERS!" at 25 s left.

**Camera.** The follow camera rises and tilts down near the book fence independently for each local view. Pins vs Balls' lesson applies: each player is told their side before the round (type dealt in `StageBall`, card in the ready check).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/desk.py`; import with `Tools/kit_import.py` (`await import_kit("desk")`); map with `Tools/rps_build.py`.

**Made on 20 December 2026** (first pass, in `KitGallery` as `Gallery/Desk`; not reviewed by Richard, not on a map). What differs from the table below:

- **Not made, use what exists:** the book stack is `SM_Giant_BookStack` at scale 1.15 (about 3.55 x 2.53 x 1.59 m); override its materials with `DeskCover`, `DeskPaper` and `CandyRed` to match the book row.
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

**Script scenario.** The executable regression is `Tools/mp_test/rock_paper_stampede.py`. Run it with two windows for the forced conversion checks, then six and seven players across four windows for layout and result checks. The original three-window test plan follows.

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
- [x] Created with `new_minigame`, definition registered and enabled
- [x] Playable with AI chase and flee
- [ ] Fun gate passed (numbers recorded below), including "doesn't feel like Zombie Tag"
- [x] Returns a finishing order in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from catches
- [x] HUD, markers and pops built using the existing sticker references
- [ ] Owner selection of a HUD mock-up
- [x] Gallery checked by screenshot and map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- **Changed from the ideas doc:**
  - Shield 3.0 s, not 2.5, so it outlasts the 2.5 s boost cooldown.
  - With 2 players, two AI balls (4 bodies), not four. Four AI would be two thirds of the bodies, against the ideas doc's own rule that AI never makes up more than half.
  - The swap rule (catching the last of a type swaps the two balls) is new. Without it a type can die out, its hunters have nothing to chase and its prey have nothing to fear, and the round stalls.
  - The prey and hunter rings are screen-space HUD markers, not world meshes, so each split-screen view marks balls relative to its own player. World meshes would show one view's relations to both.
  - The squeeze is a launch from a moving line with no collision, because a sliding ruler with collision would move collision against predicted balls.
- **Starts.** The extension toggles visibility and collision. The base `StageBall` still enumerates every marker in the world, including hidden ones. Stampede gives each marker a second tag such as `Small0` or `Wide5` and looks up the exact slot by the player's rank in BallIndex order. The deal repeats as players arrive and when the lobby closes. Each note gets the four corners of a 200 cm square. The rock note would straddle the boundary at radius 900 or 1300, so its centre is 190 cm inside the ruler. The triangle faces the classroom window.
- **Two players.** The table's prose wins over its numerical order. One human starts as rock, one as paper, both AI as scissors (1 / 1 / 2). The first rock catch can convert an AI without swapping. The first paper catch on the sole rock swaps both roles. With three or more players, round up to 6, 9 or 12 bodies.
- **Direction of contact.** Who rolled into whom has no effect. The referee checks the winning direction only. A reversed hunter/prey check pays nothing. A real contact between two different unprotected types always has a winner, even when the losing ball initiated the bump.
- **Ties.** Score counts strictly higher totals, so tied players share a place. Catches and streaks live on the pawn, which is replaced each round. The match result and points live on player states. Controller-free AI never occupy a result row.
- **Playtest questions.** Can players read the folded boat as paper immediately after a swap? Do the simultaneous attack and escape decisions feel different from Zombie Tag? The `both` log sample is 1 when both other types are within 800 cm, including shielded bodies. Average it per player to estimate the share of the round.
- Keep it away from Zombie Tag in playlists. Nothing enforces playlist adjacency yet (design rule 12).

- **Contested catches.** The server clips both paths to their shared history window, shield expiries and the rewind cap described in Networking. It solves for the first entry into the 70 cm range and resolves oldest contact first. Entries rounded to the same microsecond draw lots on the server using one shuffle of the candidate list. Recheck type and shield after every award. A protected overlap that ends before expiry never pays.
- **Joining and leaving.** Re-deal during countdown on a roster change and check again before thaw. Freeze the selected footprint until the next round. During play a joiner takes a bot's slot, type and position if possible, otherwise a free note slot. Seed the sweep at the arrival position and grant a normal shield. Never exceed 12 bodies. After departures, use `MinPerType` plus one above six current bodies, recompute the lead and restore missing types. If fewer than three bodies remain, add AI to keep the triangle playable.
- **Collision exceptions.** The desktop, pencil pot, pencils, erasers, stacks and case block on their visible triangles. The notes are nonblocking flat prints with a clipped corner. The books are fence dressing over straight Pawn-only walls that ignore cameras. Rulers and clips are nonblocking markers for the authoritative moving push line. They do not push by mesh collision.
- **Movement.** Server trust applies to remote humans at thaw or admission for 0.35 s and after launch for at most 0.8 s. An active window cannot extend and is followed by a 0.35 s lockout. Both movement flags clear on expiry or rejection. The server allows a 70 cm burst above a budget of 850 cm/s, raised to 1750 during trust and launch recovery. A sample over budget or more than 150 cm/s above the current speed limit is rolled back and excluded from catches. This bounds a casual-game compromise. A logged prediction residual measures departure from constant velocity, distinct from network correction size or peer position gap.

## Playtest notes

### 22 December 2026 — steady camera at the fence (tested by script only)

Richard's two-player hand playtest: bumped against the book fence, the camera climbed up and over it, which threw him off.

**Cause.** `BP_RPS_Ball.FenceCamera` (local pawn tick) shortened the 400 cm arm toward 0 near the fence, raised the pivot to 412 cm and tilted the lens to -90°. Measured before: 150 cm from the fence the arm was 99 cm, pivot 335, pitch -75.6°; at the fence the arm was 0 and the camera looked straight down. The fence book rows have no collision; the walls behind them already ignored cameras, so the climb was only this graph.

**Change.**

- `FenceCamera` no longer touches the arm. It keeps the class settings everywhere: 400 cm, pivot 100 up, lag on.
- Instead, a fence row between this machine's camera and its own ball dithers out and comes back when the view clears. The row is found with a slab test (`FenceSlab`) on the segment from the ball to `FollowCamera`, against the row's bounds padded by 30 cm. It eases at speed 5 to 85% faded.
- The rows are the `SM_Desk_BookRow` actors tagged `Extension` or `NoExtension`. `FenceSetup` gives them this machine's fading copies of their three materials, once.
- New assets: `M_RPS_FenceFade` (copy of `M_Kit_Master`, masked; scalar `FenceFade` from custom primitive data 0 → `DitherTemporalAA` → opacity mask), and `MI_RPS_FenceCover`, `MI_RPS_FencePaper`, `MI_RPS_FenceRed`.
- New `BP_RPS_Ball` variables: `FenceRows`, `FenceNow`, `FenceReady`, `FenceI`, `FenceGoal`, `FenceVal`. Local only, nothing replicated.

**Results** (host, 2 players). Arm 400 / pivot 100 / pitch -35° at the middle of the desk, 150 cm from the fence, at the fence, along it, in the corner, and with the stick pitched to -55°. Client at the fence and in the corner: the same arm, and 1 or 2 rows faded. No Blueprint runtime errors. Captures are in `Saved/Playtest22/`: `rps_before_*.png` and `rps_after_*.png` (`mid`, `near`, `wall`, `wall_side`, `corner`, `wall_steep`), and `rps_client_wall.png` and `rps_client_corner.png`.

**Open:**

- In the corner, the moving ruler's red clip (`BP_RPS_Ruler`, unchanged) can hide the ball; the outline fallback still shows it.
- In the middle of the desk, the giant book stack can do the same. It is not a fence row, so it doesn't fade.
- In split screen the fade would be shared by both seats. Split screen is on hold.

**Shared fix found on the way** (all third-person minigames). Hidden engine-cube walls placed with default collision block the Camera channel, so the spring arm collapses against them. `BP_Minigame_PC` now sets every hidden `/Engine/BasicShapes/` static mesh actor to ignore the camera, once per map (`WallsIgnoreCamera`, rerun when the game state changes). Maps affected: High and Dry (7 walls), Lightning Rod (24), Zombie Tag (8; its overhead camera doesn't use an arm). See [the framework](../minigame-framework.md).

### 21 December 2026 — pass-through cue after hand play, scripted PIE only

Richard asked why balls pass through each other. The pass-through is deliberate: a catch is a host distance check, and blocking would launch prey before the catch and let herds wall off a hunter. It stays, and now reads as intended:

- New `M_RPS_Ball`: a copy of `M_Ball`, masked, with a `Fade` scalar through `DitherTemporalAA` into opacity mask. `ApplyColour` builds the type material from it instead of `M_Ball`, so other games' balls are untouched.
- `BP_RPS_Ball.GhostLook(Now, Dt)` runs each tick on every machine. It handles the ghost range and the shielded 0.7 described in [Controls](#controls), easing at speed 12. Variables: `FadeNow`, `FadeSet`, `GhostNow`, `GhostWas`, `WhooshAt`, `GhostRange` 80.
- New `S_RPS_Pass` (0.38 s soft band-passed whoosh, `Tools/audio/make_rps_pass.py`, `SCL_Effects`). Nobody has heard it.
- `DA_MG_RockPaperStampede.HowToPlay` "Chase prey, flee hunters! Balls pass through each other." (replaced on 22 December 2026)

`Tools/mp_test/rps_ghost.py` (host and client, 150 ms one way, no runtime errors):

| Case | Host's view of the client ball | Client's view of the host ball | Own balls |
|---|---|---|---|
| Same type, apart | 1.0 | 1.0 | 1.0 |
| Same type, overlapping (host ball held on the client ball) | 0.5 steady | 0.51–0.95; the client sees the host ball 150 ms late while the test chases a ball that same-type steering pushes away | 1.0 |
| Apart again | 1.0 | 1.0 | 1.0 |
| Other type, shielded 3 s | 0.7 | 0.7 (its own ball) | 1.0 |

The forced-contact regression (`Tools/mp_test/rock_paper_stampede.py`, round, 2 players, 150 ms) still converts. Rock caught on the client and paper on the host, with the swap and squeeze as before, and results 2–2. Captures are in `Saved/MinigamePass/RockPaperStampede/`. `rps_ghost_same_host.png` shows the dithered half-fade.

Learned:

- The type cap and icon on a faded ball stay solid. That helps you read what you passed through, but a hand check should confirm it doesn't look like a bug.
- Teleporting a client-owned ball from a test fights its owner's moves. Move the host's own ball onto it instead.
- After the first test the fade got a 20 cm let-go margin so it doesn't flicker at the edge of the range. That margin was not re-measured.

### 21 December 2026 — common decision cutoff, scripted PIE only

**Both 150 ms targets failed.** All 72 cases ran. Every score and win triple below lists host, client 1 and client 2 in that order. The original local-view chase at 150 ms determines acceptance. Six 75-second rounds per cell used the same mirrored index and role assignments. The comparison gives all drivers one identical snapshot of targets at least 175 ms old. The snapshot uses owning positions and server roles. Drivers still know their own current position. Scoring stayed at 2 / 3 / 4 / 5.

| One-way lag | Local-view wins | Mean scores | Equal-view wins | Mean scores | Local-view corrections | Median / p95 / peak simultaneous gap cm |
|---|---|---|---|---|---|---|
| 0 ms | 3 / 1 / 2 | 45 / 27.83 / 32.17 | 3 / 2 / 1 | 23.67 / 26 / 16 | 26 | 17.48 / 22.73 / 179.51 |
| 50 ms | 2 / 1 / 3 | 40.17 / 35 / 46.5 | 5 / 1 / 0 | 26.67 / 17.83 / 15.5 | 323 | 54.91 / 67.56 / 249.42 |
| 150 ms | 5 / 0 / 1 | 39 / 23.33 / 18 | 2 / 2 / 2 | 27 / 22.33 / 20 | 1,041 | 112.24 / 131.51 / 367.93 |

**Crossings.** The earlier hunter won all 18 scripted path pairs with a 30 ms lead and all 18 live straight approaches with an observed 96–102 ms lead. Each machine won twice in each control at each lag. This tests a known ordering, leaving exact ties and obstructed or turning approaches as separate questions.

**Steering.** At 150 ms the host earned 149 points from AI and 85 from humans. The clients earned 75 and 66 from AI, 65 and 42 from humans. Streak bonuses accounted for 46.4% of the host’s overall lead. On equal views the host still scored 27.6% more than the pooled client mean. At 50 ms equal views increased the gap. Six rounds and different evolving targets cannot isolate cause. The test records per-input target IDs, positions, accepted native move timestamps and the server cutoff separately. It uses half ping in gameplay. Native timestamps have independent client clocks.

**Contact.** No shared pair launch or named bump victim in the 36 chases. All six capsules ignored Pawn. At 150 ms on local views the three players were caught 40 / 34 / 44 times and pushed by a ruler 16 / 11 / 13 times. These are separate game events. There were nine rejected samples, zero logged movement stalls and a 334.11 cm peak correction. The median error at estimated move time was 8.45 cm, with a 307.4 cm peak. Keep the network and hand-play checks open.

**Regression after the common cutoff.** All 15 scripted checks passed, including the 175 ms rewind, shield and geometry guards, contest, double catch, bounded trust, roster changes, two-, six- and seven-seat rounds, showdown points and board return. The 150 ms two-player conversion interval still logged 18 corrections. In the seven-seat split results all rows were visible but the heading and footer met the viewport edges and were partly clipped.

### 21 December 2026 — earlier pairwise history, scripted PIE only

**Fairness failed.** Each run used three PIE worlds with one scripted player each and three AI. Two orientations and three rotations balanced machine, index and starting role. Drivers steered towards visible prey in their own world for 75 seconds. All twelve rounds reached identical results across peers and reset scores. No Blueprint runtime errors. Wins and means are in host, first client, second client order. Gaps are median / 95th percentile / peak in cm.

| Outbound lag | Wins | Mean points | Correction lines (peak cm) | Rejected / stalls | Simultaneous gap | Gap at estimated move time |
|---|---|---|---|---|---|---|
| 0 ms | 3 / 1 / 2 | 41.17 / 30 / 30.33 | 11 (34.05) | 0 / 0 | 17.62 / 22.43 / 100.65 | 9.52 / 13.66 / 95.69 |
| 150 ms | 4 / 0 / 2 | 41.50 / 12.50 / 28.33 | 1,073 (347.20) | 5 / 3 | 103.38 / 129.54 / 353.82 | 7.01 / 26.79 / 335.81 |

The 150 ms host won more than three rounds and scored 103% above the pooled client mean of 20.42. The earlier build won six and averaged 63.33 against 8.50. Corrections during scored play fell from 2,340 to 1,073 and stalls from 101 to three. Including staging, the new build logged 1,269 corrections at 150 ms. There were 3,028 suppressed checks during scored play. Median estimated age was 176.46 ms. Ping, local rendering and movement packet timing differ. The small median error at the estimated move time does not guarantee a fair award or smooth play.

**Remaining bias.** The host caught AI 56 times, the two clients combined 57. Host against clients was 33 catches and clients against host 18. Those pairwise sweeps finished at different times, so a later-arriving earlier contact could miss payment. This prompted the bounded wait and steering controls above. The collision and timing changes ran together, so this comparison cannot isolate their individual effects.

**Regression.** The three-player 150 ms rewind case rejected a path through a book stack, stale data, a changed type and protected contact. A hit 175 ms ago paid only when protection had expired before contact. Contest ordering, a second contact, shield expiry, bounded trust, countdown roster changes and join/rejoin with two and ten starters passed. The two-seat rounds at both lags and six- and seven-seat rounds at 150 ms agreed on deals, ruler travel and results. Those four short rounds logged 0, 18, 33 and 95 corrections respectively. The zero-correction goal remains open. Larger tests used split seats in up to four windows. The sampled cameras were inside both desk footprints. In the seven-seat host and client captures the edge view now looks down at the player over the books. Check the steep pitch transition by hand. Two-player zero-lag travel through the Lobby shelf passed. Showdown awarded 10 and 7 match points. Both board worlds returned to round two in the same finishing order. Opening, contact and finish were staged.

### 20 December 2026 — scripted PIE only

The map uses the original desk kit with new `stampede` and `classroom` pieces. The new rock helmet, paper boat and scissors with a gold pivot have matching note prints and floating icons. See [the kit notes](../art-kit.md#minigame-art-sets-20-december-2026). The art table above describes the original brief. The build checks complex-as-simple collision on each solid mesh. Book rows use the specified Pawn-only boundaries. The lamp sits on the next desk. The concept shows oversized balls, four pencils and a single fence. The game keeps 25 cm ball radii, six or ten pencils, four or six erasers, the outer fence visible around the small one and the zip case on the wide desk only. Lighting is paler and the book rows are more regular than in the concept.

**Blueprint decisions.** `OnPlayersKnown` creates controller-free AI. `Catch` performs the swap inline and stores streaks on round pawns. The server samples relative motion every 50 ms. Each machine positions rulers from the server clock. A nearby ruler between local camera zero and its pawn hides its stick locally so it cannot cover that ball. Clips, clock and push line remain active. This camera rule and the floating icons' gentle turn towards the camera need a split-screen check.

**Readability.** The shared score card covered the beginning of the long title. Stampede now shows it only during play. The shared player colour identifies a name on the scoreboard. The centre strip explicitly names the type alongside its glyph, prey and hunter. The boat replaces the folded sheet throughout. `Tools/rps_icons.py` draws the icon and tintable masks. The existing `UI/Style/T_UI_TickGlyph` remains shared. All nine supplied Stampede sounds and music tracks are wired. Listen for the local heartbeat, bell, scrape and music transition in particular.

**Regression.** With the saved map open and PIE stopped, run `python Tools/board/mcp.py py Tools/mp_test/rock_paper_stampede.py`. It restores the play settings and saves captures in `Saved/rps/`. The checks use forced contact and advance the clock to the last ten seconds. They passed on the following listen-server runs.

| PIE players | Lag | Observed |
|---|---|---|
| 2 | 0 and 150 ms | 1/1/2 deal. Reversing the hunter check did nothing. Client rock converted AI scissors, host paper converted client rock, then AI swapped on the last scissors. Caps, icons, material colours, shields, type counts and scores agreed. The rulers pushed the host inward. Both players shared first with 2 points each. |
| 6 | 150 ms | Small desk, 2/2/2, no AI. Both rulers moved inward. Six tied at zero. |
| 7 | 150 ms | Wide desk, 3/3/3 with two AI. Rulers reached ±1102 cm at the sample. Seven tied at zero. The editor warned about GPU memory with seven windows. |

All four final short runs logged zero `Server: Error for` lines. The longer chase below still had corrections, so the network gate remains open. A separate two-player disconnect removed the sole rock. The server reassigned a scissors AI to rock with 2.72 s of shield left at inspection and restored 1/1/1. A three-window HUD stress check added six extra AI in PIE for twelve balls on the small desk. The initial snapshots matched at 4/4/4. The last sample caught a host change to 3/5/4 before the clients updated. This tested crowded rendering only.

**Match paths.** Two PIE players travelled from F6 and from the single-game lobby catalogue to the correct map with different role cards. With the playlist restricted to Stampede and the round ended early after a 2–0 catch, showdown awarded 10 and 7 match points. The board test used the opening-roll helper and ended the board round early. Both worlds went from Magma Foundry to Stampede and back to board round 2 with roll order [0, 5]. These were scripted shortcuts through the real travel paths.

**Full rounds.** Three local PIE worlds with 150 ms lag, three AI and automated nearest-prey steering played two full 75 s free-play rounds. All machines agreed on results and the next deal restored six bodies with zero scores. The rulers moved from ±900 to ±360 cm. The first run scored 73/13/13 with 429 server movement corrections. The second scored 79/14/10 with 47 corrections. The first build applied the shared launch trust window immediately, accepted owner positions for 1.25 s after launch and briefly on thaw or close contact, and restored movement checks outside those windows. This is a casual-game tradeoff. The server still judges every catch. The second run also logged 20 temporary movement stalls in collisions. There are still corrections during active play.

**Fun log.** The second run had 54 catches including AI, five swaps and a longest streak of seven. Human-controlled slots driven by script scored 23, six and five catches and had both other types within 800 cm for 89%, 77% and 88% of samples respectively. The largest type averaged 46.7% of bodies. The host led throughout both rounds. The large lead and streak length need hand testing before tuning. These scripts do not pass the five-round fun gate, lazy-player tests or comparison with Zombie Tag.

**Still to test.** Play by hand, listen to the mix, repeat the full chase after a clean editor restart and test 8–12 real players, split screen, Steam and a packaged build. Check the player name against the changing role, target marker overlap in a crowd and whether a player can identify the type to chase one second after a flip.
