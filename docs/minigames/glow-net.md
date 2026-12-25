# Glow Net

**Status:** spec only, written 20 December 2026, points rules rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#25-glow-net); build with the [playbook](README.md). **Build it after [Shunt!](shunt.md)**: it needs Shunt!'s shared team support, used here for pairs. **Play the grey-box with four real people before any art**: it only works if two strangers find each other.

## At a glance

| | |
|---|---|
| Pitch | A glowing net stretches between you and your partner: sweep up fireflies, then bump your partner to bag the glow |
| Three words | Sweep the glow |
| Format | Pairs (up to six), score on a timer; pairs decide the places, partners are ordered inside their pair |
| Length | 75 s |
| Players | 4 to 12 (2 and 3 run with AI partners; best 6 to 10) |
| Cost | M. Built on the team support from Shunt! (pairs mode), pull as owner input (first built by Meltdown) for the partner tether |
| Modules | Teams (`BP_MGModule_Teams`, from Shunt!; `Unit` "fireflies"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/GlowNet` |
| Theme | A lakeside campsite at dusk: a mown meadow with a campfire, tents, lanterns on posts, reeds and a canoe at the water's edge, pines behind, the first stars |

**Changes from the ideas doc**, and why:

- **Bump to bag.** Swept fireflies only cling to the net. Partners must meet to bank them, so a pair has a job to do together, understood without talking. Until then the glow on the net is there to be lost.
- **A full order, not shared places.** Pairs are placed first. Each half of the net belongs to one partner, so the two still get places of their own and the board a full order.
- **The partner tether.** The ideas doc's main risk is strangers with no voice chat. Past 12 m the net goes slack and a gentle pull (pull as owner input) draws partners back together, so a pair can't drift apart for long without trying.
- **Idle partners are driven by their own machine**, not the host. A client's ball can't be steered by the host without corrections, so the takeover runs on the owning controller, as dev-mode test players do. What it catches counts for the pair only.
- **Jump over nets.** Nets are 1.5 m tall and a jump clears them. It gives a rival a skill answer to a net, and gives pairs a reason to sweep fast.
- **Clouds.** Fireflies come in clouds, not scattered over the meadow, so nets meet.

## Rules

1. **Pairs.** Players are split into pairs as they arrive (shared team support with `TeamSize` 2). Partners start side by side. An odd player gets an AI partner.
2. **The net** stretches between partners' balls: a glowing curtain from the ground to `NetTop` (150) high. It works while the partners are between `NetMin` (400) and `NetMax` (1200) apart, measured across the ground.
   - Closer than 4 m it is furled; further than 12 m it is slack. Either way it catches and trips nothing, and what already clings to it stays on.
3. **The tether.** Past `NetMax` each partner feels a pull toward the other (pull as owner input): `TetherPull` (0.3 of full input) at 1200, rising to `TetherPullMax` (0.6) at 1800.
4. **Fireflies come in clouds,** drifting between 40 and 140 above the ground, so a working net can always reach them.
   - Clouds at once (`CloudCount`): 1 with two pairs, 2 with three or four, 3 with five or six.
   - A cloud is `CloudFlies` (10) fireflies within `CloudRadius` (600), drifting at `CloudDrift` (120 a second). Ten is two full nets, so one pass can't empty it.
   - When it has `CloudLow` (2) or fewer left, or after `CloudLife` (12 s), the rest fly off. A new cloud rises after a glow of `CloudWarn` (2 s) at the spot.
   - It rises from a lantern or reed bed at least `CloudApart` (1200) from where the last one rose. Where there is a choice, not from one the leading pair is nearest to. That is the catch-up, and it needs no explaining.
5. **Sweeping.** A firefly within `SweepRange` (50) of a working net clings to it and glows there. **It isn't yours yet.**
   - A net holds `NetHold` (5). A full net catches nothing more until it is bagged, but it still trips rivals.
   - The net is two halves. A firefly belongs to the partner whose half it landed on.
6. **Bagging.** Get within `BagRange` (200, centre to centre) of your partner and everything on the net goes in the bag: 1 point each, never lost. It is a clear near-touch and needs no exact hit. The net works again once you are 4 m apart.
7. **Tripping.** A rival ball trips on a working net when:
   - its centre comes within `TripRange` (40) of the net line, across the ground;
   - it is at least `NetEndGap` (60) from both partners (touching a partner is an ordinary bump);
   - its centre is lower than `TripHeight` (120) above the ground (a jump clears it);
   - it isn't trip-immune.

   It doesn't matter whether the rival rolled into the net or the net swept over the rival.
8. **A tripped ball:**
   - is bounced back to the side it came from (`TripLaunch` 800, `TripLift` 300 up);
   - is immune to tripping for `TripImmune` (1.5 s);
   - **makes its pair drop every firefly on their net**, at most five. Bagged fireflies are safe. The dropped ones scatter 2 to 5 m round the tripped ball, can't be caught for `DropGrace` (0.6 s), then anybody can sweep them. They belong to no cloud and fly off after `DropLife` (10 s).

   The pair that owns the net scores nothing for the trip: the reward is lying on the grass. An empty net loses nothing. If two pairs trip each other in the same check, both drop.
9. **The swarm.** No ordinary cloud rises after 58 s. At `SwarmAt` (60 s), after a 2 s shimmer, the last clouds rise from the lake, each from its own reed bed. There are as many as during the round (1, 2 or 3).
   - Together they hold `SwarmBase` (10) + `SwarmPerPair` (2) x pairs, shared out evenly: 14 in one cloud for two pairs, 22 over three for six.
   - They drift in from the lake over separate parts of the meadow and stay until the end.
   - "BAG IT!" shows with 5 s left. **Fireflies still on a net at 75 s count for nothing.**
10. **Idle partners.** A player with no input for `IdleTakeover` (5 s) has their ball driven by the partner AI on their own machine, until they touch any input. An "AI" tag shows over the ball. Fireflies that land on its half meanwhile count for the pair but not for the player.
11. **Nobody falls out.** Invisible Pawn-only walls (800 high) round the meadow; the lake is scenery beyond the wall.

### Scoring, 25 December 2026

The first version paid 1 for every firefly the moment a net touched it, with fireflies all over the meadow. That was a collecting game with a net, close to the Cookie Run Richard scrapped, and each pair could sweep its own corner. Catches went to whichever partner was moving faster, which nobody could see. A trip took a third of the points already banked, and a player from a losing pair could come first. Five rules were compared on paper only:

| Option | Verdict |
|---|---|
| **Bump to bag** (fireflies cling to the net until partners meet) | **Chosen.** Two strangers have a job to do together, greed shows as lights on the net, and banked points are safe |
| Trips only, no fireflies | The safe play is to stand behind a parked net and wait |
| One big moth per two pairs, paid to the net that holds it | Red Rag Rodeo in pairs |
| Fireflies stay on the net and count at five bells | Ducks in a Row with a net in place of the line |
| The first version unchanged | All the faults above |

A second look added the limit of five a net, the 4 m gap before a net works and the wider cloud. Without them the first pair through takes the whole cloud, and the safest play is to twitch together and apart at 2 m. It also split the final swarm, which would have sent all twelve players to one spot.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the lake and meadow, the first cloud glowing in the reeds; each player's card names their partner |
| 0 to 5 s | Pairs start 500 apart, so the net works from the first second; the first full net and the "BUMP YOUR PARTNER" alert teach the bag |
| 5 to 58 s | Clouds rise in new places; pairs sweep, meet and part again; nets trip rivals and dropped fireflies are swept up |
| 58 s | A rising shimmer from the lake. No more ordinary clouds |
| 60 s | Shout "THE SWARM!"; the music switches to its intense version |
| 60 to 75 s | The last clouds drift in over separate parts of the meadow |
| 70 s | "BAG IT!": find your partner |
| 75 s | Results: the winning pair's names, then pairs in order with the partners ordered inside each |

## Tuning

All on `BP_MG_GlowNet_GM`, category `Tune` (team settings in category `Teams`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `NetMin`, `NetMax` | 400, 1200 | A higher `NetMin` makes partners spread further after bagging; a higher `NetMax` allows longer nets | Below 400 a pair can sweep and bag by twitching |
| `NetTop` | 150 | | Easier to jump |
| `NetHold` | 5 | More to lose, fewer meetings, and one pass empties a cloud | Partners meet all the time |
| `BagRange` | 200 | Bagging easier | Partners must nearly touch (keep well above the 50 of a real touch) |
| `TetherPull`, `TetherPullMax` | 0.3, 0.6 | Pairs stay together more | More freedom |
| `CloudCount` (2, 3 to 4, 5 to 6 pairs) | 1, 2, 3 | More to sweep, fewer fights | Every net at one cloud |
| `CloudFlies`, `CloudRadius` | 10, 600 | More catches; a wider cloud leaves more behind on each pass | Scarcer, more trips |
| `CloudDrift`, `CloudLife`, `CloudLow` | 120, 12 s, 2 | | |
| `CloudWarn`, `CloudApart` | 2 s, 1200 | More time and further to go | Clouds follow each other closely |
| `SweepRange` | 50 | Easier catches | Sweeping needs aim |
| `TripRange`, `NetEndGap` | 40, 60 | Nets more dangerous | |
| `TripHeight` | 120 | Jumps must be higher to clear | Jumps clear easily |
| `TripLaunch`, `TripLift` | 800, 300 | Longer setback | |
| `TripImmune` | 1.5 s | | |
| `TripProof` | 200 | The host believes more of what the tripped player's machine saw | Trips are refused under lag |
| `DropGrace`, `DropLife` | 0.6 s, 10 s | Dropped fireflies scatter further, and lie longer | The tripping net gets them |
| `SwarmAt`, `SwarmBase`, `SwarmPerPair` | 60 s, 10, 2 | Bigger finale | |
| `IdleTakeover` | 5 s | | |
| `bTeamFirst` (category Teams) | on | Pairs always decide the places. | |
| `BotSkill` (category Teams) | 0.6 | AI partners better | |

## Player counts

| Players | Pairs | Clouds | Meadow | Notes |
|---|---|---|---|---|
| 2 | 2: each player with an AI partner | 1 | Small | Leans on AI; `MinPlayers` 4 keeps it out of the playlist at 2, but free play and the dev menu still run |
| 3 | 2: one human pair, one player with AI | 1 | Small | Same |
| 4 | 2 | 1 | Small | The smallest real game |
| 5, 7 | 3, 4 (one AI partner) | 2 | Small | Odd counts always get one AI partner |
| 6, 8 | 3, 4 | 2 | Small | |
| 9, 11 | 5, 6 (one AI partner) | 3 | Large (`BP_ArenaExtension`, `MinPlayers` 9) | |
| 10, 12 | 5, 6 | 3 | Large | Six nets crisscrossing; check readability |

- **A player who leaves mid-game:** their partner gets an AI partner at the leaver's ball within 1 s. The bag and what is on the net are kept. The leaver is unranked.
- **A late joiner** replaces an AI partner if there is one (the bot is removed), or else waits for the next round as a spectator (there is no one to pair with).
- **Idle players** are driven on their own machine after 5 s (rule 10).

## Finishing order

From the shared Teams module (see [Shunt!](shunt.md#shared-team-support)) in pairs mode, with `bTeamFirst` on:

1. **Pairs are ranked** by bagged fireflies. The title is "`NAME` & `NAME` WIN!" (`WinnerName`), or "DRAW!" if the top pairs tie. Nobody gets the single winner lift.
2. **Both partners place above everybody in a lower pair.** Inside a pair, whoever has more bagged fireflies from their own half of the net comes first. A partner on 0 is second in their own pair.
3. **Tied pairs** are put in one list together, by the same personal numbers.
4. **An idle player** places last of all, whatever their pair did. Idle means they never moved enough to keep the computer from taking over their ball: it drove from the first seconds and they never took it back. Somebody who played and then stopped isn't idle.
5. Equal numbers inside a pair, or among tied pairs, share a place, and the shared [dice roll-off](../minigame-framework.md#tie-break-dice-roll-off) settles it. `ResultText` is "Pair bagged 38, you 21".
6. AI partners have no placement; what they catch counts for the pair.

## Controls

`BP_GN_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 680 | Sweeps need to outpace drifting fireflies but stay steerable in pairs |
| `JumpZ` | 0 (keep 700) | A jump (apex about 250) clears a 150 net |
| `bCanBoost` | on, "BOOST" | A fast sweep, a dash to your partner, an escape from a net, or a shove into one |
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
- **Cloud spots:** eight lanterns on posts round the edge and six reed beds along the lake side (y +1550). Clouds rise there and drift inward. The spot glows for 2 s first.
- **Spawn markers:** 12, in six pairs (`Team` 0 to 5), each pair 500 apart on a ring of radius 1300, 92 above the ground.
- **Large meadow** (9 to 12 players, tagged `Extension`; the small walls `NoExtensionWall`): x -2800 to +2800, y -2000 to +2000, two more rocks, 12 spawn markers on radius 1700.
- **The lake** lies beyond the +Y wall, its surface 30 below the meadow, so the last clouds visibly rise from the water.
- **Colour language:** meadow mid sage (safe), fireflies bright lime glow (score), on the grass or on a net, nets glowing in their pair's colour (hazard to rivals, always moving with their pair).
- **Dusk lighting:** a low warm sun at the horizon behind the lake, a cool sky, lanterns and the campfire with warm point lights. Check that balls and rings still read: if the meadow goes too dark, lift its emissive rather than the sun.
- **Scenery** beyond the walls: tents, pines, a canoe on the shore, a jetty. Keep the pines over 6 m at least 2800 from the centre for the intro sweep.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_GlowNet_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Teams and Timer) | Tune variables; `bTeams` and `bTeamFirst` on, `TeamSize` 2, `BotClass` `BP_GN_Bot`; `NetTick` (0.05 s: catches, bags, and trips of the host's own and AI balls, by distance), `NetTouch` (trips reported by a client), `Bag(Pair)`, `Trip(Ball, Net)`, `Drop(Pair, Where)`, `CloudTick` (when a cloud ends, where the next rises), `Swarm` (60 s), `ResetArena`; game-state class `BP_GN_GS`, controller `BP_GN_PC`, pawn `BP_GN_Ball` |
| `BP_GN_GS` | `BP_Minigame_GS` | Replicated `SwarmAt` (server time, for the shimmer and HUD) and, per pair, the number on the net |
| `BP_GN_PC` | `BP_Minigame_PC` | Movement defaults; per-player how-to card (partner's name); the tether: `bUsePull` on, and `GetPull(Pawn)` returns the direction to the partner scaled from `TetherPull` to `TetherPullMax` past `NetMax` (zero inside it), with `PullMax` 0.6 (Meltdown's piece; the owning machine adds it as input); idle takeover: after `IdleTakeover` with no input, runs the partner AI locally and injects movement through Enhanced Input (`InjectInputVectorForAction`, as `DevDrive` does), setting the replicated `bAIDriven` on its ball through a server event; reports its own ball's trips; `bUseHudFrame` and `FeedHud`; the ground arrow to the partner |
| `BP_GN_Ball` | `BP_Character` | `NetPole` (a 1.7 m pole held upright over the ball, absolute rotation, band in the pair colour); replicated `bAIDriven` |
| `BP_GN_Net` | Actor, replicated, one per pair | `PairIndex` (expose on spawn). Every machine finds the pair's two balls and stretches `SM_Camp_Net` between them each frame (scaled on X to the distance), taut, slack or furled from the same distance rule; colour from `TeamColours`; hum volume from length. No collision |
| `BP_GN_Cloud` | Actor, replicated | `Seed`, `RiseAt`, `StartPos`, `Heading`, `EndsAt` (expose on spawn). Glows at its spot for `CloudWarn`, then every machine moves its centre from the server clock, turning it back from the walls |
| `BP_GN_Firefly` | Actor, replicated | Replicated state: in a cloud (cloud, `Seed`), clinging (pair, place along the net from 0 to 1, whose it is), or dropped (`StartPos`, `DroppedAt`). Every machine computes its position: round its cloud's centre from the seed and the server clock, with a wobble of 120 and a height of 40 to 140; or at its place on the net, from the two balls; or scattering from the tripped ball. Bagged: it flies up its owner's pole over 0.3 s, then the host destroys it |
| `BP_GN_Bot` | `BP_GN_Ball` | AI partner with no controller. Host only, in `BotTick` (0.1 s): keep 700 from its partner, on the side whose net line would cover more fireflies within 1000; stay level with the partner when it moves, so the net sweeps; jump when a rival's working net is within 150 ahead. Come in to bag when the net is full, when the partner turns towards it with anything on the net, or in the last 5 s. Speed 600 x (0.7 + 0.3 x `BotSkill`). The same logic, as a function, drives idle players on their own machines |
| `DA_MG_GlowNet` | `BP_MinigameDefinition` | See UI; `MinPlayers` 4, `MaxPlayers` 12, `TeamSetup` 2 |

Shared pieces this game uses (see the [playbook](README.md#shared-pieces)); build any that don't exist yet as the playbook describes:

- **Team support** (Shunt!), in pairs mode: `TeamSize` 2, six team shapes and colours, a total for every pair, `bTeamFirst`, bots, title and playlist rule. Required: don't start without it. If Shunt! built the totals for two teams only, extend them to the list its spec describes for more.
- **Pull as owner input** (Meltdown; see [its spec](meltdown.md#shared-piece-pull-as-owner-input)): `bUsePull`, `GetPull(Pawn)` and `PullVector`, here pointing at the partner. It was built inside `BP_MD_PC` and `BP_MD_GS`, not in the shared bases, so copy it from there into `BP_GN_PC`. Meltdown's boost-aim fix (the boost aims from the stick, not stick plus pull) matters here too: a boost with nothing held must not fire the ball at its partner.
- **Head-count scaling** (High and Dry): `PlayersAtStart` for the clouds and the large meadow.
- **Fun log** and **per-player pop** (Lightning Rod).

**Fun log** events: `score`, `lead` (value = pair), `cloud` (a cloud rises), `sweep` (value = number on the net), `bag` (value = fireflies bagged), `trip` (player = tripped ball's player, value = fireflies dropped), `jumpnet` (a rival cleared a working net by jumping), `idle` (takeover started), `swarm`, `filler`.

## Networking

- The host decides every catch, bag, trip and drop. Catches and bags are distance checks in `NetTick`, from the balls as the host sees them.
- **Clouds and fireflies** don't replicate movement: every machine computes the path from the replicated start, seed and server clock (Lightning Rod's sparks pattern), so the host's check matches what players see. Clients run about one trip late, so add half the ping, as Gate Crashers and Hey Presto do.
- **Nets** are drawn on every machine from the balls' replicated positions. A client sees its partner about one round trip late, so the net it draws can sit up to 100 off the host's at 150 ms when the partner moves fast. Show a catch only when the host confirms it. If clients often see a sweep miss that looked good, widen `SweepRange` before anything else.
- **Bagging** needs no exact hit, which is why `BagRange` is four times a real touch. Try it at 150 ms with two client partners rolling at each other. Show the count leaving the net only on the host's answer.
- **Trips are reported by the tripped player's own machine:** its ball met a net as drawn there, lower than `TripHeight` on its own copy, so a jump that clears on screen clears. The host accepts it if that net was working and within `TripProof` (200) of the ball in the last 0.5 s, and the ball wasn't immune. The host judges its own and AI balls. Test this at 150 ms before any art. With at most five fireflies on a net and the bag safe, one bad call costs little.
- **Trip launches** go through `LaunchCharacter_Multicast`, which hands a client's launch to its owner first ([networking](../unreal/networking.md#movement-and-bouncing)).
- **The tether** is a pull added as owner input, so it predicts like normal input. **Idle takeover** runs on the owning machine for the same reason; the host never moves a client's ball.
- Bags replicate as `TeamScores`; call `ForceNetUpdate` on the game state at each bag and drop.

## UI

**Definition:**

- `DisplayName` GLOW NET.
- `Tagline` "Sweep the glow".
- `WinRule` "Most bagged wins".
- `HowToPlay`, three lines: "Sweep fireflies with the net between you." / "Net full? Bump your partner to bag it." / "Hit a rival net and you drop your fireflies."
- `Controls`: Move, Jump, Boost.
- `AccentColour` firefly lime (0.7, 0.95, 0.3).
- `Icon`: two balls with a glowing net between them and three fireflies.

**How-to card, per player** (shared hook on the controller):

- `HowCardTitle` "PARTNER: `NAME`" (or "PARTNER: AI").
- `HowCardText` "Sweep together, then bump to bag."
- Jump and boost rows shown.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Net meter** (`SetMeter`, in your pair's colour): how full the net is, with the count as its tag, "3/5". It is the main teaching element, with the alert below.
- **"BUMP YOUR PARTNER"** (`SetHeldAlert`) while the net is full.
- **"BAG IT!"** (`SetHeldAlert`, urgent) in the last 5 s.
- **Status** (`SetStatus`), bottom right: "NET ON" in your pair's colour while the net works, "TOO FAR" in Slate past 12 m, "NET OFF" in Slate under 4 m. While your own ball is being driven: "AI IS DRIVING. MOVE TO PLAY".
- **Pair totals:** bagged fireflies, from the shared team support's list for more than two teams, sorted, your pair marked.
- **Swarm warning:** a held alert, "THE SWARM IN 2", from 58 s.

**In the world:**

- **Ground arrow** in front of your own ball, on your screen only, in your pair's colour, towards your partner when they are off screen or the net is full.
- **Pair rings** under every ball (shared team support: six shapes), and the band on each ball's pole in the pair colour.
- **Nets** glow in the pair colour while they work, and hang dim when slack or furled. The net's colour is the pair's, never the balls', so it doesn't fight customised colours.
- **Fireflies on a net** sit where they landed and keep glowing, so every rival sees how much there is to knock off.
- **Next cloud:** its lantern or reed bed glows lime for 2 s before it rises.
- **Numbers:** "+5" rises over both partners when they bag.
- **Trip immune shimmer** on a tripped ball (the shared shimmer).

**Per-player pops:**

- For both partners: "BAGGED 5!" (pair colour).
- For both players of a tripped pair: "TRIPPED! 4 DROPPED" (red), or "TRIPPED!" with an empty net.
- For the pair whose net it was: "TRIPPED `NAME`!" (pair colour), with no points.
- For a player who jumps a working net: "HOPPED IT!" (Slate).

**Shouts** (global only): "THE SWARM!" at 60 s.

**Camera:** the default follow camera, pulled back a little (`ViewScale` 1.5) so a 12 m net fits on screen more often.

**Results:** the title from `WinnerName`; rows "Pair bagged 38, you 21".

## Art

Script `Tools/blender/assets/campsite.py` (`-- campsite`); import with `Tools/glow_net_import.py`; map with `Tools/glow_net_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Camp_Meadow` | Meadow 50 x 38 m (past the walls), 1 m thick, a worn path ring round the campfire. Origin at the centre of the top | `Grass` (`MI_Kit_CampGrass`), `Path` (`MI_Kit_CampPath`) | One flat box |
| `SM_Camp_MeadowLarge` | 62 x 46 m | Same | One flat box |
| `SM_Camp_Lake` | Lake sheet 70 x 30 m with a faceted shoreline and a sand strip. Origin at the middle of the shore edge, water at -0.3 m | `Water` (`MI_Kit_CampWater`), `Shore` (`MI_Kit_Sand`) | None |
| `SM_Camp_Net` | Unit net 1 m along X, 1.5 m tall: a cord frame with two crossing diagonals (a diamond pattern), a rope top edge. Origin at the bottom of the start end. Scaled on X to length at run time | `Cord` (`MI_Kit_CampNet`, recoloured per pair), `Rope` (`MI_Kit_Rope`) | None |
| `SM_Camp_NetSlack` | The same, sagging 0.5 m in the middle. Also used while furled | Same | None |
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
- lake, shore, reeds (cloud spots, tagged `FlySpawn`), lanterns (also `FlySpawn`) with warm lights, tents, pines, canoe and jetty;
- a low warm sun behind the lake, a cool dusk sky, light fog.

Add a `Gallery/Campsite` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Camp_Hum` | New, about 2 s, loopable | On each working net, 3D, louder with length: you hear a rival net sweeping toward you. It must be heard |
| `S_Camp_Catch` | New | A firefly clinging to the net: a soft glass chime, higher for each one up to five |
| `S_Camp_Bag` | New | A bag: the chimes run together into one warm chord |
| `S_Camp_Trip` | New | A trip: a net twang and a bounce |
| `S_Camp_Drop` | New | Dropped fireflies: a tinkling burst |
| `S_Camp_Snap` | New | Your net starting or stopping to work: a soft twang (local only) |
| `S_Camp_Swarm` | New | A rising shimmer from 58 s: the swarm's warning. A quieter version for each ordinary cloud's 2 s glow. It must be heard |
| `S_Camp_Crickets` | New, 20 s loop | Ambient: crickets, water lapping, the fire |
| `S_Music_Camp`, `S_Music_CampIntense` | New, 38 s loops | Music; intense from 60 s |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_camp_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**First, with four real people on the grey-box, before any art:** do two strangers find each other to bag without being told twice? If they don't bump on purpose within the first 20 s, drop the game.

**When playing, look for:**

1. Does a pair always have something to do, or does the first pair to a cloud take the lot?
2. Do trips feel fair: did you see the net?
3. Is there time to knock fireflies off a full net before it is bagged?
4. Does it still feel like a collecting game? That is the kind Richard has rejected.
5. Do the last seconds send you to your partner?

**Script:** `Tools/mp_test/glownet_round.py`, host and one client, with a dev-only `ForcePair` (off) that puts the two in one pair against two AI partners.

1. As two pairs: both windows show the same pairs, rings, partner names and cloud.
2. Sweep a cloud with the client and its partner. Five fireflies cling, both windows show 5/5, and the sixth isn't caught.
3. Roll the client into the host's working net. It bounces, its pair drops everything, and both windows show the same fireflies on the grass. Bagged ones stay. Again with a jump over the net: no trip.
4. With `ForcePair` on: sweep, then roll the two balls at each other. The net empties into the bag on both windows, and catches nothing until they are 4 m apart.
5. Stop the client's input for 6 s. Its own machine drives it, and what lands on its half counts for the pair only.
6. Play the round out: the swarm rises, a net still loaded at 75 s pays nothing, and both windows agree on pairs first, then partners. A second round starts clean.

Then once at 150 ms with two clients as partners: step 3, and step 4 with the clients rolling at each other.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Glow Net to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Sweep the glow"). In its body link docs/minigames/glow-net.md and say it must be built after Shunt!'s
team support exists (it uses it in pairs mode). Don't change any other card.
```

**Stage 1: grey-box, played before any art**

```
Build the Glow Net grey-box from docs/minigames/glow-net.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. Build this only after Shunt!'s shared team support exists (split in StageBall,
TeamIndex, team rings and totals, BP_MGModule_Teams with bTeamFirst, bots, the TeamSetup playlist rule); check
docs/minigame-framework.md and the playbook's shared pieces table, and if it isn't built, stop and tell me.
- Add pairs mode to the team support if it isn't there (TeamSize 2, six shapes and colours, totals for
  more than two teams).
- Copy pull as owner input (GetPull and the stick-aimed boost) from BP_MD_GS and BP_MD_PC into BP_GN_PC. Use
  head-count scaling, the fun log and per-player pop from the shared bases.
- Create it with Tools/new_minigame.py ("GlowNet", "GLOW NET", modules ["Score", "Timer"]), then swap Score
  for BP_MGModule_Teams, turn on bTeams and bTeamFirst with TeamSize 2 and
  BotClass BP_GN_Bot, and set the Timer to 75 s.
- Build the meadow from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section,
  small and large behind BP_ArenaExtension, with invisible walls, 24 paired spawn markers and FlySpawn points,
  from a rerunnable Tools/glow_net_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_GN_GS, BP_GN_PC
  (how-to card, tether, idle takeover on the owning machine), BP_GN_Ball (a thin cylinder as the pole),
  BP_GN_Net (a stretched thin cube), BP_GN_Cloud, BP_GN_Firefly (a small glowing sphere, in a cloud, on a net
  or dropped) and BP_GN_Bot.
- Use only the shared HUD frame for now: the net meter "3/5", "BUMP YOUR PARTNER" and "NET ON" / "TOO FAR".
- Fill DA_MG_GlowNet (MinPlayers 4, TeamSetup 2) and enable it.
Then run the script in the spec's What to check section, with its 150 ms pass, and tell me it's ready to try
with four real people. Save as you go. Restart the editor before trusting a play test after editing graphs by
script. Don't start art or custom UI: if strangers don't bump to bag, the game is dropped.
```

**Stage 2: network**

```
Network-test Glow Net (docs/minigames/glow-net.md, Networking and What to check sections). Run
Tools/mp_test/glownet_round.py with the host and one client, then its 150 ms pass with two clients as partners.
Check pairs, clouds, every catch, bag, trip, drop, jump-over, idle takeover and AI partner from the client side
as well as the host, compare firefly positions across machines at the same server time, and look for movement
corrections during trips and the tether pull. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md.
```

**Stage 3: UI**

```
Fill the shared HUD frame for Glow Net from the UI section of docs/minigames/glow-net.md: bUseHudFrame and FeedHud
on BP_GN_PC, no widget of its own. Add the ground arrow to the partner, the pops and the numbers. Show me captures
from the host and the client, at dusk lighting, with the net empty, full, too far apart and furled.
```

**Stage 4: art**

```
Make the Glow Net art from the Art section of docs/minigames/glow-net.md, following docs/art-kit.md. Write
Tools/blender/assets/campsite.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/glow_net_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Campsite group to KitGallery. Show me captures of each piece in the lit gallery and under the dusk
lighting, with nets in three pair colours (taut and slack, empty and holding five fireflies) and a cloud of
ten, before placing them.
After I approve, switch Tools/glow_net_build.py from grey-box to the real pieces, set the dusk sun, sky, fog
and lights, and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Glow Net sounds from the Sound section of docs/minigames/glow-net.md with a new
Tools/audio/make_camp_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the net hum in 3D from its length, chimes rising to five, bag, trip, drop, the local snap, the cloud and
swarm shimmers, the crickets and the intense music from 60 s. Tell me which ones I need to listen to.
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
- [ ] Shunt!'s team support confirmed built, with `bTeamFirst`; pairs mode added
- [ ] Created with `new_minigame`; Teams module in place of Score; definition registered and enabled
- [ ] Playable: clouds, clinging, bagging, trips, drops, swarm, tether and idle takeover
- [ ] Trips and bags checked at 150 ms
- [ ] Four real people have played the grey-box, and strangers bump to bag
- [ ] Returns a full finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round; fireflies match across machines
- [ ] HUD frame filled; ground arrow and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should playlists allow it with 2 or 3 players? `MinPlayers` stays at 4 because smaller games lean on AI partners. Bumping makes a bot partner work better, since it comes in when you turn towards it.
- Should a late joiner with nobody to pair with get an AI partner and play, rather than spectate?
- Do six nets at 12 players stay readable, or does the large meadow need to be larger still?
- Should a partner be able to "call" the other (a ping on the jump button when standing still)? Only if pairs still drift apart when you play, despite the tether.

## Playtest notes

None yet.
