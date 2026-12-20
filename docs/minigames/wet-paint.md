# Wet Paint

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#19-wet-paint); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Grab the varnish and vanish: you score while unseen, but you leave wet footprints |
| Three words | Hide your tracks |
| Format | One hidden ball (two from 7 players) against the pack, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 2 to 6) |
| Cost | M. Per-view invisibility; uses the steal helper and the per-ball speed scale from Red Rag Rodeo |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75), Steal (`BP_MGModule_Steal`) |
| Folder | `Content/BallMania/Minigames/WetPaint` |
| Theme | An art studio in afternoon light: pale floorboards, easels, plaster busts, paint tins, a big sink, skylights |

## Rules

1. Balls start round the studio walls (12 `BP_MinigameSpawn` markers). A varnish pot stands on a low plinth in the middle (two pots, on side plinths, from 7 players).
2. **Taking a pot:** the first ball whose centre comes within `PotReach` (90, horizontal) of a free pot takes it, with a puff of sparkles everyone sees. A ball holds one pot at most.
3. **The holder is invisible** to everyone else: no ball, hat, name or rolling dust on any other player's screen. On their own screen they see themselves as a see-through ghost.
4. **Holding pays** `HoldPay` (1) every 1 s. The holder rolls at `HolderSpeedScale` (0.92) times normal speed (wet varnish is sticky), so a hunter who reads the trail can catch up.
5. **Footprints.** The host lays a splat under each holder every `SplatEvery` (0.8 s) while it is on the ground and moving faster than `StillSpeed` (80):
   - a splat is `SplatSize` (80) across, in its pot's colour and shape, and lasts `SplatLife` (3 s): full colour for 2 s, then it fades to the floor colour and shrinks;
   - **jumping leaves a gap:** no splats while airborne, and one on landing;
   - **standing still grows a puddle:** after 1 s under `StillSpeed`, each new splat lands on the same spot `PuddleGrow` (40) wider, up to `PuddleMax` (220);
   - **bumping a holder splashes:** whenever any ball's centre comes within 60 of a holder, the host lays a `BumpSplat` (160) splat between them (once per 0.5 s per pair). The bump itself also happens, since the holder still has a body.
6. **The sink washes paint off.** A holder whose centre enters a sink basin lays no splats for `CleanSeconds` (4 s), but makes a big splash everyone sees and hears. A ball can wash once every `SinkCooldown` (8 s).
7. **Stealing:** a ball inside its boost window (`BoostHitUntil`) that comes within `StealRange` (70, swept) of a holder takes the pot. The steal helper decides it.
   - The thief is paid `StealPay` (3), turns invisible, is launched clear along its travel (`ClearOut` 700, `ClearUp` 350) and is immune to steals for `StealImmune` (3.0 s, longer than the 2.5 s boost cooldown).
   - The robbed ball fades back into view over 0.3 s. It keeps its points.
   - A holder can't steal a second pot.
8. **Boosting shows you.** A holder can boost, but the boost's ghost trail (`BP_BoostGhost`, already spawned on every machine) shows on every screen. It is the price of escaping.
9. **The last 20 s** (from `ExtraPotAtLeft`, 20 s left): one more pot rises on a free plinth. The trigger reads the clock's time left.
10. **Nobody leaves the studio.** Invisible Pawn-only walls, 800 high, inside the walls. There is no fall zone.
11. **A holder who leaves** puts their pot back on its plinth. When the round ends, every holder becomes visible before the results (clear the pots first, then call the parent `FinishMinigame`), so the winner shot shows a ball.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep passes the sink, then settles on the glowing pot on its plinth |
| 0 to 3 s | Everyone rushes the plinth; the first touch vanishes in sparkles |
| 3 to 55 s | Hunts. Trails, jumps, puddles, sink splashes, missed boosts, steals |
| 53 s | A chime and the new plinth glows: the warning |
| 55 s (20 s left) | Shout "MORE VARNISH!"; the extra pot rises; the music turns intense |
| 75 s | Holders reappear; results by score |

