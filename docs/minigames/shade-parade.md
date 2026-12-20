# Shade Parade

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#6-shade-parade); build with the [playbook](README.md).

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
2. **Shadows.** `ShadeCount` parasols glide over the square, each on its own closed loop of cable, at `ShadeSpeed` (420, about two thirds of rolling speed). Each casts a round shadow of radius `ShadeRadius` (450) straight down, with a bullseye of radius `BullseyeRadius` (150) painted in the middle.
   - `ShadeCount` = ceil(players / `PlayersPerShade`), with `PlayersPerShade` 3, at most 4: 1 shadow for 2 or 3 players, 2 for 4 to 6, 3 for 7 to 9, 4 for 10 to 12.
   - Players are counted once, in `StartMatch` (`PlayersAtStart`, the head-count scaling piece). A player leaving doesn't fold a parasol.
3. **Shade pays.** Every `PayEvery` (0.5 s) the host ranks, for each shadow, the balls whose centres are inside it by flat distance to its centre, and pays `RankPay` (6, 3, 1) to the nearest three. Everyone else in that shadow, and everyone in the sun, gets 0. A ball under two overlapping shadows is ranked in each.
4. **Rams.** The shared bounce, `BumpScale` 1.0. The aggressor advantage means a boosted ram knocks the sitter out of the middle and the rammer mostly keeps the spot. No extra code.
5. **Dust devils.** From `DevilFirst` (10 s), every `DevilEvery` (9 s):
   - The host picks a random active shadow and the point its centre will reach in `DevilLead` (2.5 s).
   - A telegraph (the telegraph kit: a ground ring shrinking over 2 s, a whistle) marks the point.
   - The devil then spins there for `DevilLife` (3 s). Any ball whose centre comes within `DevilRadius` (160) is launched up `DevilUp` (900) and out `DevilOut` (500), once per devil.

   The shadow passes over the devil, so whoever holds the middle must step aside or be thrown.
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
| `DevilFirst`, `DevilEvery`, `DevilLead`, `DevilLife` | 10, 9, 2.5, 3 s | `DevilEvery`: fewer devils | More chaos in the middle |
| `DevilRadius`, `DevilUp`, `DevilOut` | 160, 900, 500 | Punish the sitter more | Gentler |
| `FoldAt`, `FoldEvery`, `BullseyeAt` | 55, 3, 61 s | | |

## Player counts

