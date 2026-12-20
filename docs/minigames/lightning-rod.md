# Lightning Rod

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#1-lightning-rod); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | The higher you are the faster you score, but every bolt hits whoever is highest |
| Three words | Don't be highest |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | S. No new tech; first user of the fun log, per-player pop and zone pay helper |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/LightningRod` |
| Theme | Storm clouds: a domed cloud summit under a black thunderhead, purple sky, gold sparks |

## Rules

1. Balls start spread round the base ring (12 `BP_MinigameSpawn` markers).
2. **Height pays.** Every 1 s the host pays each ball by the height of its centre above the base floor:
   - below `BandMidZ` (200): 0;
   - from `BandMidZ` up: `PayMid` (1);
   - from `BandTopZ` (545) up: `PayTop` (4). That is the gold cap of the dome, from 2.2 m above the dome's base.

   An airborne ball is paid by its height at the tick, so a jump counts.
3. **The storm cycle:**
   - Charge (`ChargeSeconds`, 5 s): the cloud crackles louder. The current rod is always the highest ball and is marked live.
   - Hold: a random 0 to `HoldMax` (1.5) seconds.
   - Strike: a bolt hits the rod(s) at that instant.
   - Rest: `RestSeconds` (2) of quiet, then charge again.
4. **Who is the rod:** the highest ball centre among balls that aren't immune. If two are within 15 cm, the one with the higher score is the rod.
5. **Bolts per strike** = ceil(`PlayersAtStart` / `PlayersPerBolt`), with `PlayersPerBolt` 4: one bolt for 2 to 4 players, two for 5 to 8, three for 9 to 12. With more than one bolt, the top N balls are all rods.
6. **A struck ball:**
   - is launched outward from `ArenaCentre` (`StrikeOut` 1600 horizontal, `StrikeUp` 600 up);
   - loses floor(score x `LossFraction`), with `LossFraction` 0.333;
   - is immune for `ImmuneSeconds` (2): it can't be the rod and shimmers white.

   A ball on 0 points still gets launched.
7. **Sparks:** the lost points scatter as up to `SparkMax` (8) sparks. Each is worth loss / count, rounded down, with the remainder in the first spark.
   - They fly outward and downhill on arcs that land 300 to 900 from the strike.
   - They last `SparkLife` (10 s). Any ball within 80 collects one, including the struck ball.
   - A spark that would land off the arena lands at the base wall instead.
8. **The last 15 s:**
   - From `FastLeft` (15 s left, 45 s in a 60 s round) the cycle is 3 s (2 s charge, no hold, 1 s rest), and every strike adds one bolt (top 2 with one base bolt).
   - From `ThreeLeft` (8 s left) every strike adds two bolts.
   - At `FinalLeft` (3 s left), the final strike: balls freeze, the finale camera swoops to the dome (`FinalePoint`), and the bolts land 1.2 s in. Penalties apply. `bFinale` is cleared 0.5 s before the end and the Timer ends the game at zero.

   All three read the time left, so the dev menu's CLOCK TO 10 SECONDS still reaches the finale.
9. **Nobody falls out.** The base ring is walled with invisible Pawn-only walls (800 high). There is no fall zone.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the dome; the first crackle starts during the countdown, so the sound is learned before play |
| 0 to 5 s | Everyone climbs. The first charge ends around 5 to 6.5 s. The first strike teaches the rule |
| 5 to 45 s | About 5 cycles of 8 s. Shoving on the dome, sparks rolling downhill, struck balls climbing back |
| 45 s | Shout "MORE BOLTS!"; the music switches to its intense version |
| 45 to 57 s | A strike every 3 s on the top 2, then top 3 |
| 57 s | "FINAL STRIKE!" Finale camera, slow bolt, penalties |
| 60 s | Results by score |

## Tuning

