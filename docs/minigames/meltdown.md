# Meltdown

**Status on 21 December 2026** — Playable and enabled. Tested by script only. The network and human fun gates are open. The design below retains the original targets and build prompts. See [the implementation and tests](#playtest-notes) for what shipped in this build.

## At a glance

| | |
|---|---|
| Pitch | The closer you sit to the hole the faster you score, but the slag is pulling everyone in |
| Tagline | Stay close to the hole |
| Format | Free-for-all, score on a timer, nobody goes out (a sunk ball is back in 3 s) |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | S. First user of the pull as owner input; adds Distance mode to the zone pay helper if Shade Parade hasn't |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/Meltdown` |
| Theme | Volcano foundry: a round crucible floor of cooling slag, a glowing tap hole in the middle, a chimney, gears and smelters round the rim |

## Rules

1. Balls start spread round the rim (12 `BP_MinigameSpawn` markers on a circle of radius 1700).
2. **The pull.** Every ball is dragged toward the tap hole and round it. The drag is added as movement input on the machine that moves the ball (see [Networking](#networking)), so it never pushes a ball faster than it could roll.
   - Strength at distance `d` from the hole's centre: `PullRim` (0.16) at the wall (`d` 2000), rising to `PullLip` (0.60) at the hole's edge (`d` 200), along `(1 - t)^PullExp` where `t` = (`d` - 200) / 1800 and `PullExp` is 1.5 (was 2, replicated on `BP_MD_GS`). It is felt further out than before and still rises near the hole.
   - Direction: inward, plus a sideways swirl of `SwirlRatio` (0.35) times the inward part, clockwise seen from above.
   - The total is capped at `PullMax` (0.75), so a ball pressing straight out always escapes.
3. **The pull rises.** Every `StageSeconds` (15 s) both `PullRim` and `PullLip` rise by `PullStep` (0.05): lip 0.60, 0.65, 0.70, 0.75 (the cap).
4. **The swirl reverses** at `ReverseAt` (30 s).
5. **Rings pay.** Every 1 s the host pays each ball by the horizontal distance of its centre from the hole's centre:
   - the edge of the hole (called the brink in these notes, never to players), `d` under `LipRadius` (420): `PayLip` (5);
   - middle ring, `d` under `MidRadius` (900): `PayMid` (2);
   - rim, the rest: `PayRim` (0). The HUD chip says NO POINTS there.

   A ball that is sinking or sunk is paid nothing.
6. **Sinking.** A ball whose centre drops `SinkDepth` (100) below the floor within `SinkRange` (300) of the hole's centre is sunk:
   - it loses `SinkLoss` (5) points, never below 0;
   - if another ball bumped it within the last `CreditSeconds` (3), that ball scores `SinkBonus` (3);
   - it is fired out of the chimney as a glowing ember and lands on the rim; its new ball appears on the free rim marker furthest from other balls, `SinkSeconds` (3) after it sank.
7. **Bumps.** The shared bounce, `BumpScale` 1.0. An inward bump is the attack: the pull finishes the job.
8. **No late widening.** `WideAt` is 1000, past the round's end, so the brink stays 420 all round (`LipRadiusWide` 600 is kept for a later rework). Changed 21 December 2026 after hand play: the widening and its shout were dropped.
9. **Nobody leaves the crucible** except down the hole. The rim wall is solid and 200 high.

**Changed from the ideas doc:**

- `SinkLoss` is new. Without it a ball that does nothing drifts in from the rim, passes through every ring and scores about 15 points per trip for free. With it, an idle ball nets about 10 per 11 s trip, well below a ball that fights for the lip. The lazy tests decide whether it stays.
- Jump is off (the ideas doc didn't say). A jump clears the 3.6 m hole and floats over the pull.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the crucible with the glowing hole in the middle; the swirl is already turning, so the danger is seen before play |
| 0 to 15 s | Everyone rolls in. The first ball over-commits and sinks; its ember out of the chimney teaches the rule |
| 15 s | Pull up. Shout "HOTTER!" |
| 30 s | Pull up and the swirl reverses. Shout "REVERSE!"; balls fighting the old swirl are thrown the other way |
| 45 s | Pull up to its last stage; the music switches to its intense version |
| 60 s | Results by score |

No finale camera: the score is spread over the whole minute, so no single moment decides it.

## Tuning

All on `BP_MG_Meltdown_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `PullRim`, `PullLip`, `PullExp` | 0.16, 0.60, 1.5 | Make the lip a gamble (if everyone farms it) | Make it a safe living (if it feels like luck) |
| `PullStep` | 0.05 | Make the end harder | Keep the end like the start |
| `PullMax` | 0.75 | | Guarantee escape at the end |
| `SwirlRatio` | 0.35 | More sideways chaos | A plain inward drag |
| `StageSeconds`, `ReverseAt`, `WideAt` | 15, 30, 50 | | |
| `PayLip`, `PayMid`, `PayRim` | 5, 2, 0 | `PayLip`: pull balls onto the lip | `PayRim`: push everyone in |
| `LipRadius`, `MidRadius`, `LipRadiusWide` | 420, 900, 600 (unused while `WideAt` is 1000) | Widen a paying ring | Narrow it |
| `SinkLoss` | 5 | Punish drifting and careless lip play | Protect brave players |
| `SinkBonus`, `CreditSeconds` | 3, 3 | Reward attackers | Calm the shoving |
| `SinkSeconds` | 3 | | Get sunk balls back sooner |
| `SinkRange`, `SinkDepth` | 300, 100 | | |

`maxRollSpeed`, `BoostPower` and the rest are on the controller (see [Controls](#controls)).

## Player counts

| Players | Lip ring | Notes |
|---|---|---|
| 2 | 420 | A duel on the lip: whoever bumps first. No AI |
| 3 to 4 | 420 | Room for everyone on the lip; the fight is about bumps, not space |
| 5 to 8 | 420 | The lip holds about 8 balls shoulder to shoulder, so it is always crowded |
| 9 to 12 | 420 | Crowded from the start; a sunk ball lands among others. Set `ViewScale` 1.2. If 12 is a blur, try `LipRadius` 650 from `PlayersAtStart` 9 (the head-count scaling piece) |

Before 21 December 2026 the lip ring (550 to 200) was about 82 m² of floor. The brink (420 to 200) is now about 43 m², so it seats about half as many; at about 2 m² per ball it seats 40, but balls pressing out against the pull spread thin round the outer half, so about 8 to 10 fit where it pays.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building (Lightning Rod asks the same question first).

## Controls

`BP_MD_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | The pull is a fraction of this: at 0.4 an idle ball drifts at 280 |
| `Acceleration` | 0 (keep 1000) | The pull's push is `pull x Acceleration`, so this sets how quickly the drift builds |
| `bCanJump` | off | A jump clears the hole and floats over the pull |
| `bCanBoost` | on, "BOOST" | The inward ram, and the escape |
| `BoostPower` | 3.0 | Default: 1470 for 1.1 s |
| `bBoostSteer` | on | The boost must aim from the stick alone, never the pull (see the pull piece below) |
| `bCanDraft`, `bSlopeSpeed` | off | |
| `bUsePull` | on | New, from the pull piece |

`BumpScale` on the game mode: 1.0. Lower to 0.8 if bumps sink balls from the middle ring too easily.

## Arena

Units are cm, relative to the floor (`FloorZ`; floor at z 2000 like the template). `ArenaCentre` is the hole's centre at floor height. `ViewScale` 1.1.

```
          plan (not to scale)                    side, through the hole
     _____________________                  wall                        wall
   /   rim ring, pays 1    \                 |______  floor z 0  ________|
  |   /  middle, pays 2  \  |                       \ collar /
  |  |  / lip, pays 4 \   | |                        |      |  shaft r 180,
  |  |  |  ( hole )   |   | |                        | glow |  600 deep
  |  |  \_ r 550 ____/    | |                        |______|  kill zone
  |   \___ r 1200 ______/   |
   \______ r 2000 wall ____/
```

- **Floor:** a flat disc, radius 2000, with the hole cut out of the middle. Flat on purpose: the pull is the whole curve, so it can be tuned without the floor fighting it.
- **Collar:** from radius 300 to 180 the floor slopes down at 20 degrees into the hole, so a ball at the edge rolls in rather than teetering on a corner.
- **Hole and shaft:** radius 180 (a ball is 50 across, so it can't be bridged), 600 deep, lava glowing at the bottom. A fall zone at -500 calls `PlayerFell` as a backstop; the sink rule normally fires first.
- **Rim wall:** a ring of crucible wall, 200 high, round radius 2000. Collision is 24 boxes blocking Pawn, 400 high so a boost can't hop it.
- **Rings are painted** on the floor so a new player reads them: rim dark basalt, middle crust orange, lip glowing hot. The lip paint widens at 50 s (a second, wider ring mesh switches on).
- **Swirl:** since 21 December 2026, 40 small dark slag flecks (`SM_Foundry_Fleck`, an instanced mesh on `BP_MD_Swirl`) drift inward and round with the pull on every machine and respawn at the wall when they reach the hole. They ease round over 1.5 s when the swirl reverses. The old spinning spiral mesh (`Flow`) is hidden, not deleted. Visual only, no collision.
- **Chimney:** a 14 m stack outside the wall at 45 degrees. A sunk ball's ember shoots from its top.
- **Spawn markers:** 12 on a circle of radius 1700, 92 above the floor, at least 200 apart.
- **Rim jump check:** none needed; jump is off.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_Meltdown_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `FloorZ`, `HoleCentre`; `LastBumper` and `LastBumpAt` maps (victim to bumper); `StageTick` (1 s), `SinkTick` (0.05 s), `Sink(Ball)`, `OnBump` override, `PlayerFell` override (calls `Sink`), `RespawnBall` override (rim marker furthest from others), `ResetArena`; uses the zone pay helper for the rings; game-state class `BP_MD_GS`, controller `BP_MD_PC`, pawn `BP_MD_Ball` |
| `BP_MD_GS` | `BP_Minigame_GS` | Replicated: `PullRimNow`, `PullLipNow`, `SwirlSign` (1 or -1), `LipRadiusNow`, `HoleCentre`. Overrides `GetPull(Ball)` (the pull piece) |
| `BP_MD_PC` | `BP_Minigame_PC` | Movement defaults, `bUsePull` on; feeds the shared HUD frame (`FeedHud`) |
| `BP_MD_Ball` | `BP_Character` | Replicated `bSinking` (hides the ball and its name while the ember flies); heat glow from distance to the hole, worked out on each machine |
| `BP_MD_Ember` | Actor, replicated, life 3 s | `BallIndex`, `StartPos` (chimney top), `EndPos` (landing marker), `StartTime` (expose on spawn). Every machine moves it on an arc from the server clock; visual only |
| `BP_MD_Swirl` | Actor, placed | Drifting flecks (`Flecks` ISM, `SeedFlecks`, `DriftFlecks`) moved by the local pull and `SwirlSign`; the old `Flow` spiral is hidden |
| `WBP_MD_HUD` | UserWidget | See UI |
| `DA_MG_Meltdown` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

### Shared piece: pull as owner input

This game builds it. Ducks in a Row (whirlpool), Polar Shuffle (crosswind) and Ball in Play use it later. Mark it built in the [playbook](README.md#shared-pieces) and document it in [minigame-framework.md](../minigame-framework.md) when done.

**What it is:** a push on a ball (a current, wind, a whirlpool) that is added as movement input by whichever machine moves that ball, exactly like the stick. The host replays a client's moves with the input the client sent, so host and client always agree and nothing is corrected. Nothing is ever added to velocity, and nothing changes top speed.

**Parts:**

1. **`BP_Minigame_GS.GetPull(Ball)`**, returns a flat vector (Z 0). The default returns zero. A game's game state overrides it. It may read only:
   - the ball's location and velocity;
   - replicated game-state variables;
   - `GetServerWorldTimeSeconds`.

   So every machine computes the same pull for the same ball in the same place. It must not read anything that exists only on the host (the game mode, module state).
2. **`BP_Minigame_PC.bUsePull`** (class default off) and **`PullVector`** (not replicated; shown on the dev INFO panel). In the controller's `Tick`, when `IsLocalController`, the pawn exists, the pawn isn't `Frozen` and the game state's `Phase` is 1:
   - `PullVector` = `GetPull(Pawn)` clamped to length `PullMax` (a game-state variable the game sets from its Tune default);
   - `Pawn.AddMovementInput(PullVector, 1.0, false)`.

   That is the whole client side. Test players (dev mode) are real clients, so they get the pull the same way.
3. **AI balls** (characters with no controller, Run Physics with No Controller on): the game mode's tick does the same on the host, for those balls only. **Never add pull on the host to a ball a client controls.** That would be a change to its movement outside its moves, and the host would correct the client every frame ([networking.md](../unreal/networking.md#movement-and-bouncing)).
4. **Tick order:** the controller must tick before its pawn's movement component consumes input. The engine sets that up when the pawn is possessed (`AddPawnTickDependency`). Check it in stage 1 with a log line: the pull added in frame N must appear in frame N's `GetCurrentAcceleration`.

**How input clamping caps it.** `CharacterMovementComponent` adds up all the input for a frame and clamps it to length 1 before turning it into acceleration, and top speed is scaled by that input's length (the analog modifier). So:

- with nothing pressed, a ball drifts at `|pull| x maxRollSpeed` (0.4 x 700 = 280), building up at `|pull| x Acceleration`;
- pressing straight against the pull nets `1 - |pull|` (0.6, so 420 outward);
- pressing across it, the sum is longer than 1, gets clamped and leans inward: the ball slips toward the hole while circling;
- pressing with it gives full speed, never more. The pull can't make a ball faster than it can roll, and a boost or bump over top speed is braked as normal.

`PullMax` below 1 guarantees escape. Above about 0.8, pressing out barely moves.

**Changes needed in shared code:**

- **The boost aims from the stick, not the sum.** The shared boost reads last frame's movement input to aim (over 0.5 counts as pressing). With a pull of 0.5 and nothing held, it would fire the ball into the hole. Store the stick's own vector in the `IA_Move` handler (`StickInput` on `BP_PlayerController_Base`) and have the boost aim from that whenever `PullVector` isn't zero. Test from a client: no key held, boost goes where the ball is rolling or where the camera looks, never toward the hole.
- **`KeepTurnSpeed`** turns an over-speed ball toward "the key held". With a pull it may count the pull as a key and curve a boosting ball inward. Test a boost across the pull, on a client, and if it curves more than without the pull, make it read `StickInput`.
- **The fun log's `idle` event** reads `StickInput`, not acceleration, or a drifting ball never counts as idle.
- **Bots driven by `DevDrive`** inject the stick through Enhanced Input, so they go through `IA_Move` and get `StickInput` set like a person.

**Replication:** nothing per ball. The game state replicates the few numbers `GetPull` reads (here `PullRimNow`, `PullLipNow`, `SwirlSign`, `HoleCentre`, `PullMax`). Call `ForceNetUpdate` on the game state when a stage changes, so a client's pull steps within one round trip of the host's. A client a little behind only drifts slightly differently for that moment; it is never corrected for it, because its moves carry its own input.

### Zone pay helper, mode Distance

Lightning Rod builds `BP_MGModule_ZonePay` with mode Height. Shade Parade and Meltdown both need mode Distance; whichever is built first adds it, as described in both specs:

- `Mode` Distance measures the flat distance from each ball's centre to a centre point. `Centres` is an array of vectors the game sets each tick (one here: the hole).
- Bands: `DistBands`, an array of (`MaxDist`, `Pay`), checked in order; the first band the ball is inside pays. A ball outside every band is paid 0. Meltdown uses (550, 4), (1200, 2), (2001, 1), and sets the first band's `MaxDist` to `LipRadiusWide` at 50 s.
- Rank: `RankPay`, an array (6, 3, 1). If it isn't empty, the module ranks the balls inside `Radius` of each centre by distance instead of using bands (Shade Parade).
- `PayEvery` (1 s here), and a `CanBePaid(Ball)` hook the game overrides (here: not while `bSinking`).

**Fun log events:** `score`, `lead`, `sink` (value = the credited bumper's index, or -1), `bump` (inward bumps only: the victim's velocity after the bounce points within 60 degrees of the hole), `band` (once a second: 0 rim, 1 middle, 2 lip).

## Networking

- The host decides rings, pay, sinks and credit. Nothing is judged on a client.
- **The pull is owner input** (above). It must cause no corrections. This is the first thing stage 2 measures.
- **Sinking is judged by position on the host**, on a 0.05 s timer: the ball's centre below the floor and near the hole. By then it has physically fallen into the shaft on every machine, so there is nothing to disagree about.
- **The respawn** is the shared `RespawnBall` path with a new pawn, so no teleport of a predicted ball.
- **The ember** doesn't replicate movement: every machine computes its arc from `StartPos`, `EndPos` and `StartTime` against `GetServerWorldTimeSeconds`.
- **Bump credit** uses `OnBump` on the host, which already has the before-contact speeds.
- **Corrections test at 150 ms:** a client ball held still on the lip for 10 s (pure pull), circling the lip across the swirl for 10 s, boosting outward against the pull, and being bumped inward by the host. Count `Server: Error for` lines for each with `p.NetShowCorrections 1`. The pass mark is 0 for the first three; the bump uses the shared launch path and `TrustUntil`, so it should also be 0.

## UI

**Definition:**

- `DisplayName` MELTDOWN.
- `Tagline` "Stay close to the hole".
- `HowToPlay` "The closer to the hole, the more you score." / "Fall in and you lose 5." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: empty (every action the controller allows).
- `AccentColour` molten orange (1.0, 0.35, 0.05).
- `Icon`: an orange spiral round a dark hole.

**How-to card:** the shared card, with the boost row only (`bCanJump` off hides jump).

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/Meltdown.py`), tested by script only. The old `WBP_MD_HUD` is kept but never created.

- **Bar under the clock:** fills towards each change, tagged HOTTER, or with the swirl glyph before the reversal. **Held warning:** "REVERSING IN 3".
- **Status, bottom right:** only "SUNK", with the boost ring hidden while you are down.
- **Alerts:** "SUNK! -5", "SENT ONE DOWN!". **Feed:** "TEAL SUNK".
- What rivals win or lose pops where it happened (`BP_MD_Ball.CreditPop`).

**In the world:**

- **Heat glow on balls:** a ball's rim glows orange in proportion to how close it is to the hole. It shows danger on the ball itself, readable at 12.
- **Numbers:** a white "+3" over the ball that earned a sink bonus, and a red "-5" over the sunk ball as it drops.
- **Your ball:** the follow camera keeps it in the middle, so no ring is needed.

**Per-player pops:**

- For the sunk player: "SUNK! -5" (red).
- For the credited bumper: "SENT ONE DOWN!" (gold), with the frame's +N.

**Shouts** (one at a time, global moments only): "HOTTER!" at 15 and 45 s, "REVERSE!" at 30 s. ("THE LIP GROWS!" was dropped on 21 December 2026.) Hold each one 0.2 s after a stage change in case a sink callout would land in the same frame; sinks use pops, never `Shout`.

**Camera:** the default follow camera. A sunk player's camera follows their ember out of the chimney and onto the rim (`SetViewTargetWithBlend` to the ember, 0.3 s blend, then back to the new ball), so they see where they land.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/foundry.py`; import with `Tools/kit_import.py` (`await import_kit("foundry")`); map with `Tools/meltdown_build.py`. Reuse the Magma Foundry board's materials and props wherever they fit; check each reused prop's size with `GetActorBounds` before placing it.

**Made on 20 December 2026** (first pass, in `KitGallery` as `Gallery/Foundry`, assembled as the arena; not reviewed by Richard, not on a map). What differs from the table below:

- **Placement:** floor and collar at the arena centre at floor height; the shaft 43.68 cm below it (where the collar ends); twelve wall arcs at the centre, yawed in steps of 30 degrees. The three join into one funnel, checked vertex for vertex.
- **Collision is the visual mesh** (complex as simple) on the floor, collar and shaft, in place of the wedge hulls. The shaft's lava disc collides too; the fall zone sits above it.
- **Colours were changed after seeing them lit.** `MI_Kit_MagmaCrust` is near black and vanished against the rim, so the middle ring uses the new `MI_Kit_FoundryMid`, a burnt orange (0.5, 0.22, 0.07) with no glow. The lip's spec colour at glow 1.5 clipped to yellow, so `MI_Kit_FoundryLip` is now (0.9, 0.22, 0.03) with glow 1.0. The swirl uses the new `MI_Kit_FoundrySwirl` (glow 0.9): `MI_Kit_MagmaGlow` at glow 3 washed the floor out. Rim, middle, lip and swirl now read as four different things from above.
- The floor has two more slots, `Crack` and `Crust`, for flush crack lines between slabs. The swirl lies 3 cm up (above the 2 cm lip overlay) and turns clockwise seen from above as it runs in; mirror it with scale Y -1 for the reverse.
- The wall overhangs the floor's edge by 1 m with its underside at floor height: cover that with rocks. The chimney's stoke door faces its +X.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Foundry_Floor` | Disc, radius 20.5 m, 1 m thick, with a hole of radius 3 m in the middle, coarse facets, cracked slag look. Origin at the centre of the top | `Rim` (`MI_Kit_MagmaBasaltDark`), `Mid` (`MI_Kit_MagmaCrust`), `Lip` (`MI_Kit_FoundryLip`, glowing) painted as rings at 12 m and 5.5 m | 24 wedge hulls (`UCX_`) round the ring, flat tops, leaving the 3 m hole open |
| `SM_Foundry_Collar` | Ring sloping from radius 3 m at z 0 down 20 degrees to radius 1.8 m (z -0.44 m). Origin at the centre, floor height | `Lip` | 16 wedge hulls |
| `SM_Foundry_Shaft` | Tube, inner radius 1.8 m, 6 m deep, with a glowing lava disc at the bottom. Origin at the top centre | `Stone` (`MI_Kit_MagmaStoneDark`), `Lava` (`MI_Kit_MagmaLavaHot`) | 12 wall hulls (so a ball falls straight down), none on the lava |
| `SM_Foundry_LipWide` | Flat glowing ring, radius 5.5 to 9 m, 2 cm thick. Origin at the centre | `Lip` | None (overlay, shown from 50 s) |
| `SM_Foundry_Swirl` | Flat spiral of six slag streaks, radius 3 to 19 m, 1 cm thick. Origin at the centre | `Streak` (`MI_Kit_MagmaGlow`) | None |
| `SM_Foundry_Wall` | One 30-degree arc of crucible wall at radius 20 to 21.5 m, 2 m high, riveted iron band on top. Origin at the arena centre, floor height (12 make the ring) | `Iron` (`MI_Kit_MagmaIronDark`), `Stone` (`MI_Kit_MagmaBasalt`) | None on the mesh; the invisible ring of boxes blocks |
| `SM_Foundry_Chimney` | Tapering brick stack, 14 m tall, 3 m across at the base, glowing mouth. Origin at the foot | `Brick` (`MI_Kit_FoundryBrick`), `Iron` (`MI_Kit_MagmaIron`), `Glow` (`MI_Kit_MagmaLava`) | None (outside the wall) |
| `SM_Foundry_Ember` | Lumpy glowing shell round a 0.5 m ball, 0.7 m across. Origin at the centre | `Glow` (`MI_Kit_MagmaLavaHot`), `Crust` (`MI_Kit_MagmaCrust`) | None |

**Reused as scenery outside the wall** (no new meshes): `SM_Magma_Smelter`, `SM_Magma_Gantry`, `SM_Magma_Gear_Large`, `SM_Magma_Gear_Small` (turning slowly), `SM_Magma_Ingots`, `SM_Magma_MineCart`, `SM_Magma_Crucible`, `SM_Magma_Columns`, `SM_Magma_Rock_A`/`B`/`C`, `SM_Magma_Brazier`. Their sizes aren't in the docs; measure each before placing. Keep them 4 m or more outside the wall and under 10 m tall within 25 m of the centre, so the intro sweep stays clear.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_FoundryLip` | Hot orange (1.0, 0.38, 0.06) | Emissive strength 1.5, green kept low so it doesn't clip yellow (as `M_Kit_BlastFire`) |
| `MI_Kit_FoundryBrick` | Soot red-brown (0.32, 0.12, 0.08) | `Variation` 0.2, `VariationScale` 120 |

Everything else uses existing `MI_Kit_Magma*` instances. Check in the lit gallery that the middle ring (`MI_Kit_MagmaCrust`) and the lip (`MI_Kit_FoundryLip`) read as two different heats from the intro camera; if they don't, add `MI_Kit_FoundryMid` (amber, 0.75, 0.42, 0.12, no glow).

**Map** (`Tools/meltdown_build.py`, safe to rerun):

- floor, collar, shaft, lip overlay (hidden, tagged `LipWide`), swirl actor, 12 wall arcs, the chimney;
- invisible walls (24 boxes, Pawn only, 400 high), a fall zone at -500 under the shaft, 12 spawn markers;
- reused Magma props round the outside, at least 4 m out;
- a smoky orange sky, a low sun, a warm point light in the shaft.

Add a `Gallery/Foundry` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Foundry_Swirl` | New, 10 s loop | A low churning rumble from the hole, louder and higher with each pull stage. It is the warning that the pull has risen; it must be heard |
| `S_Foundry_Sink` | New | A deep gloop, then a hiss |
| `S_Foundry_Chimney` | New | A cough and whoosh as the ember fires from the chimney |
| `S_Foundry_Reverse` | New | A grinding gear clank at 30 s, under the shout |
| `S_Music_Foundry`, `S_Music_FoundryIntense` | New, 38 s loops | Music; intense from 45 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_foundry_audio.py`, modelled on `make_zombie_audio.py`.

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. Most of `S_Foundry_Swirl`'s energy is below 200 Hz, so its first stage may be faint on small speakers.

## Fun test

**What has to be true** (stage 1):

1. Players fight on the lip rather than sitting on the rim.
2. Sinks come mostly from bumps, not from players drifting in by themselves.
3. Rising pull makes the end harder without making it luck.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Share of seconds on the lip (players trying) | 30 to 60% | Under 20%: raise `PayLip` or lower `PullLip`. Over 80%: the pull is too weak |
| Sinks with a credited bumper | Over 50% | Under 30%: the pull is doing the work, lower `PullStep` |
| Sinks per player per minute | 1 to 3 | Over 5: luck; under 0.5: nothing happens |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL from the rim: drifts in, sinks, repeats. Must finish last.
- Hug the wall (hold outward the whole round): must lose to a ball that plays the lip.
- Hold boost the whole round: must not win; it should shoot the ball across the hole and into others.

**Kill criteria:** after two rounds of tuning (`PullLip` 0.3 to 0.55, `PayLip` 3 to 6), either nobody fights on the lip (lip share under 20%), or players can't say why they sank (asked after each round, more than half of sinks are "don't know"). Then rework (a narrower lip with a bigger pay) or drop the game.

**Script scenario:** `Tools/mp_test/meltdown_round.py`, with 3 windows.

1. Put a client's ball on the lip with nothing held for 5 s.
2. Check:
   - it drifts inward and round, the same way on both machines (positions within 30);
   - it sinks on every machine, loses 5 points, and a new ball appears on the rim after 3 s;
   - the ember is seen on both machines.
3. Bump a second client inward with the host, then let it sink: the host scores 3 on every machine.
4. Boost from a client with nothing held while on the lip: the ball goes the way it was rolling, not into the hole.
5. Repeat 1, 3 and 4 at 150 ms of lag and count `Server: Error for` lines (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Meltdown to the board with Tools/board.py (status Ready to build, priority High,
pitch "Hug the drain"). In its body link docs/minigames/meltdown.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Meltdown grey-box from docs/minigames/meltdown.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("Meltdown", "MELTDOWN", modules ["Score", "Timer"]).
- Build the arena from engine cylinders, cubes and existing kit pieces at the sizes in the Arena section
  (a floor ring of slabs with a 3 m hole, a sloped collar, a shaft, an invisible wall ring, 12 spawn markers,
  a fall zone), from a rerunnable Tools/meltdown_build.py.
- Build the shared pull as owner input exactly as the spec's "Shared piece" section says (GetPull on
  BP_Minigame_GS, bUsePull and PullVector on BP_Minigame_PC, StickInput for the boost aim, the host path for
  AI only). Never add pull on the host to a client's ball. Log that the pull lands in the same frame's move.
- Add Distance mode to BP_MGModule_ZonePay if it isn't there (spec section "Zone pay helper, mode Distance").
  If the fun log or zone pay helper don't exist yet, build them as the playbook describes.
- Write every rule with the Tune variables as game mode defaults, plus BP_MD_GS, BP_MD_PC, BP_MD_Ball,
  BP_MD_Ember and BP_MD_Swirl (cube and plane placeholders).
- Use only the shared HUD plus plain text for your ring and "SUNK" for now.
- Fill DA_MG_Meltdown and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting
a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Meltdown (docs/minigames/meltdown.md, Networking and Fun test sections). Write
Tools/mp_test/meltdown_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
The pull is the first user of the shared pull as owner input: count corrections with a client drifting,
circling and boosting against the pull, and fix any above 0 before anything else. Check every sink, credit
and respawn from the client side as well as the host. Record results and lessons in the spec and in
docs/minigame-framework.md (document the pull piece there and mark it built in docs/minigames/README.md).
```

**Stage 3: UI**

```
Design the Meltdown HUD from the UI section of docs/minigames/meltdown.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the ring chip,
the pull meter with its swirl badge, and the heat glow on balls, shown over a screenshot of the grey-box at
8 balls, and stop for me to pick. After I pick: build WBP_MD_HUD from WBP_Pill, WBP_Badge and
WBP_PromptLine (no new texture per colour), draw T_UI_SwirlGlyph with Tools/action_icons.py, use the shared
per-player pop (build it if it doesn't exist), and the numbers over balls and the ember camera. Check it by
screenshot on host and client.
```

**Stage 4: art**

```
Make the Meltdown art from the Art section of docs/minigames/meltdown.md, following docs/art-kit.md.
Write Tools/blender/assets/foundry.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/meltdown_import.py (Nanite off,
materials from manifest.json, create the two listed MI_Kit_Foundry instances after checking the names are
free, reuse the MI_Kit_Magma ones), and add a Gallery/Foundry group to KitGallery. Measure the reused
SM_Magma props with GetActorBounds. Show me captures of each new piece in the lit gallery, and of the rings
from the intro camera height, before placing them. After I approve, switch Tools/meltdown_build.py from
grey-box to the real pieces, set the sky and lighting, and check the intro sweep has open sky with captures
along its path.
```

**Stage 5: sound**

```
Make the Meltdown sounds from the Sound section of docs/minigames/meltdown.md with a new
Tools/audio/make_foundry_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the swirl rumble rising with each pull stage, the sink gloop, the chimney cough on each ember,
the gear clank at the reverse, and the intense music from 45 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Meltdown has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame` and enabled in the catalogue
- [x] Playable on final meshes with local owner pull and distance payments
- [ ] Fun gate passed (numbers recorded below)
- [x] Returns placement in free play, showdown and board game through scripted travel
- [ ] Network test with clients at 150 ms, no corrections from the pull, sinks or respawns
- [x] HUD, heat glow, ember camera and pops built
- [x] Gallery and map captures reviewed by the builder on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- Keep the five-point loss provisionally. Ask players whether three seconds away from the lip is already enough punishment.
- Give a quiet clank and warning two seconds before reversal. The wider lip gets its own two-second warning.
- The collar is a real 20° surface. Slope speed is off, so the pull is the only scripted inward acceleration.
- Don't schedule Meltdown next to Sumo in a playlist: it is Sumo turned inside out. Nothing enforces playlist order yet.

## Playtest notes

### Hand-playtest fixes, 21 December 2026 (third pass)

**Tested by script only.** Richard's hand play found the pull too weak to matter, the spinning spiral distracting, the paying ring too wide and the 50 s widening pointless. Changes:

- Pull: `PullRim` 0.12 → 0.16, `PullLip` 0.40 → 0.60, `PullStep` 0.06 → 0.05, `PullMax` 0.70 → 0.75, `SwirlRatio` 0.5 → 0.35, new `PullExp` 1.5 (was a fixed square). `BP_MD_GS.GetPull` now raises the falloff to the replicated `PullExp`, which `OnPlayersKnown` copies from the game mode.
- Rings: `LipRadius` 550 → 420, `MidRadius` 1200 → 900, `LipRadiusWide` 900 → 600, `PayLip` 4 → 5, `PayRim` 1 → 0, `WideAt` 50 → 1000 (never). `BP_MD_GS` defaults and its painted edge arrays were regenerated to match. In `Tools/blender/assets/foundry.py`: `LIP_R` 4.2, `LIP_WIDE_R` 6.0, `MID_R` 9.0, with re-imported floor and lip meshes.
- "THE LIP GROWS!" shout removed from `StageTick`.
- Swirl: flecks replace the spiral (see [Arena](#arena)).
- HUD: the pay chip reads "+N / SEC", "NO POINTS" on the rim (slate) or "SUNK" (red). `DA_MG_Meltdown.HowToPlay` became "Earn 5 a second on the brink. Fall in, lose 5." (replaced on 22 December 2026, see Rules text above).
- `Tools/mp_test/meltdown.py` reads tuning from the game state instead of hard-coded values, and no longer expects the 50 s cue.

Passive regression (`art`, 2 players, 0 ms): pass. Scores 18 / 20, the first remote sink came at 18.2 s with no input, the return came at 3.0 s, the largest stage spread was 0.023 s, 1 correction, no runtime or PIE errors. Captures are in `Saved/MinigamePass/Meltdown/`.

Own-view mirror pairs, same driver as the table below (host / client; points are not comparable with the old rows because pay changed):

| One-way ms | Case | Old scores | New scores | Old corrections | New corrections (whole launch) | Gap median / peak, client cm |
|---|---|---|---|---|---|---|
| 150 | 0 | 213 / 169 | 248 / 100 | 346 | 17 (33) | 78 / 148 |
| 150 | 7 | 211 / 201 | 175 / 171 | 314 | 26 (47) | 54 / 182 |
| 50 | 0 | 213 / 171 | 165 / 268 | 177 | 1 (10) | 22 / 70 |

What it shows: movement corrections fell by about ten times at every lag, probably because the softer swirl and smoother falloff leave less sideways drag for the owner and server to disagree about. Scores swing much harder, both ways: one 150 ms game went 248–100 to the host and the 50 ms game went 268–165 to the client. With a 5-point brink 2.2 m wide and nothing on the rim, a few seconds lost on the brink decides the game. These are single games with the scripted driver, so they cannot show whether lag or luck caused the swings. Two real machines and hand play are still needed.

Learned:

- A narrow, high-paying ring turns small position errors into large score gaps. Check score spread, not just corrections, after narrowing a paying zone.
- Moving visual cues (the spiral) pulled the eye more than the hole did. Small drifting flecks show the current without competing with the balls.
- Keep test assertions reading tuning from the game state; hard-coded numbers broke the moment the design changed.

### Second pass, 21 December 2026

**Scripted only. Movement and online fairness failed.** Nine Meltdown Blueprints compiled and all 86 authored entries were present on readback. All forced rim-band and polygon-edge probes passed. So did the final-crossing tests before, exactly at and after the cutoff. A hit at exactly three seconds qualified. One just outside did not. An attacker leaving before adjudication lost the claim. The script also exercised the shared contact batch, duplicate attackers, late hits and equal-time draws. At 150 ms all three boost-during-return checks, both neutral aim checks and all four winner cases passed. Two forced simultaneous returns with blockers passed after the test copied the original vectors. Roster churn, two rounds and 12 simulated seats passed the scenario checks. These are individual assertions. Motion still failed in many of the same launches.

At each one-way delay, the script played a full passive round with no captures, with two captures near 51 s, and with a requested 360 ms engine hitch. Each logged all 60 simulation payments. The observer missed the last draw in two 0 ms trials. At 150 ms, even the capture-free run exceeded the host's 80 ms peak tolerance. The worst warning, stage or reversal spread across the nine runs was 36.5 ms. Full correction counts include developer reseating and the result transition. The reported triplets are before start / during play / after end. All nine passive launches logged zero ignored checks.

| One-way ms | No capture | Capture pair | Injected hitch | No-capture peak draw offset, host / client ms |
|---|---|---|---|---|
| 0 | 1 / 0 / 0 | 0 / 1 / 0 | 1 / 2 / 0 | 59.5 / 39.9 |
| 50 | 5 / 0 / 0 | 5 / 9 / 0 | 5 / 5 / 5 | 50.8 / 35.9 |
| 150 | 16 / 0 / 0 | 12 / 13 / 8 | 12 / 12 / 11 | 95.9 / 75.4 |

The 150 ms capture repeat after keeping the winner on the grounded movement path recorded 12 / 13 / 0. This supports a stall effect and leaves the cause of errors in other trajectories open. The hitch uses Unreal's CauseHitches and restores both console values. The pair of captures took longer than the injected stall. A single trial of each condition cannot establish equal costs or general causation.

The reduced mirrored series used about 20 minutes of editor time. Both games in each fixed pair tied 233–233. For chasing, the paired gate fails on a machine sweep or a total points ratio above 1.15. These are host / client scores. Case 7 swaps starting angle, player index and role together. This is a screening comparison. It cannot isolate every factor. The 150 ms current-self case 0 included three remote return deaths without a launch on those lives. No sampled trajectory was rejected in these 16 games.

| Driver | One-way ms | Case 0 | Case 7 | Bumped host / client, both games | Pair |
|---|---|---|---|---|---|
| Delayed self | 50 | 175 / 194 | 123 / 231 | 5 / 20 | Fail |
| Delayed self | 150 | 180 / 143 | 129 / 204 | 1 / 18 | Pass |
| Current self | 50 | 162 / 231 | 235 / 198 | 16 / 28 | Pass |
| Current self | 150 | 239 / 119 | 235 / 235 | 21 / 19 | Fail |
| Local replicas | 150 | 216 / 140 | 139 / 239 | 13 / 23 | Pass |

The same-side three-ball fixture failed all six runs. The two attackers sometimes hit each other first. A separate opposing-path fixture cancels the measured current on all three owners. Both attackers reached the shared hook at each lag in both directions, including two 150 ms repeats. The initial 150 ms attempts failed, one with only one retained stamp and one with a pending second acknowledgement. Launch totals agreed after waiting for acknowledgements. No local launch queue is used. The physical hook still sees only candidates admitted by the shared referee. Already filtered contacts cannot earn credit.

The 50 ms board rerun forced a 17–17 tie and early finish. Both seats kept first place. The shared dice rolled 4–1 and both worlds named Blue, returned Blue then Teal and gave only Blue a bonus d6. The first board run hit four errors during travel. An outer validity check in the pawn now protects the game state read. The board rerun, 50 ms Showdown and 0 ms free-play catalogue runs used forced menu handlers and logged no runtime errors, corrections or ignored checks. Both new dev-menu attempts failed at host keyboard navigation. F6 opened the menu. The earlier successful launch remains historical evidence only.

The revised briefing fits. After the roll-off the split results show the same twelve resolved ranks with a separate local line on each pane. Physical split-screen readability still needs a human check.

Across 104 new PIE launches, 76 passed their scenario and 12 passed all applicable checks. This includes failed fixtures and retries. Detailed per-run evidence is in `Saved/md/revision-report.md`, `Saved/md/rev-evidence.md`, `Saved/md/views.md` and `Saved/md/revision-ledger.json`. Keep the game out of network sign-off pending movement review and two-machine play. The original observations below remain as the baseline.

### Original built version

- One arena serves 2–12 players without bots. The shared camera scale changes from 1.1 to 1.2 at nine seats. A live join starts at zero with no missed payments credited. A results join waits for the next round. The same roster and spawn path handles returns, departures and rematches. Equal points share placement. Each check applies all sink losses before any bonuses. Simultaneous reservations and equal-distance markers are shuffled on the server. Equal-time contacts use a uniform reservoir draw.
- `Tools/meltdown_build.py` verifies dependencies and replaces only its tagged generation. Use the existing saved Meltdown map outside PIE. The private wall, floor, collar, shaft and faceted pool use complex collision. The only invisible blockers are Pawn guards extending the wall from 2 to 4 m above the floor. Flow, lip paint and exterior props have no collision. A 50 ms check sinks centres 1 m down inside radius 3 m, with a 5 m depth backstop. The hidden pawn finishes falling without interacting with other balls, then a new pawn replaces it after three seconds. An occupied landing marker is reselected.
- The three paying rings stay in place. The wide paint covers the 5.5–9 m band from 50 s. Point tests use the actual irregular polygon edges extracted from the foundry grid. The collar and flat lip have distinct materials but pay the same. Stage changes come from a replicated epoch. The server samples validated positions at the latest common time, carries the remote delay through ember flights and poses the swirl on that clock before paying. Purely visual heat never decides points. The ember follows its own three-second trajectory. The owning camera tracks it through view mode 7.
- The kit dimensions take priority over the concepts. Four pours cover opposing views. The shaft bottom is deeper than in the close-up, the swirl is broader, and the outside is an annular basalt ledge with a recessed channel. The nearest prop is 4.645 m beyond the wall. No board terrain or board lava mesh is used. The overlay, 70 cm ember and 50 cm balls keep their intended sizes.
- The controller adds pull locally, remembers the stick separately and uses the camera after passive drift. A recent release can retain the roll direction for 0.32 s above 200 cm/s. The first build overrode the inherited launch trust window. The second pass calls the shared parent. No shared gameplay or UI assets changed. If another game needs pull, add a disabled-by-default branch after the parent tick in `BP_Minigame_PC.ReceiveTick`, default `GetPull` to zero in the game state and use the stored stick at the aim threshold in `BP_PlayerController_Base.IA_Boost`. Test `KeepTurnSpeed` separately before changing it.
- The local controller puts each seat's widgets on its own screen. The shared board is replaced by two compact columns in split play. Three pop slots queue excess messages. Live joiners receive no backlog. Peak music follows replicated stage state at 45 s. Check the bed, the gear clank, the sink and the chimney by ear.

### Scripted fairness, 21 December 2026

**Failed.** Before running, a pair was flagged if one machine won twice or if its mean points exceeded the other's by more than 15%. The requested reduced run used 16 full minutes of play. Forced starts swapped index, side and attack role together between cases 0 and 7. This leaves their independent effects unresolved. Each score and victim pair lists the listen host first. Victims come from the server's `bumped` events across both games. Corrections and stuck warnings cover the measured movement windows through results. No ignored-check lines appeared. All 16 paid 60 times and agreed on placements.

| Driver | One-way ms | Case 0 | Case 7 | Bumped | Corrections | Stuck | Gate |
|---|---|---|---|---|---|---|---|
| Fixed path | 0 | 235 / 235 | 235 / 235 | 0 / 0 | 1 | 0 | Within |
| Fixed path | 50 | 233 / 233 | 233 / 233 | 0 / 0 | 10 | 0 | Within |
| Fixed path | 150 | 235 / 233 | 233 / 233 | 0 / 0 | 19 | 0 | Within |
| Same delayed view | 50 | 190 / 145 | 115 / 214 | 9 / 8 | 153 | 5 | Flag |
| Same delayed view | 150 | 212 / 97 | 217 / 93 | 6 / 7 | 237 | 4 | Flag |
| Own view | 0 | 238 / 209 | 197 / 182 | 21 / 32 | 4 | 0 | Flag |
| Own view | 50 | 213 / 171 | 216 / 170 | 16 / 20 | 309 | 11 | Flag |
| Own view | 150 | 213 / 169 | 211 / 201 | 18 / 13 | 619 | 15 | Flag |

Opposite fixed inputs produced five ties and one two-point host win without contact. Giving both drivers one frame delayed by the configured lag plus 65 ms still produced two host wins at 150 ms. The host sank twice and the client twelve times in those two games. The victim count alone cannot explain that gap. Run human swaps and investigate the timing of contact, correction and loss of floor before signing off. Do not infer an unbiased result from the fixed path or adjust the driver to clear the gate. See `Saved/md/pair-results.md` for individual windows and `Saved/md/run-ledger.md` for complete launch counts.


### Timing, placement and return

Two PIE windows, listen host then remote, with the listed **one-way** packet lag. The normal timer, payments, passive pull and sink were allowed to run from the developer release. The clock test compares each machine's displayed swirl and ring stamp to the payment's server timestamp. It also inverts the first remote ember's horizontal position during the middle 90% of flight and checks its height against the arc. The ember has a flight clock of its own and never awards points. Values are maximum absolute differences in ms. The last column counts movement correction lines from active play through results, then the whole launch.

| Lag | Scores | Swirl and ring | Ember | Largest stage spread | First return in seconds | Corrections |
|---|---|---|---|---|---|---|
| 0 | 64 / 64 | 0 / 55.39 | <0.001 / 8.81 | 20.31 | 3.049 / 3.049 | 6 of 7 |
| 50 | 63 / 62 | 0 / 29.71 | <0.001 / 2.22 | 19.66 | 3.009 / 3.013 | 5 of 12 |
| 150 | 57 / 59 | 0 / 32.47 | <0.001 / 2.70 | 20.60 | 3.006 / 3.023 | 36 of 54 |
| 150, three windows | 57 / 57 / 56 | 0 / 33.43 / 33.43 | <0.001 / 0.74 / 0.72 | 0 | 3.012 / 3.030 / 3.030 | 24 of 52 |

The original four full rounds met the 120 ms sampled clock limit and the 80 ms host limit. They observed all six transitions, loss, flight, replacement, music state and placement agreement. The runner sampled 59 of 60 payment frames. The old counter reached 60, but that alone did not prove final-payment timing. Peak time-aligned drift before the first sink was 15.47, 12.55, 13.96 and 13.58 cm respectively, below 30 cm. **All four failed the zero-correction requirement.** No checks were ignored. The 150 ms two-player round measured 329 ms RTT. In separate forced rim starts, ten seconds each of drift and attempted circle steering followed by a real neutral boost gave 0/1/0 corrections at zero lag and 0/0/0 at 50 and 150 ms, excluding placement. Each circle attempt contained a replacement. The 150 ms circle also logged one stuck warning. The outward camera aim sent (1470, 0, 0) in all three.

- Forced band probes at 150 ms checked the polygon boundaries and rollback after excessive travel. Forced paired shaft placements and contacts at all three lags produced two distinct embers, two stacked coloured pops each, then a seeded 8–8 first-place tie. A separate aligned-start ram used movement to bump the remote into the hole and confirmed host credit at each lag.
- The first three-seat fixture expected a bonus for contact after the judged sink. Separate forced checks confirmed rejection of a contact 170 ms in the future and mutual credit at the same instant. The latter ended in a seeded 8–8–8 tie across all worlds.
- The short six- and seven-seat rounds used two windows and the twelve-seat round used three. They skipped the timer to ten seconds. The initial six-seat fixture read an unattached player state, then passed after waiting for possession and state together. At 150 ms three windows also handled a fourth local seat joining and leaving in countdown, then joining at zero and leaving during a forced flight. A shortened free-play rematch reset the game, music, actors and points, produced a single first payment, and ended 8 / 12 / 12 then 13 / 13 / 13.

- Forced travel through menu and match handlers from the Lobby used two windows at zero added lag. The dev menu launched Meltdown. The free-play shelf showed the new card and returned to the Lobby. Showdown awarded 7 and 10 match points. The board opening and turn end were skipped, then both machines came back to board round 2 in order [0, 5], winner first. Every flow used a forced finish of 9 / 17 and logged three corrections, zero ignored checks and zero Blueprint runtime errors.
- The nine graphs compiled and read back without issues. The reopened level passed 12 start locations, 16 mesh collision checks, 24 upper guard checks and the disabled overlay checks. The gallery refresh added eight actors only to Foundry. Its stock metal is yellower than the four local colour overrides used in play.

### Hand-play checklist

Five rounds with three or four players are still needed. Swap the host and the starts. Try holding the lip through reversal, braking at the collar, boosting after releasing the stick, and bumping inwards at 150 ms. Check whether a player can tell why they fell, who received credit, and where they will return. Compare a player fighting for the lip against idle, wall-hugging and held-boost players. Repeat on physical split screen and at larger counts. Listen for a single rumble per machine, the warning and reversal clanks, the gloop, the chimney cough and the main music ducking only during peak pull.

In the six own-view scripted chases, 596 of 657 active payments were on the lip (90.7%), only 8 of 21 sinks had a credited bumper, and there were 0.83 lead changes per game. The four equal-view games had 317 of 399 lip payments (79.4%) and 9 credits for 26 sinks. These drivers deliberately target the lip. Keep the five-point penalty provisional. The human fun gate, dedicated idle, wall and held-boost comparisons, full independent assignment matrix, hardware split screen, 8–12 humans, internet, packaged build and listening checks remain open.

Detailed local evidence is in `Saved/md/report.md`, `Saved/md/run-ledger.md`, `Saved/md/pair-results.md` and `Saved/md/fun.md`. The regression entry point is `Tools/mp_test/meltdown.py` through the guarded `Saved/md/live.py` launcher.

### Review and implementation changes

**Online approval remains on hold.** The preceding captures and outcomes belong to the first build. The 21 December revision keeps the original scoring, pull, band widths and penalty.

Counting entire launch logs at the FUN start and end markers changes the interpretation of the earlier movement windows. Two-window passive runs gave the following counts.

| One-way ms | Before start | Playing | After end | Ignored checks |
|---|---|---|---|---|
| 0 | 1 | 6 | 0 | 0 |
| 50 | 1 | 11 | 0 | 0 |
| 150 | 1 | 34 | 19 | 0 |

The discrepancy at 150 ms includes a remote winner moving from the shaft to the results position. Large errors around the old 51 s captures coincided with unequal owner and server movement steps. The capture-free chases also had errors. In the two delayed-self games at 150 ms, 183 of the 239 points separating host and remote came from ring payments. Six remote deaths followed returns with no recorded launch on those lives. The old driver reused its previous pawn's position and delayed its own steering feedback. The revised comparison clears history on possession, then compares delayed self against current self with equally aged opponents. Human fairness remains unresolved.

- The simulation starts on a shared release epoch. Number payments 1 through 60 at 0.95 through 59.95 s, the last 50 ms poll in each second. At 700 cm, payments 49 and 50 are worth two, payment 51 is worth four. The wide paint switches at 50 s, so exactly ten payments use it. Process due instants in order, then judge crossings through 60 s before results. Allow up to 0.4 s for the last common samples. Never extrapolate a missing bracket. Half ping still estimates remote sample age. The chip predicts the rate from the local centre. The replicated points confirm actual payment. A centre at least 100 cm below the floor and strictly inside 300 cm is down. Depth of 500 cm is the safety backstop.
- A new life starts at possession on the verified rim floor. No earlier point is eligible. A blocked return is rechecked from 350 ms before touchdown. Process a snapshot by due time, randomizing exact ties and reserving distinct free sites. Keep a free reservation stable and update the ember if it changes. Three seconds is measured from detection. Network delay and poll alignment can change the number of missed payments.
- Use the latest eligible contact at or before the interpolated crossing, including exactly three seconds earlier. Uniformly draw among distinct attackers with the same latest timestamp. Discard departed or invalid attackers and look back for the next eligible one. A replaced pawn keeps its player state. A rejoin with a new state cannot inherit credit. A valid directional ram need not point inward to earn credit. The inward test only labels the fun log. The host opts into the shared referee's ChooseBumpContact hook. Before the referee commits the physical pair, each victim records directional rams from that decision with imbalance above 0.2, valid life and speed, using the referee's contact time. Its default eligible pair still governs the physical response. OnBump logs that pair once. A later fall can credit a different eligible attacker from the batch. Contacts already excluded by shared cooldown or geometry cannot qualify.
- Rebuild the Foundry floor and wide overlay together after changing LIP_R, LIP_WIDE_R, MID_R, grid seed or slab layout in the Blender source. Reimport and regenerate the matching GS planes and defaults before play. A GM-only radius edit is invalid. The camera follows live count while the initial count stays fixed.
- If a map build fails, leave it unsaved. Verify the open map, PIE state and top undo entry. Undo only the single “Meltdown replace generated arena” transaction and recheck the saved generation with Saved/md/verify_map.py. If that entry is absent, confirm there is no other work to lose before reloading the last clean Meltdown level. Never discard a shared session's work or run the one-time template cleanup. A save failure needs a disk check before retry.

- Keep shared score places such as 1, 1, 3. The shared results screen owns the dice roll-off. While rolling, split seats use the shared card. The compact list then uses ResolvedRank and the local controller reads the shared winner. The parent owns FinalOrder. PickWinnerPS selects the champion after the dice. The presentation camera leaves the winning pawn in place.
- CanUseBoost calls the shared eligibility function and checks the active pawn and release gate. The inherited code owns server boost acceptance and cooldown. OnLaunched calls the parent and observes speed for the history check. Meltdown adds no second impulse, launch queue or correction hold. Count shared in-flight holds in every report. A zero count of corrections alongside ignored checks does not prove error-free replay.

### Human strategy trial for the owner

Play five rounds with three or four humans after movement is stable. Rotate starting marker independently of colour and host. Compare holding the outer edge of the lip, orbiting close to the collar, playing the middle and targeting inward rams. Include idle, outward wall and held-boost comparisons. For each life record time back to a scoring position, the victim's explanation, whether the hit was credited, and whether the 45-second leader held on. Ask players to predict the reversal and identify the paying ring at 27–32 and 47–51 seconds. Check with and without the HUD. Listen for a false reversal joining at 35 seconds and for overlapping falls on a four-seat rematch.

The outer holding strategy is a hypothesis. Keep the current pull, rates, band sizes and five-point penalty for the baseline. If holding dominates, try a narrower flat four-point band first. Restore the original geometry before a separate trial of a brief reward for well-timed close play. If repeated deaths dominate, compare a smaller debit with the same three-second absence. Change only one variable in each trial, then ask the owner which trade-off felt better.

See `Saved/md/revision-plan.md`, `Saved/md/shared-proposals.md` and `Saved/md/revision-ledger.md` for the detailed disposition, proposed framework changes and separate verdicts.