## Tuning

All on `BP_MG_WetPaint_GM`, category `Tune`. Change the defaults, not the graph. Steal numbers are on the Steal module's component.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `HoldPay` | 1 | Make holding the main way to score | |
| `StealPay` | 3 | Reward hunting more | |
| `HolderSpeedScale` | 0.92 | Make holds last longer | Help hunters catch up |
| `SplatEvery` | 0.8 s | Sparser trail, longer holds | Denser trail, shorter holds |
| `SplatLife` | 3 s | Easier to follow | Harder to follow |
| `SplatSize`, `BumpSplat` | 80, 160 | Easier to spot | Harder to spot |
| `StillSpeed` | 80 | Punish slow creeping as standing | Only true stops make puddles |
| `PuddleGrow`, `PuddleMax` | 40, 220 | Punish standing still more | |
| `CleanSeconds`, `SinkCooldown` | 4 s, 8 s | Make the sink a real escape | Make the sink a trap |
| `PotReach` | 90 | | |
| `StealRange` (module) | 70 | Easier steals on a guess | Demand a read |
| `StealImmune` (module) | 3.0 s | | Keep above `BoostCooldown` |
| `TwoPotsFrom` | 7 players | Keep one hidden ball longer | |
| `ExtraPotAtLeft` | 20 s | | |

## Player counts

Read from `PlayersAtStart` (the head-count scaling piece). There are no AI balls: hunting a trail is only fun against a person.

| Players | Pots | Studio | Notes |
|---|---|---|---|
| 2 | 1 (2 in the last 20 s) | Small (2000 x 1600) | **Designed for this first.** One hides, one reads the trail. In the last 20 s both can be invisible, and then both trails are the game |
| 3 to 4 | 1 (2) | Small | Two or three hunters spread out to cut off the sink |
| 5 to 8 | 1 to 6 players, 2 from 7 (+1 at the end) | Small to 6, large (3200 x 2400) from 7 | About three hunters per hidden ball |
| 9 to 12 | 2 (3) | Large | Two trails at once, told apart by colour and shape |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building; if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_WP_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 600 | Holders at 0.92x (552) are a little slower than hunters |
| `JumpZ` | 600 | A hop of about 180 and about 0.9 s in the air: a gap of about 5 m in the trail |
| `bCanBoost` | on, "BOOST" | Steals need it; a holder can use it to escape, at the cost of the ghost trail |
| `BoostPower` | 3.0 | About 1260 |
| `BoostCooldown` | 2.5 | `StealImmune` must stay above it |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

**Every state against every button:**

| State | Move | Jump | Boost | Can take or steal | Can be stolen from |
|---|---|---|---|---|---|
| Frozen (before the round) | No | No | No (shared rule) | No | No |
| Hunter | Yes, 600 | Yes | Yes: a steal inside the boost window | Yes | n/a |
| Holder | Yes, 552 (`SpeedScale` 0.92) | Yes: a gap in the trail | Yes, but its ghost trail shows to all | No (one pot each) | Yes, unless immune |
| Holder, immune after a steal | Yes, 552 | Yes | Yes, ghost trail shows | No | No, for 3.0 s |
| Holder in the sink | Yes | Yes | Yes | No | Yes |

Boost mode stays normal for everyone; only the speed scale changes. Check each row with a test player and from a client, while turning, reversing and with nothing held.

## Arena

Units are cm, relative to the studio floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the centre plinth at floor height. `ViewScale` 1.1 (1.4 with the large studio).

```
            top view, large studio 3200 x 2400 (small 2000 x 1600 inside it)
   +-------------------------[ SINK ]----------------------------+
   |  easel        tins                  easel          bust      |
   |        +----------------------------------------+            |
   |  bust  |  easel      [small sink]     tins       |   easel   |
   | (W)    |                                         |    (E)    |
   | plinth |  tins        ( CENTRE PLINTH )    bust   | plinth    |
   |        |                                         |           |
   |  easel |  bust          easel           easel    |   tins    |
   |        +----------------------------------------+            |
   |  tins          easel                 bust            easel   |
   +-------------------------[ SINK ]----------------------------+
      dashed inner box = canvas-flat screens 140 high (NoExtension)
```

