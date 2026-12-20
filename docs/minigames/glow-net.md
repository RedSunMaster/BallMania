# Glow Net

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#25-glow-net); build with the [playbook](README.md). **Build it after [Shunt!](shunt.md)**: it needs Shunt!'s shared team support, used here for pairs.

## At a glance

| | |
|---|---|
| Pitch | A glowing net stretches between you and your partner: sweep up fireflies, and trip every pair that rolls into it |
| Three words | Sweep the glow |
| Format | Pairs (up to six), score on a timer; everyone ranked by personal catches plus a pair bonus |
| Length | 75 s |
| Players | 4 to 12 (2 and 3 run with AI partners; best 6 to 10) |
| Cost | M. Built on the team support from Shunt! (pairs mode), pull as owner input (first built by Meltdown) for the partner tether |
| Modules | Teams (`BP_MGModule_Teams`, from Shunt!; `Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/GlowNet` |
| Theme | A lakeside campsite at dusk: a mown meadow with a campfire, tents, lanterns on posts, reeds and a canoe at the water's edge, pines behind, the first stars |

**Changes from the ideas doc**, and why:

- **A full order, not shared places.** The ideas doc warns that shared places give the board a coarser order. Each catch is credited to the partner moving faster at that moment (the sweeping end), so partners get their own scores, plus a pair bonus by the pair's place.
- **The partner tether.** The ideas doc's main risk is strangers with no voice chat. Past 12 m the net goes slack and a gentle pull (pull as owner input) draws partners back together, so a pair can't drift apart for long without trying.
- **Idle partners are driven by their own machine**, not the host. A client's ball can't be steered by the host without corrections, so the takeover runs on the owning controller, as dev-mode test players do. Catches made while driven go to the jar only, so a player who does nothing still scores nothing.
- **Jump over nets.** Nets are 1.5 m tall and a jump clears them. It gives a rival a skill answer to a net, and gives pairs a reason to sweep fast.
- **The swarm.** For the last 15 s a cloud of fireflies drifts in from the lake. The game ends on a physical rush, not a "last 20 s pay double" rule.

## Rules

1. **Pairs.** Players are split into pairs as they arrive (shared team support with `TeamSize` 2). Partners start side by side. An odd player gets an AI partner.
2. **The net** stretches between partners' balls: a glowing curtain from the ground to `NetTop` (150) high. It works (taut) while the partners are between `NetMin` (200) and `NetMax` (1200) apart, measured across the ground.
   - Closer than 200 it is bunched; further than 1200 it is slack. Either way it catches and trips nothing.
3. **The tether.** Past `NetMax` each partner feels a pull toward the other (pull as owner input): `TetherPull` (0.3 of full input) at 1200, rising to `TetherPullMax` (0.6) at 1800.
4. **Fireflies** drift over the meadow between 40 and 140 above the ground, so a taut net can always reach them.
   - There are `FlyBase` (6) + `FlyPerPair` (3) x pairs alive at once: 12 for two pairs, 24 for six.
   - A caught firefly respawns `FlyRespawn` (2 s) later at a random lantern or reed bed.
5. **Catching.** A firefly whose position across the ground comes within `SweepRange` (50) of a taut net goes into that pair's jar (+1).
   - It is credited to the partner moving faster at that moment (nearer if equal).
   - A ball being driven by the AI takeover adds to the jar but earns no personal point.
6. **Tripping.** A rival ball trips on a taut net when:
   - its centre comes within `TripRange` (40) of the net line, across the ground;
   - it is at least `NetEndGap` (60) from both partners (touching a partner is an ordinary bump);
   - its centre is lower than `TripHeight` (120) above the ground (a jump clears it);
   - it isn't trip-immune.

   It doesn't matter whether the rival rolled into the net or the net swept over the rival.
7. **A tripped ball:**
   - is bounced back to the side it came from (`TripLaunch` 800, `TripLift` 300 up);
   - is immune to tripping for `TripImmune` (1.5 s);
   - its pair spills `SpillFraction` (a third) of its jar, rounded down, at least 1 if the jar isn't empty. The spilled fireflies burst out from the tripped ball, 200 to 500 away, and can't be caught for `SpillGrace` (0.6 s), then drift like any other.
   - The pair whose net tripped it gets `TripPoints` (2) personal, credited like a catch.
8. **The swarm.** At `SwarmAt` (60 s) a cloud of `SwarmBase` (10) + 2 per pair fireflies rises from the lake shore and drifts across the meadow at 80. A shimmer from 58 s warns of it.
9. **Idle partners.** A player with no input for `IdleTakeover` (5 s) has their ball driven by the partner AI on their own machine, until they touch any input. An "AI" tag shows over the ball.
10. **Nobody falls out.** Invisible Pawn-only walls (800 high) round the meadow; the lake is scenery beyond the wall.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the lake and meadow, fireflies rising from the reeds; each player's card names their partner |
| 0 to 5 s | Pairs start 500 apart, so the net is taut from the first second; the first sweep teaches the catch |
| 5 to 58 s | Pairs sweep and crisscross; nets trip rivals; spills scatter and are swept up again |
| 58 s | A rising shimmer from the lake |
| 60 s | Shout "THE SWARM!"; the music switches to its intense version |
| 60 to 75 s | Every pair converges on the swarm; the most trips happen here |
| 75 s | Results: the winning pair's names, then everyone ranked by personal catches plus the pair bonus |

## Tuning

All on `BP_MG_GlowNet_GM`, category `Tune` (team settings in category `Teams`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `NetMin`, `NetMax` | 200, 1200 | Wider band: easier to keep taut, longer nets | Partners must stay closer |
| `NetTop` | 150 | | Easier to jump |
| `TetherPull`, `TetherPullMax` | 0.3, 0.6 | Pairs stay together more | More freedom |
| `FlyBase`, `FlyPerPair` | 6, 3 | More catches, less fighting over them | Scarcer, more trips |
| `FlyRespawn` | 2 s | | |
| `SweepRange` | 50 | Easier catches | Sweeping needs aim |
| `TripRange`, `NetEndGap` | 40, 60 | Nets more dangerous | |
| `TripHeight` | 120 | Jumps must be higher to clear | Jumps clear easily |
| `TripLaunch`, `TripLift` | 800, 300 | Longer setback | |
| `TripImmune` | 1.5 s | | |
| `SpillFraction` | 0.333 | Leaders more exposed | Jars safer |
| `SpillGrace` | 0.6 s | Spills scatter further before anyone sweeps them | The tripping net gets them |
| `TripPoints` | 2 | Pairs hunt rivals more | Pairs sweep more |
| `SwarmAt`, `SwarmBase` | 60 s, 10 | Bigger finale | |
| `IdleTakeover` | 5 s | | |
| `PairBonusTop` (category Teams) | 4 | Pair place matters more | A good player in a losing pair places higher |
| `BonusMinPersonal` (category Teams) | 3 | | |
| `BotSkill` (category Teams) | 0.6 | AI partners better | |

## Player counts

| Players | Pairs | Meadow | Notes |
|---|---|---|---|
| 2 | 2: each player with an AI partner | Small | Leans on AI; `MinPlayers` 4 keeps it out of the playlist at 2, but free play and the dev menu still run |
| 3 | 2: one human pair, one player with AI | Small | Same |
| 4 | 2 | Small | The smallest real game |
| 5, 7 | 3, 4 (one AI partner) | Small | Odd counts always get one AI partner |
| 6, 8 | 3, 4 | Small | |
| 9, 11 | 5, 6 (one AI partner) | Large (`BP_ArenaExtension`, `MinPlayers` 9) | |
| 10, 12 | 5, 6 | Large | Six nets crisscrossing; check readability |

- **A player who leaves mid-game:** their partner gets an AI partner at the leaver's ball within 1 s. The jar is kept. The leaver is unranked.
- **A late joiner** replaces an AI partner if there is one (the bot is removed), or else waits for the next round as a spectator (there is no one to pair with).
- **Idle players** are driven on their own machine after 5 s (rule 9).

## Finishing order

From the shared Teams module (see [Shunt!](shunt.md#shared-team-support)) in pairs mode:

1. **Pairs are ranked** by jar. Ties share. The title is "`NAME` & `NAME` WIN!" (`WinnerName`), or "DRAW!" if the top pairs tie. Nobody gets the single winner lift.
2. **Each player's final score** = personal points (catches credited to them + trip points) + their pair's bonus:
   - bonus = round(`PairBonusTop` x (pairs - rank) / (pairs - 1)): with two pairs [4, 0]; four pairs [4, 3, 1, 0]; six pairs [4, 3, 2, 2, 1, 0];
   - tied pairs share the average of their ranks' bonuses, rounded down;
   - under `BonusMinPersonal` (3) personal points, no bonus.
3. **Everyone is placed by final score** in one list. Ties share a place. `ResultText` "`N` points (+4 pair)" or "`N` points".
4. AI partners have no placement; their catches count for the jar.

Why this is fair: the bonus (at most 4) is small next to a typical round's 10 to 25 personal catches, so a player who swept hard with a weak partner still places above the passenger in a winning pair. Partners also get different places, which gives the board a full roll order.

## Controls

`BP_GN_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 680 | Sweeps need to outpace drifting fireflies but stay steerable in pairs |
| `JumpZ` | 0 (keep 700) | A jump (apex about 250) clears a 150 net |
| `bCanBoost` | on, "BOOST" | A fast sweep, an escape from a net, or a shove into one |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | Flat meadow |

`BumpScale` on the game mode: 1.0. Shoving a rival into your net is a legitimate trip.

## Arena

Units are cm, relative to the meadow (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the campfire. `ViewScale` 1.5.

```
               top view, small meadow (not to scale)
   lake (scenery) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
   wall y +1600 ---- reeds (spawn) ---- reeds (spawn) ---- reeds
   |  lantern            rock                          lantern  |
   |        [log]                             [log]             |
   |                     (campfire r 120)                       |
   |  lantern   pair spawns on a ring r 1300, 500 apart   lantern|
   |              rock                    rock                  |
   wall y -1600 ----- tents and pines beyond -------------------
        x -2200                                        x +2200
```

- **Meadow:** flat, x -2200 to +2200, y -1600 to +1600 (44 x 32 m), invisible Pawn-only walls at the edges. A 12 m net fits across it about three times either way.
- **Obstacles** (all solid to balls; nets and fireflies pass through them):
  - the campfire at the centre (a stone ring, radius 120);
  - two log benches, 300 long, at (+/-900, -600);
  - three rocks, radius 80.
  They break up straight sweeps and give a ball something to hide a net behind.
- **Firefly spawns:** eight lanterns on posts round the edge and six reed beds along the lake side (y +1550). Fireflies drift inward from them.
- **Spawn markers:** 12, in six pairs (`Team` 0 to 5), each pair 500 apart on a ring of radius 1300, 92 above the ground.
- **Large meadow** (9 to 12 players, tagged `Extension`; the small walls `NoExtensionWall`): x -2800 to +2800, y -2000 to +2000, two more rocks, 12 spawn markers on radius 1700.
- **The lake** lies beyond the +Y wall, its surface 30 below the meadow, so the swarm visibly rises from the water.
- **Colour language:** meadow mid sage (safe), fireflies bright lime glow (score), nets glowing in their pair's colour (hazard to rivals, always moving with their pair).
- **Dusk lighting:** a low warm sun at the horizon behind the lake, a cool sky, lanterns and the campfire with warm point lights. Check that balls and rings still read: if the meadow goes too dark, lift its emissive rather than the sun.
- **Scenery** beyond the walls: tents, pines, a canoe on the shore, a jetty. Keep the pines over 6 m at least 2800 from the centre for the intro sweep.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_GlowNet_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Teams and Timer) | Tune variables; `bTeams` on, `TeamSize` 2, `BotClass` `BP_GN_Bot`; sets `TeamRankBonus` from the pair count at `StartMatch`; `NetTick` (0.05 s: catches and trips by distance), `Trip(Ball, Net)`, `Spill(Pair, Count, Where)`, `SpawnFly`, `Swarm` (60 s), `ResetArena`; game-state class `BP_GN_GS`, controller `BP_GN_PC`, pawn `BP_GN_Ball` |
| `BP_GN_GS` | `BP_Minigame_GS` | Replicated `SwarmAt` (server time, for the shimmer and HUD) |
| `BP_GN_PC` | `BP_Minigame_PC` | Movement defaults; per-player how-to card (partner's name); the tether: `bUsePull` on, and `GetPull(Pawn)` returns the direction to the partner scaled from `TetherPull` to `TetherPullMax` past `NetMax` (zero inside it), with `PullMax` 0.6 (Meltdown's piece; the owning machine adds it as input); idle takeover: after `IdleTakeover` with no input, runs the partner AI locally and injects movement through Enhanced Input (`InjectInputVectorForAction`, as `DevDrive` does), setting the replicated `bAIDriven` on its ball through a server event; creates `WBP_GN_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_GN_Ball` | `BP_Character` | `NetPole` (a 1.7 m pole held upright over the ball, absolute rotation, band in the pair colour); replicated `bAIDriven` |
| `BP_GN_Net` | Actor, replicated, one per pair | `PairIndex` (expose on spawn). Every machine finds the pair's two balls and stretches `SM_Camp_Net` between them each frame (scaled on X to the distance), taut or slack from the same distance rule; colour from `TeamColours`; hum volume from length. Visual only; the host's `NetTick` does the judging |
| `BP_GN_Firefly` | Actor, replicated | `Seed`, `BornAt`, `StartPos`, `bSpilled`, `GraceUntil` (expose on spawn). Every machine computes its position from the server clock: a home point drifting at 40 a second, turning to a seeded new heading every 4 s and turning back from the walls, plus a wobble of 120 and a height of 40 to 140. Caught: the host sets `CaughtBy` (pair), every machine flies it to the catcher's pole over 0.3 s, then the host destroys it |
| `BP_GN_Bot` | `BP_GN_Ball` | AI partner with no controller. Host only, in `BotTick` (0.1 s): keep 700 from its partner, on the side whose net line would cover more fireflies within 1000; stay level with the partner when it moves, so the net sweeps; jump when a rival's taut net is within 150 ahead. Speed 600 x (0.7 + 0.3 x `BotSkill`). The same logic, as a function, drives idle players on their own machines |
| `WBP_GN_HUD` | UserWidget | See UI |
| `DA_MG_GlowNet` | `BP_MinigameDefinition` | See UI; `MinPlayers` 4, `MaxPlayers` 12, `TeamSetup` 2 |

Shared pieces this game uses (see the [playbook](README.md#shared-pieces)); build any that don't exist yet as the playbook describes:

- **Team support** (Shunt!), in pairs mode: `TeamSize` 2, six team shapes and colours, the pair list on the scoreboard (more than two teams), bots, title and playlist rule. Required: don't start without it. If Shunt! built the team bar for two teams only, extend it to the column layout the Shunt! spec describes for more.
- **Pull as owner input** (Meltdown; see [its spec](meltdown.md)): `bUsePull`, `GetPull(Pawn)` and `PullVector` on `BP_Minigame_PC`, here pointing at the partner. Meltdown's boost-aim fix (the boost aims from the stick, not stick plus pull) matters here too: a boost with nothing held must not fire the ball at its partner.
- **Head-count scaling** (High and Dry): `PlayersAtStart` for the fly count and the large meadow.
- **Fun log** and **per-player pop** (Lightning Rod).

**Fun log** events: `score`, `lead` (value = pair), `catch` (value = pair), `trip` (player = tripped ball's player, value = fireflies spilled), `jumpnet` (a rival cleared a taut net by jumping), `taut` (once a second per pair: 1 taut, 0 not), `idle` (takeover started), `swarm`, `filler`.

## Networking

- The host decides every catch, trip and spill, by distance in `NetTick`, using the balls as the host sees them. Nothing is judged on a client.
- **Fireflies** don't replicate movement: every machine computes the path from `Seed`, `BornAt` and `StartPos` against `GetServerWorldTimeSeconds` (Lightning Rod's sparks pattern), so all machines agree and the host's check matches what players see.
- **Nets** are drawn on every machine from the balls' replicated positions. A client sees its partner about one round trip late, so the net it draws can sit up to 100 off the host's at 150 ms when the partner moves fast. `SweepRange` (50) and `TripRange` (40) are the dead zones. If clients often see a sweep miss that looked good, show catches only when the host confirms them (already the case) and widen `SweepRange` before anything else.
- **Jumping a net** is a height judgement on a client's ball (the slate's rule 9). `TripHeight` (120, against a resting centre of 25) is the generous dead zone: a ball is clear for most of a jump. Check from a client at 150 ms that a jump that clears on screen clears on the host.
- **Trips** launch through the shared launch path, so `TrustUntil` covers them. Count corrections at 150 ms.
- **The tether** is a pull added as owner input, so it predicts like normal input. **Idle takeover** runs on the owning machine for the same reason; the host never moves a client's ball.
- Jars replicate as `TeamScores`; call `ForceNetUpdate` on the game state at each catch and spill.

## UI

**Definition:**

- `DisplayName` GLOW NET.
- `Tagline` "Sweep the glow".
- `HowToPlay` "Net fireflies with your pal!" (28 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` firefly lime (0.7, 0.95, 0.3).
- `Icon`: two balls with a glowing net between them and three fireflies.

**How-to card, per player** (shared hook on the controller):

- `HowCardTitle` "PARTNER: `NAME`" (or "PARTNER: AI").
- `HowCardText` "Keep the net taut and sweep!" (28).
- Jump and boost rows shown. Shown in the ready check, the intro and the first 3 s of play.

**HUD (`WBP_GN_HUD`, over the shared HUD and team bar):**

- **Net chip**, bottom centre:
  - a `WBP_Pill` bar showing the distance to your partner against the 2 to 12 m band, with the band marked;
  - the label reads "NET ON" on your pair colour while taut, "TOO FAR" or "TOO CLOSE" on Slate, pulsing, when it isn't.
  - It is the main teaching element: a pair must always know whether their net works.
- **Partner pointer:** when your partner is off screen, a pair-colour arrow at the screen edge with their pair glyph.
- **Jars:** the shared team bar in its column form (more than two teams), one pill per pair with its glyph and jar count, sorted, your pair with the yellow focus rim.
- **Swarm warning:** "THE SWARM IN 2" under the clock from 58 s.
- **AI tag:** while your own ball is being driven, "AI DRIVING: MOVE TO TAKE OVER" with the `{move}` icon (`WBP_PromptLine`).

**In the world:**

- **Pair rings** under every ball (shared team support: six shapes), and the band on each ball's pole in the pair colour.
- **Nets** glow in the pair colour while taut, and hang dim and sagging when slack. The net's colour is the pair's, never the balls', so it doesn't fight customised colours.
- **Numbers:** a small "+1" rises over the credited ball at each catch.
- **Trip immune shimmer** on a tripped ball (the shared shimmer).

**Per-player pops:**

- For the credited player of a tripping pair: "TRIPPED `NAME`! +2" (pair colour).
- For a tripped player: "TRIPPED! -`N`" (red), with the spilled count.
- For a player who jumps a taut net: "HOPPED IT!" (Slate).

**Shouts** (global only): "THE SWARM!" at 60 s.

**Camera:** the default follow camera, pulled back a little (`ViewScale` 1.5) so a 12 m net fits on screen more often.

**Results:** the title from `WinnerName`; rows "`N` points (+4 pair)" or "`N` points".

## Art

Script `Tools/blender/assets/campsite.py` (`-- campsite`); import with `Tools/glow_net_import.py`; map with `Tools/glow_net_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Camp_Meadow` | Meadow 50 x 38 m (past the walls), 1 m thick, a worn path ring round the campfire. Origin at the centre of the top | `Grass` (`MI_Kit_CampGrass`), `Path` (`MI_Kit_CampPath`) | One flat box |
| `SM_Camp_MeadowLarge` | 62 x 46 m | Same | One flat box |
| `SM_Camp_Lake` | Lake sheet 70 x 30 m with a faceted shoreline and a sand strip. Origin at the middle of the shore edge, water at -0.3 m | `Water` (`MI_Kit_CampWater`), `Shore` (`MI_Kit_Sand`) | None |
| `SM_Camp_Net` | Unit net 1 m along X, 1.5 m tall: a cord frame with two crossing diagonals (a diamond pattern), a rope top edge. Origin at the bottom of the start end. Scaled on X to length at run time | `Cord` (`MI_Kit_CampNet`, recoloured per pair), `Rope` (`MI_Kit_Rope`) | None |
| `SM_Camp_NetSlack` | The same, sagging 0.5 m in the middle | Same | None |
| `SM_Camp_NetPole` | Bamboo pole 1.7 m, 0.06 m thick, with a band near the top. Origin at the foot | `Pole` (`MI_Kit_CampBamboo`), `Tint` (pair colour, through `MI_Kit_TeamMarker`) | None |
| `SM_Camp_Firefly` | Glowing bead 0.15 m with two small wings. Origin at the centre | `Glow` (`MI_Kit_CampFirefly`), `Wing` (`MI_Kit_Glass`) | None |
| `SM_Camp_Campfire` | Stone ring 2.4 m across with crossed logs; the flame is a separate low-poly cone. Origin at the foot centre | `Stone` (`MI_Kit_GraveStone`), `Log` (`MI_Kit_DockWoodDark`) | One cylinder-like hull (`UCX_`) |
| `SM_Camp_Flame` | Faceted flame, 1.2 m. Origin at the base | `M_Kit_BlastFire` | None |
| `SM_Camp_Log` | Log bench 3 m, 0.6 m thick, a few stubs. Origin at the foot centre | `Bark` (`MI_Kit_DockWoodDark`), `Cut` (`MI_Kit_DockWoodLight`) | One box |
| `SM_Camp_Rock` | Faceted rock, 1.6 m across, 1 m tall. Origin at the foot | `MI_Kit_GraveStone` | One convex hull |
| `SM_Camp_Lantern` | Lantern on a 2.5 m post with a glass box. Origin at the foot | `Post` (`MI_Kit_DockWood`), `Glass` (`MI_Kit_Sun`), `Iron` (`MI_Kit_Iron`) | None |
| `SM_Camp_Reeds` | Clump of reeds 2 m tall, 1.5 m across, with bulrush heads. Origin at the foot | `Reed` (`MI_Kit_CampReed`), `Head` (`MI_Kit_DockWoodDark`) | None |
| `SM_Camp_Tent` | Ridge tent 4 m long, 2 m tall, open flap. Origin at the foot centre | `Canvas` (`MI_Kit_CampCanvas`), `Pole` (`MI_Kit_DockWood`), `Rope` (`MI_Kit_Rope`) | None |
| `SM_Camp_Pine` | Pine 10 m, three stacked faceted cones. Origin at the foot | `Needle` (`MI_Kit_CampPine`), `Trunk` (`MI_Kit_DockWoodDark`) | None |
| `SM_Camp_Canoe` | Canoe 5 m. Origin at the centre of its keel | `Hull` (`MI_Kit_CandyRed`), `Wood` (`MI_Kit_DockWoodLight`) | None |
| `SM_Camp_Jetty` | 8 m wooden jetty on posts. Origin at the shore end | `MI_Kit_DockWood`, `MI_Kit_DockWoodDark` | None |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_CampGrass` | Sage (0.4, 0.55, 0.38) | `Variation` 0.12; emissive 0.08 = `Color` so it isn't black at dusk. Safe floor |
| `MI_Kit_CampPath` | Worn earth (0.6, 0.5, 0.38) | |
| `MI_Kit_CampWater` | Dusk water (0.1, 0.2, 0.35) | `Roughness` 0.2 |
| `MI_Kit_CampNet` | White (set per pair by a dynamic instance) | Emissive 1.2 = `Color` while taut, 0.2 while slack |
| `MI_Kit_CampFirefly` | Lime (0.75, 1.0, 0.3) | Emissive strength 6; red kept below green so it stays lime rather than white |
| `MI_Kit_CampCanvas` | Tent orange-tan (0.85, 0.55, 0.25) | |
| `MI_Kit_CampBamboo` | Bamboo (0.75, 0.65, 0.35) | |
| `MI_Kit_CampPine` | Dark pine (0.12, 0.28, 0.2) | |
| `MI_Kit_CampReed` | Reed green (0.45, 0.55, 0.25) | |

**Map** (`Tools/glow_net_build.py`, safe to rerun):

- meadow, campfire with flame and a warm point light, two logs, three rocks;
- the large meadow and its extra rocks tagged `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- invisible walls (Pawn only, 800 high; `ExtensionWall` / `NoExtensionWall`), 24 spawn markers in pairs with `Team` set;
- lake, shore, reeds (firefly spawns, tagged `FlySpawn`), lanterns (also `FlySpawn`) with warm lights, tents, pines, canoe and jetty;
- a low warm sun behind the lake, a cool dusk sky, light fog.

Add a `Gallery/Campsite` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Camp_Hum` | New, about 2 s, loopable | On each taut net, 3D, louder with length: you hear a rival net sweeping toward you. It must be heard |
| `S_Camp_Catch` | New | A catch: a soft glass chime, pitch rising for catches within 2 s of each other |
| `S_Camp_Trip` | New | A trip: a net twang and a bounce |
| `S_Camp_Spill` | New | Spilled fireflies: a tinkling burst |
| `S_Camp_Snap` | New | Your net going slack or taut: a soft twang (local only) |
| `S_Camp_Swarm` | New | A rising shimmer from 58 s: the swarm's warning. It must be heard |
| `S_Camp_Crickets` | New, 20 s loop | Ambient: crickets, water lapping, the fire |
| `S_Music_Camp`, `S_Music_CampIntense` | New, 38 s loops | Music; intense from 60 s |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_camp_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Strangers keep their net taut without talking (the chip and the tether are enough).
2. Trips feel fair: the tripped player saw the net.
3. Leading pairs are exposed: a third of a big jar is a real loss, so the lead changes.
4. Both partners feel they played; one strong partner doesn't carry a passenger to first place.

**What to measure** (fun log over five rounds with 4 windows and test players where needed, the host playing by hand; also two rounds where the host pairs with an AI partner):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Share of time each human pair's net is taut | Over 60% | Under 40%: widen the band or raise the tether |
| Catches per pair per minute | 12 to 30 | Under 8: too few fireflies or too small a `SweepRange` |
| Trips per round (4 pairs) | 4 to 12 | Under 2: nets never meet. Over 20: chaos, lower `TripRange` |
| Leading pair tripped at least once | 70% of rounds | Under 40%: leaders are safe |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| One partner's share of their pair's catches | 35 to 65% | Over 80% in most rounds: one strong player decides it, the other is a passenger |
| Best player in a losing pair places in the top half | 40% of rounds or more | Under 25%: raise personal weight or lower `PairBonusTop` |
| Pairs with an AI partner | Mid-table | Always first (AI too good) or always last (too weak) |
| Jumps that cleared a taut net | Some each round | None: the counterplay isn't found or doesn't work |

**Lazy tests:**

- STAND STILL: last, or tied for last, on 0. Idle takeover drives the ball after 5 s, but its catches give no personal points, and under `BonusMinPersonal` no pair bonus.
- WANDER: below anyone trying.
- Holding boost mustn't win: boosting wherever the ball rolls snaps the net slack.
- Sitting still as a "net post" while your partner sweeps round you mustn't pay the post: catches are credited to the faster partner.
- A pair parking a taut net across the middle mustn't win: check that fireflies drift past it too rarely to beat a sweeping pair.

**Kill criteria:** after two rounds of tuning (`NetMax` 1000 to 1600, `TetherPull` 0.2 to 0.5, `FlyPerPair` 2 to 5), either human pairs still keep the net taut under 40% of the time, or pairs with an AI partner beat all-human pairs in most rounds (coordination is worse than a bot), or one partner takes over 80% of the catches in most pairs. Then rework (a fixed-length net, or one player steering and the other only boosting) or drop the game.

**Script scenario:** `Tools/mp_test/glownet_round.py`, with 3 windows (two pairs: one human pair, one player with an AI partner).

1. In the ready check, check the pairs, rings and partner names on every machine.
2. Hold a client pair 600 apart. Check the net is taut on every machine; move them 1300 apart and check it is slack and the tether pull is felt (input added on the owner).
3. Sweep a firefly. Check the jar is +1 on every machine and the faster partner got the point.
4. Roll a client through the other pair's taut net. Check the trip, the bounce, the spill count and the same spilled fireflies on every machine. Repeat with a jump over the net: no trip.
5. Stop a client's input for 6 s. Check its own machine drives it, `bAIDriven` is set on every machine, and its catches go to the jar only.
6. Disconnect a client. Check its partner gets an AI partner within 1 s.
7. End the round. Check `WinnerName`, the placements (personal plus pair bonus) and nobody lifted, on every machine.
8. Repeat 4 at 150 ms of lag and count `Server: Error for` lines during the trip launch and the tether pull (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Glow Net to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Sweep the glow"). In its body link docs/minigames/glow-net.md and say it must be built after Shunt!'s
team support exists (it uses it in pairs mode). Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Glow Net grey-box from docs/minigames/glow-net.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. Build this only after Shunt!'s shared team support exists (split in StageBall,
TeamIndex, team rings, TeamBar, BP_MGModule_Teams, bots, WinnerName, the TeamSetup playlist rule); check
docs/minigame-framework.md and the playbook's shared pieces table, and if it isn't built, stop and tell me.
- Add pairs mode to the team support if it isn't there (TeamSize 2, six shapes and colours, the team bar's
  column layout for more than two teams).
- Use pull as owner input (PullVector), head-count scaling, the fun log and per-player pop if they exist; if
  not, build them as the playbook describes.
- Create it with Tools/new_minigame.py ("GlowNet", "GLOW NET", modules ["Score", "Timer"]), then swap Score
  for BP_MGModule_Teams, turn on bTeams with TeamSize 2 and BotClass BP_GN_Bot, and set the Timer to 75 s.
- Build the meadow from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section,
  small and large behind BP_ArenaExtension, with invisible walls, 24 paired spawn markers and FlySpawn points,
  from a rerunnable Tools/glow_net_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_GN_GS, BP_GN_PC
  (how-to card, tether, idle takeover on the owning machine), BP_GN_Ball (a thin cylinder as the pole),
  BP_GN_Net (a stretched thin cube), BP_GN_Firefly (a small glowing sphere on its deterministic path) and
  BP_GN_Bot.
- Use only the shared HUD, team bar and a plain text net state ("NET ON", "TOO FAR") for now.
- Fill DA_MG_GlowNet (MinPlayers 4, TeamSetup 2) and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 4 windows plus two with
the host paired with an AI partner, and report the fun_report numbers against the spec's Fun test table,
including the taut share and each partner's share of catches. Save as you go. Restart the editor before
trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Glow Net (docs/minigames/glow-net.md, Networking and Fun test sections). Write
Tools/mp_test/glownet_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
pairs, nets, every catch, trip, spill, jump-over, idle takeover and AI partner from the client side as well as
the host, compare firefly positions across machines at the same server time, and count movement corrections
during trips and the tether pull. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Glow Net HUD from the UI section of docs/minigames/glow-net.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the net chip, the
partner pointer and the column of pair jars, shown over a screenshot of the grey-box at 8 balls in four
pairs, and stop for me to pick. After I pick: build WBP_GN_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no
new texture per colour), finish the team bar's column layout if needed, and add the pops and numbers. Check
it by screenshot on host and client, at dusk lighting, with the net taut, slack and too close.
```

**Stage 4: art**

```
Make the Glow Net art from the Art section of docs/minigames/glow-net.md, following docs/art-kit.md. Write
Tools/blender/assets/campsite.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/glow_net_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Campsite group to KitGallery. Show me captures of each piece in the lit gallery and under the dusk
lighting, with nets in three pair colours taut and slack and a cloud of fireflies, before placing them. After
I approve, switch Tools/glow_net_build.py from grey-box to the real pieces, set the dusk sun, sky, fog and
lights, and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Glow Net sounds from the Sound section of docs/minigames/glow-net.md with a new
Tools/audio/make_camp_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the net hum in 3D from its length, catch chimes rising in a streak, trip, spill, the local snap, the
swarm shimmer from 58 s, the crickets and the intense music from 60 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Glow Net has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md (especially about pairs, AI partners and idle takeover). Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Shunt!'s team support confirmed built; pairs mode added
- [ ] Created with `new_minigame`; Teams module in place of Score; definition registered and enabled
- [ ] Grey-box playable; tether and idle takeover working
- [ ] Fun gate passed (numbers recorded below, including taut share and partner shares)
- [ ] Returns a full finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from trips or the tether; fireflies match across machines
- [ ] HUD mock-up picked; HUD, net chip, partner pointer, pair jars and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is crediting catches to the faster partner readable, or does it feel arbitrary? The alternative is splitting each catch evenly and ranking partners by trips caused.
- Should a late joiner with nobody to pair with get an AI partner and play, rather than spectate?
- Do six nets at 12 players stay readable, or does the large meadow need to be larger still?
- Should a partner be able to "call" the other (a ping on the jump button when standing still)? Only if playtests show pairs drifting despite the tether.

## Playtest notes

None yet.
