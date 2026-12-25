# Order Up

**Status:** spec only, written 20 December 2026, scoring rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#22-order-up), whose version is older; build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Stack plates, throw the lot at somebody, and don't get hit first |
| Three words | Stack, throw, splat |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. The slate's only ranged attack: host-moved shots drawn from the server clock; uses the boost mode piece (boost replaced by a game action) and the per-ball speed scale |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/OrderUp` |
| Theme | A 1950s roadside diner: checker floor, red booths, a chrome counter with stools, a jukebox, a kitchen hatch with an order bell |

## Rules

1. Balls start spread round the diner (12 `BP_MinigameSpawn` markers).
2. **Stack.** Plates sit on the floor at plate spots. Roll over one (within `LoadRadius` 70) to add it to the stack on your ball, up to `StackMax` (3). Everybody can see your stack. The third plate turns it into a towering burger, with a ding. A full ball leaves other plates where they are.
3. **Throw.** With anything on you, your boost button throws the **whole stack** as one splat instead of boosting (boost mode 2, label "THROW"). A carrier can't boost away: that is the price of being greedy. Empty, boost is a normal boost. Both share the 2.5 s cooldown.

   The splat flies flat and low (centre 35 above the floor) at `ShotSpeed` (1700) for up to `ShotRange` (1800), along your aim:
   - the stick's direction if you are pressing one;
   - else the way you are rolling (over 100);
   - else where the camera faces.

   **Aim assist:** if a rival with a clear line is within `AssistDeg` (12 degrees) of that aim and in range, the throw turns to where they will be when it arrives.
4. **A hit** is a splat passing within `HitRadius` (50) of a rival's centre while that rival's bottom is under `ClearZ` (55) above the floor. It pays by the stack thrown (`StackPays`), with 1 more (`LeaderBonus`) if the victim was leading:

   | Plates | Points | On a leader | A plate, on a leader |
   |---|---|---|---|
   | 1 | 1 | 2 | 2 |
   | 2 | 2 | 3 | 1.5 |
   | 3 (burger) | 4 | 5 | 1.7 |

   - Every stack flies the same and hits the same width. A bigger one only looks heaped higher while carried and leaves a bigger mark.
   - A miss loses the lot. One splat hits one ball.
   - Tied leaders all count. Nobody leads on 0 points.
   - A single plate on the leader is the best rate in the game, so there is a reason to throw early.
