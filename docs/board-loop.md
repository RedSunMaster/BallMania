# Magma Foundry — The Crater

**Chase the jar.** Players see this mode as **Cookie Grab** (22 December 2026, tested by script only). Crumbs (internally shards) are spent at the cookie jar for cookies (internally jars), and the most cookies wins; see [board-game.md](board-game.md#crumbs-and-cookies) for the words (22 December 2026). Cookie jar mode uses `Board_MagmaLoop` and `DA_Board_MagmaLoop` (THE CRATER). [Magma Foundry](board-game.md) remains the race. Script testing only.

## Reading the board

The board climbs from an unmarked patch of ground on the south ash shore to a northern lookout. The long shore circuit follows the vents and climbs the east stairs to the furnace. A player can double back on Ember Dock, dive into the west grotto, circle the split lava lake, or take the high switchback to choose a descent. Red chevrons on the plan mark fast, one-way, single-move slide edges. No finish, rail stops or automatic return to start.

Alt chosen was measured before 24 December 2026, with jars on the 46 blue spaces only.

| Plan / node | Index | Next | AltNext | Alt chosen |
|---|---:|---|---|---:|
| 1 A | 1 | ASH SHORE | CRYSTALS | 58.9% |
| 2 B | 7 | VENTS | EMBER DOCK | 52.1% |
| 3 C | 14 | EAST STEPS | WEST RAMP | 77.5% |
| 4 D | 19 | FURNACE | SLAG CHUTE | 37.0% |
| 5 E | 26 | LOOKOUT | IRON YARD | 26.9% |
| 6 F | 31 | MINE RUN | SKY SLIDE | 45.9% |
| 7 G | 34 | CAVE | CALDERA | 70.0% |
| 8 H | 41 | SOUTH RIM | HIGH PASS | 29.4% |
| 9 I | 46 | LAVA BRIDGE | CINDER COVE | 52.3% |
| 10 J | 50 | UNDERPASS | SMELTER | 58.2% |

At F the Mine Run drops 25 m to the cave. Sky Slide crosses above the rim and descends 19 m across lava. D offers the 14 m slag chute back toward the vents, with a back-eight puck at the lip. Grotto traffic can choose a low passage through a short timbered rock tunnel or stairs to the caldera. The [space table](board-game.md#space-language-all-boards) defines the effects. Keep the current shared puck assets. The diagram uses the original Kind colours.

## Offline verification

From the project root in PowerShell, with Pillow available to the terminal Python for the diagram only.

```powershell
python Tools/magma_loop_layout.py
python Tools/magma_loop_sim.py 500
& "G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- magma_loop
& "G:/Programs/Blender/blender.exe" --background --python Tools/blender/preview_magma_loop.py
```

[Plan](../Saved/MagmaLoopPlan.png) · [Overview](../Saved/MagmaLoopOverview.png) · [Top](../Saved/MagmaLoopTop.png) · [Side](../Saved/MagmaLoopSide.png) · [Overpass](../Saved/MagmaLoopOverpass.png) · [Tunnel](../Saved/MagmaLoopTunnel.png) · [Drop](../Saved/MagmaLoopDrop.png). The preview assembles the meshes at their true world transforms. The export blend offsets them for inspection.

- 90 stops and 100 directed edges. One start, ten forks, eight plain, 20 chance, 20 forward three, 11 red, ten eruptions, seven swaps, two forward eight and one back eight (24 December 2026; before that 46 were blue). Jars can stand on 76 of them, all but the start, forks, geysers and the chute; by zone: works 18, grotto 17, crater 15, ash shore 11, ridge 10, vents 5. Stops 4 and 22 are plain because several tests put the jar there. No path has three quiet stops in a row. `Tools/magma_loop_build.py` `apply_kinds()` sets the kinds on the map and moves nothing.
- Six playable levels span 29 m. Ash shore 2 m (10 sites), cave and east approach 6 m (11), rim 12 m (12), foundry 20 m (9), switchback 22 m (1) and lookout 31 m (3). Sea is at −1 m and both static lava basins are at 8 m. The route spans 127 × 112 m on a nominal 180 × 160 m island.
- Loop lengths in moves are ABCDEFGA coast 41, HIJH crater 15, ABA ash shore 11, DED works 12, CDC chute 8, HFIJH sky 19, AGA grotto 14 and HFGH high pass 13. Fork gaps are 3/4/5/6/7 moves on 3/6/4/2/5 lanes respectively. Ordinary steps below 10 m average 6.96 m. All ground segments average 8.77 m including the long flights, ramp, tunnel and open underpass. Keeping landings off these features and retaining 90 spaces took priority over uniform 6 m spacing.
- Directed BFS reaches every stop. Mean 15.04 moves across distinct ordered pairs, diameter 35, 68.7% within 18. Mean to eligible sites 15.28, maximum 35. Long trips can exceed five rolls. The placement rule below controls the nearest player's trip.
- Two edge-disjoint paths exist for 90 of 8,010 pairs (1.12%) and **all 90 distinct ordered junction pairs**. Other endpoints have a forced first or last edge. The check removes each directed edge in turn and verifies that every junction still reaches every other junction.
- The check samples corridors, landings, bridge decks, pool beds, slopes and monotone drops. Sky Slide clears the lower lane by at least 5.03 m across the crossing. The race camera helpers use this island's sightlines and terrain in an isolated namespace. One analytical terrain fallback at Index 87. Blender’s original assembled ray test found an obstruction at 59 near the tunnel. Lowering the roof cleared it. These tests start at different heights. Cover both stops in engine and retain dynamic fallback. No stop lies inside the tunnel or under the deck.

### Simulated games

**Live rules (24 December 2026, quick check by script only, long tests pending):** 5 starting crumbs, a flat 15 a cookie, minigames 10 down to 2 (10 and 4 for two, 6 alone), chance 2 to 5, 12 rounds, chaining spaces and the jar rule below. Model and results: `Saved/playtest24/board/`. `Tools/board_economy_sim.py` and `Tools/magma_loop_sim.py` hold older money rules and no chains. The paragraph below and the table are the earlier 15-start model, kept for comparison. The earlier rules used 15 starting crumbs and a 15-crumb jar, with existing income and 7–12 directed moves to the nearest player when possible. Four players averaged 9.15 rounds to three and 7.84 purchases in 12 rounds (one per 1.53 rounds). With the same placement and former cost/start of 20/10 those figures were 10.64 and 7.28. At 15/10 they were 9.38 and 7.74. Reproduce comparisons by appending cost and start after 500 on the simulation command. These figures model automated play.

500 games per rule and player count, 6,000 games total for the recommendation. The gap measures individual player turns between purchases after the first in first-to-three. The two cookie columns are means after exactly 12 rounds without a jar target. Branch shares pool both rules.

| Players | Rounds to 3 | Turns between claims | Total cookies in 12 | Winner's cookies in 12 | Alt share |
|---:|---:|---:|---:|---:|---:|
| 3 | 7.86 | 4.26 | 8.07 | 4.02 | 52.07% |
| 4 | 9.15 | 5.86 | 7.84 | 3.46 | 52.07% |
| 5 | 10.16 | 7.39 | 7.78 | 3.14 | 52.97% |
| 6 | 11.21 | 8.91 | 7.92 | 2.87 | 52.45% |
| 7 | 11.97 | 10.22 | 8.03 | 2.72 | 52.58% |
| 8 | 13.16 | 11.74 | 8.05 | 2.58 | 51.51% |

Each round uses an independent random finishing order. Start with 15 crumbs and a d6. Between rounds pay 10/7/5/4/3/2/1/1, then first adds a d6 and second adds a d3. Players take the shortest route, break ties randomly and buy whenever affordable on forward passage or landing for 15. Purchases precede the landing reward. The model includes ±3 crumbs, rank-weighted chance, targeted swaps and eruptions, boosts and trail reversal. No chain effects, skill differences, saving decisions or player delays. It measures roll counts, not minutes.

Greedy play favours West Ramp, Lookout and South Rim. Check these decisions by hand. Longer real-time movement and camera delays need playtesting.

## Building the playable map

1. Run the layout check and Blender export above. `magma_loop_layout.py` defines the directed lanes, grade changes, collision margins, prop envelopes and camera sightlines. `Tools/blender/assets/magma_loop.py` exports five large meshes and 27 pieces of volcanic scenery. Basalt, ash and scorched lava margins use one palette throughout. The grotto keeps the blue crystals. No biome-specific ground materials.
2. In editor MCP Python outside PIE, `exec(open("G:/Documents/Projects/BallMania/Tools/magma_loop_import.py").read())` then `await import_loop(call_tool)`. Verify 32 saved packages. Use `board_setup.crater_schema` and the [shared graph build](board-game.md#rebuilding) before the first build. Partial sources in `Tools/board/shared/*_crater.bp` cover GI, lobby GM, host and dev menus. Apply only the affected events after reconciling live edits.
3. With a clean editor open the existing `Board/Maps/Board_MagmaLoop`. Only for a first creation use `magma_loop_build.make_map()`, which saves the template duplicate before loading it. `magma_loop_build.build()` checks the exact world, replaces `Board/` actors, sets BP_Board_GM, traces against the imported terrain, validates the graph, saves this level and writes `Tools/magma_loop_build.json`. `BP_BoardSpace` stores Zone, JarOK, AllPrevs, NextType, AltType, NextPath and AltPath in addition to links, index, kind and labels. Edge type 0 is a straight walk, then stairs, ramp, bridge, tunnel and slide. Vectors are UE centimetres. The race uses the defaults.
4. Run `magma_loop_verify.export()` inside UE. From a terminal run `python Tools/magma_loop_review.py plan`, Blender background with `-P Tools/magma_loop_verify.py`, then `python Tools/magma_loop_review.py capture` and `python Tools/magma_loop_review.py sheets`. Inspect `Saved/CraterReview/Sheet{A,B,C,D}_v3.jpg`. The 69 Lit stills include 12 transient 90 cm spheres with an assumed 90° horizontal FOV. Runtime screenshots live in `Saved/MpTest`.

## Network play

GI `SetBoardMode` selects the definition and map together. `BP_Board_GM.ReceiveBeginPlay` identifies the Crater by its ASH SHORE start zone when opened directly. Keep that key in sync if renaming zones. The start is an unmarked, path-coloured spawn. Logical index zero sits partway along the lane, independent of the first junction. Its gameplay marker stays hidden through ApplyMode. The race arch and old mine cart remain on the race island. No active mode enters the cart ride.

The server pauses mid-move at a fork and keeps MovesLeft. Each label includes one move to the chosen successor plus the successor’s shortest distance to the jar. There is no time limit at a fork (21 December 2026); a test script's `ForkWait` above 0 takes Next. Since 22 December 2026 the labels are not shown: the fork has only two flat arrows on the ground (`BP_BoardForkArrows`), picked by stick, keys or mouse (hover and click); the highlight starts on the way to the jar (`BP_BoardSpace.BestExit`) and the HUD shows only "{jump} GO". Gold route glints (`BP_BoardRoute`) mark the shortest route to the jar. See [board-game.md](board-game.md#wayfinding-and-economy-21-december-2026). `SelectEdge` and `FollowPath` use authored knots and speed by edge. A slide costs one move and cannot be reversed. `PS.Trail` records committed visits and pops at a back step, falling back to Prev at an empty trail. Teleports and swaps reset history. `SavePS` and `RestoreAt` encode each entry as space index × 16 + ball colour in `GI.BoardTrail`. The existing BoardSpaces and BoardJarSpace arrays/values use index + 1 for occupied entries.

`MoveJar` places the jar by everyone's own trip (24 December 2026). `ListSeats` runs one forward search per player (`SearchFrom`); a player who has already rolled this round counts 4 moves further, and the buyer's moves still to go come off. `RateSite` scores each unoccupied JarOK stop in another zone: nearest rival within a window (7 to 12 moves for two players, sliding to 2 to 7 for twelve), no player far ahead of the next or of the average, the trailing half no further than the leading half, and never one the buyer reaches first if there is any other (with two players: never one the buyer is 3 or more moves nearer to). `DrawSites` picks at random from the best, at least four sites. `Tools/magma_loop_layout.py` `place_jar` is the same rule in Python; `board_chain.py` compares the two. `MeasureJar` searches backwards via AllPrevs. `GS.Distances` replicates the table, `RefreshDistances` sets `PS.ToJar`. Sort by jars, then crumbs, then turn order. The reveal pulls out from the jar. Its gold column is world geometry and can be hidden by terrain or the frame.

Start with 5 crumbs. Passing and landing both pause at stage 9. OPEN costs 15. The card reads " 15 CRUMBS   HAVE n", or " 15 CRUMBS   NEED n MORE" with OPEN greyed. SKIP preserves the purse and continues the move. Use arrows or D-pad then Enter or bottom face button, or Space to open and A or left shoulder to skip. The card has no countdown and the choice no time limit (21 December 2026). It greys OPEN and reports the shortfall when unaffordable, and then the move goes on after 3 seconds, since there is nothing to choose. `RequestJar` checks player, stage and funds. `AutoJar` buys or skips only for a test script that sets `JarWait` above 0. Positive targets end at collection of the winning cookie. Zero selects most jars after finite rounds.

`OpenJar` sets the replicated server deadline `GS.CookieUntil`. Each local `BP_BoardJar` computes the flight from time remaining, shakes the jar, lifts `SM_Pickup_Cookie` above the lid and drops it into the turn piece. Only an instance that saw the flight plays the expanding ring and `S_Garden_Pop`. A join after expiry shows no cookie. `ClearTurnTimers` cancels collection on departure. The server settles payment and score together after 3.3 seconds. `JarShowUntil` times the following reveal: 8.6 s from 1 s after the catch, during which every camera visits the new jar (`BP_Board_PC.JarShot`, below).

The shared Glass-Belly Bakery Jar reuses the `SM_Board_BiscuitCrock` and `SM_Board_BiscuitLid` asset paths. A convex, single-sided skin uses `M_BakeryGlass` with a pale Fresnel rim. The opaque `SM_Board_BiscuitFill` jostles independently and disappears at the burst. The workbench preview cuts away the near half of the glass to show the cookies. Build with `blender -b -P Tools/blender/build_kit.py -- biscuit` and compare silhouettes with `blender -b -P Tools/blender/preview_biscuit.py -- crock`. In editor, execute `Tools/magma_import.py` then `await import_magma(BISCUIT)`. Build the locator materials with `jar_light("M_JarAura")` and `jar_light("M_JarShaft", True)`. After the board schema and components exist, `board_setup.cookie_meshes()` assigns the new art and audio. No map placement is needed.

During the choice the jar floats 265 cm to camera left and 110 cm lower. This leaves room for the trophy to cross the space and dive into the ball. For 1.2 seconds the jar rocks, its lid rattles and the roll loop rises in pitch. The camera kick, flash, spinning lid and fourteen tumbling mini cookies mark the burst. These are local, collision-free components. The large pickup carries `SM_Board_CookieHalo`, pauses above the jar, then curves around the belly into the ball. `BP_Board_GS.DrawPiece` uses the local catch time for a squash and rebound. `crater_cookie_frames.py` records this sequence and the change of lead. `crater_cookie_join.py` reconnects an observer during the wind-up.

The jar owns a pulsing radial halo on a plane 26 cm above the space origin. `BP_BoardDie` suppresses the usual active ring only when the roller occupies the jar site. The depth-tested shaft fades with height and distance from its centre line. It sits behind the jar and switches off during the choice and opening. The rim of the puck and icon remain visible.

`Tools/mp_test/crater_cookie_movie.py` captures the customised client view at 960 by 540. It temporarily sets `t.OverrideFPS` to 100, reads one frame every four game ticks and restores the previous value. Check `Saved/JarReview/frames/times.json` for 40 ms spacing before encoding the 130 PNGs at 25 fps. The GIF and MP4 are silent. `opening_contact.png` shows all frames.

The HUD reads `PS.Standing` and interpolates `PS.RowY` locally. It shows main colour, name, crumbs and cookies. The server breaks ties with crumbs then turn order. The separate race card still carries its badges and distance. Rebuild the row and HUD with `build_board_hud()` after generating graphs. Review captures go in `Saved/JarReview/`.


## Lessons from the build

- The shared +3 and −3 artwork was upside down when aligned to travel on a loop. Face each placed puck toward its own radial turn camera. The shared game state rotates the markings for the live view. Arbitrary reverse-angle review shots can still show inverted markings.
- Keep the start quiet. Use the terrain itself at space zero. A separate path-coloured pad still showed a rectangular bevel, so the build no longer places it. Lowering and narrowing the cave mouth cleared adjacent views. A radial camera intersects the roof during transit, so `BP_Board_PC.AimTurn` looks into the tunnel from its entrance. Slide cameras follow downhill. Mine Run uses flanged rails, bolted sleepers, braced trestles and a parked ore cart. Sky Slide and Slag Chute use concave troughs with raised rims and glowing seams. The lowest measured overpass underside was 5.70 m above the lower route across 129 samples.
- Split terrain triangles on path boundaries. Sample both abutments exactly and limit grid jitter by adjacent row spacing. The stair centreline rises before riser noses. Check the actual render mesh even for scenery with no collision. In the scatter output Fern, Shrub and Grass are inherited footprint categories mapped to EmberClump, AshTwig and CoalSpray.
- Check the world and PIE before each editor operation. Reimport can dirty the open map by updating components. A successful import reply alone does not guarantee that the render sections or package exist. Check both.
- Judge a jar's place by every player's distance, not the nearest one's. In the model, "7 to 12 from the nearest" gave a jar 1.5 turns nearer one player in 37% of two-player and 21% of four-player cases, and nearest the player who had just bought in 37% and 23%.
- With two players, "never nearest the buyer" pushes every jar towards the other one. A small allowance (2 moves) cut lopsided jars from 26% to 12% in the model.
- Count the turns that end on nothing. Forks and the start alone are 20%. Letting the jar stand on any kind of space, which waits while it is there, freed 18 more stops from being plain.
- `Saved/playtest24/board/runbp.py` runs board Blueprint text offline with a pretend clock, so rules can be tested before the editor is free.
- A board test must set `JarWait` as well as `RollWait` and `ForkWait`: at 0 the jar's offer waits for a player for good, which looks like a stall.
- `Shout` text is in the game state's `Callout`; `EventText` is the line at the bottom of the screen. The space tour starts only after the fly-through (`IntroEnd`).

## Verification on the volcanic rebuild

- 90 actors and 100 directed edges with reciprocal predecessor data. All 90 origins reach all 90 destinations. Stored edge types, vectors, labels, eligible sites and zones match the layout. The map has 674 props including seven landmarks and 140 details. All 727 static mesh actors passed collision checks. All 13 slide piers intersect their supporting surfaces. No prop had a positive low-vertex gap above terrain.
- 90 centres plus 1,080 shared slots. Largest ground discrepancy 0.001 cm. Closest sample to scenery 176.4 cm (55, slot 9) and to a structure 123.9 cm (28, slot 7). These are centre distances for a 45 cm radius proxy stacked through hat and tag height.
- 2,288 edge samples at intervals up to 50 cm. No unsupported runs. Largest inset seam mismatch 0.53 cm (38→39), largest downward deviation 4 cm at the rope runner (48→49), highest stair nose 55.53 cm above the straight grade (16→17). With the adjusted stair path the tightest ball margin was 4.08 cm (77→78). Closest terrain margin 18.07 cm and pier margin 24.41 cm on 32→33. Maximum rise/run 1.125 on 82→83.
- No stationary camera needed fallback and none were blind. Radial travel hit the tunnel roof at 11/21 samples. The entrance view cleared 21/21. The underpass cleared 21/21. Lava bed minimum 7 m, surface 8–8.055 m. Sea crest −0.8604 m, foam −0.80 m. These are checks on static mesh geometry.
- `Tools/mp_test/crater_network.py` uses two PIE windows, forced steps and real key input. `crater_bots.py` uses four, automatic decisions and no minigames. The initial six-round playthrough completed 24 turns, 115 observed changes of index and 268 state records. The script checks settled track offsets at turn boundaries. Mesh clearance is established separately by the geometry audit. It does not continuously test every cosmetic against every triangle in PIE.
- `board_most_jars.py` used lobby input and two players, advanced 12 round endings and ranked four jars/zero crumbs above three jars/99 crumbs. `board_leave.py` with MODE 1 restored space 20, 15 crumbs, jar distance and the d3 bonus in a three-window disconnect/rejoin. `board_minigame.py` took three players to Hot Cookie and back with positions 8/8/6, intact trails of 5/5/3 steps, +10 crumbs each and d6/d3/no bonus. The bonuses rolled 4+3 and 6+3. TEAL finished with one jar in round two.
- `board_paths.py` on the race gave +3 from 31 to 34, took the client fork and finished at the temple. `board_turns.py` sampled both machines for 45 seconds through round three. No Board Blueprint runtime errors in these runs. The shared log separately recorded WBP_DevMenu GetOwningPlayer errors during a Stampede session.

### Final multiplayer pass

- All 69 stills in the four v3 sheets came from SceneCaptureToolset in the rebuilt Unreal level. The 12 turn views use a transient proxy, including turns 37, 48, 54, 59, 81 and 87. The opening roll uses the actual players and dice in PIE. See Saved/MpTest/crater_opening_client.png.
- The host and remote client each opened on landing, skipped while passing, automatically bought while passing and automatically skipped when seven crumbs short. The disabled input left the stage active and the purse unchanged at eight crumbs. Both players' replicated distance arrays matched all 90 layout entries. The two exits at 1 went to 2 and 56. The prompt at 46 showed LAVA BRIDGE 16 and CINDER COVE 19 for a jar at 22. Edges from 16, 66, 48, 36, 32, 68 and 74 completed. All three slides stopped reversal. Backtracking the merge returned to 64. Buying jar two ended the game in first place.
- The client tour visited ten stops including the 15-crumb jar, followed by the opening roll. In the two-player save and return check the first four captures after round two arrived showed the board and pieces. The shared results card now fits a 640 � 482 viewport after a smaller horizontal offset in DrawChampion. Four jars beat three jars and 99 crumbs in MOST JARS.
- Race defaults, boost, fork and temple finish passed. The 45-second host/client trace reached round three. Swap, eruption, chance, red and chute exercised both dice and backwards movement. A Crater disconnect removed the active player and rejoining restored index 20, 15 crumbs and the d3 bonus.
- Three players travelled to Sumo and back with positions 8/6/6 and histories of 5/3/3 entries. Each received ten crumbs. The bonus order was d6/d3/none and the first rolls were 4+5 and 1+3. TEAL won in round two. The dressed four-player run finished six rounds, 24 automatic turns, 98 observed index changes and 248 state records.
- The old multi-column table was replaced by `WBP_JarRow`. `crater_standings.py` uses two, four and twelve players at both review sizes. For twelve it adds local seats after travel to stay within the PIE window limit.
- Limitations. Requesting twelve separate windows opened ten. With twelve seats already present across six windows before travel, Unreal hit a NetConnection NewPlayer ensure, disconnected four client worlds and left two players. The standings loop then read departing player states (405 repeated WBP_BoardHUD errors). Guard player references with IsValid even after successful casts. After that fix the 12-player joins, return and disconnect/rejoin tests had no board runtime errors. Pre-travel split-screen stability remains unresolved. The shared log also contains BP_Character LaunchCharacter errors during lobby startup, BP_RPS_Ball and WBP_DevMenu errors. No packaged or manual play pass.

### Number orientation check

The numerals are solid raised strokes in the imported meshes. At the 29.5 cm top, the 3 has its long bar at local Y +26 to +35 cm, to the right of the sign. The 8 has bars on both sides. No UV flip is involved. All measured components had positive scale and zero pitch and roll. A static editor shot such as C_FG_top_v3 sees the saved radial orientation. Only PIE runs the local game-state tick.

Matching camera yaw alone leaves perspective shear toward the image edges. BP_Board_GS now adds a yaw offset to numbered pucks only. For lateral offset x and camera depth d at the marking plane, use atan2(x cos(pitch), max(d, 1 cm)), limited to ±44°. This cancels the sideways projection of the local up stroke. It preserves the mesh winding, graph, positions and all scales. The faces remain horizontal. At grazing angles the image can still be foreshortened.

Run Tools/mp_test/board_puck_view.py through mp_test/run.py from a clean Lobby with MODE 1 then 0. Run python Tools/magma_puck_verify.py Saved/MpTest/puck1.json Saved/MpTest/puck0.json. The test uses live camera and component transforms on both machines, with a common 90° horizontal, 16:9 reference frustum. It checks every numbered component for positive right dot, and projects the local axes at each in-frame centre, including occluded centres. It checks positive projected handedness, positive screen-right and vertical tilt up to 45°. The projected up test accounts for perspective division. Host and client each sampled 27 Crater stops plus 24 movement frames, and 26 race stops plus seven movement frames. Blue is blank in race mode.

| Board | Pairs per run | Before, tilt failures / in frame | After, tilt failures / in frame | Worst before → after | Minimum right dot after |
|---|---:|---:|---:|---:|---:|
| Crater | 6,732 | 1,051 / 2,422 | 0 / 2,396 | 80.41° → 32.85° | 0.356 |
| Race | 858 | 142 / 256 | 0 / 256 | 79.79° → 1.58° | 0.719 |

No right-dot or handedness failures in either run. Movement timing changes the in-frame count slightly. Replaying yaw alone against the final camera samples gives 1,190 over-limit projections. Before telemetry lives under Saved/CraterReview/Before. The worst residual tilt was during the first client frame of Mine Run. This samples real play and does not guarantee every intermediate frame at every frame rate.
