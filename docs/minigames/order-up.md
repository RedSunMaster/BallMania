# Order Up

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#22-order-up); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Roll over a plate to load one splat, fire it the way you are going, and whoever you hit is stuck in the sauce |
| Three words | Load, throw, splat |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. The slate's only ranged attack: host-moved shots drawn from the server clock; uses the boost mode piece (boost replaced by a game action) and the per-ball speed scale |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/OrderUp` |
| Theme | A 1950s roadside diner: checker floor, red booths, a chrome counter with stools, a jukebox, a kitchen hatch with an order bell |

## Rules

1. Balls start spread round the diner (12 `BP_MinigameSpawn` markers).
2. **Plates** sit on the floor at plate spots. Roll over one (within `LoadRadius` 70) to **load** it: a splat stacks on your ball. You carry one at most. A sauced ball can't load.
3. **Throw:** loaded, your boost button throws instead of boosting (boost mode 2, label "THROW"). The splat flies flat and low (centre 35 above the floor) at `ShotSpeed` (1700) for up to `ShotRange` (1800), along your aim:
   - the stick's direction if you are pressing one;
   - else the way you are rolling (over 100);
   - else where the camera faces.

   **Aim assist:** if a rival with a clear line is within `AssistDeg` (12 degrees) of that aim and in range, the throw turns to where they will be when it arrives.
4. **A hit:** a splat that passes within `HitRadius` (45) of a rival's centre, while that rival's bottom is under `ClearZ` (55) above the floor, hits.
   - The thrower scores `HitPay` (2), or `LeaderPay` (3) if the victim was leading (ties count).
   - The victim is **sauced** for `SauceSeconds` (2): top speed x `SauceScale` (0.55), can't load, and further splats pass through them. If they were loaded, their splat is dropped and lost ("DROPPED!").