- **Floor:** a floorboard slab 3600 x 2800 with dried paint spots kept muted and few, so fresh splats read.
- **Small studio:** 2000 x 1600, fenced by a ring of canvas flats on stands, 140 high (`SM_Studio_Flat`, tag `NoExtension`), with invisible walls on their inner face (`NoExtensionWall`). `BP_ArenaExtension` with `MinPlayers` 7 opens the large studio (3200 x 2400), walled at its edge (`ExtensionWall`). About 320 m² small, 770 m² large.
- **Plinths:** `SM_Studio_Plinth`, a round step 120 across and 30 high (under the 45 step height, so a ball rolls up). Centre plinth at the middle; side plinths at x -1200 and +1200 (large only, tag `Extension`) and at x -700 and +700 (small, tag `NoExtension`). One-pot games use the centre; two-pot games the sides; the extra pot rises on the first free plinth (centre).
- **Sinks:** a basin 300 x 200, its floor 15 below the studio floor with gentle 30-degree lips, against a wall's middle: one on the small studio's north fence (inside it), two on the large studio's north and south walls. The wash zone is the basin's footprint, judged on the host by position.
- **Props** (things to circle and to break up a trail, never a wall a holder can sit behind for long):
  - easels: footprint 100 x 80, 240 high (block view);
  - plaster busts on stands: 60 x 60, 150 high;
  - paint tin stacks: 80 x 80, 50 high (hop over).
  - Small: 4 easels, 2 busts, 3 tin stacks. Large: 8 easels, 4 busts, 5 tin stacks. Keep 300 clear round each plinth and sink.
- **Spawn markers:** 12, round the walls, 92 above the floor, at least 300 from any plinth.
- **Trail check:** at 552 a holder covers 440 between splats, and 3 s of life leaves about four live splats over 13 m. The small studio's diagonal is 25.6 m, so a trail always points somewhere useful. Re-measure after tuning.
- **Colour language:** pale floor; splats and pots in bright, glowing varnish colours (they score); the sink is white china (safe, but it gives you away).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_WetPaint_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer, plus a `BP_MGModule_Steal` component) | Tune variables; `FloorZ`, `PotCount`; `PayTick` (1 s), `TrailTick` (0.1 s: splats, puddles, bump splashes, sinks), `TakePot`, `SetHolder(Pot, Pawn)`, `ReturnPot`, `AddSplat(Location, Size, Pot)`, `RaiseExtraPot`, `ClearHolders` (before finishing), `ResetArena`. Implements `BPI_StealRules`. Game-state class `BP_WP_GS`, controller `BP_WP_PC`, pawn `BP_WP_Ball` |
| `BP_WP_GS` | `BP_Minigame_GS` | Replicated: `Pots` (array of `BP_WP_Pot`), `Splats` (ring buffer of 24 entries: `Location`, `Born` server time, `Size`, `Pot`), `SplatSerial` (counts every splat ever added) |
| `BP_WP_PC` | `BP_Minigame_PC` | Movement defaults; `HowCardTitle` / `HowCardText` from its ball's role; spawns local splats (below); creates `WBP_WP_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_WP_Ball` | `BP_Character` | Replicated `PotIndex` (-1 none; RepNotify calls `ApplyHidden`), `CleanUntil`. Component `GhostMesh` (the ball mesh with `M_BoostGhost`, `bOnlyOwnerSee` on, hidden unless holding). Immune shimmer from `StealImmuneUntil` |
| `BP_WP_Pot` | Actor, replicated | `Index` (0, 1, 2: colour and splat shape), `Plinth`, `Holder`. Shows itself on its plinth when free, glowing and bobbing; hidden while held |
| `BP_WP_Splat` | Actor, local only (`SetReplicates false` in `BeginPlay`) | `Born`, `Size`, `Pot`. A flat mesh with a dynamic material instance: colour lerps to the floor colour and the mesh shrinks over the last second of `SplatLife`, from the server clock. Destroys itself after |
| `WBP_WP_HUD` | UserWidget | See UI |
| `DA_MG_WetPaint` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Invisibility, per machine and per view.** `ApplyHidden` runs on every machine when `PotIndex` changes:

