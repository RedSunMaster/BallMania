# Demolition Day

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#18-demolition-day); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Flatten the tower together before the horn: a longer, faster run-up hits harder |
| Three words | Run up, smash |
| Format | Co-op with a personal ranking: everyone wrecks one tower, each scores their own damage, nobody goes out |
| Length | 90 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. New: breakable panels with a run-up damage rule. Uses the flattened state, telegraph kit and head-count scaling |
| Modules | Score (`Unit` "damage"), Timer (`Duration` 90) |
| Folder | `Content/BallMania/Minigames/DemolitionDay` |
| Theme | A building site on a sunny morning: packed-earth yard, blue hoardings, scaffolding, a crawler crane with a wrecking ball, a three-storey concrete block with a gold top floor |

## Rules

1. Balls start round the yard (12 `BP_MinigameSpawn` markers on a square ring 2200 out from the tower's centre), facing it.
2. **The tower** is a concrete frame that never breaks, filled with **panels** that do. Three storeys, each 400 floor to floor:
   - storey 1: grey block panels, 12 (one doorway on each side);
   - storey 2: red brick panels, 15 (one doorway, south, reached by scaffold);
   - storey 3: gold panels, 15 (one doorway, north, reached by scaffold).
3. **A hit.** The host checks every ball against every intact panel on a 0.05 s tick. A ball hits a panel when:
   - its centre is within 25 + `HitReach` (15) of the panel's face, and
   - its speed toward the panel (velocity along the panel's inward normal, from the host's sample 0.1 s before contact) is at least `HitMinSpeed` (300), and
   - it hasn't hit that panel in the last `PanelCooldown` (0.6 s).
4. **Damage = speed x run-up, never raw speed:**

   Damage = round(`DamageScale` x speed / 1000 x min(RunUp, `RunUpCap`) / 100), at least 1, with `DamageScale` 1.0 and `RunUpCap` 2000.

   | Hit | Speed | Run-up | Damage |
   |---|---|---|---|
   | Full roll after a long run | 750 | 2000 | 15 |
   | Long run, boost at the end | about 1500 | 2000 | 30 |
   | Boost from a standstill | about 1500 | 300 | 5 |
   | Bumbling into a wall | 350 | 400 | 1 |
5. **Run-up** is the distance the ball has rolled (horizontally, summed on the host each tick) since its last hit. It resets to 0 at each hit, and when the ball nearly stops (under 150 for 0.5 s). It is capped at `RunUpCap`.
6. **Bounce back:** after a hit the host launches the ball back off the panel (`HitBounce` 350 along the normal, 150 up), so a ball can't grind a wall.
7. **Panel health** = `PanelHealth` (25) x storey factor (1.0, 1.2, `GoldFactor` 1.5) x max(0.5, players / 4). Cracks show at 66% and 33%.
8. **A panel at zero:**
   - its collision turns off at once on every machine, so balls can roll through the gap;
   - it creaks and leans out 10 degrees for `TipWarn` (1.2 s) while a telegraph shadow (`BP_Telegraph`, a 400 x 400 rectangle) marks where it will land, on the first surface below it, outward from the wall;
   - then it falls flat outward. Every ball in the footprint (host distance check, 25 grace) is **flattened** (`Flatten(FlattenSeconds, 2)`: 1.5 s flat, then 2 s immune);
   - the fallen panel lies as rubble with no collision for 3 s, then sinks away.
9. **Shoving counts.** When a ball bumps another (`OnBump`, host), the host records the initiator, the time and the initiator's run-up, and resets that run-up. If the victim hits a panel within `CreditWindow` (1.0 s), the damage is the victim's speed x the initiator's recorded run-up, and it is credited to the initiator. The victim's own run-up is kept.
10. **The wrecking ball** swings on a fixed arc through the east side of the yard (`SwingPeriod` 6 s, 50 degrees each way), 1000 clear of the tower. It has no collision. Any ball within 125 of its centre (host, every tick) is launched away from it (`WreckSpeed` 1500, 300 up) and its run-up set to `WreckRunUp` (1500). So a ball that rides it into a panel hits hard, for itself.
11. **The gold floor:** if every gold panel is down before the horn, everyone who hit a gold panel at least once gets `GoldBonus` (40) damage points. Shout "TOP FLOOR DOWN!".
12. **The end:** at `FinalAt` (87 s), the finale: balls freeze, the finale camera frames the tower (`FinalePoint`), the horn sounds and charges blow every panel still standing outward in dust. The bonus is paid then, if earned. Nothing scores in the finale. `bFinale` is cleared at 89.5 and the Timer ends the game at 90.
13. **Nobody falls out.** The yard is closed by hoardings with invisible Pawn-only walls (800 high). A ball that drops out of an upper storey through a gap lands in the yard.

**Changed from the ideas doc:**

- Panels are **solid while intact**, not overlap-only, because a ball that rolls through an unbroken wall reads wrong. They never move while solid: collision goes off the instant health reaches zero, and the falling panel has none, so the rule against moving collision still holds.
- The run-up **resets when the ball nearly stops** and is **capped**, so a wandering ball can't bank a huge hit and there is a clear best run-up to learn.
- The **bounce back** stops a ball grinding one wall, which the original didn't cover.
- The wrecking ball sets the thrown ball's run-up, so it becomes a tool to use rather than only a hazard.
- No "last 20 s pay double": the end is physical (every remaining panel blows out) and the gold floor bonus is the late goal.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the tower, the scaffolds and the crane swinging; it ends with the gold top floor catching the sun |
| 0 to 5 s | Everyone charges the tower. The first hits pop numbers off the walls: a long run-up's 15 next to a 3 teaches the rule |
| 5 to 40 s | Storey 1 breaks open. Balls get into the ground floor and ram outward; the first panels fall and flatten someone |
| 40 to 70 s | The fight moves up the scaffolds to storeys 2 and 3. Shoving rivals into walls, riding the wrecking ball |
| 70 s | Shout "TWENTY SECONDS!"; the music switches to its intense version. The gold floor is either within reach or not |
| 87 s | Finale: the horn, the charges, every panel still standing blows out; the gold bonus if earned |
| 90 s | Results by damage |

## Tuning

All on `BP_MG_DemolitionDay_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `DamageScale` | 1.0 | Bigger numbers, faster clearing | Slower clearing |
| `RunUpCap` | 2000 | Reward longer runs (fewer hits) | Reward hitting often |
| `HitMinSpeed` | 300 | Ignore weak bumps | Count every touch |
| `HitReach` | 15 | More forgiving contact | Stricter contact |
| `PanelCooldown` | 0.6 s | | |
| `HitBounce` | 350 | Push balls further off the wall | Let them stay close |
| `PanelHealth` | 25 | A tower the lobby rarely finishes | One it always finishes |
| `GoldFactor` | 1.5 | Make the gold floor a stretch | Make it easy |
| `TipWarn` | 1.2 s | Easier to dodge falling panels | Harder |
| `FlattenSeconds` | 1.5 s | Bigger penalty | Smaller (keep under 3 s) |
| `CreditWindow` | 1.0 s | More shoves credited | Fewer |
| `SwingPeriod` | 6 s | A slower, easier ball to ride | A busier crane |
| `WreckSpeed`, `WreckRunUp` | 1500, 1500 | Make riding the ball pay | Make it only a hazard |
| `GoldBonus` | 40 | Make the co-op goal matter more | Less |
| `FinalAt` | 87 | | |

## Player counts

| Players | Panel health factor | Cranes | Notes |
|---|---|---|---|
| 2 | 0.5 | 1 | Two balls can just about clear the tower; it becomes a race for the big hits. No AI |
| 3 to 4 | 0.75 to 1.0 | 1 | The design point: about 1300 health, about what four trying players deal in 90 s |
| 5 to 8 | 1.25 to 2.0 | 1 | Crowded ground floor; shoves and falling panels matter |
| 9 to 12 | 2.25 to 3.0 | 2 (a west crane tagged `Extension`, `BP_ArenaExtension` `MinPlayers` 9) | The yard is busy; the second wrecking ball keeps the west side moving |

## Finishing order

The Score module ranks by total damage. Ties share a place. `ResultText` is "`N` damage". If the gold floor fell, set `WinnerName` to nothing and let the winner shot run as usual; the shout already told everyone. Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_DD_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 750 | The baseline: 2000 of run-up takes under 3 s |
| `JumpZ` | 0 (keep 700) | Hop rubble and get round crowds; jumping into a wall still counts if the speed toward it is high enough |
| `bCanBoost` | on, "BOOST" | The boost at the end of a run is the big hit |
| `BoostPower` | 3.0 | Default |
| `bCanDraft` | off | |
| `bSlopeSpeed` | on | Coming down a scaffold ramp gives a faster run |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the yard floor (`FloorZ`; put the yard at z 2000 like the template). `ArenaCentre` is the tower's centre at yard height. North is +Y. `ViewScale` 1.4.

```
            top view (not to scale)
   +----------------------- hoarding, 3000 out -----------------------+
   |                north scaffold (to storey 3, two flights)          |
   |                  =========================                        |
   |               +-----------[door 3]----------+                     |
   |               |                             |        crane pivot  |
   |  spawn ring   |   TOWER 1600 x 1600         |  (1800, 0, z 1300)  |
   |  2200 out     [door 1]     core 400        [door 1]  o~~~ swing   |
   |               |                             |        N-S, 1000    |
   |               +-----------[door 2]----------+        clear of the |
   |                  =========================           east face    |
   |                south scaffold (to storey 2)                       |
   +-------------------------------------------------------------------+
```

- **Yard:** a flat square 6000 x 6000, pale packed earth, closed by hoardings at 3000 out with invisible Pawn-only walls behind them.
- **Tower:** 1600 x 1600 outside, centred on `ArenaCentre`.
  - Frame: four corner columns (60 x 60), floor slabs 30 thick at z 0, 400 and 800, a roof slab at 1200, and a central core 400 x 400 from the ground to the roof. The frame and slabs are solid and never move.
  - Panels: four 400-wide slots per side per storey, 370 high, 30 thick, set flush with the outside of the frame. Doorway slots have no panel.
  - Inside each storey: a 1540 x 1540 floor round the core, enough for a 1500 run-up diagonally round it.
- **Doorways:** storey 1 has one in the middle-left slot of each side. Storey 2 has one on the south side and storey 3 one on the north side, each at the top of its scaffold.
- **Scaffolds** stand 500 out from the face, so falling panels land in the gap and never on a ramp:
  - South: a ramp 300 wide rising 400 over 2400 (9.5 degrees), parallel to the south face, then a 500-long bridge into the storey 2 doorway.
  - North: two flights of the same slope (a switchback with a 300 x 300 landing at z 400), then a bridge into the storey 3 doorway at z 800.
  - Plank decks with tube rails; the rails are scenery and the deck edges have low invisible kerbs (Pawn only, 60 high) so a ball doesn't fall off by accident.
- **Wrecking ball:** a crawler crane at (2600, 0) with its pivot at (1800, 0, 1300). Chain 1210, ball radius 80, so the ball's centre is 90 off the yard at the bottom of the swing. It swings north to south, so it sweeps about 930 each way.
- **Spawn markers:** a square ring 2200 out from the centre, 12 of them, none on the east side within 1200 of the crane's arc, 92 above the yard.
- **Props:** cones, barriers, a skip and a portable office round the edges, as scenery outside the play space.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DemolitionDay_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `RunUps` (map ball to distance), `LastPos`, `VelHistory` (last 0.2 s of velocity per ball), `PendingShoves` (victim, initiator, time, run-up); `HitTick` (0.05 s: run-up, panel hits, wreck hits), `OnBump` override (shove credit), `Hit(Ball, Panel, Speed, RunUp, CreditTo)`, `BreakPanel(Panel)`, `LandPanel(Panel)` (flatten check), `CheckGold`, `StartFinale`, `FinaleBlow`, `FinaleEnd`, `ResetArena` (rebuilds every panel's health); game-state class `BP_DD_GS`, controller `BP_DD_PC`, pawn `BP_DD_Ball` |
| `BP_DD_GS` | `BP_Minigame_GS` | Replicated: `PanelsLeft` per storey (three ints), `GoldDown` (bool) |
| `BP_DD_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_DD_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_DD_Ball` | `BP_Character` | Replicated `RunUp` (owner only, rounded to 10, updated every 0.1 s) for the HUD meter |
| `BP_DD_Panel` | Actor, placed, replicated | `Storey`, `MaxHealth`; replicated `Health` (RepNotify: cracks, collision off at zero), `BrokenAt` (server time: every machine plays the lean, fall and sink from it). A static box collider (Pawn block) separate from the mesh. Crack overlays `SM_Site_CrackA` / `B` shown by health |
| `BP_DD_Wreck` | Actor, placed, not replicated | Crane, chain and ball. Every machine sets the swing angle from `GetServerWorldTimeSeconds` (sine, `SwingPeriod`, phase 0 at the round start); the game mode asks it for the ball's centre at any time |
| `BP_DD_Number` | Actor, local only | World-space damage number that rises off a panel and fades over 1 s; spawned on every machine from a multicast on each hit (value, location, colour) |
| `WBP_DD_HUD` | UserWidget | See UI |
| `DA_MG_DemolitionDay` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Flattened state with immunity** (`BP_Character.Flatten(Seconds, ImmuneAfter)`), for balls under a falling panel. First specified by [Button It](button-it.md#shared-flattened-state-bp_characterflatten); build it here, as that spec describes, if this game comes first.
- **Telegraph kit** (`BP_Telegraph`, specified in [High and Dry](high-and-dry.md)), for the shadow under a tipping panel: the striped square (`SM_Telegraph_SquareStriped`) at 4 x 4 m, `Lead` = `TipWarn`, no horn.
- **Head-count scaling** (`PlayersAtStart`), for panel health.
- **Fun log.** Events: `score`, `lead`, `hit` (value = damage, plus a second line `runup` with the run-up), `shove` (value = credited damage), `wreck` (a ball launched by the wrecking ball), `break` (value = storey), `flat` (a ball flattened), `gold` (gold floor down).
- **Per-player pop**, for "SHOVE +12", "FLATTENED!" and "BIG HIT!".

## Networking

- The host decides every hit, its damage, panel health, breaks, flattening, shove credit and wrecking-ball launches, by distance on its 0.05 s tick. No hit events.
- Speed is read from the host's velocity history 0.1 s before contact, so a ball already stopped by the wall still hits at the speed it arrived with.
- The hit bounce and the wrecking-ball launch use `LaunchCharacter` through the shared launch path, so `TrustUntil` covers them.
- Panels never move while solid. `Health` replicates with a RepNotify that switches collision off on every machine at zero; call `ForceNetUpdate` on the panel when it changes. A client may meet the panel's collision for one trip after the host has removed it; the bounce back usually hides this, but count corrections at a breaking panel.
- The falling panel, rubble and finale have no collision. Every machine plays them from `BrokenAt` against the server clock.
- The wrecking ball isn't replicated: every machine computes its angle from the server clock. The host's distance check uses the same function.
- Flattening is the shared replicated state, applied on every machine in the ball's tick; `Flatten` sets `TrustUntil` itself, since it stops a ball without a launch.
- `RunUp` replicates to the owner only; the HUD meter is a display, never a decision.
- **Corrections test at 150 ms:** a client makes ten full-speed hits (bounce back), rides the wrecking ball into a wall, and rolls through a panel the moment it breaks. Count `Server: Error for` lines during each; the pass mark is 0.

## UI

**Definition:**

- `DisplayName` DEMOLITION DAY.
- `Tagline` "Run up, smash".
- `HowToPlay` "Long run-up, big smash!" (23 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` site orange (1.0, 0.5, 0.05).
- `Icon`: a wrecking ball hitting a brick wall.

**How-to card:** the shared card, with jump and boost rows.

**HUD (`WBP_DD_HUD`, over the shared HUD):**

- **Run-up meter,** bottom centre above the boost meter: a `WBP_Pill` bar (pink fill, dark outline) filling with `RunUp` / `RunUpCap`, with the number you'd hit for at full speed now ("HIT 15") on a `WBP_Pill` chip at its right end. It turns gold when full. It empties at each hit, so the rule is learned by watching it.
  - Under it a `WBP_PromptLine`: "Full? {boost} into a wall!", shown for the first 20 s only.
- **Tower progress,** top centre under the clock: three stacked `WBP_Pill` strips, one per storey, each a bar of panels left. The top one is gold with a crown glyph (`T_UI_CrownGlyph`, drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`). A tick badge (`WBP_Badge`, `T_UI_TickGlyph`) on a storey that's cleared.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Damage numbers** rise off the panel at every hit, seen by everyone: white with a dark purple outline for under 15, gold and 30% bigger for 15 or more, so a big hit is seen across the yard.
- **Cracks** on panels at 66% and 33%.
- **Falling-panel shadow:** a dark rectangle with a red dashed edge that fills inward over `TipWarn`, shape plus colour.
- **Flattened ball:** the shared flattened look (a squashed disc), with stars circling it.

**Per-player pops:**

- A hit of 25 or more: "BIG HIT!" (gold).
- A shove credited to you: "SHOVE +12" (gold); to the victim nothing (their own hit didn't count).
- Flattened: "FLATTENED!" (red).
- Gold bonus: "GOLD BONUS +40" (gold) for each player who earned it.

**Shouts** (one at a time, so only for global moments): "GROUND FLOOR DOWN!" and "FIRST FLOOR DOWN!" when a storey is cleared, "TOP FLOOR DOWN!" when gold falls, "TWENTY SECONDS!" at 70 s, "DEMOLISHED!" or "STILL STANDING!" in the finale. If two storeys clear in the same frame, show only the higher one.

**Camera:** the default follow camera, with `ViewScale` 1.4. Inside a storey the follow camera must not be blocked by the slab above: check the shared camera's collision with the slabs and lower its distance indoors if needed. A flattened player gets a short camera shake.

**Results:** "`N` damage".

## Art

Script `Tools/blender/assets/building_site.py`; import with `Tools/demolition_day_import.py`; map with `Tools/demolition_day_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Site_Yard` | Square 62 x 62 m (past the 60 m hoarding line), 1 m thick, tyre ruts and a few puddle patches. Origin at the centre of the top | `Dirt` (`MI_Kit_SiteDirt`), `Mud` (`MI_Kit_SiteMud`) | One flat convex box |
| `SM_Site_Slab` | Floor slab 16 x 16 m, 0.3 m thick, with a 4 x 4 m hole for the core and chamfered edges. Origin at the centre of the top | `Concrete` (`MI_Kit_SiteConcrete`) | Four boxes round the hole |
| `SM_Site_Core` | Core 4 x 4 m, 12 m tall, lift door painted on each side. Origin at the foot centre | `Concrete`, `Stripe` (`MI_Kit_SiteStripe`) | One box |
| `SM_Site_Column` | 0.6 x 0.6 x 4 m column with rebar stubs on top. Origin at the foot centre | `Concrete`, `MI_Kit_Iron` | One box |
| `SM_Site_Panel_Block` | Breeze-block panel, 4 m wide, 3.7 m high, 0.3 m thick, an orange edge trim all round (the "will break" warm edge). Origin at the bottom outer edge centre (the tipping hinge), outside face toward +X | `Block` (`MI_Kit_SiteBlock`), `Edge` (`MI_Kit_SiteEdge`) | None (the Blueprint has its own box) |
| `SM_Site_Panel_Brick` | The same in red brick courses | `Brick` (`MI_Kit_SiteBrick`), `Edge` | None |
| `SM_Site_Panel_Gold` | The same in gold tiles with a crown stencil | `Gold` (`MI_Kit_Gold`), `Edge` | None |
| `SM_Site_CrackA`, `SM_Site_CrackB` | Zig-zag crack lines over a 4 x 3.7 m face, small and large; lone flat faces made with `Mesh.one_sided`, 1 cm proud of the face. Origin as the panels | `Crack` (`MI_Kit_SiteCrack`) | None |
| `SM_Site_ScaffoldRamp` | Unit ramp: plank deck 3 m wide rising 1 m over 6 m, with tube legs and rails. Scale Y for run, Z for rise. Origin at the low end, centre. Rises toward +Y in Unreal (check the FBX Y flip) | `Plank` (`MI_Kit_DockWood`), `Tube` (`MI_Kit_SiteTube`), `Board` (`MI_Kit_SiteYellow`) | One wedge hull |
| `SM_Site_ScaffoldDeck` | 3 x 3 m plank deck, 0.2 m thick, toe boards, legs 4 m down. Origin at the centre of the deck top | `Plank`, `Tube`, `Board` | One box (the deck) |
| `SM_Site_Crane` | Crawler crane: tracks, cab and a lattice boom reaching 8 m out at 13 m high. Origin at the foot centre, boom along -X | `Yellow` (`MI_Kit_SiteYellow`), `Stripe`, `MI_Kit_Iron` | One box round the tracks and cab |
| `SM_Site_WreckBall` | Iron ball, radius 0.8 m, with a yellow and black band and a shackle on top. Origin at the centre | `MI_Kit_BombIron`, `Yellow`, `Stripe` | None |
| `SM_Site_Chain` | Chain, 1 m unit along -Z, scaled on Z to length. Origin at the top | `MI_Kit_Iron` | None |
| `SM_Site_Hoarding` | 4 m plywood fence panel, 2.4 m high, with a painted stripe and feet. Origin at the foot centre | `Hoarding` (`MI_Kit_SiteHoarding`), `Stripe` | None (invisible walls block) |
| `SM_Site_Cone`, `SM_Site_Barrier`, `SM_Site_Skip`, `SM_Site_Office` | Traffic cone 0.7 m; barrier 2 m; skip 4 x 2 m; portable office 6 x 2.5 m. Origin at the foot | `MI_Kit_SiteEdge`, `MI_Kit_Cream`, `Yellow`, `Hoarding`, `MI_Kit_Iron` | None (outside the play space) |
| `SM_Site_Plunger` | Detonator box with a T-handle, 0.8 m, on the office steps for the finale shot. Origin at the foot | `MI_Kit_SiteEdge`, `MI_Kit_Iron` | None |

Dust from falling panels and the finale reuses `SM_Blast_Puff` with a new dust tint (`MI_Kit_SiteDust`), and `SM_Blast_Ring` for the shockwave, in the `BP_BombBlast` style.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_SiteDirt` | Pale ochre earth (0.6, 0.48, 0.32) | `Variation` 0.2, `VariationScale` 400 |
| `MI_Kit_SiteMud` | Darker earth (0.32, 0.24, 0.16) | |
| `MI_Kit_SiteConcrete` | Pale warm grey (0.62, 0.6, 0.56) | `Variation` 0.12 |
| `MI_Kit_SiteBlock` | Cool grey (0.45, 0.47, 0.52) | |
| `MI_Kit_SiteBrick` | Brick red (0.6, 0.2, 0.1) | `Variation` 0.15 |
| `MI_Kit_SiteEdge` | Hazard orange (1.0, 0.4, 0.02) | |
| `MI_Kit_SiteCrack` | Near black (0.04, 0.03, 0.03) | |
| `MI_Kit_SiteYellow` | Plant yellow (1.0, 0.7, 0.02) | |
| `MI_Kit_SiteStripe` | Charcoal (0.05, 0.05, 0.06) | |
| `MI_Kit_SiteTube` | Galvanised grey (0.55, 0.57, 0.6) | `Metallic` 0.5, `Roughness` 0.5 |
| `MI_Kit_SiteHoarding` | Site blue (0.1, 0.3, 0.6) | Emissive 0.3 (= colour) so the backs facing away from the sun don't go dark |
| `MI_Kit_SiteDust` | Pale dust (0.75, 0.68, 0.55) | |

**Map** (`Tools/demolition_day_build.py`, safe to rerun):

- yard, slabs, core, columns, 42 `BP_DD_Panel` actors with their storey set, crack overlays as components;
- both scaffolds with bridges and invisible kerbs;
- the east `BP_DD_Wreck`, and a west one tagged `Extension` with a `BP_ArenaExtension` at `MinPlayers` 9;
- hoardings round the yard with invisible walls (Pawn only, 800 high), props outside the play space, 12 spawn markers;
- a bright morning sun from the south-east, so the panels' outside faces are lit from the yard.

Add a `Gallery/Site` group to `KitGallery`, with each panel shown whole and with both cracks.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Site_Thud` | New, three takes | A hit: a heavy thud, louder and lower with damage |
| `S_CookieCrack_01` to `04` | Existing | Cracks at 66% and 33%. Try these first; make `S_Site_Crack` only if they sound like biscuits |
| `S_Site_Creak` | New | A panel at zero leaning out. It is the warning; it must be heard |
| `S_Site_Crash` | New | A panel landing: a slab slap and rubble |
| `S_Site_Squash` | New, or the flattened sound from Button It if it exists | A ball flattened |
| `S_Site_Chain` | New, loop | The wrecking ball's chain creak and whoosh, volume from its swing speed |
| `S_Site_Clang` | New | A ball hit by the wrecking ball |
| `S_Site_Horn` | New | The site horn at the start and in the finale |
| `S_Site_Blow` | New, or `S_Bomb_Boom` | The finale charges |
| `S_Site_Ambient` | New, 20 s loop | Far machinery, a radio, birds |
| `S_Music_Site`, `S_Music_SiteIntense` | New, 38 s loops | Music: brassy and bouncy; intense from 70 s |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_site_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Players take real run-ups instead of bashing at walls, because the numbers tell them to.
2. A player can say why one hit was 4 and another 25.
3. Shoving a rival into a wall happens and feels clever.
4. Working on one tower together feels like a shared goal, and finishing last still feels like you helped.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Average run-up at a hit (players trying) | Over 1000 | Under 600: the run-up rule isn't felt; make the run-up meter more prominent, or raise `HitMinSpeed` |
| Hits per player per minute | 12 to 20 | Under 8: too far between walls, or too much flattening |
| Share of damage from boost-ended hits | 30% to 60% | Over 80%: only the boost matters |
| Share of damage from wrecking-ball launches | Under 25% | Over 40%: riding the crane is the game |
| Share of damage credited by shoves | 5% to 20% | 0: `CreditWindow` too short |
| Rounds where the gold floor falls (4 players) | 30% to 70% | Always or never |
| Seconds flattened per player per round | Under 6 | Over 10 |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: last on 0.
- WANDER: a few small hits; well below anyone trying.
- Boost into the nearest wall every time it is ready: must lose to long run-ups.
- Press against one wall and keep pushing: 0 after the first hit (bounce back and run-up reset).
- Stand where the wrecking ball sweeps and let it throw you: must not win (it rarely aims you at a panel).

**Kill criteria:** after two rounds of tuning (`DamageScale`, `RunUpCap` 1500 to 3000, `HitMinSpeed` 200 to 400), the average run-up at a hit stays under 800, or Richard can't tell why a hit was big, or losing feels like only a smaller number. Then rework (try a run-up line drawn on the ground behind each ball, or panels that pay only the ball that breaks them) or drop the game.

**Script scenario:** `Tools/mp_test/demolition_round.py`, with 3 windows.

1. Put a client's ball 2000 from a storey 1 panel, facing it, and roll it straight in.
2. Check on every machine that the damage matches the formula within 10%, the number shows, and the client's `RunUp` reset.
3. Boost a client into a panel from a standstill 300 away and check the damage is under a third of step 1's.
4. Have the host bump a client into a panel and check the damage went to the host.
5. Bring a panel to zero with a ball standing in its landing footprint; check collision went off on every machine, the shadow showed for `TipWarn`, and the ball was flattened on every machine.
6. Put a client in the wrecking ball's path and check the launch, and the `WreckRunUp` on a following hit.
7. Repeat at 150 ms of lag and count `Server: Error for` lines during the hits, the wrecking-ball launch and the roll through a breaking panel (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Demolition Day to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Run up, smash"). In its body link docs/minigames/demolition-day.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Demolition Day grey-box from docs/minigames/demolition-day.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("DemolitionDay", "DEMOLITION DAY", modules ["Score", "Timer"]).
- Build the yard, tower frame, scaffolds and crane from engine cubes, cylinders and existing kit pieces at the
  sizes in the Arena section, with invisible walls and kerbs, BP_ArenaExtension for the west crane and 12
  spawn markers, from a rerunnable Tools/demolition_day_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_DD_GS,
  BP_DD_PC, BP_DD_Ball, BP_DD_Panel (cube panels), BP_DD_Wreck and BP_DD_Number. Damage must be speed x
  run-up as the spec says, never raw speed.
- Build the shared pieces the spec lists if they don't exist yet (flattened state from the Button It spec,
  telegraph kit with a rectangle, head-count scaling, fun log) as the playbook describes, and use them here.
- Use only the shared HUD plus the world damage numbers and a plain text run-up readout for now.
- Fill DA_MG_DemolitionDay and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report the
fun_report numbers against the spec's Fun test table, including the average run-up at a hit. Save as you go.
Restart the editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Demolition Day (docs/minigames/demolition-day.md, Networking and Fun test sections). Write
Tools/mp_test/demolition_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
every hit, shove credit, panel break, flattening and wrecking-ball launch from the client side as well as the
host. Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Demolition Day HUD from the UI section of docs/minigames/demolition-day.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the run-up meter,
tower progress and damage numbers, shown over a screenshot of the grey-box at 8 balls, and stop for me to pick.
After I pick: build WBP_DD_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_CrownGlyph with Tools/action_icons.py, build the shared per-player pop (playbook) if it doesn't exist, and
the world numbers and falling-panel shadow. Check it by screenshot on host and client, indoors and in the yard.
```

**Stage 4: art**

```
Make the Demolition Day art from the Art section of docs/minigames/demolition-day.md, following
docs/art-kit.md. Write Tools/blender/assets/building_site.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, UCX collision as listed, panel origins on the tipping hinge), build it with build_kit.py, import
with a new Tools/demolition_day_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_
instances after checking the names are free), and add a Gallery/Site group to KitGallery. Show me captures of
each piece in the lit gallery before placing them. After I approve, switch Tools/demolition_day_build.py from
grey-box to the real pieces, set the sun, and check the intro sweep has open sky with captures along its path
and the follow camera isn't blocked indoors.
```

**Stage 5: sound**

```
Make the Demolition Day sounds from the Sound section of docs/minigames/demolition-day.md with a new
Tools/audio/make_site_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the thud graded by damage, cracks, the creak warning before a panel falls, the crash, the wrecking ball's
chain from its swing speed, the horn and the intense music from 70 s. Tell me which ones I need to listen to.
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
- [ ] Grey-box playable; flattened state, telegraph rectangle and head-count scaling built or reused
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from hits, launches or breaking panels
- [ ] HUD mock-up picked; HUD, numbers and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; the creak warning heard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Does the follow camera work inside a 400-high storey, or does the game need a higher, wider camera indoors?
- Should damage use the speed toward the panel (as written) or the full speed? Toward the panel rewards square hits but may feel stingy on angled runs.
- Is the gold bonus enough of a shared goal, or does the co-op side need a lobby-wide reward that the match layer can't give (cookies are by placement only)?
- Does the Score module share places on a tie?

## Playtest notes

None yet.
