# Meltdown

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#7-meltdown); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | The closer you sit to the drain the faster you score, but the slag is pulling everyone in |
| Three words | Hug the drain |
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
   - Strength at distance `d` from the hole's centre: `PullRim` (0.12) at the wall (`d` 2000), rising to `PullLip` (0.40) at the hole's edge (`d` 200), along `(1 - t)^2` where `t` = (`d` - 200) / 1800. It rises sharply near the hole.
   - Direction: inward, plus a sideways swirl of `SwirlRatio` (0.5) times the inward part, clockwise seen from above.
   - The total is capped at `PullMax` (0.7), so a ball pressing straight out always escapes.
3. **The pull rises.** Every `StageSeconds` (15 s) both `PullRim` and `PullLip` rise by `PullStep` (0.06): lip 0.40, 0.46, 0.52, 0.58.
4. **The swirl reverses** at `ReverseAt` (30 s).
5. **Rings pay.** Every 1 s the host pays each ball by the horizontal distance of its centre from the hole's centre:
   - lip ring, `d` under `LipRadius` (550): `PayLip` (4);
   - middle ring, `d` under `MidRadius` (1200): `PayMid` (2);
   - rim ring, the rest: `PayRim` (1).

   A ball that is sinking or sunk is paid nothing.
6. **Sinking.** A ball whose centre drops `SinkDepth` (100) below the floor within `SinkRange` (300) of the hole's centre is sunk:
   - it loses `SinkLoss` (5) points, never below 0;
   - if another ball bumped it within the last `CreditSeconds` (3), that ball scores `SinkBonus` (3);
   - it is fired out of the chimney as a glowing ember and lands on the rim; its new ball appears on the free rim marker furthest from other balls, `SinkSeconds` (3) after it sank.
7. **Bumps.** The shared bounce, `BumpScale` 1.0. An inward bump is the attack: the pull finishes the job.
8. **The last 10 s:** at `WideAt` (50 s) the lip ring widens to `LipRadiusWide` (900). More of the floor pays 4, and the pull there is already strong.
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
| 50 s | The lip ring widens. Shout "THE LIP GROWS!" |
| 60 s | Results by score |

No finale camera: the score is spread over the whole minute, so no single moment decides it.

## Tuning

