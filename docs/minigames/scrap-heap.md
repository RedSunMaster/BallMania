# Scrap Heap

**Status:** spec only, written 20 December 2026, points rules rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#14-scrap-heap); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Grab the magnet and be the scrap giant, until they knock you to bits |
| Three words | Grab, flatten, topple |
| Format | One giant per four players against the rest, roles passed by play, score on a timer, nobody goes out |
| Length | 80 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. First user of boost mode 2 (a game action); uses the steal helper and flattened state; a rigid-parts crane |
| Modules | Score (`Unit` "points"), Timer (`Duration` 80), Steal (`BP_MGModule_Steal`) |
| Folder | `Content/BallMania/Minigames/ScrapHeap` |
| Theme | A junkyard at golden hour: gravel, wrecked cars, tyre stacks, oil drums, a tall crane turning slowly in the middle, a car crusher thumping beyond the fence |

## Rules

1. Balls start round the yard fence (12 `BP_MinigameSpawn` markers). Magnets hang from the crane's jib, one per giant: `GiantCount` = ceil(players / 4), so 1 for 2 to 4, 2 for 5 to 8, 3 for 9 to 12.
2. **The crane:** the jib turns at `JibTurn` (12 degrees a second, a full turn in 30 s). Each magnet hangs from its own hook at a fixed radius (`HookRadii` 600, 1000, 1400, filled from the inside out), its bottom `MagnetLow` (70) above the ground. They are visual only, with no collision.
3. **Taking a magnet:** a small ball whose centre comes within `MagnetReach` (110, horizontal) of a hanging magnet takes it. Scrap flies onto the ball and it becomes a **full-size giant at once**: `GiantStart` size 3, or size 2 in a two-player game. Giants never grow.
4. **Giants by size.** A giant only gets smaller, one size per hit:

   | Size | Hits left | Looks (mesh scale) | Squash reach | Slam radius | Speed | Ground friction |
   |---|---|---|---|---|---|---|
   | 3 | 3 | 2.8x (140 across) | 105 | 250 | 0.94x | 1.8 |
   | 2 | 2 | 2.2x (110) | 90 | 210 | 1.0x | 2.5 |
   | 1 | 1 | 1.6x (80) | 75 | 170 | 1.04x | 3.5 |

   A battered giant is quicker but reaches less far. Lower friction means wider turns. Only the mesh and the host's reaches change; the capsule never does.
