# Shade Parade

**Status** — Playable, tested by script only. The design below is the original target. See [playtest notes](#playtest-notes) for the implementation, deviations and unresolved network and feel checks.

## At a glance

| | |
|---|---|
| Pitch | Stay in the shade: the ball nearest the middle of each drifting shadow earns the most |
| Three words | Chase the shade |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 70 s |
| Players | 2 to 12 (best 4 to 9) |
| Cost | S. Uses the zone pay helper (adds mode Distance if Meltdown hasn't), the telegraph kit and head-count scaling |
| Modules | Score (`Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/ShadeParade` |
| Theme | Desert bazaar at noon: a pale stone square baking in the sun, striped parasols gliding overhead on cables, stalls and arcades round the edge |

## Rules

1. Balls start spread round the square (12 `BP_MinigameSpawn` markers).
2. **Shadows.** `ShadeCount` parasols glide over the square, each on its own closed loop of cable, at `ShadeSpeed` (420, about two thirds of rolling speed). Each casts a round shadow of radius `ShadeRadius` (450) straight down, with a darker bullseye of radius `BullseyeRadius` (150) in the middle.
   - `ShadeCount` = ceil(players / `PlayersPerShade`), with `PlayersPerShade` 3, at most 4: 1 shadow for 2 or 3 players, 2 for 4 to 6, 3 for 7 to 9, 4 for 10 to 12.
   - Players are counted once, in `StartMatch` (`PlayersAtStart`, the head-count scaling piece). A player leaving doesn't fold a parasol.
3. **Shade pays.** Every `PayEvery` (0.5 s) the host ranks, for each shadow, the balls whose centres are inside it by flat distance to its centre, and pays `RankPay` (6, 3, 1) to the nearest three. Everyone else in that shadow, and everyone in the sun, gets 0. A ball under two overlapping shadows is ranked in each.
   - The server breaks equal distances by drawing lots. It shuffles the entrants independently for each shadow on each pay tick. Only distances equal to the nearest millimetre use the shuffled order. Neither the host nor a lower ball index gets priority.
4. **Rams.** The shared bounce, `BumpScale` 1.0. The aggressor advantage means a boosted ram knocks the sitter out of the middle and the rammer mostly keeps the spot. No extra code.
5. **Twisters** (the name players see since 22 December 2026; assets, variables and the notes below still say dust devil). From `DevilFirst` (10 s), every `DevilEvery` (9 s):
   - The host picks a random active shadow and forecasts its centre `DevilLead` (2.5 s) ahead. If necessary it shifts the marked spot away from a planter to give 275 cm of centre clearance. The red ring and whistle count down the final two seconds.
   - The funnel grows in place for 0.25 s without hitting anyone. It then drifts at `DevilSpeed` 300 cm/s, under half of normal roll speed (650). Its first bearing points roughly towards its chosen ball with up to 16° of random deviation. A sinusoidal crosswind and a weak pull towards the chosen position steer subsequent steps. Players can leave it behind without boosting.
   - **It hunts the crown.** Every two seconds it takes a fresh aim: at the ball wearing the crown (`ShadeRank` 1 from the last payment; the nearer crown if there are two), even if that was its previous choice; otherwise at the nearest validated ball, excluding its previous choice when another is available. A server shuffle decides equal distances rounded to a millimetre. Only one devil can be active. At a planter it follows the forward tangent. At the curb it turns back into the square.
   - The full life is now 5.75 s, up from 3 s. In the final second travel, spin, sound, size and hit radius diminish together. The last devil has a shorter life so it winds down before bullseye scoring.
   - A ball centre inside the current radius (`DevilRadius` 230 cm) is thrown `DevilUp` 550 up and `DevilOut` 1000 out once per devil: about 6.7 m and 1.1 s of air. A kick projected through the curb points inward instead. The player's immunity lasts through the rest of that devil's life.
   - **Dizzy.** A thrown ball earns nothing for `DizzySeconds` (2.5 s), judged on the host from the host-time `ThrownAt`, even if it steers straight back over the centre. Three small cream stars circle its head on every machine, and its owner sees "DIZZY! NO POINTS".
6. **The finish:**
   - From `FoldAt` (55 s) the parasols fold one at a time, every `FoldEvery` (3 s), until `FinalShades` remain: ceil(players / 6), so 1 up to 6 players and 2 for 7 to 12. A parasol flashes and its shadow's rim turns red for 2 s before it folds. The one with the fewest balls under it folds first.
   - From `BullseyeAt` (61 s) each remaining shadow pays only its nearest ball, and only if that ball is inside the bullseye: `PayBullseye` (6) per 0.5 s. The bullseye ring turns gold.
   - Dust devils stop at `BullseyeAt`.
7. **Nobody falls out.** The square is walled with invisible Pawn-only walls (600 high) inside the stalls.

**Changed from the ideas doc:**

- The folding order is "fewest balls under it" (the ideas doc didn't say), so the fewest players are thrown into the open.
- The final stage pays only the nearest ball inside the bullseye, not "the ball on the bullseye", because two balls can both touch it. The ideas doc's worry ("twelve balls on the last bullseye may be a blur") is why there are two finals at 7 or more.
- Devils appear ahead of a shadow, not at random, so they always hit the fight. They use the telegraph kit.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the square with the parasols already gliding and their shadows on the stone |
| 0 to 10 s | Everyone runs for the nearest shadow. The first "+6" pops teach the rule |
| 10 s | The first dust devil, telegraphed. Teaches that the middle is dangerous |
| 10 to 55 s | About five devils; shoving for the middle, switching shadows when one gets crowded |
| 55 s | Shout "PARASOLS CLOSING!"; the music switches to its intense version; the first fold |
| 55 to 61 s | One or two more folds, the crowd moves to what is left |
| 61 s | Shout "BULLSEYE ONLY!" The bullseyes turn gold |
| 70 s | Results by score |

## Tuning

All on `BP_MG_ShadeParade_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `ShadeSpeed` | 420 | Make holding the middle more work | Let balls settle (if nobody holds it at all) |
| `ShadeRadius` | 450 | More room in the shade | Tighter fights |
| `PlayersPerShade` | 3 | Fewer, more crowded shadows | More shadows, less contact |
| `RankPay` | 6, 3, 1 | Widen the first-to-second gap to reward the middle | Even it out |
| `PayEvery` | 0.5 s | | |
| `BullseyeRadius`, `PayBullseye` | 150, 6 | A friendlier finish | A harder one |
| `DevilFirst`, `DevilEvery`, `DevilLead` | 10, 9, 2.5 s | Increase the interval for fewer devils | More pressure on the middle |
| `DevilSpeed` | 300 cm/s (215 before 21 December) | Cover more ground | Make escape easier |
| `DevilTurnRate` | 60°/s | Tighten turns in open space | Let the wind carry it past |
| `DevilPursuit` | 0.28 | Give the chosen position more influence | Let the crosswind dominate |
| `DevilRetarget` | 2 s | Stay on a bearing longer | Change aim sooner, in 0.25 s steps |
| `DevilLife` | 5.75 s | Keep the funnel around longer | Clear the lane sooner |
| `DevilWindDown` | 1 s | Ease out earlier | End more abruptly |
| `DevilRadius`, `DevilUp`, `DevilOut` | 230, 550, 1000 (160, 900, 500 before 21 December) | Punish the sitter more | Gentler |
| `DizzySeconds` | 2.5 s | A throw costs more | A throw costs less |
| `FoldAt`, `FoldEvery`, `BullseyeAt` | 55, 3, 61 s | | |

## Player counts

| Players | Shadows | At the end | Notes |
|---|---|---|---|
| 2 | 1 | 1, bullseye only | A duel for the middle of one shadow; the second ball still earns 3. No AI |
| 3 to 4 | 1 to 2 | 1 | 3 players share one shadow; at 4 there are two, so a player can hold one alone until someone comes |
| 5 to 8 | 2 to 3 | 1 or 2 | The fold at 55 s forces everyone together |
| 9 to 12 | 3 to 4 | 2 | Two finals of up to six each. `ViewScale` 1.2 |

## Finishing order

The Score module ranks by total. Placement is one plus the number of strictly higher scores, so tied totals share a place. `ResultText` is "`N` points".

## Controls

`BP_SP_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | A shadow at 420 is two thirds of this: enough to stay with it, little spare |
| `bCanJump` | off | Height means nothing here, and a jump over a devil makes it pointless |
| `bCanBoost` | on, "BOOST" | The ram that evicts, and catching up with a shadow |
| `BoostPower` | 2.5 | 650 x 2.5 x 0.7 = 1140: one burst to reach the next shadow |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the floor (`FloorZ`; floor at z 2000 like the template). `ArenaCentre` is the middle of the square. `ViewScale` 1.0 (1.2 from 9 players).

```
               plan, square 4400 x 4400 (not to scale)
   +-----------------------------------------------------+  stalls and arcades
   |  M . . . . . . . . . . . . . M         walls inside |
   |  .     loop A (clockwise)     .                     |
   |  .   M . . . . . . . . . M    .                     |
   |  .   .  loop C (figure    .   .        P = planter  |
   |  M . . . .  in the middle). . M          with a mast|
   |      .   P          P     .                         |
   |      M . . . . . . . . .  M   loop B, D: the same   |
   |                               mirrored and offset   |
   +-----------------------------------------------------+
```

- **Square:** flat pale stone, 4400 x 4400, walled at the edge with invisible Pawn-only walls; the stalls stand just outside.
- **Loops:** four closed cable loops, one per possible parasol, each a rounded rectangle through masts at its corners:
  - A: 3200 x 3200, clockwise, round the outside (about 12,000 long, 29 s a lap);
  - B: 2000 x 3200, anticlockwise, through the middle north to south (about 9,600, 23 s);
  - C: 3200 x 2000, clockwise, through the middle east to west (about 9,600, 23 s);
  - D: 1600 x 1600, anticlockwise, round the centre (about 6,000, 14 s).

  Every loop stays at least 600 from the walls and rounds its corners with a 600 radius, so the corners of the square are never shaded (no hiding there). The loops cross, but at different times, so no spot is shaded all the time; the lazy test checks the busiest crossing.
- **Which loops run:** with 1 shadow, loop D (the central one, easiest to read); 2: A and D; 3: A, B, C; 4: all.
- **Parasols** hang from their cable 700 up, canopy 900 across. Out of reach of balls; no collision.
- **Masts:** 8 masts, each in a round stone planter 200 across and 60 high (solid, a ball bounces off it). They are the only obstacles. Loops share masts where they meet.
- **Spawn markers:** 12 in a ring of radius 1900 round the centre, 92 above the floor, none under a loop's starting point.
- **Shadows** darken the paving through a translucent 48-sided mesh. The mesh and the judge share the same centre, orientation and radius. The canopy has engine shadow casting disabled.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_ShadeParade_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StartMatch` override (picks the loops from `PlayersAtStart`); `DevilTick`, `DevilHitTick` (0.05 s), `StartFold`, `FoldNext`, `StartBullseye`, `ResetArena`; sets the zone pay helper's `Centres` each pay tick; game-state class `BP_SP_GS`, controller `BP_SP_PC`, pawn `BP_Character` |
| `BP_SP_GS` | `BP_Minigame_GS` | Replicated: `RoundStartTime`, `bBullseyeOnly`; `ShadeCentre(Index, Time)` (pure, from the loops and the server clock) |
| `BP_SP_Parasol` | Actor, placed (4) | A spline (the loop), `LoopIndex`, `Speed`, `Phase`; replicated `bActive`, `FoldAt`. Every machine places the canopy and the shadow disc from the server clock; folds by scaling the canopy on a timeline from `FoldAt` |
| `BP_SP_Devil` | One placed replicated actor | `StormPoint` interpolates the route. `StormScale` drives the shrinking ring and hit radius. The host's `DevilHitTick` checks contacts. |
| `BP_SP_PC` | `BP_Minigame_PC` | Movement defaults; feeds the shared HUD frame (`FeedHud`) |
| `WBP_SP_HUD` | UserWidget | See UI |
| `DA_MG_ShadeParade` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** `devilHit` records the victim's ball index and 1 for a centre inside any active shade at judgment, 0 for sun. `devil` still records the total thrown. Other events include `score`, `lead`, `rank`, `fold` and `switch`.
- **Per-player pop**, for "+6" and "THROWN!".
- **Zone pay helper, mode Distance** (`BP_MGModule_ZonePay`). Lightning Rod builds the module with mode Height. Shade Parade and Meltdown both need mode Distance; whichever is built first adds it:
  - `Mode` Distance measures the flat distance from each ball's centre to each point in `Centres`, an array of vectors the game sets before each pay tick.
  - Rank: `RankPay`, an array (6, 3, 1). If it isn't empty, the module ranks the balls inside `Radius` of each centre and pays by rank. This game uses it; at `BullseyeAt` the game sets `RankPay` to (6) and `Radius` to `BullseyeRadius`.
  - Bands: `DistBands`, an array of (`MaxDist`, `Pay`), used when `RankPay` is empty (Meltdown's rings).
  - `PayEvery`, and a `CanBePaid(Ball)` hook the game overrides (not used here).
  - **Lag allowance:** an optional `LagComp` flag. With it on, a client's ball is compared with where the centre was half that player's ping ago (`GetPingInMilliseconds` on the player state). Without it, a client at 150 ms is judged against a shadow that has moved on by about 30 cm. This game turns it on.
- **Telegraph kit** (`BP_Telegraph`, built by High and Dry) for the devil warning.
- **Head-count scaling** (`PlayersAtStart`, built by High and Dry) for the number of shadows.

## Networking

- The host decides ranks, pay, devils and folds. Nothing is judged on a client.
- **One target clock.** The server samples validated ball histories at 20 Hz. It chooses the most recent time supported by all eligible histories and evaluates every ball and shade at that time. The host subtracts the age of that sample from its draw clock. At GO and payment, `PaintSample` also poses the active rigs at the exact judged time so actor and timer tick order cannot leave the previous frame on screen.
- The client’s game-state clock already trails the server. Each ball receives `ViewTrim`, the positive remainder of the common delay after subtracting its own estimated move age. A locally controlled client pawn supplies that remainder to the local game state. The canopy and disc then follow the same analytical path at `GetServerWorldTimeSeconds` minus `PaintDelay`. No per-frame transforms are sent. `FoldAt` remains a round-clock deadline. Ping estimates, clock jitter and the difference between a live local ball and its scored historical pose still permit edge disagreements.
- **Compensation check.** The forced 40 cm test replays the same moving history off and on. The host must win off and the remote must win on at measured RTT above 240 ms and target travel above 49 cm.
- **Devil motion.** The server plans one leg at a time, starting 0.6 s before the first step of each leg. It appends up to eight quarter-second positions per update to replicated `Knots` (23 positions for a full life including the start). No transform stream or client target selection. Each world interpolates at the same delayed game-state clock as the parasols. The host calls `DrawStorm` again at the exact common history sample used for hits. The local ring and judged radius share the same wind-down function. Network timing and pawn history can still disagree at an edge.
- **Devil launches (changed 21 December 2026, tested by script only).** `BP_SP_Ball`'s private impulse queue (`Impulses`, `ImpulseTimes`, `FromServer` and the `AckImpulse` release) was removed. The devil throw now uses the shared launch hand-off in `BP_Character` (see [networking](../unreal/networking.md#movement-and-bouncing)), because with both in place a remote ball would have been launched twice. `AckImpulse` is still in the Blueprint but nothing calls it.
  - **Effect on the devil throw, 150 ms forced `devil` run:** movement checks are now held for 14 frames after `devilHit`, and two corrections of about 21 cm follow at the end of the hold. The old queue gave 0 and 0. The run fails the test's "no ignored checks" rule.
  - **Other changes in that run:** "camp" client median/peak rose from 6.3–7.3 / 8.4–9.4 cm to 9.2 / 11.0 cm, and "escape" from 1.0–1.3 / 1.6–2.4 cm to 3.4 / 3.6 cm. Single run.
  - **Boost runs:** unchanged.
  - **Proposed:** a per-launch "no hold" option in the shared hand-off for this throw. Not applied. See `Saved/collision/report.md`.
- **Corrections test at 150 ms:** a client following a shadow for 10 s, rammed out of the middle by the host's boost, and thrown by a devil. Count `Server: Error for` lines (the pass mark is 0).

## UI

**Definition:**

- `DisplayName` SHADE PARADE.
- `Tagline` "Chase the shade".
- `HowToPlay` "Stand in the shade to score." / "Nearest the middle scores most." / "Twisters leave you dizzy. Dizzy balls score nothing." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: empty (every action the controller allows).
- `AccentColour` saffron (1.0, 0.62, 0.1).
- `Icon`: a striped parasol over a blue disc.

**How-to card:** the shared card, with the boost row only.

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/ShadeParade.py`), tested by script only. The old `WBP_SP_HUD` is kept but never created.

- **Bar under the clock:** the last ten seconds before only the bullseye pays, with a parasol. **Held warning:** "BULLSEYE IN 3". Timed on the server's clock from the new replicated `BP_SP_GS.BullseyeAfter`.
- **Status, bottom right:** only "DIZZY 1.4", counting down.
- **Alerts:** "CROWN!", "DIZZY! NO POINTS", both from `BP_SP_Ball.Notice`. **Feed:** "TEAL IS DIZZY".
- A rival's +6 pops over their ball (`CreditPop`, a `WBP_WorldPop`). Nothing calls `BP_SP_Ball.Decorate`: don't add feedback there.

**In the world:**

- **Shadow cue.** Paving joints remain visible beneath eight gently shaded panels. A darker centre and a fine inner shadow mark the bullseye. The outer edge pulses red for the two-second fold warning. At 61 s the centre takes on a warm tint with a gold inner rim. The crown still identifies first place.
- **Leader crown:** a gold crown (`SM_Bazaar_Crown`, component `Crown` on `HatPivot`) sits on the ball ranked first in each shadow, on top of a worn hat when there is one (`BP_SP_Ball.CrownLook`), upright and not spinning. A thin gold ring (`CrownRing`, `SM_Telegraph_Ring` in `MI_Kit_Gold`) lies on the floor under it. Shown on every machine from the replicated `ShadeRank`. Shape plus colour, so it reads for colour-blind players. The old spinning `LeaderStar` is kept hidden.
- **Dizzy stars:** `SM_Bazaar_Dizzy` (component `Dizzy`) spins over a thrown ball until the replicated `DizzyUntil`. Since the 21 December follow-up: scale 1 → (1.8, 1.8, 2.5) so the stars are chunky, material `MI_Kit_Cream` → `MI_Kit_BoardYellow` (cream vanished on the sand), height crown + 14 → crown + 24 cm, and a ±12° roll wobble at 400°/s on top of the 300°/s spin.
- **Devil telegraph.** The red ring marks the spawn, follows the drifting funnel and shrinks with its hit radius in the last second.
- **Numbers:** a white "+6" over a ball when its rank changes to first, not every pay tick (twice a second would flood the screen).

**Per-player pops:**

- "CROWN!" (gold), with the frame's +6, the first time you're ranked first under a shadow after being outside.
- "DIZZY! NO POINTS" (red) when a devil launches you.

**Shouts** (one at a time, global moments only): "PARASOLS CLOSING!" at 55 s, "BULLSEYE ONLY!" at 61 s.

**Camera:** the default follow camera; the parasols are high enough not to block it. Check from a ball under a parasol that the canopy doesn't fill the view; if it does, hide the canopy for the local camera below 900 (a local fade, not a collision change).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/bazaar.py`; import with `Tools/kit_import.py` (`await import_kit("bazaar")`); map with `Tools/shade_parade_build.py`.

The kit is in `KitGallery` under `Gallery/Bazaar` and in the playable map. The notes below describe the original kit. The map uses a private warm floor material, colliding private mast and palm copies, stone curbs and four cable heights. Richard's review remains open.

- **Not made, use what exists:** the stall is `SM_Desert_Stall` at about 1.2 and the rug is `SM_Desert_Rug_Flat`, so `MI_Kit_BazaarRug` was not made.
- **The planter is two meshes** at the same origin: `SM_Bazaar_Planter` (the tub, filled with a low soil mound, collides with its visual mesh) and `SM_Bazaar_PlanterPalm` (no collision). The floor also collides with its visual mesh; its top is one flat plane with the grout drawn flush.
- **Playable shadow.** `BP_SP_Parasol.Pose` drives one translucent `MI_SP_CanopyShadow` on all four sections of `Paint`. The old `Lines` and `Eye` layers stay hidden. Custom primitive data supplies the gold and warning flags, both radii and the canopy yaw. Only the fabric shading turns. The stationary polygon orientation matches `InsidePaint`. Scallops pull the narrow transition up to 2.1 cm inward and the mesh clips everything outside the paying boundary. This keeps the silhouette nearly circular at playing distance.
- **Ball lighting.** Each world has its own `MPC_SP_Shade`. Each parasol writes its displayed XY and radius, using zero when hidden. `BP_SP_Ball` applies `MI_SP_BallShade` to ball and hat surfaces. Each visible point uses the same 7.5° chord test, with one tint even where two shadows overlap. The server continues to judge the ball centre at the existing payment time. A partly darkened ball may still be outside.
- **Rebuilding.** With ShadeParade open and PIE stopped, `Tools/shade_parade_shadow.py` provides `make_shadow()` for the floor and `make_shadow(ball=True)` for the overlay and parameter collection. Each creates its master and instance. Use the after-DOF translucency pass to retain the centre and warning colours through the follow camera's post-processing. The map builder reuses the saved instance. The kit mesh and gallery materials are unchanged.
- **The parasol's origin is the point on the cable**; the trolley wheel rides just above it, the canopy's rim hangs 2.1 m below and the pole ends 3 m below. With cables at the masts' pulleys (8.7 m) the rim is 6.6 m up, not the 7 m cable height in Arena: pick one.
- The dust devil is a funnel (narrow waist, wider hollow top) with three ribbons; its dust skirt is 1.6 m across. The star stands upright, so spin it about Z.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Bazaar_Floor` | Square, 46 x 46 m (past the 44 m walls), 1 m thick, big flagstones with shallow bevels. Origin at the centre of the top | `Stone` (`MI_Kit_BazaarStone`), `Grout` (`MI_Kit_Grout`) | One flat box |
| `SM_Bazaar_Shade` | Flat 48-gon, radius 4.5 m, 2 cm thick, one-sided top. Origin at the centre | `Shade`, `Ring`, `Rim` and `Eye` share `MI_SP_CanopyShadow` in play | None |
| `SM_Bazaar_Parasol` | Canopy 9 m across, eight panels with a scalloped edge, 1.2 m deep, a short pole up to a trolley wheel. Origin at the trolley (hangs below) | `CanvasA` (`MI_Kit_BazaarCanvas`), `CanvasB` (`MI_Kit_Cream`), `Wood` (`MI_Kit_DockWood`) | None |
| `SM_Bazaar_Mast` | Pole 9 m, 0.3 m across, pulley wheel on top. Origin at the foot | `Wood` (`MI_Kit_DockWoodDark`), `Iron` (`MI_Kit_Iron`) | None (the planter blocks) |
| `SM_Bazaar_Planter` | Round stone tub, 2 m across, 0.6 m high, with a small palm. Origin at the foot | `Stone` (`MI_Kit_Clay`), `Leaf` (`MI_Kit_PalmLeaf`), `Trunk` (`MI_Kit_PalmTrunk`) | One 12-sided hull on the tub only |
| `SM_Bazaar_Cable` | Unit cable, 1 m along X, 4 cm thick. Origin at one end; scaled on X between masts | `Rope` (`MI_Kit_Rope`) | None |
| `SM_Bazaar_Devil` | Twisted cone of sand, 1.6 m across at the base, 5 m tall, three loose bands. Origin at the foot | `Dust` (`MI_Kit_BazaarDust`) | None |
| `SM_Bazaar_Star` | Five-point star prism, 0.4 m across, 0.08 m thick. Origin at the centre. No longer shown | `Gold` (`MI_Kit_Gold`) | None |
| `SM_Bazaar_Crown` | Hollow 10-sided band with points, 0.3 m across, 0.17 m tall. Origin at the foot | `Gold` (`MI_Kit_Gold`) | None |
| `SM_Bazaar_Dizzy` | Three small four-point stars on a 0.32 m circle. Origin at the centre | `Cream` (`MI_Kit_Cream`) | None |
| `SM_Bazaar_Stall` | Market stall, 4 x 3 m, 3.5 m tall, striped awning, crates of fruit and pots. Origin at the front foot | `CanvasA`, `CanvasB`, `Wood`, `Pot` (`MI_Kit_ClayMid`) | None (outside the walls) |
| `SM_Bazaar_Arcade` | Arched wall section, 4 m long, 6 m high, pale plaster with a dark arch. Origin at the foot, centre | `Plaster` (`MI_Kit_BazaarStone`), `Shadow` (`MI_Kit_ClayDark`) | None (the invisible walls block) |
| `SM_Bazaar_Rug` | Flat rug, 3 x 2 m, fringed, 1 cm thick. Origin at the centre | `Rug` (`MI_Kit_BazaarRug`), `Trim` (`MI_Kit_Gold`) | None. Lay it on the stalls' counters and arcade floors, never on the playing floor |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_BazaarStone` | Pale sun-baked cream (0.86, 0.74, 0.56) | `Variation` 0.12, `VariationScale` 250 |
| `MI_Kit_BazaarShade` | Cool deep blue (0.12, 0.16, 0.38) | Roughness 1 |
| `MI_Kit_BazaarShadeRing` | Pale blue (0.4, 0.55, 0.9) | Emissive 0.3 so it reads in the shade |
| `MI_Kit_BazaarCanvas` | Saffron (1.0, 0.55, 0.08) | |
| `MI_Kit_BazaarDust` | Ochre (0.7, 0.45, 0.2) | `Variation` 0.25 |
| `MI_Kit_BazaarRug` | Indigo (0.15, 0.12, 0.5) | |

Check the shadow in the playable square from both the intro and follow cameras. The paving joints should remain visible, including in the dark centre and under the gold tint.

**Map** (`Tools/shade_parade_build.py`, safe to rerun):

- the floor, four `BP_SP_Parasol` actors with their loops set to the sizes in Arena, eight masts in planters, cables between masts along each loop;
- invisible walls (four boxes, Pawn only, 600 high), 12 spawn markers;
- stalls and arcades in a ring outside the walls, with gaps where the intro sweep needs sky;
- a white-hot noon sky, a sun almost overhead, a little warm haze.

Add a `Gallery/Bazaar` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Bazaar_Devil` | New, about 3 s | A rising whistle while the telegraph ring shrinks, then a sandy roar. The whistle is the warning; it must be heard |
| `S_Bazaar_Fold` | New | A canvas snap and a wooden clack as a parasol folds |
| `S_Bazaar_Shade` | New | A soft cool chime when you become first under a shadow (local only) |
| `S_Bazaar_Crowd` | New, 20 s loop | Ambient market murmur and distant bells |
| `S_Music_Bazaar`, `S_Music_BazaarIntense` | New, 38 s loops | Music; intense from 55 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_bazaar_audio.py`, modelled on `make_zombie_audio.py`.

The existing `S_Bazaar_Devil` is a three-second one-shot. Its two-second whistle starts 0.5 s into the warning, followed by a one-second sandy roar. The existing `S_Storm_Wind` loop follows the moving twister using `SA_Ball` attenuation and fades with the funnel. No new recordings. Listening remains outstanding.

## Fun test

**What has to be true** (stage 1):

1. Holding the middle of a moving shadow is work, and getting rammed out of it is funny, not frustrating.
2. Players switch shadows when one gets crowded, so the field spreads out.
3. The devils move the leader without being random.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Longest unbroken spell at rank 1 under one shadow | Under 8 s | Over 15 s: raise `ShadeSpeed` or lower `DevilEvery` |
| Share of pay ticks a trying player is paid anything | 40 to 75% | Under 25%: shadows too small or too fast. Over 90%: no fight |
| Shadow switches per player per minute | 2 or more | Under 1: everyone clumps under one |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL at a spawn: last or near it; shadows pass over occasionally.
- Sit at the busiest loop crossing for the whole round: must lose to a ball that follows shadows.
- Hide in a corner: 0 (no loop reaches it).
- Hold boost the whole round: must not win; it overshoots every shadow.

**Kill criteria:** after two rounds of tuning (`ShadeSpeed` 300 to 520, `RankPay` first 4 to 8), either the round is a blob of balls under one shadow with nobody switching, or the leader at 75% wins over 75% of rounds. Then rework (shadows that split and merge, or one big shadow that shrinks) or drop the game.

**Script scenario:** `Tools/mp_test/shade_parade.py`, with 3 windows.

1. Each pay tick, move the host's ball to a shadow's centre and a client 200 to the side of it (moving them with the shadow).
2. Check:
   - the shadow's centre is within 5 of the same place on both machines at the same server time;
   - the host is paid 6 and the client 3 on every machine.
3. Swap them: the client in the middle, the host 40 off it. At 150 ms with the lag allowance on, the client is ranked first.
4. Wait for a devil on that shadow: both balls thrown, on both machines.
5. Repeat 3 and 4 at 150 ms of lag and count `Server: Error for` lines during the throw and a host ram (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Shade Parade to the board with Tools/board.py (status Ready to build, priority
High, pitch "Chase the shade"). In its body link docs/minigames/shade-parade.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Shade Parade grey-box from docs/minigames/shade-parade.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("ShadeParade", "SHADE PARADE", modules ["Score", "Timer"]).
- Build the arena from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section
  (a flat square, eight planters with masts, four BP_SP_Parasol loops with flat dark discs as shadows),
  with invisible walls and 12 spawn markers, from a rerunnable Tools/shade_parade_build.py.
- Write every rule with the Tune variables as game mode defaults, plus BP_SP_GS, BP_SP_Parasol, BP_SP_Devil
  and BP_SP_PC (placeholders). Pose parasols from the server clock; replicate nothing per frame.
- Add mode Distance (with rank pay and the lag allowance) to BP_MGModule_ZonePay if it isn't there, as the
  spec's Blueprints section describes. If the fun log, zone pay helper, telegraph kit or head-count scaling
  don't exist yet, build them as the playbook describes.
- Use only the shared HUD plus a plain text "+6 / +3 / +1 / IN THE SUN" for now.
- Fill DA_MG_ShadeParade and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting
a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Shade Parade (docs/minigames/shade-parade.md, Networking and Fun test sections). Write
Tools/mp_test/shade_parade.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check that shadows sit in the same place on every machine, that the lag allowance ranks a centred client
first at 150 ms, and that devil throws and rams cause no corrections. Fix what fails, then record results
and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Shade Parade HUD from the UI section of docs/minigames/shade-parade.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the shade
chip, the fold badges and the shadow disc's rings and leader star, shown over a screenshot of the grey-box
at 8 balls, and stop for me to pick. After I pick: build WBP_SP_HUD from WBP_Pill, WBP_Badge and
WBP_PromptLine (no new texture per colour), use the shared per-player pop (build it if it doesn't exist),
the leader star and the numbers over balls. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Shade Parade art from the Art section of docs/minigames/shade-parade.md, following
docs/art-kit.md. Write Tools/blender/assets/bazaar.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, UCX collision as listed; the shade disc and rug one-sided), build it with build_kit.py,
import with a new Tools/shade_parade_import.py (Nanite off, materials from manifest.json, create the listed
MI_Kit_Bazaar instances after checking the names are free), and add a Gallery/Bazaar group to KitGallery.
Show me captures of each piece in the lit gallery, and the shadow disc on the floor from the intro camera
height, before placing them. After I approve, switch Tools/shade_parade_build.py from grey-box to the real
pieces, set the sky and lighting, and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Shade Parade sounds from the Sound section of docs/minigames/shade-parade.md with a new
Tools/audio/make_bazaar_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the devil whistle with the telegraph ring and the roar when it spins, the fold snap, the local
shade chime, the crowd ambience, and the intense music from 55 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Shade Parade has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame` and enabled in the definition folder
- [x] Playable with distance pay and a lag allowance
- [ ] Fun gate passed (numbers recorded below)
- [x] Standalone scripted results agree. Dev and free-play catalogue tests reach play.
- [x] Forced showdown awards and forced board return checked separately.
- [ ] Complete free-play and showdown sessions and a full board game with human players
- [ ] Network test with clients at 150 ms, shadows agree, no corrections from devils or rams
- [x] HUD, leader star and pops built in the approved sticker style
- [x] Art checked by script and screenshot in the gallery and map
- [ ] Richard has chosen a Shade Parade mockup and approved the art.
- [ ] First-time players can read the rules, targets and scores without explanation.
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- The first build uses overhead cables and continuous disc motion. Add an arrow only if hand tests show that players lose the direction.
- Is "nearest to the centre" too fiddly to read at 12? A fallback is "the ball inside the bullseye longest", which shows on the ball.
- Sun pays zero. There is no heat penalty. Distance pay sits alongside Lightning Rod's original height function.
- The integrated build went through art and HUD before the grey-box fun gate passed. Human approval, play and tuning remain open.
- True ties retain competition ranks. Board conversion still inserts equal places in player-array order. A proposed server draw for each tied group would happen once in `BP_BallMania_GI.RecordBoardOrder` before travel, with the result persisted for `BP_Board_GM.ResumeOrder`.

## Playtest notes

### 20–21 December 2026 — first build, before review

- `Tools/shade_parade_build.py` builds a 44 m square inside a 46 m floor at Z 2000. It checks the open map, PIE, dirty level and dependencies before replacing only actors with `SP_Generated_v1`. The one-time template cleanup is separate. A disk reload verified 12 starts at +92, four Pawn-only walls, 69 complex solids and 270 non-blocking scenery actors. Floor, planters, private mast and palm copies and stone curbs use their triangles. The invisible perimeter is deliberate. Cables, overhead canopies, ground paint, warnings, stars, spinning dust and scenery outside the boundary have no gameplay collision.
- The level keeps all four sides, eight planters, 9 m canopies and 6.6 m rims. The concept's open front and canopy shadows would misrepresent play. Two stalls per side, capped arcades, palms, dunes and mesas surround the court. `bazaar_trim` adds curved corners, piers and curbs. The kit's existing saffron canopies remain the same colour.
- The game state evaluates straight spans and 6 m quarter circles by arc length. Its epoch starts during the intro for continuous motion through GO. Every machine poses the placed parasols independently. Blue fill, lines and eye use separate sections of the same 48-sided mesh so two overlapping targets keep their rings. The rule uses the actual polygon edges, including the eye, with no dependency on shadow quality. The nearest player is decided by centre distance. A 250 ms cap limits the half-ping rewind. The payoff module runs on demand and this game owns the timer and eligibility.
- `OnPlayersKnown` locks the layout for that round. A new ball takes a marker far from current bodies. A new arrival during play can score immediately from zero. Departures leave the same loops open. No AI is added. The game uses a child of the shared ball for replicated feedback and ranks. Simultaneous awards sum into one amount. Throws have their own timestamp. A placed devil uses the shared telegraph ring directly, spins up and scales away. There is no reusable telegraph actor. The warning sound starts two seconds before impact. No closing shout if there is nothing to fold.
- The initial 2-player 150 ms run used forced start, teleports and direct pay calls to test sun, +6/+3, the centred client versus a host 40 cm off, and the gold cutoff. The 40 cm case bypasses physical separation. The timer ran to zero and both machines agreed on 108–39. Two balls were placed at the first warning and thrown, then lined up for a mapped host boost. The log contained 18 correction messages and 74 ignored checks. Test teardown tried to read the editor world during play and failed after the results capture. The session was stopped separately.
- The case runner is `Tools/mp_test/shade_parade.py`. The menu checks used two worlds at zero added lag. Dev-menu keyboard navigation plus the Run handler and free play's shelf PickGame handler both reached play. Showdown and board used a forced single-entry pool, one forced 6–3 award and FinishMinigame. Showdown paid 10 and 7. With opening rolls and the board turn accelerated, both worlds returned to round 2 with order 5 then 0. High and Dry's existing forced two-player regression passed all four waves and sweeps, doubled post and tower, and both results screens.
- At 150 ms, 6, 9 and 12 balls in four PIE windows with extra local controllers went from two, three and four targets down to one, two and two. Forced starts and a clock jump to 19 seconds remaining. All worlds matched totals, competition ranks and result text. The larger cases have stationary players. The 12-seat split captures exposed clipped scores and oversized overlays. The controller now uses the owning player's screen and resizes shared components on that instance. An initial run also caught a removed local controller's dev overlay still ticking. EndPlay now removes it. The scripted check asserts a single personal marker and all rows per seat.
- Three windows, forced 3 → 4 → 3 during countdown and again during play. One loop stayed active. The play joiner was live at zero and the scoreboard updated after both changes. With packet lag then set to 150 ms, forced snapshots proved sun, 6/3/1, two different centred clients against runners 40 cm off, and the final 6/0/0. All three saw the result 18/16/8. A 62.68 cm simultaneous paint gap reflects clock lag. At a common timestamp the independent reference and each machine's paint agreed to the reported 0.001 cm precision. Positions on different clocks are not identical.
- The two-player contact rerun got 16 correction lines after the throw and 17 after the ram. Each window also skipped 37 checks. Mean/peak client versus server gaps were 32/214 and 27/102 cm. This failed the zero-correction requirement. The local ball subclass starts both ignore-checks and accept-owner-position on a remote launch, with the shared 0.7 s limit and a 0.35 s lockout against renewals. Server movement checking resumes on expiry. The game has no independent validation during that window.
### Mirrored steering and the network gate

Each pair exchanged both ball index and opposite starting marker. The script forced the countdown seats and start, then supplied identical local movement input toward the moving target with the same 0.34 s lead. No pay calls, clock skips, boosts or position changes by the script after GO. Each full round reached matching results, with the remote owner winning all four. These are two paired observations per lag setting. Index and start changed together. The experiment cannot separate their effects or predict human play.

| Added lag | Host index and start angle | Host / client points | Server corrections / ignored | Owner gap mean / peak / peak while ignored (cm) | Longest first (s) | Paid ticks host / client | Lead changes |
|---|---|---|---|---|---|---|---|
| 0 | 0 at 15° | 435 / 702 | 0 / 1256 | 10 / 49 / 49 | 14.5 | 87% / 89% | 1 |
| 0 | 1 at 195° | 456 / 699 | 0 / 1170 | 10 / 58 / 29 | 8.5 | 82% / 96% | 0 |
| 150 ms | 0 at 15° | 414 / 738 | 102 / 213 | 85 / 220 / 176 | 11 | 84% / 94% | 1 |
| 150 ms | 1 at 195° | 396 / 759 | 142 / 287 | 83 / 214 / 167 | 11 | 81% / 97% | 0 |

These runs show a client advantage in this chase. The movement gaps include transit time. At 150 ms the target could appear 76.53 cm apart on simultaneous samples even though it matched the same-clock geometry. The leader at 75% won every run. One active shade makes switching impossible. Lead changes and paid shares missed the fun targets. The network and fun gates remain open.

The separate 150 ms drive case had ten seconds of owner input, zero corrections and zero ignored checks with mean/peak separation 75/129 cm. The forced devil position then produced 18 corrections and 37 skipped checks with 32/214 cm separation. The forced ram lineup produced 0 and 35 with 22/97 cm separation. Results agreed at 120–21 after a forced timer skip and gold pay. The correction assertion failed.
### Final checks

The final controller defers parent setup by one tick for a local controller with no attached player. The pawn stops and freezes immediately on staging. Repeating both roster changes and the 12-seat test yielded zero PIE and Blueprint runtime errors. All four countdown seats were on the 19 m ring, Z 2027. The final 12-ball run ended with A/C and a top score of 42. These synthetic windows still exceeded the GPU budget at 768 × 432. The last HUD change shifts the chip away from the score card on narrow screens. The shared score-delta animation is hidden locally to avoid a duplicate pop.

The final full 70 s run at 150 ms used forced start, temporary score fixtures, owner steering, forced devil placement and ram alignment, and a final forced gold payment. All checks except the correction gate passed. Both worlds finished at 159–36, with no PIE or Blueprint runtime errors. Paint error normalised to the same clock was 0.000 cm and raw paint separation peaked at 74.14 cm. During the ten-second chase there were no corrections or ignored checks and the mean/peak owner gap was 79/143 cm. During the devil window there were 18 corrections and 38 ignored checks, with a gap of 35/180 cm. During the ram there were 17 corrections and 37 ignored checks, with a gap of 29/98 cm. The script still asserts zero corrections.

Blueprint compiles returned no diagnostics. No restart, packaged build, physical split-screen session, real large group, human play or listening test. Hand tuning, the five-round fun gate and the lazy-player cases remain outstanding.

### 21 December 2026 — review revision, tested by script only

**The fairness gate failed at all three latencies.** In `Tools/mp_test/shade_parade.py` the `mirror` cases 0–7 rotate machine, assigned index, initial seat and input order. The script releases the dev hold, starts the match, assigns the two seats before GO and uses movement input through all 140 payments. Each driver observes its own drawn clock and leads by 0.34 seconds. The fixed-path control uses a shared 805 cm circle with a 12.8 second period. Lag is one-way.

| Lag | Host/client mean | Host/client wins | Client normal wins when both inside | Client gold wins when both inside | Server corrections / ignored checks | Fixed-path host/client scores |
|---|---|---|---|---|---|---|
| 0 ms | 475.125 / 672.75 | 0 / 8 | 655/909 | 39/57 | 4 / 0 | 540/588, 564/561 |
| 50 ms | 376.5 / 778.125 | 0 / 8 | 850/919 | 152/152 | 142 / 0 | 672/474, 690/468 |
| 150 ms | 430.125 / 717.375 | 0 / 8 | 693/916 | 152/152 | 191 / 0 | 489/660, 639/507 |

The two-sided exact binomial p was 0.0078125 at each lag, below 0.05. The larger mean also exceeded 1.25 times the smaller at each lag. One whole round was one trial. All 24 late leaders won. The common path reduced or reversed the client advantage in these six diagnostic rounds. That does not isolate the cause. Gold eligibility comes from the stored coordinates and the 48-sided eye because only first gets a paid rank. No driver or rule tuning followed this test.

- **Referee.** The GM samples a live roster at 20 Hz, stores 16 positions per ball and interpolates once at the earliest latest supported time. Every ball and centre uses that instant. Age for a remote move is estimated as half measured RTT capped at 250 ms. History is invalidated on rejection. No extrapolation, maximum 200 ms bracket and 320 ms stale cutoff. The `LogNetPlayerMovement` accepted timestamps are diagnostic. At 0/50/150 ms the median accepted move age at pay was 20/80/180 ms and median absolute estimation error was 10.96/10.27/9.73 ms. Simultaneous owner gaps peaked at 76.9/182.3/197.2 cm. A forced moving-history check at 284 ms RTT and 59.57 cm of target travel changed the winner from host to remote when compensation was restored.
- **Movement.** The child suppresses the inherited launch trust grant. Checks stay enabled. Server travel credit accrues at 700 cm/s, with 28 cm plus 180 ms of burst capacity and a 75 cm/s speed tolerance. A launch permits its observed speed up to 2,100 cm/s for 0.85 seconds. Rejected movement rolls back to the last accepted point. The server queues up to three remote impulses. An owner acknowledgement can release only the server's matching pending impulse, with a 380 ms timeout cap. The revised forced 150 ms round ended 165–36 for the remote with zero corrections or ignored checks across chase, devil and ram. The separate self-boost runs failed on six and eight sub-centimetre startup corrections. Sustained collisions remain a problem.
- **Round and geometry.** The layout locks at countdown. Additions during countdown or play get a free marker and zero points. A results arrival stays frozen. Fold selection uses the same validated population at warning and commits two seconds later. Starts use 18°, 45° and 72° per quadrant. The epoch is GO plus 0.25 seconds. Two zero-lag diagnostic setups saw 6–7 cm disagreement at the GO clock reset. Cables sit 8.7, 12.4, 16.1 and 19.8 m above the floor, each rim 2.1 m lower. This separates near-coincident paths. Overhead pairs on both machines at three times on all four paths put the painted centre within 1 cm of the canopy axis. Canopies cast no engine shadows. The builder preflights dependencies and level ownership, stages replacement, validates generated identities and saves its own world package. A rebuild and reload verified four limits, 69 complex solids and 282 nonblocking scenery meshes. Warm sandstone and three fill lights keep the arcade readable.
- **Feedback.** The controller stacks reliable personal notices, refreshes pill colours and restores the main music only on leaving the intense state. Each local HUD projects other players' first-place numbers. Entering, staying, losing first and taking it back are tracked per loop. A two-zone award can total nine with a six-point first-place notice. Two short columns show three-digit totals and competition placements in split screen.
- **Module contract.** The game supplies cadence, geometry, eligibility and shuffled order. `BP_MGModule_ZonePay.RankDistances` consumes `DistancesMM` with negative values outside and returns `Ranks` and `Amounts`. Empty `RankPay` uses the first matching `DistBands` entry (X cm, Y points). No generic Mode or CanBePaid interface. Height boundary checks, Lightning Rod and High and Dry regressions passed.
- **Passive controls.** With six steering controllers, a stationary spawn scored 7, a forced crossing start 54, a forced corner 0 and held boost 21. All four finished seventh. The crossing player was displaced 11.6 m, so continuous occupation remains untested. The corner player stayed still and the server confirmed repeated boosts.
- **Limits.** Full stationary rounds at 2–12 seats passed at 150 ms with up to four windows and extra local seats. The large run still triggered a GPU budget warning. Local roster churn, forced ties and menu shortcuts do not establish remote late join, full travel or split-screen usability on hardware. No human play, listening, packaged test or approval. The network and fun gates remain open.

### 21 December 2026 — final scripted clock and contact checks

**The host draw offset is fixed. The scripted fairness gate still fails.** The two-window PIE schedule used exactly the previous eight assignments per lag for each chase. The ordinary drivers used their own drawn clocks. The equal-delay drivers used the older of the two observations and checked that both received the same aim coordinates. The fixed-path control used two mirrored starts and a common circle independent of the target. The 0.34 s prediction is a driver setting. The harness expects 140 payments from the current 70 s round and 0.5 s cadence. Neither number constrains how a human steers.

All pairs below are **host / remote**. Lag is added in each direction. Victims are the two roles counted by the server's `OnBump` event. Contacts with no classified victim are listed separately.

| Driver | Lag ms | Wins | Mean points | Bump victims | Unclassified | Correction lines |
|---|---:|---|---|---|---:|---:|
| Ordinary | 0 | 0 / 8 | 462.375 / 682.875 | 408 / 42 | 14 | 5 |
| Ordinary | 50 | 0 / 8 | 457.5 / 697.125 | 57 / 47 | 5 | 235 |
| Ordinary | 150 | 0 / 8 | 423 / 726 | 10 / 4 | 0 | 191 |
| Equal delay | 0 | 2 / 6 | 506.625 / 640.125 | 333 / 116 | 22 | 4 |
| Equal delay | 50 | 0 / 8 | 467.25 / 688.5 | 77 / 32 | 8 | 186 |
| Equal delay | 150 | 0 / 8 | 456.375 / 692.625 | 25 / 4 | 0 | 364 |
| Fixed circle | 0 | 2 / 0 | 589.5 / 555 | 75 / 33 | 10 | 2 |
| Fixed circle | 50 | 2 / 0 | 727.5 / 429 | 9 / 6 | 3 | 27 |
| Fixed circle | 150 | 1 / 1 | 579 / 565.5 | 29 / 1 | 0 | 257 |

Each ordinary lag failed the original 1.25 mean ratio limit and two-sided win test (p = 0.0078125). The client lead at 150 ms fell from 71.6% to 51.8% with equal observations. This is a smaller reduction than Stampede's host lead of 88.7% to 27.6%. The client still swept both lagged chase controls. At 50 ms, during equal delay, the client saw the two pawn centres within their summed capsule radii plus 2 cm on 49.0% of sampled frames. The host saw that on 1.1%. These are proximity observations. The server classified the host as victim on 57 of 104 ordinary bumps at 50 ms and 10 of 14 at 150 ms. The measurements do not establish contact as the cause. There were zero ignored-check lines across all 54 runs. Both worlds agreed on final scores and ranks.

Across the 3,360 ordinary payments, the host's draw time equalled the judgment time every time. Previously the median lead was 29.4 cm at 50 ms and 71.6 cm at 150 ms. Median absolute remote draw errors were 4.51, 4.16 and 3.91 cm at 0, 50 and 150 ms. The largest was 23.02 cm. The live owner ball appeared on a different side of the paying polygon from the judged ball in 10 host and 17 client observations out of 3,360 each. That comparison measures eligibility, independent of rank. A player can be inside and still miss a gold payment. Literal screen agreement at every edge remains unproven.

Two- and ten-seat overhead captures at three times confirmed canopy and disc XY within 1 cm on each machine with engine canopy shadows off. These early forced-start tests still saw simultaneous paint separation across worlds peak at 37.81 and 97.40 cm respectively. Local alignment cannot guarantee clock agreement across machines. Forced two- and three-player negatives flipped winners with 62.4 and 71.58 cm of travel. The forced two-player round ended 36 / 147 with zero correction and ignored-check lines in the chase, devil and ram windows.

**Hand test for Richard.** Use two machines on a real connection. Take turns hosting, swap starts and play several normal rounds without a scripted lead. First follow the rim and cross the gold eye without contact. Then race side by side and boost across one another. Have each player independently mark the moments they felt cheated, what they saw under their ball, who seemed to hit whom and who received the points. Compare both views after swapping hosts. The scripts show a repeatable advantage for this chase strategy. They cannot establish who feels disadvantaged in human play. No more scripted tuning is planned for this pass.

### 21 December 2026 — canopy shadow, tested by script only

The before and after views in `Saved/sp/shadow/comparison.html` use forced ball placements and frozen poses. The green line traces the judged 48-gon. The raw and marked host views were byte-identical to their respective client views at that timestamp. Disabling dynamic shadows on the client left the playable shadow visible. The final crowd used three four-seat PIE windows after four windows exceeded the video memory budget.

At 150 ms one-way lag, the two- and ten-seat overhead runs sampled three times per active loop. Canopy and mesh centres matched within 1 cm on each machine. The ball overlay centre matched the local mesh within 0.1 cm. Simultaneous raw shadow positions on different machines still differed by up to 41.92 and 90.46 cm respectively during these early samples. The material change leaves the clock and scoring rules alone.

The short two-player run ended 60–45 on both machines. The three-player roster run ended 18–16–8 on all three. Forced payment tests confirmed zero in sun, normal 6/3/1 and gold 6/0/0. Both runs advanced the closing clock and used staged positions. Neither logged a movement correction, an ignored check or a Blueprint runtime error. See `Saved/sp/runs/20261221-073323-c60bc8a0` and `Saved/sp/runs/20261221-073526-73d6388f`. Other hardware, all quality presets and hand play remain unverified.

### 21 December 2026 — drifting dust devils, tested by script only

`Tools/mp_test/shade_parade.py` mode `devil` forces two marked starts per run. It places a stationary ball in the path of shade on D and uses continuous owner input for a second ball escaping along a clear lane. It swaps starts, host index and roles across cases. The actual server planner, common clock, hit test, launch and expiry run during both fixtures. All five campers took exactly one hit in shade. Both machines identified the same victim. All five runners reached 650 cm/s without boost and escaped. The attached wind component followed the funnel and stopped at expiry. Nobody listened to the mix.

| One-way lag | Paths | Samples | Host peak | Client median | Client peak |
|---|---:|---:|---:|---:|---:|
| 0 ms | 2 | 230 | <0.01 cm | 2.46 cm | 2.94 cm |
| 50 ms | 2 | 229 | <0.01 cm | 2.09 cm | 3.24 cm |
| 150 ms | 6 | 667 | <0.01 cm | 1.31 cm | 9.38 cm |

These are simultaneous distances from the rendered funnel to the server's last new judgment sample. The checks require less than 1 cm host error, less than 40 cm remote error and less than 1 cm when evaluating the path at each local draw clock. Local-clock error stayed below 0.01 cm. The client saw the staged camper 154.38–159.01 cm from the funnel centre at judgment, within the 160 cm ring. Fast crossings, real networks and human perception remain untested. During the final short 150 ms regression, raw pawn disagreement peaked at 168 cm during the launch. The test forces payment, devil and ram placements and a clock advance. Both machines finished 54–45 with the expected payouts, zero corrections, zero ignored checks and no Blueprint runtime errors.

`windties` forced 512 equal-distance picks in each assignment. The host drew 241 with index 0 and 249 with index 1. The next pick always switched. These samples show no large preference and cannot establish perfect fairness. A forced corner route exposed an 18 cm overshoot of the 2,000 cm centre limit. After correcting the adjacent-edge turn, all 40 forced routes stayed inside that limit, cleared the masts by at least 275 cm and maintained the expected travel per step through wind-down.

An earlier warning check compared both views to host time across the spawn frame. It now checks each view's own pose clock. During an attempted 50 ms run the board session opened Lobby in the same frame as the PIE request. The timeout cleanup ended that board session. The harness now checks the origin package and remembers only matching game instances. The editor world getter is unavailable during PIE, so the check uses PIE package paths. The interrupted runs are excluded above.

Use `python Saved/sp/devil/report.py 20261221-074951-726ff886 20261221-075933-6309460e` for the motion summary. The tie and obstacle checks are in `Saved/sp/runs/20261221-074656-c988ff87`. The 150 ms client stills are in `Saved/sp/devil/20261221-075933-6309460e/150-0/`.

### 21 December 2026 — hand-playtest fixes: dizzy, crown, harder devils (tested by script only)

Richard felt nothing when a dust devil hit, and read the spinning star as a pickup. Found in the graph: a thrown ball floated over the shadow and **kept being paid 6/3/1 the whole time**; the devil was slow (215 cm/s), small (160 cm) and aimed at whoever was nearest.

**Changed:**

- `BP_MG_ShadeParade_GM`: new Tune `DizzySeconds` 2.5. `DevilRadius` 160 → 230, `DevilSpeed` 215 → 300, `DevilUp` 900 → 550, `DevilOut` 500 → 1000. `Toss` sets `DizzyUntil`. `OneShade` counts a ball as outside while `now − ThrownAt < DizzySeconds`. `PickDrift` adds 10,000,000 to the gap of any ball not ranked 1, so a crowned ball always wins (nearer crown first) and a crowned previous target may be picked again.
- `BP_SP_Ball`: `Crown`, `CrownRing` and `Dizzy` components, `DizzyUntil` (replicated), `CrownLook` replacing the star spin, pops "DIZZY! NO POINTS" and "+6 CROWN!". `ShadeRank` is now instance-editable so the test can force ranks.
- Blender: `build_crown` and `build_dizzy` in `Tools/blender/assets/bazaar.py`.
- `DA_MG_ShadeParade.HowToPlay` as above. Replaced on 22 December 2026 (see Rules text above). **Not done then:** the three briefing rule lines ("Shade pays: crown 6, then 3, 1", "Dust devils throw you out: 2.5 s no points", "At the end only the gold bullseye pays"). The definition has no rules field and `WBP_Briefing`'s graphs were out of bounds for this pass.

**Measured** (`shade_parade.py` mode `fixes`, new; 2 players, host plus client):

| Check | 0 ms | 150 ms |
|---|---|---|
| Crowned ball picked as first aim, 10 seeded runs, crowned ball farther than the other | 10/10 | 10/10 |
| No crown: nearest ball first, then the other | 10/10 | 10/10 |
| Two crowns: nearer crown / rank 2 only: nearest ball | 10/10, 10/10 | 10/10, 10/10 |
| Throw reach, take-off to first touchdown (host ball; client ball), host and client views | 664–665; 667–672 cm | 668; 666–671 cm |
| Pays after a throw, ball forced back over the moving centre | 0 ×5 (to 2.18 s), 6 at 2.68 s | 0 ×5 (to 2.07 s), 6 at 2.57 s |
| Crown on the leader on both machines; ring shown, star hidden; crown 49.5 cm over the ball centre (on the hat); no crown on the ball in the sun | yes | yes |
| Crown moves to the client when it drives (real input) to the centre | yes | yes |
| Dizzy stars shown on both machines during the window, hidden after | yes | yes |

Mode `devil` (existing fixture; correction logging is now switched on inside it, which it was not before, so earlier "0 corrections" from this mode meant nothing). Stationary camper thrown, runner at 650 cm/s escapes, both machines agree on the victim:

| One-way lag | Held-check lines after the throw | Corrections after the throw | Camp client median / peak | Hit distance from camp spot |
|---|---:|---:|---|---:|
| 0 ms | 2 | 0 | 3.9 / 4.5 cm | 220 cm |
| 50 ms | 8 | 0 | 5.3 / 6.0 cm | 231 cm |
| 150 ms | 11 | 0 | 8.9 / 11.6 cm | 230 cm |

Baseline (`Saved/sp/runs/collision2-devil`, 150 ms): 14 held lines and 2 corrections of about 21 cm. The other corrections in each log are the fixture's own teleports (0.15 cm settling, 1,260 cm and 2,860 cm jumps), the same artefacts the collision report saw. The mode still fails its own "no ignored checks" assertion, as the baseline did. Mode `round` at 150 ms: full round, 0 Blueprint runtime errors, 0 corrections, results 135–93; it also fails only on 65 held-check lines, about 22 after each remote launch (two devil throws and one ram). Earlier passing round runs (05:37) predate the shared launch hand-off.

**Learned:**

- **A launch that doesn't cost score has no felt effect.** The throw only matters once it stops pay; 2.5 s is five payments (up to 30 points for the crown).
- **A floating, spinning marker reads as a pickup.** A marker that sits on the ball like a hat reads as status. The floor ring helps it read from far away.
- Hunting the leader gives the devil a purpose and is self-balancing: the more you hold the middle, the more often you're thrown.
- Test note: the ball's anti-teleport bucket (`Track`) rejects a large forced jump and snaps back; call `ResetTrail` (it doesn't clear `ThrownAt`) after any forced teleport.

**Not tested:** human feel, 3 to 12 players, free play/showdown/board travel after this change, the "+6 CROWN!" pop by capture (only the "DIZZY! NO POINTS" pop was captured), the briefing text fit. The dizzy stars are small and faint in captures. Captures: `Saved/MinigamePass/ShadeParade/`; runs `Saved/sp/runs/pass21-*`.

### 21 December 2026 — follow-up: briefing lines, dizzy stars, crown pop (tested by script only)

- `DA_MG_ShadeParade.HowToPlay`: three single-line rules (reworded again on 22 December 2026, see Rules text above). Captured at 1920x1080 in a client window (`Tools/mp_test/briefing_shot.py`): the first draft ("A crown marks each shadow's leader: worth +6." / "Dust devils throw you. No points while dizzy.") wrapped to five lines and pushed the Boost row off the card; the final text is three lines with the whole controls block inside the card. In the narrow in-editor viewport (924x887) any rules text wraps more; that was not judged.
- `BP_SP_Ball.Dizzy`: scale, material, height and wobble as above. Before, the stars were two pale specks; after, three yellow stars clearly over the thrown ball (`Saved/Followup/ShadeParade/before_dizzyHost.png`, `after_dizzyHost.png`).
- "+6 CROWN!" pop captured on both owners: host (`after_crownPopHost.png`) and client at 150 ms (`after_crownPopClient.png`). `shade_parade.py` `fixes` mode now shoots both as soon as the owner's `ShadeRank` turns 1, and re-places the ball after the capture (the capture stalls the parking loop; without `ResetTrail` the next sample failed the anti-teleport check and the ball lost the crown).
- `SP_MODE=fixes`, 2 players, 150 ms: passed, 0 runtime errors, 0 PIE errors; pays after a throw 0, 0, 0, 0, 0 within 2.5 s, then 6; dizzy stars on both machines during the window and hidden after.
- **Not done:** the host menu's catalogue description with the new line breaks was not captured; the dizzy stars weren't seen by a person.

### 22 December 2026 — balls burn in the sun (tested by script only)

Richard asked for low-poly cel fire on a ball while it's in the sun. The first version (three flame meshes on the shoulders and two embers) didn't look good. Richard then asked for fire along the edges of the ball, like a burning ring but more subtle. This is the second version; the first is gone.

- **Two parts, one shape:**
  - `M_SP_BallFire` on `FireCard`, one plane per ball on `BP_SP_Ball`. World position offset turns the card to the camera and stands it up in the world, so nothing rolls with the ball. A Custom node draws the licks and six small sparks: two layers of licks (9 and 15 round the ball) that climb the sides, tallest on top, almost nothing underneath.
  - A thin burning rim on the ball itself, in the existing overlay `M_SP_BallShade`. It hugs the silhouette from any angle and joins the card's flames to the ball.
- Three flat bands: deep orange-red, orange, yellow. The middle of the ball keeps the player's colour and pattern.
- **Build:** `Tools/shade_parade_fire.py` (`build()`: card and its material) and `Tools/shade_parade_shadow.py` (`make_shadow(ball=True)`: the rim). Both need the `ShadeParade` map open and Play In Editor stopped.
- **Driving it:** `FireLook` runs from `ReceiveTick` on every machine and writes `FireAmt` to custom primitive data 5 on the ball and the card, only when it changes. Data 6 is a random seed from `BeginPlay`, so balls don't flicker together. The card is hidden at 0. `FlameLook`, `EmberLook` and the old components are deleted.
- **When (unchanged):** none of the four footprints in `MPC_SP_Shade` covers the ball (`ShadeTest`), Phase 1 only, never while dizzy. Cosmetic; nothing is replicated. `FireAmt` moves at a constant 4 per second, a 0.25 s fade.

Results (2 players, host and client):

- In the sun 1.0 on every copy; full about 0.26 s after leaving the shade on both machines; 0.0 at the end of a stay in the shade. The fade into shade was measured later the same day: 1.0 to 0.58 in 0.11 s, so also about 0.25 s.
- Dizzy: 0.0 on both and the card hidden; back to 1.0 afterwards.
- Looked at on teal, red, yellow, orange, black, pink and white balls, with party hat and crown, from -4° to -80°. The crown reads in front of the flames. The flames aren't cut by the floor.
- Cost: one card (2 triangles) per ball; 515 pixel instructions for the card, 300 for the ball overlay. Measured with 12 balls in the hat section below.
- No Blueprint runtime errors.

Captures in `Saved/Playtest22/`: `sp_fire2_closeup_sheet.png`, `sp_fire2_closeup_teal/black/hat/crown.png`, `sp_fire2_play_client.png`, `sp_fire2_play_host.png`.

Learned: a test that teleports a ball every frame must call `ResetTrail`. Otherwise the anti-teleport check snaps the ball back every few frames, and it flickers between shade and sun.

**For Richard:**

- On an orange or yellow ball the red outline does most of the work.
- Whether fire should also show while dizzy.
- Nobody has looked at it by hand. Not tested: lag, 3 or more players, showdowns and the board.

### 22 December 2026 — the fire goes round hats too (tested by script only)

The baked distance fields, the per-hat numbers and the counted licks described here were replaced later the same day: see the next section. The driving, the crown and the notes for Richard still hold.

Richard, after seeing the captures: "can it also surround hats if people have them or not". Ball and hat now burn as one shape: up the hat's sides, tallest above its tip. With no hat the ring is unchanged (its own code path).

- **How it finds a hat's edge:** `T_SP_HatFields` is a volume texture with each hat's distance field, 64 x 64 x 40 voxels a hat, about 2 MB for all. Each pixel of the card follows its own view ray past the hat and takes the closest approach as its distance from the hat's outline. That is right from any angle and at any lean, with no numbers tuned per hat. Ball and hat distances are blended, so the corner between them fills in.
- **Licks** are counted along the outline (round the ball, up the hat, round its tip), so they stay the same size on a thin cone and a wide brim. Sparks rise from the hat's tip.
- **The far side of a brim** is behind the card. The card reads scene depth and leaves out anything solid just behind it that is nearer than the ground.
- **The rim** on the surface runs along the hat too (its overlay is the same `MI_SP_BallShade`), a little thinner than on the ball so it doesn't eat thin parts. The ball's own rim stops where the hat covers its edge.
- **Following the hat:** `FireCard` now hangs on `HatPivot`, so it has the hat's transform. Custom primitive data 7 is the hat shown, compared every tick in `FireLook`, so a late, changed or removed hat and a new ball are picked up. The ball rolls, so it is told the hat's axes in 8 to 13 while a hat burns.
- **The leader's crown** stays in front, with no fire of its own. The crown is gold and the hottest band is yellow, so a ring round it would hide its points. Over a hat, the fire wraps the hat and the crown covers the tallest licks.
- **A new or changed hat:** `python Tools/shade_parade_hats.py` (about 3.5 minutes, see [customise](../customise.md)).

Results (host and one client unless noted):

- Every hat in `DA_Looks` and no hat, looked at from -30°, -3° and -78°, and four hats leaning 28° at speed. A hat changed, added and removed while burning, and a respawned ball, all correct on both machines. Dizzy still hides the fire.
- **Cost, 12 burning balls with 12 hats, one PIE view (`csvprofile`, median GPU frame):** at 2207 x 632, 5.7 to 5.9 ms with no fire and 5.9 to 6.0 ms with it. At 200% screen percentage (about 5.6 megapixels, more than 1440p), roughly 16 to 17.5 ms without and 17.2 to 17.6 ms with. So at most about 1 ms, and going round hats costs no more than the plain ring. The spread between repeats is about as large as the cost. The added Blueprint work was not timed on its own.
- No Blueprint runtime errors, apart from two runs whose test script was wrong (see below).

Captures in `Saved/Playtest22/`: `sp_fire3_all_hats.png`, `sp_fire3_low_angle.png`, `sp_fire3_overhead.png`, `sp_fire3_leaning.png`, `sp_fire3_crown.png`, `sp_fire3_crown_play.png`, `sp_fire3_play_client.png`, `sp_fire3_twelve_balls.png`.

Learned:

- `set_editor_property('velocity', ...)` on a live ball's movement component rebuilds the ball each time (thousands of "Ball is not valid" errors). Use `launch_character`.
- One PIE player can own many balls for a load test: `un_possess()`, then `restart_player(pc)`. The old ball keeps its look.

**For Richard:** very thin parts seen edge-on (propeller blades, daisy petals) nearly vanish into the yellow. A gold party-hat bobble also blends in. Not tested: lag, showdowns, the board, or by hand.

### 22 December 2026 — the fire is worked out live, nothing baked (tested by script only)

Richard: "i dont want it 'hard coded' in, i want it to be dynamically generated". The look is the same; `T_SP_HatFields`, `Tools/shade_parade_hats.py` and its table of hat sizes are gone.

- **The outline is read off the screen.** While a ball burns, its hat is also drawn into the custom stencil buffer with a number no other live ball has (`FireId`, set in `BeginPlay`). Every pixel of the card searches that buffer for the nearest point of its own hat, far below it and only a little way above, because flames climb. The ball's own edge is still plain maths. Needs `r.CustomDepth=3` in `DefaultEngine.ini`.
- **The licks grow from moving noise** along whatever edge was found, instead of 9 and 15 counted round the ball. They keep one size on a ball, a brim or a horn, and points and horn tips get their own flames.
- **The rim** on the hat's surface looks a few pixels outwards for the end of the outline. An edge that is only hidden by another ball's hat is not treated as an end.
- **Custom primitive data:** 14 is `FireId`; 15 and 16 are the hat's height and half width from its mesh's own bounds, which only size the card and place the sparks. 11 to 13 are no longer used. 7 only says whether a hat shows.
- **A new or changed hat needs nothing.**

Results (host and one client):

- All 11 hats, no hat, crown over a hat and over none, two balls overlapping, and views from -3°, -30° and -78°.
- Six meshes that were never hats, put on a ball in play: cactus, mug, anchor, palm, trophy, pumpkin. The flames followed each outline.
- Hat changed and removed while burning, dizzy, the 0.25 s fade and a respawned ball: correct on both machines.
- **Cost, 12 burning balls with hats, one PIE view at 2207 x 632 (`csvprofile`, median GPU frame):** 17.6 to 17.8 ms without fire, 18.3 to 18.4 ms with, so about 0.7 ms. The packaged game was running on the same card, so don't compare these totals with the section above. The 200% screen percentage run was unusable for that reason.

Captures in `Saved/Playtest22/`: `sp_live_rest.png`, `sp_live_odd.png`, `sp_live_play.png`.

Learned: the nearest pixel of a flat edge jumps about, since many are all but equally near, and everything built on it turns ragged. Take the middle of the whole arc of nearly-as-near directions instead.

Not tested: lag, showdowns, the board, a packaged build, or by hand. Close up, thin points (cherry, daisy petals) still have slightly rough flame edges.

### 22 December 2026 — the fire reacts to movement (tested by script only)

Richard: "can it react to the movement of the ball?"

- `FireLook` keeps `FireWind`, a wind against the ball's velocity (1 at about rolling speed, at most 1.2), on a light spring (`FireGust`), and passes it to the card in custom primitive data 17 to 19. Each machine works it out from its own copy of the ball; nothing is replicated.
- The shader adds it to the climb of the flames: they stream out behind, longer the faster the ball goes, nearly nothing in front, and the sparks drift with them. Sideways is made 1.7 times stronger, because it reads best.
- Away from the camera the flames keep at least 0.8 of their climb. Players mostly see their own ball roll away, and the honest version shrank to stubs there.
- **To tune:** in `Tools/shade_parade_fire.py`, `wind.x *= 1.7` (lean), the `wind.y` clamp and `stretch`; in `FireLook`, 130 and 13 (spring stiffness and damping).

Results (host and one client): the same wind on both machines within 0.05, rolling at about 630 and boosting at about 970, in four directions, with no hat and with a cowboy hat leaning at speed. After a dead stop the flames swing past upright by about 9% and settle in about 0.5 s. Capture: `Saved/Playtest22/sp_live_move.png`. Not tested: jumps, real bumps, lag, or by hand.
