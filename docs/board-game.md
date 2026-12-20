# Board game

The board game mode (Wii Party's Board Game Island or Pummel Party style, see [game design](game-design.md)): players roll, move along spaces and play a minigame each round. Concepts for seven themed boards are in `BoardConcepts/` (Tide Turner, Sugar Switchback, Midnight Freight, Frostbite Peak, Spooky Hollow, Toybox Circuit, Magma Foundry).

**State (20 December 2026):** Magma Foundry is modelled and dressed, and has turns, dice, movement, forks, space effects and an ending (see [Turns and dice](#turns-and-dice)). A minigame after every round sets the next round's turn order (see [Minigames between rounds](#minigames-between-rounds)). On 20 December 2026 it got two modes, a race and cookie jars, new spaces, a player die and a mine cart, and the island was rebuilt much bigger (see [Two modes](#two-modes)). The lobby can start either mode. Tested only by script, with up to four players; not yet played by hand.

## Scale: 30 to 40 minutes

- A round is about 3 to 3.5 minutes: a turn phase of 1 to 1.5 minutes plus a minigame of 1.5 to 2.5 minutes (ready check, round, podium).
- So a game is 10 to 12 rounds. The first plan gave the top three in the minigame a placement bonus (+3/+2/+1) and a climb of 55 to 60 spaces. There is no placement bonus (the minigame only sets the turn order), and without one 60 spaces would take about 17 rounds, so on 20 December 2026 the climb was cut to 48 spaces.
- Every board has one risky shortcut that saves about 8 to 11 spaces (Magma Foundry's drawbridge saves 5: 3 spaces in place of 8).

## Space language (all boards)

`Kind` on `BP_BoardSpace`. "Race" is the race to the temple, "jars" the cookie jar mode (see [Two modes](#two-modes)).

| Kind | Mesh | Colour and icon | Race | Jars |
|---|---|---|---|---|
| 0 | `SM_Board_StartPad` | checkered square | where everyone starts | the same; the mine cart brings pieces back here |
| 1 | `SM_Board_Space_Blue` | blue, plus | safe, nothing happens | +3 shards; the cookie jar sits on one |
| 2 | `SM_Board_Space_Red` | red, minus | back 3 spaces | -3 shards, never below 0 |
| 3 | `SM_Board_Space_Yellow` | yellow, lightning bolt | forward 3 | forward 3 |
| 4 | `SM_Board_Space_Purple` | purple, question mark | **chance:** a number die, forward or back 2 to 5 | **chance:** win or lose 2 to 6 shards |
| 5 | `SM_Board_Space_Green` | green, fork arrows | a fork: choose the way when passing it; it counts as a space and does nothing when landed on | the same |
| 6 | the temple | golden temple | the goal: reaching it wins | passed through; the mine cart starts here |
| 7 | `SM_Board_Space_Orange` | orange | **swap:** a player die picks another player, and the two pieces fly to each other's space | the same |
| 8 | `SM_Board_Space_Charcoal` | charcoal | **eruption:** a player die picks a target, then a number die of 3 to 5 sends it back that many | the target drops 5 shards |
| 9 | `SM_Board_Space_Cyan` | cyan | forward 8 (two on the board) | the same |
| 10 | `SM_Board_Space_Brown` | brown | back 8 (one on the board) | the same |
| 11 | rail stop | invisible, on the mine-cart track (outliner folder `Board/Spaces/Rails`) | not used | the mine cart's 35 stops from the temple to the start |

- **Luck for the trailing players.** On a chance space the odds of good luck (forward, or winning shards) are `FwdChance` = 0.35 + 0.4 × (rank - 1) / (players - 1): 35% for the leader, 75% for the last.
- **The player die favours the leader.** Swap and eruption weight each other player by (players - rank + 1)², so the leader comes up most.
- **Moving back** follows each space's `Prev` and stops at the start.
- **Effects don't chain.** Landing at the end of an effect's own move does nothing (`bEffectMove`).
- **Alone on the board**, swap and eruption do nothing ("NOBODY TO SWAP WITH").

Pucks are 2.2 m across with the icon reading along +X (the direction of travel). Origin is at ground level; the puck reaches 35 cm below so it sits into uneven ground. No collision.

## Magma Foundry

Map `Board/Maps/Board_MagmaFoundry`; concept `BoardConcepts/07-magma-foundry.jpg`; screenshots of the first island in `docs/screenshots/2026-12-19/magma_*.png`.

Rebuilt on 20 December 2026 to be "large and spanned out" (Richard's note on the feel of Wii Party's Board Game Island; the design is our own). A volcanic island at dusk, about 180 × 160 m (`ISLAND` holds the half extents, 90 × 80 m, before the coast wobble), climbed from a beach start pad to a golden temple on the summit, through zones joined by bridges:

- **Beach start:** the start pad on the south beach.
- **Geyser field:** steam vents, a sinter basin and scorch pools.
- **Lakeshore** along the lava lake.
- **Foundry works:** a crucible on a gantry at the head of the lava fall, on the temple plateau; on the ledge below, a yard off the route with a smelter, gears, ingots and two braziers; and an iron bridge over the lava fall.
- **West ledge** and the **crystal grotto:** rock arches, big blue crystals and a blue light.
- **Ridge** and the **summit temple**, trophy inside.
- **Shortcut:** a green fork space; the rope drawbridge across the lava is 3 spaces (yellow, chance, red) that skip 8. The gimmick (the bridge goes up or down, vents erupt) isn't built.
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

Built on 19 December 2026; tested only by script (see [Testing](#testing)).

### How a game goes

1. A board game starts from the lobby (host setup: Mode "Board race" or "Board cookie jars", see [lobby.md](lobby.md#host-menu)), from the dev menu ("BOARD RACE OF 3 ROUNDS" or "COOKIE JAR BOARD OF 3 ROUNDS") or by opening `Board_MagmaFoundry` on its own. Players arrive on the board map like any minigame: the ready check, the countdown and the dev menu (F6) all come from the minigame bases. The game opens with a 7 second fly-in from the island centre to your own piece.
2. Every ball becomes a **piece** on the start pad. The first round's turn order is a random shuffle; after that the minigame sets it.
3. **A turn:** the turn player presses jump (Space, A or Enter) to roll; after 10 seconds the game rolls for them. A die spins over their ball, shows 1 to 6, and the piece hops that many spaces, one at a time, with the die counting down.
4. **A fork:** the piece stops and its player picks a way: left (A, Left, d-pad left or LB) for the LONG WAY, right (D, Right, d-pad right or RB) for the DRAWBRIDGE. After 8 seconds the long way is taken.
5. **Landing:** the space's effect plays (see the table above) with a callout, then the next player's turn. Swap and eruption spin the player die first; chance and eruption (in a race) throw the number die.
6. **A round** ends when everyone has had a turn. MINIGAME TIME! is called out and everyone travels to a minigame picked from the lobby's playlist. Its finishing order is the next round's turn order: back on the board, pieces, shards and jars are where they were and ROUND n - X ROLLS FIRST is called out. The last round is called out as FINAL ROUND and has no minigame after it.
7. **The end:** see [Two modes](#two-modes) for how each mode is won and ranked. The usual results card and winner camera follow, and the winner's piece is the one the camera circles. From the lobby everyone then goes back to the lobby; in free play the board starts again from the start pad.

A player who joins during a game starts on the start pad and takes the last turn of each round. A player who leaves loses their piece and their place in the order; if it was their turn, the next player's turn starts. A player who comes back during the same game gets their space, shards and jars back (they are saved by ball colour).

### Classes

All in `Board/Core`; made by `Tools/board_setup.py`. Their graphs are written in the Blueprint DSL in `Tools/board/src/*.bp` (with tokens), expanded into `Tools/board/*.bp` by `python Tools/board/gen.py`, and written into the Blueprints by `board_setup.write_graphs()`.

| Class | Parent | Holds |
|---|---|---|
| `BP_BoardSpace` | Actor | `Index` (its place in the map's list, set by `magma_build.py`), `Kind` (see the [table](#space-language-all-boards)), `Next`, `AltNext` (a fork's second way), `Prev` (for moving back), `ToGoal` (spaces to the temple, the shortest way), `NextLabel`/`AltLabel` (the fork's two names). Placed by `magma_build.py`. |
| `BP_Board_PS` | `BP_Minigame_PS` | `Space`, `Jars` and `Piece` (the player's ball), all replicated. Shards are the match's cookies, `MatchPoints` on `BP_Minigame_PS`. `Tokens` is no longer used (still in the Blueprint). |
| `BP_Board_GS` | `BP_Minigame_GS` | replicated `TurnPlayer`, `Stage`, `Dice`, `MovesLeft`, `BoardRound`, `MaxRounds` (0 for no limit), `Order`, `ForkSpace`, `StageDeadline`, and for the new spaces `PickBalls` (the player die's ball colours), `PickResult` (-1 while it spins), `EventText` (the prompt's event words), `FocusPS` (the piece being hit, which the cameras and die follow), `bRiding` (a piece in the mine cart) and `JarShowUntil` (when the cameras stop showing a moved jar); spawns this machine's die and gives each piece its player's look |
| `BP_Board_GM` | `BP_Minigame_GM` | the whole turn flow, host only. Settings on the class defaults: `MaxRounds` 12, `StartTokens` 10 (shards), `RollWait` 10, `ForkWait` 8, `HopTime` 0.34 s, `HopHeight` 140, `RideTime` 0.13 s a rail stop, `JarCost` 20, `JarTarget` 3, `JarWait` 8 s, `JarAway` 4000 cm, `bMinigames` (true; tests turn it off to stay on the board). `SpaceList` holds the spaces by `Index`. `IsAhead` ranks two players. Test events: `DevPlace(Player, Space)`, `DevMode(Mode, Jars)`, `DevJar(Space)`, `DevPurse(Player, Shards, Jars)` and `PrepJars`. |
| `BP_Board_PC` | `BP_Minigame_PC` | roll, fork and jar keys (sent with reliable server events such as `Server_Roll`, `Server_Fork`), the board camera (faster while riding the cart, on the new jar for 2.6 s after one is opened), the board HUD. Jump and boost are off. The turn camera looks in from outside the island, away from `ArenaCentre` (Unreal 200, 200, 0, the island's middle); when the terrain blocks its view of the piece (a Camera-channel trace in `AimTurn`), it looks down from higher and closer instead. |
| `BP_BoardDie` | Actor | the die. Shows the number die or the player die (`PlayerDie` component, `SM_Board_PlayerDie` drawn 1.4× bigger, its body tinted by a dynamic material's "Color" cycling through `PickBalls`). It follows `FocusPS` when set, else the turn player. Not replicated: every machine spawns its own and shows what the game state says. |
| `BP_BoardJar` | Actor | the cookie jar: a floating `SM_Board_CookieJar` in a gold beam (`SM_Board_JarBeam`, `M_Board_Beam`), on the jar's space. |
| `BP_BoardCart` | Actor | the mine cart (`SM_Magma_MineCart`). Local, not replicated: it parks on the first rail stop and follows the riding piece while `GS.bRiding` is set. |
| `Board/UI/WBP_BoardHUD` | User Widget | top pill ("ROUND n / max", or "ROUND n" with no limit, plus "FIRST TO n JARS" in the jar mode, and whose turn, in the ball's colour), prompt pill at the bottom (`WBP_PromptLine` with key icons, including the prompts for stages 7 to 9), turn order card on the left ("n to go" in a race, "n jars  m shards" in the jar mode), callouts in the middle |
| `BP_BallMania_GI` (shared) | Game Instance | the board match across travel: `BoardActive`, `BoardMap`, `BoardRound` (rounds finished), `BoardRounds` (lobby setting, 0 for no limit), `BoardMode` (0 race, 1 jars), `BoardDef`, and per ball colour `BoardSpaces` (space `Index` + 1, 0 for none), `BoardTokens` (now shards), `BoardJars`, plus `BoardJarSpace` (the jar's `Index` + 1) and `BoardOrder` (ball colours in the last minigame's finishing order). Events `SaveBoardJars(Ball, Jars)` and `SetBoardMode(Mode, JarTarget)` (for tests). |

The board itself is a minigame for the framework: `Board/DA_Board_MagmaFoundry` is its definition ("MAGMA FOUNDRY"), so free play and the dev menu can start it.

`GS.Stage` says where a turn is. The HUD, the die and the camera all read it.

| Stage | Meaning |
|---|---|
| 0 | between turns |
| 1 | waiting for the roll |
| 2 | rolled |
| 3 | moving |
| 4 | at a fork |
| 5 | landed |
| 6 | game over |
| 7 | the player die spinning (`PickBalls`; `PickResult` -1 until it stops) |
| 8 | an event's number die (`Dice` 0 while it tumbles) |
| 9 | at the cookie jar |
| 10 | an event moving pieces (moves back, swaps) |

### Rebuilding

In the editor's `execute_python`, not while playing (`board_setup.py` refuses to run during Play In Editor). `board_setup.py` must be `exec`'d, not imported: it uses the `call_tool` global of the `execute_python` script.

```
python Tools/board/gen.py   # in a terminal first: expands Tools/board/src/*.bp into Tools/board/*.bp

exec(open("G:/Documents/Projects/BallMania/Tools/board_setup.py").read())
await setup()             # Blueprints, variables, components, class defaults, the definition
exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_board_hud()
await write_graphs()      # every graph, in the order DIE, JAR, CART, GS, GM, HUD, PC; write_graphs(["BP_Board_GM"]) for one
```

The shared Blueprints (Game Instance, lobby game mode, host menu, dev menu) aren't in `Tools/board/`: they are changed with partial DSL writes of only the changed events. A DSL write adds and replaces but never deletes, so an event taken out of a source stays in the Blueprint until it is deleted by hand (the old `LavaLuck` is still in `BP_Board_GM`).

`Tools/board/mcp.py` talks to the editor's MCP server from a terminal: `read`, `write` (a DSL write and compile), `py` (runs a Python file in the editor and returns the last line's value) and `look out.png ex ey ez tx ty tz [fov]` (a scene capture of the editor world, used to check the map).

With `Board_MagmaFoundry` open, `magma_build.spaces_only()` places the `BP_BoardSpace` actors again from the layout, linked in order with the fork, the rails and `ToGoal` worked out, and sets the map's game mode. `build()` does this too.

### Testing

- `python Tools/mp_test/run.py Tools/mp_test/board_turns.py`: two players, short waits, logs the turn state on the host and on the client every 2 seconds.
- `python Tools/mp_test/run.py Tools/mp_test/board_paths.py`: a yellow boost, a fork chosen from the client window (the drawbridge), and the host reaching the temple, with screenshots in `Saved/MpTest/board_*.png`.
- `python Tools/mp_test/run.py Tools/mp_test/board_minigame.py`: three players, two rounds. After round 1 it travels to the minigame, ends it after 25 seconds, and logs the saved state, the finishing order, the restored pieces and the new order; then the board's end and the fresh board. `MODE` (0 race, 1 cookie jars) and `JARS` at the top pick the mode, set with GI `SetBoardMode`.
- `python Tools/mp_test/run.py Tools/mp_test/board_leave.py`: three players; a client leaves on its turn and joins again, and gets its space back. Since 20 December 2026 it reads `MatchPoints` and `Jars` instead of `Tokens`; not rerun since.
- `python Tools/mp_test/run.py Tools/mp_test/board_jars.py`: host and client, the cookie jar mode and the new spaces: the jar placed away from the start, opened from the host with jump, skipped from the client with the go-on key, the mine-cart ride from the temple to the start (27 or more rail stops), swap, eruption, chance, red, a lava chute in a race, and the last jar winning. Screenshots in `Saved/MpTest`: `jar_ask_host`, `jar_moved_host`, `jar_skip_client`, `ride_host`, `pick_die_host`, `number_die_client`, `jar_win_client`.

`board_turns.py`, `board_paths.py` and `board_leave.py` set `bMinigames` off so they stay on the board.

Checked this way (19 December 2026): turns alternate, dice 1 to 6, hops, blue, red, purple and yellow, the fork from a client, the ending and the results card, and the client showing the same state and piece positions as the host. Also checked: three and four players, the order set from the minigame (Cookie Crumble, Cookie Run, Pins vs Balls), pieces and tokens restored, a player leaving on their turn and coming back, and a board game started from the lobby's host menu returning to the lobby.

Checked on 20 December 2026: everything in `board_jars.py` above; in `board_minigame.py`'s jar mode three players' shards went from 13 to 23 across a Sumo round, the spaces and the jar's space came back, and the end ranked by jars then shards; in its race mode no shards were paid. `board_paths.py` (the fork, yellow and the goal) still passes on the new map.

Not checked: anything by hand, a gamepad, Steam, a solo game, a full 12-round or no-limit game, and how a 30 to 40 minute game feels.

### What was learned

- **A piece is the player's own ball, unpossessed.** A ball its owner controls is moved by the owner's machine and pulled back when the host moves it. After staging, the game mode calls `UnPossess`, freezes the ball and moves it only on the host with `SetActorLocation` (teleport). Its movement replicates, so clients see the hops with no extra code.
- **An unpossessed ball loses everything that comes through its pawn.** The customise look (pattern, trim, hat) isn't replicated on the ball, and a saved colour arrives through `Server_SetLook` after the ball is unpossessed, so it changed the player's colour but not the ball's. The first game showed two blue balls and named the wrong winner. The board game state now copies the look and `ColorIndex` from each player state onto its piece every frame, on every machine.
- **Keep the die local.** Each machine spawns its own die and drives it from the replicated `Stage`, `Dice` and `MovesLeft`. Nothing about it needs to replicate, and it can face each player's own camera.
- **Base the board on the minigame classes.** The ready check, countdown, callouts, dev menu, results card and winner camera all came free. The board overrides `StageBall`, `StartRound`, `FinishMinigame`, `DeclareWinner` and `ResetArena`.
- **Waits that act for the player** (rolling after 10 seconds, the long way after 8) keep the game moving with idle players and let test players play.
- **Key saved state by ball colour, not by player.** Player states are new after every travel, but `BallIndex` (the ball's colour) survives seamless travel through `ReceiveCopyProperties` and comes back for a player who rejoins. So the Game Instance keeps arrays indexed by it.
- **Number the spaces.** A space needs a stable `Index` (set when the map is built) to be saved and found again after travel; actor names and positions aren't a safe key.
- **A leaver is still in the order.** A player state that leaves is destroyed while `Order` and `TurnPlayer` still point at it; that gave hundreds of Accessed None errors a second. `K2_OnLogout` now saves them, drops their piece, takes them out of `Order` (moving `TurnIndex` back if they were before it) and, on their turn, starts the next turn with `TurnGone`.
- **Callouts need a HUD that shows them.** Only `WBP_ScoreHUD` draws `GS.CalloutText`, and the board has no Score module, so every board callout was invisible until `WBP_BoardHUD` got its own.
- **After travel a client may look through its controller.** A client whose ball was unpossessed in the last map can come back with the view target on the controller itself, looking at the sea. `BP_Minigame_PC.UpdateView` now clears `WantView` when the view target is the controller, which fixes it in every game.
- **Ticks can run on a dying game state during travel.** The die and the HUD now check the game state is valid before they read it.
- **Tests by script must skip the `Transition` map** that seamless travel passes through, or they act on the wrong world.
- **Tests need a way to put pieces anywhere.** Variables that aren't instance editable can't be set from Python, so `DevPlace` is a game mode event; with it a fork, a yellow space or the ending can be reached in seconds. The same holds for the game state and the Game Instance in Play In Editor (`set_editor_property` fails with "cannot be edited on instances"), so the jar mode added `DevMode`, `DevJar`, `DevPurse` and GI `SetBoardMode`.
- **A shorter wait doesn't reach a running timer.** Lowering `RollWait` in a test doesn't change a turn whose auto-roll timer has started; call `DoRoll` directly.
- **Rail stops are labelled `Rail_nn`**, not `Space_nn`, so test helpers that find spaces by label must allow for both.

## Minigames between rounds

Built on 19 December 2026; tested only by script (see [Testing](#testing)). The minigame sets the next round's turn order; there is no placement bonus. In the cookie jar mode it also pays cookie shards (see [Two modes](#two-modes)).

The board game is a match of type 4 on the Game Instance, next to one game, showdown and first-to (see [minigame framework](minigame-framework.md#the-match-layer)).

1. **End of a round** (`EndBoardRound`): if it was the last round, `FinishMinigame`. Otherwise `SaveBoard` writes every player's space, shards and jars to the Game Instance by ball colour (`SavePS`), the round count goes up, MINIGAME TIME! is called out and `GoMinigame` calls `GI.PickFromPlaylist` and travels to it.
2. **The minigame** runs as usual. `GI.ReportResults` sends a type 4 match to `BoardResults`, which records the finishing order in `BoardOrder` (`RecordBoardOrder`: places 1 to 12, then anyone without one) and doesn't end the match. Players tied on a place keep their join order. The results card says "Back to the board in a moment".
3. **Back to the board:** `TravelNext` sees a running board match and travels to `BoardMap`. `StageBall` then `RestorePS` puts each piece back on its saved space with its shards and jars, and the jar goes back on its saved space. `BeginBoard` sees a game in progress (`BoardActive` and `BoardRound` above 0): `ResumeOrder` sets the order from `BoardOrder` and calls out who rolls first.
4. **The end:** `FinishMinigame` calls `EndBoardMatch` (`BoardActive` off) before the usual results, so the next travel goes to the lobby, or in free play starts a fresh board.

A board map opened on its own (Play In Editor, free play) makes its own match with `GI.BeginMatch(4, MaxRounds)`, so it travels to minigames too.

**Shared Blueprints changed for this:** `BP_BallMania_GI` (`PickGame`, `TravelNext`, `BeginMatch`, `ReportResults`, `ClearMatch`, and the new `BoardResults`, `RecordBoardOrder`, `StartBoard`, `SaveBoardPlayer`), `BP_Lobby_GM` (summary and start for the board modes), `WBP_HostMenu` (mode and rounds buttons), `WBP_MinigameHUD` (the "Back to the board" line, no "TAKES THE SHOWDOWN" title), `WBP_DevMenu` (the board row). Their partial graphs are not in `Tools/board/`; edit them in the editor.

## Two modes

Decided and built on 20 December 2026; tested only by script (see [Testing](#testing)), never played by hand. Both modes are on Magma Foundry. The new spaces were inspired by Board Game Island's UFO, tornado and statues; the design is our own.

| | Board race | Board cookie jars |
|---|---|---|
| Lobby `LobbyMode` / GI `BoardMode` | 3 / 0 | 4 / 1 |
| Goal | first to the golden temple | first to `JarTarget` jars (host menu "Jars to win", 2 to 5, default 3) |
| Rounds | 6, 9 or 12 (never no limit) | 6, 9, 12 or no limit (GI `BoardRounds` 0, GS `MaxRounds` 0) |
| The temple | ends the game | passed through, then the mine cart |
| Cookie shards | none: minigames between rounds pay nothing | start with 10 (`StartTokens`); minigames pay 10, 7, 5, 4, 3, 2, then 1 by place (`PointTable`) |
| Ranking at the end | nearer the temple, then earlier in the turn order | most jars, then most shards, then earlier in the turn order |

"Earlier in the turn order" means the last minigame's finishing order, so there is always one winner (`IsAhead` in `BP_Board_GM`).

### Cookie shards

Shards are the match's cookies, `MatchPoints` on `BP_Minigame_PS`, so the minigames between rounds pay them the usual way. In a race `GI.ReportResults` skips `ApplyResults` (match type 4 with `BoardMode` 0), and it skips it for the board's own final result in both modes, so the board's results don't pay cookies on top. GI `BoardTokens` now keeps shards across travel. A player back from a minigame keeps the larger of their current and saved shards: the payout arrives through `CopyProperties`, and a player who rejoins gets the saved ones back.

### The cookie jar

- **Where:** `BP_BoardJar`, a jar floating in a gold beam, on a random blue space at least `JarAway` (4000 cm) from every piece; if there is none, any other blue space.
- **Opening:** passing or landing on it stops the turn player (stage 9). Jump ({jump}) opens it for `JarCost` 20 shards, the go-on key ({prev}) moves on. After `JarWait` 8 seconds it opens by itself if they can afford it. A player who can't afford it gets a callout and the move goes on.
- **After opening:** -20 shards, +1 jar, and the jar moves to a new space. The cameras look at the new jar for 2.6 s (`JarShowUntil`).
- **Saved across travel:** GI `BoardJars` (by ball colour, `SaveBoardJars(Ball, Jars)`) and `BoardJarSpace` (the jar's `Index` + 1).

### The mine cart

In the jar mode the temple (kind 6) is passed through. After it the piece rides the mine-cart track (35 rail stops, kind 11, in `Board/Spaces/Rails`) down to the start without using any of its moves: `RideTime` 0.13 s a stop, flat (no hop), the ball 95 cm over the rail stop. The ride off the temple starts at that height too (`HopOn` lifts `HopFrom`), because the piece sits only 30 cm over the goal and the cart, 95 cm under it, started buried in the plateau. At the start it carries on with its remaining moves. `BP_BoardCart` is local, not replicated: it parks on the first rail stop and follows the riding piece while `GS.bRiding` is set. The camera moves faster during the ride, and the prompt reads "All aboard the mine cart!".

### Space effects in play

See the [space table](#space-language-all-boards) for what each space does in each mode.

- **Player die** (swap, eruption): stage 7. `BP_BoardDie` shows `SM_Board_PlayerDie`, its body cycling through the other players' ball colours (`PickBalls`) until `PickResult` is set. Each other player's weight is (players - rank + 1)², so the leader comes up most.
- **Number die** (chance, and eruption in a race): stage 8, `Dice` 0 while it tumbles.
- **Pieces moved by an event** (moving back, a swap): stage 10. `FocusPS` is the piece being hit; the cameras and the die follow it, and `EventText` gives the prompt its words.
- **Swap:** both pieces fly to each other's space.
- **Chance:** the odds of good luck rise from 35% for the leader to 75% for the last player.

## Next

- The drawbridge gimmick (the bridge goes up or down) and erupting vents.
- Sounds for the roll, each hop, each space effect and the fork.
- Board pieces for the dev menu: jump to a space, set the dice (the game mode's `DevPlace`, `DevJar` and `DevPurse` events are there for scripts).
- A board pick in the lobby once there is more than one board (`BoardDef` is always Magma Foundry now).
- Play both modes by hand, including a full 12-round race and a no-limit jar game, to check the 30 to 40 minute length and whether 20 shards a jar is right.
- The results card's COOKIES column shows 0 in a race (no shards) and the shards total in the jar mode; show jars there, or hide the column in a race.
- Delete the old `LavaLuck` event in `BP_Board_GM` and the unused `Tokens` on `BP_Board_PS` by hand.
- Rerun `board_leave.py` with the shards and jars.
- Lava that moves (a panning material) and steam that drifts (Niagara); both are static meshes now.
