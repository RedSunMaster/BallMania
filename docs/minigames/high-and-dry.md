# High and Dry

**Status** — First playable build enabled on 20 December 2026. Scripted PIE checks only. See [Playtest notes](#playtest-notes) for differences from the design and pending tests. From [minigame-ideas.md](../minigame-ideas.md#2-high-and-dry); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Get up high before the wave: every sandcastle pays its number, and there are fewer castles every wave |
| Three words | Beat the wave |
| Format | Free-for-all, banked at four waves, nobody goes out |
| Length | 65 s |
| Players | 2 to 12 (best 5 to 12) |
| Cost | S. First user of the head-count scaling and the telegraph kit; uses the fun log and per-player pop from Lightning Rod |
| Modules | Score (`Unit` "points"), Timer (`Duration` 65) |
| Folder | `Content/BallMania/Minigames/HighAndDry` |
| Theme | Beach cove at low tide: pale sand flats, sandcastles, a lifeguard tower, a rock cliff behind, a green sea in front |

## Rules

1. Balls start on the shore strip at the cliff foot (12 `BP_MinigameSpawn` markers). The tide is out and the flats are dry.
2. **Perches** stand on the flats. Each has a number painted on its top and sides, and that is what it pays:

   | Kind | Top | Height | Seats (balls that fit) | Pays |
   |---|---|---|---|---|
   | Post (a groyne post) | 80 across | 150 | 1 | 1 |
   | Mound | 110 across | 150 | 2 | 1 |
   | Castle step | 160 x 80 | 150 | 1 | 1 |
   | Castle keep | 160 across | 300 | 3 | 3 |
   | Lifeguard tower deck | 180 x 180 | 450 | 3 | 5 |

   A castle is a keep with a step on one side, so a ball climbs sand, step, keep in two jumps. The keep can't be reached from the sand in one jump.
3. **The wave cycle** (four times; the water is at full height at `WaveAt` 15, 30, 45 and 60 s, and the horn sounds `WarnSeconds` before that):
   - Warning (`WarnSeconds`, 5): a horn, a countdown, and a shrinking ring round every perch that will be standing for this wave.
   - Rise (`RiseSeconds`, 1.0, the last second of the warning): the sea floods the whole beach, shore included, up to `WaveZ` (110 above the sand).
   - Hold (`HoldSeconds`, 1.5): the water stays up. 1.5 s is longer than a jump (1.43 s), so jumping on the sand can't dodge it.
   - Bank: at the end of the hold, every ball standing on a perch top banks that perch's number.
   - Drain (`DrainSeconds`, 1.5), then low tide until the next warning.
4. **Swept:** a ball whose centre is more than 10 below the water surface at any 0.1 s check during the rise or hold is swept. It splashes, is hidden, and is back on a shore marker `SweptSeconds` (2) later with nothing for that wave.
5. **Dry but not perched:** a ball above the water that isn't standing on a perch top (on the tower ramp, mid-air off the side of a perch) banks 0 but isn't swept. A ball in the air at the bank is paid for the perch it last stood on if it is still over that perch's top.
6. **Fewer seats every wave.** The perches for each wave are picked once the head count is known, to give room for about:
   - wave 1: `SeatFractions[0]` (0.65) of the players;
   - wave 2: 0.5;
   - wave 3: 0.4;
   - wave 4 (the last): the lifeguard tower, plus mounds until the seats reach max(3, round(`FinalFraction` x players)), with `FinalFraction` 0.35.

   Seats for waves 1 to 3 = max(1, round(fraction x players)). Fill the target with the biggest kind that fits without going over (castle 4, mound 2, post 1), from sites not used in the last wave where possible.
7. **Perches change between waves.** After each drain:
   - perches not in the next wave's set crumble: their collision turns off at a set server time (`CrumbleAt`) and they slump into a sand pile. A ball on one drops onto the sand, which is harmless at low tide;
   - the next wave's new perches rise. Each site shows a telegraph ring for `RiseLead` (1.0 s), then its collision turns on at `RiseAt`. The host picks only sites with no ball within the footprint plus 100, and 0.1 s before `RiseAt` launches any ball that has rolled onto the footprint since (out 500, up 300).
8. **The tower** is roped off until wave 4. An invisible wall across the foot of its ramp is removed at the end of wave 3's drain, and the deck is too high (450) to jump to.
9. **Starfish:**
   - At the start of each low tide, ceil(players / `StarEvery`) gold starfish appear far out on the flats (x -2300 to -1900), with `StarEvery` 3.
   - Roll within 60 of one to pick it up; a ball carries at most one, shown spinning over it.
   - A bump with closing speed over `StarKnockSpeed` (500) knocks it loose: it lands 150 away and can be taken by anyone.
   - Carried onto a perch and banked, it doubles that bank (`StarMultiplier` 2) and is used up. A swept ball loses it.
   - Starfish nobody banks vanish when the next low tide starts.
10. **Bumps** are slightly softened (`BumpScale` 0.9, was 0.6 until 22 December 2026; `BP_HD_Ball.bounceLift` 170). A walking ram still clears a perch, and a boosted ram sends the victim about 860 cm. Perches are wider with fewer players (`BP_HD_GS.PerchScale`, 1.3 at two players to 1.0 at eight or more).
11. **Nobody falls out.** Invisible Pawn-only walls (800 high) run along the waterline at low tide (x -2500), the cliff and the headlands. There is no fall zone: the only way to lose a wave is the water.
12. **The end:** after wave 4 banks (61.5 s), the finale camera swoops to the tower (`FinalePoint`) while the scores pop, `bFinale` clears at 64 and the Timer ends the game at 65.

Changes from the ideas doc: the two AI crab balls for a two-player game are dropped (one-seat posts make a duel instead; see Player counts). Posts and the castle step are new, so small lobbies get one-seat perches. The last wave's seats scale with the head count instead of always being the tower and two mounds, which gave 7 seats to a 12-player lobby. Perches rise and crumble between waves rather than switching on in place.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the flats, the castles with their numbers, and the sea; the horn plays once during the countdown so it is learned before play |
| 0 to 10 s | Low tide. Players spread to perches; the first starfish sit out on the flats |
| 10 s | Horn, "WAVE IN 5!", rings close round the wave 1 perches |
| 14 to 16.5 s | Wave 1 rises and holds. Swept balls splash |
| 16.5 s | Bank: pops over every dry ball. Drain |
| 18 to 19 s | Old perches crumble, new ones rise. Fewer seats now |
| 25, 40 s | Horns for waves 2 and 3 |
| 46.5 s | Wave 3 banks |
| 48 s | The tower's rope drops: "TOWER OPEN!"; the music switches to its intense version |
| 55 s | Horn for the last wave |
| 59 to 61.5 s | Wave 4 rises and holds |
| 61.5 to 64 s | Final bank; finale camera on the tower |
| 65 s | Results by score |

## Tuning

All on `BP_MG_HighAndDry_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `WaveAt` | 15, 30, 45, 60 | | Shorter low tides |
| `WarnSeconds` | 5 | Give more time to reach a perch | Make the run for a perch tense |
| `RiseSeconds`, `HoldSeconds`, `DrainSeconds` | 1.0, 1.5, 1.5 | Longer shoving window on the perches | Quicker cycle. Keep `HoldSeconds` over 1.43 (a jump) |
| `WaveZ` | 110 | | Keep it below 125 so a ball on a 150 perch (centre 175) stays dry with margin |
| `SeatFractions` | 0.65, 0.5, 0.4 | More balls dry (if waves feel random) | More balls swept (if nobody is ever pushed off) |
| `FinalFraction` | 0.35 | More seats round the tower | A fiercer last wave |
| `PayPost`, `PayMound`, `PayStep`, `PayKeep`, `PayTower` | 1, 1, 1, 3, 5 | Make climbing the keep worth the shove | Flatten the spread |
| `StarEvery`, `StarMultiplier` | 3, 2 | Fewer starfish / bigger reward | More starfish / smaller reward |
| `StarKnockSpeed` | 500 | Harder to knock a starfish loose | Easier steals |
| `SweptSeconds` | 2 | | Quicker return |
| `RiseLead` | 1.0 | More warning before a perch appears | |
| `BumpScale` | 0.9 (0.6 until 22 Dec 2026) | Perches change hands more | Perches are easier to hold |

## Player counts

| Players | Seats per wave (1, 2, 3, last) | Starfish a wave | Flats | Notes |
|---|---|---|---|---|
| 2 | 1, 1, 1, 3 | 1 | Small | King of the post: one post each wave, then both may fit on the tower and it is a shoving duel for the 5. No AI |
| 3 to 4 | 2 to 3, 2, 1 to 2, 3 | 1 to 2 | Small | A mound or a post and a mound per wave. Someone is always swept |
| 5 to 8 | 3 to 5, 3 to 4, 2 to 3, 3 | 2 to 3 | Small | The first castle appears from 4 seats |
| 9 to 12 | 6 to 8, 5 to 6, 4 to 5, 3 to 5 | 3 to 4 | Large (`BP_ArenaExtension`, `MinPlayers` 9) | Up to two castles a wave; from 10 players the last wave is the tower plus a mound |

The seat targets are worked out in `OnPlayersKnown` (the new head-count hook) and printed to the log so a test can check them.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". If the Score module doesn't share places on a tie, set placements yourself before calling the parent `FinishMinigame` (same check as Lightning Rod).

## Controls

`BP_HD_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Flats are 45 m deep: a starfish run is 2 to 5 s each way |
| `JumpZ` | 0 (keep 700) | Apex about 250: sand to a 150 perch, step to keep; not sand to keep (300) |
| `bCanBoost` | on, "BOOST" | Rams on perches and dashes back from the starfish |
| `BoostPower` | 2.5 | A little gentler than default so a ram from the sand doesn't clear a whole keep |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.9 (0.6 from the ideas doc until the 22 December 2026 playtest).

## Arena

Units are cm, relative to the sand (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the middle of the perch area. The sea is toward -X, the cliff toward +X. `ViewScale` 1.4.

```
            plan view (not to scale)
   sea   |waterline wall x -2500    perch area x -1200..+1200    shore x +1500..+2000 | cliff
  ~~~~~~ | * starfish band          P  M   C   M  P               spawn markers      |
  ~~~~~~ | x -2300..-1900             C   T(ramp->)   M  P                           |
         |  headlands at y +-1500 (small) or +-2000 (large)                         |
```

- **Flats:** flat sand from x -2500 to +2000 and y -2000 to +2000 (45 x 40 m). Flat on purpose: one water height judges everywhere.
- **Waterline wall:** invisible, Pawn only, 800 high, at x -2500. The sea beyond is scenery at low tide.
- **Shore:** the strip from x +1500 to +2000 at the cliff foot, painted as dry sand. Spawn markers on two staggered rows at x +1650 and +1850, 92 above the sand. The wave covers it too.
- **Cliff:** a rock wall at x +2000 with an invisible wall in front.
- **Headlands:** rock arms along the sides. For 2 to 8 players the inner pair (y +-1500, tagged `NoExtension`, invisible walls `NoExtensionWall`) closes the flats to 30 m wide; for 9 to 12 the outer pair (y +-2000) is used.
- **Perch sites** (placed `BP_HD_Perch` actors, each with a `Kind`): 4 castles, 5 mounds, 5 posts and the tower, spread over x -1200 to +1200. Keep 400 clear between any two footprints so the gaps stay at least three balls wide. Sites in the large flats only are tagged `Extension`.
- **Tower:** deck 180 x 180 at 450, on four legs, at x +600. Its ramp is 160 wide, rising 450 over 1500 (17 degrees), facing the sea so the climb is a visible race. Rope and an invisible wall (tag `TowerRope`) across the ramp foot.
- **Jump checks:** sand to post, mound or step (150): yes. Step to keep (+150): yes. Sand to keep (300): no, even with the 45 step height (295). Sand to tower deck: no. A jump covers about 1000 flat, so perches 400 apart can be hopped between: that is fine, it makes perch-to-perch steals.
- **The intro sweep** comes in from the sea, so keep the cliff's top under 14 m and check captures along the path.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_HighAndDry_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `WavePlan` (array per wave of perch sites), `WaveIndex`; `OnPlayersKnown` (plans the waves), `WaveTick` (0.1 s: phase changes, sweep checks), `StartWarning`, `Bank`, `Sweep(Ball)`, `ReturnBall(Ball)`, `ChangePerches`, `SpawnStarfish`, `StarTick` (0.1 s pickups), `OnBump` (knock a starfish loose), `StartFinale`, `FinaleEnd`, `ResetArena`; game-state class `BP_HD_GS`, controller `BP_HD_PC`, pawn `BP_HD_Ball` |
| `BP_HD_GS` | `BP_Minigame_GS` | Replicated: `WaveIndex`, `WavePhase` (0 low tide, 1 warning, 2 rise, 3 hold, 4 drain), `HornAt`, `WaveAt` (server seconds), `SeatsThisWave`, `bTowerOpen` |
| `BP_HD_PC` | `BP_Minigame_PC` | Movement defaults; feeds the shared HUD frame (`FeedHud`) |
| `BP_HD_Ball` | `BP_Character` | Replicated `bHasStar`, `bSwept`; `StarMesh` spinning over the ball; `LastPerch` (host only) |
| `BP_HD_Perch` | Actor, replicated, placed | `Kind` (0 post, 1 mound, 2 castle, 3 tower); replicated `State` (0 gone, 1 rising, 2 standing, 3 doomed, 4 crumbling), `RiseAt`, `CrumbleAt`; `TopZ`, `TopRadius` per kind; `IsOnTop(Ball)` returns the pay (castle: step or keep). Every machine switches collision and look from `State` and the server clock |
| `BP_HD_Starfish` | Actor, replicated | Sits on the sand, spins, glows. Host collects |
| `BP_HD_Sea` | Actor, placed | The sea plane and the wave crest. Every machine poses them from `WaveAt` and the server clock; no collision, nothing replicated per frame |
| `WBP_HD_HUD` | UserWidget | See UI |
| `DA_MG_HighAndDry` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

Shared pieces used from Lightning Rod (see the [playbook](README.md#shared-pieces)); build them as [lightning-rod.md](lightning-rod.md) describes if they aren't there yet:

- **Fun log.** Events: `score`, `lead`, `swept` (value = wave), `bank` (value = points), `star` (picked up), `starlost` (knocked loose or swept), `seats` (once a wave: value = seats), `dry` (once a wave: value = balls dry).
- **Per-player pop**, for "+3 DRY!", "x2 STARFISH!" and "SWEPT!".

The shared pieces first needed here:

**Head-count scaling** (`BP_Minigame_GM`, `BP_MatchRules`):

- `PlayersAtStart` (int) on `BP_Minigame_GM`, copied to a replicated `PlayersAtStart` on `BP_Minigame_GS` for HUDs. Set in `StartMatch` once the lobby is closed (`LobbyOpen` false), as the number of player states with a controller.
- A new overridable event `OnPlayersKnown`, called straight after, before staging. Rebuild anything that depends on the count there (Zombie Tag's gravestones would move here).
- Two pure helpers: `ScaleCount(Fraction, Min, Max)` returns clamp(round(Fraction x `PlayersAtStart`), Min, Max); `PerPlayers(Every)` returns ceil(`PlayersAtStart` / Every).
- **The `MinPlayers` filter**, fixed in `BP_MatchRules`: every pick, including a match's first game, filters the playlist by the players connected at that moment. The first game is picked after the lobby's players are counted, not before. If no game fits, fall back to the unfiltered list.
- In the lobby's host menu, a single game outside its `MinPlayers` to `MaxPlayers` shows a slate "NEEDS 3+" pill and can't be picked.
- Free play started from the dev menu or by opening a map directly still runs any game at any count, for testing. Each game handles a count below its minimum with its own fallback.

**Telegraph kit** (`Minigames/Core/BP_Telegraph`):

- A replicated actor spawned by the host, visual only, no collision. Expose on spawn:
  - `Shape`: 0 disc, 1 square, 2 striped square, 3 ring only.
  - `Size`: radius or half-side in cm.
  - `StartAt`, `HitAt`: server seconds.
  - `HornSound` (may be empty), `bCountdown`, `Colour`.
- Every machine draws it from the server clock:
  - a dark ground shadow (`SM_Telegraph_Disc`, `_Square` or `_SquareStriped`) that grows from 30% to full size;
  - a ring (`SM_Telegraph_Ring`) shrinking from twice the size to the size by `HitAt`, its glow rising;
  - the horn at `StartAt`, and `S_Countdown_Tick` at 3, 2 and 1 s before `HitAt` if `bCountdown` is on.
- It removes itself 0.3 s after `HitAt`.
- A helper on `BP_Minigame_GM`: `Telegraph(Location, Shape, Size, Lead, Horn, bCountdown)` spawns one with `StartAt` now and `HitAt` now + `Lead`.
- High and Dry uses it twice. Each warning spawns a ring-only telegraph on every perch in the wave (`Lead` = `WarnSeconds`), plus one at the sea with the horn and countdown. A perch rising uses a disc for `RiseLead`.
- Crate Expectations (striped squares), Up and Away (sandbags) and later games use the same actor.

## Networking

- The host decides everything: perches, seats, sweeps, banks and starfish. All by height and distance on 0.1 s timers; nothing is judged on a client, and nothing needs a client RPC.
- **The water is not collision.** It is a plane posed on every machine from `WaveAt` and `GetServerWorldTimeSeconds`. The rise takes 1 s and the hold 1.5 s, so a ping of 150 ms can't decide a sweep; the 10 cm dead zone covers small height differences between the host's copy of a ball and the client's.
- **Perches never move.** They appear and vanish at replicated server times (`RiseAt`, `CrumbleAt`), so every machine switches collision at the same moment. Removing collision under a ball is safe; adding it is only done where the host has checked the footprint is clear, and a ball that rolls on late is launched off first.
- **Sweeping** hides the ball and teleports it to a shore marker after 2 s. The teleport must set `TrustUntil` (the framework's launch window), since it isn't a launch.
- The perch launch and boost rams use `LaunchCharacter` through the shared path, so `TrustUntil` covers them. Count corrections at 150 ms during a sweep, a perch rising next to a ball and a ram on a keep.
- `bHasStar` and `bSwept` replicate on the ball; call `ForceNetUpdate` after changing them. `WavePhase` and `WaveAt` replicate on the game state, with `ForceNetUpdate` at each phase change.

## UI

**Definition:**

- `DisplayName` HIGH AND DRY.
- `Tagline` "Beat the wave".
- `HowToPlay` "Be on a numbered spot when the wave hits." / "The number is your score." / "Swept away? You score nothing this wave." (22 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: empty (every action the controller allows).
- `AccentColour` sea green (0.1, 0.7, 0.6).
- `Icon`: a sandcastle with a "3" flag over a curling wave.

**How-to card:** the shared card, with jump and boost rows.

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/HighAndDry.py`), tested by script only. The old `WBP_HD_HUD` is kept but never created.

- **Bar under the clock:** fills over the 15 s to the next wave, with the wave glyph and "2/4"; it pulses for the last five seconds and empties while the water is up.
- **Held warning**, last three seconds, only while you are on the sand: "GET UP HIGH 3", or "TO THE TOWER 3" for the fourth wave.
- **Status, bottom right:** only "STARFISH x2" while you carry one. The perch itself shows its number.
- **Alerts:** "SWEPT!", "STARFISH x2!". **Feed:** "TEAL SWEPT". Your own +N is the frame's.

**In the world:**

- **Perch numbers** painted on every perch's top and on two sides, big enough to read from the shore.
- **Warning rings:** a ring-only telegraph closes round every perch that will stand for this wave. Perches that will crumble after the wave show cracks and an orange edge, and no ring. So "safe" is a solid ring and "going" is cracks plus colour: different in shape as well as colour.
- **Carried starfish:** spinning over the ball, visible to everyone, so the carrier is a target.
- **Numbers:** a white "+3" (or gold "+6" with a starfish) rises over each banking ball.

**Per-player pops:**

- Banked: "+3 DRY!" (white), "+6 STARFISH x2!" (gold).
- Swept: "SWEPT!" (blue).
- "STARFISH!" (gold) on pickup, "LOST IT!" (red) when knocked loose.

**Shouts** (one at a time, so only for global moments): "WAVE!" as each wave rises, "TOWER OPEN!" at 48 s, "LAST WAVE!" at the fourth horn.

**Camera:** the default follow camera. Swept balls get a short splash shake.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/beach.py` (and `Tools/blender/assets/telegraph.py` for the shared telegraph meshes); import with `Tools/kit_import.py` (`await import_kit("beach", "telegraph")`); map with `Tools/high_and_dry_build.py`.

**Made on 20 December 2026** (first pass, in `KitGallery` as `Gallery/Beach` and `Gallery/Telegraph`; not reviewed by Richard, not on a map). What differs from the table below:

- **Not made, use what exists:** the starfish is `SM_Beach_Starfish` from the prop library (scale 1.1, both slots set to `MI_Kit_BeachStar`); the crumble pile is `SM_Beach_Mound_A` at 0.85 with its collision off and the castle materials; the sea is `SM_Vista_SeaHorizon` at about 0.35 with `MI_Kit_BeachSea` and `MI_Kit_BeachShallow`; the cliff is a row of `SM_Crag_Wall_Tall` at 1.5 (about nine for 50 m, ended with `SM_Crag_End_A`) with the beach rock materials. The cliff is the least sure: a curve of straight modules may gap, so make one `SM_Beach_Cliff` if it does.
- **Collision is the visual mesh** (complex as simple) on the flats, post, mound, castle, tower and ramp, so the keep's crenels are flush with its top (no 10 cm lip to catch a ball) and the castle's flag leans outward off the top.
- The ramp rises along +Y in Unreal and, unrotated, meets the tower's open side when placed at tower + (0, -1590, 0). Put the flats' centre at arena x -250.
- Numbers sit on a dark patch (`CastleDark`) so they read on pale sand; the post and mound also carry a "1" on their sides, and the mound has an `Edge` slot for the doomed orange.
- The wave crest is low for its length (3 m over 50 m): scale Z or raise its profile once it is seen moving.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Beach_Flats` | 50 x 45 m sand slab, 1 m thick, wet band along the sea edge, a few ripples drawn (not modelled). Origin at the centre of the top | `Sand` (`MI_Kit_Sand`), `Wet` (`MI_Kit_SandWet`) | One flat box |
| `SM_Beach_Post` | Groyne post, 0.8 m across (8 facets), 1.5 m above the sand and 1 m below, a rope ring, a "1" on top. Origin at sand level | `Wood` (`MI_Kit_DockWoodDark`), `Rope` (`MI_Kit_Rope`), `Number` (`MI_Kit_MilkWhite`) | One 8-sided hull |
| `SM_Beach_Mound` | Sand heap, base 3 m across, flat top 1.1 m across at 1.5 m, sides about 58 degrees (too steep to roll up), shell and a "1" on top. Origin at sand level | `Castle` (`MI_Kit_BeachCastle`), `Number` | One convex hull |
| `SM_Beach_Castle` | Keep 1.6 m across with a flat top at 3 m, low crenel lip (10 cm, visual), a flag at the rim. Step 1.6 x 0.8 m at 1.5 m on one side. "3" on the keep top and sides, "1" on the step. Origin at sand level, step toward +X | `Castle`, `CastleDark` (`MI_Kit_BeachCastleDark`), `Flag` (`MI_Kit_DuelRed`), `Number`, `Edge` (`MI_Kit_BeachCastle`, swapped to `MI_Kit_BeachDoomed` when doomed) | Two hulls: 12-sided keep, step box. The flag has none |
| `SM_Beach_Crumble` | Low slumped sand pile, 2.5 m across, 0.4 m tall. Origin at sand level | `Castle`, `CastleDark` | None |
| `SM_Beach_Tower` | Lifeguard tower: deck 1.8 x 1.8 m at 4.5 m, rails on three sides (open on the ramp side), four legs, a red and white flag, a lifebuoy, a "5" on the deck and on a board. Origin at the foot of the legs' centre | `Wood` (`MI_Kit_DockWood`), `WoodDark` (`MI_Kit_DockWoodDark`), `Red` (`MI_Kit_CandyRed`), `White` (`MI_Kit_MilkWhite`), `Number` | Deck box, leg boxes, rail boxes 1 m high |
| `SM_Beach_TowerRamp` | 1.6 m wide, rising 4.5 m over 15 m along +Y (check the FBX Y flip), side ropes. Origin at the low end, centre | `Wood`, `Rope` | One wedge hull |
| `SM_Beach_RopeBarrier` | Two short posts and a sagging rope, 2 m wide. Origin at the centre, sand level | `WoodDark`, `Rope` | None (an invisible wall blocks) |
| `SM_Beach_Starfish` | Five-point star, 0.5 m across, slightly domed. Origin at the centre | `Star` (`MI_Kit_BeachStar`, glowing) | None |
| `SM_Beach_Sea` | Faceted water disc, 140 m across, with a lighter shallow band. Origin at its centre | `Sea` (`MI_Kit_BeachSea`), `Shallow` (`MI_Kit_BeachShallow`) | None |
| `SM_Beach_WaveCrest` | Curling wave lip 50 m long, 3 m tall, foam along the top. Origin at the centre of its base | `Sea`, `Foam` (`MI_Kit_BeachFoam`) | None |
| `SM_Beach_Cliff` | Curved rock wall, 50 m wide, 12 m tall, grass on top. Origin at the foot centre | `Rock` (`MI_Kit_BeachRock`), `RockDark` (`MI_Kit_BeachRockDark`), `Grass` (`MI_Kit_IslandGrass`) | None (invisible walls) |
| `SM_Beach_Headland` | Rock arm 20 m long, 6 m tall, tapering into the sea. Origin at the shore end | `Rock`, `RockDark` | None |
| `SM_Beach_Bucket` | Bucket and spade, 1.2 m tall (scenery on the cliff ledge). Origin at its foot | `Red`, `Blue` (`MI_Kit_DuelBlue`) | None |
| `SM_Telegraph_Disc` | Flat disc, radius 1 m, 2 cm thick. Origin at the centre of the base | `Shadow` (`MI_Kit_TelegraphShadow`) | None |
| `SM_Telegraph_Square` | Flat square, 2 x 2 m, 2 cm thick. Origin at the centre of the base | `Shadow` | None |
| `SM_Telegraph_SquareStriped` | The same with eight diagonal stripes | `Shadow`, `Stripe` (`MI_Kit_TelegraphStripe`) | None |
| `SM_Telegraph_Ring` | Flat ring, radius 1 m, band 8 cm, 3 cm thick. Origin at the centre | `Ring` (`MI_Kit_TelegraphRing`) | None |

Lone flat faces (the telegraph shapes, the drawn ripples) must use `Mesh.one_sided`. The perches reuse the palm and island scenery around the cove: `SM_Duel_Palm` and `SM_Duel_Island` (no collision) out at sea.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_BeachCastle` | Warm pale sand (0.85, 0.72, 0.5) | `Variation` 0.12. Paler and warmer than `MI_Kit_Sand` so castles stand out from the flats |
| `MI_Kit_BeachCastleDark` | Damp sand (0.55, 0.42, 0.28) | |
| `MI_Kit_BeachDoomed` | Orange (1.0, 0.45, 0.1) | Emissive 0.3: "will break" warm edge |
| `MI_Kit_BeachStar` | Gold (1.0, 0.75, 0.15) | Emissive 1.5, green kept below red |
| `MI_Kit_BeachSea` | Green sea (0.05, 0.45, 0.45) | Roughness 0.4 |
| `MI_Kit_BeachShallow` | Pale turquoise (0.3, 0.75, 0.7) | Roughness 0.4 |
| `MI_Kit_BeachFoam` | Off white (0.92, 0.95, 0.95) | Emissive 0.2 |
| `MI_Kit_BeachRock` | Warm grey (0.45, 0.4, 0.38) | `Variation` 0.2, emissive 0.15 (back walls go dark) |
| `MI_Kit_BeachRockDark` | (0.25, 0.22, 0.22) | |
| `MI_Kit_TelegraphShadow` | Deep purple (0.06, 0.04, 0.1) | Shared by every game's telegraph |
| `MI_Kit_TelegraphRing` | Orange red (1.0, 0.3, 0.05) | Emissive 2, green kept low |
| `MI_Kit_TelegraphStripe` | Sun yellow (1.0, 0.75, 0.05) | Emissive 0.5 |

**Map** (`Tools/high_and_dry_build.py`, safe to rerun):

- flats, sea, wave crest (on `BP_HD_Sea`), cliff, both pairs of headlands tagged `NoExtension` / `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- the 15 perch sites as `BP_HD_Perch` (large-only sites tagged `Extension`), the tower and ramp, the rope and `TowerRope` wall;
- invisible walls (waterline, cliff, headlands), 12 spawn markers on the shore;
- palms and islands out at sea, a bright midday sky, sun from behind the camera's usual view.

Add a `Gallery/Beach` group and a `Gallery/Telegraph` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Beach_Horn` | New, about 1.5 s, a low foghorn | The warning at each wave. It must be heard |
| `S_Beach_Rush` | New, about 1.5 s, rising roar | Starts with the rise: the wave is coming now |
| `S_Beach_Crash` | New | The wave breaking over the beach |
| `S_Beach_Bank` | New | A bright chime per ball banked, pitch by the number (1, 3, 5) |
| `S_Beach_Star` | New | Starfish pickup |
| `S_Beach_Crumble` | New | A perch slumping |
| `S_Beach_Surf` | New, 20 s loop | Ambient waves and gulls |
| `S_Music_Beach`, `S_Music_BeachIntense` | New, 38 s loops | Music; intense from 48 s |
| `S_Splash` | Existing | A ball swept |
| Bumps, jump, boost, countdown, win | Existing | `S_Countdown_Tick` also counts down each warning |

Synthesise with `Tools/audio/make_beach_audio.py`, modelled on `make_zombie_audio.py`.

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. `S_Beach_Bank` is one note at C6: pitch it in the Blueprint for 1, 3 and 5.

## Fun test

**What has to be true** (stage 1):

1. The last two seconds before each wave are a shoving match on the perches, not a calm wait.
2. Starfish are a real choice: some players go for them and some don't, and both can win.
3. The seat targets leave about the intended share dry; waves are neither all-safe nor all-swept.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Share of balls dry per wave, against the target fraction | Within 15 points of it | All dry: lower `SeatFractions`. Under half the target: perches are too hard to reach, so raise `WarnSeconds` |
| Bumps on perch tops in the 3 s before a wave (4+ players) | 1 or more per perch | Under 0.5: perches are never contested; raise `BumpScale` or lower `SeatFractions` |
| Starfish banked / starfish spawned | 30% to 70% | Under 20%: too far out; over 85%: too easy |
| Leader after wave 3 still wins | Under 60% of rounds | Over 75%: raise `PayTower` |
| Leader changes per round | 2 or more | Under 2 |

**Lazy tests:**

- STAND STILL on the shore: swept every wave, last on 0.
- A ball that goes to the nearest perch each wave and never fights mustn't beat one that climbs keeps (the host doing each in turn).
- Jumping on the sand all the time: swept every wave (the hold outlasts a jump).
- Holding boost: it mustn't win; it should fling itself off perches.

**Kill criteria:** after two rounds of tuning (`SeatFractions` and `BumpScale` 0.4 to 0.8), either perches are never contested (bumps on perch tops under 0.5 per perch per wave), or players can't say in a screenshot during the warning which perches will stand. Then rework (perches that shrink each wave instead of vanishing) or drop the game.

**Script scenario:** `Tools/mp_test/high_and_dry_wave.py`, with 3 windows.

1. Hold the start, then release it. Move the host's ball onto a castle keep, client 1 onto the sand, and client 2 onto a mound with a starfish placed on it.
2. Wait for wave 1 to bank.
3. Check:
   - client 1 was swept and is back on the shore 2 s later, on every machine;
   - the host banked 3 and client 2 banked 2 (starfish doubled), the same on every machine;
   - `SeatsThisWave` matches the plan for 3 players, and the perch states (`State`) match on every machine after the change;
   - the starfish is gone from every machine.
4. Repeat at 150 ms of lag and count `Server: Error for` lines during the sweep teleport, a perch rising beside a ball and a boosted ram on a keep (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for High and Dry to the board with Tools/board.py (status Ready to build, priority High,
pitch "Beat the wave"). In its body link docs/minigames/high-and-dry.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the High and Dry grey-box from docs/minigames/high-and-dry.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("HighAndDry", "HIGH AND DRY", modules ["Score", "Timer"]).
- Build the arena only from engine cubes, cylinders, planes and existing kit pieces at the sizes in the Arena
  section (perches as scaled cylinders with their numbers as text render actors, the tower as cubes and a
  wedge, the sea as a plane), with invisible walls and 12 spawn markers, from a rerunnable
  Tools/high_and_dry_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_HD_GS,
  BP_HD_PC, BP_HD_Ball, BP_HD_Perch, BP_HD_Starfish and BP_HD_Sea (cube and plane placeholders).
- Build the two shared pieces first needed here, as the spec's Blueprints section describes: head-count
  scaling (PlayersAtStart, OnPlayersKnown, ScaleCount, PerPlayers, the MinPlayers filter in BP_MatchRules and
  the host menu) and the telegraph kit (BP_Telegraph and the Telegraph helper, with engine planes for now).
  If the fun log or per-player pop from Lightning Rod aren't built yet, build them as
  docs/minigames/lightning-rod.md describes.
- Use only the shared HUD plus a plain text wave countdown for now.
- Fill DA_MG_HighAndDry and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table, with the seats planned for 2, 4, 8 and 12 players
from the log. Stop there if it fails. Save as you go. Restart the editor before trusting a play test after
editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test High and Dry (docs/minigames/high-and-dry.md, Networking and Fun test sections). Write
Tools/mp_test/high_and_dry_wave.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every sweep, bank, starfish and perch change from the client side as well as the host. Fix what fails,
then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the High and Dry HUD from the UI section of docs/minigames/high-and-dry.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the wave meter,
seats badge and perch chip, and for the safe and doomed perch markers, shown over a screenshot of the grey-box
at 8 balls during a warning, and stop for me to pick.
After I pick: build WBP_HD_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour),
draw T_UI_SeatGlyph and T_UI_WaveGlyph with Tools/action_icons.py, and the numbers over balls and the pops.
Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the High and Dry art from the Art section of docs/minigames/high-and-dry.md, following docs/art-kit.md.
Write Tools/blender/assets/beach.py and the shared Tools/blender/assets/telegraph.py (kit_lib helpers, TUNE
values at the top, seeded, coarse facets, collision as listed), build them with build_kit.py, import with a
new Tools/high_and_dry_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_
instances after checking the names are free), and add Gallery/Beach and Gallery/Telegraph groups to
KitGallery. Show me captures of each piece in the lit gallery and stop for my review before placing anything.
After I approve, switch Tools/high_and_dry_build.py from grey-box to the real pieces, point BP_Telegraph at the
telegraph meshes, set the sky and lighting, and check the intro sweep from the sea with captures along its path.
```

**Stage 5: sound**

```
Make the High and Dry sounds from the Sound section of docs/minigames/high-and-dry.md with a new
Tools/audio/make_beach_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the horn and countdown on each warning (through BP_Telegraph), the rush and crash with the wave,
the bank chime pitched by the number, the starfish and crumble sounds, the surf loop, and the intense music
from 48 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
High and Dry has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; head-count scaling, `MinPlayers` filter and telegraph kit built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from sweeps or rising perches
- [ ] HUD mock-up picked; HUD, perch markers and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- With 2 players, is one post per wave a good duel, or should the ideas doc's AI crab balls come back as perch-takers?
- Should a perch rising under the crowd be allowed at all, or should new perches only appear on empty sand far from balls (simpler, but more predictable)?
- Does the castle step make keeps too easy to reach? Try a step on the sea side only, so the climb faces the wave.

## Playtest notes

### 20 December 2026 — scripted PIE

Open `/Game/BallMania/Minigames/HighAndDry/HighAndDry`. To rebuild the geometry in the editor, put Tools on Python's path and run `import high_and_dry_build as hd; hd.build()`. To check a round with the map open, run `python Tools/board/mcp.py py Tools/mp_test/high_and_dry.py` from the project root. The test moves balls directly to scoring positions.

- **Two players** completed 65 seconds with 150 ms packet lag set on both worlds after pickup. A doubled post and the tower gave 7. Both machines reached results. The player on the sand was swept once each wave. Score counts strictly better totals, so tied totals share a place.
- **Six players** saw the same castle and two starfish. The step read 1, the keep read 3 and the keep with a star banked 6. Wave two switched to a mound and post.
- **Ten players** opened the wide arena with seven seats and four starfish, then five seats. Requesting twelve produced ten PIE worlds. The larger tests covered the first bank and transition only.
- **Pending** — Hand play, checking movement corrections during rams and late arrivals, listening to the mix, 11–12 players, split screen, packaged builds and travel from the board and showdown.

### 22 December 2026 — firmer bumps, wider perches for small games (tested by script only)

Richard's two-player hand playtest found two problems: bumping "feels off" compared with Sumo, and two players found the perches hard to stay on.

**Bumps: the cause.** `BumpScale` 0.6 knocked the victim away at about the rammer's own speed. Scripted rams on flat sand, with the host ball driven at full stick into a still client ball, measured on the client's own copy:

| | Rammer in | Victim launch | Lift | Air | Travel in 1.5 s | Slows below 100 cm/s at |
|---|---|---|---|---|---|---|
| High and Dry before (`BumpScale` 0.6, `bounceLift` 200) | 650 | 684 (1.05× the rammer) | 120 | 0.22 s | 300 cm | 0.77 s |
| High and Dry after (`BumpScale` 0.9, `bounceLift` 170) | 650 | 1027 (1.58×) | 153 | 0.30 s | 530 cm | 1.02 s |
| Sumo, the reference (`BumpScale` 1.0) | 700 | 1134–1228 (1.6–1.75×) | 150 | 0.29 s | 650–720 cm | 1.2 s |
| High and Dry boosted ram, before | 1130 | 987 | 120 | 0.23 s | 490 cm | 0.98 s |
| High and Dry boosted ram, after | 1129 | 1485 | 153 | 0.28 s | 860 cm | 1.26 s |
| Sumo boosted ram (boost smash) | 1457 | 1590–1840 | 240 | 1.2–1.35 s | 1100–1330 cm | — |

A knock no faster than the rammer was moving reads as a shove, not a bump. The softening also didn't protect perch holders: a 300 cm knock already clears any perch (post radius 42 cm, keep 83). The game mode's `BumpScale` is now 0.9. `BP_HD_Ball.bounceLift` is 170 (inherited 200) so the lift matches Sumo's 150 after scaling. Sumo's heat, smash and launch cap were not copied. The ram test is `bump.py` in the scratch folder, not in `Tools/`.

**Perches.** The perches are wider with fewer players:

- `BP_HD_GS.PerchScale` = clamp(`PerchScaleMax` − `PerchScaleStep` × (players at start − 2), 1, `PerchScaleMax`), with 1.3 and 0.05. That gives 1.3 at two players, 1.2 at four, 1.1 at six and 1.0 at eight or more.
- Every machine works it out in `DrawBeach` from the replicated `PlayersAtStart`, so it needs no replication of its own.
- `SiteDraw` scales a shown perch across only, (s, s, 1), so the tops keep their heights. The perches are placed static, so `ReceiveBeginPlay` makes them movable at run time (`SetMobility`). The map isn't changed.
- The warning rings scale with it.
- In the game mode, the top radii (keep 83, mound 57, post 42), the castle step box (offset 120, half-sizes 42 and 82) and the `ClearSites` launch radius (205) are multiplied by `PerchScale`.

With 2 players, the shown post measured 66 × 57 cm half-extents on host and client (was 50 × 44), and movable on the client. A ball 50 cm from the post's centre stays on top and scores 1; before, the post top ended at 40 cm. Captures: `Saved/Playtest22/hd_perch_before_0.png`, `hd_perch_after_0/1.png`, `hd_perch_top_after.png`.

**Camera at the walls** (shared fix, see [Rock Paper Stampede](rock-paper-stampede.md#22-december-2026--steady-camera-at-the-fence-tested-by-script-only)). With the ball 100 cm in front of the west wall and the camera behind it, the arm stays 461 cm. With the wall set back to blocking it collapses to 148 cm (`hd_wall_ignored_now.png`, `hd_wall_blocking_old.png`).

**Not tested:** lag, bumps on perch tops, 3 to 12 players, the castle and mound at 1.3 by eye, showdowns and the board.

**For Richard:** the 1.3 and 0.05 perch values, and `BumpScale` 0.9 against Sumo's 1.0.

### 26 December 2026: error on a map change (tested by script only)

`BP_HD_PC`'s tick read `Phase` from a game state that was already on its way out while the map changed. It now asks `IsValid` first. The roll-off suite `modes` ended as passed twice, and ten map changes between this game and Shunt! gave no Blueprint error. The same suite then showed the same fault in `BP_SeeThroughView`, fixed the same way.

### Build notes

- The game mode picks sites at each drain, preferring clear sites unused last wave. If all sites of a kind are occupied, it chooses the one with the most clearance. A launch just before activation clears late arrivals. The gate covers the ramp length to block side jumps.
- The game state drives the placed warning rings, crest, tide, starfish and gate. It uses the shared telegraph mesh directly. The reusable BP_Telegraph actor remains future work. Site collision changes at the replicated rise time. Sites disappear on the changeover without a rubble animation. The water height comes from the host at 10 Hz.
- The HUD shows seats, wave number, warning, perch and multiplier over the shared scoreboard. The bank chime plays once at each bank. Score pops use the player controller. The GM exposes timing, water and star settings. Payouts and seat fractions are in its graphs.
- Set the water mesh to the NoCollision profile. Setting only collision enabled on the template plane reverted to BlockAll on reload and carried balls above high tide. A player who returns during the same hold stays ineligible until the next wave.