All on `BP_MG_LightningRod_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `PayMid` | 1 | Make the middle a safe living | Push everyone up |
| `PayTop` | 4 | Pull more balls onto the dome (if they hover below) | Calm the dome fight |
| `BandMidZ`, `BandTopZ` | 200, 545 | Shrink the paying area | Widen it |
| `ChargeSeconds` | 5 | Give more time to read the rod | Raise tension |
| `HoldMax` | 1.5 | Make the exact moment less readable | Make it predictable |
| `RestSeconds` | 2 | Longer reward on the dome after a strike | More strikes |
| `LossFraction` | 0.333 | Hurt leaders more | Protect leaders |
| `SparkMax`, `SparkLife` | 8, 10 s | More comeback | Less chasing downhill |
| `ImmuneSeconds` | 2 | Protect struck balls | |
| `PlayersPerBolt` | 4 | Fewer bolts | More bolts |
| `StrikeOut`, `StrikeUp` | 1600, 600 | Longer climb back | Quicker return |
| `FastLeft`, `ThreeLeft`, `FinalLeft` | 15, 8, 3 s left | Longer frantic ending | Shorter one |

## Player counts

| Players | Bolts | Dome | Notes |
|---|---|---|---|
| 2 | 1 | Small | A duel of sitting just under your rival. No AI |
| 3 to 4 | 1 | Small | One rod, constant shoving for second |
| 5 to 8 | 2 | Small | Two rods: the dome is never safe |
| 9 to 12 | 3 | Large (`BP_ArenaExtension`, `MinPlayers` 9) | Several fights for second highest |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_LR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Ramps must be quick to climb back up |
| `JumpZ` | 0 (keep 700) | A jump reaches about 250 high: enough to make you the rod from the terrace, which is the point |
| `bCanBoost` | on, "BOOST" | Rams on the dome and fast climbs |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0. Lower it to 0.8 if the dome can't be held at all.

## Arena

Units are cm, relative to the base floor (`FloorZ`; put the floor at z 2000 like the template so the sky and lighting carry over). `ArenaCentre` is the dome's centre at floor height. `ViewScale` 1.3.

```
          side view (not to scale)
                    ___dome top (z 550, band x4)___
                 __/                               \__
   terrace _____/  dome rim r 700, z 300             \_____ terrace
  (z 300, x1)                                               (r 700 to 1300)
  ramp /                                                      \ ramp
______/  base ring r 1300 to 2540, z 0, pays 0                 \______
|wall                                                                wall|
```

- **Base ring:** flat floor out to radius 2540, with invisible Pawn-only walls at 2540; the floor mesh and its puffy lip run on to 2600 as scenery. Spawn markers on a circle of radius 2300 at 15, 45, 75 degrees and so on (clear of the ramps), 92 above the floor.
- **Terrace:** a solid cloud plateau of radius 1300, 300 high, with steep cloud sides. Its top ring (700 to 1300) is the x1 band; the dome covers the rest.
  - Climbed by four ramps, 400 wide with a 300 rise over 800 (21 degrees), at 0, 90, 180 and 270 degrees. Each runs from radius 2100 up to the terrace edge, leaving 440 to roll round behind it.
  - Four 150-high step blocks halfway between them give a jump route.
- **Dome:** a spherical cap on the terrace's inner edge: base radius 700, height 250, sphere radius 1105. The rim slope is 39 degrees (walkable, but hard to stop on), and the top is flatter.
  - The x4 band (ball centre 545 up) is the gold cap above 220, a disc 512 across (radius 256): room for about 4 to 5 balls jostling. The large dome's gold cap has a radius of 322.
  - Large dome for 9 to 12 players: base radius 900, same height. It swaps in by `BP_ArenaExtension` (`Extension` / `NoExtension` tags).
- **Thunderhead:** a dark cloud ring 3500 up with an open eye about 1200 in radius over the dome, so the intro sweep has open sky. Check with captures along the intro path.
- **Bands are painted** on the floor so a new player reads them: base lilac-grey, terrace pale blue, dome top gold.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LightningRod_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StormPhase`, `PhaseEndsAt`, `FloorZ`; `PayTick` (1 s), `StormTick` (0.05 s), `PickRods`, `Strike(Ball)`, `SpawnSparks(Location, Total)`, `SparkTick` (0.1 s), `StartFinale`, `FinaleEnd`, `ResetArena`; game-state class `BP_LR_GS`, controller `BP_LR_PC`, pawn `BP_LR_Ball` |
| `BP_LR_GS` | `BP_Minigame_GS` | Replicated: `Rods` (array of player states), `StormCharge` (0 to 1), `StormPhase`, `BoltCount` |
| `BP_LR_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_LR_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_LR_Ball` | `BP_Character` | Replicated `ImmuneUntil`. `RodMarker` component shown on every machine when its player state is in `Rods`; immune shimmer from `ImmuneUntil` |
| `BP_LR_Spark` | Actor, replicated | `Value`, `StartPos`, `EndPos`, `StartTime` (expose on spawn). Every machine moves it along the arc from the server clock; the host collects |
| `BP_LR_Bolt` | Actor, replicated, life 0.6 s | Bolt mesh from the cloud to the target, a flash light, camera shake for the struck player; visual only |
| `WBP_LR_HUD` | UserWidget | See UI |
| `DA_MG_LightningRod` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces first needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `strike` (value = points lost), `spark` (value = points), `rod` (who is rod when the strike lands), `band` (once a second: 0, 1 or 2).
- **Per-player pop**, for "STRUCK! -12" and "+3".
- **Zone pay helper**, `BP_MGModule_ZonePay`. Mode Height, with bands as an array of (`MinZ`, `Pay`). This game is its first user.

