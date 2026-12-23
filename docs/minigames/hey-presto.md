# Hey Presto

**Status, 23 December 2026:** built in full, enabled 24 December 2026, tested by script only. The rules, scoring, HUD, effects and sound calls are in; sounds are unheard. Watched balls still jump after some swaps, and rarely your own ball does when it lands against another: see [Playtest notes](#playtest-notes). What was built is in [Rules as built](#rules-as-built-23-december-2026), which replaces the numbers further down. From [minigame-ideas.md](../minigame-ideas.md#10-hey-presto); [playbook](README.md).

**The swap is the risk.** Inheriting another ball's place and speed on a predicted character works, but not cleanly under lag.

## Rules as built, 23 December 2026

Sources, checks and the install script are in `Saved/new_games/hey-presto/offline/`. All numbers are variables on `BP_MG_HeyPresto_GM`, category `Tune`.

- **Groups.** Random pairs, with one trio if the count is odd. In a trio, A takes B's place, B takes C's, C takes A's. Partners last two swaps (`DealEvery`), then every swap from 45 s (`QuickFrom`).
- **Swaps** at 8, 16, 24, 30, 36, 42, 48, 52 and 56 s (`ZapTimes`).
- **Spotlight:** 2 points for being inside the ring at the zap, judged where you were before the swap (`MarkPay`, `MarkRadius` 120). One light for every three players.
- **Splash:** 2 points when the ball that took your place falls within 2 s (`PitPay`, `PitCredit`). That ball loses nothing (`bVictimPays` off).
- **Falling in alone** costs 1 (`FallCost`). Scores stop at 0 (`bAllowNegative` off). You come back after 2 s, at the return spot furthest from the other balls.
- **Partner missing** (fell too early): you stay where you are. If you were within 4 m of the water and rolling at it at 500 or more, you get your 2 points and are put on their last safe spot.
- **Joining:** you see the coming swap and are dealt in at the next deal. **Leaving:** the rest of the group swaps without you, then everyone is dealt again.
- **Camera:** fixed. The player can't turn it; up is always up the stage.
- **Timer:** `GateTick` is the only one. It stops when the round ends, and stops itself if the stage or game state has gone (leaving mid-round).
- **End:** Score module, "N points", shared places settled by the usual dice.
- **Screen:** the shared HUD frame through `FeedHud`; what it says is in [HUD as built](#hud-as-built-23-december-2026).
- **Drawn live** (`Tools/hey_presto_fx.py`): the ring of light, the teal to violet line between partners, the smoke puff. `BP_HP_Stage` holds every size and draws all of it on each machine; nothing of it replicates.
- **Tests:** `Tools/mp_test/hey_presto.py` has a case for each rule and for four lazy ways to play; `hey_presto_trip.py` does the showdown and the board trip; `hey_presto_set.py` rolls round the walls.

## At a glance

| | |
|---|---|
| Pitch | Every few seconds you swap places and speed with another ball, so leave them somewhere awful |
| Three words | Strand your partner |
| Format | Free-for-all, score at each swap, nobody goes out (a fall respawns) |
| Length | 60 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | S, apart from the swap. New: an owner-applied swap (a shared piece), a fixed stage camera |
| Modules | Score (`Unit` "points"), Timer (`Duration` 60) |
| Folder | `Content/BallMania/Minigames/HeyPresto` |
| Theme | A magician's stage: pale boards under a gold proscenium, red velvet curtains, a glass escape tank of water along the front, a giant wand overhead |

## Rules

1. Balls start spread over the stage (12 `BP_MinigameSpawn` markers), at least 300 from the tank and the trapdoors.
2. **Partners.** The host deals partners at the start of a cycle: random pairs, avoiding your last partner where it can. With an odd count, one group is a trio: A goes to B's place, B to C's, C to A's. Partners are kept for `DealEvery` (2) zaps, then re-dealt.
3. **The cycle:**
   - Hum: from the start of the cycle to the hold. The wand hums, rising in pitch, and a ribbon of sparkles links you to your partner.
   - Hold: a fixed `HoldSeconds` (1.0): the wand rises and a drum roll beats three times.
   - Zap, at `ZapAt`. The exact time is replicated when the cycle starts, so every machine knows it to the frame.
   - `CycleSeconds` is 8 s, 6 s from `MidAt` (25 s) and 4 s from `FastAt` (45 s). The first zap is at 8 s.
4. **The swap:** at the zap, each ball takes its partner's position and velocity, as they were at the zap on the partner's own machine. So a partner sprinting at the tank hands you the plunge.
5. **Scores at the zap**, judged from where each ball was at the zap on its own machine (see Networking):
   - **Spotlight:** a ball whose centre is within `MarkRadius` (150) of a spotlight's centre, on the stage, scores `MarkPay` (2).
   - **Splash:** a ball that falls into the water within `PitCredit` (2.0 s) of a zap scores `PitPay` (3) for its partner from that zap.
6. **Too early:** a ball that is already off the stage at the zap (centre past the stage edge or over a trapdoor and 50 below the stage top) isn't swapped. Its partner isn't swapped either. It falls, and nobody scores for it.
7. **Falling:** the tank and the trapdoors are water. A ball that falls in respawns on a free spot at the back of the stage after `RespawnSeconds` (2). A fall nobody caused costs only time.
8. **Spotlights:** `MarkCount` = ceil(players / 3) discs of light, each drifting round its own slow loop (120 cm a second), some loops passing near the tank and the trapdoors. Their positions come from the server clock, so they are the same on every machine.
9. **The last 15 s:** from `FastAt` (45 s) the cycle is 4 s and partners are re-dealt at every zap. Shout "QUICK CHANGE!"; the music switches to its intense version. The last zap is at 56 s: shout "FINAL PRESTO!". Splashes from it are still credited until 58. The Timer ends the game at 60.
10. **No finale camera.** The framework's finale freezes balls, which would stop the last plunges. The fixed stage camera already shows the whole stage.

**Changed from the ideas doc:**

- The hold is a **fixed 1 s countdown**, not a random hold. Chicken needs a moment you can judge, and a fixed, replicated zap time lets each owner judge it on its own machine.
- The orchestra pit became a **water tank**, plus two open trapdoors, because water reads as out (level-design colour language) and the trapdoors give hazards away from the front edge.
- Partners are re-dealt every two zaps until 45 s, then every zap, so you have time to learn who your partner is before it changes.
- A **fixed stage camera** replaces the follow camera, so a swap never moves the view and both ends of every swap are on screen.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the stage, the tank and the wand; the hum starts during the countdown, so it is learned before play |
| 0 to 8 s | Everyone finds their partner's ribbon and the spotlights. The first zap at 8 s teaches the rule: half the stage reappears somewhere else |
| 8 to 25 s | Two cycles of 8 s, same partners: learn to drift near the tank before the zap, and to keep your partner's spot in mind |
| 25 to 45 s | 6 s cycles, re-dealt every two. Bluffs: a ball fakes a plunge and pulls back |
| 45 s | "QUICK CHANGE!" 4 s cycles, re-dealt each zap; intense music |
| 56 s | "FINAL PRESTO!" The last zap |
| 60 s | Results by points |

## Tuning

All on `BP_MG_HeyPresto_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `CycleSeconds` (start) | 8 s | More time to set up a plunge | More zaps |
| `MidAt`, `FastAt` | 25, 45 | | |
| `HoldSeconds` | 1.0 s | A longer, more readable countdown | Less warning |
| `DealEvery` | 2 | Learn your partner longer | More shuffling |
| `MarkPay` | 2 | Make spotlights the safe living | Push everyone at the tank |
| `MarkRadius` | 150 | Easier spotlights | Harder |
| `MarkCount` per player | 1 per 3 | More spotlight scores | Fewer |
| `PitPay` | 3 | Make plunges the main play | Calm it |
| `PitCredit` | 2.0 s | Credit slower falls | Only instant plunges |
| `RespawnSeconds` | 2 | A bigger cost for falling | Quicker return |
| `SwapHide` | 0.4 s | Hide more lag | Snappier |
| `SnapTimeout` | 0.6 s | Wait longer for a slow client's snapshot | Fall back to the host's view sooner |
| `ExtrapMax` | 0.4 s | | |

## Player counts

| Players | Groups | Spotlights | Stage | Notes |
|---|---|---|---|---|
| 2 | 1 pair, always the same | 1 | Narrow (36 m) | A pure game of chicken: both know the swap is coming and who with. No AI |
| 3 to 4 | 1 trio, or 2 pairs | 1 to 2 | Narrow | A trio at 3: you get B's place but C gets yours |
| 5 to 8 | 2 to 4 pairs, or one trio | 2 to 3 | Narrow | Several swaps at once: the stage reshuffles |
| 9 to 12 | 4 to 6 pairs, or one trio | 3 to 4 | Wide (48 m, wings by `BP_ArenaExtension`, `MinPlayers` 9) | The camera pulls back; the ring under your ball matters |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_HP_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 750 | A ball at 750 needs about 300 to stop, so a swap within 300 of the water at speed is a plunge |
| `JumpZ` | 0 (keep 700) | Hop a trapdoor; a jump at the zap hands your partner a mid-air start |
| `bCanBoost` | on, "BOOST" | A boost toward the water just before the zap is the big play |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0. The controller overrides `ChooseView` for the fixed stage camera (see UI).

## Arena

**As built, 23 December 2026, tested by script only (one and two players, no lag).** This replaces the 36 m design below.

- The stage is 20 x 13 m for every player count, with a bowed front, cut back corners, a water pit 1 m down and two octagonal trapdoors.
- Every size is in `Tools/hey_presto_layout.json`. Rebuild the map with `Tools/hey_presto_build.py`; it leaves the outliner folder `Stage/Game` to the rules.
- Names, tags and sizes for the rules are in `Saved/new_games/hey-presto/environment/handover.md`. The comparison with the concept is `compare-engine.png` beside it.
- Wings to 28 m exist as an option, seen only in Blender.

### First design, not built

Units are cm, relative to the stage top (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the stage centre. The audience is at -Y. No `ViewScale` change: the game uses its own camera.

```
          top view (not to scale)
   +--------------- back curtain, y +1100 --------------+
   |  wing   |                                 |  wing   |   wings: x 1800 to 2400 each side,
   | (9-12)  |   o trapdoor        trapdoor o  | (9-12)  |   open for 9 to 12
   |         |   (-1000, 200)   (1000, 200)    |         |
   |         |         spotlights drift        |         |
   |         |                                 |         |
   +---------+---- stage front edge, y -1100 --+---------+
   |  ~~~~~~~~~~~~~~ WATER TANK, 600 deep ~~~~~~~~~~~~~~~ |   water surface 200 below the stage
   +------------ glass front, y -1700 -------------------+
                 audience seats; camera above them
```

- **Stage:** 3600 wide (x -1800 to 1800), 2200 deep (y -1100 to 1100), flat pale boards.
  - Back and sides closed by curtains with invisible Pawn-only walls (800 high) in front of them.
  - The wings (600 more each side) open for 9 to 12: the side walls are tagged `NoExtensionWall`, the wings' floors `Extension`, and their outer walls `ExtensionWall`.
- **Water tank** along the whole front: from the stage edge (y -1100) to a glass front at y -1700, water surface 200 below the stage top.
  - A fall zone sits 100 under the water surface.
  - An invisible Pawn-only wall over the glass front (800 high) stops a ball skipping across the tank.
- **Trapdoors:** two round holes, 300 across, at (-1000, 200) and (1000, 200), with glowing rims, open all game. Water below, the same fall zone.
- **Spotlights:** `BP_HP_Mark` actors, each on a closed loop of 2000 to 3000 path length. At least one loop passes within 300 of the tank edge and one within 300 of a trapdoor.
- **Respawn spots:** 12 along the back curtain (y 900), 250 apart.
- **Spawn markers:** spread over the middle of the stage, at least 300 from the tank and the trapdoors, 92 above the stage.
- **Camera space:** the proscenium arch is wider and taller than the camera's view (44 m by 16 m), and nothing stands between the camera and the stage.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_HeyPresto_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `bSwapTestOnly` (stage 1 test: zaps every 4 s, no scoring, no stage needed); `Groups` (array of 2 or 3 player states), `ZapId`, `Snaps` (map ball to snapshot: location, velocity, off-stage flag), `LastZap` (map ball to partner and time, for splash credit); `StartCycle`, `Deal`, `CollectSnaps` (at `ZapAt` + `SnapTimeout`, or as soon as a group is complete), `JudgeZap`, `SendSwaps`, `PlayerFell` override (splash credit, respawn at the back), `ResetArena`; game-state class `BP_HP_GS`, controller `BP_HP_PC`, pawn `BP_HP_Ball` |
| `BP_HP_GS` | `BP_Minigame_GS` | Replicated: `ZapAt` (server time), `ZapId`, `CycleStart`, `Groups` (array of structs of 2 or 3 player states) |
| `BP_HP_PC` | `BP_Minigame_PC` | Movement defaults; fixed stage camera (`ChooseView`); in its tick on the owning machine, at `ZapAt` takes the snapshot and calls `Server_ZapSnap`; `Client_ApplySwap`; creates `WBP_HP_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_HP_Ball` | `BP_Character` | `PrestoHide(Seconds)` (local: hide, puff, reappear); the partner ribbon (local, from `Groups`) |
| `BP_HP_Mark` | Actor, placed, not replicated | A spline loop; every machine places the disc and a spot light from the server clock. The host reads the same function |
| `BP_HP_Wand` | Actor, placed, not replicated | The giant wand over the stage: bobs during the hum, rises in the hold, flashes at `ZapAt`, all from the server clock |
| `WBP_HP_HUD` | UserWidget | See UI |
| `DA_MG_HeyPresto` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**The swap, step by step:**

1. The host starts a cycle: sets `ZapAt`, `ZapId` and `Groups` on the game state and calls `ForceNetUpdate`.
2. At `ZapAt` on its own clock (`GetServerWorldTimeSeconds`), every owning machine (each client for its ball, the host for its own) records its ball's location and velocity and whether it is off the stage, then:
   - sends them with `Server_ZapSnap(ZapId, Location, Velocity, bOffStage)` (Run on Server, reliable);
   - plays the PRESTO puff and hides both its ball and its partner's for `SwapHide`. Every other machine hides both balls of every group at the same moment.
3. The host takes each snapshot only if it is within `SnapTolerance` (400) of its own view of that ball; otherwise, or if none arrives by `ZapAt` + `SnapTimeout`, it uses its own view.
4. When a group is complete, the host judges it (spotlights, too early), sets `TrustUntil` 1.0 s ahead on each ball in it, and sends each owner `Client_ApplySwap(ZapId, PartnerLocation, PartnerVelocity)` (Run on owning client, reliable).
5. The owner places its ball at the partner's location moved on by the partner's velocity for the time since `ZapAt` (at most `ExtrapMax`), traced so it stops short of walls, sets that velocity (falling if it's in the air), and unhides.

The **owner-applied swap** (steps 2, 4 and 5 as `BP_Minigame_PC` functions: `ReportSnap` and `ClientMoveTo(Location, Velocity)`, with the host setting `TrustUntil`) is a new shared piece. Any game that teleports a predicted ball can use it. It overlaps the **owner-judged result** (`ReportResult`, first needed by Roll Up, Roll Up): if that exists, send the snapshot through it; if not, build both here and add them to the playbook's shared-pieces table.

Other shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `zap` (value = groups), `mark` (a spotlight score), `splash` (player = who scored, value = 3), `early` (a too-early fall), `fall` (a fall nobody caused), `plunge` (at the zap, a ball within 400 of water moving toward it at 500 or more: a deliberate set-up), `snaplate` (a snapshot that missed the timeout).
- **Per-player pop**, for "+2 SPOTLIGHT", "+3 SPLASH!", "TOO EARLY!".

## Networking

- **Who decides what:**
  - Each owning machine records its ball at the zap. That is the owner-judged timing the design rules ask for: the zap moment is a precise timing call, so it is never judged from the host's lagged view of a client.
  - The host sanity-checks each snapshot against its own view, decides scores, too-early, splash credit and respawns, and tells each owner where to go.
- **The swap moves a predicted ball by teleport, not by launch**, so the host sets `TrustUntil` (1.0 s) on both balls before sending the swap. The owner then moves its own ball, and the host accepts the position it reports.
- **Lag is hidden by the trick.** At 150 ms added each way, the snapshot reaches the host 150 ms after the zap and the swap reaches the owner about 150 ms later. `SwapHide` (0.4 s) covers the gap with the puff. Extrapolating by the partner's velocity keeps the plunge: you reappear where your partner would be by now.
- **Other machines** see each ball's replicated position jump. The distance is past `NetworkNoSmoothUpdateDistance`, so the simulated copy should snap, not slide. Check it, and hide both balls for `SwapHide` on every machine regardless.
- **Spotlights and the wand** are placed actors moved from the server clock on every machine; nothing about them replicates.
- **Splash credit** comes from the host's `PlayerFell` within `PitCredit` of the zap.

**Stage 1 swap test, before any arena work** (`Tools/mp_test/presto_swap.py`, template map, `bSwapTestOnly` on):

| Check | How | Pass |
|---|---|---|
| Corrections | `p.NetShowCorrections 1` on both worlds; count `Server: Error for` lines during 10 zaps, at 0 and 150 ms | 0 at both |
| Delay on the owner | Time from `ZapAt` to the ball reappearing, on a client, at 150 ms | Under `SwapHide` (0.4 s) |
| Place | The client's ball after the swap against the partner's snapshot, moved on by its velocity | Within 30 |
| Speed | The client's velocity just after the swap against the partner's snapshot | Within 10% in size and 10 degrees in direction |
| Plunge | Partner rolling at 750 toward a drop 150 away at the zap | The swapped ball falls in, on its own machine and the host |
| Too early | A ball already over the drop at the zap | Not swapped; its partner not swapped |
| Third window | A second client watching a host-client swap | Both balls reappear swapped within 0.5 s, no slide across the floor |
| Client to client | Two clients swapped with each other at 150 ms | All of the above |

If corrections aren't 0, or the delay is over 0.5 s at 150 ms, stop and report. Fallbacks to try, in order: freeze both balls for `SwapHide` and apply the velocity on reappearing; swap places only and keep each ball's own velocity (this loses inheriting the plunge, which is half the game).

## UI

### HUD as built, 23 December 2026

Tested by script only. This replaces the design further down. `BP_HP_PC` feeds the shared [HUD frame](../minigame-framework.md#hud-frame); there is no `WBP_HP_HUD`. The source is `Tools/hud/games/hey_presto.py`.

| What | Where |
|---|---|
| When | The meter fills towards the wand. In the last 3 s its number counts 3, 2, 1. No alert: the camera is fixed and the back row stands right under the alert's place |
| Who | One pill, bottom right, in their colour: "PARTNER TEAL", "TEAL GETS YOUR PLACE" (a trio), "NO PARTNER YET". The line on the stage shows where they are |
| A spotlight score | The frame's "+2" beside your ball, and applause |
| A splash | "SPLASH!" to the one who did it, "TEAL GOT YOU!" to the one who fell, "TEAL DUNKED BLUE" in the feed for everyone else |
| Falling in | "YOU FELL IN!" to that player, "BLUE FELL IN" in the feed for the rest |
| Partner missing at the zap | "NO PARTNER", or "SPLASH! SAVED!" when the plunge still counts |
| From the game mode | "FASTER ZAPS!", "LAST ZAP!" |

- **Back row checked** at 16:9, 16:10 and 21:9, with four players too: balls along the back edge are clear of the meter and its number. An alert still stands over the back of the stage for about 1.3 s.
- **Briefing:** approved text and picture (`T_Card_HeyPresto`, made by `Tools/catalogue_renders.py`).
- **Tests:** `Tools/hud/games/presto_checks.py`. Captures: `Saved/HUD/games/HeyPresto/sheet.jpg`.

### Design before the build

**Definition:**

- `DisplayName` HEY PRESTO.
- `Tagline` "Strand your partner".
- `HowToPlay` "Swap them into the tank!" (24 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` stage gold (1.0, 0.75, 0.15).
- `Icon`: a wand with two balls swapping round its star.

**How-to card:** the shared card, with jump and boost rows. `HowCardText` stays the definition's line.

**Camera:** a fixed stage camera from above the audience, at (0, -4200) and 2600 above the stage, looking at the stage centre, field of view 60. With the wings open it moves back to -5400 and up to 3200. A swap never moves the view, and both ends of every swap are on screen.

**HUD (`WBP_HP_HUD`, over the shared HUD):**

- **Zap countdown,** top centre under the clock: a `WBP_Badge` with the wand glyph (`T_UI_WandGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`) and a ring that fills over the cycle. In the hold it shows "3", "2", "1" in big pink with a white outline, one per drum beat.
- **Partner chip,** beside your score: a `WBP_Pill` in your partner's ball colour with their name and a gold star (in a trio, the ball you'll become and the ball that becomes you, with an arrow). It pops 6% when partners are re-dealt.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Your ball:** a white ring under your ball at all times (the camera is fixed and far); for 1 s after a swap it flashes and grows, so you find yourself at once.
- **Partner ribbon:** a line of gold sparkles from your ball to your partner's, bright on your screen; other groups' ribbons are faint white. It pulses on each drum beat.
- **Partner star:** a gold star over your partner's ball, on your screen only. Shape plus colour: the ring is yours, the star is your partner's.
- **Spotlights:** pale yellow discs with a white rim and a light from above.
- **Water and trapdoors:** a glowing teal rim round each trapdoor and along the stage edge (footlights).
- **Numbers:** a gold "+2" over a ball that scores a spotlight, "+3" over the partner who caused a splash.

**Per-player pops:**

- Spotlight: "+2 SPOTLIGHT" (gold).
- Your partner splashed: "+3 SPLASH!" (gold).
- You were splashed: "STRANDED!" (red).
- Too early: "TOO EARLY!" (red).
- Re-dealt: "NEW PARTNER" (white) with their colour.

**Shouts** (one at a time, so only for global moments): "QUICK CHANGE!" at 45 s, "FINAL PRESTO!" at 56 s.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/magic_stage.py`; import with `Tools/hey_presto_import.py`; map with `Tools/hey_presto_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Stage_Floor` | Boards 36 x 22 m, 1.5 m deep apron with a gold trim along the front, two 3 m round holes cut through at (-10, 2) and (10, 2) m. Origin at the centre of the top | `Boards` (`MI_Kit_StageBoards`), `Trim` (`MI_Kit_Gold`) | Boxes round the holes (`UCX_`, about 8) |
| `SM_Stage_Wing` | Boards 6 x 22 m, same edge. Origin at the inner edge centre, top | `Boards`, `Trim` | One box |
| `SM_Stage_TrapRim` | Ring, inner diameter 3 m, 0.3 m wide, 2 cm proud. Origin at the centre | `Rim` (`MI_Kit_StageRim`, emissive) | None |
| `SM_Stage_Tank` | Glass tank 36 m long, 6 m deep, 2.5 m high below the stage, brass frame posts every 4 m. Origin at the top of the back wall, centre (the stage edge) | `Glass` (`MI_Kit_Glass`), `Frame` (`MI_Kit_Brass`) | Front wall box only |
| `SM_Stage_Water` | Water surface 36 x 6 m with a few faceted ripples; a 12 m version for the wings. Origin at the centre | `Water` (`MI_Kit_StageWater`) | None (the fall zone does it) |
| `SM_Stage_Curtain` | Back curtain 40 m wide, 14 m tall, deep folds, a gold fringe. Origin at the bottom centre | `Velvet` (`MI_Kit_StageVelvet`), `Fringe` (`MI_Kit_Gold`) | None (invisible walls block) |
| `SM_Stage_Leg` | Side curtain leg, 3 m wide, 14 m tall. Origin at the bottom centre | `Velvet` | None |
| `SM_Stage_Proscenium` | Gold arch frame 44 m wide, 16 m tall, 1.5 m thick, a sunburst at the top. Origin at the bottom centre | `Gold` (`MI_Kit_Gold`), `Velvet` | None |
| `SM_Stage_Footlight` | Row of shell lamps, 4 m long. Origin at the bottom centre | `Brass`, `Lamp` (`MI_Kit_StageSpot`) | None |
| `SM_Stage_Spot` | Spotlight disc, 3 m across, one-sided (`Mesh.one_sided`), 1 cm above the boards, a white rim and a soft star. Origin at the centre | `Spot` (`MI_Kit_StageSpot`), `Rim` (`MI_Kit_Cream`) | None |
| `SM_Stage_Wand` | Wand 6 m long, black with white tips, a gold star on top. Origin at the centre | `Wand` (`MI_Kit_StageWand`), `MI_Kit_Cream`, `MI_Kit_Gold` | None |
| `SM_Stage_Sparkle` | Four-point star, 0.2 m. Origin at the centre | `Sparkle` (`MI_Kit_StageSparkle`) | None |
| `SM_Stage_Hat` | Giant top hat, 4 m tall, with rabbit ears poking out, scenery on the wings' far edges. Origin at the foot | `Wand`, `Velvet`, `MI_Kit_Cream` | None |
| `SM_Stage_Seats` | Two rows of theatre seats, 12 m long, scenery under the camera. Origin at the floor centre of the front row | `Velvet`, `MI_Kit_DockWoodDark` | None |

The PRESTO puff reuses `SM_Blast_Puff` with a new lilac tint (`MI_Kit_StagePuff`), and `SM_Stage_Sparkle` bursting outward.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_StageBoards` | Pale maple (0.78, 0.66, 0.5) | `Variation` 0.12, `VariationScale` 250 |
| `MI_Kit_StageVelvet` | Deep red (0.4, 0.03, 0.06) | Emissive 0.2 (= colour) so the folds don't go black |
| `MI_Kit_StageWater` | Teal (0.1, 0.55, 0.6) | Emissive 0.3, `Roughness` 0.3 |
| `MI_Kit_StageRim` | Teal glow (0.2, 0.9, 0.85) | Emissive strength 2 |
| `MI_Kit_StageSpot` | Pale yellow (1.0, 0.92, 0.6) | Emissive strength 1.5 |
| `MI_Kit_StageWand` | Gloss black (0.03, 0.03, 0.04) | `Roughness` 0.3 |
| `MI_Kit_StageSparkle` | Gold (1.0, 0.8, 0.25) | Emissive strength 4, green kept below red |
| `MI_Kit_StagePuff` | Lilac white (0.85, 0.8, 0.95) | Emissive 0.4 |

**Map** (`Tools/hey_presto_build.py`, safe to rerun):

- stage floor, wings (`Extension`) and their walls (`ExtensionWall`, `NoExtensionWall`), a `BP_ArenaExtension` with `MinPlayers` 9;
- the tank, water, trapdoor rims, the fall zone under the water;
- curtains, legs, proscenium, footlights, seats, two hats, the wand;
- `BP_HP_Mark` loops for four spotlights (the game uses the first `MarkCount`);
- invisible walls (Pawn only, 800 high), 12 spawn markers, 12 respawn spots;
- warm stage lighting: two key lights from the front corners, a cool backlight, the spotlights' own lights.

Add a `Gallery/Stage` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Stage_Hum` | New, loopable | The wand's hum through the cycle, pitch rising toward the hold. It is the warning; it must be heard |
| `S_Stage_Drum` | New, 1 s | The hold: a drum roll with three accented beats, the last on the zap |
| `S_Stage_Presto` | New | The zap: a puff and a bright "ta-da" chime |
| `S_Splash` | Existing | A ball falling in the water |
| `S_Stage_Trombone` | New | A falling "wah-wah" for a splash someone caused |
| `S_Stage_Applause` | New | Short applause for a spotlight score |
| `S_Music_Stage`, `S_Music_StageIntense` | New, 38 s loops | Music: a jaunty music-hall vamp; intense from 45 s |
| Bumps, jump, boost, countdown, win | Existing | |

Synthesise with `Tools/audio/make_stage_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1, after the swap test passes):