5. **Rolling over a ball.** A small ball is flattened if the giant is rolling faster than `SquashMinSpeed` (150) and meets it with its **front** (`FrontArc`, the 120 degrees round its heading), their centres within the size's squash reach at any point of the tick (swept). The giant scores `FlattenPay` (2), whatever its size.
6. **Slam (the giant's boost):** a giant's boost button is a SLAM (boost mode 2).
   - The giant hops (`SlamHop` 450 up, about 0.9 s in the air, keeping half its speed). A warning ring the size of its slam radius follows under it.
   - On landing, every small ball within the slam radius, all round (horizontal, at any height: jumping doesn't save you), is flattened and the giant scores 2 for each.
   - It uses the shared boost cooldown (2.5 s), so the shared meter is honest.
7. **Flattened:** the ball is pressed into a hubcap for `FlatSeconds` (2.0 s) with no input, then pops up immune to squashes and slams for `FlatImmune` (3.0 s, longer than the 2.5 s boost cooldown). It loses no points.
8. **Knocking a giant to bits.** A small ball that boosts into a giant's **side or back** hits it. That is everywhere outside the front 120 degrees: `BackArc`, 240 degrees.
   - The touch counts for `HitTouch` (0.8 s) after the boost launches, as in Red Rag Rodeo. The angle is taken from the hitter's own view at the touch, against the giant's heading (its horizontal velocity when faster than 100, otherwise its last heading).
   - **Every hit scores `HitPay` (2)** and knocks one size off. Scrap flies off for show; there is nothing to pick up.
   - **The last hit takes the magnet.** That player scores the same 2 and becomes a full-size giant. The old giant collapses flat for `FlatSeconds` and then has the usual 3.0 s of safety. It can't take a magnet while flat, so the magnet can't go straight back.
   - The hitter is launched clear (`ClearOut` 700, `ClearUp` 350).
   - After each hit, and on becoming a giant, a giant can't be hit for `GiantImmune` (2.6 s) and shimmers. That is just over the boost cooldown, so whoever landed the hit has a boost ready again when it ends. From size 3 a giant stands at least 5.2 s after the first hit.
   - A boost into the front is a normal bump, and the giant may roll over you.
   - If two hits, or a hit and a slam landing, fall together, the earlier counts. A true tie goes by lot.
9. **Two players only:** the giant also scores `ReignPay` (1) for every `ReignSeconds` (3) full seconds of its reign, shown as "+1". Without it a leader could stay small and run away for the rest of the round, with nobody else to score. With 3 or more players it is off.
10. **20 s left:** the crane sounds its horn and the music turns intense. No rule changes.
11. **Nobody leaves the yard.** Invisible Pawn-only walls, 800 high, at the fence. There is no fall zone.
12. **A giant who leaves** returns their magnet to its hook. The next player to reach it starts at full size.

### Scoring, 25 December 2026

In the first version a giant grew every 8 s and earned more for each flatten the longer it lasted. It ran away with the round: a grown giant needed three hits and could grow back between them, and the hit that took the magnet paid most, so attacking the strongest giant helped the next player more than you. Hits only worked from behind. Loose scrap to collect and a late change of rules made too much to explain in three lines. Five rules were compared on paper only:

| Option | Verdict |
|---|---|
| **Full giant, knocked to bits** (full size at once, every hit pays, the last takes the magnet) | **Chosen.** Every reign has a visible end that others bring about, and nobody works for free |
| Any boosted hit takes the magnet | Red Rag Rodeo with a bigger ball. Nobody is a giant long enough to feel like one |
| Everybody grows on scrap, biggest at the horn wins | Collecting, and nobody can touch the leader |
| Longest reign wins | Best play is to run away from everybody, the fault Richard found in Button It |
| The first version unchanged | All the faults above |

A second look set the giant's safety to 2.6 s: at 1.5 s, whoever landed one hit had no boost ready for the next, which rewards waiting for the last hit. It also gave the front and the sides one clear rule each, added the pay for reigning with two players, and dropped a faster last 20 s that changed nothing.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep follows the turning jib down to the magnets, then the yard |
| 0 to 4 s | A scramble for the magnets as they swing past |
| 4 to 20 s | Full-size giants hunt; the first squash, slam and hit teach the rules |
| 20 to 60 s | Giants are knocked down size by size; the last hit makes a new one; magnets change hands |
| 60 s (20 s left) | The crane horn; the music turns intense |
| 80 s | Results by score |

## Tuning

All on `BP_MG_ScrapHeap_GM`, category `Tune`. Change the defaults, not the graph. Per-size values are arrays of three. Steal numbers are on the Steal module's component.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `GiantCount` rule | ceil(players / 4) | | |
| `GiantStart` | 3 (2 with two players) | | Shorter reigns |
| `GiantScale` (size 1, 2, 3) | 1.6, 2.2, 2.8 | Bigger targets | |
| `SquashReach` | 75, 90, 105 | Giants flatten more | Giants must aim |
| `SlamRadius` | 170, 210, 250 | Slams dominate | Slams are a finisher only |
| `SlamHop` | 450 | Longer warning in the air | Quicker slam |
| `FlattenPay`, `HitPay` | 2, 2 | Raise one alone and that role wins more | Keep them equal to start with |
| `GiantSpeedScale` | 1.04, 1.0, 0.94 | Faster giants | Slower giants |
| `GiantFriction` | 3.5, 2.5, 1.8 | Tighter turns | Wider turns: sides and backs are easier to reach |
| `SquashMinSpeed` | 150 | Parked giants harmless | |
| `FlatSeconds` | 2.0 s | Harsher penalty | Keep at or under 2.5 |
| `FlatImmune` | 3.0 s | Fewer chain flattens | Keep above `BoostCooldown` |
| `FrontArc`, `BackArc` | 120, 240 degrees (always 360 together) | A wider front makes giants harder to hit | A wider back makes them easier |
| `HitTouch` | 0.8 s | Boosts count for longer after the press | Only the start of a boost counts |
| `ReignPay`, `ReignSeconds` (two players only) | 1, 3 s | Running away while small costs a leader more | |
| `GiantImmune` | 2.6 s | Longer reigns | Keep above `BoostCooldown` |
| `MagnetReach` | 110 | Easier to grab a swinging magnet | |
| `JibTurn` | 12 deg/s | Magnets harder to catch | Easier |

## Player counts

Read from `PlayersAtStart` (the head-count scaling piece). There are no AI balls.

| Players | Giants | Yard | Notes |
|---|---|---|---|
| 2 | 1, starting at size 2 | Small (radius 1400) | A duel: two hits topple the giant, and reigning pays 1 every 3 s |
| 3 to 4 | 1 | Small | Two or three small balls work round one giant |
| 5 to 8 | 2 | Large (radius 1900, `BP_ArenaExtension`, `MinPlayers` 5) | |
| 9 to 12 | 3 | Large | |

## Finishing order

The Score module ranks by total. Ties share a place, and the shared [dice roll-off](../minigame-framework.md#tie-break-dice-roll-off) settles them. `ResultText` is "`N` points".

## Controls

`BP_SH_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 620 | Giants at 1.04x to 0.94x are near the small balls' speed; the boost is the small balls' edge |
| `JumpZ` | 600 | A hop of about 180 for small balls (hop a drum, a tyre stack, a squash) |
| `bCanJump` | on; the controller turns it off while its ball is a giant (from the replicated size, as Pins vs Balls' `RoleTick` does) | Giants can't jump |
| `bCanBoost` | on, "BOOST" | Small balls' hits; giants' slam through boost mode 2 |
| `BoostPower` | 3.0 | About 1300 for small balls |
| `BoostCooldown` | 2.5 | `FlatImmune` and `GiantImmune` must stay above it |
| `bCanDraft`, `bSlopeSpeed` | off | |
| `bUseBallSpeed` | on | Giants' speed by size |

`BumpScale` on the game mode: 1.0.

**Every role and state against every button:**

| State | Move | Jump | Boost | Takes a magnet | Can be flattened | Can lose a size |
|---|---|---|---|---|---|---|
| Frozen (before the round) | No | No | No (shared rule) | No | No | n/a |
| Small | Yes, 620 | Yes | Yes: a hit on a giant's side or back within 0.8 s of the boost | Yes | Yes | n/a |
| Small, flattened | **No input** | No | **Refused** (boost mode 1) | No | No | n/a |
| Small, immune after flattening (an old giant too) | Yes | Yes | Yes | Yes | No, for 3.0 s | n/a |
| Giant | Yes, by size (`SpeedScale`) | **No** (`bCanJump` off) | **SLAM** (boost mode 2, label "SLAM") | No (one each) | No | Yes, by a boost into its side or back |
| Giant, immune | Yes | No | SLAM | No | No | No, for 2.6 s |
| Giant, in a slam hop | Air control only | No | No (cooldown) | No | No | Yes, unless immune |

Check each row with a test player and from a client, while turning, reversing and with nothing held.

## Arena

Units are cm, relative to the yard floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the crane's centre at floor height. `ViewScale` 1.3 (1.6 with the large yard). Giants are big, so the cameras need the room.

```
            top view (not to scale)
        .----------- corrugated fence r 1900 (large) ----------.
      .'    wreck        tyres           drum      wreck        '.
     /   .------- small fence r 1400 (NoExtension) -------.       \
    |   /   drum    . - - hook ring r 1000 - - .   tyres   \       |
    |  |  wreck   .   . - r 600 - .           .   pile ramp |      |
    |  |         .   .   [ CRANE ]  .         .             |      |
    |  |  tyres   .   ' - - - - - '           .     wreck   |      |
    |   \          ' - - - - - - - - - - - - '             /       |
     \   '-------------------------------------------------'      /
      '.   pile ramp           drum               tyres          .'
        '--------------------------------------------------------'
          car crusher and stacked wrecks beyond the fence (scenery)
```

- **Yard floor:** a gravel disc to radius 2400 with dirt paths, flat.
- **Fences:** a small ring of corrugated panels at radius 1400 (tag `NoExtension`) and a large one at 1900 (`Extension`), 250 high, with no collision; each with a ring of 24 invisible boxes, Pawn only, 800 high, just inside (`NoExtensionWall` / `ExtensionWall`). `BP_ArenaExtension` with `MinPlayers` 5.
- **Crane:** a base block 300 x 300 x 150 in the middle (box collision: a wall to circle). The tower, jib and cab are above reach and have no collision. The jib turns from the server clock.
- **Magnet bands:** keep everything taller than 50 out of a band 150 either side of each hook radius, so a hanging magnet never passes through a prop.
- **Props** (between the bands):
  - car wrecks 400 x 190 x 120 (a jump clears them, a giant goes round);
  - tyre stacks, radius 50, 90 high;
  - oil drums, radius 30, 90 high;
  - scrap-pile ramps 600 x 400 rising 150 at 20 degrees to a flat top: high ground a giant can roll up, but slowly.
  - Small yard: 3 wrecks, 3 tyre stacks, 3 drums, 1 ramp. Large: 6, 5, 5, 2.
- **Spawn markers:** 12 on a circle of radius 1250, 92 above the floor, outside the magnet bands.
- **Size check:** a size 3 giant is 140 across. With three of them in the large yard (about 1130 m²) there is room; in the small yard (about 615 m²) one giant at size 3 plus two small balls is a tight but fair chase. Check the slam radius (250 at size 3, about 20 m² of yard) never covers a third of the small yard.
- **Colour language:** gravel is the pale safe floor; magnets glow electric blue (the prize); the arc round every giant's sides and back glows yellow (the target); the crusher's warm-edged plates are scenery outside the fence.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_ScrapHeap_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer, plus a `BP_MGModule_Steal` component) | Tune variables; `FloorZ`; `MagnetTick` (0.05 s: takes), `SquashTick` (0.05 s), `TakeHit` (from reported touches), `ReignTick` (two players only), `MakeGiant(Ball, Magnet)`, `MakeSmall(Ball)`, `SetSize(Ball, Size)`, `Collapse(Ball)`, `Slam(Ball)`, `SlamLand(Ball)`, `ResetArena`. Implements `BPI_StealRules`. Game-state class `BP_SH_GS`, controller `BP_SH_PC`, pawn `BP_SH_Ball` |
| `BP_SH_GS` | `BP_Minigame_GS` | Replicated: `Magnets` (array of `BP_SH_Magnet`), `JibStart` (server time) |
| `BP_SH_PC` | `BP_Minigame_PC` | Movement defaults; turns `bCanJump` off while its ball is a giant; longer camera boom by size (x1 + 0.25 x size); `HowCardTitle` / `HowCardText` by role; `BoostAction` passes a giant's boost to the game mode as a slam; `bUseHudFrame` and `FeedHud` |
| `BP_SH_Ball` | `BP_Character` | Replicated `GiantSize` (0 small, 1 to 3; RepNotify), `MagnetIndex`, `GiantSince`, `bSlamming`. A small ball's own machine reports its boosted touches on giants. Applied on every machine each tick from `GiantSize`: the ball mesh and `ScrapShell` scaled by `GiantScale` and raised 25 x (scale - 1) so they sit on the floor; ground friction and acceleration from the size. `BackArc` mesh round giants, its gap at the front, turned to the heading worked out locally from the replicated velocity. Never actor scale (it doesn't replicate, and it would grow the capsule) |
| `BP_SH_Magnet` | Actor, replicated, no collision | `Hook` (index), `Holder` (pawn). Every machine places it under its hook from `JibStart` and the server clock; hidden while held; the cable mesh stretches from the jib to it |
| `BP_SH_Crane` | Actor, placed | Tower, jib, counter-jib, cab and hooks as components; the jib's yaw from `JibStart` and the server clock on every machine |
| `BP_SH_Crusher` | Actor, placed, scenery | Plate moved by a timeline every 12 s from the server clock; no collision |
| `DA_MG_ScrapHeap` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Slam, step by step** (host):

1. The controller's `BoostAction` fires on the host from the shared boost path (mode 2, cooldown already checked).
2. If the giant is on the ground, launch it up `SlamHop` with half its horizontal speed through `LaunchCharacter_Multicast` and set `bSlamming`. Every machine shows the ball's own warning ring (`SM_Telegraph_Ring`, scaled to the size's slam radius) on the ground under it while that is set.
3. When the giant's movement mode returns to walking with `bSlamming` set, flatten every small, unflattened, non-immune ball within the slam radius; pay; clear `bSlamming`; shake the cameras within 1500.

**Roles.** `MakeGiant` and `MakeSmall` set together: `GiantSize`, `MagnetIndex`, `SetSpeedScale` by size, `SetBoostMode(2, "SLAM")` or `SetBoostMode(0)`, the steal helper's target list, and `ForceNetUpdate` on the ball.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log** (Lightning Rod). Events: `score`, `lead`, `magnet` (taken from a hook), `squash` (value = size), `slam` (value = balls flattened), `hit` (a size knocked off; value = size left), `topple` (the last hit), `flat` (value = seconds; also logged as `out` and `back` for the setback measure).
- **Per-player pop** (Lightning Rod).
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets `GiantCount`, `GiantStart`, the two-player reign pay and the yard.
- **Warning ring:** the `SM_Telegraph_Ring` mesh, driven by the ball itself.
- **Per-ball speed scale and boost mode** (Red Rag Rodeo). This is the first game to use mode 2 (a game action).
- **Steal helper** (Red Rag Rodeo) for the targets, vetoes, launch and immunity: targets are the giants; `CanSteal` refuses hitters that are giants or flattened, and touches on the giant's front; `OnSteal` knocks a size off or passes the magnet and pays `HitPay`; `StealImmune` is set to `GiantImmune`. It protects the new holder by default, so `OnSteal` also sets `StealImmuneUntil` on a giant that was hit and kept the magnet. Its own position check misses real touches, so feed it reported touches as Rodeo does (see Networking).
- **Flattened state with immunity** (Button It, built): `Flatten(FlatSeconds, FlatImmune)` on `BP_Character`, also for an old giant after the last hit.

## Networking

- The host decides magnet takes, squashes, slams, hits, the last hit and pay.
- **Hits count at the touch,** as in [Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only). The hitter's own machine reports the moment its boosted ball comes within the giant's squash reach, with the angle it saw. The host accepts it if the boost launched within 0.8 s, the giant wasn't immune, and its own record of the last 0.5 s makes the distance and the angle plausible.
- **Front or side is settled once per touch.** An accepted hit from the side or back can't also be a squash. Squashes are swept distance checks on the host, inside the front 120 degrees only. Judge touches in time order, so an earlier slam landing beats a later hit and the other way round.
- Slams flatten by horizontal distance at any height, so no client's height is judged.
- `GiantSize` replicates; every machine scales the meshes from it. Speed, friction and acceleration by size are applied on the host and the owning machine from the replicated size, never from the velocity, so they agree. `SetSpeedScale` hands the new speed to the owner first, then the host ([networking](../unreal/networking.md#movement-and-bouncing)).
- The slam hop and the hitter's launch go through `LaunchCharacter_Multicast`, which hands a client's launch to its owner first. On a client at 150 ms the hop starts a round trip late; note how it feels.
- The crane and magnets move from the server clock on every machine; the magnets' holders replicate.
- Flattening uses the shared flattened state, whose input lock runs on the owner and the host.
- Look for corrections at 150 ms during a squash, a slam landing, a hit and a size change.

## UI

**Definition:**

- `DisplayName` SCRAP HEAP.
- `Tagline` "Grab, flatten, topple".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Grab the magnet to be a giant. Flatten rivals." / "Small? Boost into a giant's side or back." / "Every hit scores. The last makes you the giant."
- `Controls`: Move, Jump, Boost.
- `AccentColour` rust orange (0.85, 0.42, 0.12).
- `Icon`: a magnet on a cable over a ball covered in scrap.

**How-to card:** the shared card, with jump and boost rows. Per player, set on `BP_SH_PC` when the ball's role changes:

| Role | `HowCardTitle` | `HowCardText` |
|---|---|---|
| Small | KNOCK IT TO BITS | Boost into a giant's side or back. Every hit scores. |
| Giant | YOU'RE A GIANT! | Roll over balls with your front, or slam. |

`bHowCardShow` turns on for 2.5 s the first time a player becomes a giant in a round, then off. The ready check and intro show the small card.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Hits left** (giant): the meter in rust, with one magnet icon for each hit you can still take (`SetMeter`, `SetMeterIcon`). It is held bright while you can't be hit.
- **Behind you** (giant): a held alert, "BEHIND YOU!", while a small ball with its boost ready is within 600 of your side or back and you can be hit. **The most important element for a giant**: a hit must never come from nowhere.
- **Slam:** the shared boost ring, labelled "SLAM" while you are a giant (boost mode 2), "BOOST" when small, locked while flattened (boost mode 1).
- **Who has a magnet:** "GIANT 3" at the end of that player's row, with the size (`SetRowNote`).
- **Status**, bottom right (`SetStatus`): "BACK IN n.n" while flattened, "CAN'T BE HIT" while a giant is safe, "MAGNET IS FREE" to small balls while one hangs from the crane.

**In the world:**

- **The giant** is its own customised ball, scaled, wrapped in the scrap shell: unmistakable by size and shape.
- **Target arc** (`SM_Junk_BackArc`, every machine): a glowing yellow 240-degree arc on the ground round each giant's sides and back, with chevrons pointing in. The gap at the front is the side to stay away from. Shape plus colour, so it reads for colour-blind players. It goes dark while the giant can't be hit.
- **Rear marker** (your own giant, your screen only): a red arrow on the ground at your ball's edge, toward the small ball that set off "BEHIND YOU!".
- **Slam ring:** a shrinking ring under a hopping giant, in red.
- **Flattened ball:** squashed flat on a hubcap (`SM_Junk_Hubcap`). **Immune shimmer** after it, white at 6 Hz; the same on a giant that can't be hit.
- **Numbers:** a white "+2" over a giant for each flatten and over a ball for each hit; "+1" over a reigning giant with two players.

**Per-player pops:**

- Becoming a giant from the crane: "YOU'RE A GIANT!" (rust).
- Giant on a flatten: "SQUASH! +2" (gold); on a slam with several: "SLAM x3! +6" (gold).
- Flattened: "FLATTENED!" (red).
- A hit: "HIT! +2" (gold); the last hit: "TOPPLED! +2" (gold), then "YOU'RE A GIANT!".
- Giant hit: "SIZE DOWN!" (red); losing the magnet: "KNOCKED TO BITS!" (red).

**Shouts:** none. The horn at 20 s left is a sound only.

**Camera:** the follow camera, pulled back by size for a giant. A slam shakes cameras within 1500 (`BP_BombShake` style, scaled by size).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/junkyard.py`; import with `Tools/junkyard_import.py`; map with `Tools/scrapheap_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Junk_Ground` | Gravel disc, radius 24 m, 1 m thick, darker dirt paths. Origin at the centre of the top | `Gravel` (`MI_Kit_JunkGravel`), `Dirt` (`MI_Kit_JunkDirt`) | One flat box |
| `SM_Junk_Fence` | 4 m corrugated panel along Y, 2.5 m high, a rusty post at one end, a few dents. Origin at the foot of the post | `Sheet` (`MI_Kit_JunkSteel`), `Rust` (`MI_Kit_JunkRust`) | None (invisible walls block) |
| `SM_Junk_Wreck` | Flattened car, 4.0 x 1.9 x 1.2 m, no wheels, broken glass (three colour variants by material on `Paint`). Origin at the foot centre | `Paint` (`MI_Kit_JunkCarRed` / `Blue` / `Green`), `Rust`, `Glass` (`MI_Kit_Glass`), `Tyre` (`MI_Kit_JunkTyre`) | Two `UCX_` boxes (body and cabin) |
| `SM_Junk_Tyres` | Stack of four tyres, 1.0 m across, 0.9 m high, leaning. Origin at the foot centre | `Tyre` | Cylinder hull |
| `SM_Junk_Drum` | Oil drum 0.6 m across, 0.9 m high, a hazard stripe and a dent. Origin at the foot centre | `Drum` (`MI_Kit_JunkCarBlue`), `Stripe` (`MI_Kit_JunkHazard`), `Rust` | Cylinder hull |
| `SM_Junk_Pile` | Scrap-pile ramp, 6 x 4 m, rising 1.5 m at 20 degrees along +Y to a 1.5 m flat top, junk bits on the sides only. Origin at the low end, centre (check the FBX Y flip) | `Rust`, `Sheet`, `Dirt` | `UCX_` wedge plus a top box |
| `SM_Junk_CraneBase` | 3 x 3 x 1.5 m concrete block with bolts. Origin at the foot centre | `Concrete` (`MI_Kit_JunkConcrete`), `Iron` (`MI_Kit_Iron`) | Box |
| `SM_Junk_CraneTower` | Lattice tower 1.5 m square, 14 m tall, on the base. Origin at its foot | `Crane` (`MI_Kit_JunkHazard`), `Iron` | None |
| `SM_Junk_CraneJib` | Lattice jib 18 m long from the pivot, 4 m counter-jib with a weight, hooks under it at 6, 10 and 14 m. Origin at the pivot | `Crane`, `Iron`, `Concrete` | None |
| `SM_Junk_CraneCab` | Operator's cab under the pivot, 2 m box with windows. Origin at the pivot | `Crane`, `Glass` | None |
| `SM_Junk_Cable` | Steel cable, 1 m unit along -Z, 4 cm thick. Origin at the top; scale Z to length | `Iron` | None |
| `SM_Junk_Magnet` | Round lifting magnet 1.2 m across, 0.45 m thick, a glowing face underneath, hazard band, chain shackle on top. Origin at the shackle | `Body` (`MI_Kit_Iron`), `Stripe` (`MI_Kit_JunkHazard`), `Glow` (`MI_Kit_JunkMagnet`) | None |
| `SM_Junk_ScrapShell` | Junk wrapped round a 0.25 m radius ball (springs, a hubcap, cans, bolts, a pipe), outer edge at 0.3 m, gaps so the ball's colour shows. Origin at the ball centre, facing +X (scaled with the ball) | `Rust`, `Sheet`, `Bolt` (`MI_Kit_Brass`) | None |
| `SM_Junk_Hubcap` | Hubcap 0.7 m across, 0.08 m thick. Origin at the centre of the bottom | `Sheet`, `Bolt` | None |
| `SM_Junk_BackArc` | Flat 240-degree arc, inner radius 1.0 m, outer 1.3 m (scaled by size), five chevrons pointing in, one-sided (`Mesh.one_sided`), 2 cm up. Origin at the arc's centre, its middle along -X (behind) and its 120-degree gap along +X (the front) | `Arc` (`MI_Kit_JunkArc`) | None |
| `SM_Junk_CrusherBase`, `SM_Junk_CrusherPlate`, `SM_Junk_CarCube` | Crusher frame 6 x 4 x 3 m, a plate 5.6 x 3.6 x 0.6 m, a crushed car cube 1.5 m. Origins at the foot centre (plate at its centre) | `Crane`, `Iron`, `Rust`, `Paint` | None (outside the fence) |
| `SM_Junk_Stack` | A stack of three wrecks, 4.5 m high, scenery beyond the fence. Origin at the foot centre | As `SM_Junk_Wreck` | None |

**Animated props:** rigid parts only.

- `BP_SH_Crane`: the jib (with counter-jib, cab and hooks as one rotating component) turns at `JibTurn` from the server clock. The magnets and cables are separate actors placed under the hooks.
- `BP_SH_Crusher`: every 12 s the plate drops 2.4 m in 0.4 s, holds 1 s, rises over 2 s; a car cube pops out the side (timeline).

**New materials** (instances of `M_Kit_Master`; none of these names exists yet; check again before creating):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_JunkGravel` | Pale warm grey (0.62, 0.58, 0.52) | `Variation` 0.2, `VariationScale` 250 |
| `MI_Kit_JunkDirt` | Dusty brown (0.48, 0.38, 0.28) | |
| `MI_Kit_JunkRust` | Rust (0.55, 0.25, 0.1) | `Variation` 0.25, `VariationScale` 80 |
| `MI_Kit_JunkSteel` | Weathered steel (0.48, 0.5, 0.53) | `Metallic` 0.3, `Roughness` 0.7 (props only; floors stay at metallic 0) |
| `MI_Kit_JunkConcrete` | Concrete (0.7, 0.68, 0.64) | |
| `MI_Kit_JunkCarRed` | Faded red (0.7, 0.12, 0.1) | |
| `MI_Kit_JunkCarBlue` | Faded blue (0.15, 0.3, 0.6) | |
| `MI_Kit_JunkCarGreen` | Faded green (0.25, 0.45, 0.2) | |
| `MI_Kit_JunkTyre` | Near black (0.07, 0.07, 0.08) | |
| `MI_Kit_JunkHazard` | Crane yellow (1.0, 0.75, 0.05) | |
| `MI_Kit_JunkMagnet` | Electric blue (0.2, 0.6, 1.0) | Emissive strength 2 |
| `MI_Kit_JunkArc` | Yellow (1.0, 0.85, 0.1) | Emissive strength 2.5, green kept below red so it doesn't wash white |

**Map** (`Tools/scrapheap_build.py`, safe to rerun):

- ground, both fence rings and their invisible walls with extension tags, a `BP_ArenaExtension` with `MinPlayers` 5;
- the crane in the middle, magnets for the head count, wrecks, tyres, drums and ramps outside the magnet bands;
- 12 spawn markers;
- the crusher and wreck stacks beyond the large fence, a few lamp posts;
- a low golden-hour sun from one side so the jib throws a long shadow, warm haze.

Add a `Gallery/Junk` group to `KitGallery`, with a ball in its scrap shell at each of the three sizes.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_SH_Clank` | New | Taking a magnet: scrap slamming onto the ball |
| `S_SH_Hum` | New, 2 s loop | Each hanging magnet's electric hum, short range |
| `S_SH_SlamRise` | New | A slam hop: a rising whine while the giant is in the air. **A warning; it must be heard** |
| `S_SH_Slam` | New | The slam landing: a deep metal boom |
| `S_SH_Crunch` | New | A ball flattened: a tin-can crunch |
| `S_SH_Clatter` | New | A hit: scrap clattering off, longer and lower for the last one as the giant collapses |
| `S_SH_Horn` | New | The crane horn at 20 s left. It must be heard |
| `S_SH_Crane`, `S_SH_Crusher` | New, loops | Ambient: the crane motor, the crusher's thump every 12 s |
| `S_Music_Junk`, `S_Music_JunkIntense` | New, 38 s loops | Music; intense from 20 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_junk_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Does being a giant feel powerful but never safe? A reign should last roughly 8 to 25 s. If giants fall in a few seconds, raise `GiantImmune` first.
2. With four players, does everybody get to be the giant at least once?
3. Do players attack a full-size giant, or hang back and wait for the last hit?
4. Can you tell at a glance which side of a giant to hit, and as the giant, do you see a hit coming?
5. Is being flattened a short, funny setback?
6. With two players, does a leader still try to run away?

**Script:** `Tools/mp_test/scrap_round.py`, host and one client. It is a two-player game, so giants start at size 2; a dev-only `ForceSize` (0 off) starts them at 3. The giant also earns its reign pay in every step, so allow for it when checking points.

1. Drive the client under a magnet. Both windows show a full-size giant (mesh scale by size, capsule unchanged), and it can't be hit for 2.6 s.
2. Drive the client over the host's ball. The host is flattened on both windows, can't move or boost, and the client scores 2. A ball touched by the giant's side isn't flattened.
3. Press boost on the client. It hops, its meter reads "SLAM", and on landing the host is flattened if it is inside the ring.
4. Boost the host into the client's side, after the shimmer ends. Both windows show the giant one size smaller and 2 points for the host. A boost into its front does nothing.
5. Hit again until the magnet changes hands. The hitter scores 2 and is a full-size giant, and the old giant lies flat for 2 s on both windows.
6. Leave a giant alone for 6 s with two players: it scores 2 from reigning.
7. Play the round out: the horn sounds at 20 s left and nothing else changes, both windows agree on the results, and a second round starts clean.

Run steps 2 to 5 once more with the client at 150 ms of lag, with the roles swapped so that the client does the hitting too.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Scrap Heap to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Grab, flatten, topple"). In its body link docs/minigames/scrap-heap.md and note that it needs the steal
helper and boost mode from Red Rag Rodeo and the flattened state from Button It. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Scrap Heap grey-box from docs/minigames/scrap-heap.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md.
- Check which shared pieces it needs are built (the Blueprints section lists them). Build any that aren't, as
  their first user's spec or the playbook describes, with their tests, before the game. Boost mode 2 (a game
  action) is first used here: test it from a client.
- Create the game with Tools/new_minigame.py ("ScrapHeap", "SCRAP HEAP", modules ["Score", "Timer"]), add the
  Steal module component to the game mode, and set the Timer to 80.
- Build the yard from engine cubes and cylinders and existing kit pieces at the sizes in the Arena section
  (both fence rings, invisible walls with extension tags, crane base, wrecks, tyres, drums, ramps outside the
  magnet bands, spawn markers), from a rerunnable Tools/scrapheap_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_SH_GS,
  BP_SH_PC, BP_SH_Ball (mesh scaled by size, never actor scale), BP_SH_Magnet, BP_SH_Crane (a turning cube
  arm), and a flat ring with a gap for the target arc. Take hits from reported touches, as Red Rag Rodeo does.
- Use only the shared HUD frame for now: hits left, "BEHIND YOU!" and the status line.
- Fill DA_MG_ScrapHeap and enable it.
Then run the script in the spec's What to check section and tell me it's ready to play. Save as you go. Restart
the editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Scrap Heap (docs/minigames/scrap-heap.md, Networking and What to check sections). Run
Tools/mp_test/scrap_round.py with the host and one client, once without lag and once at 150 ms. Check every
magnet take, squash, slam, hit and last hit from the client side as well as the host.
Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Fill the shared HUD frame for Scrap Heap from the UI section of docs/minigames/scrap-heap.md: bUseHudFrame and
FeedHud on BP_SH_PC, no widget of its own. Draw a magnet glyph with Tools/action_icons.py for the hits-left meter.
Build the target arc, the rear marker, the pops and the numbers. Show me captures from the host and the client,
as giant and as small.
```

**Stage 4: art**

```
Make the Scrap Heap art from the Art section of docs/minigames/scrap-heap.md, following docs/art-kit.md.
Write Tools/blender/assets/junkyard.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets,
collision as listed; the crane and crusher as separate rigid parts with the origins given; the scrap shell for a
0.25 m ball), build it with build_kit.py, import with a new Tools/junkyard_import.py (Nanite off, materials
from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add a
Gallery/Junk group to KitGallery with a shelled ball at each size. Show me captures of each piece in the lit
gallery before placing them.
After I approve, switch Tools/scrapheap_build.py from grey-box to the real pieces, wire the crane and crusher
timelines, set the sky and lighting, and check the intro sweep clears the crane with captures along its path.
```

**Stage 5: sound**

```
Make the Scrap Heap sounds from the Sound section of docs/minigames/scrap-heap.md with a new
Tools/audio/make_junk_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: clank on a take, magnet hums, the slam whine and boom, crunch, clatter, the crane horn and the intense
music at 20 s left, and the ambient loops. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Scrap Heap has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Shared pieces it needs in place (steal helper, speed scale, boost mode 2, flattened state)
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Playable: magnets, squashes, slams, hits, the last hit and the two-player reign pay
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round, once at 150 ms
- [ ] HUD frame filled; target arc, rear marker and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces; crane and crusher animated
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- **Changed from the ideas doc:** the giant's boost is a SLAM (a hop that flattens round its landing). The ideas doc gave giants no tool but rolling, and small balls with a 1300 boost could always outrun a giant near their own speed. If slams dominate, try giants with a normal boost first, then no boost.
- Do players wait for the last hit and leave the first two to others? Paying every hit the same is meant to stop that.
- Is the front judged well from the giant's velocity, or does a giant that stops and turns need a heading from its input? Check by hand.
- The giant's visual is up to 90 cm wider than its capsule (45 cm a side at size 3), so it clips into walls and props. Is that acceptable, or should giants be kept off the props by hidden collars on them?
- Flattening is also in Button It, so don't play the two back to back. Keep it away from other one-against-the-rest games in playlists too.

## Playtest notes

None yet.