All on `BP_MG_Meltdown_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `PullRim`, `PullLip` | 0.12, 0.40 | Make the lip a gamble (if everyone farms it) | Make it a safe living (if it feels like luck) |
| `PullStep` | 0.06 | Make the end harder | Keep the end like the start |
| `PullMax` | 0.7 | | Guarantee escape at the end |
| `SwirlRatio` | 0.5 | More sideways chaos | A plain inward drag |
| `StageSeconds`, `ReverseAt`, `WideAt` | 15, 30, 50 | | |
| `PayLip`, `PayMid`, `PayRim` | 4, 2, 1 | `PayLip`: pull balls onto the lip | `PayRim`: push everyone in |
| `LipRadius`, `MidRadius`, `LipRadiusWide` | 550, 1200, 900 | Widen a paying ring | Narrow it |
| `SinkLoss` | 5 | Punish drifting and careless lip play | Protect brave players |
| `SinkBonus`, `CreditSeconds` | 3, 3 | Reward attackers | Calm the shoving |
| `SinkSeconds` | 3 | | Get sunk balls back sooner |
| `SinkRange`, `SinkDepth` | 300, 100 | | |

`maxRollSpeed`, `BoostPower` and the rest are on the controller (see [Controls](#controls)).

## Player counts

| Players | Lip ring | Notes |
|---|---|---|
| 2 | 550 | A duel on the lip: whoever bumps first. No AI |
| 3 to 4 | 550 | Room for everyone on the lip; the fight is about bumps, not space |
| 5 to 8 | 550 | The lip holds about 8 balls shoulder to shoulder, so it is always crowded |
| 9 to 12 | 550 | Crowded from the start; a sunk ball lands among others. Set `ViewScale` 1.2. If 12 is a blur, try `LipRadius` 650 from `PlayersAtStart` 9 (the head-count scaling piece) |

The lip ring (550 to 200) is about 82 m² of floor; at about 2 m² per ball it seats 40, but balls pressing out against the pull spread thin round the outer half, so about 8 to 10 fit where it pays.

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
- **Swirl:** a spiral of bright slag streaks, a flat mesh 1 cm above the floor, rotated on every machine from the server clock at a rate that matches the swirl's direction and strength. Visual only, no collision.
- **Chimney:** a 14 m stack outside the wall at 45 degrees. A sunk ball's ember shoots from its top.
- **Spawn markers:** 12 on a circle of radius 1700, 92 above the floor, at least 200 apart.
- **Rim jump check:** none needed; jump is off.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_Meltdown_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `FloorZ`, `HoleCentre`; `LastBumper` and `LastBumpAt` maps (victim to bumper); `StageTick` (1 s), `SinkTick` (0.05 s), `Sink(Ball)`, `OnBump` override, `PlayerFell` override (calls `Sink`), `RespawnBall` override (rim marker furthest from others), `ResetArena`; uses the zone pay helper for the rings; game-state class `BP_MD_GS`, controller `BP_MD_PC`, pawn `BP_MD_Ball` |
| `BP_MD_GS` | `BP_Minigame_GS` | Replicated: `PullRimNow`, `PullLipNow`, `SwirlSign` (1 or -1), `LipRadiusNow`, `HoleCentre`. Overrides `GetPull(Ball)` (the pull piece) |
| `BP_MD_PC` | `BP_Minigame_PC` | Movement defaults, `bUsePull` on; creates `WBP_MD_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_MD_Ball` | `BP_Character` | Replicated `bSinking` (hides the ball and its name while the ember flies); heat glow from distance to the hole, worked out on each machine |
| `BP_MD_Ember` | Actor, replicated, life 3 s | `BallIndex`, `StartPos` (chimney top), `EndPos` (landing marker), `StartTime` (expose on spawn). Every machine moves it on an arc from the server clock; visual only |
| `BP_MD_Swirl` | Actor, placed | The swirl mesh; turns from the server clock and `SwirlSign` on every machine |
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
- `Tagline` "Hug the drain".
- `HowToPlay` "Hug the drain, don't sink!" (26 characters).
- `ControlHints`: move, boost.
- `AccentColour` molten orange (1.0, 0.35, 0.05).
- `Icon`: an orange spiral round a dark hole.

**How-to card:** the shared card, with the boost row only (`bCanJump` off hides jump).

**HUD (`WBP_MD_HUD`, over the shared HUD):**

- **Your ring chip**, beside your score: a `WBP_Pill` with "+4 a second" on hot orange, "+2 a second" on crust amber, "+1 a second" on Slate; a 6% pop when it changes. While sinking it reads "SUNK" on dark red.
- **Pull meter**, top centre under the clock: a `WBP_Pill` bar with four notches, filled to the current stage, with a `WBP_Badge` beside it showing a swirl glyph that faces the swirl's direction (mirrored at 30 s).
  - The glyph is `T_UI_SwirlGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Heat glow on balls:** a ball's rim glows orange in proportion to how close it is to the hole. It shows danger on the ball itself, readable at 12.
- **Numbers:** a white "+3" over the ball that earned a sink bonus, and a red "-5" over the sunk ball as it drops.
- **Your ball:** the follow camera keeps it in the middle, so no ring is needed.

**Per-player pops:**

- For the sunk player: "SUNK! -5" (red).
- For the credited bumper: "+3 SENT DOWN" (gold).

**Shouts** (one at a time, global moments only): "HOTTER!" at 15 and 45 s, "REVERSE!" at 30 s, "THE LIP GROWS!" at 50 s. Hold each one 0.2 s after a stage change in case a sink callout would land in the same frame; sinks use pops, never `Shout`.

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
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; pull as owner input built; zone pay Distance mode built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from the pull, sinks or respawns
- [ ] HUD mock-up picked; HUD, heat glow, ember camera and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is `SinkLoss` needed, or does the time lost to a sink (about 3 s plus the roll back in) punish enough?
- Should the swirl reverse be telegraphed (a gear clank 2 s ahead), or is the surprise the fun?
- Does the downhill push `BP_Character` adds on slopes pull balls into the hole off the collar harder than intended?
- Don't schedule Meltdown next to Sumo in a playlist: it is Sumo turned inside out. Nothing enforces playlist order yet.

## Playtest notes

None yet.
