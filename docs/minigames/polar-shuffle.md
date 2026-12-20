# Polar Shuffle

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#11-polar-shuffle); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Cross the red line and slide as close to the edge as you dare, while everyone else slides into you |
| Three words | Slide, stop, score |
| Format | Free-for-all, score per go, nobody goes out (the sea costs a go) |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. A new way to handle (no steering on ice), a momentum-transfer bump, and the pull for the crosswind. Needs `BrakingFriction` (from Mole in One) and the pull as owner input (from Meltdown) |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/PolarShuffle` |
| Theme | Frozen fjord: a snow run-up, a long sheet of blue ice painted with score bands, a floe at the end over dark water, cliffs and icebergs behind |

Blueprint prefix `BP_PSh_` (`BP_PS_` reads as a player state).

## Rules

1. Balls start on the snow, on 12 `BP_MinigameSpawn` markers in a row 1800 behind the red line.
2. **The run-up.** On snow the ball steers normally but builds speed slowly (`Acceleration` 400, top speed 1150). Let go and it coasts; hold back and it brakes. How fast you cross the line is up to you.
3. **The ice.** Once a ball's centre is past the red line it has **no steering**: its owner stops sending the stick. It slides, slowing at a steady `Braking` (140), so its stopping point is set by its speed at the line: distance = speed² / 280.
4. **Bands.** The ice is painted in bands across its width, measured from the red line:

   | Band | From | To | Speed at the line to stop there |
   |---|---|---|---|
   | None | 0 | 800 | Under 470 |
   | 1 | 800 | 1800 | 470 to 710 |
   | 2 | 1800 | 2600 | 710 to 850 |
   | 3 | 2600 | 3200 | 850 to 950 |
   | 5 | 3200 | 3600 | 950 to 1000 |
   | Sea | past 3600 | | Over 1000 |

   Holding forward all the way reaches 1150: straight into the sea.
5. **Stopping scores.** When a ball on the ice has a flat speed under `StillSpeed` (30) for `StillSeconds` (2), the host pays it its band (0 before band 1), and it respawns on a free start marker. A ring over the ball fills over the 2 s; if it moves faster than `StillSpeed` the ring resets.
6. **Take-outs.** When a sliding ball hits a slower ball squarely, it stops in that ball's place and sends it on:
   - "Squarely" means the slider is moving at `TakeOutMinSpeed` (300) or more, the struck ball under 200, and the slider's direction within `SquareAngle` (30 degrees) of the line between centres.
   - The struck ball is launched along the slider's velocity at `TransferRatio` (0.9) of its speed; the slider keeps `KeepRatio` (0.05).
   - If the struck ball was in a band, the slider is paid that band at once, and still scores its own band when it stops.

   Any other bump is the shared bounce at `BumpScale` 0.8.
7. **The sea.** A ball that slides off the end falls into the water (`bRespawnOnFall`) and respawns on a start marker. No score; the go is lost.
8. **Crosswind.** Every `WindEvery` (15 s) the wind picks a new level from `WindLevels` (-0.15, -0.08, 0, 0.08, 0.15, never the same twice running). Flags along the sheet turn to the new wind `WindWarn` (3 s) before it applies. The wind pushes sliding balls sideways as a pull (the shared pull as owner input), only on the ice and only above `WindMinSpeed` (200), so a stopped ball stays put.
9. **The break.** At `BreakAt` (45 s) the band-5 floe breaks away and sinks: anything on it falls in. It cracks and flashes from 42 s. The sheet is then 3200 long and is repainted:

   | Band | From | To |
   |---|---|---|
   | 1 | 700 | 1500 |
   | 2 | 1500 | 2300 |
   | 3 | 2300 | 2800 |
   | 5 | 2800 | 3200 |

10. **Ends at 75 s.** A go counts only if its ring fills before the clock runs out.

**Changed from the ideas doc:**

- No sliding flag. Whether a ball steers is worked out from its position by the machine that moves it, so the host never changes its movement outside its moves. The ideas doc asked for a replicated sliding flag applied on every machine; that would change handling on the host out of step with the client.
- Speed control is a slow run-up you can coast and brake, not a fixed charge. With a fixed speed, every ball would stop in the same place.
- Jump and boost are off. A jump floats over the ice with no braking and a boost sets a speed the run-up was meant to choose.
- Side banks stop the crosswind blowing balls off the side; only the end is open water.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep runs from the cliffs down the sheet, showing the numbers on the ice and the water at the end |
| 0 to 5 s | Everyone's first run-up. Most go too fast: the first splashes teach the sea |
| 5 to 45 s | About four goes each. Crowding in bands 2 and 3, take-outs, wind changes at 15 and 30 s |
| 42 s | The floe cracks and flashes. Shout "THE ICE IS CRACKING!" |
| 45 s | The floe sinks; new bands. Wind change |
| 60 s | The music switches to its intense version. Wind change |
| 75 s | Results by score |

## Tuning

All on `BP_MG_PolarShuffle_GM`, category `Tune`, except movement (on `BP_PSh_PC`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| Band edges (`BandsLong`, `BandsShort`, arrays of (`From`, `Pay`)) | as in Rules | Move the 5 further out (harder) | Nearer (easier) |
| `StillSpeed`, `StillSeconds` | 30, 2 s | `StillSeconds`: more time to be taken out | Quicker goes |
| `TakeOutMinSpeed`, `SquareAngle` | 300, 30 | `SquareAngle`: more take-outs | Fewer |
| `TransferRatio`, `KeepRatio` | 0.9, 0.05 | Send struck balls further (into the sea) | Gentler |
| `BumpScale` | 0.8 | | Calmer glancing hits |
| `WindLevels`, `WindEvery`, `WindWarn` | ±0.15 / ±0.08 / 0, 15 s, 3 s | Bigger curve on the slide | Steadier |
| `WindMinSpeed` | 200 | | |
| `BreakAt` | 45 s | | |
| `maxRollSpeed` (controller) | 1150 | More overshoot possible | Can't reach the sea by holding forward (bad: holding forward must lose) |
| `Acceleration` (controller) | 400 | Quicker run-ups, harder to judge | Finer control |
| `Braking` (controller) | 140 | Shorter slides at the same speed | Longer |

If `Braking` changes, every band's speed window changes with it: distance = speed² / (2 x `Braking`).

## Player counts

| Players | Sheet width | Notes |
|---|---|---|
| 2 | 32 m | Curling for two: take-outs are rare but decisive. No AI |
| 3 to 4 | 32 m | Bands 2 and 3 get busy |
| 5 to 6 | 32 m | Every go lands near someone |
| 7 to 12 | 44 m (`BP_ArenaExtension`, `MinPlayers` 7) | 6 m strips open on each side; markers spread across the wider run-up. `ViewScale` 1.2 |

## Finishing order

The Score module ranks by total. Ties share a place; scores are small (about 10 to 25), so ties are likely. `ResultText` is "`N` points". Check how the Score module breaks ties before building; if ties are common in the fun gate, rank them by take-outs, then by 5s scored.

## Controls

`BP_PSh_PC` (child of `BP_Minigame_PC`), class defaults. Handling is changed only through these properties and the stick being withheld on ice, never on the ball and never by setting velocity:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 1150 | Above the 1000 that reaches the sea, so holding forward loses |
| `Acceleration` | 400 | 0 to 1000 takes 2.5 s: room to judge the moment to let go |
| `Braking` | 140 | Sets every slide: distance = speed² / 280 |
| `BrakingFriction` | 0 | Needs the property Mole in One adds (see [mole-in-one.md](mole-in-one.md#controls)). Without it the ice brakes like grass |
| `GroundFriction` | 4 | Firm steering on snow |
| `bCanJump` | off | A jump floats over the ice with no braking |
| `bCanBoost` | off | Speed is chosen by the run-up |
| `bCanDraft`, `bSlopeSpeed` | off | |
| `bUsePull` | on | The crosswind |
| `bCustomMove` | on | `BP_PSh_PC` handles `IA_Move` itself |

**No steering on ice.** `BP_PSh_PC`'s own `IA_Move` handler checks its pawn's position: past the red line (`RedLineX` on the game state), it adds no input and sets `StickInput` to zero. Behind the line, it adds the stick as normal. This runs only on the machine that moves the ball; the host replays the client's moves with the input the client sent (none, on ice), so they agree. Test players drive `IA_Move` too, so they lose steering the same way.

**Braking is the same everywhere.** Snow and ice differ only in whether the stick is sent. Letting go on the snow coasts like the ice; that is how a player trims their speed before the line.

**`KeepTurnSpeed` must read the stick, not the pull.** On ice the ball is over its top speed (the wind's small input sets a low cap) and the pull counts as input. If `KeepTurnSpeed` treats that as a key held, it turns the slide sideways at the `GroundFriction` rate and the crosswind becomes a wall. Meltdown's spec asks for `KeepTurnSpeed` to read `StickInput` if a pull curves a boost; here it is required. Check it before switching the wind on; until then, set `WindLevels` to all zeros.

## Arena

Units are cm, relative to the floor (`FloorZ`; floor at z 2000 like the template). X runs from the snow toward the sea; the red line is at `RedLineX` = 0. `ArenaCentre` is the middle of the ice at x 1600. `ViewScale` 1.3 (the sheet is long).

```
     side view (not to scale)
   cliffs                                                    band 5 floe
   snow run-up        red line   ice sheet                    |  sea
   ______________________|_________________________________ __|___
   x -2200      -1800    0      800   1800   2600   3200 3600|~~~~~~
          start markers         | 1  |  2   |  3  | 5  |    lip