## Networking

- The host decides height, rods, strikes, pay and sparks. Nothing is judged on a client.
- The strike launch uses `LaunchCharacter` through the shared launch path, so `TrustUntil` covers it. Count corrections at 150 ms.
- Sparks don't replicate movement: every machine computes the arc from `StartPos`, `EndPos` and `StartTime` against `GetServerWorldTimeSeconds`.
- `Rods` and `StormCharge` replicate on the game state; the marker and HUD read them. Call `ForceNetUpdate` on the game state at each strike.

## UI

**Definition:**

- `DisplayName` LIGHTNING ROD.
- `Tagline` "Don't be highest".
- `HowToPlay` "Climb high, dodge the bolt!" (27 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` storm purple (0.45, 0.25, 0.85).
- `Icon`: a gold bolt over a dome.

**How-to card:** the shared card, with jump and boost rows.

**HUD (`WBP_LR_HUD`, over the shared HUD):**

- **Storm meter**, top centre under the clock: a `WBP_Pill` bar (pink fill, dark outline) that fills over the charge and flashes white at the strike. A `WBP_Badge` beside it shows the bolt count with a bolt glyph.
  - The glyph is `T_UI_BoltGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Your band chip**, beside your score:
  - "+4 a second" on gold, "+1 a second" on pale blue, "+0" on Slate;
  - a 6% pop when it changes.
- **Rod warning:** while you are a rod during a charge, a big pink headline "YOU'RE THE ROD!" with a white outline, pulsing with the crackle.
  - It shows at most once per charge and is hidden while immune.
  - It is the single most important element: a strike must never surprise the player it hits.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Rod marker** (`SM_Storm_RodMarker`, on every machine): a gold bolt spinning 120 cm over each rod ball, with a crackling gold ring under it. It is shape plus colour, readable for colour-blind players.
- **Immune shimmer:** the ball's material flashes white at 6 Hz.
- **Numbers:** a red "-12" rises over a struck ball, and a white "+3" over a spark collector.

**Per-player pops:**

- For the struck player: "STRUCK! -12" (red).
- For a spark collector: "+3 SPARK" (gold).

**Shouts** (one at a time, so only for global moments): "MORE BOLTS!" at 45 s, "FINAL STRIKE!" at 57 s.

**Camera:** the default follow camera. The struck player gets a short camera shake (`BP_BombShake` style, smaller).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/storm.py`; import with `Tools/lightning_rod_import.py`; map with `Tools/lightning_rod_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Storm_Base` | Disc, radius 26 m (past the 25.4 m wall), 1.1 m thick, puffy cloud lip; lilac `BandLow` ring from 13 to 24.9 m. Origin at the centre of the top | `Cloud` (`MI_Kit_StormCloud`), `BandLow` (`MI_Kit_StormBandLow`) | One convex 24-sided prism |
| `SM_Storm_Terrace` | Solid plateau, radius 13 m, 3 m high, lumpy cloud sides, flat top (`BandMid` from 7 to 13 m). Origin at the floor centre | `Cloud`, `BandMid` (`MI_Kit_StormBandMid`) | One convex 24-sided prism |
| `SM_Storm_Ramp` | 4 m wide, rising 3 m over 8 m; built rising toward Blender -Y so it rises along Unreal +Y (FBX Y flip). Origin at the low end, centre | `Cloud`, `BandMid` on the upper half | One wedge hull |
| `SM_Storm_Step` | 3 x 3 m, 1.5 m high puff block. Origin at the foot | `Cloud` | Box |
| `SM_Storm_Dome` | Spherical cap, base radius 7 m, height 2.5 m (sphere radius 11.05 m), about 24 coarse facets round. Origin at the base centre | `BandMid` below 1.25 m, `BandTop` (`MI_Kit_Gold`) above | One convex hull |
| `SM_Storm_DomeLarge` | The same with a 9 m base radius | Same | One convex hull |
| `SM_Storm_Thunderhead` | Two rings of wide, flat, overlapping puffs: open eye about 12 m in radius, out to about 51 m, 9 m thick. Origin at its centre | `CloudDark` (`MI_Kit_StormCloudDark`) | None |
| `SM_Storm_Bolt` | Tapered square tube along a zig-zag, 1 m tall along Z, scaled on Z to length. Origin at the bottom | `Bolt` (`MI_Kit_StormBolt`, emissive) | None |
| `SM_Storm_RodMarker` | Bolt glyph prism, 0.6 m tall, 0.12 m thick. Origin at the centre | `Bolt` | None |
| `SM_Storm_Spark` | Four-point star, 0.35 m across. Origin at the centre | `Bolt` | None |
| `SM_Storm_Pylon` | Copper lightning rod on a cloud puff, 4 m tall, scenery round the base wall (6 of them). Origin at the foot | `MI_Kit_Copper`, `Cloud` | None (the wall blocks) |

**Built 20 December 2026** (first pass, not yet imported or seen in Unreal):

- `Tools/blender/assets/storm.py` builds all eleven pieces, in 16 to 2,500 triangles each.
- They are exported to `Imports/Meshes/Kit` and listed in `manifest.json`.
- Workbench previews are in `Imports/Previews/storm`.
- `Tools/lightning_rod_import.py` makes the materials and imports the meshes. It hasn't been run.
- Rebuild with `blender --background --python Tools/blender/build_kit.py -- storm`.
- Preview with `Tools/blender/preview_kit.py -- storm`.

**Olympus look (20 December 2026).** Richard liked the game but not the storm-cloud scenery, and picked a marble and gold sky temple. The map now uses it; the storm arena pieces stay in the kit, unused.

- `Tools/blender/assets/olympus.py` builds 18 `SM_Olympus_*` pieces. The walkable ones (base, terrace, ramp, step, two domes) keep the storm pieces' sizes and origins, so the height bands and this spec's Arena numbers still hold.
- `Tools/lightning_rod_import.py` (`await import_olympus()`) makes 11 `MI_Kit_Olympus*` materials and imports the meshes. `Tools/lightning_rod_build.py` builds the map. `Tools/blender/olympus_scene.py` renders the set assembled in Blender for review; the map's rim layout has since moved on from it.
- Still used from the storm set: `SM_Storm_Thunderhead`, `SM_Storm_Bolt`, `SM_Storm_RodMarker`, `SM_Storm_Spark`, `MI_Kit_StormBandMid` (the x1 blue).
- Tested by script only: a three-player round after the rebuild gave 41, 40 and 34 points, 8 leader changes and no errors.

What was learned:

- **Complex collision means no real stairs.** Every piece a ball touches uses its visual mesh as collision (Richard's rule), so steps would shake a rolling ball. The ramps are smooth and striped to look like treads, with stepped blocks beside them that never rise above the surface.
- **Floor decoration is a separate mesh with no collision.** The Greek key band (`SM_Olympus_Meander`) lies 2 cm above the floor.
- **Nothing stands between a spawn and a ramp.** Arches over the ramp feet looked right in the concept, but the scripted players caught on the pillars and scores fell from about 40 to 17, 4 and 2. The arches now stand on the parapet behind each ramp, outside the wall.
- **Colour still means score.** Gold on a walkable face is only the x4 cap; gold trim is on edges and vertical faces. The dome's sunburst is two golds inside the exact x4 radius.
- **A parapet gives the invisible wall a shape.** The base mesh carries a ring of low blocks from 25.45 m out, and the floor is turned 5 degrees so a tall block sits on each ramp axis.
- **Check a set under real light before importing.** Workbench previews showed white clouds as grey boulders; a Cycles render on the CPU (about 35 seconds a frame) showed the true look.
- **Clouds need glow in Unreal.** With the cel-shaded kit material their shaded sides went grey and violet until the cloud instances got emissive strength 0.55 and 0.35.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_StormCloud` | Pale lilac white (0.82, 0.8, 0.92) | `Variation` 0.15, `VariationScale` 300 |
| `MI_Kit_StormCloudDark` | Deep purple (0.08, 0.05, 0.14) | Emissive 0.15 so it reads |
| `MI_Kit_StormBandLow` | Lilac grey (0.5, 0.48, 0.6) | |
| `MI_Kit_StormBandMid` | Pale blue (0.45, 0.65, 0.95) | |
| `MI_Kit_StormBolt` | Gold (1.0, 0.8, 0.2) | Emissive strength 4, green kept below red so it doesn't clip white |

**Map** (`Tools/lightning_rod_build.py`, safe to rerun):

- base, terrace, four ramps, four steps, both domes tagged `NoExtension` / `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- the thunderhead at z +3500, six pylons;
- invisible walls (a ring of 24 boxes, Pawn only, 800 high), 12 spawn markers;
- a purple sky, and a low warm sun under the cloud.

Add a `Gallery/Storm` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Storm_Crackle` | New, about 2 s, loopable | Plays during the charge, with volume and pitch rising with `StormCharge`. It is the warning; it must be heard |
| `S_Storm_Thunder` | New | The strike: a sharp crack, then a rumble |
| `S_Storm_Spark` | New | Spark pickup: a short bright chime, pitch rising with value |
| `S_Storm_Wind` | New, 20 s loop | Ambient |
| `S_Music_Storm`, `S_Music_StormIntense` | New, 38 s loops | Music; intense from 45 s |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_storm_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Players fight for the dome rather than hovering on the terrace.
2. A struck player knew they were the rod before the bolt hit.
3. Sparks give the players below a real comeback.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Hover ratio (seconds on the terrace / seconds on the dome, players trying) | Under 2 | Over 3: raise `PayTop` or shrink the terrace pay |
| Strikes on the same player (4+ players) | Spread | One player over 60% of strikes: the rule is punishing skill, not greed |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |
| Share of sparks picked up by players who weren't struck | Over 50% | Under 25%: sparks fly too short or too far |

**Lazy tests:**

- STAND STILL at the base: last on 0.
- A ball that sits on the terrace and never climbs mustn't beat one that plays the dome (check with the host doing each in turn).
- Jumping constantly on the dome must lose: it makes you the rod.

**Kill criteria:** after two rounds of tuning (`PayTop` 3 to 6, `LossFraction` 0.25 to 0.5), either the lobby still hovers (ratio over 3), or players can't say who the rod is in a screenshot taken 1 s before a strike. Then rework (try a slippery dome with the pull helper) or drop the game.

**Script scenario:** `Tools/mp_test/lightning_round.py`, with 3 windows.

1. Move the host's ball to the dome top and a client to the terrace.
2. Wait for a strike.
3. Check:
   - the host is the rod on both machines;
   - its score lost a third;
   - the same number of sparks exists on every machine;
   - a client that rolls onto a spark scores it on every machine.
4. Repeat at 150 ms of lag and count `Server: Error for` lines during the strike launch (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Lightning Rod to the board with Tools/board.py (status Ready to build, priority High,
pitch "Don't be highest"). In its body link docs/minigames/lightning-rod.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Lightning Rod grey-box from docs/minigames/lightning-rod.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("LightningRod", "LIGHTNING ROD", modules ["Score", "Timer"]).
- Build the arena from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section
  (dome as a scaled sphere half, terrace as a ring of slabs), with invisible walls and 12 spawn markers,
  from a rerunnable Tools/lightning_rod_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_LR_GS,
  BP_LR_PC, BP_LR_Ball, BP_LR_Spark and BP_LR_Bolt (cube placeholders).
- Build the shared fun log (FunLog on BP_Minigame_GM, bFunLog, Tools/fun_report.py), the zone pay helper
  module (Height mode) and PlayersAtStart (head-count scaling, specified in docs/minigames/high-and-dry.md)
  as the playbook describes, and use them here.
- Use only the shared HUD plus a plain text "YOU'RE THE ROD!" for now.
- Fill DA_MG_LightningRod and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting a
play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Lightning Rod (docs/minigames/lightning-rod.md, Networking and Fun test sections). Write
Tools/mp_test/lightning_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every strike, score and spark from the client side as well as the host. Fix what fails, then record
results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Lightning Rod HUD from the UI section of docs/minigames/lightning-rod.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the storm meter,
band chip and rod warning, shown over a screenshot of the grey-box at 8 balls, and stop for me to pick.
After I pick: build WBP_LR_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour),
draw T_UI_BoltGlyph with Tools/action_icons.py, build the shared per-player pop (playbook), and the rod
marker and numbers over balls. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Lightning Rod art from the Art section of docs/minigames/lightning-rod.md, following docs/art-kit.md.
Write Tools/blender/assets/storm.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/lightning_rod_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Storm group to KitGallery. Show me captures of each piece in the lit gallery before placing them.
After I approve, switch Tools/lightning_rod_build.py from grey-box to the real pieces, set the sky and lighting,
and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Lightning Rod sounds from the Sound section of docs/minigames/lightning-rod.md with a new
Tools/audio/make_storm_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: crackle volume and pitch from StormCharge, thunder on each strike, the spark chime, and the
intense music from 45 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Lightning Rod has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; fun log and zone pay helper built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from strikes
- [ ] HUD mock-up picked; HUD, rod marker and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should the dome be slippery (a pull toward the rim from the pull helper) so staying up takes work? Only if playtests show balls parking on top.
- Does the Score module share places on a tie?
- Is three bolts at 12 enough, or does the dome need a fourth?

## Playtest notes

None yet.