5. **Dodging:** a timed jump clears a splat (a jump lifts the ball's bottom over 55 in under 0.1 s and keeps it there for about 1.3 s). Booths, the counter and the jukebox block splats; tables and stools don't (splats fly under the table tops and between stools).
6. **Plates come back:** live plates = ceil(players / 2) + 1. A loaded plate respawns after `PlateRespawn` (3 s) at a random free spot (no ball within 300).
7. **The burger:** at 20, 40 and 60 s a towering burger appears on one of three burger spots, with the order bell and a ground telegraph `BurgerWarn` (2 s) before.
   - Rolling over it loads the burger. A burger carrier rolls at `BurgerScale` (0.85) speed.
   - Its throw is a **lob**: it lands `BurgerRange` (1100) along the aim (or on the assisted target) after 1.0 s, with a telegraph ring at the landing spot for that second.
   - Every rival within `SplashRadius` (350) when it lands is sauced (no jump dodges a lob) and the thrower scores `HitPay` for each.
8. **Last orders:** from 65 s plates respawn after 1 s.
9. **Nobody goes out.** The diner is walled; there is no fall zone.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the diner roof (cut away) into the room; the order bell rings once |
| 0 to 5 s | The rush to the plates. The first throws teach the rule; most miss |
| 5 to 20 s | Throws and dodges; balls duck behind booths |
| 18 s | Bell and telegraph; "BURGER UP!" at 20 s |
| 20 to 60 s | Burgers at 40 and 60 s; the leader is the favourite target (3 points) |
| 60 s | The last burger; the music switches to its intense version |
| 65 s | Shout "LAST ORDERS!": plates come back after 1 s |
| 75 s | Results by score |

## Tuning

All on `BP_MG_OrderUp_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `ShotSpeed` | 1700 | Fewer dodges | More dodges |
| `ShotRange` | 1800 | Long-range sniping | Force closer play |
| `HitRadius` | 45 | Forgive aim | Reward aim |
| `ClearZ` | 55 | Make dodging harder | Easier |
| `AssistDeg`, `AssistRange` | 12, 1800 | Help new players | Reward aim |
| `HitPay`, `LeaderPay` | 2, 3 | Pull everyone onto the leader | Make targets equal |
| `SauceSeconds`, `SauceScale` | 2 s, 0.55 | Punish being hit | Soften it |
| `PlatesExtra` | 1 (live plates = ceil(players / 2) + this) | More throws | More fights over plates |
| `PlateRespawn` | 3 s | | More plates in play |
| `BurgerTimes` | 20, 40, 60 | | |
| `BurgerWarn`, `BurgerRange`, `SplashRadius` | 2 s, 1100, 350 | Bigger splashes | Smaller |
| `BurgerScale` | 0.85 | | Make carrying the burger riskier |
| `DodgeGrace` | 0.12 s | Favour the dodger more | Favour the thrower |
| `LastOrdersAt` | 65 s | | |

## Player counts

| Players | Live plates | Burger spots | Notes |
|---|---|---|---|
| 2 | 2 | 1 (the centre) | A duel of throws and dodges. Leader pay still applies. No AI |
| 3 to 4 | 3 | 3 | Leader is the obvious target |
| 5 to 8 | 4 to 5 | 3 | Crossfire; booths matter |
| 9 to 12 | 6 to 7 | 3 | The large room (`BP_ArenaExtension`, `MinPlayers` 9) opens the back dining room |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_OU_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Fast enough to reach plates and cover |
| `JumpZ` | 0 (keep 700) | The dodge; shots are tuned to it |
| `bCanBoost` | on, "BOOST" | Unloaded, a normal boost; loaded, boost mode 2 shows "THROW" |
| `BoostPower` | 3.0 | Default |
| `BoostCooldown` | 2.5 | Shared by boosts and throws |
| `bBoostSteer` | on | |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BP_OU_PC` also binds `IA_Boost` itself, for the thrower's local splat only (see Networking); the base handler still runs the shared boost path (Blueprint input bindings in a parent and a child both run).

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm. The floor is at `FloorZ` 2000. `ArenaCentre` is the middle of the floor. `ViewScale` 1.3.

```
          top view (not to scale), +X right, +Y up
   +---------------------------------------------------+
   | hatch  [========= counter =========]   [jukebox?] |   counter along the north wall, stools in front
   |          o  o  o  o  o  o  o  o                   |
   |   [T]        [T]     (B) burger     [T]      [T]  |   [T] tables, balls and splats pass under
   |  (B)              [ jukebox ]              (B)    |   (B) burger spots
   |   ____     ____     ____     ____                 |
   |  |bth |   |bth |   |bth |   |bth |                 |   booths block splats
   +---------------------------------------------------+
```

- **Room:** 4000 (X) by 2800 (Y), walls 400 high (visible) with invisible Pawn-only walls 800 high just inside. Large room: the east wall opens into a back room 1600 x 2800 (`Extension`), with two more booths and a third burger spot.
- **Counter:** along the north wall from x -1600 to 1200, 100 deep, 110 high, solid (blocks balls and splats). Stools in front every 200: radius 35, seat 60 high, on a thin pole. Balls roll between them (130 gaps); splats pass between them too.
- **Booths:** four along the south wall at x -1500, -500, 500 and 1500, each 360 wide and 240 deep: two seats 50 high (a ball can hop onto them) and back walls 120 high that block splats. A ball sitting in one is covered from most angles but not from the open side.
- **Jukebox:** at (0, 300), 150 x 100, 200 high, solid: the middle's only cover.
- **Tables:** four, at (-1200, 350), (-400, -200), (400, -200), (1200, 350): tops 160 square at 90 high on a pedestal 30 across. The top has collision only above 80, so balls (50 across) and splats (centre 35) pass under.
- **Plate spots:** 12, spread so none is within 400 of another or of a burger spot, at least 2 behind cover.
- **Burger spots:** the centre (0, -500) and two at (-1500, 500) and (1500, 500). In 2-player games only the centre.
- **Spawn markers:** 12 round the room's edge, 92 above the floor, at least 300 from any plate spot.
- **Roof:** removed for the camera. Ceiling fans and lights hang from beams above the cameras' usual height; check the intro sweep and the follow camera don't clip them.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_OrderUp_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `PlateTick` (0.1 s: loading, respawns), `BoostAction(Controller)` (the throw), `ShotTick` (0.02 s: hits, walls, dodge grace), `SauceBall`, `BurgerTick`, `Splash`; game-state class `BP_OU_GS`, controller `BP_OU_PC`, pawn `BP_OU_Ball` |
| `BP_OU_GS` | `BP_Minigame_GS` | Replicated: `LeaderIds` (player states on the top score), `NextBurgerAt`, `bLastOrders`. `bHideCount` on |
| `BP_OU_PC` | `BP_Minigame_PC` | Movement defaults; `AimTick` (local: the aim, the assist, the aim line); `ServerAim(Dir)` (Run on Server, unreliable, sent at 10 Hz while loaded); its own `IA_Boost` binding for the local splat; creates `WBP_OU_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_OU_Ball` | `BP_Character` | Replicated `Load` (0 none, 1 splat, 2 burger), `SauceUntil`. Shows the stack or burger on top and the sauce drips from them on every machine |
| `BP_OU_Plate` | Actor, replicated, spawned by the host | `Kind` (expose on spawn: 0 plate, 1 burger). Bobs and spins locally. Destroyed by the host when loaded |
| `BP_OU_Shot` | Actor, replicated, spawned by the host | Expose on spawn: `Thrower`, `Kind`, `StartPos`, `Dir`, `StartAt`. Replicated `EndAt`, `EndPos`, `EndKind` (0 wall, 1 hit, 2 range, 3 splash). Every machine draws it from the clock; it plays its end where `EndPos` says. Hidden on the thrower's own machine |
| `BP_OU_LocalShot` | Actor, not replicated | The thrower's own splat, spawned at once on the thrower's machine. Flies the same way from the local ball and press time; ends where a local trace meets a wall, or when the host's `BP_OU_Shot` ends |
| `WBP_OU_HUD` | UserWidget | See UI |
| `DA_MG_OrderUp` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Per-ball speed scale and boost mode** (built by Red Rag Rodeo; see [red-rag-rodeo.md](red-rag-rodeo.md)). Loading calls `SetBoostMode(2, "THROW")`; a throw or a drop calls `SetBoostMode(0)`. Sauce calls `SetSpeedScale(SauceScale)` and later `SetSpeedScale(1)`; the burger carrier gets `BurgerScale`. The throw itself is the game mode's `BoostAction(Controller)`.
- **Telegraph kit** (built by High and Dry): the burger's arrival (Shape 0 disc, horn, countdown) and each lob's landing (Shape 3 ring only, red).
- **Fun log.** Events: `score`, `lead`, `load`, `throw`, `hit` (value = the victim's index), `dodge`, `wall`, `burger`, `splash` (value = balls sauced), `idle`.
- **Per-player pop**, for "+2", "+3 LEADER!", "SAUCED!" and "DROPPED!".
- **Stick input** (`StickInput` on `BP_PlayerController_Base`, added by Meltdown's pull piece). The aim reads it if it exists; if Meltdown isn't built yet, add it here as that spec describes.

## Networking

- **The host decides every hit,** by distance on a timer, never by hit events. Splats have no collision with balls and never push anyone: a hit is a rule event (sauce and points), and the slowdown goes through `SetSpeedScale`, which sets `TrustUntil`.
- **Shots are data.** `BP_OU_Shot` replicates its start, direction and start time once; every machine moves it from `GetServerWorldTimeSeconds`. Nothing replicates movement. A wall stop is computed by the host (a trace along the path each `ShotTick`) and sent as `EndAt` and `EndPos`; clients trace too, so their splat stops at the same wall without waiting.
- **The hit test** (host, every 0.02 s): for each live shot and each ball, the closest distance between the ball's centre and the stretch of path the shot covered since the last tick. Under `HitRadius`, with the ball's bottom under `ClearZ`, it is a candidate.
- **Dodge grace:** a victim's jump reaches the host about half a round trip after the victim pressed it. So a candidate hit waits `DodgeGrace` (0.12 s): if the victim's bottom (on the host) rises over `ClearZ` in that time, it is a dodge (`dodge` in the fun log). This leans toward the dodger by about one-way lag at 150 ms of round trip, as the playbook allows.
- **Aim** is the owner's. `BP_OU_PC` works out the aim and the assist on the owning machine, from what that player sees, and sends it with `ServerAim` (unreliable, 10 a second while loaded, and once more as the throw is pressed). `BoostAction` throws along the last `AimDir` it has (checked as a flat unit vector; anything else falls back to the ball's velocity).
- **The thrower sees their own splat at once.** `BP_OU_PC`'s own `IA_Boost` binding spawns `BP_OU_LocalShot` the moment the button is pressed while loaded and the cooldown is ready. The host's `BP_OU_Shot` is hidden on that machine. The local one plays the host's ending (hit, splash) when it arrives. A throw the host refuses (cooldown, already thrown) shows a puff where the local splat is.
- **Hits land a ping late** for everyone but the host. That is accepted for a party game; the dodge grace and the sauced player's immunity keep it from feeling unfair. Say so in the stage 2 notes if it doesn't.
- **Lobs:** the burger's landing spot is fixed at the throw and shown by a telegraph for 1 s, so it is the same on every machine; who is in it is the host's check at landing.
- **Plates and burgers** are host-spawned replicated actors; loading is the host's distance check on `PlateTick`.
- **Corrections test:** at 150 ms, a client loaded and thrown at repeatedly, sauced and unsauced (speed scale changes) while turning: 0 `Server: Error for` lines.

## UI

**Definition:**

- `DisplayName` ORDER UP.
- `Tagline` "Load, throw, splat".
- `HowToPlay` "Grab a plate, splat a rival!" (28 characters).
- `ControlHints`: move, jump, boost (with "THROW when loaded" in the card's rule line).
- `AccentColour` diner red (0.85, 0.12, 0.15).
- `Icon`: a plate with a red splat flying off it.

**How-to card:** the shared card, with jump and boost rows. The rule line reads "Loaded? {boost} throws".

**HUD (`WBP_OU_HUD`, over the shared HUD):**

- **Load chip**, beside the boost meter: empty plate outline when unloaded; a red splat glyph ("LOADED") or a burger glyph ("BURGER!") on a `WBP_Pill` when loaded, with "{boost} THROW" in a `WBP_PromptLine` under it.
  - Glyphs `T_UI_SplatGlyph` and `T_UI_BurgerGlyph`: white glyphs drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Sauced bar:** while sauced, a `WBP_Pill` bar (red fill) draining over `SauceSeconds` with "SAUCED!" on it.
- **Burger clock:** 3 s before each burger, a small chip under the timer "BURGER IN 3" with a bell glyph, then "BURGER UP!".
- **Scoreboard:** the shared `WBP_ScoreHUD`. The leader's row shows a small crown badge (`WBP_Badge`, crown glyph `T_UI_CrownGlyph`) because hitting them pays 3.

**In the world:**

- **Aim line** (your machine only, while loaded): a dotted line on the floor 1800 long in your aim direction, white; it snaps and turns red when the assist has a target, and a red ring sits under that target. Shape plus colour: dotted white, solid red.
- **Leader marker** (every machine): a small gold crown floating 90 over each leading ball.
- **Loaded balls** carry a visible plate with a red splat (or a tall burger) on top: everyone can see who is armed.
- **Sauced balls** drip red and leave red spots behind for the 2 s.
- **Your ball:** the follow camera keeps it central, but with 12 balls add the playbook's white ring under it.
- **Numbers:** a white "+2" (gold "+3") rises over the thrower on a hit.

**Per-player pops:**

- Thrower: "+2" (white), "+3 LEADER!" (gold), "BURGER x3 +6" (gold) on a splash.
- Victim: "SAUCED!" (red), "DROPPED!" (Slate) if they lost a load.
- Dodger: "DODGED!" (white).

**Shouts** (global moments only): "BURGER UP!" at each burger, "LAST ORDERS!" at 65 s.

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
| `SM_Diner_Plate` | Plate 0.6 m across with a red splat heaped on it. Origin at the centre of the base | `Plate` (`MI_Kit_China`), `Splat` (`MI_Kit_DinerKetchup`) | None (the host checks distance) |
| `SM_Diner_Burger` | Towering burger 1.2 m tall, 0.8 m across: bun, patty, cheese, lettuce, tomato, bun, a cocktail stick. Origin at the base | `Bun` (`MI_Kit_DinerBun`), `Patty` (`MI_Kit_Chocolate`), `Cheese` (`MI_Kit_Gold`), `Lettuce` (`MI_Kit_Mint`), `Tomato` (`MI_Kit_DinerKetchup`) | None |
| `SM_Diner_Splat` | The flying splat: a lumpy blob 0.4 m long, stretched along X. Origin at the centre | `Splat` | None |
| `SM_Diner_SplatMark` | Flat splat shape on the floor or a wall, 1 m across, `Mesh.one_sided`. Origin at the centre | `Splat` | None |
| `SM_Diner_Drip` | Sauce drips that sit on a sauced ball: a cap 0.55 m across with three drips. Origin at the ball's centre | `Splat` | None |
| `SM_Diner_Sign` | Neon "ORDER UP" sign 6 m wide over the hatch. Origin at its back centre | `Neon` (`MI_Kit_DinerNeon`), `Frame` (`MI_Kit_Silver`) | None |
| `SM_Diner_Fan` | Ceiling fan 1.6 m. Origin at the mount | `Chrome` | None |

Reused: `MI_Kit_China`, `MI_Kit_Silver`, `MI_Kit_Glass`, `MI_Kit_Brass`, `MI_Kit_Chocolate`, `MI_Kit_Gold`, `MI_Kit_Mint`.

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

**Map** (`Tools/orderup_build.py`, safe to rerun): floor, walls (with the east wall swapping to an opening for the large room, tagged), counter, stools, booths, tables, jukebox, hatch, sign, fans, plate and burger spot markers, invisible walls for both sizes (`ExtensionWall` / `NoExtensionWall`), a `BP_ArenaExtension` with `MinPlayers` 9, 12 spawn markers, warm interior lights and an evening sky through the windows.

Add a `Gallery/Diner` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Diner_Bell` | New | The order bell, 2 s before a burger. It is the warning; it must be heard |
| `S_Diner_Load` | New | Loading a plate: a china clink |
| `S_Diner_Throw` | New | A wet whoosh |
| `S_Diner_Splat` | New | A hit: a fat wet slap. A softer one for a wall |
| `S_Diner_Sauce` | New, 2 s | Squelching while sauced (the victim's machine only) |
| `S_Diner_Lob` | New | The burger's lob, a rising whistle; it is the warning for the landing ring |
| `S_Diner_Fryer` | New, 15 s loop | Kitchen ambience |
| `S_Music_Diner`, `S_Music_DinerIntense` | New, 32 s loops | Rock and roll on the jukebox; intense from 60 s |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_diner_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Aiming works from the follow camera: players hit what they aim at often enough to keep trying.
2. Dodging by jump is possible and feels fair from a client at 150 ms.
3. There is a rhythm of load, hunt, throw, duck, not just spam.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Hit share of throws, trying players | 30 to 55% | Under 20% (aim frustrates: raise `AssistDeg`) or over 70% (no dodging) |
| Dodges per round (4 players) | 2 to 8 | 0: shots too fast to read |
| Throws per player per minute | 6 to 12 | Under 4: plates too scarce |
| Hits on the leader as a share of hits | 30 to 50% | Under 15%: the crown doesn't read |
| Seconds sauced per player per minute | 4 to 12 | Over 16: lower `SauceSeconds` |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |

**Lazy tests:**

- STAND STILL: never loads, last on 0.
- Hold boost: throws the moment it loads, along its roll. Must lose to a player who aims.
- Hide in a booth: safe from most throws but scores nothing. Must not win.
- WANDER: loads by luck and throws randomly; must finish below anyone trying.

**Kill criteria:** after two rounds of tuning (`AssistDeg` 8 to 20, `ShotSpeed` 1300 to 2000), either the hit share stays under 20%, or a client at 150 ms says hits on them feel unfair (they had jumped) more than once a round. Then rework (slow, visible lobs only, like the burger) or drop the game.

**Script scenario:** `Tools/mp_test/orderup_round.py`, with 3 windows.

1. Put a plate under a client's ball; check it loads on every machine and its boost mode shows THROW.
2. From the client, throw at the standing host from 800 away: the host is sauced on every machine, the client scores 2, the client's own splat showed at once and the host's copy was hidden on the client.
3. Throw at the second client, which jumps 0.15 s before the splat arrives: a dodge, no score, on every machine.
4. Throw into a booth back: the splat ends at the wall on every machine.
5. Wait for a burger; throw it into two clustered balls: both sauced, +4.
6. Repeat 2 and 3 at 150 ms of lag and count `Server: Error for` lines on both clients, including during sauce (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Order Up to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Load, throw, splat"). In its body link docs/minigames/order-up.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Order Up grey-box from docs/minigames/order-up.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. It needs the per-ball speed scale and boost mode (docs/minigames/red-rag-rodeo.md),
the telegraph kit (docs/minigames/high-and-dry.md) and StickInput (docs/minigames/meltdown.md); build any that
aren't built yet exactly as those specs describe.
- Create it with Tools/new_minigame.py ("OrderUp", "ORDER UP", modules ["Score", "Timer"]), Timer Duration 75.
- Build the diner from engine cubes and cylinders at the sizes in the Arena section (counter, stools, booths,
  tables with collision only on their tops, jukebox), invisible walls for both sizes and 12 spawn markers, plus
  plate and burger spot markers, from a rerunnable Tools/orderup_build.py.
- Write every rule with the Tune variables as defaults: plates and loading, the throw through BoostAction,
  shots as clock-driven data with the host's hit test, wall traces and dodge grace, ServerAim and the assist,
  the thrower's local splat, sauce through SetSpeedScale, burgers and lobs. Sphere and cube placeholders.
- Build the aim line now (it is the game's readability, so it belongs in the fun gate); use the shared HUD
  otherwise. Fill DA_MG_OrderUp and enable it.
Then run the fun gate: the lazy tests with dev-mode test players (hold boost and hide in a booth by hand too),
and five rounds with 3 windows, and report the fun_report numbers against the spec's Fun test table. Save as
you go. Restart the editor before trusting a play test after editing graphs by script. Don't start art or
custom UI.
```

**Stage 2: network**

```
Network-test Order Up (docs/minigames/order-up.md, Networking and Fun test sections). Write
Tools/mp_test/orderup_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
every load, throw, hit, dodge and splash from the client side as well as the host, and count corrections
during sauce. Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md
(this is the first ranged attack: write down how shots, aim and dodge grace worked).
```

**Stage 3: UI**

```
Design the Order Up HUD from the UI section of docs/minigames/order-up.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the load chip,
the sauced bar, the burger clock and the aim line, shown over a screenshot of the grey-box at 8 balls with
one loaded and one sauced, and stop for me to pick.
After I pick: build WBP_OU_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_SplatGlyph, T_UI_BurgerGlyph and T_UI_CrownGlyph with Tools/action_icons.py, and build the leader crown,
loaded and sauced looks, numbers and pops. Check it by screenshot on host and client.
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
wire them: the order bell before each burger, load, throw, hit and wall splats, the sauce squelch on the
victim's machine, the lob whistle, fryer ambience, and the intense music from 60 s. Tell me which ones I need
to listen to.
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
- [ ] Grey-box playable with the aim line; boost mode and speed scale used, not copied
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections; dodges fair from a client
- [ ] HUD mock-up picked; HUD, crown, aim line and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: aim comes from the stick first and has a small assist, with an aim line, because the doc's risk was that aiming by roll direction from a follow camera frustrates.
- Changed: the leader is worth 3 and wears a crown, to make the comeback structural (design rule 7).
- Changed: a sauced ball can't be hit again or load, so one player can't be farmed.
- Changed: the burger's splash is a lob with a landing ring, not a flat throw, so it reads and can't be jumped.
- Should a loaded ball be slower, so carrying a splat has a cost? Only if players hold loads for long stretches.
- Does the Score module share places on a tie?

## Playtest notes

None yet.