- holding: hide the ball mesh, the hat, the floating name, the rolling dust and the impact pop; set the rolling sound to 0.35 volume; show `GhostMesh`;
- not holding: the reverse, fading the ball in over 0.3 s.

`GhostMesh` has `bOnlyOwnerSee`, so it is drawn only in a view whose view target is this ball: the holder's own view. In split screen, the holder's half shows the ghost and the partner's half shows nothing. This must be checked in split screen with a screenshot before stage 2. If `bOnlyOwnerSee` doesn't follow each view, the fallback is a small Blueprint-callable C++ function in `Plugins/BallSession` that adds a component to one local player's `APlayerController.HiddenPrimitiveComponents` (built with the editor closed, as for any change to that plugin).

The boost's ghost trail is left alone on purpose (rule 8). Check nothing else draws a holder: the shared impact burst (`BP_ImpactBurst`, which is fine: it shows a bump happened), the spectator camera (nobody is out), and any edge arrow or marker another HUD draws for every ball.

**Splats.** The host appends each splat to `Splats` and bumps `SplatSerial`. Each machine's local player controller (the first local one, so split screen draws each splat once) spawns a `BP_WP_Splat` for every entry it hasn't seen whose `Born + SplatLife` is still ahead, so late joiners see live splats too. Splats aren't hidden from anyone, the holder included: they see what the hunters see.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log** (Lightning Rod). Events: `score`, `lead`, `take`, `steal` (value = points), `hold` (at the end of each hold, value = seconds), `splat` (value = size), `puddle`, `wash`, `reveal` (a bump splash), `ghost` (a holder boosted).
- **Per-player pop** (Lightning Rod).
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets `PotCount` and the studio.
- **Per-ball speed scale** (Red Rag Rodeo): `SetSpeedScale(HolderSpeedScale)` on taking, 1.0 on losing.
- **Steal helper** (Red Rag Rodeo): targets are the holders; `CanSteal` refuses thieves who already hold a pot; `OnSteal` moves the pot and pays.

If Red Rag Rodeo isn't built yet, build the speed scale and steal helper exactly as [red-rag-rodeo.md](red-rag-rodeo.md#shared-piece-per-ball-speed-scale-and-boost-mode) specifies, with their tests.

## Networking

- The host decides takes, steals, pay, splats, puddles, bump splashes and sink washes. Nothing is judged on a client.
- Stillness is judged on the host from the holder's speed with a generous dead zone (`StillSpeed` 80 for over 1 s), not a precise reading.
- Steals are the steal helper's swept distance check on the host, which knows where an invisible ball is. Bump splashes are a distance check too.
- Visibility is local: each machine hides the holder from `PotIndex`, and `bOnlyOwnerSee` decides per view. The holder's position still replicates to everyone (it has to, for bumps).
- Splats are local actors made from the host's replicated ring buffer and the server clock; none is replicated as an actor.
- The thief's launch uses `LaunchCharacter`, so `TrustUntil` covers it. `SetSpeedScale` sets `TrustUntil` too. Count corrections at 150 ms during a steal.
- `PotIndex`, the speed scale and the pot's `Holder` change together in `SetHolder`; call `ForceNetUpdate` on the ball and the pot.

## UI

**Definition:**