1. Players set up plunges on purpose: they drift to the water before the zap so their partner inherits the fall.
2. After a swap, a player knows where they are within a second.
3. Chicken happens: some players go too early, and it's funny rather than unfair.
4. Spotlights give a steady score to players who don't want to gamble.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Plunge set-ups per zap (players trying) | Over 20% of balls | Under 10%: it's a random teleport game; raise `PitPay` or `HoldSeconds` |
| Splashes per round | 3 to 8 at 4 players | Under 2, or over 12 (the stage is too small) |
| Too-early falls per round | 1 to 3 | 0: no risk. Over 5: the countdown isn't readable |
| Share of points from spotlights | 30% to 60% | Over 80%: plunges don't pay; under 15%: spotlights don't matter |
| Seconds after a swap before the player's input is toward a sensible spot | Under 1 s | Over 2 s: the swap doesn't read |
| Leader changes per round | 3 or more | Under 2 |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |

**Lazy tests:**

- STAND STILL: last, or tied for last (it may land on a spotlight by chance).
- WANDER: below anyone trying.
- Boost every time it is ready: must not win (it gives your partner random velocities and often throws you in).
- Hide against the back curtain: must not win. Your partner inherits your safe spot, and you inherit theirs.

**Kill criteria:** the stage 1 swap test fails at 150 ms and neither fallback keeps the game fun; or after two rounds of tuning (`HoldSeconds` 1 to 2, `PitPay` 3 to 5, cycle 6 to 10 s) players still can't say where they went after a swap, or plunges are never set up on purpose. Then rework (swap places only, with a visible landing ring shown during the hold) or drop the game.

