# Ball in Play

**Status:** spec only, written 20 December 2026, scoring rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#24-ball-in-play), whose version is older; build with the [playbook](README.md). **The one L-cost game on the slate: stage 1 is a [lag test](#gate-a-the-lag-test) on a cheap grey-box first, with a stop rule, before any rules beyond the basics and before any table art.**

## At a glance

| | |
|---|---|
| Pitch | You are the pinball: bounce off bumpers to score, or ram a rival and take the points from its next bounce |
| Three words | Be the pinball |
| Format | Free-for-all, score on a timer, nobody goes out (the drain costs only time) |
| Length | 90 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | L. Many host launches per ball per minute (the rubber-band case), the pull piece, and a large art kit |
| Modules | Score (`Unit` "points"), Timer (`Duration` 90) |
| Folder | `Content/BallMania/Minigames/BallInPlay` |
| Theme | Inside a giant pinball table: a glowing playfield under glass, chrome rails, pop bumpers, a backglass showing who leads |

## Rules

1. Balls start in a row across the top of the table (12 `BP_MinigameSpawn` markers).
2. **The table pulls.** Every ball is pulled down-table (toward the flippers and the drain) by `TablePull` (0.4 of full input), added as owner input. Pressing straight up-table nets 0.6; letting go drifts you down at about 280. You must keep climbing to score.
3. **Bumpers pay.** Touch a round bumper and it knocks you away and scores `BumperPay` (1). There are three near the top, five from 7 players.
   - The same bumper won't pay the same ball again for `BumperRepeat` (2 s), so you move between them. It still knocks you.
   - A bumper that won't pay you yet is **dark on your own screen** until it will.
4. **The gold bumper.** One bumper is lit gold and pays `GoldPay` (3); from 7 players two are.
   - It pays everybody who bounces off it, as often as rule 3 allows. It is a place to fight over, not a race.
   - The gold moves every `GoldEvery` (10 s) to another bumper, picked at random from the plain ones. The next one blinks and chimes for `GoldWarn` (2 s) first. The last move is at 70 s.
5. **Mark a rival.** Boost into a rival (a touch within `MarkWindow`, 0.8 s, of your boost starting) and it is **marked**. Its next bounce that pays scores for **you**, not for it: the bumper's full value, 1 or 3. Then the mark is gone.
   - There is no timer. A marked ball can wait, but it only holds up its own scoring.
   - So it has a choice: burn the mark on a plain bumper for 1, or stay off the gold until it has. And you have one too: ram it straight at the gold.
   - A bounce off a bumper that is dark for that ball doesn't pay, so it doesn't use up the mark.
   - A bounce that pays the rammer still turns that bumper dark for the marked ball, as any paying bounce does.
   - The ram itself pays nothing. Nobody loses points already scored.
   - The newest ram counts: a second rammer takes the mark over.
   - A marked ball can still ram others and earn from them.
   - Two balls that ram each other at the same time mark each other.
   - If the rammer leaves the game, the mark goes.
6. **Flippers** at the bottom fire together every `FlipPeriod` (1.6 s), lit for 0.2 s before, and throw every ball on them back up the table. They pay nothing.
7. **Slingshots** above each flipper kick balls back across the table. They pay nothing.
8. **The drain** is the gap between the flippers. Fall in and you are out for `DrainSeconds` (1.5 s), then the **plunger** fires you up the lane on the right to the top, beside the bumpers. You lose no points, and any mark on you is cleared. The cost is time.
9. **The crown.** Each leading ball wears a small crown, so everybody knows whose bounces are worth taking. Nobody wears it on 0 points.
10. **"ALL GOLD!"** With 15 s left (`AllGoldAt`, 75 s), after a 2 s chime, every bumper lights gold and stays lit. At a steady pace those 15 s hold about a quarter of the points.
11. **The end.** The last three seconds tick aloud. At 90 s scoring stops.

Rough check: if each ball lands one ram every 6 s, marks bring in 15 to 25 points a round beside about 45 from its own bounces.

### Scoring, 25 December 2026

