# Gate Crashers

**Status:** built 22 December 2026, reviewed and fixed 23 December 2026, tested by script only, enabled 24 December 2026. The [review notes](#review-fixes-23-december-2026-tested-by-script-only) are the latest word where anything below differs, except for the [playtest fixes of 24 December](#playtest-fixes-24-december-2026-quick-check-by-script-only), which come after them.

## At a glance

| | |
|---|---|
| Pitch | Gates sweep the bridge, and each gateway only lets a few through |
| Three words | Pick a gate |
| Format | Free-for-all, a point per gate passed, nobody goes out |
| Length | About 72 s (nine gates) |
| Players | 2 to 12 (best 5 to 12) |
| Cost | M. A moving judgement plane, the first of its kind; uses head-count scaling from High and Dry and the fun log and per-player pop from Lightning Rod |
| Modules | Score (`Unit` "points"), Timer (`Duration` worked out in `StartRound`, about 74, a safety net: the game ends itself after the last gate) |
| Folder | `Content/BallMania/Minigames/GateCrashers` |
| Theme | A long castle drawbridge over a green moat, a gatehouse at each end, banners, a gold last stretch |

## Rules

1. Balls start in the middle of the bridge (12 `BP_MinigameSpawn` markers in two staggered rows across it).
2. **Gates:** nine in all. Each is a wall the width of the bridge (`BP_GC_Frame`) with two to four **openings**:
   - **Arch:** 200 wide, 250 clear: roll through.
   - **Window:** 160 wide, sill at 140, top at 360: jump through.

   Each opening shows a big number: how many more balls it will let through. At 0 its portcullis drops. The numbers go away on your screen once the gate is between your camera and your ball.
3. **A gate's run:** gate n appears in a gatehouse at `FirstGateAt` + (n - 1) x `GatePeriod` (3 s, then every 7.6 s), shows its openings and numbers for `ShowLead` (1.6 s), then grinds along the whole bridge in `TravelSeconds` (5.5 s, about 730 a second, faster than a ball rolls). Gate one comes from the castle. Every later end is a coin toss, never more than `MaxSameSide` (4) in a row from one end, and nothing tells you the end before the gate shows.
4. **Crossing:** every ball on the bridge is crossed by every gate. The host decides by position, on a 0.05 s timer:
   - **Reserve:** places open when the gate starts to move; balls already waiting there are equal and the order is random. From then on, when the gate is within `ReserveDist` (510) of a ball and the ball is inside an opening's width (centre within half the width less 25, plus `SideSlack` 10), and that opening's number is above 0, the ball takes a place: the number drops by one. If the ball leaves the opening's width before the gate reaches it, the place is given back.
   - **Pass:** when the gate reaches a reserved ball still inside the width, it passes: +`PayGate` (1). Through a window, the ball's centre must also be between 140 (the sill, with `WindowSlack` 25) and 350; through an arch, below 235.
   - **Crash:** any other ball the gate reaches is flung (900 along the gate's travel, 1050 toward the nearer edge, 500 up) over the parapet into the moat. No point for that gate. A reserved ball that crashes gives its place back. If the ball catches the parapet on the way out it is thrown once more, so it always reaches the water.
5. **The moat:** a ball that falls in (crashed or bumped off) sinks with a splash and is back in the middle of the bridge `BackSeconds` (1.8) after the splash. It comes back sooner if it would otherwise miss the next gate's start: `ReturnReady` (0.7) before that gate moves, but never under `BackLeast` (0.8) after the splash. If the next gate already shows, it lands up to `ReturnPush` (250) nearer to it; if that gate already moves, at least 1100 in front of it. The camera looks the way it did before the crash, or to a gate that shows and is still to come.
6. **Places per gate:** gate n lets through max(1, round(`GateFractions`[n] x players)) in total, with `GateFractions` 0.75, 0.7, 0.62, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3. The total is split evenly over the gate's openings (`ArchShare` 1, `WindowShare` 1), the remainder to the middle openings first. Openings left with 0 start shut.
7. **Gold gates:** gates 7 to 9 (from `GoldFrom` 7) are gold and pay `PayGold` (2).
8. **Patterns:** each gate's openings come from `Patterns` (lists of kind and position across the bridge), picked at random, never the same as the last gate, mirrored at random.
9. **The end:** gate 9 reaches the far end at about 65.5 s. The game mode finishes the game 1.5 s later, after the last pops, without a finale camera: the last gate is played live.
10. **The edges:** a 60-high stone parapet (taller than the 45 step height) keeps a rolling ball on; a crash or a hard bump throws it over. The ends are closed by invisible Pawn-only walls in the gatehouse arches.

Changes from the ideas doc: gates come from a random end, and a place is reserved 510 before the gate arrives so a client isn't told it got through when the host disagrees (the ideas doc's main risk). "Lose that gate's point" is read as "don't get it": there are no negative points.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep runs along the bridge from gatehouse to barbican; gate 1 already stands in the castle gatehouse with its numbers, and its fanfare plays during the countdown |
| 0 to 3 s | Balls spread out to face the castle end |
| 3 s | Gate 1 shows; 4.6 s it starts to grind toward the barbican |
| 4.6 to 10.1 s | First crossings: most balls get through (75%) |
| 10.6 s | Gate 2 shows, at either end |
| 10.6 to 48 s | Gates 2 to 6, fewer places each time; crash and moat returns |
| 48.6 s | "GOLD GATES!"; gate 7 is gold and pays 2; the music switches to its intense version |
| 63.8 s | "LAST GATE!": gate 9, 30% of the lobby gets through |
| About 72 s | Results by score |

## Tuning

All on `BP_MG_GateCrashers_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `GateFractions` | 0.75 down to 0.3 | More passes (if crashing feels random) | Fiercer fights for places |
| `GatePeriod` | 7.6 | More time to get back to the middle | A busier game. Keep it over `TravelSeconds` + `ShowLead` |
| `TravelSeconds` | 5.5 | A slower gate: more time to read and line up | A faster gate |
| `ShowLead` | 1.6 | More time to read a new pattern | Below about 1.5, betting on an end beats reacting |
| `MaxSameSide` | 4 | Harder to guess, longer runs from one end | More variety, easier to guess (3: 56% right, 2: 65%) |
| `RevealAhead` | 0.3 | Nothing at 150 ms unless `GatePeriod` grows too | Gates come late to slow connections |
| `ReturnPush` | 250 | Late returns land nearer the next gate. Keep under 735 | Later returns get longer to line up |
| `ReturnReady` | 0.7 | Return earlier before the next gate moves | |
| `BackLeast` | 0.8 | Crashing costs more | Keep over 0.7, while the sunk ball is still there |
| `ReserveDist` | 510 | Decide earlier (safer under lag, less last-second changing) | Decide later |
| `SideSlack`, `WindowSlack` | 10, 25 | More forgiving edges | Stricter |
| `PayGate`, `PayGold`, `GoldFrom` | 1, 2, 7 | | |
| `ArchShare`, `WindowShare` | 1, 1 | Raise `WindowShare` if windows go unused | |
| `CrashOut`, `CrashSide`, `CrashUp` | 900, 1050, 500 | | Keep a crash always reaching the moat |
| `BackSeconds` | 1.8 | | Quicker return |
| `JudgeMargin` | 0.05 | Judge later, safer when messages arrive unevenly | Quicker verdicts |
| `BumpScale` | 1.0 | More shoving at the openings | Calmer queues |

## Player counts

| Players | Bridge | Openings a gate | Places, gate 1 to gate 9 | Notes |
|---|---|---|---|---|
| 2 | Narrow, 8 m | 2 to 3 | 2, then 1 at every gate | A race to meet each gate first: one passes, one crashes. A bump in the opening wins it. No AI |
| 3 to 4 | Narrow | 2 to 3 | 2 to 3, down to 1 | Someone crashes at nearly every gate |
| 5 to 6 | Narrow | 2 to 3 | 4 to 5, down to 2 | |
| 7 to 12 | Wide, 12 m (`BP_ArenaExtension`, `MinPlayers` 7) | 3 to 4 | 5 to 9, down to 2 to 4 | At 12: 9, 8, 7, 7, 6, 5, 5, 4, 4 |

Places are worked out per gate from `PlayersAtStart` (head-count scaling), not from who is on the bridge, so a ball in the moat doesn't change the numbers.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". The maximum is 12 (six plain gates and three gold). If the Score module doesn't share places on a tie, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_GC_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Slower than the gate (730), so a ball can't outrun it, only meet it |
| `JumpZ` | 0 (keep 700) | Apex about 250: through a window (centre above 140) for about 1 s of the jump |
| `bCanBoost` | on, "BOOST" | Reach a new pattern's best opening first, or ram a rival out of one |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the bridge deck (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the middle of the bridge at deck height. The bridge runs along X: the castle at +X, the barbican at -X. `ViewScale` 1.3.

```
             plan view (not to scale)
 barbican |=================== bridge 40 m ===================| castle gatehouse
  x -2000 |  parapet 60 high, both sides                      |  x +2000
          |   . . . . . . spawn rows at x -150, +150 . . . .  |
          |===================================================|
        moat on both sides, water 500 below the deck
```

- **Bridge deck:** 4000 long (x -2000 to +2000), 1200 wide for 7 to 12 players and 800 for 2 to 6. The outer 200 strips are tagged `Extension`, with parapets and walls for each width (`ExtensionWall`, `NoExtensionWall`).
- **Parapet:** 60 high, 40 thick stone, along both edges. A ball can't roll over it (step height 45), but a bump with its 200 lift or a crash throws it over.
- **Moat:** water 500 below the deck, 15 m wide each side. A fall zone (the raised `BP_BreakawayEliminationZone`, as in Hot Bomb) 900 below the deck, under the water, so the splash shows first; `bRespawnOnFall` on, with `RespawnBall` overridden to wait `BackSeconds` and use the right end.
- **Gatehouses:** one at each end, with an arch 1300 wide and 600 tall over the deck that a gate stands in during `ShowLead`. Invisible Pawn-only walls (800 high) close each arch at x +-2050.
- **Spawn markers:** two staggered rows of six at x -150 and +150, 200 apart across the bridge, 92 above the deck. Six more on each side (x +-650 to +-1025) for moat returns.
- **Gate:** 500 tall, 60 thick, the deck's width. Openings are placed on a 100 grid with at least 100 of solid wall between them and at the edges. With 1200: three or four openings; with 800: two or three. The build script writes `Patterns` for both widths, about eight each.
- **Jump checks:** a window's sill (140) is under the ball's jump (bottom reaches 250), and the 1.43 s jump spends about 1 s with its centre above 140, so a window is a timing choice, not a lottery. An arch's top (centre below 235) means a ball jumping under an arch can crash: holding jump doesn't help.
- **Gaps:** openings are at least 160 wide (three balls). The narrow bridge (800) is 16 balls across.
- **The intro sweep** runs along the bridge, so check captures along the path after moving anything near the gatehouses. The tall castle towers stand 19 to 33 m behind the gatehouse, clear of the sweep (checked 23 December 2026).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_GateCrashers_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `Patterns` (per width), `GateIndex`; `OnPlayersKnown` (places per gate), `SpawnGate(Index)`, `GateTick` (0.05 s: reserve, give back, pass, crash), `Crash(Ball, Gate)`, `RespawnBall` override (wait, then the right end), `EndGame`, `ResetArena`; game-state class `BP_GC_GS`, controller `BP_GC_PC`, pawn `BP_Character` |
| `BP_GC_GS` | `BP_Minigame_GS` | Replicated: `GateIndex`, `NextFromCastle` (bool), `bGold` |
| `BP_GC_PC` | `BP_Minigame_PC` | Movement defaults; `bUseHudFrame` on, feeds the frame in `FeedHud`; creates `WBP_GC_HUD` |
| `BP_GC_Frame` | Actor, replicated, spawned per gate | Expose on spawn: `GateIndex`, `Pattern`, `bMirror`, `Dir`, `ShowAt`, `bGold`. Replicated `Left` (places per opening), `ReservedBy` (per opening, player states). Every machine builds the wall from segment meshes and poses it from the server clock. **No collision at all.** A world-space number widget over each opening; the portcullis drops on every machine when its `Left` is 0 and nothing is reserved |
| `WBP_GC_HUD` | UserWidget | Only the GATE COMING arrow (24 December 2026) |
| `WBP_GC_Number` | UserWidget | The number over an opening (world space) |
| `DA_MG_GateCrashers` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The game needs no ball subclass: everything it tracks per ball (`Reserved`, `CrossedGate`) lives in maps on the game mode, host only.

Shared pieces used (see the [playbook](README.md#shared-pieces)); build them as their specs describe if they aren't there yet:

- **Head-count scaling** ([high-and-dry.md](high-and-dry.md#blueprints)): `PlayersAtStart` and `ScaleCount` for places per gate.
- **Fun log** ([lightning-rod.md](lightning-rod.md#blueprints)). Events: `score`, `lead`, `gate` (value = places), `reserve` (value = gate), `pass` (value = gate), `crash` (value = gate), `unused` (places left when a gate finishes), `window` (a pass through a window).
- **Per-player pop**, for "+1 THROUGH!", "+2 GOLD!", "CRASHED!".

## Networking

### Second editor pass installed on 22 December

On 23 December the fixed 200 ms below became 50 ms plus the slowest player's measured delay. This rule supersedes the initial lag plan below. The host keeps 12 samples per player. For remote players it subtracts half the engine-measured ping, limited to 0 to 200 ms, from receipt time. Local players have zero delay. Sample times stay in order. The referee interpolates all balls and the gate at a common instant 200 ms behind server time. Only server-side pawn transforms enter the history. No player supplies a separate timestamp, position or verdict. This estimates move age and cannot correct a frozen connection or an error in clock synchronisation.

An opening becomes eligible at the later of entering its width and reaching 510 cm from the plane. The earliest estimated entry wins a free place. Late movement packets can still affect that estimate. Equal entry times are shuffled. Process departures before contacts at the same instant, keeping waiters eligible until they leave. A failed height check refunds a place for later contacts only. Zero available with an outstanding claim reads HELD. The holder sees a green tick. The bars drop only once no holder remains. Drain the last delayed sweep before replacing a gate.

Remember the crash gate and source end until the ball returns. A voluntary fall uses the gate at the fall. Ignore the impact gate, clear movement history, and test later gates normally when at least 1100 cm of approach remains. Otherwise exempt the already passed or too-close plane. Pick a free spot from 24 shuffled positions at that end, retrying if blocked. Recount before each preview, check again on release and refresh both bridge width and frame geometry.

### Original plan


- **The gate is a judgement plane, never collision.** Its pose comes from `ShowAt` and the server clock on every machine. The host alone decides reserve, pass and crash, by position on a 0.05 s timer.
- **Lag:** at 150 ms the host's copy of a client ball is roughly half a ping behind the client's own view; at a closing speed of up to 1400 that is about 100. So the place is decided at `ReserveDist` (510), not at contact, and the number the client sees drops at that moment. A client that sees "1" and lines up in time learns it is in, or that someone else took the place, before the gate reaches it.
- **Window height** is judged by the host with `WindowSlack` (25), since the window's height band lasts about 1 s of a jump and half a ping is about 75 ms. If the network test finds windows unfair to clients, move the height check to the owning machine (the owner-judged result, `ReportResult`, first specified for Roll Up, Roll Up).
- **Crashes** use `LaunchCharacter` through the shared path, so `TrustUntil` covers them. Moat returns teleport the ball: set `TrustUntil` there too. Count corrections at 150 ms during crashes and returns.
- `Left` and `ReservedBy` replicate on each frame; call `ForceNetUpdate` on the frame after each change. Scores replicate through the Score module.

## UI

**Definition:**

- `DisplayName` GATE CRASHERS.
- `Tagline` "Pick a gate".
- `HowToPlay` "Get through before it fills!" (28 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` castle blue (0.2, 0.4, 0.9).
- `Icon`: a portcullis arch with a "3" over it.

**How-to card:** the shared card, with jump and boost rows. Under the line, a `WBP_PromptLine`: "Arches: roll. Windows: {jump}".

**HUD as built (23 December 2026):** on the shared [HUD frame](../minigame-framework.md#hud-frame). Tested by script only, 24 December 2026: a full round with host and one client at no lag and at 150 ms, a showdown, a Cookie Grab trip and back to the lobby in mid round. No errors. One player leaving while others play on was not checked. Captures in `Saved/HUD/games/GateCrashers/`, sheet `Saved/HUD/games/elimination/sheet_new_three.jpg`.

Open: GOLD GATES! and LAST GATE! sit over the numbers on the gate that has just appeared for about 1.6 s, just when players pick an opening.

- Meter to the next gate with the tag "GATE n OF 9", gold with "X2" when it pays double. None after gate nine opens.
- Alerts, yours only: THROUGH!, GOLD GATE! or why you crashed (replicated `CueWord`). Shouts: GOLD GATES!, LAST GATE!
- `WBP_GC_HUD` keeps only the GATE COMING arrow, bottom left. It shows from the moment a gate shows until it passes you, and points at that gate (24 December 2026).

**First HUD design (replaced by the above):**

- **Gate counter**, top centre under the clock: a `WBP_Pill` "GATE 4 OF 9"; gold with a "x2" `WBP_Badge` for gold gates.
- **Next gate's end:** a pill under it with an arrow glyph pointing at the end the next gate comes from ("FROM THE CASTLE"), shown from the moment a gate finishes until the next one shows. The glyph is `T_UI_ArrowGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Numbers over openings** (`WBP_GC_Number`, world space, facing the balls, 120 tall): white with a dark purple outline. At 0 it becomes a red cross `WBP_Badge` and the portcullis drops: the shut state changes shape as well as colour.
- **Your place:** when your ball is reserved, a tick `WBP_Badge` in your colour appears over that opening on your screen only, so you know you're in before you reach it.
- **Openings** have glowing rims (`MI_Kit_Sun`): bright means "go here". The gate's own body has a strong red-orange trim: it is the hazard and it is always moving before it reaches you.
- **Numbers over balls:** a white "+1" or a gold "+2" rises over a ball that passes.

**Per-player pops:**

- "+1 THROUGH!" (white), "+2 GOLD!" (gold).
- "CRASHED!" (red).

**Shouts** (one at a time, so only for global moments): "GOLD GATES!" when gate 7 shows, "LAST GATE!" when gate 9 shows.

**Camera:** the default follow camera. A crashed ball gets a short shake.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/castle.py`; import with `Tools/gate_crashers_import.py`; map with `Tools/gate_crashers_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Castle_BridgeDeck` | 4 m along X, 12 m wide, plank deck on two heavy beams, iron straps. Scaled 0.667 on Y for the narrow bridge. Origin at the centre of the top | `Wood` (`MI_Kit_DockWood`), `WoodLight` (`MI_Kit_DockWoodLight`), `Frame` (`MI_Kit_DockWoodDark`), `Iron` (`MI_Kit_Iron`) | One flat box |
| `SM_Castle_Parapet` | 4 m along X, 0.6 m high, 0.4 m thick, chunky blocks. Origin at the bottom centre | `Stone` (`MI_Kit_CastleStone`), `StoneDark` (`MI_Kit_CastleStoneDark`) | One box |
| `SM_Castle_Gatehouse` | 16 m wide, 12 m tall: two round towers with slate cones and an arch 13 m wide and 6 m tall. Origin at the deck centre under the arch | `Stone`, `StoneDark`, `Roof` (`MI_Kit_CastleRoof`), `Banner` (`MI_Kit_DuelBlue`) | None (invisible walls) |
| `SM_Castle_Barbican` | The gatehouse's smaller twin, 14 m wide, 10 m tall, red banners. Origin as above | `Stone`, `StoneDark`, `Roof`, `Banner` (`MI_Kit_DuelRed`) | None |
| `SM_Castle_FrameWall` | Gate wall segment, 1 m wide, 5 m tall, 0.6 m thick, timber band at 1 m and 3.5 m. Origin at the bottom centre | `Stone`, `Trim` (`MI_Kit_CastleTrim`), `Wood` | **None** |
| `SM_Castle_FrameArch` | Arch segment: 2 m opening, 2.5 m clear, glowing rim, wall above to 5 m. Origin at the bottom centre | `Stone`, `Trim`, `Rim` (`MI_Kit_Sun`) | **None** |
| `SM_Castle_FrameWindow` | Window segment: 1.6 m opening from 1.4 m to 3.6 m, glowing rim, wall below and above to 5 m. Origin at the bottom centre | `Stone`, `Trim`, `Rim` | **None** |
| `SM_Castle_FrameCap` | Crenellated cap, 1 m wide, 0.6 m tall. Origin at its base centre | `Stone`, `Trim` | None |
| `SM_Castle_PortcullisArch`, `SM_Castle_PortcullisWindow` | Iron grid with spiked bottom, 2 x 2.5 m and 1.6 x 2.2 m. Origin at the bottom centre | `Iron` | None |
| `SM_Castle_Moat` | Water, 60 x 40 m, faceted ripples. Origin at the centre | `Water` (`MI_Kit_CastleMoat`) | None |
| `SM_Castle_Bank` | Grass bank along the moat's outer edge, 40 m long, 4 m tall, reeds at the foot. Origin at the water line | `Grass` (`MI_Kit_IslandGrass`), `GrassSide` (`MI_Kit_IslandGrassDark`) | None |
| `SM_Castle_Curtain` | Curtain wall, 20 m long, 9 m tall, crenellated, leading off from the gatehouse. Origin at the foot centre | `Stone`, `StoneDark` | None |
| `SM_Castle_Tower` | Round tower, 6 m across, 15 m tall, slate cone. Origin at the foot | `Stone`, `StoneDark`, `Roof`, `Banner` | None |
| `SM_Castle_Chain` | Drawbridge chain, 10 m, big links. Origin at its top end | `Iron` | None |

Gold gates swap `Trim` to `MI_Kit_Gold` on every segment of that frame. Numbers are widgets, not meshes, because they change.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_CastleStone` | Pale warm grey (0.68, 0.64, 0.58) | `Variation` 0.15, `VariationScale` 120 |
| `MI_Kit_CastleStoneDark` | (0.38, 0.35, 0.33) | Emissive 0.1 on the shaded towers |
| `MI_Kit_CastleRoof` | Slate blue (0.2, 0.28, 0.45) | |
| `MI_Kit_CastleTrim` | Red orange (0.9, 0.25, 0.08) | The hazard edge on every gate |
| `MI_Kit_CastleMoat` | Green teal (0.08, 0.32, 0.3) | Roughness 0.4 |

**Scenery (23 December 2026):** the moat, curtain walls, banks, trees and light on the map now come from `Tools/gate_crashers_layout.py`; see the [scenery notes](#scenery-23-december-2026-tested-by-script-only). `SM_GC_Moat`, `SM_GC_Curtain` and `SM_GC_Bank` are only in the gallery.

**Map** (`Tools/gate_crashers_build.py`, safe to rerun):

- deck pieces for both widths tagged `NoExtension` / `Extension`, parapets, a `BP_ArenaExtension` with `MinPlayers` 7;
- both gatehouses, chains, curtain walls and towers along the moat, banks, the moat;
- invisible walls in the arches, the raised fall zone, 12 spawn markers in the middle and six at each end;
- `Patterns` written to the game mode's defaults for both widths;
- a clear afternoon sky, sun across the bridge so the gate's face is lit when it comes from either end.

Add a `Gallery/Castle` group to `KitGallery`, including one gate built from the segments.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Castle_Fanfare` | New, about 1 s, two short trumpet notes | A gate shows. It is the warning and must be heard |
| `S_Castle_Grind` | New, 3 s loop | A gate moving: stone and chain, louder as it nears your ball |
| `S_Castle_Through` | New | A pass: a bright chime, higher on gold gates |
| `S_Castle_Clang` | New | A portcullis dropping shut |
| `S_Castle_Crash` | New | Hitting the gate: a heavy thud |
| `S_Castle_Ambient` | New, 20 s loop | Flags, birds, water lapping |
| `S_Music_Castle`, `S_Music_CastleIntense` | New, 38 s loops | Music; intense from gate 7 (45 s) |
| `S_Splash` | Existing | Landing in the moat |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_castle_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Each gate is a choice: players read the numbers and spread to different openings rather than all piling into the nearest.
2. Players who crash know why (the opening was full, they jumped under an arch, they were bumped), never "it just hit me".
3. It feels different from High and Dry and Up and Away: a run at a moving wall, not a fight over a fixed perch or seat.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Crash share per gate, against 1 minus its fraction | Within 15 points | Far above: places go unused (see next row). Far below: hardly anyone crashes; lower `GateFractions` |
| Places unused when a gate finishes | Under 20% | Over 40%: balls can't reach or read the openings. Raise `ShowLead` or `TravelSeconds` |
| Passes through windows | 15% to 50% | Under 10%: windows are pointless; raise `WindowShare`. Over 60%: arches are too hard |
| Leader after gate 7 still wins | Under 60% of rounds | Over 75%: raise `PayGold` |
| Leader changes per round | 2 or more | Under 2 |

**Lazy tests:**

- STAND STILL in the middle: the gate reaches it last, after the places are taken. It must finish last.
- WANDER must finish below anyone lining up.
- Holding jump crashes at arches and passes only windows it happens to meet: it mustn't win.
- Holding boost mustn't win.
- Hugging the parapet: openings are at least 100 in from the edge, so it must crash every gate.

**Kill criteria:** after two rounds of tuning (`TravelSeconds` 4.5 to 7, `GateFractions`), either players can't say why they crashed, or in a playlist with High and Dry and Up and Away Richard can't say how it differs. Then drop it, as the ideas doc says.

**Script scenario:** `Tools/mp_test/gate_crashers_gate.py`, with 3 windows. Add a dev-only Tune variable `ForcePattern` (-1 off) so a scenario can choose the pattern.

1. Force a pattern with one arch and one window, with places 1 and 1.
2. Line the host and client 1 up on the arch, client 1 nearer the gate. Put client 2 under the window and make it jump as the gate arrives.
3. Check:
   - client 1 passed and the host crashed on every machine (first reserved wins);
   - client 2 passed through the window;
   - the arch's number reached 0 and its portcullis dropped on every machine;
   - the host is back at the right end 2 s later.
4. Repeat at 150 ms of lag. Count `Server: Error for` lines during the crash and the return (the pass mark is 0), and record how many window jumps from a client the host judges as passes out of ten.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Gate Crashers to the board with Tools/board.py (status Ready to build, priority High,
pitch "Pick a gate"). In its body link docs/minigames/gate-crashers.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Gate Crashers grey-box from docs/minigames/gate-crashers.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("GateCrashers", "GATE CRASHERS", modules ["Score", "Timer"]).
- Build the bridge only from engine cubes and existing kit pieces at the sizes in the Arena section (the
  deck from SM_Dock_Deck tiles or scaled cubes, cube parapets and gatehouse blocks, a plane for the moat),
  with invisible walls, the raised fall zone and the spawn markers, from a rerunnable
  Tools/gate_crashers_build.py that also writes Patterns for both widths.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_GC_GS,
  BP_GC_PC and BP_GC_Frame (cube segments, with no collision at all, and text render numbers).
- It needs head-count scaling from docs/minigames/high-and-dry.md and the fun log and per-player pop from
  docs/minigames/lightning-rod.md. Build any that aren't there yet as those specs describe.
- Use only the shared HUD plus plain text for the gate counter for now.
- Fill DA_MG_GateCrashers and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Stop there if it fails. Save as you go. Restart the
editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Gate Crashers (docs/minigames/gate-crashers.md, Networking and Fun test sections). Write
Tools/mp_test/gate_crashers_gate.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every reserve, pass, crash and return from the client side as well as the host, and how often a
client's window jump is judged a pass. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Gate Crashers HUD from the UI section of docs/minigames/gate-crashers.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the gate counter,
next-gate arrow, the numbers over openings (open, your place, shut) and the reserved tick, shown over a
screenshot of the grey-box at 8 balls as a gate approaches, and stop for me to pick.
After I pick: build WBP_GC_HUD and WBP_GC_Number from WBP_Pill, WBP_Badge and WBP_PromptLine (no new
texture per colour), draw T_UI_ArrowGlyph with Tools/action_icons.py, and the numbers over balls and the
pops. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Gate Crashers art from the Art section of docs/minigames/gate-crashers.md, following
docs/art-kit.md. Write Tools/blender/assets/castle.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, collision only where listed: the gate segments have none), build it with build_kit.py,
import with a new Tools/gate_crashers_import.py (Nanite off, materials from manifest.json, create the listed
MI_Kit_ instances after checking the names are free), and add a Gallery/Castle group to KitGallery with one
gate assembled from the segments. Show me captures of each piece in the lit gallery and stop for my review
before placing anything. After I approve, switch Tools/gate_crashers_build.py and BP_GC_Frame from grey-box
to the real pieces, set the sky and lighting, and check the intro sweep with captures along its path.
```

**Stage 5: sound**

```
Make the Gate Crashers sounds from the Sound section of docs/minigames/gate-crashers.md with a new
Tools/audio/make_castle_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the fanfare when a gate shows, the grind loop louder as the gate nears each player's ball, the
pass chime (higher on gold), the portcullis clang, the crash, the ambient loop, and the intense music from
gate 7. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Gate Crashers has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [x] Grey-box playable; gates are judgement planes with no collision
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from crashes or returns; window passes from a client recorded
- [x] HUD mock-up picked; HUD, opening numbers, reserved tick and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- Should a reserved ball be safe from bumps (it keeps its place even if knocked out of the opening at the last moment)? This spec gives the place back, so bumping in the opening matters.
- Should windows pay more than arches? They are harder; equal pay and equal share is the starting point.
- Does the Score module share places on a tie?

## Playtest notes

### Playtest fixes, 24 December 2026, quick check by script only

Long tests pending (list: `Saved/playtest24/gate-crashers/pending-tests.md`). Richard's playtest: after a fall you came back far from the next gate, and others worked out the next side and were in it before you.

Cause: the ends alternated, the arrow named the next one, and places could be taken while the gate stood still. After a late crash you came back at the far end.

Now the end is random, places open when the gate moves, the warning is 1.6 s, and you come back in the middle.

- **Checked in the engine:** 890 draws gave the castle 51% of the time and a longest run of four. Whole rounds with 2 players (no lag) and 3 players (150 ms one way) reached results with every machine agreeing. No screen, arrow, fanfare or meter gave a gate away early, and no place went before the gate moved. Crash to back took 3.5 to 4.2 s, always in the middle and before the next gate moved. The camera was 0 degrees off after 18 returns.
- **One moment for everybody:** by the host's clock, clients showed a gate between 0.05 s early and 0.04 s late, the host up to 0.07 s late. Each machine goes by `GateNow` on `BP_GC_Frame`: the server clock plus half the ping, chosen once a gate while it is hidden. In the first seconds after joining the engine's own clock is up to 80 ms out; the briefing covers that.
- **Weak spot:** a ball that crashes in the last quarter of the bridge, on a client at 150 ms one way, has 10 to 12 m to line up at the next gate on its own screen. The host gave it a place in at least eight of nine tries, but the scripted player only jumped in time in 3 of 5, and in 3 of 4 after `ReturnPush` went from 500 to 250. With no lag it got through both times.
- **Model only:** a player who just reacts wins 0.96 to 1.00 of a fair share of places at 2 to 12 players (0.05 to 0.34 before, against rivals who knew the side). A crashed ball gets 0.78 to 0.91 of a fair share at the next gate (0.51 to 0.79 before). No bumps, no real people.
- **Not solved:** the leader at gate seven still usually wins (model 67 to 85%). Four in a row from one end happens in 42% of rounds.
- `NextFromCastle` and the 24 `GCSlot` markers are no longer used.

Learned: test bots that already know a rule hide its flaws. The 23 December bots all waited at the next end, so no test showed the far-end return or how little a new player could win. And time every machine by the host's clock: a client timed by its own looks punctual when it is late.

Files: `Saved/playtest24/gate-crashers/`. The older rebuild scripts in `Saved/new_games/gate-crashers/` would bring back the old rules.

### Review fixes, 23 December 2026, tested by script only

What changed, and why:

- **You can see your ball behind the gate.** The gate uses the shared [see-through window](../minigame-framework.md#see-through-window). It opens for solid wall and a dropped portcullis, stays shut while the ball is in plain sight through an open arch or window, and shuts when the gate has gone.
- **The gate looks like a gate:** dark timber with iron straps, an orange edge, and a gold version for gates 7 to 9, instead of the same stone as the towers. The towers stand on the ground.
- **Crashing isn't a spiral any more.** You come back on the next gate's side (rule 5).
- **The word matches the reason.** "BUMPED OUT!" now needs a place you had and lost.
- **A crash always ends in the water.** A ball beside the parapet could catch on it and vanish on the bridge. The splash shows on every machine.
- **Verdicts come sooner on a good connection.** The host judges 0.05 s plus the slowest player's delay behind the gate, not always 0.2 s.
- **HUD:** NEXT GATE arrow that points the right way on your screen, and "GOLD GATES!" and "LAST GATE!" as large callouts. The cross badge showed as a white square; fixed.

**Comebacks.** Share of gates passed right after a pass and right after a crash:

| Balls | Before: after a pass / after a crash | After: after a pass / after a crash | Lead changes a round, before / after | Gate-seven leader won, before / after |
|---|---|---|---|---|
| 2 | 22 of 26 / 1 of 22 (3 rounds) | 19 of 36 / 13 of 28 (4 rounds) | 0.0 / 1.5 | 3 of 3 / 2 of 4 |
| 3 | 30 of 39 / 6 of 33 (3 rounds) | 20 of 47 / 23 of 49 (4 rounds) | 0.3 / 0.5 | 3 of 3 / 3 of 4 |
| 4 | 35 of 51 / 10 of 45 (3 rounds) | 37 of 75 / 28 of 85 (5 rounds) | 0.7 / 1.2 | 3 of 3 / 5 of 5 |
| 6 | 37 of 49 / 9 of 47 (2 rounds) | 26 of 50 / 18 of 46 (2 rounds) | 0.0 / 1.5 | 2 of 2 / 0 of 2 |
| 3 or more | 102 of 139 (73%) / 25 of 125 (20%) | 83 of 172 (48%) / 69 of 180 (38%) | 0.4 / 1.0 | 8 of 8 / 8 of 11 |

The scripted players waited in a different place in the two sets (each set where it suits that version) and moved more smoothly in the second, so this is not a pure like-for-like test. With the same waiting place as before, 3 or more balls gave 89 of 187 (47%) after a pass and 74 of 205 (36%) after a crash. The spec's targets of two lead changes and under 60% wins for the gate-seven leader are **still missed**. "Won" counts a tie for first.

**Corrections** (separate incidents, raw lines in brackets), about 30 frames a second, 20 with six balls:

| Balls | 0 ms | 50 ms | 150 ms |
|---|---|---|---|
| 2 | 0 to 1 (0 to 2) | 1 (7) | 1 (11) |
| 3 | 1 to 2 (1 to 3) | 1 (7) | 2 (11) |
| 4 | 2 to 6 (2 to 6) | 7 (32) | 9 (55) |
| 6 | 5 to 16 (6 to 19) | not run | not run |

Twelve balls finished all nine gates at 0 ms. That computer managed 8 frames a second with four copies of the game, so its corrections say nothing about real play. Twelve under lag needs real machines.

Across eleven rounds with 3 to 6 balls: 17 of 202 places went unused (8%), 61 of 185 passes were through windows (33%), and crashes by gate were 25, 48, 45, 52, 48, 55, 66, 70 and 70%. Most crashes read "FULL!" (165 of 211).

The forced, return, rules, edge, still, jump, bump-out, leave and rematch tests pass on the final build. A ball that only hugs the edge passed 0 of 9 gates, one standing still 1 of 9, one that keeps jumping 1 of 9. One forced showdown and one forced board trip also paid out and moved on correctly, with 3 and 2 players.

**For Richard:** should every gate always have two openings with room, or should the game need three players? With two players one passes and one crashes at almost every gate. Should the last gate be worth more, as leaders at gate seven still tend to win?

Rebuild notes: `Saved/new_games/gate-crashers/install.py`, then the steps in `opus-review/apply.py`.

### Leaving mid-round, 23 December 2026, tested by script only

Leaving about 0.1 s before a gate was due logged 57 Blueprint errors, because `GateTick` spawned the gate after its frame had gone. `CheckGate` now stops `GateTick` when the frame is gone. Host and one client, six ways of leaving: 0 errors after. Counts and scripts: `Saved/new_games/red-rag-rodeo/opus-review/leave-map-fix.md`.

### Scenery, 23 December 2026, tested by script only

A blue castle stands at one end and a red barbican at the other, with grassy banks, low bank walls, cottages and pale hills between. Rules, tuning, HUD and collision are unchanged.

![In-game against the concept](../../Saved/new_games/gate-crashers/environment/after/compare_ingame.png)

**Where it lives**

- `Tools/gate_crashers_layout.py`: data only, 235 placements and the light values. Edit this to move something.
- `Tools/gate_crashers_build.py`: `scenery()` places the rows (tag `GC_Env`, folder `Castle/Env`, no collision) and `light()` sets the sun, fill, sky light and fog.
- `Tools/gate_crashers_import.py`: `import_env()` brings in 11 `SM_GCE_` meshes and 10 colours; `env_gallery()` rebuilds `Gallery/CastleEnv`.

**Passed**

- The build script recreates the dressed map: all 235 scenery rows match. The only other changes are four light and fog actors and blue banners on two castle towers.
- Host and one client played all nine gates, 12 to 1, with one correction incident (0 to 1 before) and no Blueprint errors.
- Crashed client returned on the next gate's side. The see-through window opened in the solid wall and in a dropped portcullis.
- Host and client had the same 316 actors with two players and with seven. No scenery collides.
- The camera stayed 841 to 943 from the ball at the bridge corners. The intro sweep misses the towers.
- Open arches stand out from the timber by 7.0 to 1 looking at the castle and 4.6 to 1 looking at the barbican (one spot each, standard bridge).

**Not checked:** lag, 12 players, a full round on the wide bridge (only part-rounds with seven), showdowns, the board, contrast at other gate layouts, hand play.

**Size:** no new textures. The 11 new meshes are 1.3 MB on disk; the 24 library props new to this map are 2.4 MB.

**Learned**

- Whatever shows through an opening must be pale and plain. Court, gravel and far stone glow slightly, so shade never makes an opening dark.
- The play camera sees only about 10 degrees above level. Landmarks go beside the gate, not above it.
- Judge light in a play capture. Editor scene captures miss the sky light and show black shadows.
- The shared shading tints shade purple. Sandier stone and a warmer sun counter it without touching the shared material.

### First builds, 22 December 2026 (older results)

22 December 2026, tested by script only. The first editor turn compiled six Blueprints with empty diagnostic lists. No blanket claim about runtime warnings.

The retained pose.json records X 684.38 on the host and 683.70 on each client. The recorded visible components matched their local plane with collision disabled in that sample. A single frame is reused. Staging uses three staggered rows of four. The bridge has two openings narrow and three wide. CrashSide was raised to 1050. The owner tick in the first version used the ball colour. The first gold screenshot was taken between gates and does not show the gold wall.

The two-window round at zero lag and four-window round at 150 ms one way reached results with idle players and zero scores. The four-window log had six startup corrections. Neither measured gameplay interval logged corrections. This does not test active competition or completed tie dice. One forced three-window trial per lag confirmed the first arch claimant, a window pass and a host return. Zero corrections applies only inside those intervals. An initial twelve-ball run has three completed gate records. The wide retest saved 70 bridge pieces with 50 enabled. Neither proves completion with twelve players.

The rules sequence recorded four score checks. Gate five had no reservation for player 1585. The log shows a 2057 cm staging correction while the previous crash was still in progress. This supports a staging failure but does not establish the player's contact Y or a bad jump threshold. A forced restart cleared scores and Held and a disconnect left two players. Injected scores gave 10, 7 and 5 in showdown. The recorded board travel at 07.25.29 and 07.25.55 went through Board_MagmaFoundry and returned to round two.

### Second editor results, tested by script only

See Tools/mp_test/gate_crashers.py and the dated traces in Saved/new_games/gate-crashers. Each of ten forced three-window approaches at 0, 50 and 150 ms one way used the owning client's visible plane and reservation as jump cues. Window hits were 10/10 at each lag. The earlier arch entrant alternated between the host and a client and got the place every time. There were no correction lines inside the settled trial intervals. These are offset starts, so they cannot establish fairness in simultaneous lateral entries or at marginal heights.

A separate forced gate-four miss followed by normal client steering, reservation and jumping scored on gate five at all three lags. The first 150 ms attempt timed out waiting for a grounded pawn. The first zero-lag attempt saw a pawn from gate three that had yet to be removed. The test now checks the impact gate and replacement. A forced restart series at six, seven and six players changed the frame revision from 1 to 2 to 3, the lane count from 2 to 3 to 2, and the collision and place counts on all three machines.

Five rounds used scripted steering, braking and jumps on each owning machine. Three players ran at 0, 50 and 150 ms, four at 50 and 150 ms. This is a preliminary comparison. The spec still calls for a human host.

| Measure | Result | Target |
|---|---|---|
| Crashes by gate, % | 35, 29, 41, 35, 41, 59, 59, 71, 71 | Within 15 percentage points on all nine |
| Unused places | 1/78 (1.3%) | Below 20% |
| Windows | 29/77 passes (38%) | 15 to 50% |
| Gate-seven leader among final top scorers | 5/5, including ties before dice | Missed, under 60% |
| Changes between sole leaders, ignoring ties | 0.8 per round | Missed, at least two |

Two players finished 12 to 1 at zero lag. Twelve balls (four windows with two extra local seats each) completed all 108 outcomes at both lags. At zero lag 52 of 55 places were used with 16 window passes. At 150 ms it was 50 of 55 with 13 windows. Gate two had seven crashes both times, 28 percentage points above target. Each run checked gold score increments and replicated results. No completed tie dice test.

Movement remains a concern. In 65 seconds of rolling without gates at 150 ms there were zero correction lines with three players and 252 with twelve. Active rounds including the results transition logged 13 and 1,408 respectively. Of the latter, 523 followed a crash and 252 followed a return within 800 ms, counting whichever event came last across all players. This is timing, not proof of cause. The four-player 150 ms run logged 59, including one after a crash and five after returns. At zero lag twelve logged 359. Ordinary rolling does not reproduce the steering, jumps or crowding of active play.

The live HUD moves the gate label from the chosen central mock-up to the lower left and hides it near projected numbers. The second capture set shows a green tick, HELD, rounded arches, a blue sky and broader gold panels from gate seven. The moving wall still uses solid masonry between openings, with grilles only where places close. Close shots can crop the wall after the choice. Captures used two windows outside measured runs.

Three forced client sequences finished all nine gates. The first attempts expected a jump at 300 cm to fail an arch, but the client scored. Starting at 470 cm instead put the centre about 274 cm above the deck at contact and produced ROLL UNDER! A low window attempt produced JUMP HIGHER! A miss, successful window jump, forced fall, return and three double payouts followed. Moving a holder out let another player score. Disconnecting a holder on gate two restored the place and two players finished. The release was forced by position, so it does not prove a real bump gives a clear explanation.

Two consecutive active rounds finished 4–5–8 and 5–9–3. With two active opponents the idle, wandering, jump, boost and edge players scored 0, 0, 0, 1 and 0 respectively. Each finished last. The edge player crashed nine times. These were individual runs using scripted inputs, not a guarantee across all layouts. All six final compiles returned empty diagnostic lists and the saved second-pass game logs contained no Accessed None. The definition remains disabled.

### What Richard should try

Play a crowded round with a remote client. Race for the last place from opposite sides, bump the holder out and ask both players what happened before explaining the rules. Try a late window jump immediately after a moat return. Watch for sudden position changes and compare the sound of a full opening with a missed jump. Check that both ends are readable before choosing, especially on the wide bridge. Try chasing the leader through gold gates and compare the experience with High and Dry and Up and Away. The comeback numbers and movement corrections need review before enabling. The two human kill criteria are still open.