**Script scenarios:**

- `Tools/mp_test/presto_swap.py` (stage 1, before the arena): the swap test table above, with 3 windows, at 0 and 150 ms.
- `Tools/mp_test/presto_round.py` (stage 2), with 3 windows:
  1. Pair the host and a client; put the host on a spotlight and the client rolling at the tank edge at the zap.
  2. Check on every machine that the host scores 2 for the spotlight, is swapped to the edge with the client's velocity and falls in, and the client scores 3 for the splash.
  3. Put a client over a trapdoor at the zap and check it isn't swapped and nobody scores.
  4. Run a trio (3 windows) and check the rotation.
  5. Repeat at 150 ms of lag and count `Server: Error for` lines during the zaps (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Hey Presto to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Strand your partner"). In its body link docs/minigames/hey-presto.md and say the swap must pass a lag
test before anything else is built. Don't change any other card.
```

**Stage 1: swap test, grey-box and the fun gate**

```
Build Hey Presto from docs/minigames/hey-presto.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. Start with the swap alone:
- Create it with Tools/new_minigame.py ("HeyPresto", "HEY PRESTO", modules ["Score", "Timer"]).
- Build the swap exactly as the spec's "The swap, step by step" says (owner snapshot at ZapAt, host check,
  TrustUntil, owner applies with extrapolation, SwapHide on every machine), as the shared owner-applied swap
  on BP_Minigame_PC, with bSwapTestOnly on the game mode. Use the template map; no stage yet.