In the first version every point scored also fed a shared jackpot, and once five targets were down the first ball into a saucer took it all, doubled at the end. That is "only feels like first to get in the hole", Richard's words about Mole in One. The pot held about half of all points, so one late touch could outweigh a round, and nothing gave you a reason to go for a rival. The options were compared on paper only:

| Option | Verdict |
|---|---|
| **Play rivals like a pinball, for one bounce** | **Chosen.** Rivals become your pinballs, one ram takes one payout, and only this table could do it |
| The same, for 5 seconds a ram | A marked ball just waits it out. With 12 players most would be marked most of the time, wondering why their score isn't moving |
| Shared jackpot (the first version) | First to the hole wins, and seven ideas to explain |
| Carry a bonus and bank it | Light Sleeper, and mostly a choice you make alone |
| Own the bumpers | Good and bad play look alike, and 12 colours on five bumpers can't be read |
| Score for sinking rivals down the drain | Sumo and Meltdown already do this, and the bumpers lose their purpose |

## Round timeline

| Time | What happens |
|---|---|
| Intro | A sweep from the backglass down the table to the flippers |
| 0 to 10 s | Balls fall from the top through the bumpers: lots of points straight away. One is gold from the start |
| 10 to 73 s | The gold moves every 10 s and the crowd follows it. Rams, marks, drains and plunger returns |
| 73 s | A rising chime; every plain bumper blinks |
| 75 s | "ALL GOLD!"; the music switches to its intense version |
| 87 to 90 s | The last three seconds tick aloud |
| 90 s | Results by score |

## Tuning

All on `BP_MG_BallInPlay_GM`, category `Tune`, except `TablePull`, which is on `BP_Pin_GS` (every machine reads it for the pull). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `TablePull` (GS) | 0.4 | More drains, more flipper play | More free roaming up top |
| `BumperPay`, `GoldPay` | 1, 3 | Bigger fights over the gold (`GoldPay`) | Spread players out |
| `BumperRepeat` | 2 s | Force more travel between bumpers | Allow farming one bumper |
| `GoldEvery`, `GoldWarn` | 10 s, 2 s | Longer fights in one place | More running about |
| `GoldCount` (up to 6, from 7 players) | 1, 2 | Split the crowd | |
| `MarkWindow` | 0.8 s | Easier rams | Harder |
| `AllGoldAt` | 75 s | A shorter, smaller ending | A longer, bigger one |
| `FlipPeriod` | 1.6 s | Fewer saves | More saves |
| `FlipUp`, `FlipLift` | 1700, 250 | Throw balls higher up the table | |
| `BumperKnock`, `BumperLift` | 900, 300 (on each `BP_Race_Hazard`) | Livelier bumpers (more lag risk) | Calmer |
| `DrainSeconds` | 1.5 s | Punish drains | |
| `LaunchBudget` (stop rule) | 20 launches per ball per minute | | Cut launches if the lag test fails |

## Player counts

| Players | Bumpers | Gold | Notes |
|---|---|---|---|
| 2 | 3 | 1 | A mark either earns from the other ball or keeps it off the gold while you score. No AI |
| 3 to 6 | 3 | 1 | Most of the crowd meets at the gold |
| 7 to 12 | 5 (`BP_ArenaExtension`, `MinPlayers` 7 opens two more) | 2 | Bumps between balls add to the chaos |

## Finishing order

The Score module ranks by total. Ties go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_Pin_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Climbing against the pull nets 420 |
| `JumpZ` | 0 (keep 700) | Hop over a rival or a ram |
| `bCanBoost` | on, "BOOST" | Marks a rival, and beats the pull for a moment; aimed from the stick, never from the pull |
| `BoostPower` | 2.5 | A little gentler than default on a busy table |
| `BoostCooldown` | 2.5 | Default |
| `bUsePull` | on | The table's pull |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.8. Ball-on-ball bumps on top of bumper knocks are a lot of launches.

## Arena

