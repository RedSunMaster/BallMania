# Scrap Heap

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#14-scrap-heap); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Grab the magnet and become a scrap giant that flattens everyone, until someone rams it off your back |
| Three words | Grab, grow, flatten |
| Format | One giant per four players against the rest, roles passed by play, score on a timer, nobody goes out |
| Length | 80 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. First user of boost mode 2 (a game action); uses the steal helper, flattened state and telegraph kit; a rigid-parts crane |
| Modules | Score (`Unit` "points"), Timer (`Duration` 80), Steal (`BP_MGModule_Steal`) |
| Folder | `Content/BallMania/Minigames/ScrapHeap` |
| Theme | A junkyard at golden hour: gravel, wrecked cars, tyre stacks, oil drums, a tall crane turning slowly in the middle, a car crusher thumping beyond the fence |

## Rules

1. Balls start round the yard fence (12 `BP_MinigameSpawn` markers). Magnets hang from the crane's jib, one per giant: `GiantCount` = ceil(players / 4), so 1 for 2 to 4, 2 for 5 to 8, 3 for 9 to 12.
2. **The crane:** the jib turns at `JibTurn` (12 degrees a second, a full turn in 30 s). Each magnet hangs from its own hook at a fixed radius (`HookRadii` 600, 1000, 1400, 1750), its bottom `MagnetLow` (70) above the ground. They are visual only, with no collision.
3. **Taking a magnet:** a small ball whose centre comes within `MagnetReach` (110, horizontal) of a hanging magnet takes it. Scrap flies onto the ball and it becomes a **size 1 giant**, immune to back hits for `GiantImmune` (3.0 s).
4. **Giants grow.** After `GrowSeconds` (8 s) at a size, a giant grows one size, up to 3. Losing a size restarts the count.

   | Size | Looks (mesh scale) | Squash reach | Slam radius | Pay per flatten | Speed | Ground friction |
   |---|---|---|---|---|---|---|
   | 1 | 1.6x (80 across) | 75 | 170 | 1 | 1.04x | 3.5 |
   | 2 | 2.2x (110) | 90 | 210 | 2 | 1.0x | 2.5 |
   | 3 | 2.8x (140) | 105 | 250 | 3 | 0.94x | 1.8 |

   Lower friction means wider turns. Only the mesh and the host's reaches grow; the capsule never changes.
