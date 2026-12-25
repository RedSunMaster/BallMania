# Board game

[The Crater](board-loop.md) is the dedicated cookie jar map. Magma Foundry hosts the race. Both use the same board classes and have been tested by script only.

The board game mode (Wii Party's Board Game Island or Pummel Party style, see [game design](game-design.md)): players roll, move along spaces and play a minigame each round. Concepts for seven themed boards are in `BoardConcepts/` (Tide Turner, Sugar Switchback, Midnight Freight, Frostbite Peak, Spooky Hollow, Toybox Circuit, Magma Foundry).

**State (20 December 2026):** Magma Foundry is modelled and dressed, and has turns, dice, movement, forks, space effects and an ending (see [Turns and dice](#turns-and-dice)). A minigame after every round sets the next round's turn order (see [Minigames between rounds](#minigames-between-rounds)). On 20 December 2026 it got two modes, a race and cookie jars, new spaces, a player die and a mine cart, and the island was rebuilt much bigger (see [Two modes](#two-modes)). The lobby can start either mode. Tested only by script, with up to four players; not yet played by hand.

## Scale: 30 to 40 minutes

- A round is about 3 to 3.5 minutes: a turn phase of 1 to 1.5 minutes plus a minigame of 1.5 to 2.5 minutes (ready check, round, podium).
- The main route takes 48 moves. Choosing the drawbridge at 17 rejoins at 29 after three intermediate spaces, saving eight moves. The shortest route takes 40.
- Every board has one risky shortcut that saves about 8 to 11 spaces (Magma Foundry's drawbridge saves eight moves with three spaces in place of eleven).

## Space language (all boards)

`Kind` on `BP_BoardSpace`. "Race" is the race to the temple, "jars" the cookie jar mode (see [Two modes](#two-modes)).

| Kind | Mesh | Colour and icon | Race | Jars |
|---|---|---|---|---|
| 0 | `SM_Board_StartPad` + `SM_Magma_StartArch` | plain stone and basalt START gate | departure | departure and cart return |
| 1 | `SM_Board_Space_Blank` | plain stone | no effect | no effect |
| 2 | `SM_Board_Space_Red` / `SM_Board_Space_Loss` | red down arrow / cookie −3 | back 3 | lose up to 3 crumbs |
| 3 | `SM_Board_Space_Yellow` | yellow up arrow +3 | forward 3 | same |
| 4 | `SM_Board_Space_Purple` | purple, question mark | **chance:** the player rolls a number die, forward or back 2 to 5 | **chance:** win or lose 2 to 5 crumbs |
| 5 | `SM_Board_Space_Green` | green, fork arrows | a fork: choose the way when passing it; it counts as a space and does nothing when landed on | the same |
| 6 | the temple | golden temple | reaching it wins | absent |
| 7 | `SM_Board_Space_Orange` | cyan, opposing arrows | **swap:** the player rolls a player die, which picks another player, and the two pieces fly to each other's space | the same |
| 8 | `SM_Board_Space_Charcoal` | charcoal | **eruption:** the player rolls a player die, which picks a target, then rolls a number die of 3 to 5, which sends it back that many | the target drops 5 crumbs |
| 9 | `SM_Board_Space_Cyan` | yellow up arrow +8 | forward 8 | same |
| 10 | `SM_Board_Space_Brown` | red down arrow −8 | back 8 | same |
| 11 | rail stop | invisible track on the original island | unused | absent |

- **Luck for the trailing players.** On a chance space the odds of good luck (forward, or winning crumbs) are `FwdChance` = 0.35 + 0.4 × (rank - 1) / (players - 1): 35% for the leader, 75% for the last.
- **The player die favours the leader.** Swap and eruption weight each other player by (players - rank + 1)², so the leader comes up most.
- **Moving back** follows each space's `Prev` and stops at the start.
- **Effects chain in Cookie Grab, not in the race** (24 December 2026, quick check by script only, long tests pending). In Cookie Grab the space a piece ends on after forward 3, forward 8, back 8 or a swap counts too, with "CHAIN x2!" called out first (`JarEffect`, `ChainLink`, `ChainGo`, `ChainLand`). Each space goes off once a turn (`ChainSeen`), so a chain always ends; `ChainMax` (6) is a safety cap. Only the turn player sets spaces off. Racing, landing at the end of an effect's own move still does nothing (`bEffectMove`, `NoChain`).
- **The jar covers its space.** In Cookie Grab the jar can stand on kinds 1, 2, 3, 4, 7 and 8 (`JarOK`). Landing there without buying does nothing else ("THE JAR COVERS THIS SPACE"); after a purchase the jar has moved off, so the space goes off.
- **Alone on the board**, swap and eruption do nothing ("NOBODY TO SWAP WITH").

Pucks are 2.2 m across, sink 35 cm below the ground and have no collision. Each local `BP_Board_GS` calls `BP_BoardSpace.ApplyMode` when replicated `Mode` changes. It turns only puck meshes, and only their yaw. Actor transforms and route links stay fixed. Every frame, also while paused, `BP_Board_GS.FacePucks` turns each puck's numeral to read upright in the view of the local player whose turn it is (else seat 0): with C the camera, P the puck and U the camera's up vector, the flat vector (P − C)·U.z + U·(C.z − P.z) is screen-up on the ground, and the numeral's up (mesh +X) points along it. The maps' saved yaws use the same rule from the island's centre (`magma_layout.puck_yaw`), so a puck reads upright before the first tick too (21 December 2026). The fork acts on departure, the temple finishes or starts a ride and the invisible rail stops are never landing spaces.

## Magma Foundry

Map `Board/Maps/Board_MagmaFoundry`; concept `BoardConcepts/07-magma-foundry.jpg`; screenshots of the first island in `docs/screenshots/2026-12-19/magma_*.png`.

Rebuilt on 20 December 2026 to be "large and spanned out" (Richard's note on the feel of Wii Party's Board Game Island; the design is our own). A volcanic island at dusk, about 180 × 160 m (`ISLAND` holds the half extents, 90 × 80 m, before the coast wobble), climbed from a beach start pad to a golden temple on the summit, through zones joined by bridges:

- **Beach start:** the start pad on the south beach.
- **Geyser field:** steam vents, a sinter basin and scorch pools.
- **Lakeshore** along the lava lake.
- **Foundry works:** a crucible on a gantry at the head of the lava fall, on the temple plateau; on the ledge below, a yard off the route with a smelter, gears, ingots and two braziers; and an iron bridge over the lava fall.
- **West ledge** and the **crystal grotto:** rock arches, big blue crystals and a blue light.
- **Ridge** and the **summit temple**, trophy inside.
- **Shortcut:** a green fork space; the rope drawbridge across the lava is 3 spaces (yellow, chance, red) that skip 11. The gimmick (the bridge goes up or down, vents erupt) isn't built.
- **Mine-cart track:** from the temple down the east cliffs on trestles, through a tunnel arch and along the south beach back to the start: 35 invisible rail stops, about 8 m apart (`RAIL_SPACING`), from the head of the line by the temple (two braziers mark it) to 3.5 m before its end by the start pad, where an empty cart is parked. The corners are rounded (`TRACK_PATH`), and the ride stays on the rails all the way. Only the cookie jar mode uses it.

Numbers: spaces 6 m apart (`SPACING = 6.0`; 3.3 m on the first island). 48 spaces from the start to the temple on the main route (start and fork included), plus the drawbridge's 3. Across both: 24 blue, 6 chance, 5 yellow, 5 red, 3 swap, 3 eruption, 2 geysers and 1 lava chute, plus the start and the fork (`B24 E6 Y5 R5 W3 X3 G2 C1` in the layout's report). The jars to win are `BoardJarTarget` on the game instance, copied to the game state's `JarTarget`. `build()` reports "spaces 50, props 894".

### How it is built

Three scripts, all safe to run again:

1. **`Tools/magma_layout.py`**: the single source of the layout. It is pure Python and runs in Blender, in the editor and from a terminal. It holds the routes, the space pattern, the lava shapes, the height function `height(x, y)` the terrain is made from, the prop scatter rules, the bridge crossings and the stairs. `python Tools/magma_layout.py` prints route lengths and space counts and writes a plan view to `Saved/MagmaPlan.png`. **Change the board here**, then rebuild both of the following.
2. **`Tools/blender/assets/magma.py`** (`build_kit.py -- magma`): every mesh. It builds the board spaces, the island pieces made for this layout (`SM_Magma_Terrain`, `_Lava`, `_Sea`, `_Foam`, placed at the origin) and the props. See [art-kit.md](art-kit.md#pieces).
3. **`Tools/magma_import.py`** makes the `MI_Kit_Magma*` and `MI_Kit_Board*` materials (and the jar's `M_Board_Beam`) and imports the meshes; `await import_magma([names])` imports only the named ones. **`Tools/magma_build.py`** builds the map: `make_map()` copies the minigame template (sky sphere, cel-shade post process, fog, clouds) and strips its scenery, `make_sky()` makes the dusk sky `Board/Materials/M_MagmaSky`, and `build()` places everything in outliner folders under `Board/`. It places the spaces, chains the rail stops goal → rails → start, and numbers `Index` in the order start, spaces, goal, rails. On 20 December 2026 it reported "spaces 50, props 894"; after the polish passes the same day, "spaces 50, props 859, collision {'ok': 934, 'wrong': []}".

`build()` refuses to place anything that would be wrong in the map. It runs `magma_layout.check()` first (the same check `python Tools/magma_layout.py` prints: geysers and pools clear of the routes, the lava fall only ever going down, the gantry and the foundry yard clear of the temple and the fall, the mine-cart track on land, the ground under every route and bridge deck). After placing the terrain it traces the imported `SM_Magma_Terrain` along the routes and stops if the mesh is more than 0.1 m off `height()`: a stale terrain mesh (Blender build or import skipped) is caught there. Every prop, gear, ruin, geyser and crystal is placed on the traced terrain mesh, not on `height()`, and the build ends with a collision report. `gallery()` adds the `Gallery/Magma` group to `KitGallery`.

```
"G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- magma
# in the editor (execute_python):
exec(open("G:/Documents/Projects/BallMania/Tools/magma_import.py").read()); await import_magma()   # or import_magma(["SM_Board_CookieJar", ...])
import importlib, sys; sys.path.insert(0, "G:/Documents/Projects/BallMania/Tools")
import magma_layout, magma_build; importlib.reload(magma_layout); importlib.reload(magma_build)
magma_build.build()          # with Board_MagmaFoundry open; it refuses to run on any other map
```

Lighting: the template's sun is turned low and warm (pitch -17), the fill light is violet, the fog is thin and orange-violet, and four orange point lights sit over the lava. The template's clouds were spread into a ring 220 to 360 m out. The world settings' game mode is `BP_Board_GM`. `Cam_Overview` and `Cam_Top` are placed cameras for screenshots.

### What was learned

- **Lay out the board in one shared module and check a plan view before modelling.** The first plan had an island far bigger than its route, and a shortcut that skipped 28 spaces. Both were fixed in minutes in the plan, not in the map.
- **The shortcut's saving depends on where it leaves the route.** Across a central lake, the bridge skips everything round the lake. Leaving later on the shore cut the saving from 28 spaces to about 11.
- **Blender to Unreal mirrors Y.** `to_ue(x, y, z) = (100x, -100y, 100z)` and yaw becomes `-yaw`. A mesh's Blender +Y axis (the bridges and stairs run along it) is Unreal's local -Y, so the yaw that points it from A to B is `atan2(dx, -dy)`. A positive roll then tilts its far end up. The first pass had both bridges sloping the wrong way.
- **Open sheets (terrain, sea, lava, surf) must be wound facing up and built with `finish(recalc=False)`.** The normal recalculation can flip a whole open sheet. The sea was wound the other way and didn't show at all until rewound.
- **A height-field mesh is only as fine as its grid.** The lava fall's channel was narrower than the 1.5 m terrain grid, so a ribbon at the analytic height was buried. It now rides on the highest of the nearby grid samples.
- **Glowing materials go yellow fast.** Lava and crystals read as yellow until the base colour was dark red and the glow strength was about 1.5 to 2.2, with little green in the glow colour (see also [Effects built from kit meshes](art-kit.md#effects-built-from-kit-meshes)).
- **Small props are read as something else.** Dark smoke puffs looked like floating rocks, and pale ones still did, so the vents have no static smoke now (the geysers keep their steam columns); glowing berries on a round shrub looked like eyes; orange fern tips that curled into the ground looked like carrots. Berries are now matte red and spread over the top, and fern tips are dull.
- **Template clouds sit round a small arena.** On a 100 m island they were in the camera's way; spread them out.
- **Place props on the mesh, not on the height function.** The terrain is `height()` sampled every 1.5 m with jitter, so it can be half a metre off between samples; trees and grass placed on `height()` floated or sank. `magma_build.py` traces the terrain mesh, takes the lowest of several points round each prop's footprint (`ground_ring`), and skips spots that aren't flat enough for that kind (`RULES` and `PROP_FOOT` in the layout). Jitter is switched off near routes and bridges so the path stays flat.
- **Every carve and lift in `height()` must know about every route, bridge and lava shape.** The first island carved only the walking routes: the stone ramp ran through a 26 m ridge, a rock rose through the rope bridge, the grotto walls buried the west stairs and a geyser pool cut into the causeway. Bridges now carve the ground below their deck (`bridge_near`, `deck_z`), cliffs start at the corridor edge `EDGE`, the coast blend stops before the shelves, and `check()` asserts the result, so a new feature that breaks a route fails the build instead of the map.
- **Lava ribbons need their own height along their length.** The fall was laid on the terrain and went uphill in places and floated in others. It now follows `fall_z(u)` (explicit heights per point that only go down), the terrain is carved 0.6 m below it, and the river follows `river_z`. A ribbon wound the wrong way faces down and is invisible from above: wind `[r0[c], r1[c], r1[c+1], r0[c+1]]`.
- **Stairs need even risers and to land on the ground they join.** The first stairs were pucks with 1.25 m steps and a 0.6 m lip at the top. They are 24 steps with exact tops, inset by `LAND` at each end, with side walls. Bridges are likewise inset by `bridge_ends` and scaled to the gap.
- **A plaza counts as a route, so "keep off the route" rejects a whole plaza.** The foundry yard came out empty and its braziers walked through it onto the cliff, because `route_dist()` is 0 everywhere inside a plaza. Things placed inside a plaza use `route_dist(x, y, plazas=False)`, and a build that places too few warns.
- **A tier under a much taller one needs room for a slope.** The yard was cut 11 m from the 33 m temple plateau and left a sheer black wall 21 m high. Where two routes or plazas at different heights are about equally near, `route_z` now blends their heights over 1.5 m first (`z_firm`), and the summit crown rises over a run that grows with its height above the ledge.
- **Check the board camera against the terrain and the tall props.** The turn camera looks in from outside the island, so on ledges with a cliff behind them it saw rock. The camera now rises when a trace hits the terrain. Props have no camera collision, so they are kept out of view at build time instead: `blocks_camera()` tests a strip from each stop toward its camera that widens by 0.3 m per metre (the spaces either side of the piece are in the frame too). Trees, columns, big rocks and totems that fail are not placed; geysers get shorter steam, and the smelter is scaled down and moved round the yard until it passes. Stops whose camera the terrain blocks (the grotto, the foundry ledge, the summit) get `AimTurn`'s high fallback eye instead (`_fallback_eyes()`, found the same way), and a prop that would stand big in that steep frame (in a 30° cone, taller than 0.3 m per metre from the eye) fails too. Without this the grotto's crest crystals filled the lower third of every grotto camera.
- **Lava that meets the sea or a lake needs its bed kept above the water.** The river's channel was carved below sea level near the mouth, so the sea filled it and the lava hung over water. The bed now stays 3 cm over the sea, and the ribbon stops where the ground drops into it. The fall's ribbon is 15% wider than its carved channel, with a bank each side, so its edges tuck into rock instead of hanging over a slope.
- **Give each prop kind its own random stream.** With one shared stream, asking for one more brazier moved every vent and pebble placed after it.
- **A channel's keep-out must not count plazas.** The fall is kept off the routes so it never cuts a ledge, but measuring that from the plazas too buried 4 m of it under the gantry's shelf: the fall vanished into rock and came out again 6 m lower. It now measures from the routes, track and bridges only (`route_dist(plazas=False)`).
- **Colour lava banks by the lava's own height.** The river falls toward the sea, so painting faces under `LAVA + 0.25` as scorched lit up banks 1.3 m above the river at its mouth. `_scorched()` compares with `river_z(u)`. Where the ground drops under the sea the river's ribbon now sinks under the water instead of ending in a cut edge.
- **Keep features apart in the layout, not by nudging actors.** The gantry stood inside the temple and the foundry on the lava fall. Both have their own plaza now (`GANTRY`, `FOUNDRY_C`), and the geysers and pools were placed by a small random search against all the routes, which is why their positions are written out by hand.
- **Overhangs:** the temple and start pad hung over cliffs. The temple has a foundation reaching 4 m down, and the start pad sits on a flat plaza (`PLAZAS` in the layout).

## Turns and dice

The saved colour array `GI.BoardOrder` sets both the next turn order and the awards. `RestorePS` uses the original index before `ResumeOrder` filters missing colours. Gold gives a d6 to first in fields of two or more. Silver gives a d3 to second in fields of three or more. Solo gets neither. `PS.Bonus` replicates the unspent award. `RevealRoll` consumes it and records the colour in `GM.Spent` to prevent a second claim after reconnecting. Unspent awards can return with their owner in the same round.

### How a game goes

1. A board game starts from the lobby (host setup: Mode "Board race" or "Cookie Grab", see [lobby.md](lobby.md#game-settings-screen)), from the dev menu ("BOARD RACE OF 9 ROUNDS" or "COOKIE GRAB OF 3 ROUNDS") or by opening `Board_MagmaFoundry` or `Board_MagmaLoop` directly. The board waits for the roster, then plays the opening fly-through (see [Opening and pacing](#opening-and-pacing-21-december-2026)). On return from a minigame a shorter version (glide 2.5 s, hold 0.6 s) turns to the first roller's space and settles there; it no longer visits the jar (22 December 2026). Both entries show the round number and who rolls first. The board skips ready-up and the countdown. Minigames still run their usual entry sequence.
2. Stage 12 is the opening in round one: after the fly-through it waits, with no time limit, until every player has pressed jump (Ready). The prompt offers the optional space tour with `{primary}` (Q or left trigger) beside it. Any player can start the shared tour. The initiating player can end it early, which returns to the ready screen. `Server_Tour` calls `RequestTour` while `TourNext` advances every 3.65 seconds. `TourSpot` and `EventText` replicate. `AimTurn` frames each real example. The last stop in jars is the active jar. Round one then runs a simultaneous roll-off (stage 13). Solo skips it.
3. The roller sees **YOUR TURN!** and a jump icon with **ROLL**. Everyone else sees the roller’s name and colour. Jump or Enter starts the throw. There is no time limit (`RollWait` 0; a test script may set one). The ball squashes, jumps and hits the floating dice. They tumble and bounce twice before settling. The server draws at the press and the HUD shows the result only after landing. A single bottom counter follows the remaining moves through forks. Pieces roll at constant world speed, so wide gaps take longer.
4. **A fork:** the piece stops and two arrows (`BP_BoardForkArrows`, `SM_Board_ForkArrow`) lie flat on the ground 2.45 m out from the fork space, each pointing along its way (laid on the ground by a Camera-channel trace and tilted to its normal, Z flattened to 0.6). The highlighted arrow is yellow, glowing, larger (1.5 against 1.1) and slides up to 14 cm along its way; the other is cream. The highlight starts on the shortest way to the goal (`BP_BoardSpace.BestExit`: the temple in a race, the jar in the jar mode), which also keeps a small gold notch. There is no text at the fork (the name and distance pills, `WBP_ForkTag`, were removed on 22 December 2026). The mover steers the highlight with the stick, d-pad, arrow keys or WASD toward an arrow on screen (`PickByScreen`), Q or a shoulder swaps, and the HUD shows only "{jump} GO". **Mouse:** moving the mouse shows the cursor (`SetInputMode_GameAndUIEx`, as the pause menu does), hovering an arrow highlights it and a left click takes that way (`BP_Board_PC.ForkMouse`, `MouseHover`, `MouseArrow`: the cursor ray is cut with the arrow's plane and tested against its 120 by 100 cm shape); when the fork ends the cursor hides again and the game takes the mouse back. The highlight replicates through `Server_ForkHover` so watchers see it move. There is no time limit (`ForkWait` 0); test players and bots take the best way.
5. **Landing** uses short action callouts. The tutorial carries the explanations. `Preview` walks the route to `Destination` for the pulsing ring and midpoint camera before a fixed or chance move. It stops predicting at unresolved forks or a ride. `BackStep` and `BeginMove` start after 1.8 s. A second effect is suppressed with `NoChain`. The standings use `RankOf`, with turn order breaking ties.
6. **A round** ends when everyone has had a turn. MINIGAME TIME! is called out and everyone travels to a minigame picked from the lobby's playlist. Its finishing order is the next round's turn order: back on the board, pieces, crumbs and cookies are where they were and ROUND n - X ROLLS FIRST is called out. The last round is called out as FINAL ROUND and has no minigame after it.
7. **The end:** see [Two modes](#two-modes) for how each mode is won and ranked. The usual results card and winner camera follow, and the winner's piece is the one the camera circles. From the lobby everyone then goes back to the lobby; in free play the board starts again from the start pad.

A player who joins during a game starts on the start pad and takes the last turn of each round. A player who leaves loses their piece and their place in the order; if it was their turn, the next player's turn starts. A player who comes back during the same game gets their space, crumbs and cookies back (they are saved by ball colour).

### Classes

All in `Board/Core`; made by `Tools/board_setup.py`. Their graphs are written in the Blueprint DSL in `Tools/board/src/*.bp` (with tokens), expanded into `Tools/board/*.bp` by `python Tools/board/gen.py`, and written into the Blueprints by `board_setup.write_graphs()`.

| Class | Parent | Holds |
|---|---|---|
| `BP_BoardSpace` | Actor | `Index` (its place in the map's list, set by `magma_build.py`), `Kind` (see the [table](#space-language-all-boards)), `Next`, `AltNext` (a fork's second way), `Prev` (for moving back), `ToGoal` (spaces to the temple, the shortest way), `NextLabel`/`AltLabel` (the fork's two names). Placed by `magma_build.py`. |
| `BP_Board_PS` | `BP_Minigame_PS` | `OpeningFace` (replicated), `OpeningKey` (server), `OpeningDie` and `OpeningClock` (local), plus `Space`, `Jars` and `Piece` (the player's ball), all replicated. Crumbs are the match's cookies, `MatchPoints` on `BP_Minigame_PS`. `Tokens` is no longer used (still in the Blueprint). |
| `BP_Board_GS` | `BP_Minigame_GS` | replicated `TurnPlayer`, `Stage`, `Dice`, `MovesLeft`, `BoardRound`, `MaxRounds` (0 for no limit), `Order`, `ForkSpace`, `StageDeadline`, and for the new spaces `TieRound`, `TargetFace`, `PickBalls` (six player colour indices), `PickResult` (-1 while it spins), `EventText` (the prompt's event words), `FocusPS` (the piece being hit, which the cameras follow), `EventDie` (the die waiting at stage 14), `bRiding` (a piece in the mine cart) and `JarShowUntil` (when the cameras stop showing a moved jar); spawns this machine's die and gives each piece its player's look |
| `BP_BoardLife` | `Actor` | what one piece looks at, feels and when it hops; local to each machine, for show only ([the pieces are alive](#the-pieces-are-alive-25-december-2026)) |
| `BP_Board_GM` | `BP_Minigame_GM` | the whole turn flow, host only. Settings on the class defaults: `MaxRounds` 9 for race, 12 for direct jars, `StartTokens` 5 (crumbs), `RollWait`, `EventWait`, `ForkWait` and `JarWait` 0 (no time limits; above 0 only for test scripts), `RollSpeed` 1250 cm/s, `EventSpeed` 1600 cm/s, `RollDuration` and `PickTime` 2.1 s, `RideTime` 0.13 s a rail stop, `JarCost` 15 and `JarStep` 0 (a flat price), `JarTarget` 3, `JarAway` 4000 cm, `bMinigames` (true; tests turn it off to stay on the board). `SpaceList` holds the spaces by `Index`. `IsAhead` ranks two players. Test events: `DevPlace(Player, Space)`, `DevMode(Mode, Jars)`, `DevJar(Space)`, `DevPurse(Player, Shards, Jars)` and `PrepJars`. |
| `BP_Board_PC` | `BP_Minigame_PC` | roll, fork and jar keys (sent with reliable server events such as `Server_Roll`, `Server_Fork`), the board camera (faster while riding the cart, the opening fly-through `IntroShot`, the 8.6 s visit to a new jar `JarShot`), the board HUD. Jump and boost are off. The turn camera looks in from outside the island, away from `ArenaCentre` (Unreal 200, 200, 0, the island's middle); when the terrain blocks its view of the piece (a Camera-channel trace in `AimTurn`), it looks down from higher and closer instead. |
| `BP_BoardDie` | Actor | Local only. `Mesh` shows the regular, gold or silver die. `PlayerDie` shows `SM_Board_PlayerDie` at the same scale, with six flat `Mini0` through `Mini5` portrait planes. `Subject` selects an opening roller. |
| `BP_BoardJar` | Actor | the cookie jar: a floating `SM_Board_CookieJar` in a gold beam (`SM_Board_JarBeam`, `M_Board_Beam`), on the jar's space. |
| `BP_BoardCart` | Actor | the mine cart (`SM_Magma_MineCart`). Local, not replicated: it parks on the first rail stop and follows the riding piece while `GS.bRiding` is set. |
| `Board/UI/WBP_BoardHUD` | User Widget | top pill ("ROUND n / max", or "ROUND n" with no limit, plus "FIRST TO n COOKIES" in the jar mode, and whose turn, in the ball's colour), prompt pill at the bottom (`WBP_PromptLine` with key icons, including the prompts for stages 7 to 9), turn order card on the left ("n to go" in a race, "n jars  m crumbs" in the jar mode), callouts in the middle |
| `BP_BallMania_GI` (shared) | Game Instance | the board match across travel: `BoardActive`, `BoardMap`, `BoardRound` (rounds finished), `BoardRounds` (lobby setting, 0 for no limit), `BoardMode` (0 race, 1 jars), `BoardDef`, and per ball colour `BoardSpaces` (space `Index` + 1, 0 for none), `BoardTokens` (now crumbs), `BoardJars`, plus `BoardJarSpace` (the jar's `Index` + 1) and `BoardOrder` (ball colours in the last minigame's finishing order). Events `SaveBoardJars(Ball, Jars)` and `SetBoardMode(Mode, JarTarget)` (for tests). |

The board itself is a minigame for the framework: `Board/DA_Board_MagmaFoundry` and `Board/DA_Board_MagmaLoop` are its definitions ("MAGMA FOUNDRY" and "THE CRATER"), so free play and the dev menu can start it.

`GS.Stage` says where a turn is. The HUD, the die and the camera all read it.

| Stage | Meaning |
|---|---|
| 0 | between turns |
| 1 | waiting for the roll |
| 2 | `Dice` holds the main face, `BonusFace` the optional second face and `MovesLeft` their sum. `RevealRoll` consumes the award and publishes the move count. |
| 3 | moving |
| 4 | at a fork |
| 5 | landed |
| 6 | game over |
| 7 | the player die spinning (`PickBalls`; `PickResult` -1 until it stops) |
| 8 | an event's number die, over the turn player (`Dice` 0 while it tumbles) |
| 9 | at the cookie jar |
| 10 | an event moving pieces (moves back, swaps) |
| 11 | `DoRoll` has accepted input. `Dice` and `BonusFace` are available for the animation. The counter remains zero. |
| 12 | The opening: fly-through, then the ready screen with the optional tour. A null `TourSpot` means no tour is running. |
| 13 | Simultaneous opening throws. `TieRound` is 0, 1 or 2. |
| 14 | an event's die waits for the turn player's press. `EventDie` says which: 7 the player die, 8 the number die. After the press the stage is 7 or 8. |

`BP_Board_GM.BoardRoster` polls every 0.2 s for staged pieces and the expected roster. `StartMatch` calls the parent for bookkeeping, then starts immediately. `BeginBoard` publishes the first `TurnPlayer` before `OpeningBanner`. On return the banner comes 1.6 s before the fly-through ends and `StartTurn` follows 2.6 s later. `BP_Board_PC.FrameBoard` eases the eye and look point together over 1.5 s when the subject changes or the wanted view jumps more than 6 m (a new stage). `AimTurn` keeps the radial camera and its high terrain fallback.

The shared `WBP_MinigameHUD.Construct` collapses sample results, spectator, title, toast and countdown widgets before the first draw. `WBP_ReadyCard.Tick` now checks the game state is still valid on travel. No shared game mode, game state or player controller changes are needed.

**Opening order.** `OpeningBanner` calls `OpenContest` on a new multiplayer board. `OfferContest` has no time limit: it waits for every player's press. `Server_Roll` accepts each player's press through `RequestRoll`. `DevOpening(Player, Value)` takes 0 for random or 1–6 to test the tie path. `CheckContest` iterates the live order every 100 ms and waits until every die has landed (2.65 s on the host clock). `FindTie` clears only tied faces. `OpeningKey` stores the throws in hundreds, tens and units so a second throw cannot overtake an earlier higher score. `ScoreContest` shuffles before sorting to randomise exact ties after two retries. `FirstBanner` follows 1.2 s after the last die lands and displays the winner for 2.6 seconds. The order card grows back to normal size. On return from a minigame `ResumeOrder` still uses the finishing order.

**Throw.** `BP_Board_GS.DrawPiece` keeps the jump out of `Track`, `DrawPos` and the shared slot. The wind-up lasts 120 ms, then a 130 cm arc peaks at 350 ms and ends at 580 ms. The die height uses the hat component bounds with a 45 cm minimum above the centre. `BP_BoardDie.Follow` starts `ThrowCue` on contact. The 1.65 s flight has arcs of 225, 78.75 and 21 cm. Stage 2 starts at 2.1 s. `LandCue` and `ThrowCue` are optional. At 150 ms packet lag the slow-motion PIE burst sampled first motion at 0.372/0.367 s and settlement at 2.013/2.007 s (host/client game time). Waiting for stage 2 to start aiming used to cause the visible correction.

`Turn` maps local +X, −Y, +Z, −Z, +Y, −X to faces 1–6 via `FaceRots`, then aims +X at the local camera. Silver has the pip counts 1,2,3,3,2,1. At normalised flight time t the shortest rotation from `StartRot` to this target uses u = 1 − (1 − t)². Compose a spin of (360,720,1080) degrees times u, which ends at identity. A missing value keeps spinning and recaptures the starting orientation. The same local clock runs across stages 11 and 2. Movement still waits for `RevealRoll`.

**Player faces.** `DealFaces` fills distinct seats by weighted sampling and awards repeats by weight divided by the next seat number, before the wait at stage 14. `SpinPick` makes the weighted draw at the press, among the players on the die. The shuffled six colour IDs replicate as `PickBalls` and the winning index, from the press, as `TargetFace`. `PaintMini` calls `BP_BallStudio.Make` and binds that player's render target to `Shot` on a dynamic `M_BoardPortrait`. This masked material outlines the ball and hat, omitting the ready-card circle. Both original mesh slots share one blue material so the mesh's raised disc blends into its body. `PickReveal` sets `PickResult` and `FocusPS`. The camera follows the victim while the die stays off screen over the original roller. The HUD shows `TargetImage` beside the coloured name while the camera eases to the player before `PickGo`.

`StartHop` still drives every segment. For ground travel, duration is distance divided by speed plus 60 ms for each 120 ms acceleration or braking ramp. `HopTime` is obsolete. `GroundRoll` traces around the authored segment and bounds vertical correction so a missing surface under a bridge cannot drag a piece down. `PreviewSlots` reserves the arrival slot before motion, `ClearLane` shifts bystanders to the sides, and `ReleaseLane` recentres the previous space after 0.13 s. `SpotFor` orders occupants by ball index and splits groups larger than six across two rings. For 2 to 12 players, the closest stationary pair is at least 107 cm apart for 90 cm bodies. The outer ring extends beyond the puck. The logical space changes at arrival. The temporary space override during reservation is synchronous. Keep latent actions out of it.

### Rebuilding

In the editor's `execute_python`, not while playing (`board_setup.py` refuses to run during Play In Editor). `board_setup.py` must be `exec`'d, not imported: it uses the `call_tool` global of the `execute_python` script.

```
python Tools/board/gen.py   # in a terminal first: expands Tools/board/src/*.bp into Tools/board/*.bp

exec(open("G:/Documents/Projects/BallMania/Tools/board_setup.py").read())
await setup()             # Blueprints, variables, components, class defaults, the definition
exec(open("G:/Documents/Projects/BallMania/Tools/board_results.py").read()); await race_defaults()
exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_board_hud()
await write_graphs()      # every graph, in the order SPACE, DIE, JAR, CART, GS, GM, HUD, PC; write_graphs(["BP_Board_GM"]) for one
```

The shared Blueprints (Game Instance, lobby game mode, host menu, dev menu) aren't in `Tools/board/`: they are changed with partial DSL writes of only the changed events. A DSL write adds and replaces but never deletes, so an event taken out of a source stays in the Blueprint until it is deleted by hand (the old `LavaLuck` is still in `BP_Board_GM`).

`Tools/board/mcp.py` talks to the editor's MCP server from a terminal: `read`, `write` (a DSL write and compile), `py` (runs a Python file in the editor and returns the last line's value) and `look out.png ex ey ez tx ty tz [fov]` (a scene capture of the editor world, used to check the map).

With `Board_MagmaFoundry` open, `magma_build.spaces_only()` places the `BP_BoardSpace` actors again from the layout, linked in order with the fork, the rails and `ToGoal` worked out, and sets the map's game mode. `build()` does this too.

### Testing

`python Tools/mp_test/run.py Tools/mp_test/board_motion.py` starts in Lobby and travels in PIE. It captures the opening, roller and watcher, a throw, and a timed client burst with 150 ms dev lag. The motion samples include mesh rotations. Use `MEASURE_SPEED = True` for an eight-space telemetry run without screenshot stalls. `start_board_pie` starts from Lobby and travels in PIE so the mode is set before staging. It checks for unsaved maps before opening Lobby. `MODE` selects race or jars on turns, paths, leave and minigame. The jar effects test changes modes during the test and most-jars is specific to jars.

With four PIE players and dev lag at 150 ms, median horizontal client speed per segment ranged from 1238 to 1248 cm/s across eight segments. The 5.05 m and 20.1 m stretches took 0.404 and 1.608 seconds of scheduled travel. Including tick quantisation they measured 0.43 and 1.61 s. Typical 5.7 m segments measured 0.47 to 0.49 s. One sample had no horizontal displacement at a handoff. The measured body was roughly 42 pixels on a 482-pixel-high viewport. Captures at all 52 non-rail stops showed the active piece. Close cameras show fewer stops around bends. The first roll was live at the 3 s sample after both a race and a jar minigame. Those return checks sampled every half second.

- `python Tools/mp_test/run.py Tools/mp_test/board_turns.py`: two players, short waits, logs the turn state on the host and on the client every 2 seconds.
- `python Tools/mp_test/run.py Tools/mp_test/board_fork_mouse.py` (The Crater, host and client): the fork arrows lie flat along their ways with no pills; the mouse hovers and clicks an arrow from the client's window and then the host's (synthetic Slate input through `WidgetExecutor`); then a crumb gain and loss (`DevPurse` +3 / −3) make a burst on both machines. Writes `Saved/MpTest/fork_mouse.json` and `fork_mouse_*.png`.
- `python Tools/mp_test/run.py Tools/mp_test/board_return.py`: two players, a round, a minigame and back; checks the return intro focuses on the first roller, not the jar, and that both machines show each player's payout as a gain burst after the intro.
- `python Tools/mp_test/run.py Tools/mp_test/board_paths.py`: a yellow boost, a fork chosen from the client window (the drawbridge), and the host reaching the temple, with screenshots in `Saved/MpTest/board_*.png`.
- `python Tools/mp_test/run.py Tools/mp_test/board_minigame.py`: three players, two rounds. After round 1 it travels to the minigame, ends it after 25 seconds, and logs the saved state, the finishing order, the restored pieces and the new order; then the board's end and the fresh board. `MODE` (0 race, 1 cookie jars) and `JARS` at the top pick the mode, set with GI `SetBoardMode`.
- `python Tools/mp_test/run.py Tools/mp_test/board_leave.py`: three players; a client leaves on its turn and joins again, and gets its space back. It logs `MatchPoints` and `Jars`. Rejoining restored Main_20 in both modes.
- `board_jars.py` exercises race space effects. `crater_network.py` covers jar choices, distances, route types, trail and first-to-two. `crater_bots.py` runs six rounds for four players.

`board_turns.py`, `board_paths.py` and `board_leave.py` set `bMinigames` off so they stay on the board.

Checked this way (19 December 2026): turns alternate, dice 1 to 6, hops, blue, red, purple and yellow, the fork from a client, the ending and the results card, and the client showing the same state and piece positions as the host. Also checked: three and four players, the order set from the minigame (Cookie Crumble, Cookie Run, Pins vs Balls), pieces and tokens restored, a player leaving on their turn and coming back, and a board game started from the lobby's host menu returning to the lobby.

Checked on 20 December 2026: everything in `board_jars.py` above; in `board_minigame.py`'s jar mode three players' crumbs went from 13 to 23 across a Sumo round, the spaces and the jar's space came back, and the end ranked by jars then crumbs; in its race mode no crumbs were paid. `board_paths.py` (the fork, yellow and the goal) still passes on the new map.

Not checked: anything by hand, a gamepad, Steam, a solo game, a full 12-round or no-limit game, and how a 30 to 40 minute game feels.

### What was learned

- **A piece is the player's own ball, unpossessed.** `StageBall` disables native movement replication. The host sets `BP_Board_PS.RollTo` and `Cruise` per segment and updates `Track` along the ground. `BP_Board_GS.DrawPiece` advances `DrawPos` locally at `LocalRate`, uses `Track` for height, large corrections, easing into slots and special moves, rotates only `Ball` by distance over the 45 cm radius, and reuses the existing name tag with the board player state after the character tick. Hats remain upright. Pieces scale to 1.8× on the board.
- **An unpossessed ball loses everything that comes through its pawn.** The customise look (pattern, trim, hat) isn't replicated on the ball, and a saved colour arrives through `Server_SetLook` after the ball is unpossessed, so it changed the player's colour but not the ball's. The first game showed two blue balls and named the wrong winner. The board game state now copies the look, `ColorIndex` and (25 December 2026) `LookMain` from each player state onto its piece every frame, on every machine.
- **Keep dice local.** `BP_Board_GS.ReceiveBeginPlay` spawns two `BP_BoardDie` actors. The second has `Extra` set and uses `SM_Board_DieGold` or `SM_Board_DieSilver`. `Subject` can override the default turn player. Both use `Follow` and `Turn` with `FaceRots`. The die meshes appear only during stages 1, 11, 2, 7, 8 and 13. The spare ring marks the destination independently.
- **Base the board on the minigame classes.** The board inherits callouts, the dev menu, results and the winner camera. The board overrides `StageBall`, `StartRound`, `FinishMinigame`, `DeclareWinner` and `ResetArena`.
- **No waits that act for the player** (21 December 2026). Rolling after 10 seconds and the long way after 8 rushed real players. Test players (dev menu TEST PLAYERS) now act for themselves from their own controller (`BP_Board_PC.DevBoard`), and scripts set `RollWait`/`ForkWait`/`JarWait` above 0 when they want the old auto play.
- **A new stage hides from old checks** (25 December 2026). Look for tests such as "stage is less than 12" as well as "equals". The leaver check had one and would have left the board stuck at stage 14.
- **Key saved state by seat, not by player.** Player states are new after every travel, but `BallIndex` (the seat) survives seamless travel through `ReceiveCopyProperties` and comes back for a player who rejoins. So the Game Instance keeps arrays indexed by it.
- **Number the spaces.** A space needs a stable `Index` (set when the map is built) to be saved and found again after travel; actor names and positions aren't a safe key.
- **A leaver is still in the order.** A player state that leaves is destroyed while `Order` and `TurnPlayer` still point at it; that gave hundreds of Accessed None errors a second. `K2_OnLogout` now saves them, drops their piece, takes them out of `Order` (moving `TurnIndex` back if they were before it) and, on their turn, starts the next turn with `TurnGone`.
- **Callouts need a HUD that shows them.** Only `WBP_ScoreHUD` draws `GS.CalloutText`, and the board has no Score module, so every board callout was invisible until `WBP_BoardHUD` got its own.
- **After travel a client may look through its controller.** A client whose ball was unpossessed in the last map can come back with the view target on the controller itself, looking at the sea. `BP_Minigame_PC.UpdateView` now clears `WantView` when the view target is the controller, which fixes it in every game.
- **Ticks can run on a dying game state during travel.** The die and the HUD now check the game state is valid before they read it.
- **Tests by script must skip the `Transition` map** that seamless travel passes through, or they act on the wrong world.
- **Tests need a way to put pieces anywhere.** Variables that aren't instance editable can't be set from Python, so `DevPlace` is a game mode event; with it a fork, a yellow space or the ending can be reached in seconds. The same holds for the game state and the Game Instance in Play In Editor (`set_editor_property` fails with "cannot be edited on instances"), so the jar mode added `DevMode`, `DevJar`, `DevPurse` and GI `SetBoardMode`.
- **A shorter wait doesn't reach a running timer.** Lowering `RollWait` in a test doesn't change a turn whose auto-roll timer has started; call `DoRoll` directly.
- **Rail stops are labelled `Rail_nn`**, not `Space_nn`, so test helpers that find spaces by label must allow for both.

## Opening and pacing (21 December 2026)

After Richard's two-player hand playtest of The Crater: the briefing flashed on arrival, the intro stuttered and cut, the tutorial prompt vanished, decisions had time limits and the jar reveal was rushed. Tested by script only (`Tools/mp_test/board_flow.py`, `board_jar_flow.py`, `board_minigame.py`, summaries with `flow_report.py`); not yet played by hand.

- **No briefing on the board.** `WBP_Briefing.Draw` shows nothing when the game state is a `BP_Board_GS`, and `BP_Board_PC` also sets the briefing's `bOff`. The board's Phase 0 lasts only until the roster is in, which was the flash. The game-state check also covers a controller carried over from the lobby by seamless travel. `board_flow.py` samples every briefing widget about 25 times a second through travel: none visible (Sumo, as a control, showed it).
- **The fly-through** is timed by the server and drawn by each machine's own camera, so split-screen views and clients play the same shot. `BP_Board_GM.StartIntro` publishes `IntroAt`, `IntroEnd`, `IntroStartYaw`, `IntroSweep` (180 to 360 degrees on a new board), `IntroOrbit` (0.8 s + sweep / 22), `IntroGlide` 3.5 s and `IntroHold` 2.5 s (2.5 and 0.6 back from a minigame, which only turns from where it waits, `PreIntro`, toward the first roller's space, `FirstRollerSpot`; 22 December 2026). `BP_Board_GS.MeasureMap` finds the island's middle and size from the spaces on every machine. `BP_Board_PC.IntroPose` circles the island, glides in to the jar (the temple when racing), pushes in while holding, then glides down to the turn view. Back from a minigame it goes to the first roller instead of the jar: the jar hasn't moved, so the pan carried no news (22 December 2026). Every part starts and ends at rest, so there are no cuts. A new board's opening takes 17 to 26 s.
- **One clock for every timed shot.** `BP_Board_PC.TickClock` keeps `ViewClock`: it runs on frame time and takes up any difference from the replicated server time gently (it snaps only when a second or more out). Server time alone can step on a client when it is corrected. At 150 ms lag the per-frame camera samples on host and client showed no spikes.
- **The ready screen.** After the fly-through stage 12 waits, with no time limit, for every player's jump (`PS.OpeningReady`, `GM.CheckReady`). The prompt line shows the tour (`{primary}`) and `{jump} Ready`, or "Waiting for n more..." once you are ready. Nothing is on it during the fly-through. `DevReadyAll` ends both for tests.
- **No time limits on decisions.** The roll for turn order, every roll, an event's dice, the fork and the jar choice wait for the player. The GM's `RollWait`, `EventWait`, `ForkWait` and `JarWait` are 0; a test script may set them. The HUD shows no countdown. Test players act from their own controller (`BP_Board_PC.DevBoard`, a client with the dev menu's TEST PLAYERS): ready, opening roll, rolls, the first way at a fork, OPEN when affordable.
- **The new jar** is visited for 8.6 s (`JarShot`, see [The cookie jar](#the-cookie-jar)). Peak camera speed fell from about 12,000 to 6,000 cm/s.
- **Slower phase changes:** the camera blends over 1.5 s (was 0.9) on a new subject or a view jump of over 6 m, and follows at rate 5.5 (was 7). Throw to first step 1.2 s (0.9), turn end to next turn 1.6 s (0.9), new round to first turn 3.0 s (2.2), banner to first turn 2.6 s (1.85), last opening die to banner 1.2 s.
- **Bonus dice:** the number die and the gold or silver die stand 2 m apart (centres) while waiting and 2.6 m after the throw (were 0.96 m and 2.08 m).

What was learned:

- A minigame-framework screen keyed on Phase 0 shows on the board too, which has its own Phase 0. Check the game state's class, not only the owner's controller: after seamless travel the old controller can still be drawing.
- Base every camera sequence that must agree across machines on replicated start times, and play it from a smoothed local clock. Sample the camera every frame on host and client with lag to check it: a per-second speed table and a "one frame much faster than its neighbours" spike test (`flow_report.py`) found nothing a capture would miss.
- Removing the auto-roll stalled the old scripts at the ready screen and the results roll-off: scripts must press (or call `DevReadyAll`) themselves.

## Minigames between rounds

Built on 19 December 2026; tested only by script (see [Testing](#testing)). The minigame sets the next round’s turn order and awards the bonus dice. In the cookie jar mode it also pays crumbs (see [Two modes](#two-modes)).

The board game is a match of type 4 on the Game Instance, next to one game, showdown and first-to (see [minigame framework](minigame-framework.md#the-match-layer)).

1. **End of a round** (`EndBoardRound`): if it was the last round, `FinishMinigame`. Otherwise `SaveBoard` writes every player's space, crumbs and cookies (`Jars`) to the Game Instance by ball colour (`SavePS`), the round count goes up, MINIGAME TIME! is called out and `GoMinigame` calls `GI.PickFromPlaylist` and travels to it.
2. **The minigame** runs as usual. If any ranked players tie, the shared `BP_ResultsRollOff` component runs a dice roll-off on the results screen to settle one strict `GS.FinalOrder` before payouts and travel. In board minigames every tied place rolls; each tied player presses to throw, and players still tied throw again until every place is settled (see [Minigame framework](minigame-framework.md#tie-break-dice-roll-off)). By script with three players (21 December 2026, results in `Saved/rolloff/results_modes.json`), the order, Gold and Silver dice and crumbs came back intact after travel to both boards. `GI.ReportResults` sends a type 4 match to `BoardResults`, which records `GS.FinalOrder` (ranked players only, excluding unranked late joiners) into `BoardOrder` via `RecordBoardOrder` and doesn't end the match. `BP_Board_GM.ResetArena` clears `Spent` on a fresh board. The results card shows the minigame score, roll-off dice (when a tie occurred), rewards and next roll position. `WBP_MinigameHUD.BoardFinal` detects the board game state and replaces the footer with the reason for the win. Apply event-only migrations with `Tools/board_results.py` and `await board_results()`.
3. **Back to the board:** `TravelNext` sees a running board match and travels to `BoardMap`. `StageBall` then `RestorePS` puts each piece back on its saved space with its crumbs and cookies, and the jar goes back on its saved space. `BeginBoard` sees a game in progress (`BoardActive` and `BoardRound` above 0): `ResumeOrder` sets the order from `BoardOrder` and calls out who rolls first.
4. **The end:** `FinishMinigame` calls `EndBoardMatch` (`BoardActive` off) before the usual results, so the next travel goes to the lobby, or in free play starts a fresh board.

A board map opened on its own (Play In Editor, free play) makes its own match with `GI.BeginMatch(4, MaxRounds)`, so it travels to minigames too.

**Shared Blueprints changed for this:** `BP_BallMania_GI` (`PickGame`, `TravelNext`, `BeginMatch`, `ReportResults`, `ClearMatch`, and the new `BoardResults`, `RecordBoardOrder`, `StartBoard`, `SaveBoardPlayer`), `BP_Lobby_GM` (summary and start for the board modes), `WBP_HostMenu` (mode and rounds buttons), `WBP_MinigameHUD` (the "Back to the board" line, no "TAKES THE SHOWDOWN" title), `WBP_DevMenu` (the board row). Crater-specific partial event sources are under `Tools/board/shared/`. Read the live event before reapplying a partial write.

## Two modes

Decided and built on 20 December 2026; tested only by script (see [Testing](#testing)), never played by hand. GI `SetBoardMode` selects `RaceDef` or `CraterDef` and updates `BoardDef` and `BoardMap` together. The new spaces were inspired by Board Game Island's UFO, tornado and statues; the design is our own.

| | Board race | Cookie Grab |
|---|---|---|
| Lobby `LobbyMode` / GI `BoardMode` | 3 / 0 | 4 / 1 |
| Goal | first to the golden temple | first to 2–5 cookies (default 3), or most cookies after the last round with "Cookies to win" set to No limit |
| Rounds | 6, 9 (default) or 12 (never no limit) | 6, 9, 12 (default: GI `JarRounds`, a board opened on its own, and the fallback with unlimited cookies) or no limit (GI `BoardRounds` 0, GS `MaxRounds` 0) |
| Map | `Board_MagmaFoundry` · temple finish | `Board_MagmaLoop` · The Crater, ten forks and no finish |
| Crumbs | none: minigames between rounds pay nothing | start with 5 (`StartTokens`); minigames pay by place from `BP_MatchRules.BoardShards`: 10 and 4 for two players, 10 down to 2 for more (one player: 6) |
| Ranking at the end | nearer the temple, then earlier in the turn order | most cookies, then most crumbs, then earlier in the turn order |

"Earlier in the turn order" means the last minigame's finishing order, so there is always one winner (`IsAhead` in `BP_Board_GM`).

With unlimited cookies, `BP_Lobby_GM.StartMatch` requires finite rounds (fallback 12). `BP_Board_GM.BeginBoard` copies GI `BoardJarTarget` 0 unchanged into GS `JarTarget`. `JarOpened` only awards an early win for a positive target. `WBP_BoardHUD.RoundLine` says MOST COOKIES WINS. Normal final ranking still uses `IsAhead`.

Run `python Tools/mp_test/run.py Tools/mp_test/board_most_jars.py` with Lobby open. It tests both limit controls, travels with two players, buys a fourth cookie and advances the round endings directly through round 12. Four cookies and zero crumbs beat three cookies and 99 crumbs. It skips intervening turns and minigames.

### Crumbs and cookies

**Mode name (22 December 2026, Richard).** Players see the jar mode as **Cookie Grab** (it was "Cookie Jars"): the host menu's mode button and title, and the dev menu. The thing on the board is still "the cookie jar", and internal names are unchanged. The lobby summary names the board and the goal ("THE CRATER - 3 COOKIES - 12 ROUNDS"), not the mode. Tested by script only, host and one client.

**Words (22 December 2026, Richard).** The jar mode has two currencies. **Crumbs** (internally still "shards": `MatchPoints`, `BoardTokens`, `BoardShards`, `ShardsOf`, `BP_BoardShardBurst`, `ShardPayout`/`ShardSeen`/`ShardSince`, the `SM_Board_CookieShard_*` meshes) are earned on spaces and in minigames. **Cookies** (internally "jars": `PS.Jars`, `JarTarget`, `BoardJars`, `BoardJarTarget`, `WBP_JarRow`) are what a player gets by spending 15 crumbs at the **cookie jar**, the object on the board, which keeps its name. Player-facing text says crumbs and cookies: "FIRST TO 3 COOKIES", "MOST COOKIES WINS", "+3 CRUMBS", "GOT A COOKIE!", " 15 CRUMBS   HAVE n", the host menu's "COOKIES" row and its mode notes, the results' "FIRST TO n COOKIES"/"MOST COOKIES", the lobby summary "3 COOKIES", the tour text and the boards' how-to-play. The host menu's mode is still called COOKIE JARS. The internal names were left because renaming replicated variables, GI arrays and assets touches every board graph and the saved maps for no player-visible gain.

Crumbs are the match's points, `MatchPoints` on `BP_Minigame_PS`, so the minigames between rounds pay them the usual way. In a race `GI.ReportResults` skips `ApplyResults` (match type 4 with `BoardMode` 0), and it skips it for the board's own final result in both modes, so the board's results don't pay on top. GI `BoardTokens` keeps crumbs across travel. A player back from a minigame keeps the larger of their current and saved crumbs: the payout arrives through `CopyProperties`, and a player who rejoins gets the saved ones back.

**Crumb bursts (22 December 2026, tested by script only).** Every gain or loss of crumbs shows on the piece: on a gain up to ten crumbs fly in from a ring round the ball and shrink into it; on a loss they are thrown out with up to four smaller crumbs, tumble, land flat on the ground and shrink away (2.2 s at most). One flying crumb per crumb won or lost, 1 to 10. The pieces are `SM_Board_CookieShard_Crumb` at about 30 cm, every fourth a small chipped wedge (`SM_Board_CookieShard_A/B/C` at 0.4 of that) so they read as cookie. It is cosmetic and local: `BP_Board_GS.WatchShards` compares each player's replicated `MatchPoints` with a local `ShardSeen` on every machine and spawns a `BP_BoardShardBurst` (not replicated, no collision, no shadows) at the piece. Nothing shows during the opening fly-through or in a player's first second. A minigame payout is held back by the server's `PS.ShardPayout` (set in `RestoreAt` on the return) so it flies in when the return intro ends. Buying a cookie shows as a loss of 15 (ten crumbs). Sounds: `S_Garden_Gold` as a gain lands, `S_CookieCrack_01` on a loss (neither heard by hand).

**Art (22 December 2026).** Meshes `SM_Board_CookieShard_A/B/C` (about 25 cm, five slots) and `SM_Board_CookieShard_Crumb` (10 cm, three slots) in `Art/Stylised/Kit`, with `MI_Kit_CookieShard_Dough/Toast/Break/Chocolate/Glaze`. Source and generator: `Imports/Board/Shards` (see its `HANDOVER.md`), `Tools/blender/assets/cookie_shards.py`; `Tools/cookie_shard_import.py` imports meshes and icons (safe to run again). HUD icons: crumbs are `UI/Style/T_BoardCrumbs`, a pile of three crumb meshes in the sticker style (`Tools/blender/crumb_icon.py`, staged as `Imports/Board/Shards/T_BoardCrumbs_256.png`, preview `CrumbPreview.png`), in the standings rows and the jar card's price; cookies are the whole cookie `UI/Style/T_Cookie`. Unused but kept: `T_CookieShard` (the wedge icon), `T_BoardJar` (a jar icon, `Tools/blender/jar_icon.py`, used for a few hours on 22 December 2026) and the old orange crystal badge `M_ShardBadge`; the old crystal (`SM_Board_RouteGlint` in `MI_Kit_MagmaCrystal`) stays for the route glints and scenery. The whole-cookie pickup flies from the jar into the ball when a cookie is bought.


### Wayfinding and economy (21 December 2026)

Tested by script only (host plus a client at 75 ms lag with a split-screen seat, both boards); not played by hand.

- **Route glints.** `BP_BoardRoute` (one per machine, spawned by `BP_Board_GS`) draws small gold glints (`SM_Board_RouteGlint`, instanced) along the shortest route from the turn player's space to the goal: the jar in the jar mode, the temple in a race. It walks `BestExit` at each fork, so it never previews the other branch, and leaves the first 1.3 m by the piece clear. GS `bRouteGuide` turns it off. `board_route.py` checked six starting spaces on each board: host and client drew the same count (for example 71, 199 and 135 in The Crater; 272 and 161 in Magma Foundry) and every glint lay within 1.6 m of the route.
- **Economy (24 December 2026, quick check by script only, long tests pending).** A cookie costs a flat 15 crumbs (`JarCost` 15, `JarStep` 0); players start with 5, so 5 and one minigame win buy the first. Minigames pay `BoardShards` (above) and bring in over 90% of all crumbs in the model. Spaces: chance 2 to 5, red −3, eruption −5; the old blue +3 is gone. First to 3 cookies; the jar board defaults to 12 rounds (GI `JarRounds`) and the race to 9. `Saved/playtest24/board/model.py` chose these; every measure before and after is in `plan.md` beside it. In the model 98%, 93%, 88%, 80%, 78% and 82% of games with 2, 3, 4, 6, 8 and 12 players end on the third cookie.
- **Jar card.** Short of the price, the card shows " 15 CRUMBS   NEED n MORE" and OPEN is greyed; with enough, " 15 CRUMBS   HAVE n". The standings rows show crumbs held.

### The cookie jar

- `BP_BoardJar` marks an unoccupied `JarOK` space in a different zone. The server scores every site by all the players' own trips to it and draws one of the best at random ([Crater rules](board-loop.md)).
- Passing or landing stops play at stage 9. The active player selects OPEN or SKIP with arrows or D-pad and confirms with Enter or the bottom face button. Space opens directly. A or left shoulder skips. The server checks the player, stage and price. The choice has no time limit and the card no countdown. With insufficient crumbs there is no choice: the card shows the shortfall and the move goes on after 3 seconds (or SKIP at once).
- OPEN starts the 3.3-second pickup (so does a test script's `JarWait` auto choice). The jar slides to the left of the ball. A soft gold halo marks the puck while the beam fades out of the shot. `CollectCookie` spends 15 crumbs, awards one cookie (`PS.Jars`) and updates ranks together at impact. `JarOpened` checks for victory at impact. Otherwise `RevealPurchase` waits 1 second for the ball to rebound, moves the jar and sets `JarShowUntil` 8.6 s ahead; every camera then eases to the new jar over 3 s, pulls out slowly for 2.6 s, and eases back over 3 s (`BP_Board_PC.JarShot`). `JarOn` continues the move after 9 s. Cancelling a turn clears the pending purchase.
- In jar mode `WBP_BoardHUD` draws one `WBP_JarRow` per player. The round dot uses the main ball colour from the look catalogue. The crumb pile (`T_BoardCrumbs`) shows crumbs and the whole cookie (`T_Cookie`) shows cookies (22 December 2026). The active pill has a yellow rim and warm fill, scales up 3.5% and shifts right. At 1080p the list uses 414 by 66 pills through four players and 384 by 56 for larger groups. Rows slide into server rank order, with a warm highlight on the active player. Distance stays on the fork choices. Race retains its original card.
- **Saved across travel:** GI `BoardJars` (by ball colour, `SaveBoardJars(Ball, Jars)`) and `BoardJarSpace` (the jar's `Index` + 1).

### The mine cart (legacy)

The original cart code and track remain unused. Neither active mode reaches this ride. In the former jar mode the temple (kind 6) is passed through. After it the piece rides the mine-cart track (35 rail stops, kind 11, in `Board/Spaces/Rails`) down to the start without using any of its moves: `RideTime` 0.13 s a stop, flat (no hop), the ball 117 cm over the rail stop. The ride off the temple starts at that height too (`HopOn` lifts `HopFrom`), because the piece sits 54 cm over the goal and the cart, 117 cm under it, started buried in the plateau. At the start it carries on with its remaining moves. `BP_BoardCart` is local, not replicated: it parks on the first rail stop and follows the riding piece while `GS.bRiding` is set. The camera moves faster during the ride, and the prompt reads "All aboard the mine cart!".

### Space effects in play

See the [space table](#space-language-all-boards) for what each space does in each mode.

- **Player die** (swap, eruption) uses stage 7 and the six replicated portraits described above.
- **Number die** (chance, and eruption in a race): stage 8, `Dice` 0 while it tumbles.
- **Pieces moved by an event** (moving back, a swap): stage 10. `FocusPS` is the piece being hit; the cameras follow it, and `EventText` gives the prompt its words.
- **Swap:** both pieces fly to each other's space.
- **Chance:** the odds of good luck rise from 35% for the leader to 75% for the last player.

### Event dice wait for a press (25 December 2026)

Quick check by script only (host and one client, both modes), long tests pending.

Richard: the player should roll on chance and the other spaces that rolled by themselves.

- `Chance`, `StartPick` and, in a race, `EruptHit` call `AskRoll(Die)`. It sets `EventDie`, clears `FocusPS` and goes to stage 14. The die floats over the turn player as at stage 1. The prompt is the event's name with `{jump} ROLL`, or who is rolling for everyone else.
- The press (`RequestRoll`, `EventRoll`) draws the result and throws, so nothing shows it early. Chance's luck and amount come from `ChanceRoll`, a target from `SpinPick`, the race's distance from `EruptRoll`.
- `DealFaces` seats the six portraits when the wait starts. `SpinPick` draws among the players on the die. Up to seven players everyone is on it.
- The race's number die hangs over the player who presses, not over the target as before.
- Someone on the die leaves: the faces are dealt again (`EventLeaver`). Nobody left, or the race's target gone: `NoTarget` ends the turn.
- Test players press by themselves (`DevBoard`). Test scripts use `EventWait`, which `start_board_pie` sets to 0.6 s, or `RollWait`. Both start at 0 again after a minigame, because the game mode is new.
- Test: `Tools/mp_test/board_event_roll.py`.

### Dice checks on 20 December

After the second rebound, race pacing on four moves was 6.65 s on ordinary links, 10.45 s with back three and 12.56 s with forward three through a round boundary. The first movement began at 3.02–3.03 s. `board_eruption.py` separates the players and checks the number die follows the victim on both machines. The 150 ms lag run showed four pips 263.5 cm above the victim in each view. Since 25 December 2026 the die flies over the roller, and the test checks that.

The forced first tie passed with 2, 3 and 4 players and the opening leaver check passed with 3. The portrait tests used 3, 4, 5 and 9 PIE windows (2, 3, 4 and 8 candidates). `PickBalls`, `TargetFace` and the victim agreed across host and client. Nine windows exceeded the GPU memory budget. Wait for the client announcement before comparing `FocusPS`. The camera-facing die can already be correct before that update arrives.

Run `python Tools/mp_test/run.py Tools/mp_test/board_opening.py` from Lobby. The helper travels in PIE so the editor map stays in place. `board_opening_leave.py` disconnects a participant, `board_targets.py` compares the six seats and target with a client, `board_faces.py` checks the six standard faces and three silver faces, `board_burst.py` writes `Saved/MpTest/burst.json` and matching views, and `board_race_default.py` starts a nine-round race from the host controls.

`board_fixed.py` checks both die meshes and the local `Shown` flag on host and client. Yellow went from index 5 to 8, cyan 10 to 18 and brown 45 to 37. Red went from 9 to 6 in race and stayed on 9 in jars, where red costs crumbs. Both machines agreed. None of these transitions used a die stage. An immediate check after injecting `Land` from the waiting stage can observe the pre-press die before its next visual tick. The reported extra gameplay roll did not reproduce. The destination ring shares an actor with a die, so actor existence alone cannot test this.

### The pieces are alive (25 December 2026)

Quick check by script only, host and one client, long tests pending; not hand-played.

The pieces look, react and hop, on both boards. The roller looks up at the die, jumps with an effort face, looks where it rolls and at everyone it passes. A piece being rolled past follows with its eyes, leans out of the way and often hops. The rest watch what is going on, each a moment late, and glance at each other, the jar or the camera when little happens. Faces follow the game: shock for whoever the player die picks, relief for the rest, dizzy after a swap or the lava chute, happy or ouch when crumbs fly, joy or envy at a cookie, cheering at the win.

- One `Board/Core/BP_BoardLife` for each player, made by `BP_Board_GS.LifeTick` on every machine. It reads what is already replicated and sends nothing.
- It only shows. The piece's place, rolling and slot stay `DrawPiece`'s; hops and leans move the ball mesh and hat, not the actor, and never play under the die or over the throw's jump.
- **A new event or space:** pieces watch `TurnPlayer`, or `FocusPS` at stages 7, 8 and 10. For a new thing to look at, add a branch to `Decide` or `DecideWatch` and to `Point`. For a feeling, call `React(face, seconds, wait, hops, height)` from an event that notices the change.
- Numbers are class defaults on `BP_BoardLife` ("Board life, Numbers"). Too busy: raise `FidgetLeast`, `FidgetMost`, `GlanceLeast` and `GlanceMost`, lower `StartleShare`.
- Source: `Tools/board/src/BP_BoardLife.bp`. Test: `Tools/mp_test/board_life.py`.

### The winner stands in front (26 December 2026, tested by script only)

At the end of a match the winner's ball stands nearest the camera, and pieces on the same space step back behind it (`PoseWinner` and `PoseAt` in `BP_Board_GM`, called from `DeclareWinner`). Before, a ball sharing the winner's space could stand in front of the winner's face. It is for show only: spaces, order and pay don't change.

- Tested in Cookie Grab and the race with 2, 4 and once 7 windows, no lag, on the start space and on others, and with the winner alone, which moves nothing. Host and client agreed on every place.
- Not tried: lag, 12 players, hand play.
- The winner's face looks into each machine's own camera for the whole results screen (26 December 2026, tested by script only, no lag). `BP_BoardLife` counted the winner as free to glance about, so every few seconds the head turned to the jar, a neighbour or nowhere, up to 110 degrees away. In `Decide` and `Glance` the winner of a finished match now turns at once and never glances. The others still watch the winner and cheer. Once the camera stands still the face stays within 10 degrees of it. While the camera sweeps to a far space, about 0.8 to 1.1 s in, the head trails it by up to 39 degrees for about a third of a second.
- Measure it: `python Tools/mp_test/results_card.py Board --mode cookiegrab --winner 1 --alone --face` (or `--space 0`, `--players 7`). More than four windows run in slow motion, because a frame longer than 0.25 s lets go of a piece's head.
- Test: `python Tools/mp_test/results_card.py Board --mode cookiegrab --winner 1 --space 0`.

### Verification after the Steam playtest

`Tools/mp_test/board_spaces.py` drives the tour from a client and uses `DevPlace` for the landings. `board_pacing.py` repeats the real throw until it gets four for each run. The score and roll position have independent columns. `Tools/board/shared` contains only the changed events. Reapply them after a shared HUD rebuild.

In 20,000 seeded simulations per player count, `python Tools/board/simulate.py 0.5` produced 18–28% finishes in six rounds, 90–93% in nine and over 99.9% in twelve. Everyone always using the bridge raises six rounds to 36–48%. The model shuffles independent minigame placements. It uses the layout links, rank-weighted events and a single effect per landing.

Before the longer bounce, the two-player PIE pacing run timed a press through the next prompt on a roll of four. Ordinary blank links took 6.31 s. A long gap raised that to 7.64 s. Back three took 10.08 s and forward three across a round boundary took 12.24 s including the round banner. The board results row caps the displayed name at eight characters to leave room for the local suffix and a long score. `board_cards.py` exercises three live rows plus nine fixtures at 1280×720.

## Next

- The drawbridge gimmick (the bridge goes up or down) and erupting vents.
- Sounds for the roll, each space crossed, each space effect and the fork.
- Board pieces for the dev menu: jump to a space, set the dice (the game mode's `DevPlace`, `DevJar` and `DevPurse` events are there for scripts).
- If more than one map supports the same mode, add a separate board picker.
- Play both modes by hand, including a full 12-round race and a no-limit jar game, to check the 30 to 40 minute length and whether 15 crumbs a jar is right.
- Delete the old `LavaLuck` event in `BP_Board_GM` and the unused `Tokens` on `BP_Board_PS` by hand.
- Lava that moves (a panning material) and steam that drifts (Niagara); both are static meshes now.