Units are cm. The playfield is flat at `FloorZ` 2000. +Y is up-table, away from the flippers. `ArenaCentre` is the middle of the playfield (0, 2600). `ViewScale` 1.4.

```
          top view (not to scale)                       y
   +---------------------------------------------+    5200
   |   spawn row                          |plunger|
   |              (P)                     | lane  |
   |        (P)      (P)                  |       |
   |                                      |       |
   |                                      |       |
   |  /sling                    sling\    |       |
   |      \__flipper   drain   flipper__/ |       |
   +-------------------[ gap ]-------------^pad---+    0
        x -1500                 x 0        x 1500
```

- **Playfield:** 3000 wide (x -1500 to 1500) by 5200 long, flat. Rails round it 80 high (solid, low enough to see over) with invisible Pawn-only walls above them to 800.
- **Bottom funnel:** the bottom rails angle in from the side walls at (+/-1500, 900) down to the drain gap at (+/-250, 300), about 26 degrees off horizontal. The flipper zones lie along them; a ball pulled down rolls along the rail toward the gap.
- **Drain:** a gap 500 wide (x -250 to 250) below y 300, over a fall zone 600 below. `PlayerFell` there is the drain, not an elimination.
- **Flippers:** along the funnel, left from (-1100, 710) to (-250, 300) and right from (250, 300) to (1100, 710). Each is a visual bat that swings, over an **overlap-only** zone 850 long and 250 wide. Nothing about a flipper blocks a ball; the funnel rail under it is the static surface.
- **Slingshots:** two `SM_Bumper_Bar` bars (4 m long as built; scale X 0.5 for 2 m) at (-800, 1300) and (800, 1300), angled along the inlanes, on `BP_Race_Hazard` with `KnockSpeed` 700, `KnockLift` 150.
- **Pop bumpers:** three `SM_Bumper` (1.9 m across) on `BP_Race_Hazard` with `bBumper` on, at (-500, 3800), (500, 3800), (0, 4400). From 7 players two more, at (-1000, 4300) and (1000, 4300), tagged `Extension`.
- **Middle of the table:** open floor between the bumpers and the slingshots, with painted arrows pointing up to the bumpers. It is where a marked ball waits and a rammer lines up.
- **Plunger lane:** outside the playfield, x 1500 to 1700, from y 200 to 4700. The table's right rail is its inner wall, with a gap at the top. A `BP_LaunchPad` at its foot launches up the lane (`LaunchVelocity` about (0, 2200, 150), `bOverrideXY` on), and a curved rail at the top turns the ball into the table.
- **Spawn markers:** 12 in a row across the top at y 5000, 92 above the floor.
- **The cabinet:** walls of the cabinet rise outside the rails (scenery); the backglass stands at the top end, 3000 wide and 2000 tall, behind the spawn row. The glass over the table is left out: the camera must see in.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_BallInPlay_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `FlipTick` (fires both flippers), `TableTick` (0.05 s: bumper scoring), `OnBumperTouched(Ball, Bumper)`, `NoteRam(Rammer, Victim)` (marks), `PickGold`, `AllGold`, `PlayerFell` override (drain), `Plunge(Ball)`, `LaunchLog`; game-state class `BP_Pin_GS`, controller `BP_Pin_PC`, pawn `BP_Pin_Ball` |
| `BP_Pin_GS` | `BP_Minigame_GS` | `TablePull`; overrides `GetPull` (returns (0, -`TablePull`, 0), the same for every ball everywhere on the table except the plunger lane, where it is 0). Replicated: `GoldNow` and `GoldNext` (one bit per bumper), `GoldAt` (server time of the next change), `bAllGold`, `FlipAt` (server time of the last fire), `LeaderIds`. `bHideCount` on |
| `BP_Pin_PC` | `BP_Minigame_PC` | Movement defaults; `bUsePull` on; table camera (`ChooseView`); `bUseHudFrame` and `FeedHud` |
| `BP_Pin_Ball` | `BP_Character` | Replicated: `MarkedBy` (player state; everyone), `DarkUntil` (server time per bumper; owner only). Shows the mark ring and the crown. Reports boosted touches as Red Rag Rodeo's ball does |
| `BP_Pin_Bumper` | `BP_Race_Hazard` | `BumperIndex`. Each machine lights it from the game state (plain, next, gold) and dims it from its own ball's `DarkUntil` |
| `BP_Pin_Flipper` | Actor, placed twice, not replicated | Lights before, and swings its bat, from `FlipAt` and `FlipPeriod` on every machine. The overlap zone is a box the host reads; no collision |
| `DA_MG_BallInPlay` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