- `DisplayName` WET PAINT.
- `Tagline` "Hide your tracks".
- `HowToPlay` "Grab the varnish, vanish!" (25 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` varnish cyan (0.1, 0.75, 0.85).
- `Icon`: a varnish pot with a trail of three splats.

**How-to card:** the shared card, with jump and boost rows. Per player, set on `BP_WP_PC` when the ball's role changes:

| Role | `HowCardTitle` | `HowCardText` |
|---|---|---|
| Hunter | FIND THE VARNISH | Follow the splats. Boost to steal. |
| Holder | YOU'RE INVISIBLE! | Keep moving. Your paint shows. |

`bHowCardShow` turns on for 2.5 s the first time a player takes a pot in a round, then off. The ready check and intro show the hunter card.

**HUD (`WBP_WP_HUD`, over the shared HUD):**

- **Pot chips**, top centre under the clock: one `WBP_Pill` per pot, in the pot's colour with its splat shape as a `WBP_Badge` glyph, then either "ON THE PLINTH" or the holder's colour badge and name ("RED IS HIDING").
- **Holder banner** (while you hold), bottom centre: a cyan `WBP_Pill` "YOU'RE INVISIBLE! +1 a second", and under it a `WBP_PromptLine` "{jump} leaves a gap" and a second line "Sink washes you clean" with a small sink glyph. A dripping edge on the screen's border (a thin vignette in the pot's colour) reminds the holder all the time.
- **Puddle warning** (holder, standing still): "YOU'RE MAKING A PUDDLE!" in pink, pulsing. **The most important element for the holder**: standing still must never give them away without warning.
- **Sink chip** (holder): a small badge that empties over `SinkCooldown` after a wash, and shows "CLEAN" while `CleanUntil` is ahead.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Splats:** pot 0 round and cyan, pot 1 a star and magenta, pot 2 a teardrop and lime. Shape as well as colour, so two trails can be told apart by colour-blind players.
- **Your own ghost:** the holder sees their ball as `M_BoostGhost` (see-through with a bright rim) in their own view only.
- **Immune shimmer:** the ghost flashes white at 6 Hz on the holder's screen while immune. Others see nothing (it is invisible).
- **Numbers:** a white "+3" over a thief, shown before it vanishes.

**Per-player pops:**

- Taking a free pot: "YOU VANISHED!" (cyan).
- Thief: "STOLE IT! +3" (gold).
- Robbed: "ROBBED! YOU'RE VISIBLE" (red).
- Wash: "WASHED CLEAN" (white).
- A holder bumped: "SPLASHED! THEY SAW YOU" (pink).

**Shouts** (global only): "MORE VARNISH!" at 20 s left.

**Camera:** the default follow camera.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/studio.py`; import with `Tools/studio_import.py`; map with `Tools/wetpaint_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Studio_Floor` | Floorboard slab 36 x 28 m, 0.5 m thick, a few muted dried paint spots. Origin at the centre of the top | `Boards` (`MI_Kit_StudioFloor`), `Seams` (`MI_Kit_StudioFloorDark`), `Dried` (`MI_Kit_StudioDried`) | One flat box |
| `SM_Studio_Wall` | 6 m wall panel, 5 m high, with a window and skirting (a second mesh `SM_Studio_WallPlain`). Origin at the foot centre | `Wall` (`MI_Kit_StudioWall`), `Frame` (`MI_Kit_DockWoodLight`), `Glass` (`MI_Kit_Glass`) | None (invisible walls block) |
| `SM_Studio_Skylight` | 4 x 4 m roof light, scenery overhead with an open middle so the intro sweep passes. Origin at the centre | `Frame`, `Glass` | None |
| `SM_Studio_Flat` | Canvas flat on a stand, 4 m wide, 1.4 m high, along Y. Origin at the foot centre | `Canvas` (`MI_Kit_StudioCanvas`), `Frame` | None (invisible walls block) |
| `SM_Studio_Easel` | Easel with a painting, 2.4 m high, footprint 1.0 x 0.8 m. Origin at the foot centre | `Frame`, `Canvas`, `Paint` (`MI_Kit_StudioDried`) | Box over the legs' footprint, 1.8 m high |
| `SM_Studio_Bust` | Plaster bust on a square stand, 0.6 x 0.6 m, 1.5 m high. Origin at the foot centre | `Plaster` (`MI_Kit_Sugar`) | Box |
| `SM_Studio_Tins` | Stack of three paint tins with drips, 0.8 x 0.8 m, 0.5 m high. Origin at the foot centre | `Tin` (`MI_Kit_Silver`), `Drip` (`MI_Kit_StudioDried`) | Box |
| `SM_Studio_Plinth` | Round step 1.2 m across, 0.3 m high, a chamfered edge. Origin at the foot centre | `Plaster` | One cylinder hull |
| `SM_Studio_Pot` | Varnish tin 0.4 m across, 0.5 m high, lid ajar, drip down one side, drop icon on the label. Origin at the foot centre | `Tin`, `Tint` (the pot's varnish material, set per pot), `Label` (`MI_Kit_StudioCanvas`) | None |
| `SM_Studio_Sink` | China basin 3 x 2 m, floor 0.15 m below the studio floor with 30-degree lips, a tap and a little standing water. Origin at the studio floor level, basin centre | `China` (`MI_Kit_China`), `Tap` (`MI_Kit_Silver`), `Water` (an existing water instance: `MI_Kit_MagmaShallow` or `MI_Kit_MagmaWater`, whichever reads better indoors) | `UCX_` hulls: basin floor and four lip wedges |
| `SM_Studio_SplatRound`, `SM_Studio_SplatStar`, `SM_Studio_SplatDrop` | Flat splats 1 m across (scaled to size), one-sided (`Mesh.one_sided`), 1 cm above the floor, irregular edges and two satellite drops. Origin at the centre of the bottom | `Tint` (dynamic instance of the pot's varnish) | None |

The ghost uses the ball's own mesh with `M_BoostGhost`; nothing new is modelled for it.

**New materials** (instances of `M_Kit_Master`; none of these names exists yet; check again before creating, and don't reuse the existing `MI_Kit_Paint`):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_StudioFloor` | Pale ash boards (0.86, 0.82, 0.76) | `Variation` 0.08, `VariationScale` 500 |
| `MI_Kit_StudioFloorDark` | Seams (0.6, 0.55, 0.48) | |
| `MI_Kit_StudioDried` | Muted dried paint (0.72, 0.64, 0.62) | `Variation` 0.3, `VariationScale` 120 (patches of hue) |
| `MI_Kit_StudioWall` | Warm white plaster (0.92, 0.9, 0.84) | |
| `MI_Kit_StudioCanvas` | Canvas (0.97, 0.95, 0.9) | |
| `MI_Kit_StudioVarnishA` | Cyan (0.1, 0.8, 0.9) | Emissive strength 0.8 |
| `MI_Kit_StudioVarnishB` | Magenta (0.95, 0.15, 0.6) | Emissive strength 0.8 |
| `MI_Kit_StudioVarnishC` | Lime (0.6, 0.95, 0.15) | Emissive strength 0.8, red kept below green so it doesn't read yellow |

**Map** (`Tools/wetpaint_build.py`, safe to rerun):

- floor, walls with windows, skylights, the canvas-flat fence and invisible walls with extension tags, a `BP_ArenaExtension` with `MinPlayers` 7;
- plinths (tagged), sinks (tagged), easels, busts and tins as laid out above;
- 12 spawn markers round the walls;
- warm afternoon sun through the windows in long shafts, soft sky light from the skylights.

Add a `Gallery/Studio` group to `KitGallery`, with the three splat shapes laid in a trail.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_WP_Squelch` | New, short, three variants by pitch | Each splat, played at the splat by every machine, quiet and short range (about 10 m). **A clue for hunters; it must be heard and tuned so it helps without giving the holder away from across the room** |
| `S_WP_Vanish` | New | Taking a pot: a shimmer and a soft pop |
| `S_WP_Steal` | New | A steal: a wet slap and a rising sparkle |
| `S_WP_Reveal` | New | A bump splash: a bigger splat |
| `S_WP_Chime` | New | The extra pot's warning at 22 s left: a rising three-note chime. **A warning; it must be heard** |
| `S_WP_Puddle` | New, 1 s loop | A drip under a still holder, for the holder's ears only, getting faster as the puddle grows |
| Sink wash | Existing `S_Splash` | Everyone hears it |
| `S_Music_Studio`, `S_Music_StudioIntense` | New, 38 s loops | Music; intense from 20 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_studio_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. A hunter can follow a trail and catch the holder: reading splats is a skill that works.
2. Holding feels sneaky, not safe: the holder makes choices (jump, wash, keep moving, risk a boost).
3. The two-player round is fun on its own, with no AI.

**What to measure** (fun log over five rounds with 2 windows, then five with 3 to 4, the host playing by hand both as holder and as hunter):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Median hold | 6 to 15 s | Under 4 s: invisibility is worthless; lower `SplatLife` or raise `SplatEvery`. Over 25 s: hunters are lost; the reverse |
| Steals per minute (2 players) | 2 to 6 | Under 1.5 |
| Steals within 3 m of a live splat | Over 60% | Under 40%: steals are lucky guesses, not reads |
| Missed boosts per steal | 1 to 3 | Over 5: raise `StealRange` or `SplatSize` |
| Washes per hold | 0.2 to 0.8 | Over 1.5: the sink is too good. 0: it's a trap |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: last on 0.
- WANDER: may stumble onto the pot at the start; it must still finish below anyone trying (a wandering invisible ball leaves a trail anyone can follow).
- A holder that stands still in a corner must be robbed within 10 s by two hunters (the puddle shows it).
- A holder that sits in the sink must lose: check the splash and cooldown give it away.
- A holder that boosts on every cooldown must lose (the ghost trail shows it).

**Kill criteria:** after two rounds of tuning (`SplatLife` 2 to 4 s, `SplatEvery` 0.6 to 1.0 s, `HolderSpeedScale` 0.85 to 1.0), either the median hold is still under 4 s or over 25 s, or Richard as a hunter in the two-player round can't follow a trail he can see. Then rework (the holder flickers into view every few seconds) or drop the game.

**Script scenario:** `Tools/mp_test/wetpaint_round.py`, with 3 windows.

1. Drive client A to the centre plinth: it takes the pot on every machine (`PotIndex` 0).
2. On the host and client B, check A's ball mesh, hat and name are hidden; on A's own machine, check `GhostMesh` is visible. Screenshot all three.
3. Roll A for 5 s: the splat count on every machine matches within one, and the splats are at the same places within 30 cm.
4. Hold A still for 4 s: puddle sizes grow on every machine.
5. Steer the host at A (from A's position on the server) and boost while turning toward it: the pot moves to the host on every machine, A fades in everywhere, the host vanishes on the clients, the host is paid 3.
6. Repeat 5 at 150 ms of lag and count `Server: Error for` lines during the steal launch (the pass mark is 0).

Split screen can't be scripted with `Tools/mp_test`. Check the per-view ghost by hand with two local players (Open questions).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Wet Paint to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Hide your tracks"). In its body link docs/minigames/wet-paint.md and note that it needs the steal helper
and per-ball speed scale from Red Rag Rodeo. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Wet Paint grey-box from docs/minigames/wet-paint.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md.
- If the steal helper and per-ball speed scale aren't built, build them first exactly as
  docs/minigames/red-rag-rodeo.md specifies, with their tests. If the fun log, per-player pop or head-count
  scaling (PlayersAtStart) aren't built, build them as the playbook describes.
- Create the game with Tools/new_minigame.py ("WetPaint", "WET PAINT", modules ["Score", "Timer"]), add the
  Steal module component to the game mode, and set the Timer to 75.
- Build the studio from engine cubes and cylinders and existing kit pieces at the sizes in the Arena section
  (both studios, canvas-flat fence, invisible walls with extension tags, plinths, sinks, easels, busts, tins,
  spawn markers), from a rerunnable Tools/wetpaint_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_WP_GS,
  BP_WP_PC, BP_WP_Ball (with ApplyHidden and the bOnlyOwnerSee GhostMesh), BP_WP_Pot and BP_WP_Splat
  (flat engine discs for now).
- Before anything else in play, check the per-view ghost: with two local players in split screen, screenshot
  that the holder sees its ghost and the partner sees nothing. Report if it fails; don't build the C++
  fallback without asking me.
- Use only the shared HUD plus plain text for the holder banner and puddle warning for now.
- Fill DA_MG_WetPaint and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, five rounds with 2 windows and five with 3,
and report the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before
trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Wet Paint (docs/minigames/wet-paint.md, Networking and Fun test sections). Write
Tools/mp_test/wetpaint_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every take, steal, splat, puddle and the hiding from the client side as well as the host. Fix what fails,
then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Wet Paint HUD from the UI section of docs/minigames/wet-paint.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the pot chips, the
holder banner with its border, and the puddle warning, shown over grey-box screenshots from a hunter's and a
holder's view at 6 balls, and stop for me to pick.
After I pick: build WBP_WP_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
the three splat-shape glyphs and a sink glyph with Tools/action_icons.py, and build the pops and numbers.
Check it by screenshot on host and client, as holder and as hunter.
```

**Stage 4: art**

```
Make the Wet Paint art from the Art section of docs/minigames/wet-paint.md, following docs/art-kit.md. Write
Tools/blender/assets/studio.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, collision as
listed, splats one-sided), build it with build_kit.py, import with a new Tools/studio_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Studio group to KitGallery. Show me captures of each piece in the lit gallery, and a trail of each
splat shape on the floor, before placing them.
After I approve, switch Tools/wetpaint_build.py from grey-box to the real pieces, set the sun shafts and
lighting, check fresh splats still read against the floor at 12 balls, and check the intro sweep has open sky
through the skylights with captures along its path.
```

**Stage 5: sound**

```
Make the Wet Paint sounds from the Sound section of docs/minigames/wet-paint.md with a new
Tools/audio/make_studio_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the squelch at each splat with a short range, vanish, steal, reveal, the chime before the extra pot,
the puddle drip for the holder only, S_Splash at the sink and the intense music from 20 s left. Tell me which
ones I need to listen to, and play the squelch at three distances so I can judge its range.
```

**Stage 6: playtest and docs**

```
Wet Paint has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Per-view ghost checked in split screen
- [ ] Grey-box playable
- [ ] Fun gate passed with 2 players and with 3 to 4 (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game; holders visible on the results
- [ ] Network test with clients at 150 ms, no corrections from steals
- [ ] HUD mock-up picked; HUD, splats and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- **Split screen leaks.** A partner on the same monitor can look at the holder's half. Nothing in the game can stop that. `SupportsSplitScreen` on the definition is reserved and nothing reads it; when the match layer reads it, set it off here, or let a split-screen pair play and accept it.
- **Does `bOnlyOwnerSee` work per view in split screen?** Stage 1 checks it first. The C++ fallback needs Visual Studio Build Tools and the editor closed.
- **Changed from the ideas doc:**
  - The holder is 8% slower (`HolderSpeedScale` 0.92). With equal speed, a holder that keeps running can't be caught even on a perfect read.
  - Bumping a holder splashes a big splat, and boosting shows the ghost trail. Both are clues the ideas doc didn't have; they keep a holder from sitting on top of a hunter.
  - The sink wash makes a splash everyone sees, so it is a trade, not a free reset.
  - The steal is 3 points as in the ideas doc; immunity is 3.0 s so it outlasts the boost cooldown.
- Should the squelch be heard at all? It may make the trail too easy in a quiet room. Decide by ear at stage 5.
- Does the Score module share places on a tie?
- Keep it away from Red Rag Rodeo in playlists (both keep-away; design rule 12).

## Playtest notes

None yet.