```

- **Snow run-up:** 2200 deep (x -2200 to 0), 3200 wide, flat. 12 start markers at x -1800, 260 apart across the width, 92 above the snow.
- **Red line:** a painted strip 40 wide at x 0.
- **Ice sheet:** x 0 to 3200, flat, flush with the snow, 3200 wide, with the bands and their numbers painted large across it.
- **Band-5 floe:** x 3200 to 3600, a separate piece with its own collision, cracked edge in warm red. It breaks at 45 s.
- **Sea:** open water past the lip, 300 below; a fall zone at -300 under it.
- **Side banks:** snowbanks 120 high along both sides of the snow and ice, with invisible Pawn-only walls 400 high on the same line. The far end is open.
- **Extension (7 or more):** a 600-wide strip of snow and ice opens on each side, with its own floe strip; the inner banks are tagged `NoExtension` and their walls `NoExtensionWall`, the outer walls `ExtensionWall`. 12 markers spread across 4400 when it is open.
- **Flags:** 6 pennants on poles along the banks, 3 a side, turning to the wind.
- **Slide check:** speed 1000 stops at 3570, inside band 5; 950 at 3220, just inside it. A 50 cm/s window (about an eighth of a second of run-up) for the top band is meant to be hard. Band 1 (470 to 710) is an easy, safe point.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_PolarShuffle_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StillTick` (0.1 s; per ball `StillSince`), `PayGo(Ball)`, `RespawnBall` override (a free start marker), `WindTick`, `StartCrack`, `Break`, `ResetArena`; `bRespawnOnFall` on; game-state class `BP_PSh_GS`, controller `BP_PSh_PC`, pawn `BP_PSh_Ball` |
| `BP_PSh_GS` | `BP_Minigame_GS` | Replicated: `RedLineX`, `WindNow`, `WindNext`, `WindChangeAt`, `SheetStage` (0 long, 1 cracking, 2 broken). Overrides `GetPull(Ball)`: (0, `WindNow`, 0) if the ball is past `RedLineX` and faster than `WindMinSpeed`, else zero. `BandAt(X)` (pure) for the HUD and the ring |
| `BP_PSh_PC` | `BP_Minigame_PC` | Movement defaults; its own `IA_Move` handler (no stick on ice); creates `WBP_PSh_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_PSh_Ball` | `BP_Character` | Replicated `StillFrac` (0 to 1, set by the host, for the ring). `ModifyLaunch` override: the take-out (Rules 6). The ice sparkle trail while sliding, worked out on each machine from position and speed |
| `BP_PSh_Sheet` | Actor, placed | The floe and both band overlays; reads `SheetStage` on every machine: flashes the floe at 1, turns its collision off and sinks its mesh at 2, swaps the overlays |
| `BP_PSh_Flag` | Actor, placed (6) | Turns its pennant toward `WindNext` from `WindChangeAt - WindWarn`, flaps harder with strength |
| `WBP_PSh_HUD` | UserWidget | See UI |
| `DA_MG_PolarShuffle` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `go` (crossing the line; value = speed), `stop` (value = band), `sea`, `takeout` (value = band paid), `wind` (value = level x 100).
- **Per-player pop**, for "+3!", "TAKE-OUT! +2" and "SPLASH".
- **Pull as owner input** (built by Meltdown; see [meltdown.md](meltdown.md#shared-piece-pull-as-owner-input)) for the crosswind.
- **`BrakingFriction`** movement property (built by Mole in One).

## Networking

- The host decides stillness, bands, pay, take-outs, the wind and the break. Nothing is judged on a client.
- **Steering is withheld by the owner**, from its own ball's position. The host never changes a ball's movement outside its moves.
- **Stillness is judged on the host with a dead zone.** The host's copy of a client's ball follows the client's moves, so its speed matches. `StillSpeed` 30 is generous for a ball that brakes to a dead stop, and the 2 s fill covers any jitter.
- **The take-out** is a launch through the shared bounce and `ModifyLaunch`, so `TrustUntil` covers it.
- **Respawns** use the shared `RespawnBall` path (a new pawn), never a teleport of a predicted ball.
- **The wind** is the pull: `WindNow` replicates on the game state, and each owner adds it to its own moves.
- **The break** switches the floe's collision off when each machine's server clock passes `BreakAt`. A ball on the floe may be corrected once as it starts to fall; that is accepted, and the test counts it separately.
- **Corrections test at 150 ms:** a client running up and sliding to a stop in band 2 with no wind and with wind 0.15; a client struck by the host's take-out; a client bumped on snow. Count `Server: Error for` lines (the pass mark is 0). Count the break separately with a client on the floe (accepted: 2 or fewer).

## UI

**Definition:**

- `DisplayName` POLAR SHUFFLE.
- `Tagline` "Slide, stop, score".
- `HowToPlay` "Stop near the edge, not over!" (29 characters).
- `ControlHints`: move.
- `AccentColour` glacier blue (0.35, 0.7, 1.0).
- `Icon`: a ball on ice beside a painted 5, water beyond.

**How-to card:** the shared card with no jump or boost row, so the Controls section hides. Set `HowCardText` per player: "Let go before the red line" with the `move` icon (a `WBP_PromptLine`).

**HUD (`WBP_PSh_HUD`, over the shared HUD):**

- **Speed gauge** while on the snow, bottom centre: a `WBP_Pill` bar showing your speed, with tick marks where each band starts (1, 2, 3, 5) and a red end zone marked SEA. The marks move at the break. It is the only way to learn the run-up, so it is shown every go. It hides once you cross the line. Tune `bShowGauge` (on) on the game mode, in case playtests show it makes the game too easy.
- **Wind badge**, top centre under the clock: a `WBP_Badge` with an arrow glyph pointing the wind's way, sized by strength, blank when calm. It turns to the next wind with the flags, 3 s early.
  - The glyph is `T_UI_WindGlyph`, a white arrow drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Numbers on the ice:** 1, 2, 3 and 5 painted big across each band, readable from the follow camera (design rule 2).
- **Stop ring:** over a stopped ball, a world-space `WBP_Pill` bar filling over 2 s, with a `WBP_Badge` beside it showing the band number. Shown on every machine from `StillFrac`.
- **Take-out:** a white "+2" over the slider.
- **Your ball:** a ring under the local ball, since balls stop in clusters and look alike from behind.

**Per-player pops:**

- "+3!" in the band's colour when your go scores.
- "TAKE-OUT! +2" (gold) when you knock a ball out of a band.
- "SPLASH" (blue) when you slide into the sea.

**Shouts** (one at a time, global moments only): "THE ICE IS CRACKING!" at 42 s. Wind changes use the badge and flags, not shouts, because they happen four times.

**Camera:** the default follow camera. While sliding, the camera looks down the sheet (the direction of travel). Check that the bands and the lip read from it; if not, pitch the boom down 10 degrees on ice.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/fjord.py`; import with `Tools/polar_shuffle_import.py`; map with `Tools/polar_shuffle_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Fjord_Snow` | Run-up, 32 x 22 m, 1 m thick, soft lumpy edges, flat top. Origin at the centre of its front edge (the red line), top | `Snow` (`MI_Kit_IceSnow`) | One flat box |
| `SM_Fjord_Ice` | Sheet, 32 x 32 m, 1 m thick, faint cracks. Origin at the centre of its back edge (the red line), top | `Ice` (`MI_Kit_IceSheet`), `Side` (`MI_Kit_IceBerg`) | One flat box |
| `SM_Fjord_Floe` | Lip floe, 32 x 4 m, 1 m thick, jagged far edge, a warm red crack line along the near edge. Origin at the centre of its near edge, top | `Ice`, `Crack` (`MI_Kit_CandyRed`), `Band` (`MI_Kit_Gold`) | One flat box |
| `SM_Fjord_Strip` | Side extension, 6 x 54 m (snow, ice and floe sections). Origin at the red line, inner edge, top | `Snow`, `Ice`, `Crack` | Three flat boxes (snow and ice together, floe separate) |
| `SM_Fjord_BandsLong` | Paint overlay, 32 x 36 m, 1 cm thick, one-sided: the red line, bands 1, 2, 3, 5 with big numerals across each. Origin at the red line centre | `Line` (`MI_Kit_CandyRed`), `B1` (`MI_Kit_IceBand1`), `B2` (`MI_Kit_IceBand2`), `B3` (`MI_Kit_IceBand3`), `B5` (`MI_Kit_Gold`), `Num` (`MI_Kit_MilkWhite`) | None |
| `SM_Fjord_BandsShort` | The same for the short sheet (32 x 32 m) | Same | None |
| `SM_Fjord_Bank` | Snowbank, 4 m long, 1.2 m high, 1.5 m deep. Origin at the foot, centre | `Snow` | None (the invisible walls block) |
| `SM_Fjord_FlagPole` | Pole, 4 m. Origin at the foot | `Wood` (`MI_Kit_DockWood`) | None |
| `SM_Fjord_Pennant` | Triangular flag, 1.2 x 0.8 m, slight wave. Origin at the pole edge, top | `Cloth` (`MI_Kit_CandyRed`), `Trim` (`MI_Kit_Cream`) | None |
| `SM_Fjord_Chunk` | Broken floe piece, 3 m, for the break (8 spawned locally). Origin at the centre | `Ice`, `Crack` | None |
| `SM_Fjord_Berg` | Iceberg, 8 m across, 10 m tall, faceted. Origin at the waterline | `Berg` (`MI_Kit_IceBerg`) | None |
| `SM_Fjord_Cliff` | Fjord wall, 60 m wide, 30 m tall, snow on ledges. Origin at the foot, centre | `Rock` (`MI_Kit_IceRock`), `Snow` | None |
| `SM_Fjord_Sea` | Water disc, radius 150 m. Origin at the centre | `Water` (`MI_Kit_IceSea`) | None |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_IceSnow` | Blue-white (0.88, 0.92, 1.0) | `Variation` 0.08 |
| `MI_Kit_IceSheet` | Pale cyan (0.6, 0.85, 0.95) | Roughness 0.25 |
| `MI_Kit_IceBand1` | Pale blue (0.5, 0.7, 1.0) | |
| `MI_Kit_IceBand2` | Teal (0.15, 0.7, 0.65) | |
| `MI_Kit_IceBand3` | Violet (0.55, 0.35, 0.9) | |
| `MI_Kit_IceBerg` | White-blue (0.75, 0.88, 1.0) | Emissive 0.15 so the shaded side reads |
| `MI_Kit_IceRock` | Cold slate (0.18, 0.2, 0.25) | `Variation` 0.2 |
| `MI_Kit_IceSea` | Deep navy (0.02, 0.06, 0.15) | Roughness 0.3 |

Band 5 uses `MI_Kit_Gold` (bright for the best score). Check in the lit gallery that bands 1 to 3 differ in more than hue: give each its own stripe pattern in the overlay (band 1 plain, band 2 one thin stripe, band 3 two) so they read for colour-blind players.

**Map** (`Tools/polar_shuffle_build.py`, safe to rerun):

- snow, ice, floe and band overlays in a `BP_PSh_Sheet`; extension strips and their floe pieces tagged `Extension`; banks tagged by side;
- invisible walls (Pawn only, 400 high) with `ExtensionWall` / `NoExtensionWall` tags, a `BP_ArenaExtension` with `MinPlayers` 7, a fall zone under the sea, 12 start markers (and their wide positions);
- six flags, icebergs in the sea, cliffs on both sides and behind the snow, well clear of the intro path;
- a cold clear sky, a low sun behind the cliffs so the ice catches the light.

Add a `Gallery/Fjord` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Ice_Slide` | New, 2 s loop | A hiss while sliding, pitch and volume with speed |
| `S_Ice_Ring` | New | A soft tick per quarter of the stop ring, then a bright ding when it scores |
| `S_Ice_Thock` | New | A curling-stone knock on a take-out |
| `S_Ice_Wind` | New, 10 s loop | Gusting wind, louder with strength; a gust 3 s before each change. It warns of the wind change; it must be heard |
| `S_Ice_Crack` | New | Groaning cracks from 42 s. It warns of the break; it must be heard |
| `S_Ice_Break` | New | The floe splitting and sinking |
| `S_Music_Fjord`, `S_Music_FjordIntense` | New, 38 s loops | Music; intense from 60 s |
| Sea fall, bumps, countdown, win | Existing (`S_Splash`, `S_Hit_Soft`, `S_Hit_Hard`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_fjord_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. A player can learn the run-up: their stopping point gets more accurate over a round.
2. Take-outs happen often enough that resting in a band is tense.
3. The slide feels the same on a client as on the host (the ideas doc's risk).

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Goes per player per round | 5 to 9 | Under 4: run-ups or slides too long |
| Share of goes into the sea | 15 to 35% | Over 50%: lower `maxRollSpeed` or widen band 5. Under 5%: no risk |
| Host's average band, first three goes against last three | Higher later | No change: the run-up can't be learned |
| Take-outs per round (4 players) | 3 or more | Under 1: raise `SquareAngle` or `StillSeconds` |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL on the snow: 0.
- WANDER: may stumble into band 1 now and then; must finish below anyone trying.
- Hold forward the whole round: every go into the sea, 0. Must not win.
- Only ever aim for band 1: must lose to a player who mixes in 3s and 5s.

**Kill criteria:** after two rounds of tuning (`Braking` 110 to 180, `Acceleration` 300 to 600), either the host's band doesn't improve over a round (the run-up can't be learned), or a client's slides stop more than 100 from where the host's copy stops. Then rework (a charged launch from a fixed spot instead of the run-up) or drop the game.

**Script scenario:** `Tools/mp_test/polar_round.py`, with 3 windows.

1. Run a client up to exactly 800 at the line (hold forward, then let go when its speed is there), and let it stop. Check:
   - it stops near 2290 (band 2) on both machines, within 30 of each other;
   - its ring fills on both machines, it scores 2, and it respawns on a start marker.
2. Slide the host into the client while it rests in band 2: the client is sent on, the host stops near its spot, and the host scores 2 at once, on every machine.
3. Set the wind to 0.15 and slide a client: it curves the same way on both machines, and the curve is gentle (under 400 sideways over a band-3 slide).
4. Hold forward on a client from the start marker: it reaches the sea and respawns, no score.
5. Repeat 1 to 3 at 150 ms of lag and count `Server: Error for` lines (the pass mark is 0). Then put a client on the floe at 45 s and count separately.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Polar Shuffle to the board with Tools/board.py (status Ready to build, priority
Medium, pitch "Slide, stop, score"). In its body link docs/minigames/polar-shuffle.md, and note it needs the
BrakingFriction property (Mole in One) and the pull as owner input (Meltdown). Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Polar Shuffle grey-box from docs/minigames/polar-shuffle.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. Blueprint prefix BP_PSh_.
- Create it with Tools/new_minigame.py ("PolarShuffle", "POLAR SHUFFLE", modules ["Score", "Timer"]).
- If the BrakingFriction property (docs/minigames/mole-in-one.md, Controls) or the pull as owner input
  (docs/minigames/meltdown.md, Shared piece) don't exist yet, build them as those specs say.
- Build the arena from engine cubes and kit pieces at the sizes in the Arena section (snow, ice, a separate
  floe, flat coloured planes for the bands with big text numbers, banks, the sea fall zone, the extension
  strips), with invisible walls and 12 start markers, from a rerunnable Tools/polar_shuffle_build.py.
- Write every rule with the Tune variables as game mode defaults, plus BP_PSh_GS, BP_PSh_PC (its own
  IA_Move: no stick past the red line), BP_PSh_Ball (the take-out in ModifyLaunch), BP_PSh_Sheet and
  BP_PSh_Flag.
- Measure slides by script first: speed at the line against stopping distance, on the host and a client,
  and compare with the table in Rules. Make KeepTurnSpeed read StickInput before turning the wind on; keep
  WindLevels at zero until it does.
- Use only the shared HUD plus a plain text speed readout and band number for now.
- Fill DA_MG_PolarShuffle and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting
a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Polar Shuffle (docs/minigames/polar-shuffle.md, Networking and Fun test sections). Write
Tools/mp_test/polar_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check that a client's slide stops in the same place on both machines, that the crosswind curves it the same
way, and that take-outs, sea falls and respawns cause no corrections. Fix what fails, then record results
and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Polar Shuffle HUD from the UI section of docs/minigames/polar-shuffle.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the speed gauge
with band marks, the wind badge and the stop ring over a ball, shown over a screenshot of the grey-box at
8 balls, and stop for me to pick. After I pick: build WBP_PSh_HUD from WBP_Pill, WBP_Badge and
WBP_PromptLine (no new texture per colour), draw T_UI_WindGlyph with Tools/action_icons.py, use the shared
per-player pop (build it if it doesn't exist), the stop ring and the ring under your ball. Check it by
screenshot on host and client.
```

**Stage 4: art**

```
Make the Polar Shuffle art from the Art section of docs/minigames/polar-shuffle.md, following
docs/art-kit.md. Write Tools/blender/assets/fjord.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, UCX collision as listed; the band overlays one-sided, with a stripe pattern per band),
build it with build_kit.py, import with a new Tools/polar_shuffle_import.py (Nanite off, materials from
manifest.json, create the listed MI_Kit_Ice instances after checking the names are free), and add a
Gallery/Fjord group to KitGallery. Show me captures of each piece in the lit gallery, and the bands from
the follow camera's height on the snow, before placing them. After I approve, switch
Tools/polar_shuffle_build.py from grey-box to the real pieces, set the sky and lighting, and check the
intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Polar Shuffle sounds from the Sound section of docs/minigames/polar-shuffle.md with a new
Tools/audio/make_fjord_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the slide hiss with speed, the stop ring ticks and ding, the take-out knock, the wind loop with
its warning gust 3 s before each change, the cracks from 42 s and the break, and the intense music from
60 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Polar Shuffle has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] `BrakingFriction` and the pull as owner input present; `KeepTurnSpeed` reads the stick
- [ ] Grey-box playable; slide distances measured against the table
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, slides agree, no corrections from take-outs or respawns
- [ ] HUD mock-up picked; HUD, gauge, wind badge, stop ring and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Does the speed gauge make the run-up too easy? Try a round with `bShowGauge` off once players know the game.
- Should a ball on the ice be steerable a little (a small stick input)? Only if playtests find the slide too passive; it would make the wind matter less.
- Is the 2 s stop ring long enough to be taken out, and short enough not to feel like waiting?
- Do ties need breaking by take-outs? Decide from the fun gate's scores.

## Playtest notes

None yet.