- Write Tools/mp_test/presto_swap.py and run every check in the spec's swap test table with 3 windows at 0 and
  150 ms. Report the numbers. If corrections aren't 0 or the delay is over 0.5 s at 150 ms, try the spec's
  fallbacks in order, report, and STOP for me to decide. Don't build the stage.
If the swap passes:
- Build the stage from engine cubes and cylinders at the sizes in the Arena section (tank, trapdoors, wings by
  BP_ArenaExtension, curtains as walls), with the fall zone, invisible walls, spawn and respawn spots, from a
  rerunnable Tools/hey_presto_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_HP_GS,
  BP_HP_PC (fixed stage camera), BP_HP_Ball, BP_HP_Mark and BP_HP_Wand (cube placeholders).
- Build the shared fun log if it doesn't exist and use it here. Use only the shared HUD plus a plain ring
  under your ball, a plain line to your partner and a text countdown for now.
- Fill DA_MG_HeyPresto and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report the
fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting a play
test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Hey Presto (docs/minigames/hey-presto.md, Networking and Fun test sections). Write
Tools/mp_test/presto_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag, plus the
swap test again on the real stage. Check every spotlight score, splash credit, too-early fall and trio rotation
from the client side as well as the host. Fix what fails, then record results and lessons in the spec, in
docs/minigame-framework.md and in docs/unreal/networking.md (teleporting a predicted ball).
```

**Stage 3: UI**

```
Design the Hey Presto HUD from the UI section of docs/minigames/hey-presto.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the zap
countdown, partner chip, your-ball ring and partner ribbon, shown over a screenshot of the grey-box from the
fixed stage camera at 8 balls, and stop for me to pick. After I pick: build WBP_HP_HUD from WBP_Pill,
WBP_Badge and WBP_PromptLine (no new texture per colour), draw T_UI_WandGlyph with Tools/action_icons.py,
build the shared per-player pop (playbook) if it doesn't exist, and the ring, star, ribbon and numbers. Check
it by screenshot on host and client at 4 and 12 balls.
```

**Stage 4: art**

```
Make the Hey Presto art from the Art section of docs/minigames/hey-presto.md, following docs/art-kit.md.
Write Tools/blender/assets/magic_stage.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed, one-sided spot discs), build it with build_kit.py, import with a new
Tools/hey_presto_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_ instances after
checking the names are free), and add a Gallery/Stage group to KitGallery. Show me captures of each piece in
the lit gallery before placing them. After I approve, switch Tools/hey_presto_build.py from grey-box to the
real pieces, set the stage lighting, and check both the intro sweep and the fixed stage camera with captures
(nothing between the camera and the stage, wings open and closed).
```

**Stage 5: sound**

```
Make the Hey Presto sounds from the Sound section of docs/minigames/hey-presto.md with a new
Tools/audio/make_stage_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the hum rising through the cycle, the drum roll's three beats on the countdown, the presto at ZapAt on
every machine, the splash and trombone, applause, and the intense music from 45 s. Tell me which ones I need to
listen to.
```

**Stage 6: playtest and docs**

```
Hey Presto has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md,
docs/minigame-framework.md and docs/unreal/networking.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Swap test passed at 150 ms (numbers recorded below), or a fallback chosen by Richard
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; owner-applied swap built as a shared piece
- [ ] Fun gate passed (numbers recorded below)
- [x] Returns a finishing order; works in free play, showdown and board game (by script, no lag, race board only)
- [ ] Network test with clients at 150 ms, no corrections from swaps
- [ ] HUD mock-up picked; HUD, ring, ribbon and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; the hum and drum heard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is a fixed camera right for 12 balls, or does the stage need the follow camera with a fast cut on each swap?
- Should a spotlight score count where you end up after the swap rather than where you were? Where you were (as written) rewards reaching it; where you end up rewards your partner.
- Does extrapolating a partner off the edge feel fair when you reappear already over the water?
- In a trio, should the splash credit go to the ball whose place you took (as written) or to both others?
- Does the Score module share places on a tie?