5. **Sauced.** The victim rolls at `SauceScale` (0.55) speed for `SauceSeconds` (2), can't pick up plates, and further splats pass through it. It loses no points.
6. **Get hit and you drop your stack.** Your plates land 200 to 350 around you and lie there for `LooseLife` (6 s) for anybody to take. So the player about to throw a burger is the one to hit.
7. **Dodging:** a timed jump clears a splat of any size (a jump lifts the ball's bottom over 55 in under 0.1 s and keeps it there for about 1.3 s). Booths, the counter and the jukebox block splats; tables and stools don't (splats fly under the table tops and between stools).
8. **Plates come back.** Live plates on the floor = 1 + three quarters of the players, rounded up. A plate taken from a spot comes back after `PlateRespawn` (2.5 s) at a random free spot with no ball within 300. If every free spot has a ball that near, it comes back at the one furthest from any ball. Dropped plates are extra.
9. **"LAST ORDERS!"** With 15 s left the bell rings and plates come back after 1 s. More throws, same points. Nothing is doubled.
10. **The end.** The last three seconds tick aloud. At 75 s a splat still in the air doesn't count, and neither do plates you are holding.
11. **Nobody goes out.** The diner is walled; there is no fall zone.

### Scoring, 25 December 2026

In the first version you carried one splat at a time and every hit paid 2, or 3 on the leader. The core (grab, aim, throw, jump to dodge) is unlike anything else here and stays. But every throw was worth the same, so there was no decision, and three times a round a burger brought its own spots, speed, lob and splash: a second game inside the first. The options were compared on paper only:

| Option | Verdict |
|---|---|
| **Stack and throw** (carry up to three, throw them all) | **Chosen.** A real choice every few seconds: throw now or get greedy. Everybody can see who is worth hitting |
| One splat, plus burgers (the first version) | Quick to learn, but no choice to make |
| The bell names a target | One ball against everybody, unfair on it with 12 players |
| Cleanest ball wins | The best plan is to hide in a booth |
| Catch a splat and send it back | Needs timing finer than a 150 ms connection allows |

Paying 1, 3 and 6 with wider hits for bigger stacks was turned down: waiting for three would nearly always have been right. So was 2 extra on the leader: with two players the lead would only have swapped until the last hit.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the diner roof (cut away) into the room; the order bell rings once |
| 0 to 5 s | The rush to the plates. The first single throws teach the rule; most miss |
| 5 to 60 s | Stacking, throwing, dodging. A ball with a burger draws everybody's fire; dropped plates start scrambles |
| 60 s | The order bell: "LAST ORDERS!" Plates come back after 1 s; the music switches to its intense version |
| 72 to 75 s | The last three seconds tick aloud |
| 75 s | Results by score |

## Tuning

All on `BP_MG_OrderUp_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `LoadRadius` | 70 | Easier to pick plates up | Harder |
| `StackMax` | 3 | | 2 for a simpler game |
| `StackPays` | 1, 2, 4 | A bigger last number makes waiting pay more | 1, 2, 3 takes away the reward for waiting |
| `LeaderBonus` | 1 | Pull everybody onto the leader | Make targets equal |
| `LooseLife` | 6 s | More scrambles | Fewer |
| `ShotSpeed` | 1700 | Fewer dodges | More dodges |
| `ShotRange` | 1800 | Long-range sniping | Force closer play |
| `HitRadius` | 50 | Forgive aim (over 50 it hits what it doesn't appear to touch) | Reward aim |
| `ClearZ` | 55 | Make dodging harder | Easier |
| `AssistDeg`, `AssistRange` | 12, 1800 | Help new players | Reward aim |
| `SauceSeconds`, `SauceScale` | 2 s, 0.55 | Punish being hit for longer; a higher scale softens it | |
| `PlateBase`, `PlatePerPlayer` | 1, 0.75 | More throws | More fights over plates |
| `PlateRespawn` | 2.5 s | Fewer full stacks | Quicker stacks, so less waiting for a burger |
| `DodgeGrace` | 0.12 s | Favour the dodger more | Favour the thrower |
| `ThrowGrace` | 0.15 s | Let more late throws count | Favour the ball that hit first |
| `LastOrdersAtLeft`, `PlateRespawnLast` | 15 s, 1 s | | |

If nearly everybody waits for a burger, lower `PlateRespawn` before touching the pays.

## Player counts

| Players | Live plates | Plate spots | Notes |
|---|---|---|---|
| 2 | 3 | 12 | A duel over three plates: when one takes two, the other must decide whether to throw a single at once. No AI |
| 3 to 4 | 4 | 12 | The leader is the obvious target |
| 5 to 8 | 5 to 7 | 12 | Crossfire; booths matter |
| 9 to 12 | 8 to 10 | 18 (6 more in the back room) | The large room (`BP_ArenaExtension`, `MinPlayers` 9) opens the back dining room |

There are always fewer than two plates a player, so full stacks are fought over. The number comes from `PlayersAtStart`.

## Finishing order

The Score module ranks by total. Ties go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_OU_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Fast enough to reach plates and cover |
| `JumpZ` | 0 (keep 700) | The dodge; shots are tuned to it |
| `bCanBoost` | on, "BOOST" | Empty, a normal boost; with plates, boost mode 2 shows "THROW" |
| `BoostPower` | 3.0 | Default |
| `BoostCooldown` | 2.5 | Shared by boosts and throws |
| `bBoostSteer` | on | |
| `bUseBallSpeed` | on | Sauce slows a ball through the speed scale |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BP_OU_PC` also binds `IA_Boost` itself, for the thrower's local splat only (see Networking); the base handler still runs the shared boost path (Blueprint input bindings in a parent and a child both run).

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm. The floor is at `FloorZ` 2000. `ArenaCentre` is the middle of the floor. `ViewScale` 1.3.

```
          top view (not to scale), +X right, +Y up
   +---------------------------------------------------+
   | hatch  [========= counter =========]              |   counter along the north wall, stools in front
   |          o  o  o  o  o  o  o  o                   |
   |   [T]             [ jukebox ]              [T]    |   [T] tables, balls and splats pass under
   |                                                   |
   |              [T]             [T]                  |
   |   ____     ____     ____     ____                 |
   |  |bth |   |bth |   |bth |   |bth |                |   booths block splats
   +---------------------------------------------------+
```

- **Room:** 4000 (X) by 2800 (Y), walls 400 high (visible) with invisible Pawn-only walls 800 high just inside. Large room: the east wall opens into a back room 1600 x 2800 (`Extension`), with two more booths and six more plate spots.
- **Counter:** along the north wall from x -1600 to 1200, 100 deep, 110 high, solid (blocks balls and splats). Stools in front every 200: radius 35, seat 60 high, on a thin pole. Balls roll between them (130 gaps); splats pass between them too.
- **Booths:** four along the south wall at x -1500, -500, 500 and 1500, each 360 wide and 240 deep: two seats 50 high (a ball can hop onto them) and back walls 120 high that block splats. A ball sitting in one is covered from most angles but not from the open side.
- **Jukebox:** at (0, 300), 150 x 100, 200 high, solid: the middle's only cover.
- **Tables:** four, at (-1200, 350), (-400, -200), (400, -200), (1200, 350): tops 160 square at 90 high on a pedestal 30 across. The top has collision only above 80, so balls (50 across) and splats (centre 35) pass under.
- **Plate spots:** 12, spread so none is within 400 of another, at least 2 behind cover. The back room adds 6 (`Extension`), spaced the same way. Dropped plates land on open floor, never inside a counter, booth, stool or wall.
- **Spawn markers:** 12 round the room's edge, 92 above the floor, at least 300 from any plate spot.
- **Roof:** removed for the camera. Ceiling fans and lights hang from beams above the cameras' usual height; check the intro sweep and the follow camera don't clip them.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_OrderUp_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `PlateTick` (0.1 s: stacking, respawns, loose plates), `PickSpot`, `BoostAction(Controller)` (the throw), `ShotTick` (0.02 s: hits, walls, dodge grace), `SauceBall`, `DropStack`, `LastOrders`; game-state class `BP_OU_GS`, controller `BP_OU_PC`, pawn `BP_OU_Ball` |
| `BP_OU_GS` | `BP_Minigame_GS` | Replicated: `LeaderIds` (player states on the top score, empty at 0), `bLastOrders`. `bHideCount` on |
| `BP_OU_PC` | `BP_Minigame_PC` | Movement defaults; `AimTick` (local: the aim, the assist, the aim line); `ServerAim(Dir)` (Run on Server, unreliable, sent at 10 Hz while carrying); its own `IA_Boost` binding for the local splat; `bUseHudFrame` and `FeedHud` |
| `BP_OU_Ball` | `BP_Character` | Replicated `Stack` (0 to 3), `SauceUntil`. Shows the plates or burger on top and the sauce drips from them on every machine |
| `BP_OU_Plate` | Actor, replicated, spawned by the host | Expose on spawn: `bLoose`, `DieAt` (loose plates only). Bobs and spins locally; a loose one blinks for its last 1.5 s. Destroyed by the host when taken |
| `BP_OU_Shot` | Actor, replicated, spawned by the host | Expose on spawn: `Thrower`, `Plates` (1 to 3), `StartPos`, `Dir`, `StartAt`. Replicated `EndAt`, `EndPos`, `EndKind` (0 wall, 1 hit, 2 range). Every machine draws it from the clock; it plays its end where `EndPos` says. Hidden on the thrower's own machine |
| `BP_OU_LocalShot` | Actor, not replicated | The thrower's own splat, spawned at once on the thrower's machine. Flies the same way from the local ball and press time; ends where a local trace meets a wall, or when the host's `BP_OU_Shot` ends |
| `DA_MG_OrderUp` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Per-ball speed scale and boost mode** (built by Red Rag Rodeo; see [red-rag-rodeo.md](red-rag-rodeo.md)). The first plate calls `SetBoostMode(2, "THROW")`; a throw or a drop calls `SetBoostMode(0)`. Sauce calls `SetSpeedScale(SauceScale)` and later `SetSpeedScale(1)`. The throw itself is the game mode's `BoostAction(Controller)`.
- **Head-count scaling** (`PlayersAtStart`), for the number of plates.
- **Fun log.** Events: `score`, `lead`, `load` (value = plates now carried), `throw` (value = plates), `hit` (value = the victim's index), `drop` (value = plates), `dodge`, `wall`, `idle`.
- **Stick input** (`StickInput` on `BP_PlayerController_Base`, added by Meltdown's pull piece). The aim reads it if it exists; if not, add it here as that spec describes.

## Networking

- **The host decides every hit,** by distance on a timer, never by hit events. Splats have no collision with balls and never push anyone: a hit is a rule event (sauce, points, dropped plates), and the slowdown goes through `SetSpeedScale`, which is acknowledged by the owner like the shared stop.
- **Shots are data.** `BP_OU_Shot` replicates its start, direction, size and start time once; every machine moves it from `GetServerWorldTimeSeconds`. Nothing replicates movement. A wall stop is computed by the host (a trace along the path each `ShotTick`) and sent as `EndAt` and `EndPos`; clients trace too, so their splat stops at the same wall without waiting.
- **The hit test** (host, every 0.02 s): for each live shot and each ball, the closest distance between the ball's centre and the stretch of path the shot covered since the last tick. Under `HitRadius`, with the ball's bottom under `ClearZ`, it is a candidate.
- **Dodge grace:** a victim's jump reaches the host about half a round trip after the victim pressed it. So a candidate hit waits `DodgeGrace` (0.12 s): if the victim's bottom (on the host) rises over `ClearZ` in that time, it is a dodge (`dodge` in the fun log). This leans toward the dodger by about one-way lag at 150 ms of round trip, as the playbook allows.
- **Throw grace:** you press, see your burger fly, and only then does the host's news arrive that you were hit first. So when a carrier is hit, it is sauced at once, but its plates wait `ThrowGrace` (0.15 s). A throw that arrives in that time was pressed before the player could have known, so it counts, and nothing is dropped. After that the plates drop, and a late local splat ends in a puff.
- **Aim** is the owner's. `BP_OU_PC` works out the aim and the assist on the owning machine, from what that player sees, and sends it with `ServerAim` (unreliable, 10 a second while carrying, and once more as the throw is pressed). `BoostAction` throws along the last `AimDir` it has (checked as a flat unit vector; anything else falls back to the ball's velocity).
- **The thrower sees their own splat at once.** `BP_OU_PC`'s own `IA_Boost` binding spawns `BP_OU_LocalShot` the moment the button is pressed while carrying and the cooldown is ready. The host's `BP_OU_Shot` is hidden on that machine. The local one plays the host's ending when it arrives. A throw the host refuses (cooldown, plates already dropped) shows a puff where the local splat is.
- **Hits land a ping late** for everyone but the host. That is accepted for a party game; the dodge grace, the throw grace and the sauced player's immunity keep it from feeling unfair. Say so in the stage 2 notes if it doesn't.
- **Plates** are host-spawned replicated actors; taking one is the host's distance check on `PlateTick`. The points for a hit use whoever was leading when the splat landed.

## UI

**Definition:**

- `DisplayName` ORDER UP.
- `Tagline` "Stack, throw, splat".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Roll over plates to stack up to three." / "Boost throws them. Bigger stack, more points." / "Get hit and you drop the lot. Jump to dodge."
- `Controls`: Move, Jump, Boost ("Boost / throw").
- `AccentColour` diner red (0.85, 0.12, 0.15).
- `Icon`: a plate with a red splat flying off it.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Status**, bottom right: what your stack would score, "1 PLATE: 1 POINT", "2 PLATES: 2 POINTS", "BURGER: 4 POINTS". Empty shows nothing.
- **Boost ring:** its label changes to "THROW" by itself in boost mode 2.
- **Meter:** while sauced, a red bar draining over `SauceSeconds` with the tag "SAUCED".
- **Row note:** "+1" on the leaders' rows.
- **Alerts:** "SAUCED!", "DROPPED IT!" (you lost a stack), "DODGED!", "+4 BURGER!" for a burger that lands, "+1 LEADER!" for a hit on a leader. The leader bonus isn't in the help lines, so this alert has to teach it.

**In the world:**

- **Aim line** (your machine only, while carrying): a dotted line on the floor 1800 long in your aim direction, white; it snaps and turns red when the assist has a target, and a red ring sits under that target. Shape plus colour: dotted white, solid red.
- **Leader marker** (every machine): a small gold crown sitting on each leading ball, not floating or spinning, so it doesn't read as a pickup.
- **Carried stacks:** one plate with a red splat, two plates, or a tall burger on top of the ball. Everybody can see who is worth hitting.
- **Sauced balls** drip red and leave red spots behind for the 2 s.
- **Splat marks** grow with the stack thrown: 0.7, 1.0 and 1.5 m across.
- **Your ball:** the follow camera keeps it central, but with 12 balls add the playbook's white ring under it.

**Shouts** (global moments only): "LAST ORDERS!" at 60 s.

**Camera:** the default follow camera, pitched to 35 degrees so the aim line and splats read. A sauced player's view gets red drips round the screen edge for the 2 s.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/diner.py`; import with `Tools/orderup_import.py`; map with `Tools/orderup_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Diner_Floor` | 4 x 4 m checker tile (8 x 8 squares), 0.1 m thick. Origin at the centre of the top | `CheckA` (`MI_Kit_DinerFloorA`), `CheckB` (`MI_Kit_DinerFloorB`) | One flat box |
| `SM_Diner_Wall` | 4 m wall panel, 4 m high, a window band and a chrome dado rail; a variant `SM_Diner_WallDoor` with the door. Origin at the foot, centre | `Wall` (`MI_Kit_DinerWall`), `Chrome` (`MI_Kit_Silver`), `Glass` (`MI_Kit_Glass`) | None (invisible walls block) |
| `SM_Diner_Counter` | 4 m counter section, 1 m deep, 1.1 m high, formica top, chrome kick strip. Origin at the foot, centre of the front | `Top` (`MI_Kit_DinerFormica`), `Body` (`MI_Kit_DinerVinyl`), `Chrome` | One box |
| `SM_Diner_Stool` | Stool 0.7 m across, seat 0.6 m high on a 0.1 m pole. Origin at the foot | `Seat` (`MI_Kit_DinerVinyl`), `Chrome` | A box for the seat only (above 0.45 m); the pole a thin box |
| `SM_Diner_Booth` | Booth 3.6 x 2.4 m: two seats 0.5 m high, backs 1.2 m, a table between at 0.9 m. Origin at the foot, centre | `Vinyl` (`MI_Kit_DinerVinyl`), `Top` (`MI_Kit_DinerFormica`), `Chrome` | Boxes: seats, backs, the table top only (above 0.8 m) |
| `SM_Diner_Table` | Table, top 1.6 m square at 0.9 m on a 0.3 m pedestal. Origin at the foot | `Top`, `Chrome` | Top box above 0.8 m, pedestal box |
| `SM_Diner_Jukebox` | 1.5 x 1 x 2 m arched jukebox with glowing bands. Origin at the foot | `Body` (`MI_Kit_DinerVinyl`), `Glow` (`MI_Kit_DinerNeon`), `Chrome` | One box |
| `SM_Diner_Hatch` | Kitchen hatch in the wall with an order bell, 2 m wide. Origin at the foot | `Wall`, `Chrome`, `Bell` (`MI_Kit_Brass`) | None |
| `SM_Diner_Plate` | Plate 0.6 m across with a red splat heaped on it. Two stack neatly on a ball. Origin at the centre of the base | `Plate` (`MI_Kit_China`), `Splat` (`MI_Kit_DinerKetchup`) | None (the host checks distance) |
| `SM_Diner_Burger` | Towering burger 1.2 m tall, 0.8 m across: bun, patty, cheese, lettuce, tomato, bun, a cocktail stick. Only ever seen on a ball carrying three plates. Origin at the base | `Bun` (`MI_Kit_DinerBun`), `Patty` (`MI_Kit_Chocolate`), `Cheese` (`MI_Kit_Gold`), `Lettuce` (`MI_Kit_Mint`), `Tomato` (`MI_Kit_DinerKetchup`) | None |
| `SM_Diner_Splat` | The flying splat: a lumpy blob 0.4 m long, stretched along X. The same for every stack. Origin at the centre | `Splat` | None |
| `SM_Diner_SplatMark` | Flat splat shape on the floor or a wall, 1 m across (scaled by the stack thrown), `Mesh.one_sided`. Origin at the centre | `Splat` | None |
| `SM_Diner_Drip` | Sauce drips that sit on a sauced ball: a cap 0.55 m across with three drips. Origin at the ball's centre | `Splat` | None |
| `SM_Diner_Sign` | Neon "ORDER UP" sign 6 m wide over the hatch. Origin at its back centre | `Neon` (`MI_Kit_DinerNeon`), `Frame` (`MI_Kit_Silver`) | None |
| `SM_Diner_Fan` | Ceiling fan 1.6 m. Origin at the mount | `Chrome` | None |

Reused: `SM_Bazaar_Crown` (Shade Parade's) for the leader, `MI_Kit_China`, `MI_Kit_Silver`, `MI_Kit_Glass`, `MI_Kit_Brass`, `MI_Kit_Chocolate`, `MI_Kit_Gold`, `MI_Kit_Mint`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_DinerFloorA` | Cream (0.92, 0.88, 0.78) | Safe floor: pale and matte |
| `MI_Kit_DinerFloorB` | Pale mint (0.62, 0.85, 0.78) | |
| `MI_Kit_DinerWall` | Butter yellow (0.95, 0.85, 0.5) | Emissive 0.2 so the inside walls don't go dark |
| `MI_Kit_DinerVinyl` | Cherry red (0.75, 0.05, 0.08) | Roughness 0.5 |
| `MI_Kit_DinerFormica` | Pale turquoise (0.45, 0.8, 0.8) | |
| `MI_Kit_DinerNeon` | Pink (1.0, 0.2, 0.55) | Emissive strength 4, green kept low |
| `MI_Kit_DinerKetchup` | Ketchup red (0.85, 0.04, 0.02) | Roughness 0.3. The hazard colour; strong against the pale floor |
| `MI_Kit_DinerBun` | Toasted bun (0.85, 0.5, 0.18) | |

**Map** (`Tools/orderup_build.py`, safe to rerun): floor, walls (with the east wall swapping to an opening for the large room, tagged), counter, stools, booths, tables, jukebox, hatch, sign, fans, plate spot markers (six tagged `Extension`), invisible walls for both sizes (`ExtensionWall` / `NoExtensionWall`), a `BP_ArenaExtension` with `MinPlayers` 9, 12 spawn markers, warm interior lights and an evening sky through the windows.

Add a `Gallery/Diner` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Diner_Bell` | New | The order bell at "LAST ORDERS!". It must be heard |
| `S_Diner_Ding` | New, short | The third plate: a bright ding everybody nearby hears. It says a burger is about to fly |
| `S_Diner_Load` | New | Taking a plate: a china clink, higher for the second |
| `S_Diner_Drop` | New | A stack dropped: plates clattering |
| `S_Diner_Throw` | New | A wet whoosh |
| `S_Diner_Splat` | New | A hit: a fat wet slap. A softer one for a wall |
| `S_Diner_Sauce` | New, 2 s | Squelching while sauced (the victim's machine only) |
| `S_Diner_Fryer` | New, 15 s loop | Kitchen ambience |
| `S_Music_Diner`, `S_Music_DinerIntense` | New, 32 s loops | Rock and roll on the jukebox; intense from 60 s |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_diner_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Does aiming from the follow camera work? Prove this first: a stack makes a miss hurt more.
2. Do you sometimes throw one plate, sometimes wait for three? If everybody always waits, lower `PlateRespawn`.
3. When somebody carries a burger, do the others go for them?
4. Does a dodge feel fair, and does a hit that beats your throw feel fair?
5. Can somebody win by sitting in a booth with a burger?

**Script:** `Tools/mp_test/orderup_round.py`, host and one client.

1. Put three plates under the client's ball, one at a time. `Stack` counts 1, 2, 3 on both windows, the third makes a burger, and a fourth plate is left alone.
2. From the client, throw one plate at the standing host from 800 away. The client's own splat shows at once, the host is sauced on both windows and the client scores 1.
3. Throw a burger at the host while it isn't leading: 4 points. Throw one plate at it while it is: 2.
4. Give the client two plates and hit it. Both land around it, and the host can take one.
5. Hit the client and make it throw within `ThrowGrace` (0.15 s): the throw counts and nothing drops. Throw later: the plates drop and the local splat puffs out.
6. Jump the client 0.15 s before a burger arrives: a dodge, no score, on both windows.
7. Throw into a booth back: the splat ends at the wall on both windows.
8. Play the round out: plates come back faster after "LAST ORDERS!", both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Order Up to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Stack, throw, splat"). In its body link docs/minigames/order-up.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Order Up grey-box from docs/minigames/order-up.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. It needs the per-ball speed scale and boost mode (docs/minigames/red-rag-rodeo.md)
and StickInput (docs/minigames/meltdown.md); if StickInput isn't on the shared controller yet, add it as that
spec describes.
- Create it with Tools/new_minigame.py ("OrderUp", "ORDER UP", modules ["Score", "Timer"]), Timer Duration 75.
- Build the diner from engine cubes and cylinders at the sizes in the Arena section (counter, stools, booths,
  tables with collision only on their tops, jukebox), invisible walls for both sizes and 12 spawn markers, plus
  plate spot markers (12, and 6 in the back room), from a rerunnable Tools/orderup_build.py.
- Write every rule with the Tune variables as defaults: plates and stacks up to three, the throw through
  BoostAction, shots as clock-driven data with the host's hit test, wall traces, dodge grace and throw grace,
  ServerAim and the assist, the thrower's local splat, sauce through SetSpeedScale, dropped plates. Sphere and
  cube placeholders.
- Build the aim line now (it is the game's readability); use the shared HUD frame otherwise. Fill DA_MG_OrderUp
  and enable it.
Then run the lazy tests in docs/minigames/README.md with dev-mode test players (hold boost and hide in a booth
by hand too) and play one full round with a client. Report what you saw against the spec's What to check list.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't start art.
```

**Stage 2: network**

```
Network-test Order Up (docs/minigames/order-up.md, Networking and What to check sections). Write
Tools/mp_test/orderup_round.py as the spec describes and run it with a host and one client, once at 0 and once
at 150 ms of lag. Check every plate, throw, hit, dodge and dropped stack from the client side as well as the
host, and count corrections during sauce. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md (this is the first ranged attack: write down how shots, aim, dodge grace and throw
grace worked).
```

**Stage 3: UI**

```
Design the Order Up stacks and aim line from the UI section of docs/minigames/order-up.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/PromptsKenney): three options for the carried
stacks, the aim line and the stack status in the shared HUD frame, shown over a screenshot of the grey-box at 8
balls with one, two and three plates carried and one ball sauced, and stop for me to pick.
After I pick: build them, filling the frame from FeedHud (no widget of this game's own), with the leader crown,
sauced look and alerts. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Order Up art from the Art section of docs/minigames/order-up.md, following docs/art-kit.md. Write
Tools/blender/assets/diner.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX collision as
listed; table and stool collision only where the spec says), build it with build_kit.py, import with a new
Tools/orderup_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_Diner* instances
after checking the names are free), and add a Gallery/Diner group to KitGallery. Show me captures of each piece
in the lit gallery before placing them.
After I approve, switch Tools/orderup_build.py from grey-box to the real pieces, trace that splats still pass
under tables and between stools, set the lighting, and check the intro sweep and follow camera with captures.
```

**Stage 5: sound**

```
Make the Order Up sounds from the Sound section of docs/minigames/order-up.md with a new
Tools/audio/make_diner_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the order bell at "LAST ORDERS!", the ding on a third plate, plates taken and dropped, throw, hit
and wall splats, the sauce squelch on the victim's machine, fryer ambience, and the intense music from 60 s.
Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Order Up has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Playable with the aim line; boost mode and speed scale used, not copied
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round; dodges and late throws fair from the client
- [ ] HUD frame filled; crown, aim line, stacks and alerts built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is a small aim assist enough? Aiming by roll direction from a follow camera was the first worry about this game, so the aim comes from the stick first.
- Is losing the whole stack on a miss too harsh for a burger? Judge it by hand before changing the pays.

## Playtest notes

None yet.
