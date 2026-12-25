# Up and Away

**Status:** built in UE 5.9 on 21 December 2026, tested by script only. See [playtest notes](#playtest-notes) for failures and outstanding checks. From [minigame-ideas.md](../minigame-ideas.md#5-up-and-away); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Not enough seats: each basket takes an exact number of balls, and the best balloon leaves last |
| Three words | Grab a seat |
| Format | Micro-game, ends on an event, a full finishing order with no points |
| Length | 40 s |
| Players | 3 to 12 (best 6 to 12) |
| Cost | S. Uses the head-count scaling, `MinPlayers` filter and telegraph kit from High and Dry, and the fun log and per-player pop from Lightning Rod |
| Modules | Timer (`Duration` 40). No Score: the game mode writes placements |
| Folder | `Content/BallMania/Minigames/UpAndAway` |
| Theme | Hot-air balloon fair on a terraced grassy hill: striped balloons tethered at each level, bunting, a gold balloon at the summit |

## Rules

1. Balls start round the foot of the hill (12 `BP_MinigameSpawn` markers).
2. **Baskets** stand on the hill, each tethered under a balloon. Each has:
   - a number of **seats**, shown as pips on its rim;
   - a **label** such as "6TH", showing its place if every higher seat fills;
   - a **lift time**.

   Lower baskets leave sooner. The summit has one seat. Later flights beat earlier flights and empty seats never count.
3. **Sitting:** a basket is a ring of wicker 90 high with no lid. A ball is in it when its centre is within the inner radius less 15 and between the basket floor and 300 above the rim (so a seated ball that jumps stays seated). Rolling can't get you in; you jump in.
4. **Full baskets can't be overloaded.** A ball that jumps into a full basket always takes a seat, and the unguarded sitter nearest it is thrown out (launched up 600 and out 450 from the basket centre). A ball that has just taken its seat is guarded for `GuardSeconds` (1.5). If every sitter is guarded, the newcomer is thrown out instead. So the only way into a full basket is to land on someone.
5. **Lift-off:** `LiftWarn` (3) seconds before a basket lifts, its burner roars, its pips flash and a ring closes round it. At its lift time, whoever is seated rides: they are placed, and their ball stays in the basket as it rises. A basket lifts on time whether it is full or not.
6. **The summit balloon** comes down late. A disc telegraph marks the summit pad from `SummitLandAt` - 3 s; at `SummitLandAt` (26 s) the host launches any ball on the pad clear (out 500, up 300) and clears campers again at 26.25 s when the rim opens. A fresh outside-to-inside crossing is required after opening. It has one seat and lifts at `SummitLiftAt` (38 s).
7. **Sandbags:** each lower rider gets one. While riding, move aims a target on the hill within `AimRadius` (1200) of the point under their balloon, and boost drops it.
   - It falls for `SandbagFall` (1.2 s) under a disc telegraph.
   - On landing, every grounded or low ball within `SandbagRadius` (200 horizontally and 145 vertically) is launched out 700 and up 400. A seated ball hit by a sandbag loses its seat.
   - The server must receive the drop by 36.8 s so it can land by 38 s. Late drops keep the bag and report the cutoff. Simultaneous impacts count against a single snapshot and combine their directions into one launch per ball.
8. **Placing:**
   - A ball’s place is one plus the number of actual finishers ahead. Count riders on later flights first. Riders on the same flight tie. The numbers on the balloons are labels only.
   - Balls left on the hill rank below every rider, by how recently they were last seated (latest highest). Balls never seated share last.
9. **The end:** at `SummitLiftAt` every ball freezes, the finale camera follows the gold balloon up (`FinalePoint` at the summit), `bFinale` clears at 39.5 and the Timer ends the game at 40.
10. **Nobody falls out.** A fence of bunting posts round the foot hides invisible Pawn-only walls (800 high). There is no fall zone.

Changes from the ideas doc: the summit balloon lands at 26 s instead of standing there from the start, so the one-seat basket isn't a 30-second king of the hill and the end has a second phase. Sitting and eviction are spelt out as host volume checks with a short guard, since "ram a sitter out" needs a rule the host can judge.

## Round timeline

Times for 7 to 12 players; see Player counts for smaller lobbies.

| Time | What happens |
|---|---|
| Intro | The shared sweep circles the hill past each balloon and its place board; the burner roars once during the countdown |
| 0 to 9 s | Everyone picks: the low basket now, or climb for a better one |
| 9 s | B1's burner roars, "6TH LEAVING!" |
| 12 s | B1 lifts with its riders. They get a sandbag each |
| 17 to 20 s | B2 warns and lifts |
| 23 s | "LAST BALLOON!"; disc telegraph on the summit pad |
| 25 to 28 s | B3 warns and lifts |
| 26 s | The gold balloon lands on the summit. The music switches to its intense version |
| 26 to 38 s | One seat, everyone left on the hill, sandbags falling |
| 35 s | Gold burner roars, "LAST SEAT!" |
| 38 s | The gold balloon lifts; finale camera |
| 40 s | Results by place |

## Tuning

All on `BP_MG_UpAndAway_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `SeatFraction` | 0.667 | More riders, fewer on the hill | A fiercer scramble |
| `LiftTimes` | 12, 20, 28 (two baskets: 12, 24; one: 16) | Give longer to decide | Shorten the game |
| `LiftWarn` | 3 | More time to react to a lift | |
| `SummitLandAt`, `SummitLiftAt` | 26, 38 | | Shorter summit fight (if it drags) |
| `GuardSeconds` | 1.5 | Harder to steal a seat straight back | More seat churn |
| `ThrowUp`, `ThrowOut` | 600, 450 | Throw losers further from the basket | Let them retry faster |
| `AimRadius` | 1200 | Riders reach more of the hill | Sandbags only near the balloon's path |
| `SandbagFall` | 1.2 | Easier to dodge | Harder to dodge |
| `SandbagRadius` | 200 | Bigger hits | More precise drops |
| `BumpScale` | 1.0 | | Calmer ramps (0.8 if ramps are chaos) |

## Player counts

Total seats = max(number of active balloons, round(`SeatFraction` x players)). This honours the four-player table and guarantees a seat on each active balloon. The summit always has 1; the rest go round-robin over the lower baskets, starting with B1. Worked out in `OnPlayersKnown`.

| Players | Baskets and seats (lift time) | Places carried | Left on the hill | Notes |
|---|---|---|---|---|
| 2 | Never drawn (Richard, 21 December 2026: 3+ only, no two-player version) | — | — | The playlist and the lobby's chosen game filter it out; the map still guards against direct travel |
| 3 | B1 1 (16 s), summit | 2nd, 1st | 1 | Thin, as the ideas doc warns |
| 4 to 5 | B1 1 (12 s), B2 1 (24 s), summit | 3rd, 2nd, 1st | 1 to 2 | Every seat is one ball's |
| 6 | B1 2, B2 1, summit | 3rd, 2nd, 1st | 2 | |
| 7 to 8 | B1 2, B2 1, B3 1 (12, 20, 28 s), summit | 4th, 3rd, 2nd, 1st | 2 to 3 | |
| 9 to 12 | B1 2 to 3, B2 2, B3 1 to 2, summit | e.g. at 12: 6th, 4th, 2nd, 1st | 3 to 4 | Large foot ring (`BP_ArenaExtension`, `MinPlayers` 9) |

Each basket is the 1-, 2- or 3-seat mesh for its seat count, set in `OnPlayersKnown`. Unused baskets (B3 below 7 players) are hidden with their balloons.

## Finishing order

The game mode writes every placement, then calls the parent `FinishMinigame`, as Zombie Tag does. No Score module.

A single B1 rider with two empty higher balloons, one player who gave up a seat and two never-seated players produces **1, 2, 3, 3**. With no riders, the most recent hill entry leads. All never-seated players tie for first if no one ever boarded. Departed players and unranked late arrivals contribute no places.

`ResultText` names the flight or last successful entry. The shared results roll-off retains equal `Placement` values and computes a strict `FinalOrder` and `ResolvedRank` for awards and board turns. The winner shot and one round win require a valid first player with both place and resolved rank one. Gold need not have a rider.

## Controls

`BP_UA_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | The summit is about 6 s from the foot, so every basket is in reach |
| `JumpZ` | 0 (keep 700) | Apex about 250: clears a 90 rim easily |
| `bCanBoost` | on, "BOOST" | Rams on the ramps. While riding, the same button drops the sandbag |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | Slope speed would make the hill a slide down to B1 |

While riding, the ball is frozen, so the shared boost refuses. `BP_UA_PC` handles `IA_Boost` itself while `bInFlight` and moves the aim with `IA_Move`. The child boost action also calls inherited `DoBoost` on foot. Relying on both action bindings left Shift inert on host and client.

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the foot meadow (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the hill's centre at meadow height. `ViewScale` 1.4.

```
            side view (not to scale)
                       [gold] summit r 400, z 900
               B3 __/          \__
        tier 2 r 1000, z 600        \__ ramp
     B2 __/                             \__
  tier 1 r 1700, z 300                      \__
 ___/ B1  meadow r 2600 (small 2200), z 0       \___ fence
```

- **Meadow:** flat grass out to radius 2600 (2200 for 3 to 8 players. The grass continues to 2700. The outer fence is tagged `Extension`, with the matching walls `ExtensionWall` / `NoExtensionWall`). Spawn markers on a circle of radius 2000 (1800 small), 92 above the floor.
- **Tier 1:** a ring plateau out to radius 1700, 300 high, steep earth sides. Three ramps, 400 wide, rising 300 over 400 (36.87 degrees), at 60, 180 and 300 degrees, and three 150-high step blocks between them for a jump route.
- **Tier 2:** out to radius 1000, 600 high, three ramps rising 300 over 560 (28.18 degrees) at 0, 120 and 240 degrees, and three steps between.
- **Summit:** a disc of radius 400 at 900, reached by two ramps from tier 2 at 90 and 270 degrees, 400 wide, each rising 300 over 480 (32.01 degrees).
- **Baskets** (outer diameter and inner diameter): 1 seat 110 and 90, 2 seats 150 and 130, 3 seats 190 and 170; all 90 high with no floor. The balloon's envelope is 9 m above the basket, so it never blocks a jump.
  - B1 on the meadow at 0 degrees, radius 1990.
  - B2 on tier 1 at 94 degrees, radius 1350.
  - B3 on tier 2 at 225 degrees, radius 750.
  - Summit pad at the centre, a 200-across disc painted gold.
- **Distances:** spawn to B1 3 to 7 s; foot to summit about 5.5 s by ramps. A sitter thrown 450 from B1 is back in a jump in about 2 s.
- **Jump checks:** tier faces are 300 (more than the 295 a jump plus step height can climb), so ramps and steps are the only ways up. A 90 rim is a hop. The basket rings are three balls wide at most, so a crowd at a basket can't be locked out by one ball.
- **Gaps:** ramps 400 wide (eight balls); keep scenery and tethers off them.
- **Flight paths:** each balloon uses two smoothstep segments from its home: up 800 in 3 s, then out over the meadow and away, rising to 2500. Keep them clear of the intro sweep, and check with captures.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_UpAndAway_GM` | `BP_Minigame_GM` (from `new_minigame`, module Timer) | Tune variables; `OnPlayersKnown` (plans seats, lift times, places; hides unused baskets), `SeatTick` (0.05 s, checking seats, throws, guards and `LastSeat`), `Contest`, `Resolve`, `Lift(Basket)`, `LandSummit`, `DropSandbag(Rider, Target)`, `Impacts`, `Rank`, `Finale`, `ResetArena`; game-state class `BP_UA_GS`, controller `BP_UA_PC`, pawn `BP_UA_Ball` |
| `BP_UA_GS` | `BP_Minigame_GS` | Replicated: `NextLiftAt`, `NextPlace`, `bSummitDown`; `bHideCount` on |
| `BP_UA_PC` | `BP_Minigame_PC` | Movement defaults; `IA_Move` and `IA_Boost` while riding (aim, `Server_DropSandbag(Target)`, Run on Server); a rider view mode in `ChooseView`; feeds the shared HUD frame (`FeedHud`) |
| `BP_UA_Ball` | `BP_Character` | Replicated `bInFlight`, `RideBasket`, `RideSeat`, `bHasSandbag`, `SeatedIn`. While riding: frozen, no collision, movement disabled every frame, placed at its seat in the basket's pose on every machine |
| `BP_UA_Basket` | Actor, replicated, placed | `Seats`, `Place`, `LiftAt` (set by the game mode), replicated `Sitters` (array of player states), `bLifted`; `Flight` (position function). Every machine poses the basket and balloon from `LiftAt` and the server clock; collision off from `LiftAt`. Pips and the place board read `Sitters` and `Place` |
| `BP_UA_Sandbag` | Actor, replicated | `StartPos`, `EndPos`, `StartAt`, `LandAt` (expose on spawn); every machine moves it along the drop from the server clock; lies 3 s, no collision |
| `BP_UA_Reticle` | Actor, local only (`SetReplicates false` in `BeginPlay`) | The rider's aim ring on the hill, spawned by the owning controller |
| `WBP_UA_HUD` | UserWidget | See UI |
| `WBP_UA_BasketTag` | UserWidget | The place board (a world-space widget on each basket) |
| `DA_MG_UpAndAway` | `BP_MinigameDefinition` | See UI; `MinPlayers` 3, `MaxPlayers` 12 |

Shared pieces used (see the [playbook](README.md#shared-pieces)); build them as their specs describe if they aren't there yet:

- **Head-count scaling and the `MinPlayers` filter** ([high-and-dry.md](high-and-dry.md#blueprints)). This game is the reason the filter must cover a match's first game and the host menu: below 3 it is thin.
- **Telegraph kit** ([high-and-dry.md](high-and-dry.md#blueprints)): a ring round each basket for its lift warning (with the burner as the horn), a disc on the summit pad, and a disc under each sandbag.
- **Fun log** ([lightning-rod.md](lightning-rod.md#blueprints)). Events: `seat` (value = basket), `throw` (thrown out; value = basket), `lift` (value = riders), `bag` (dropped), `baghit` (value = balls hit), `unseat` (lost a seat to a sandbag).
- **Per-player pop**, for "SEATED!", "THROWN OUT!", "AWAY! 2ND".

## Networking

- Authority samples each CharacterMovement update, integrating simulated move duration against a bounded ping-adjusted server anchor. Blueprint exposes simulation deltas, not native movement packet IDs. The sequence and reconstructed owner time are estimates. The local pawn child clears the inherited trust window after launch and refuses unchecked samples. Keep the old boost handler until the new shared launch path is live.
- Keep 64 endpoints. Clip to a common time and split the 50 ms check at every movement endpoint, landing, opening, impact and lift. Never bridge gaps over 200 ms. A missing player can hold the watermark for at most 250 ms since receipt. Estimated transit plus silence may total at most 450 ms. Recover at most 3 ms of clock drift per accepted move. Without a usable segment a sitter loses occupancy and a challenger cannot enter. Sweep the horizontal cylinder and vertical slab together. Process entries and exits chronologically, exits first on an equal microsecond. Shuffle tied entrants on the server. Only occupancy at closure counts.
- For ejection only, temporarily ignore the source wicker and other pawns. Restore collision once clear. Require a fresh crossing and a fixed 0.65 s retry delay. A blocked throw gets one server recovery placement after 1.65 s. The visual clock advances monotonically per world and the basket positions its riders.
- Countdown changes replan seats and bounds. Fewer than three live pawns hold at ready and return to selection after 15 s. After GO, arrivals can play until the finale closes admission at 38 s. Later arrivals wait frozen and unranked. Leavers release seats. The seat plan remains fixed, the placing counts only remaining finishers.
- **Baskets never move while they collide.** A basket is static until its lift time; at `LiftAt` every machine turns its collision off and poses it from the server clock. Riders are carried as frozen, collisionless balls placed each frame on every machine, as Pins vs Balls' downed pins follow their body. Nothing moving touches a predicted ball.
- **The summit pad** gets collision only after the host has launched everyone off it, at a replicated server time, like a High and Dry perch rising.
- **Throws and sandbag hits** are `LaunchCharacter` through the shared path, so `TrustUntil` covers them. Count corrections at 150 ms during a throw, a sandbag hit and a lift with a ball beside the basket.
- **Seat lag:** a client that jumps in sees its seat only when `Sitters` arrives (a ping later). The pips and the "SEATED!" pop come from the host, so nobody is told they are in before they are. A sitter that is thrown out a ping late lands outside, which looks right.
- **The sandbag target** comes from the client (`Server_DropSandbag`). The host clamps it to `AimRadius` of the balloon's ground point and traces it onto the hill. It doesn't trust the client's value.
- `Sitters` replicates on each basket and `bInFlight` on the ball; call `ForceNetUpdate` after each change.

## UI

**Definition:**

- `DisplayName` UP AND AWAY.
- `Tagline` "Grab a seat".
- `HowToPlay` "Be in a balloon when it lifts off." / "The later you leave, the better you place." / "Basket full? Jump in to throw a rival out." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Last balloon wins".
- `Controls`: empty (every action the controller allows).
- `AccentColour` sky blue (0.3, 0.65, 1.0).
- `Icon`: a striped balloon with "1ST" on its basket.

**How-to card:** the shared card, with jump and boost rows. While riding, `HowCardTitle` "YOU'RE AWAY!" and `HowCardText` "Drop your sandbag on the hill" with `bHowCardShow` for 3 s after lift-off.

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/UpAndAway.py`), tested by script only. The old `WBP_UA_HUD` is kept but never created.

- **Bar under the clock:** towards the next lift-off, in the balloon's colour, tagged with the place it pays ("FOR 2ND"; a bare "2ND" read as your own place).
- **Player list, top left:** no scores; each row says "SEATED" or "AWAY 2ND".
- **Controls:** AIM and DROP while you ride with a sandbag, and no boost ring once it is gone.
- **Status, bottom right:** only "CLEAR THE RIM", after a throw, until you may board again.
- **Alerts:** "SEATED!", "THROWN OUT!", "AWAY! 2ND" (takes over from "SEATED!" at once). **Feed:** "BLUE AWAY 2ND". **Card:** "YOU'RE AWAY!".

**In the world:**

- **Place board** on each basket (`WBP_UA_BasketTag`, world space, white text with a dark purple outline): "4TH".
- **Seat pips** on the rim: an empty seat is a hollow ring; a taken seat is a filled disc in the sitter's colour. Shape plus colour, readable for colour-blind players.
- **Your ball:** a ring under your own ball while you are seated, so in a crowded basket you know it is you. The default camera is a follow camera, so no ring is needed on the hill.
- **Rider aim:** the local reticle is a ring with a cross; the falling sandbag's telegraph (a disc and shrinking ring) is seen by everyone.

**Per-player pops:**

- "SEATED!" (green) on taking a seat.
- "THROWN OUT!" (red) when thrown or hit off a seat.
- "AWAY! 4TH" (gold) at lift-off.
- "BULLSEYE! x2" (gold) for a rider whose sandbag hits two or more balls.

**Shouts** (one at a time, so only for global moments): "6TH LEAVING!" at each lift warning, "LAST BALLOON!" at 23 s, "LAST SEAT!" at 35 s. With the default times no two shouts are less than 2 s apart, so they never share a frame; keep it so when tuning `LiftTimes` and `SummitLandAt`.

**Camera:** the default follow camera on the hill. Riders get the rider view: above and behind their basket, looking down at the hill and their aim. The finale follows the gold balloon.

**Results:** the place board's place, or "On the hill".

## Art

Script `Tools/blender/assets/balloon.py`; import with `Tools/kit_import.py` (`await import_kit("balloon")`); map with `Tools/up_and_away_build.py`.

**First pass on 20 December, revised 21 December 2026.** The initial set is in `Gallery/Balloon`. The map uses 24 meshes including the new ramps, floor, released rope and surround. The table is the original art brief with the following changes.

- **Not made, use what exists:** the tent is `SM_Carnival_Tent_Striped` at 0.55; the bunting between fence posts is `SM_Carnival_Bunting` (4 m along its X, hung at 1.4 m), so `SM_Balloon_FencePost` is the post and pennant only.
- **Three rigging meshes**, `SM_Balloon_Rigging1`/`2`/`3`, one per basket size, so the ropes start on that basket's wall.
- **Assembly**, from the basket's origin: rigging at z 90, flame at z 280, envelope at z 340 (its top is 12.4 m above the ground). The tether's stake stands 2 m outside the wall with its +X toward the basket.
- **Collision is the visual mesh** (complex as simple) on the meadow, tiers, summit, ramp, step and baskets, in place of the hulls. A basket's board and hanging sandbags are part of it, up to 20 cm outside the wall. The baskets' insides are straight tubes exactly 0.9, 1.3 and 1.7 m across.
- **Envelope materials** are new `MI_Kit_BalloonRed`, `BalloonBlue`, `BalloonMint`, `BalloonGold` and `BalloonCream`: the same colours as the ones named below with a little glow, because players look up at a balloon's underside and it came out black with the plain materials.
- The tiers, summit and meadow are plain flat green and brown: they need map dressing.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Balloon_Meadow` | Grass disc, radius 27 m, 1 m thick, a few flower dots drawn. Origin at the centre of the top | `Grass` (`MI_Kit_Lawn`), `Flowers` (`MI_Kit_Sun`) | One flat convex box |
| `SM_Balloon_Tier` | Ring plateau, outer radius 17 m, 3 m high, faceted earth sides, grass top. Origin at the floor centre. Built twice: `SM_Balloon_Tier1` (17 m) and `SM_Balloon_Tier2` (10 m) | `Grass`, `Earth` (`MI_Kit_BalloonEarth`) | 16 wedge hulls (`UCX_`) |
| `SM_Balloon_Summit` | Disc radius 4 m, 3 m high, with a gold landing pad 2 m across. Origin at the floor centre | `Grass`, `Earth`, `Pad` (`MI_Kit_Gold`) | One 16-sided hull |
| `SM_Balloon_RampFoot`, `SM_Balloon_Ramp`, `SM_Balloon_RampTop` | 4 m wide, rising 3 m over 4, 5.6 or 4.8 m along +Y plus 0.9 m at crest. Origin at low end, centre | `Path`, `Earth` | Complex as simple |
| `SM_Balloon_Step` | 3 x 3 m, 1.5 m high turf block. Origin at the foot | `Grass`, `Earth` | Box |
| `SM_Balloon_Basket1`, `_Basket2`, `_Basket3` | Wicker ring, 0.9 m high, outer 1.1, 1.5 and 1.9 m across, 0.1 m walls, a padded rim, a board on one side for the place, sandbags hanging outside. No floor. Origin at the ground centre | `Wicker` (`MI_Kit_BalloonWicker`), `Rim` (`MI_Kit_BalloonSack`), `Board` (`MI_Kit_Cream`) | A ring of 12 thin box hulls (the wall only) |
| `SM_Balloon_Envelope` | Teardrop of 12 gores, 7 m across, 9 m tall, mouth 1.2 m across at the bottom. Origin at the mouth centre | `PanelA`, `PanelB` (set per balloon, below) | None |
| `SM_Balloon_Rigging` | Burner frame and four ropes from the basket rim to the mouth, 2.5 m tall. Origin at the basket's rim centre | `Iron` (`MI_Kit_Iron`), `Rope` (`MI_Kit_Rope`) | None |
| `SM_Balloon_Flame` | Burner flame, 0.6 m tall. Origin at its base | `Flame` (`M_Kit_BlastFire`) | None |
| `SM_Balloon_Tether` | Wooden stake and a slack rope to the basket, 2 m. Origin at the stake foot | `Wood` (`MI_Kit_DockWoodDark`), `Rope` | None |
| `SM_Balloon_PipEmpty`, `SM_Balloon_PipFull` | 0.18 m hollow ring and filled disc. Origin at the centre | `Pip` (`MI_Kit_Cream`; the full pip is tinted to the sitter's colour at run time) | None |
| `SM_Balloon_Sandbag` | Tied sack, 0.5 m tall. Origin at its centre | `Sack` (`MI_Kit_BalloonSack`), `Rope` | None |
| `SM_Balloon_FencePost` | Post with a pennant, 1.5 m, and bunting to the next post 4 m along Y. Origin at the post foot | `Wood`, `PanelA` (`MI_Kit_CandyRed`), `PanelB` (`MI_Kit_Blueberry`) | None (invisible walls) |
| `SM_Balloon_Tent` | Striped fair tent, 6 m across, 5 m tall. Scenery outside the fence. Origin at the foot | `Cloth` (`MI_Kit_Cream`), `Stripe` (`MI_Kit_CandyRed`) | None |

**Envelope colours** (all existing materials): B1 `MI_Kit_CandyRed` and `MI_Kit_Cream`; B2 `MI_Kit_Blueberry` and `MI_Kit_Cream`; B3 `MI_Kit_Mint` and `MI_Kit_Cream`; summit `MI_Kit_Gold` and `MI_Kit_CandyRed`. The gold balloon is the only gold thing in the sky.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_BalloonEarth` | Warm brown (0.42, 0.28, 0.16) | `Variation` 0.18, emissive 0.1 so terrace sides don't go black |
| `MI_Kit_BalloonPath` | Pale gravel (0.72, 0.66, 0.55) | `Variation` 0.15 |
| `MI_Kit_BalloonWicker` | Wicker (0.62, 0.42, 0.2) | `Variation` 0.2, `VariationScale` 40 |
| `MI_Kit_BalloonSack` | Hessian (0.7, 0.6, 0.42) | |

**Map** (`Tools/up_and_away_build.py`, safe to rerun):

- meadow, tiers, summit, ramps, steps;
- four `BP_UA_Basket` actors with tethers, balloons and clock-driven flight;
- the outer meadow ring and walls tagged for `BP_ArenaExtension` (`MinPlayers` 9);
- fence posts with bunting over invisible walls, 12 spawn markers;
- tents outside the fence, a clear morning sky with a few cloud puffs well above the flight paths.

Add a `Gallery/Balloon` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Balloon_Burner` | New, about 2 s, a roaring gas burner | The lift warning (as the telegraph's horn). It must be heard |
| `S_Balloon_Lift` | New | Lift-off: a creak and a whoosh |
| `S_Balloon_Seat` | New | A wicker thump on taking a seat (owner louder) |
| `S_Balloon_Throw` | New | A sprung boing when a sitter is thrown out |
| `S_Balloon_Sandbag` | New | A falling whistle, then a thud |
| `S_Balloon_Fair` | New, 20 s loop | Ambient: distant crowd, flags flapping |
| `S_Music_Balloon`, `S_Music_BalloonIntense` | New, 38 s loops | Music; intense from the summit landing (26 s) |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_balloon_audio.py`, modelled on `make_zombie_audio.py`.

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. `S_Balloon_Sandbag` has its thud baked in 1.2 s after the start (the `SandbagFall` time): change `fall` in the script if that tuning changes.

## Fun test

**What has to be true** (stage 1):

1. Players weigh a safe early seat against a better later one: B1 doesn't fill in the first seconds and stay unchallenged.
2. The last 3 s before each lift are a scramble of balls jumping in on sitters.
3. Riders keep playing through their sandbag, and a hit feels fair because it was telegraphed.

The playbook's pace checks are for scoring games; here use "in contention" (seated, or within 600 of an open basket) instead of "scores".

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Seconds B1 is full before it lifts | Under 6 | Over 9: an easy safe place. Shorten `LiftTimes[0]` or cut a B1 seat |
| Throws in the 3 s before each lift | 1 or more | 0: seats are never contested. Lower `GuardSeconds` |
| Summit sitter changes after it lands (4+ players) | 2 or more | 0: the first to land in it keeps it. Lower `GuardSeconds`, raise `ThrowOut` |
| Sandbags dropped per rider | Over 80% | Under 50%: riders don't know or don't care. Check the prompt and how-to card |
| Balls hit per sandbag | 0.3 to 1.2 | Over 1.5: too strong. Raise `SandbagFall` or lower `SandbagRadius` |
| Longest time a hill ball is out of contention | Under 8 s | Over 12 s: baskets too far apart |

**Lazy tests:**

- STAND STILL at the foot: never seated, last.
- Sitting in B1 from the start and doing nothing must finish no higher than B1's place, and must be thrown out at least once in a round with 4+ players.
- Jumping constantly inside a basket keeps the seat (the volume is tall), but mustn't block anyone from landing in.
- Holding boost on the hill mustn't win: it rams you off ramps and away from baskets.

**Kill criteria:** after two rounds of tuning (`GuardSeconds` 0.5 to 2.5, `LiftTimes`), either nobody gambles (every B1 seat is taken in the first 5 s and kept), or players call the summit random (whoever jumps in last wins, with no way to defend). Then rework (the summit with two seats and a gold seat chosen by height) or drop the game.

**Script scenario:** `Tools/mp_test/up_and_away.py`, with 3 windows (B1 has 1 seat, B2 none, summit 1).

1. Release the forced start and wait for GO. Force the host into B1 and then position client 1 above it.
2. Check the host was thrown out and client 1 holds the seat on every machine, and that a third entrant cannot take it during `GuardSeconds`.
3. Wait for B1 to lift. Check client 1 rides, its ball is within 30 units of its seat on every machine, and it gets a sandbag prompt.
4. Drop client 1's sandbag on the host. Check the host is launched on every machine.
5. Wait for the summit to land, put the host in it, and let it lift. Check placements: host 1st, client 1 2nd, client 2 3rd, the same on every machine.
6. Repeat at 150 ms of lag and count `Server: Error for` lines during the throw, the sandbag hit and the lift (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Up and Away to the board with Tools/board.py (status Ready to build, priority High,
pitch "Grab a seat"). In its body link docs/minigames/up-and-away.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Up and Away grey-box from docs/minigames/up-and-away.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("UpAndAway", "UP AND AWAY", modules ["Timer"]).
- Build the hill only from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section
  (tiers as stacked cylinders, ramps as wedges, baskets as rings of thin cubes, balloons as spheres), with
  invisible walls and 12 spawn markers, from a rerunnable Tools/up_and_away_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_UA_GS,
  BP_UA_PC, BP_UA_Ball, BP_UA_Basket, BP_UA_Sandbag and BP_UA_Reticle (placeholders). The game mode writes
  the placements; there is no Score module.
- It needs head-count scaling, the MinPlayers filter and the telegraph kit from docs/minigames/high-and-dry.md,
  and the fun log and per-player pop from docs/minigames/lightning-rod.md. Build any that aren't there yet as
  those specs describe.
- Use only the shared HUD plus plain text for the next lift and your status for now.
- Fill DA_MG_UpAndAway (MinPlayers 3) and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table, with the seat plan for 3, 6, 9 and 12 players from
the log. Stop there if it fails. Save as you go. Restart the editor before trusting a play test after editing
graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Up and Away (docs/minigames/up-and-away.md, Networking and Fun test sections). Write
Tools/mp_test/up_and_away.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every seat, throw, lift, rider pose, sandbag and placement from the client side as well as the host.
Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Up and Away HUD from the UI section of docs/minigames/up-and-away.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the next balloon
strip, status chip, places panel, place board and seat pips, shown over a screenshot of the grey-box at 8
balls, plus the rider's view with the sandbag prompt, and stop for me to pick.
After I pick: build WBP_UA_HUD and WBP_UA_BasketTag from WBP_Pill, WBP_Badge and WBP_PromptLine (no new
texture per colour), the rider view, the pips and the pops. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Up and Away art from the Art section of docs/minigames/up-and-away.md, following docs/art-kit.md.
Write Tools/blender/assets/balloon.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/up_and_away_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Balloon group to KitGallery. Show me captures of each piece in the lit gallery and stop for my
review before placing anything. After I approve, switch Tools/up_and_away_build.py from grey-box to the real
pieces, set the sky and lighting, and check the intro sweep and every flight path with captures.
```

**Stage 5: sound**

```
Make the Up and Away sounds from the Sound section of docs/minigames/up-and-away.md with a new
Tools/audio/make_balloon_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the burner as each lift warning's horn, the lift, seat and throw sounds, the sandbag fall and
thud, the fair loop, and the intense music from the summit landing. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Up and Away has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable on the shared head-count scaling, filter and telegraph kit
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a full finishing order; works in free play, showdown and board game; not offered below 3
- [ ] Network test with clients at 150 ms, no corrections from throws, sandbags or lifts
- [x] HUD mock-up picked; HUD, place boards, pips and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- **Resolved on 21 December.** Empty seats never reserve places or awards. See [finishing order](#finishing-order).
- **Resolved on 21 December.** A 1000 cm run exceeded every supporting ring. Even 600 would start outside the small fence. The three shorter runs above have 90 cm tongues over the curved edges and stay below the ball's 55° walkable slope. B1 moves inward for the small wall, B2 and B3 rotate off the ramp lines. Steps stand at 30/150/270 and 60/180/300 degrees. The shared place appears on each board. Keep 26 s for the landing until human tests.
- Should a sitter be able to leave a basket for a better one and keep a "last seated" time that ranks above everyone who never sat? It already does; check it doesn't reward hopping in and out.
- Is one sandbag per rider enough to keep early riders interested for 26 s?
- Should balloons' places be printed as a range ("2ND-3RD", as the ideas doc had) or the shared place ("2ND")? Ties share the best number, so this spec prints "2ND".
- Is the summit landing at 26 s too late or too early? It is the main knob on how long the final fight lasts.

## Playtest notes

### 26 December 2026: the winner stands on the hill (tested by script only)

The shared winner's place is 900 over `ArenaCentre`, which here is the hilltop itself, so the winner stood half in the ground. `BP_MG_UpAndAway_GM.DeclareWinner` now sets it on top (927). A ball that is within 330 of the middle at the end is moved to 420 out, or it would stand in the winner. Checked with three players (one computer, no lag): a dice winner, and the gold balloon's rider with another ball on the hilltop.

### 21 December 2026 · 3+ only, player-count filter (tested by script only)

Richard confirmed the minimum is 3 and asked for no two-player version. What changed:

- `BP_BallMania_GI.PickGame`: a lobby's chosen single game (`MatchType` 3) that doesn't fit the live player count (`Expected`, set by the lobby, the board and the dev menu before every pick) is swapped for a playlist draw. The lobby's default `Chosen` is `All[0]`, whose order varies between sessions, so a two-player lobby could otherwise start Up and Away without anyone picking it.
- `BP_BallMania_GI.PickFromPlaylist`: the fallback that ignores the host's excluded games now still applies the player count; only the last fallback (nothing at all fits) ignores it. Before, a two-player showdown that had used every other included game could draw it.
- `BP_MG_UpAndAway_GM.HoldForThree` shouts "NEEDS 3 PLAYERS" when the hold starts. While the briefing shows it (23 December 2026, tested by script only), Ready is hidden and its key does nothing, and the host's start reads "Hold for lobby" and goes there at once (`BP_UA_PC.ReadyKeys`, `WBP_Briefing.DrawFoot`).

Tested (`Tools/mp_test/ua_filter.py`, `ua_hold.py`): with 2 players, 40 playlist draws gave the other 10 enabled games 4 times each and never Up and Away or Pins vs Balls; Up and Away chosen in the host menu became Cookie Crumble. With 3 players it was drawn 4 times in 40 and the chosen pick was kept. Direct travel with 2 players: the briefing stays up after the host starts, the shout is sent but hidden under the briefing (the "NEEDS 3 PLAYERS" card is too), and both machines were back in the lobby 16.4 s after the host started. Learned: the host menu still lists the game for two players (menus were out of scope), so a host who picks it gets another game without being told why.

### 21 December 2026 · revised build, tested by script only

**Empty seats no longer reserve places.** Forced staging with one actual B1 rider, one former sitter and two never-seated players finished naturally. All four windows gave 1, 2, 3, 3. Shared dice settled the tie and all four copies agreed on the winner, one round win and awards of 10, 7, 5 and 4. After restart, all five forced setups passed through Showdown payouts and board return. These covered all-empty, empty gold, a half-full two-seat basket, a seated leaver and the four-player gap. Six-player and leaver fixtures added host-local players during the countdown. Forced local creation in the lobby produced null HUD errors, and client-side split entrants disconnected during travel. Every board turn and bonus die matched the strict order after the shared roll-off. Movement failed in all ten tests. The initial board result showed a die over the hill label, so the game now uses compact board-only captions.

The three-player forced rounds at 0, 50 and 150 ms one way produced the same 1, 2, 3 result on every machine. At 50 ms a second full round reversed the order. Median draw minus judge offsets in milliseconds were 3.2 / 12.6 / 12.6, 2.4 / 17.1 / 17.2 and 3.7 / 27.2 / 26.6 respectively, host first. The 50 ms repeat followed the final adjustment to the history age limit.

**Movement failed at all three lags.** The three completed single rounds logged 5, 35 and 103 correction warnings, with 1, 23 and 81 outside setup. Across 122 revision attempts including failures, there were 1,766 corrections and zero ignored-check lines. The biggest launch recovery correction was 408.556 cm in the 150 ms equal-view control. Two larger 2,000.469 cm warnings came after all-empty rounds ended, when the server moved the winner to the summit. The forced lottery split 97/103, 103/97 and 104/96 from 200 draws at each lag.

**Who keeps a contested seat is unproven.** All 49 scripted approaches ended with an empty lift on every machine, including 40 paired attempts and nine solo controls. The driver releases movement at 0.68 s and coasts through the basket. In solo runs it stopped 183–191 cm past the centre of a 30 cm seat radius. Contact and ejection can carry a ball farther. Empty runs fail. The driver, braking, flight schedule and handling remain unchanged at the owner's request.

Fixed-path first claims, host then client, split **3/3, 5/0, 0/5** at 0, 50 and 150 ms one way. The zero-lag group had no pairs with both owner crossings recorded within 1 ms. The 50 and 150 ms groups had five matched pairs each, below the ten required per group. At 50 ms the host claimed first in all five, but in those five the referee never recorded two distinct arrivals. At 150 ms both arrivals were recorded and the client was first each time. Contact timing, frame batching and uncertainty in the estimated remote move time could contribute. These observations do not isolate a cause or establish a host or client advantage. In all 25 paired runs with two distinct accepted arrivals the earlier one won first claim. Bounce timestamps changed in 21 contests, yet **the server never named anyone as bumped**.

**Two-machine hand test**

1. Connect two machines with a third player in a local slot. Keep the third player clear. Swap host and starting sides between runs.
2. Jump into B1 alone and try to stop inside. Check the seat count and guard and stay through lift.
3. Approach the last seat together. Compare who appears to enter first, who holds the guard and who actually rides on both screens. Check which ball the server names as bumped.
4. Wait for the guard to expire, jump in to throw the sitter out and check that they clear the wicker, land outside and can come back.
5. From an early flight, drop a sandbag just before and just after 36.8 s in separate rounds. Check the target, impact and feedback, including whether a late refusal keeps the bag.
6. Leave gold empty. Check that the highest occupied flight wins, equal placements roll off and the same order returns to the board.

**Other results.** Forced staging with a natural finish at six and twelve passed on three machines. Host-local growth and shrink passed. Real remote disconnects released seats on the ground, in flight and on gold. Remote split removal failed. The shelf, direct, fallback and shrinking-preview paths admitted two players, but the game refused to start and returned the party to the lobby. Dev launch required the submenu handler after simulated Enter failed. The final shared briefing fits. The revised board captions clear the tie dice.

**Scripted checks still owed when testing resumes**. The owner stopped further contest work for hand play. No new approach tests or braking changes are planned.

- Full flight through both segments and lateral rider offsets at 0, 50 and 150 ms. Recheck launch, clearance, retry and both complete rounds at 0 and 150 ms after shared collision and boost work. The 50 ms reversed second round passed. The single 50 ms round predates the final age change.
- Late entrants at 37.9, 38.1 and 39.6 s through next GO. Recheck remote split removal, lobby creation and travel after the underlying failures are addressed. Check all four picker paths after a shared eligibility fix.
- Summit camping cases 0–15, sandbag deadlines 0–2 and grouped, reversed, cross-ledge and staggered impacts 0–11. The full revised ramp and tier-skip sweep at all three lags, including front, rear and side timing, boosted ram, crest, diagonal, stacked and edge starts with reversed roles.
- Isolated map recovery under staging failure, partial removal and save refusal, with an untagged sentinel and a successful rerun. The production level passed read-only group and collision checks. No disposable level was created.
- Check stale pop delivery after relevance changes, bounded overlapping audio and actual thud timing. Hand play, separate hardware, physical split screen, gamepads, 8–12 real players, packaged play, hearing the audio and the five-round incentive test remain open.

All twelve package fingerprints matched after restart and 90 authored entry names matched the final readback. See `Saved/ua/revision-report.md`, `Saved/ua/live-ledger.md` and `Saved/ua/race-report.md` for the results, per-machine traces, images and limitations.

### Review and next hand test

**The reviewed build failed the contested-ride test.** Ten of eleven paired approaches briefly registered a claim. All eleven ended with an empty basket. The earlier first-claim counts do not establish fairness. A remote sandbag correction reached 403 cm. The earlier shared launch path suppressed movement checks, so a zero correction count in those windows is inconclusive. Retain the original runs, including the failed remote removal and the selector that let two players travel. These observations describe the original build before the revision.

Run five hand-led rounds across 3, 6 and 9–12 players, rotating host, spawn and approach. Record first crest, first seat, actual rider, finish and last successful entry for each player. Time how long B1 is full and how long each player lacks a reachable seat or useful bag target. Aim for B1 full under 6 s, at least one throw in each final three-second window, two or more summit occupant changes with four or more players, over 80% bag use, 0.3–1.2 hits per bag and less than 8 s continuously out of contention. Record whether players wait for a protected final entry.

At three players the 16–26.25 s gap has no open basket. At seven or more, B1 riders can spend 26 s airborne, and their 1200 cm aim plus 200 cm blast cannot reach gold from 1990 cm out. Keep the baseline schedule. If people disengage, change only the small-game landing time in one trial. In another, restore that time and try an inward leg for early flights. Show remaining guard time before considering any change to its duration.

### Original build on 21 December 2026 · historical scripted results

Built with `Tools/new_minigame.py`, `Tools/up_and_away_build.py` and the graph and widget sources in `Saved/ua/`. The editor map uses the large balloon models for preview. PIE uses the live seat plan and one fence. The backdrop has a denser tree line, a lighter lawn and a lower horizon than the initial pass. The blue and mint balloons follow the playable ramp layout, so their screen positions differ from the concept. In play, the gold balloon starts overhead and out of sight. Wicker labels and the timer strip give the exact shared places.

**Method.** `Tools/mp_test/up_and_away.py` used a listen host and two clients. Additional players are split-screen controllers, at most four per window. Lag is one-way. Start release, positions, paired arrivals, roster changes, menu handlers, board round advancement and early finishes are forced fixtures. The clock runs normally after GO. Tests count server correction warnings and each line saying checks were ignored. A zero during a trust window does not establish correct motion. Full traces and captures are in `Saved/ua/runs/`. See `Saved/ua/results.md` for each run, including failures.

- All eight slopes were climbed from rest without boost (0.98–1.25 s with a 45 cm approach). At a bare face, jump, boost, rear bump and all combinations failed to skip tier one. The high point was Z 2257.3, below the 2327 centre on tier one. Boost and contact were logged when requested. Jump pressed just after a bump did not produce another full jump. Other timings and stacking on a second ball remain untested.
- Addition and departure during countdown and play worked for 3→4→3 and 8→9→8 with a host-local join. The first remote-local removal test timed out at countdown shrink. The later test used a different distribution with room on the host. A forced finish and automatic second GO produced one HUD per owner and one set of baskets.
- With forced fill and finish at six, the two B1 riders shared third and everyone else fifth. At twelve, three shared sixth and the nine others ninth. All three copies agreed, including the empty summit message. Each extra entrant was rejected during guard. At twelve, three four-way windows triggered video-memory warnings. This is not a twelve-machine result.
- The forced cylinder test chose the earlier ball in either order. Equal arrivals produced host/client counts of 134/122, 126/130 and 130/126 in 256 draws at 0/50/150 ms. The declared interval was 96–160. This check exercises the shuffled minimum only.
- **Fairness gate failed.** The reduced movement controls awarded the host ten of eleven first seats, the client none. One mirrored zero-lag run had no seat. Fixed input at 0/50/150 and a shared delayed view at 50/150 all went to the host. Swapping sides, indices and input order gave host/none, host/host and host/host in the three mirrored pairs. The server reported no bump victim in these approaches. The fixed paths at 0 and 50 stopped the client at 35.5 and 38.2 cm from the centre, outside the 30 cm seat. All four 150 ms runs logged corrections. Keep this gate open even though forced draws worked. No approach was retuned or discarded. In seven runs both owners first appeared within the seat radius on the same sampled frame. The accepted timestamps still put the host ahead by 3.376–40.209 ms. This is not proof of simultaneous ground truth. Inspect server acceptance against actual move timestamps before changing the referee. Separately, the cliff tests logged client 0 bumping host 5 four times.
- A thrown ball must now clear the seat before being considered again. The original retry timer could expire over the same basket and trigger several unwanted swaps at 150 ms. A carried ball disables its movement component tick while posing from the clock. Previously, the remote owner kept submitting its airborne path to movement prediction.

**Local screens and launch.** A two-way host plus two remotes had one HUD per player. Twelve local and remote players across three windows fit the result panel after reducing its split scale. A forced three-event burst at 50 ms stacked white, red and gold notices at −85, 0 and +85 on the intended client. Replaying the last serial produced no new notice. The host and second client showed none.

The developer menu and free-play shelf reached the game on three machines. Two-player eligibility failed at the shared shelf. It allowed selection and travel, but even direct StartMatch and StartRound calls left both players waiting in phase zero. The minimum is three. See `Saved/ua/proposals.md` for the unapplied catalogue, HUD and launch-check changes. Board travel used a forced opening and end of the board round, one eligible minigame and an isolated forced remote seat. All three returned to Board Magma Foundry, round two, order 5, 0, 1. An isolated showdown returned 10, 7 and 5 match points. One correction at lift failed the movement gate in each flow. The earlier contested showdown fixture stopped before results because the guard test never registered its third entrant.

The editor build compiled all nine graphs and read back 73 authored events and functions. The second map load confirmed 399 generated actors, collision on 18 solid floor and walk pieces and 78 boundary segments, and no collision on scenery. The generated set can be replaced without deleting untagged actors. The code for a scoped five-piece gallery addition is in `Tools/gallery_minigames.py` with `only_balloon_trim`. The shared gallery map was left unchanged.

**Hand checks still open.** Play five rounds at 6–12, swap host and client on opposite sides of the same basket, and compare what each player saw at the rim. Record empty seats, the last three seconds of each fight, bag use, missed inputs, bench time, music change at landing and release at results. Try staggered jumps against an incoming boost and late entries through split-screen. Verify the top landing clears a camping ball. Physical split-screen, gamepads, a real remote crowd, a cold editor restart, packaged play and listening to the audio are outstanding. Forced seats cannot establish the fun gate.

### Original three-player lift and scoring checks

The same host, client A and client B held indices 5, 0 and 1. All three worlds recorded ranks 1, 2 and 3 respectively. The host was evicted from B1, client A held it against a guarded attempt and then dropped a bag. The host took gold. These are forced-position runs with normal lift timing. The 50 ms run continued through a second start with movement ticking on every pawn and no duplicate HUD or baskets.

| One-way lag | B1 closes on host / A / B (s) | Median draw minus judgement (ms) | Peak absolute host offset (ms) | Eviction, lift, bag corrections / ignored | Whole run incl. fixtures |
|---|---|---|---|---|---|
| 0 | 16.000 / 16.010 / 16.010 | 0 / 15.6 / 15.6 | 34.5 | 1/0, 1/0, 0/0 | 5/23 |
| 50 | 16.000 / 16.007 / 16.008 | 0 / 3.2 / 4.3 | 34.6 | 3/0, 5/0, 0/0 | 39/25 |
| 150 | 16.000 / 16.025 / 16.025 | 0 / 6.6 / 6.6 | 31.9 | 15/0, 12/0, 12/18 | 101/61 |

**The correction gate failed at every lag.** The table counts server correction log entries, including the forced drop into B1 at the start of the eviction window. Ignored lines count disabled checks rather than players. They prevent a clean-motion inference from sparse warnings. Basket heights stayed within 3 cm of the pose function and the carried centre ended 27 cm above the basket origin on every machine. The script measured the basket clock, not screen presentation latency.

The four-player controls run used one idle ball, a held boost, two real jumps from a forced seat and a forced challenge after guard. The seated ball peaked at Z 2277 and stayed seated through both jumps. The challenger displaced it. With gold and B2 empty, B1 kept its advertised third, the evicted player was fourth and the idle and boosting players shared fifth. All copies agreed. This old policy allowed places above the roster size. It logged one correction and 325 ignored checks. The owner chose actual finishers for the revision, which reproduced this placing pattern as 1, 2, 3, 3.