| Players | Shadows | At the end | Notes |
|---|---|---|---|
| 2 | 1 | 1, bullseye only | A duel for the middle of one shadow; the second ball still earns 3. No AI |
| 3 to 4 | 1 to 2 | 1 | 3 players share one shadow; at 4 there are two, so a player can hold one alone until someone comes |
| 5 to 8 | 2 to 3 | 1 or 2 | The fold at 55 s forces everyone together |
| 9 to 12 | 3 to 4 | 2 | Two finals of up to six each. `ViewScale` 1.2 |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building.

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
- **Shadows are painted** discs on the floor, not engine shadows (the parasols cast none), so they are crisp, cool blue and easy to read against the sun-baked stone.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_ShadeParade_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StartMatch` override (picks the loops from `PlayersAtStart`); `DevilTick`, `DevilHitTick` (0.05 s), `StartFold`, `FoldNext`, `StartBullseye`, `ResetArena`; sets the zone pay helper's `Centres` each pay tick; game-state class `BP_SP_GS`, controller `BP_SP_PC`, pawn `BP_Character` |
| `BP_SP_GS` | `BP_Minigame_GS` | Replicated: `RoundStartTime`, `bBullseyeOnly`; `ShadeCentre(Index, Time)` (pure, from the loops and the server clock) |
| `BP_SP_Parasol` | Actor, placed (4) | A spline (the loop), `LoopIndex`, `Speed`, `Phase`; replicated `bActive`, `FoldAt`. Every machine places the canopy and the shadow disc from the server clock; folds by scaling the canopy on a timeline from `FoldAt` |
| `BP_SP_Devil` | Actor, replicated | `StartTime` (expose on spawn). Spins and fades on every machine; visual only. The host's `DevilHitTick` does the launching |
| `BP_SP_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_SP_HUD` when play starts (`AddToPlayerScreen`) |
| `WBP_SP_HUD` | UserWidget | See UI |
| `DA_MG_ShadeParade` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `rank` (twice a second per shadow: value = how many balls were inside), `devil` (value = balls thrown), `fold`, `switch` (a ball that was ranked under one shadow is ranked under another).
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
- **Parasols and shadows replicate nothing per frame.** Every machine poses them from the loop, `Speed`, `Phase` and `GetServerWorldTimeSeconds` - `RoundStartTime`. A fold is a replicated `FoldAt` time.
- **Ranking a moving target under lag:** see the zone pay helper's lag allowance above. Check it in stage 2: a client at 150 ms sitting dead in the middle of a moving shadow (by its own screen) must be ranked first against a host ball 40 cm off centre.
- **Devil launches** use `LaunchCharacter` through the shared launch path, so `TrustUntil` covers them.
- **Corrections test at 150 ms:** a client following a shadow for 10 s, rammed out of the middle by the host's boost, and thrown by a devil. Count `Server: Error for` lines (the pass mark is 0).

## UI

**Definition:**

- `DisplayName` SHADE PARADE.
- `Tagline` "Chase the shade".
- `HowToPlay` "Hold the middle of the shade" (28 characters).
- `ControlHints`: move, boost.
- `AccentColour` saffron (1.0, 0.62, 0.1).
- `Icon`: a striped parasol over a blue disc.

**How-to card:** the shared card, with the boost row only.

**HUD (`WBP_SP_HUD`, over the shared HUD):**

- **Your shade chip**, beside your score: a `WBP_Pill` reading "+6", "+3" or "+1" on gold, pale blue or Slate, or "IN THE SUN" on hot orange when you aren't paid; a 6% pop on each change.
- **Fold warning:** from 53 s, a small parasol badge row under the clock (`WBP_Badge` per active parasol, saffron), each greying out as its parasol folds.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Shadow discs:** cool blue with three rings and a bullseye, readable from the follow camera. The rim turns red and flashes for 2 s before a fold; the bullseye turns gold at 61 s.
- **Leader star:** a small gold star (`SM_Bazaar_Star`) spins 90 cm over the ball ranked first in each shadow, on every machine, from a replicated `ShadeRank` on the player state. Shape plus colour, so it reads for colour-blind players.
- **Devil telegraph:** the telegraph kit's shrinking ring, red, under the devil's spot.
- **Numbers:** a white "+6" over a ball when its rank changes to first, not every pay tick (twice a second would flood the screen).

**Per-player pops:**

- "+6 SHADE!" (gold) the first time you're ranked first under a shadow after being outside.
- "THROWN!" (red) when a devil launches you.

**Shouts** (one at a time, global moments only): "PARASOLS CLOSING!" at 55 s, "BULLSEYE ONLY!" at 61 s.

**Camera:** the default follow camera; the parasols are high enough not to block it. Check from a ball under a parasol that the canopy doesn't fill the view; if it does, hide the canopy for the local camera below 900 (a local fade, not a collision change).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/bazaar.py`; import with `Tools/kit_import.py` (`await import_kit("bazaar")`); map with `Tools/shade_parade_build.py`.

**Made on 20 December 2026** (first pass, in `KitGallery` as `Gallery/Bazaar`; not reviewed by Richard, not on a map). What differs from the table below:

- **Not made, use what exists:** the stall is `SM_Desert_Stall` at about 1.2 and the rug is `SM_Desert_Rug_Flat`, so `MI_Kit_BazaarRug` was not made.
- **The planter is two meshes** at the same origin: `SM_Bazaar_Planter` (the tub, filled with a low soil mound, collides with its visual mesh) and `SM_Bazaar_PlanterPalm` (no collision). The floor also collides with its visual mesh; its top is one flat plane with the grout drawn flush.
- **The shade disc has a fourth slot, `Rim`** (the outer band), so a parasol about to fold can turn its rim red. `Eye` is the dot and the 1.5 m ring together. Lay the disc 1 cm above the floor. The blue reads at once on the cream stone in the gallery.
- **The parasol's origin is the point on the cable**; the trolley wheel rides just above it, the canopy's rim hangs 2.1 m below and the pole ends 3 m below. With cables at the masts' pulleys (8.7 m) the rim is 6.6 m up, not the 7 m cable height in Arena: pick one.
- The dust devil is a funnel (narrow waist, wider hollow top) with three ribbons; its dust skirt is 1.6 m across. The star stands upright, so spin it about Z.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Bazaar_Floor` | Square, 46 x 46 m (past the 44 m walls), 1 m thick, big flagstones with shallow bevels. Origin at the centre of the top | `Stone` (`MI_Kit_BazaarStone`), `Grout` (`MI_Kit_Grout`) | One flat box |
| `SM_Bazaar_Shade` | Flat disc, radius 4.5 m, 2 cm thick, one-sided top: rings at 4.5, 3 and 1.5 m, bullseye dot. Origin at the centre | `Shade` (`MI_Kit_BazaarShade`), `Ring` (`MI_Kit_BazaarShadeRing`), `Eye` (`MI_Kit_BazaarShadeRing`, swapped to `MI_Kit_Gold` at 61 s) | None |
| `SM_Bazaar_Parasol` | Canopy 9 m across, eight panels with a scalloped edge, 1.2 m deep, a short pole up to a trolley wheel. Origin at the trolley (hangs below) | `CanvasA` (`MI_Kit_BazaarCanvas`), `CanvasB` (`MI_Kit_Cream`), `Wood` (`MI_Kit_DockWood`) | None |
| `SM_Bazaar_Mast` | Pole 9 m, 0.3 m across, pulley wheel on top. Origin at the foot | `Wood` (`MI_Kit_DockWoodDark`), `Iron` (`MI_Kit_Iron`) | None (the planter blocks) |
| `SM_Bazaar_Planter` | Round stone tub, 2 m across, 0.6 m high, with a small palm. Origin at the foot | `Stone` (`MI_Kit_Clay`), `Leaf` (`MI_Kit_PalmLeaf`), `Trunk` (`MI_Kit_PalmTrunk`) | One 12-sided hull on the tub only |
| `SM_Bazaar_Cable` | Unit cable, 1 m along X, 4 cm thick. Origin at one end; scaled on X between masts | `Rope` (`MI_Kit_Rope`) | None |
| `SM_Bazaar_Devil` | Twisted cone of sand, 1.6 m across at the base, 5 m tall, three loose bands. Origin at the foot | `Dust` (`MI_Kit_BazaarDust`) | None |
| `SM_Bazaar_Star` | Five-point star prism, 0.4 m across, 0.08 m thick. Origin at the centre | `Gold` (`MI_Kit_Gold`) | None |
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

The shadow must contrast with the floor: check in the lit gallery that the blue disc reads at once on the cream stone from the intro camera.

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

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. In `S_Bazaar_Devil` the whistle lasts 2.0 s and the roar 1 s, against a `DevilLead` of 2.5 s and a 3 s devil: start it 0.5 s into the telegraph, or change the script.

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

**Script scenario:** `Tools/mp_test/shade_round.py`, with 3 windows.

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
Tools/mp_test/shade_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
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
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; zone pay Distance mode with lag allowance built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, shadows agree, no corrections from devils or rams
- [ ] HUD mock-up picked; HUD, leader star and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is a cable loop readable from the ground, or should the shadows be painted with an arrow showing which way they move?
- Is "nearest to the centre" too fiddly to read at 12? A fallback is "the ball inside the bullseye longest", which shows on the ball.
- Should being in the sun cost something (a slow tick of heat), or is earning nothing enough?
- Shade Parade is Mole in One's fallback in the build order. If it is built in that slot, the zone pay Distance mode may arrive before Lightning Rod's Height mode; build the module with both modes then.

## Playtest notes

None yet.