5. **Squash:** every 0.05 s the host checks each giant against each small ball. A small ball is flattened if the giant is rolling faster than `SquashMinSpeed` (150) and toward it, and their centres come within the size's squash reach at any point of the tick (swept). The giant is paid its size's pay.
6. **Slam (the giant's boost):** a giant's boost button is a SLAM (boost mode 2).
   - The giant hops (`SlamHop` 450 up, about 0.9 s in the air, keeping half its speed). A telegraph ring the size of its slam radius follows under it.
   - On landing, every small ball within the slam radius (horizontal, at any height: jumping doesn't save you) is flattened and the giant is paid for each.
   - It uses the shared boost cooldown (2.5 s), so the shared meter is honest.
7. **Flattened:** the ball is pressed into a hubcap for `FlatSeconds` (2.0 s) with no input, then pops up immune to squashes and slams for `FlatImmune` (3.0 s, longer than the 2.5 s boost cooldown). It loses no points.
8. **Back hits (the small balls' way back):** a small ball inside its boost window that comes within the giant's squash reach (swept) from **behind** hits its back. Behind means within `BackArc` (140 degrees) of straight back from the giant's heading (its horizontal velocity when faster than 100, otherwise its last heading). The steal helper decides it.
   - At size 2 or 3: the giant drops a size, the thief is paid `BackHitPay` (2), and `ScrapDrop` (3) bolts fly off.
   - At size 1: the thief takes the magnet and becomes a size 1 giant; the old giant is small again. The thief is paid `StealPay` (3), and 3 bolts fly off.
   - Either way the thief is launched clear (`ClearOut` 700, `ClearUp` 350) and the giant is immune to back hits for `GiantImmune` (3.0 s).
   - A hit from the front or side is a normal bump, and the giant may squash you.
9. **Bolts:** each is worth 1. They fly outward on arcs that land 300 to 700 from the giant and last `BoltLife` (10 s). Any small ball within 80 collects one; giants can't. A bolt that would land outside the fence lands at the fence instead.
10. **The last 20 s** (from `ExtraMagnetAtLeft`, 20 s left; the trigger reads the clock's time left):
    - With 4 or more players (`ExtraMagnetFrom`), the crane sounds its horn and lowers one more magnet onto the next free hook over 2 s.
    - With 2 or 3 players, giants grow every `FinalGrowSeconds` (4 s) instead.
11. **Nobody leaves the yard.** Invisible Pawn-only walls, 800 high, at the fence. There is no fall zone.
12. **A giant who leaves** returns their magnet to its hook.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep follows the turning jib down to the magnets, then the yard |
| 0 to 4 s | A scramble for the magnets as they swing past |
| 4 to 20 s | Size 1 giants hunt; the first squash and the first slam teach the rule; the first size 2 at about 12 s |
| 20 to 60 s | Giants grow and are knocked down; magnets change hands; bolts scatter |
| 58 s | The crane horn: the warning |
| 60 s (20 s left) | Shout "ANOTHER MAGNET!"; the extra magnet lowers; the music turns intense |
| 80 s | Results by score |

## Tuning

All on `BP_MG_ScrapHeap_GM`, category `Tune`. Change the defaults, not the graph. Per-size values are arrays of three. Steal numbers are on the Steal module's component.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `GiantCount` rule | ceil(players / 4) | | |
| `GrowSeconds` | 8 s | Keep giants small and fragile | Reach size 3 sooner |
| `GiantScale` | 1.6, 2.2, 2.8 | Bigger targets for back hits | |
| `SquashReach` | 75, 90, 105 | Giants flatten more | Giants must aim |
| `SlamRadius` | 170, 210, 250 | Slams dominate | Slams are a finisher only |
| `SlamHop` | 450 | Longer warning in the air | Quicker slam |
| `SquashPay` | 1, 2, 3 | Reward growing | |
| `GiantSpeedScale` | 1.04, 1.0, 0.94 | Faster giants | Slower giants |
| `GiantFriction` | 3.5, 2.5, 1.8 | Tighter turns | Wider turns: backs are easier to reach |
| `SquashMinSpeed` | 150 | Parked giants harmless | |
| `FlatSeconds` | 2.0 s | Harsher penalty | Keep at or under 2.5 |
| `FlatImmune` | 3.0 s | Fewer chain flattens | Keep above `BoostCooldown` |
| `BackArc` | 140 degrees | Easier back hits | Harder back hits |
| `BackHitPay`, `StealPay` | 2, 3 | Reward the small balls | |
| `ScrapDrop`, `BoltLife` | 3, 10 s | More comeback | Less chasing |
| `GiantImmune` | 3.0 s | Giants last longer | Keep above `BoostCooldown` |
| `MagnetReach` | 110 | Easier to grab a swinging magnet | |
| `JibTurn` | 12 deg/s | Magnets harder to catch | Easier |
| `ExtraMagnetFrom`, `ExtraMagnetAtLeft`, `FinalGrowSeconds` | 4 players, 20 s, 4 s | | |

## Player counts

Read from `PlayersAtStart` (the head-count scaling piece). There are no AI balls.

| Players | Giants | Last 20 s | Yard | Notes |
|---|---|---|---|---|
| 2 | 1 | Grows every 4 s | Small (radius 1400) | A duel: one squashes, one goes for the back; the magnet swaps on a size 1 back hit |
| 3 to 4 | 1 | 2 giants at 4; faster growth at 3 | Small | Two or three small balls work round one giant |
| 5 to 8 | 2 | 3 | Large (radius 1900, `BP_ArenaExtension`, `MinPlayers` 5) | |
| 9 to 12 | 3 | 4 | Large | At 9 with 4 giants, 5 small balls in the last 20 s: watch the flattened time |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building; if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_SH_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 620 | Giants at 1.04x to 0.94x are near the small balls' speed; the boost is the small balls' edge |
| `JumpZ` | 600 | A hop of about 180 for small balls (hop a drum, a tyre stack, a squash) |
| `bCanJump` | on; the controller turns it off while its ball is a giant (from the replicated size, as Pins vs Balls' `RoleTick` does) | Giants can't jump |
| `bCanBoost` | on, "BOOST" | Small balls' back hits; giants' slam through boost mode 2 |
| `BoostPower` | 3.0 | About 1300 for small balls |
| `BoostCooldown` | 2.5 | `FlatImmune` and `GiantImmune` must stay above it |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

**Every role and state against every button:**

| State | Move | Jump | Boost | Takes a magnet | Can be flattened | Can lose a size |
|---|---|---|---|---|---|---|
| Frozen (before the round) | No | No | No (shared rule) | No | No | n/a |
| Small | Yes, 620 | Yes | Yes: a back hit from behind inside the boost window | Yes | Yes | n/a |
| Small, flattened | **No input** | No | **Refused** (boost mode 1) | No | No | n/a |
| Small, immune after flattening | Yes | Yes | Yes | Yes | No, for 3.0 s | n/a |
| Giant | Yes, by size (`SpeedScale`) | **No** (`bCanJump` off) | **SLAM** (boost mode 2, label "SLAM") | No (one each) | No | Yes, by a back hit |
| Giant, immune | Yes | No | SLAM | No | No | No, for 3.0 s |
| Giant, in a slam hop | Air control only | No | No (cooldown) | No | No | Yes |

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
- **Colour language:** gravel is the pale safe floor; magnets glow electric blue (the prize); the back arc behind every giant glows yellow (the target); bolts glow gold (score); the crusher's warm-edged plates are scenery outside the fence.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_ScrapHeap_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer, plus a `BP_MGModule_Steal` component) | Tune variables; `FloorZ`; `MagnetTick` (0.05 s: takes), `SquashTick` (0.05 s), `GrowTick` (0.25 s), `MakeGiant(Ball, Magnet)`, `MakeSmall(Ball)`, `SetSize(Ball, Size)`, `BoostAction` (the slam), `SlamLand(Ball)`, `SpawnBolts(Location, Count)`, `BoltTick` (0.1 s), `LowerExtraMagnet`, `ResetArena`. Implements `BPI_StealRules`. Game-state class `BP_SH_GS`, controller `BP_SH_PC`, pawn `BP_SH_Ball` |
| `BP_SH_GS` | `BP_Minigame_GS` | Replicated: `Magnets` (array of `BP_SH_Magnet`), `JibStart` (server time) |
| `BP_SH_PC` | `BP_Minigame_PC` | Movement defaults; turns `bCanJump` off while its ball is a giant; longer camera boom by size (x1 + 0.25 x size); `HowCardTitle` / `HowCardText` by role; creates `WBP_SH_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_SH_Ball` | `BP_Character` | Replicated `GiantSize` (0 small, 1 to 3; RepNotify), `MagnetIndex`, `SizeSince`, `bSlamming`. Applied on every machine each tick from `GiantSize`: the ball mesh and `ScrapShell` scaled by `GiantScale` and raised 25 x (scale - 1) so they sit on the floor; ground friction and acceleration from the size. `BackArc` mesh behind giants, turned to the heading worked out locally from the replicated velocity. Never actor scale (it doesn't replicate, and it would grow the capsule) |
| `BP_SH_Magnet` | Actor, replicated, no collision | `Hook` (index), `Holder` (pawn), `LowerStart`. Every machine places it under its hook from `JibStart` and the server clock; hidden while held; the cable mesh stretches from the jib to it |
| `BP_SH_Crane` | Actor, placed | Tower, jib, counter-jib, cab and hooks as components; the jib's yaw from `JibStart` and the server clock on every machine |
| `BP_SH_Bolt` | Actor, replicated | `Value`, `StartPos`, `EndPos`, `StartTime` (expose on spawn). Every machine moves it along the arc from the server clock; the host collects. The Lightning Rod spark pattern |
| `BP_SH_Crusher` | Actor, placed, scenery | Plate moved by a timeline every 12 s from the server clock; no collision |
| `WBP_SH_HUD` | UserWidget | See UI |
| `DA_MG_ScrapHeap` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Slam, step by step** (host):

1. `BoostAction(Controller)` arrives from the shared boost path (mode 2, cooldown already checked).
2. If the giant is on the ground, `LaunchCharacter` up `SlamHop` with half its horizontal speed; set `bSlamming`; spawn a `BP_Telegraph` ring of the size's slam radius attached under the giant.
3. When the giant's movement mode returns to walking with `bSlamming` set, flatten every small, unflattened, non-immune ball within the slam radius; pay; clear `bSlamming`; shake the cameras within 1500.

**Roles.** `MakeGiant` and `MakeSmall` set together: `GiantSize`, `MagnetIndex`, `SetSpeedScale` by size, `SetBoostMode(2, "SLAM")` or `SetBoostMode(0)`, the steal helper's target list, and `ForceNetUpdate` on the ball.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log** (Lightning Rod). Events: `score`, `lead`, `magnet` (taken from a hook), `grow` (value = new size), `squash` (value = size), `slam` (value = balls flattened), `back` (a size knocked off), `steal` (the magnet taken), `bolt`, `flat` (value = seconds; also logged as `out` and `back` for the setback measure).
- **Per-player pop** (Lightning Rod).
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets `GiantCount`, the yard and the extra magnet.
- **Telegraph kit** (High and Dry): the slam ring.
- **Per-ball speed scale and boost mode** (Red Rag Rodeo). This is the first game to use mode 2 (a game action).
- **Steal helper** (Red Rag Rodeo): targets are the giants; `StealRange(Victim)` returns the giant's squash reach; `CanSteal` refuses thieves that are giants, flattened or not behind; `OnSteal` knocks a size off or passes the magnet, and sets the giant's `StealImmuneUntil` for `GiantImmune`.
- **Flattened state with immunity** (Button It): `Flatten(Seconds)` on `BP_Character`. Scrap Heap needs from it: a replicated flattened-until time, no input and boost refused while flat (on the owner and the host), the squash look on every machine, and an immunity time after it that this game sets to 3.0 s. If the piece is built with a fixed immunity, add the immunity as a second parameter.

If any of these aren't built yet, build them as their first user's spec describes ([red-rag-rodeo.md](red-rag-rodeo.md#shared-piece-per-ball-speed-scale-and-boost-mode) for the speed scale, boost mode and steal helper; the playbook for the rest) before this game.

## Networking

- The host decides magnet takes, growth, squashes, slams, back hits, steals, bolts and pay. Nothing is judged on a client.
- Squashes and back hits are swept distance checks on the host, never hit events; the back is judged from the host's copy of the giant's velocity. Slams flatten by horizontal distance at any height, so no client's height is judged.
- `GiantSize` replicates; every machine scales the meshes from it. Speed, friction and acceleration by size are applied on the host and the owning machine from the replicated size, never from the velocity, so they agree. `SetSpeedScale` sets `TrustUntil` for the change.
- The slam hop is `LaunchCharacter` on the host (boost mode 2 doesn't launch locally), so `TrustUntil` covers it. On a client at 150 ms the hop starts a round trip late; note how it feels.
- The crane, magnets and bolts move from the server clock on every machine; the magnets' holders and the bolts' arcs replicate.
- Flattening uses the shared flattened state, whose input lock runs on the owner and the host.
- Count corrections at 150 ms during a squash, a slam landing, a back hit and a size change.

## UI

**Definition:**

- `DisplayName` SCRAP HEAP.
- `Tagline` "Grab, grow, flatten".
- `HowToPlay` "Grab the magnet, squash!" (24 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` rust orange (0.85, 0.42, 0.12).
- `Icon`: a magnet on a cable over a ball covered in scrap.

**How-to card:** the shared card, with jump and boost rows. Per player, set on `BP_SH_PC` when the ball's role changes:

| Role | `HowCardTitle` | `HowCardText` |
|---|---|---|
| Small | GO FOR THE BACK | Boost into a giant's back to beat it. |
| Giant | YOU'RE A GIANT! | Roll over balls. Guard your back. |

`bHowCardShow` turns on for 2.5 s the first time a player becomes a giant in a round, then off. The ready check and intro show the small card.

**HUD (`WBP_SH_HUD`, over the shared HUD):**

- **Giant panel** (while you are a giant), bottom left: three size pips (`WBP_Badge`, a bolt glyph, lit up to your size) and a growth bar (`WBP_Pill` bar, rust fill) to the next size. "BACK HIT! SIZE DOWN" flashes on it when you lose one.
- **Back warning** (giant): a red edge arrow toward any small ball behind you within 600 with its boost ready. **The most important element for a giant**: a back hit must never come from nowhere.
- **Slam meter:** the shared boost meter, labelled "SLAM" while you are a giant (boost mode 2); "BOOST" when small; locked while flattened (boost mode 1).
- **Magnet chips**, top centre under the clock: one per magnet, showing "ON THE CRANE" or the giant's colour badge and size.
- **Flattened** (small): "FLATTENED!" and a white `WBP_Pill` bar emptying over `FlatSeconds`.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **The giant** is its own customised ball, scaled, wrapped in the scrap shell: unmistakable by size and shape.
- **Back arc** (`SM_Junk_BackArc`, every machine): a glowing yellow 140-degree arc on the ground behind each giant, with three chevrons pointing at the giant's back. Shape plus colour, so it reads for colour-blind players.
- **Slam ring:** the telegraph kit's shrinking ring under a hopping giant, in red.
- **Flattened ball:** squashed flat on a hubcap (`SM_Junk_Hubcap`). **Immune shimmer** after it, white at 6 Hz.
- **Numbers:** a white "+3" over a giant for each flatten, "+2" over a back hitter, "+1" over a bolt collector.

**Per-player pops:**

- Taking a magnet: "YOU'RE A GIANT!" (rust).
- Growing: "SIZE 2!" (rust).
- Giant on a flatten: "SQUASH! +2" (gold); on a slam with several: "SLAM x3! +6" (gold).
- Flattened: "FLATTENED!" (red).
- Back hitter: "BACK HIT! +2" (gold); taking the magnet: "STOLE THE MAGNET! +3" (gold).
- Giant hit: "SIZE DOWN!" (red); losing the magnet: "MAGNET LOST!" (red).

**Shouts** (global only): "ANOTHER MAGNET!" at 20 s left (4 or more players), "GROWING FAST!" at 20 s left (2 or 3 players).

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
| `SM_Junk_CraneJib` | Lattice jib 18 m long from the pivot, 4 m counter-jib with a weight, hooks under it at 6, 10, 14 and 17.5 m. Origin at the pivot | `Crane`, `Iron`, `Concrete` | None |
| `SM_Junk_CraneCab` | Operator's cab under the pivot, 2 m box with windows. Origin at the pivot | `Crane`, `Glass` | None |
| `SM_Junk_Cable` | Steel cable, 1 m unit along -Z, 4 cm thick. Origin at the top; scale Z to length | `Iron` | None |
| `SM_Junk_Magnet` | Round lifting magnet 1.2 m across, 0.45 m thick, a glowing face underneath, hazard band, chain shackle on top. Origin at the shackle | `Body` (`MI_Kit_Iron`), `Stripe` (`MI_Kit_JunkHazard`), `Glow` (`MI_Kit_JunkMagnet`) | None |
| `SM_Junk_ScrapShell` | Junk wrapped round a 0.25 m radius ball (springs, a hubcap, cans, bolts, a pipe), outer edge at 0.3 m, gaps so the ball's colour shows. Origin at the ball centre, facing +X (scaled with the ball) | `Rust`, `Sheet`, `Bolt` (`MI_Kit_Brass`) | None |
| `SM_Junk_Hubcap` | Hubcap 0.7 m across, 0.08 m thick. Origin at the centre of the bottom | `Sheet`, `Bolt` | None |
| `SM_Junk_BackArc` | Flat 140-degree arc, inner radius 1.0 m, outer 1.3 m (scaled by size), three chevrons pointing in, one-sided (`Mesh.one_sided`), 2 cm up. Origin at the arc's centre, opening along -X (behind) | `Arc` (`MI_Kit_JunkArc`) | None |
| `SM_Junk_Bolt` | Hex bolt and nut pickup, 0.3 m long. Origin at the centre | `Glow` (`MI_Kit_JunkBolt`) | None |
| `SM_Junk_CrusherBase`, `SM_Junk_CrusherPlate`, `SM_Junk_CarCube` | Crusher frame 6 x 4 x 3 m, a plate 5.6 x 3.6 x 0.6 m, a crushed car cube 1.5 m. Origins at the foot centre (plate at its centre) | `Crane`, `Iron`, `Rust`, `Paint` | None (outside the fence) |
| `SM_Junk_Stack` | A stack of three wrecks, 4.5 m high, scenery beyond the fence. Origin at the foot centre | As `SM_Junk_Wreck` | None |

**Animated props:** rigid parts only.

- `BP_SH_Crane`: the jib (with counter-jib, cab and hooks as one rotating component) turns at `JibTurn` from the server clock. The magnets and cables are separate actors placed under the hooks.
- The extra magnet lowers on its cable from 6 m to hanging height over 2 s with a small swing (timeline).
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
| `MI_Kit_JunkBolt` | Gold (1.0, 0.75, 0.2) | Emissive strength 1.5 |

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
| `S_SH_GrowTick` | New | A ratchet click-click 1 s before a giant grows, heard near it. **A warning; it must be heard** |
| `S_SH_Grow` | New | A growth: a heavy clunk |
| `S_SH_SlamRise` | New | A slam hop: a rising whine while the giant is in the air. **A warning; it must be heard** |
| `S_SH_Slam` | New | The slam landing: a deep metal boom |
| `S_SH_Crunch` | New | A squash: a tin-can crunch |
| `S_SH_Clatter` | New | A back hit: scrap clattering off, bolts flying |
| `S_SH_Bolt` | New | Bolt pickup: a short metallic ting |
| `S_SH_Horn` | New | The crane horn 2 s before the extra magnet. **A warning; it must be heard** |
| `S_SH_Crane`, `S_SH_Crusher` | New, loops | Ambient: the crane motor, the crusher's thump every 12 s |
| `S_Music_Junk`, `S_Music_JunkIntense` | New, 38 s loops | Music; intense from 20 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_junk_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Being a giant feels powerful but never safe: the magnet changes hands several times a round.
2. The back hit is learnable: small balls circle behind giants on purpose, and it works.
3. Being flattened is a short, funny setback, not a lockout.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand as giant and as small; repeat one round at 8 with test players):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Magnet changes per round (4 players) | 3 to 8 | Under 2: giants too safe; widen `BackArc` or lower `GiantFriction`. Over 12: too fragile |
| Longest single reign | Under 40 s | Over 50 s |
| Average giant size over the round | 1.6 to 2.4 | Under 1.3: lower `GrowSeconds`. At 3 most of the round: raise it |
| Flattens per giant per minute | 4 to 10 | Under 3: raise `SquashReach` or `SlamRadius`. Over 15 |
| Flattened seconds per small ball per minute | Under 12 | Over 15: lower `FlatSeconds` or `SlamRadius` |
| Giants' share of all points | 40 to 65% | Over 75%: giants win everything. Under 30%: nobody wants the magnet |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: last on 0 (it is flattened and never scores).
- WANDER: below anyone trying.
- A small ball that only boosts every cooldown must not win.
- A giant that only slams on the spot must lose to one that hunts.
- A small ball parked on a scrap-pile top must not win: check a giant can roll up and squash it, and that a slam reaches the top.
- A giant parked in a corner must lose its magnet: small balls can reach its back along the fence.

**Kill criteria:** after two rounds of tuning (`GrowSeconds` 6 to 12, `BackArc` 120 to 180, `SlamRadius` 70% to 130%), either giants still keep the magnet over 50 s on average or lose it within 6 s, or small balls can't say in a screenshot which side of a giant is its back. Then rework (giants shrink on a clock as well, or the back hit becomes any boosted hit) or drop the game.

**Script scenario:** `Tools/mp_test/scrap_round.py`, with 3 windows.

1. Drive client A under a magnet: it becomes a size 1 giant on every machine (`GiantSize` 1, mesh scale 1.6 on all three, capsule unchanged).
2. Wait 8 s: size 2 everywhere.
3. Drive client A over the host's ball: the host is flattened on every machine, can't move or boost (press both from the host), and A is paid 2.
4. Press boost on A (a client): `BoostAction` fires on the host, A hops, and on landing the slam flattens client B if it is within the radius; the shared meter on A reads "SLAM".
5. Steer client B behind A and boost: A drops to size 1 on every machine, bolts are the same in number and place on all three, B is paid 2. Repeat at size 1: the magnet moves to B.
6. Steer B into A's front with a boost: no back hit.
7. Repeat 3 to 5 at 150 ms of lag and count `Server: Error for` lines during the squash, the slam and the size change (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Scrap Heap to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Grab, grow, flatten"). In its body link docs/minigames/scrap-heap.md and note that it needs the steal
helper and boost mode from Red Rag Rodeo, the flattened state from Button It and the telegraph kit from High and
Dry. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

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
  arm), BP_SH_Bolt, and a flat cone for the back arc.
- Use only the shared HUD plus plain text for the giant's size and the back warning for now.
- Fill DA_MG_ScrapHeap and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, five rounds with 3 windows and one with 8
test players, and report the fun_report numbers against the spec's Fun test table. Save as you go. Restart the
editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Scrap Heap (docs/minigames/scrap-heap.md, Networking and Fun test sections). Write
Tools/mp_test/scrap_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every magnet take, growth, squash, slam, back hit and bolt from the client side as well as the host.
Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Scrap Heap HUD from the UI section of docs/minigames/scrap-heap.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the giant panel,
the back warning, the magnet chips and the flattened bar, shown over grey-box screenshots from a giant's and a
small ball's view at 8 balls, and stop for me to pick.
After I pick: build WBP_SH_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw a
bolt glyph and a magnet glyph with Tools/action_icons.py, and build the back arc, pops and numbers. Check it by
screenshot on host and client, as giant and as small.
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
them: clank on a take, magnet hums, the grow tick and grow, the slam whine and boom, crunch, clatter, bolt
pickups, the crane horn before the extra magnet, the ambient loops and the intense music from 20 s left. Tell
me which ones I need to listen to.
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
- [ ] Shared pieces it needs built and tested (steal helper, speed scale, boost mode 2, flattened state, telegraph kit)
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from squashes, slams or size changes
- [ ] HUD mock-up picked; HUD, back arc and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces; crane and crusher animated
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- **Changed from the ideas doc:**
  - The giant's boost is a SLAM (a hop that flattens round its landing). The ideas doc gave giants no tool but rolling, and small balls with a 1300 boost could always outrun a giant near their own speed. If slams dominate, try giants with a normal boost first, then no boost.
  - Bolts fly off a giant on every back hit. Without them small balls score only by back hits, which may leave some players without a point for long stretches.
  - Flattened balls get 3.0 s of immunity, longer than the boost cooldown, so a giant can't slam the same ball twice in a row.
  - The extra magnet in the last 20 s needs 4 or more players. With 2 or 3, a second giant would leave one or no small ball; those games speed up growth instead.
- Is the back judged well from the giant's velocity, or does a giant that stops and turns need a heading from its input? Check by hand.
- The giant's visual is up to 70 cm wider than its capsule, so it clips into walls and props. Is that acceptable, or should giants be kept off the props by hidden collars on them?
- Does the Score module share places on a tie?
- Keep it away from other one-against-the-rest games in playlists.

## Playtest notes

None yet.