## Playtest notes

**Full build, 23 December 2026, tested by script only.** Three windows on one computer, simulated lag one way. All but one timed case ran while the computer was busy. Raw results: `Saved/new_games/hey-presto/tests/`. The causes and what could be done: [jump-options.md](../../Saved/new_games/hey-presto/jump-options.md).

- **No swap was lost, half done or misplaced.** In the three-pair cases every machine agreed at the end.
- **The jump limit (30 cm) failed in all six rows:**

| Case | Swaps that jumped | Largest | Before the build |
|---|---|---|---|
| 50 ms clean, one pair | 3 of 150 | 64 cm | 0 of 70 |
| 50 ms, 20 ms jitter, 2% loss, one pair | 1 of 20 | 59 cm | 1 of 10 |
| The same, three pairs at once | 10 of 20 rounds | 155 cm | not run |
| 150 ms clean, one pair | 55 of 183 | 129 cm | 12 of 90 |
| 150 ms, 30 ms jitter, 2% loss, one pair | 15 of 20 | 215 cm | 7 of 10 |
| 150 ms clean, three pairs at once | 20 of 20 rounds | 191 cm | not run |

- **Three pairs at 50 ms clean** jumped in 8 of 30 rounds, 115 cm at worst.
- **A player's own ball jumped** 56 cm, twice, at 150 ms, when a swapped ball met a parked one. Each machine makes the ball solid again at a different moment. The old version did it too.
- **Late reveals are lag, not a fault.** The wait for the other player's confirmation ends at 0.57 s, plus one frame.
- **Rules:** every scoring rule passed at 0, 50 and 150 ms, three players too. Deals of 1 to 12 players passed with no lag.
- **Lazy play never won:** 28 rounds of sitting still, wandering, boosting about or hugging the back, at 0, 50 and 150 ms. The best lazy score was 7 against 12. But the active ball led nearly every round from start to finish, so these rounds say nothing about close games.
- **"ZAP IN 1" covered balls at the back of the stage** in a 16:9 window. Fixed the same day: the meter counts instead ([HUD as built](#hud-as-built-23-december-2026)).
- **Walls:** one ball pushed at 17 places never stuck or got out. It fell and came back at the pit and both trapdoors. This was after the four template blocking volumes were removed.
- **Leaving mid-round** (before the round, during it, in the puff, waiting to return, and in the results) gave no script errors at 0 or 150 ms, and the next round's first swap worked.
- **Showdown and board trip** worked with two windows and no lag: chosen from the lobby menu, one real swap, then the round was ended early. The showdown gave 10 and 7. On the race board a tie went to the dice, one player was paid 6 and round 2 began. No script errors.
- **At 150 ms a fallen ball goes on falling under the water** on the clients for up to 0.44 s before the host's news arrives. An earlier run saw one ball 12 m down, which I couldn't repeat.
- **Not checked:** feel, sounds, a real connection, 12 players with lag, the cookie-jar board, a showdown past its first game, hand play.

**Third swap repair, 23 December 2026, tested by script only.** Tables: `Saved/new_games/hey-presto/opus-review/step0/results.md`.

- 20 cases of 10 swaps with three machines. No swap was lost, half done or put in the wrong place. A third ball never touched a hidden one.
- **50 ms with 20 ms jitter and 2% loss: failed.** 1 swap in 10 had a visible jump (111 cm).
- 50 ms clean: no visible jumps.
- **150 ms clean: failed by the strict measure.** 12 of 90 swaps had a visible jump, 71 cm at worst. Your own ball never jumped.
- 150 ms with 30 ms jitter and 2% loss: 7 of 10 swaps jumped, 222 cm at worst.
- Balls caught mid-fall or already too low: 24 of 24 swaps ended correctly.
- Richard saw the first 15 cases, the failed jitter line included, and chose to go on. The swap stays as it is.

**Second swap repair and retest, 23 December 2026, tested by script only.** Full table: `Saved/new_games/hey-presto/opus-review/results.md`. What's left to build: `Saved/new_games/hey-presto/finish-plan.md`.

- Built: `BP_HP_Ball` (its `Ball` mesh doesn't replicate), `BP_HP_PC` (snapshot, move, drawing, puff timing) and `BP_MG_HeyPresto_GM` (test swaps every 4 s).
- On a clean connection, 133 of 140 swaps ended in the right place. The other 7 were knocked aside by a third ball. Names and hats always stayed with their ball.
- Still failing:
  - Other players sometimes see the host's ball slide back, then jump 2 to 5 m.
  - A third ball can hit a swapped ball's old, invisible place and knock it aside: 7 of 20 swaps with a ball in the way.
  - With 2% packet loss and 30 ms jitter at 150 ms, one swap in ten was undone and one never happened.
  - At 150 ms some balls reappear after more than 0.4 s. One round trip is already 0.3 s.
- The Networking section's claim that every machine knows the zap to the frame is wrong: a client's clock runs one trip late, so clients add half their ping.
- Defaults for the full build, for Richard to check: a splash pays 2, falling in costs 1, and the stage is 20 x 13 m.

**Theatre, 23 December 2026, tested by script only.** The set matches the concept closely; the water, trapdoors and side ropes are additions.

- One ball pushed at 17 places round the walls and corners never stuck or got out. It fell and came back at the pit and both trapdoors.
- With two windows and no lag, five of five swaps landed in the right places. The three-window test hasn't been run on this map.
- All 12 lobby ball colours read on the boards and the runner. Brown on the boards is the weakest.
- **Tune lighting in the play window, not from editor captures:** `SceneCaptureToolset.Capture` came out brighter and bluer than what players see.