For the lag test only, the flippers are `BP_LaunchPad` copies (see the stage 1 prompt) and the bumpers are plain `BP_Race_Hazard` with `SM_Bumper`. `BP_Pin_Flipper` and `BP_Pin_Bumper` replace them only after it passes.

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Pull as owner input** (built by Meltdown; see [meltdown.md](meltdown.md)). This game overrides `GetPull` on its game state; the boost aims from `StickInput`, never from the pull. The playbook lists the piece as still local to Meltdown (`BP_MD_PC`, `BP_MD_GS`), so `bUsePull`, `GetPull` and `StickInput` may have to move to the shared classes first.
- **Boosted touch** ([Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only)), for marks.
- **Head-count scaling** (`PlayersAtStart`), for the bumpers and the gold.
- **Fun log.** Events: `score`, `lead`, `launch` (value = the source: 0 bumper, 1 flipper, 2 sling, 3 plunger, 4 ball bump or ram), `mark`, `paid` (a marked bounce paid the rammer; value = points), `gold`, `drain`, `idle`. `launch` is what the lag test counts.

## Networking

- **The host decides everything:** bumper touches by distance on `TableTick` (0.05 s), flipper zones by overlap on the host, drains by the fall zone, and who each bounce pays. The only thing a client reports is a boosted touch.
- **Rams** are seen by the rammer's own machine within 0.8 s of its boost, and the host checks that the two balls really were near each other then, as in Red Rag Rodeo. Never read a ram from an ordinary bump: at 150 ms who bumped whom can't be relied on. Two rams between the same pair reported within 0.35 s mark both balls.
- **Order matters** when a ram and a bounce land close together. The host pays each bounce by the mark on the ball when that bounce is judged, and never changes it afterwards. The point always flies to whoever was paid, so nobody has to guess.
- **Every launch goes through `LaunchCharacter_Multicast`,** the shared [launch hand-off](../unreal/networking.md#movement-and-bouncing): the owner launches first and answers, then the host launches its copy. Movement checks are held only while the launch is in flight and briefly after, about 0.3 s a launch at 150 ms. **Check each source in stage 1:** `BP_Race_Hazard`'s knock, the slingshots, `BP_LaunchPad`, the flipper launch, the plunger and the ball-on-ball bounce. One that calls `LaunchCharacter` itself shows up in `LchLegacy` and must be changed.
- **No collision moves.** Flippers are overlap zones that launch, with a visual bat on top. The pull is owner input.
- **The known risk.** A ball on a busy table may be launched every 3 s or so. Each launch decided on the host reaches the client half a round trip late, so at 150 ms the client sees itself roll on into a bumper and then jump back out. The lag test measures this before anything else is built.
- **Flipper fires** replicate as `FlipAt`; every machine swings the bat from it. A client sees its own flipper launch a little after the bat swings on its screen. Watch for it in the lag test.
- `MarkedBy` is a player state, not a pawn, so the mark survives the rammer's own drains. Call `ForceNetUpdate` on the ball when it changes.

## UI

**Definition:**

- `DisplayName` BALL IN PLAY.
- `Tagline` "Be the pinball".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Bounce off bumpers to score. Gold ones pay 3." / "Boost into a rival to mark them." / "Their next bounce scores for you, not them."
- `Controls`: Move, Jump, Boost.
- `AccentColour` arcade magenta (0.85, 0.1, 0.7).
- `Icon`: a ball between two flippers with a star over it.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Your own card**, right middle, while you are marked: "MARKED BY RED!" and "Your next bounce scores for them."
- **Meter:** the time until the gold moves (from 70 s, until ALL GOLD), with the tag "GOLD". Full and held bright during ALL GOLD.
- **Status:** "DRAINED" for the 1.5 s.
- **Alerts:** "RED IS MARKED!" for the rammer; the shout below. "+1" and "+3" beside your ball come by themselves.
- **Feed:** "TEAL SCORES OFF RED +3".

**In the world:**

- **Marked ball:** a bold spiky ring round it on every machine, in the rammer's colour. On the rammer's own screen it is gold, so you can find the balls that will pay you.
- **Bumpers:** plain magenta; gold with a pulsing star when lit; blinking gold for the 2 s before; dark on your own screen while it won't pay you.
- **The point flies** (`WBP_WorldPop`) from the bumper to whoever earned it, so a marked bounce visibly goes to somebody else.
- **Crown** (`SM_Bazaar_Crown`) sitting on each leading ball, not floating or spinning.
- **Backglass:** the leader's name and score, and the time left, readable from the intro and from the top of the table.
- **Flipper warning:** each flipper's insert lights for 0.2 s before it fires, so its rhythm can be read.
- **Your ball:** a white ring under your ball and a small arrow over it (the table camera is high and far).

**Shouts** (global moments only): "ALL GOLD!" at 75 s.

**Camera:** `BP_Pin_PC.ChooseView` (a view mode of its own): follows the ball with a **fixed yaw facing up-table**, 900 back and 800 up (about 40 degrees down), so up-table is always up the screen and the pull is always toward the bottom. Eased at 6 a second, faster than default so bumper knocks don't leave the ball off screen. The intro is a custom `ChooseView` too: down the table from the backglass.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/pinball.py`; import with `Tools/ballinplay_import.py`; map with `Tools/ballinplay_build.py`. Nothing here is made until gate A has passed and Richard likes the grey-box.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Pinball_Field` | Playfield 30 x 52 m in 4 m tiles (`SM_Pinball_FieldTile`, 4 x 4 m, 0.2 m thick), artwork as coloured facets. Origin at the centre of the top | `Field` (`MI_Kit_PinballField`), `Art` (`MI_Kit_PinballArt`) | One flat box per tile |
| `SM_Pinball_Insert` | Floor light insert: arrow, circle and star shapes, 0.6 m, 1 cm proud. Origin at the centre | `Insert` (`MI_Kit_PinballInsert`, emissive; lit by a dynamic instance) | None |
| `SM_Pinball_Rail` | Chrome rail 4 m long, 0.8 m high, round top. Origin at the foot, centre | `Chrome` (`MI_Kit_Silver`) | One box |
| `SM_Pinball_RailCurve` | 90-degree rail, radius 4 m, for the plunger lane's top. Origin at the curve centre | `Chrome` | 6 box hulls |
| `SM_Pinball_Flipper` | Flipper bat 8.5 m long, 1.2 m wide at the pivot, tapering, 0.6 m tall, red rubber band. Origin at the pivot | `Bat` (`MI_Kit_MilkWhite`), `Rubber` (`MI_Kit_PinballRubber`) | None (visual only) |
| `SM_Pinball_Sling` | Slingshot: a triangle of posts with a rubber band, 2 m long side. Origin at the foot, centre | `Post` (`MI_Kit_Silver`), `Rubber`, `Plastic` (`MI_Kit_PinballPlastic`) | None (the `BP_Race_Hazard` bar's own collision stays; the mesh is laid over it) |
| `SM_Pinball_Pop` | Pop bumper 1.9 m across (the same footprint as `SM_Bumper`, so it swaps in): a skirt, a lit body, a cap with a star. Plain, gold and dark are dynamic instances of the cap and body. Origin at the foot | `Cap` (`MI_Kit_PinballCap`), `Body` (`MI_Kit_Sun`), `Skirt` (`MI_Kit_Silver`) | One cylinder hull |
| `SM_Pinball_MarkRing` | Bold ring with eight short spikes, 0.9 m across, 6 cm thick, worn level round a marked ball. Origin at its centre | `Ring` (`MI_Kit_MilkWhite`; tinted at run time to the rammer's colour, or gold on the rammer's screen) | None |
| `SM_Pinball_Plunger` | Plunger rod and spring at the lane's foot, 3 m. Origin at its tip | `Chrome`, `Spring` (`MI_Kit_Iron`) | None |
| `SM_Pinball_Cabinet` | Cabinet side wall 54 m long, 8 m tall, with art panels; one each side. Origin at the foot, inner face | `Cabinet` (`MI_Kit_PinballCabinet`), `Art`, `Chrome` | None |
| `SM_Pinball_Backglass` | Backglass box 30 x 2 x 20 m with a lit art panel and a blank window for the leader and the time. Origin at the foot, centre | `Cabinet`, `Glass` (`MI_Kit_PinballInsert`), `Chrome` | None |

Reused: `SM_Bazaar_Crown` (Shade Parade's) for the leader, `SM_Bumper` and `SM_Bumper_Bar` on `BP_Race_Hazard` in the grey-box (and `SM_Bumper` stays if `SM_Pinball_Pop` doesn't read better), `SM_Bounce_Jelly` on `BP_LaunchPad` for the plunger in the grey-box, `MI_Kit_Silver`, `MI_Kit_Sun`, `MI_Kit_Gold`, `MI_Kit_Iron`, `MI_Kit_MilkWhite`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_PinballField` | Pale lilac (0.78, 0.74, 0.92) | `Variation` 0.05. Safe floor: pale and matte under bright inserts |
| `MI_Kit_PinballArt` | Soft blue (0.45, 0.55, 0.9) | Artwork facets |
| `MI_Kit_PinballInsert` | White | Emissive 2; dynamic instances set the colour |
| `MI_Kit_PinballRubber` | Red (0.85, 0.1, 0.1) | Roughness 0.8 |
| `MI_Kit_PinballPlastic` | Translucent-looking cyan (0.3, 0.85, 0.95) | Emissive 0.6 |
| `MI_Kit_PinballCap` | Magenta (0.85, 0.1, 0.7) | Emissive 0.5 |
| `MI_Kit_PinballCabinet` | Deep purple (0.15, 0.05, 0.3) | Emissive 0.3 so the inner faces don't go dark |

**Map** (`Tools/ballinplay_build.py`, safe to rerun): playfield tiles, rails and funnel, the drain fall zone, flippers, slings, bumpers (three, plus two tagged `Extension` with a `BP_ArenaExtension` at `MinPlayers` 7), plunger lane, cabinet and backglass, inserts, invisible walls, 12 spawn markers, and dim room lighting with the table lit from above.

Add a `Gallery/Pinball` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Pin_Pop` | New | Pop bumper: a sharp electric thwack, pitch per bumper; a dull click when it doesn't pay you |
| `S_Pin_Gold` | New | A gold bumper paying: the thwack and a bright bell |
| `S_Pin_Mark` | New | A ram that marks: a springy zap, heard by both balls |
| `S_Pin_Taken` | New | A marked bounce paying the rammer: a till for the rammer, a sad slide for the marked ball |
| `S_Pin_Flip` | New | A flipper firing: a solenoid clunk. Its rhythm is the warning for drains; it must be heard |
| `S_Pin_GoldMove` | New | The next gold bumper chiming, played from it, 2 s before the gold moves. A warning; it must be heard |
| `S_Pin_AllGold` | New | Bells and a fanfare for ALL GOLD, with a rising chime 2 s before |
| `S_Pin_Drain` | New | A falling tone |
| `S_Pin_Plunger` | New | A spring launch |
| `S_Music_Pinball`, `S_Music_PinballIntense` | New, 32 s loops | Arcade synth; intense from 75 s |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_pinball_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works, after the lag test.

### Gate A: the lag test

**Do this first.** Nothing else is built until it passes. Build only the table outline, the pull, three bumpers, two flippers (launch pads switched on for 0.15 s per fire), the drain, the plunger lane, spawn markers and boosted rams between balls.

`Tools/mp_test/pinball_lag.py`, modelled on `pvb_lag.py`, host and one client, about 2 minutes at 0 ms and 2 minutes at 150 ms. The client is steered into the bumpers and rams the host's ball. Read the hand-off counters the way `collision_referee.py` does.

| Check | Pass |
|---|---|
| Launches per ball per minute, rams included (`launch` in the fun log) | At most `LaunchBudget` (20) |
| `LchLegacy` (launches that skipped the hand-off) | 0. Fix any source that shows up, then measure again |
| `LchTimeouts` (the owner never answered in time) | 0 |
| Held frames (`LchHeldFrames`) as time per launch | About 0.3 s at 150 ms. Much more means launches are piling up on one another |
| `Server: Error for` lines on the client's ball, per 20 launches | At most 1, none over 50 units. With 0 ms of lag, none |
| What the client sees (screenshots every 0.1 s round a few bumper hits and rams, shown to Richard) | No visible snap back |

Read corrections and held frames together: no corrections means nothing while the checks are off.

**Stop rule:** if gate A fails, do **one** mitigation pass:

1. send every launch source through `LaunchCharacter_Multicast` (fix any that don't);
2. never start a table launch on a ball whose last launch is still in flight: a bumper touched in that time still pays, but doesn't knock;
3. halve the launches: `FlipPeriod` 2.5 s, bumpers to `BumperKnock` 600 with no lift.

Run gate A again. **If it still fails, stop.** Record the numbers in Playtest notes, set the ticket to Blocked with the numbers, and don't build the rules, the UI or any art. The game waits for a C++ movement component with saved launch moves (see [networking.md](../unreal/networking.md#movement-and-bouncing)) or is dropped. Don't push past it.

### After gate A

**When playing, look for:**

1. Is being the pinball fun on its own, before any marks? Or do you feel bounced about with no choices?
2. Do you ram rivals on purpose, and aim them at the gold?
3. When you are marked, do you understand it at once, and does the choice (burn it or wait) feel like one?
4. Does a dark bumper read as "not yet" and not as broken?
5. Can somebody win by sitting near the top and never ramming?

**Script:** `Tools/mp_test/pinball_round.py`, host and one client.

1. Bounce the client off a plain bumper: it scores 1 and that bumper goes dark on the client's window only. Bounce again within 2 s: a knock, no points.
2. Bounce it off the gold: 3 points.
3. Boost the client into the host. The host is marked on both windows; its next bounce scores for the client, and the one after for the host.
4. Mark the host, then bounce it off a bumper that is dark for it. The mark stays.
5. Mark the client and drain it. The mark is gone, no points are lost, and it comes back up the plunger lane.
6. Wait for the gold to move: the next bumper blinks for 2 s on both windows, then lights.
7. Play the round out: every bumper goes gold at 75 s, both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Ball in Play to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Be the pinball"). In its body link docs/minigames/ball-in-play.md and say that stage 1 starts with a lag
test that can stop the game. Don't change any other card.
```

**Stage 1: lag test, then grey-box**

```
Build the Ball in Play grey-box from docs/minigames/ball-in-play.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. It needs the pull as owner input (docs/minigames/meltdown.md); build
it first if it isn't built, exactly as that spec describes.
Part 1, the lag test (gate A), before anything else:
- Create it with Tools/new_minigame.py ("BallInPlay", "BALL IN PLAY", modules ["Score", "Timer"]), Timer 90.
- From a rerunnable Tools/ballinplay_build.py, build only the playfield from engine cubes, rails, the funnel
  and drain fall zone, three BP_Race_Hazard bumpers with SM_Bumper (bBumper on), two flipper zones made of
  BP_LaunchPad copies that the game mode switches on for 0.15 s per fire on FlipPeriod, the plunger lane with
  a BP_LaunchPad, invisible walls and 12 spawn markers. Override GetPull on BP_Pin_GS.
- Add boosted rams between balls (docs/minigames/red-rag-rodeo.md, boost steals count at the touch).
- Check every launch source goes through LaunchCharacter_Multicast (LchLegacy must stay 0); log each launch to
  the fun log.
- Write Tools/mp_test/pinball_lag.py and run gate A exactly as the spec describes, at 0 and 150 ms.
- If it fails, do the one mitigation pass the stop rule lists and run it again. If it still fails, STOP:
  record the numbers in the spec's Playtest notes, set the ticket to Blocked, and do nothing more.
Part 2, only if gate A passed: build scoring, the gold bumper, dark bumpers, marks, slings and ALL GOLD with
the Tune variables as defaults, use the shared HUD frame, fill DA_MG_BallInPlay and enable it. Then run the lazy
tests in docs/minigames/README.md with dev-mode test players and play one full round with a client. Report what
you saw against the spec's What to check list. Save as you go. Restart the editor before trusting a play test
after editing graphs by script. Don't start art.
```

**Stage 2: network**

```
Network-test Ball in Play (docs/minigames/ball-in-play.md, Networking and What to check sections). Write
Tools/mp_test/pinball_round.py as the spec describes and run it, with pinball_lag.py again, with a host and one
client, once at 0 and once at 150 ms of lag, now with BP_Pin_Flipper replacing the launch-pad flippers. Check
every bumper point, mark, stolen bounce, gold move and drain from the client side as well as the host. Fix what
fails, then record results and lessons in the spec and in docs/minigame-framework.md (this is the busiest launch
game: write down how the launch hand-off held up).
```

**Stage 3: UI**

```
Design the Ball in Play marks and bumpers from the UI section of docs/minigames/ball-in-play.md and the UI
style in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/PromptsKenney): three options for the mark ring
and the marked player's card, and for the plain, gold and dark bumpers, shown over a screenshot of the grey-box
from the table camera at 8 balls, and stop for me to pick.
After I pick: build them, filling the shared HUD frame from FeedHud (no widget of this game's own), with the
backglass, floor inserts, your-ball ring and the points that fly to whoever earned them. Check it by screenshot
on host and client.
```

**Stage 4: art**

```
Make the Ball in Play art from the Art section of docs/minigames/ball-in-play.md, following docs/art-kit.md.
It is a large kit: build and review it in three batches (playfield, rails and inserts; flippers, slings, pop
bumper, mark ring, plunger; cabinet and backglass). Write Tools/blender/assets/pinball.py
(kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX collision as listed), build it with
build_kit.py, import with a new Tools/ballinplay_import.py (Nanite off, materials from manifest.json, create the
listed MI_Kit_Pinball* instances after checking the names are free), and add a Gallery/Pinball group to
KitGallery. Show me captures of each batch in the lit gallery before placing anything.
After I approve, switch Tools/ballinplay_build.py from grey-box to the real pieces, rerun pinball_lag.py (the
pass mark must still hold), and check the intro and table camera with captures.
```

**Stage 5: sound**

```
Make the Ball in Play sounds from the Sound section of docs/minigames/ball-in-play.md with a new
Tools/audio/make_pinball_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: pops, gold, marks and stolen bounces, the flipper clunk on every fire, the gold's warning chime, ALL
GOLD, drain, plunger, and the intense music from 75 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Ball in Play has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Gate A (lag test) passed, numbers recorded below; or stopped and recorded
- [ ] Playable: bumpers, gold, marks, flippers, drain and plunger
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round with the real flippers
- [ ] HUD frame filled; mark ring, dark bumpers, backglass and flying points built
- [ ] Art reviewed in the gallery in three batches; map rebuilt on real pieces; lag test rerun
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should balls bump each other at full `BumpScale` on a table this busy? Lower to 0.6 if the lag test passes only narrowly, but check a ram can still aim a rival at a bumper.
- If the flippers throw a marked ball straight back to the bumpers, is waiting out a mark still a choice?
- Is the middle of the table too empty now? A pair of posts to bank off would be the first thing to try, but each new knock adds launches.

## Playtest notes

None yet.
