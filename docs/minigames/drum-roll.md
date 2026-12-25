# Drum Roll

**Status:** spec only, written 20 December 2026, scoring rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#27-drum-roll); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Giant drumsticks beat a giant drum: be nearest the stick to own its ring, jump the red ones, stay down for gold, and take a point off everybody your ring catches |
| Three words | Own the beat |
| Format | Free-for-all, fight for each ring through one song, nobody goes out |
| Length | 76 s (the song) |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. Rings are data from the server clock; each ball judged on its own machine (owner-judged result); a song authored with its strike table |
| Modules | Score (`Unit` "points"), Timer (`Duration` 76, the song's length) |
| Folder | `Content/BallMania/Minigames/DrumRoll` |
| Theme | Concert stage: the arena is the skin of a huge bass drum under stage lights, speakers and a crowd of balls |

## Rules

1. Balls start spread round the drum skin (12 `BP_MinigameSpawn` markers).
2. **The song is the level.** The time and colour of every strike are written in a table against the song's beats (see Sound). The host starts the song; every machine reads strikes from the server clock.
3. **A strike:** a stick's shadow and a painted circle of radius `HubRadius` (250) show where it will hit, 2 s before (1.5 s in the fast part). On the beat the stick hits, and a ring spreads from the edge of that circle at `RingSpeed` (1200) until it passes the rim. One strike at a time; the two sticks take turns.
4. **Own the ring:** the ball nearest the middle of the circle when the stick hits owns the ring and scores `OwnPay` (2). It must be inside the circle.
   - Owners per ring (`RingOwners`): 1 with 2 to 4 players, the nearest 2 with 5 to 8, the nearest 3 with 9 to 12. Each scores 2.
   - If nobody is in the circle, nobody owns the ring. It still spreads, still pays for a jump and still catches people.
   - A ring never touches a ball that was inside its own circle at the beat. Owners, and those who fought them there, are safe from it and score nothing for jumping it.
5. **Red rings run along the skin.** Be in the air as one passes (ball bottom at least `ClearZ`, 20, above the skin) and you score `JumpPay` (1). Any jump that clears it counts; there is no hidden timing.
6. **Gold rings float at jump height** (ball bottom from `GoldLow` 50 to `GoldHigh` 230 above the skin, which covers the whole top of a jump). Stay down. Being safe pays nothing.
7. **Caught** by either ring: you are shoved outward, can't jump for `StaggerSeconds` (1 s), and lose `CatchPay` (1) point, never below 0. That point goes to one of the ring's owners.
   - With several owners the catches are dealt out in turn, starting with the nearest.
   - A victim on 0 has nothing to give, so nobody is paid. If the ring has no owner the point is simply lost.
8. **Contact:** ordinary bumps and boosts. Shoving a rival out of the circle before the beat is the fight.
9. **Where the stick goes:** the circle's middle is the drum's centre or one of six spots round it. Each strike is at a spot next to the last one, at most 900 away (1000 on the large drum), and **never the same spot twice running**.
   - The host picks among those neighbours `SpotLead` (0.5 s) before the shadow is due, and sends the spot with the time to show it, so every machine draws it at the same moment.
   - On every second strike it leaves out the spot the leader would reach first. That is the catch-up, along with rivals taking points for the leader's mistakes.
   - The last strike is always at the centre, so the one before it never is.
10. **No impossible moments.** Strikes of one colour come every 2 s, then every 1.5 s from 40 s. A change of colour always gets a full 2 s. So a red and a gold are at least about 1.17 s apart when they reach you, longer than a jump (1.06 s).
11. **The end:** from 70 to 74 s both sticks roll on the middle and start no new rings, while the last circle shows in the centre for the whole 4 s. "LAST BEAT! DOUBLE!" At 74 s one red ring starts there, and everything about it is double (`LastMult` 2): 4 to own it, 2 to jump it, 2 lost to an owner if it catches you (or 1, if that is all you have). The song ends at 76 s. Most points wins.
12. **Nobody falls out.** The rim is walled with invisible Pawn-only walls (800 high).

**Why jumping all the time loses:** constant jumping clears about 9 red rings in 10, but gold catches it about 4 times in 5 and takes a point each time, and the second without a jump can cost the next red ring too.

### Scoring, 25 December 2026

In the first version every ball played the same song alone: 1 point for a cleanly timed jump, 2 near the strike, gold cost 1, and ramming a jumping rival slammed them down. A rival's mistake gave you nothing, a jump could clear a ring and still not pay, a red and a gold ring could arrive together, and it ended in eight rings a quarter of a beat apart, like the Lightning Rod barrage Richard had removed. Compared on paper only:

| Option | Verdict |
|---|---|
| **Your ring** | **Chosen.** Everybody is always doing something: racing for the next strike while jumping the last ring. Mistakes pay a rival, so people care about each other |
| Clean jumps and slams (the old rules) | Solo, hard to read, and a mess at the end |
| Streaks that pay more | The best player pulls further ahead, and still plays alone |
| Caught and you're out | Another last-ball-wins game, much like jumping gates in Gate Crashers |
| Slam down to send your own ring | The most direct attack, but twelve players' rings at once can't be read, and the song stops mattering |

After a second look, being caught costs a point. Without that, mashing jump paid well, and a ball that stood still was a free point for every owner. Each catch also pays only one owner, or the last ring could have been worth 22 in a full game; now it is 10 at most.

## Round timeline

The song is 120 beats a minute in 4/4: a bar is 2 s, a beat 0.5 s.

| Time | Bars | What happens |
|---|---|---|
| Intro | | The shared sweep over the drum; the song's count-in plays during the countdown |
| 0 to 4 s | 1 to 2 | Kick drum and hi-hat only: the beat is learned. The first circle shows at 2 s |
| 4 to 40 s | 3 to 20 | One strike a bar, on beat 1. The first two are red, the third is gold, then two red for each gold (gold at 8, 14, 20, 26, 32 and 38 s) |
| 40 s | 21 | Shout "FASTER!" |
| 40 to 70 s | 21 to 35 | The same two reds and a gold, 1.5 s between two reds (3 beats) and 2 s at each change of colour (4 beats): strikes at 40, 41.5, **43.5**, 45.5, 47, **49**, 51, 52.5, **54.5**, 56.5, 58, **60**, 62, 63.5, **65.5**, 67.5 and 69 s, gold in bold |
| 70 to 74 s | 36 to 37 | Both sticks roll on the middle, no new rings (the one from 69 s runs out by about 71 s). The last circle shows in the centre. Shout "LAST BEAT! DOUBLE!" |
| 74 to 76 s | 38 | One red ring from the centre on beat 1, worth double, then the song's last hit at 76 s |
| 76 s | | Results by score |

That is 36 rings: 25 red and 11 gold.

## Tuning

All on `BP_MG_DrumRoll_GM`, category `Tune`, except the per-ball judging values, which are on `BP_DRm_PC` (category `Tune`) because the owner judges. Change the defaults, not the graph. Strike times are in the pattern table, not here.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `RingSpeed` | 1200 | Give less warning | Give more time to read rings, but red and gold can then reach you too close together (rule 10) |
| `TelegraphBeats`, `TelegraphBeatsFast` | 4, 3 | More warning | |
| `HubRadius` | 250 | Easier to get in, less of a fight | More shoving |
| `RingOwners` (2 to 4, 5 to 8, 9 to 12 players) | 1, 2, 3 | A calmer crowd at each strike | A rougher one |
| `OwnPay`, `JumpPay`, `CatchPay` | 2, 1, 1 | Owning, jumping or catching matters more | |
| `LastMult` | 2 | The last ring decides more rounds | 1 turns it off |
| `SpotLead` | 0.5 s | | Late shadows for clients |
| `ClearZ` (PC) | 20 | | |
| `StaggerSeconds` (PC) | 1 s | Punish being caught | Forgive it |
| `ShoveSeconds` (PC) | 0.3 s | A longer shove outward | A shorter one |
| `GoldLow`, `GoldHigh` | 50, 230 | | |
| `JumpZ` (PC) | 520 | Above about 1.17 s in the air (570) red and gold can become impossible | Less time over a red ring |
| `AudioOffset` (PC) | 0.03 s | Draw strikes later (if they look early against the sound) | Earlier |
| `DriftMax` (PC) | 0.06 s | | Resync the song more often |

Check against the ball: a jump at 520 is airborne about 1.06 s, reaches about 138, and is above 20 for about 0.98 s and above 50 for about 0.85 s. Between colours, 2 s minus 1000 / 1200 leaves 1.17 s.

## Player counts

| Players | Drum | Owners per ring | Notes |
|---|---|---|---|
| 2 | Small (radius 1600) | 1 | The race to each circle is a one-on-one shove. Losing it, you can still score 1 with a good jump, or give away a point. No AI |
| 3 to 4 | Small | 1 | |
| 5 to 8 | Small | 2 | Crowds at the circles |
| 9 to 12 | Large (radius 2000, `BP_ArenaExtension`, `MinPlayers` 9) | 3 | Spots move out to radius 1000. If the crowd is too rough, raise the owners before adding a stick |

## Finishing order

The Score module ranks by total. Ties share a place and go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points". Scores go down as well as up: `AddScore` takes a negative amount (Lightning Rod already took points that way). Never take more than the victim has.

## Controls

`BP_DRm_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Getting to the next circle in time |
| `JumpZ` | 520 | About 1.06 s in the air and 138 high, so nobody clears a gold ring by jumping high and there is always time between colours. Don't change it without redoing the sums under Tuning |
| `bCanBoost` | on, "BOOST" | Rushing to a circle, and shoving rivals out of it |
| `BoostPower` | 3.0 | Default |
| `bBoostSteer` | on | |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.8: bumps on the drum shouldn't throw balls clear across it.

## Arena

Units are cm, relative to the skin at `FloorZ` 2000. `ArenaCentre` is the skin's centre. `ViewScale` 1.2.

```
          top view (not to scale)
            .-- rim r 1600 (walls 800 high) --.
          /     o spot       o spot             \
         |  o spot     o centre     o spot       |    6 spots at r 900, every 60 degrees
          \     o spot       o spot             /
            '----------------------------------'
          side: skin flat at z 0; gold ring band 50 to 230 above
```

- **Skin:** a flat disc of radius 1600 (large 2000). Flat, matte, pale: the safe floor. It never moves; the ring ripple is drawn on top and has no collision.
- **Rim:** a hoop 60 above the skin and 100 wide round the edge (solid), with invisible Pawn-only walls 800 high on its outer edge.
- **Strike spots:** the centre plus six at radius 900, every 60 degrees (large: radius 1000), numbered 0 (centre) to 6. Every spot is next to the centre and to the one on either side of it. The table gives the time and colour of a strike; the host picks the spot.
- **Spawn markers:** 12 on a circle of radius 1300, 92 above the skin.
- **The sticks** hang over the drum on a lighting truss 1800 up and swing down to the spot in turn. They are visual only: no collision.
- **Around the drum:** the stage floor (z -300, off the drum, unreachable behind the walls), speaker stacks, cymbals, a lighting truss and a crowd of cheering balls in the dark. Nothing tall within 2200 x `ViewScale` of the centre except the truss, which must sit outside the intro sweep's path (check with captures).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DrumRoll_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StartSong` (in `StartRound`: sets `SongStartAt`), `PickSpot` (0.5 s before each shadow), `JudgeOwners` (about 0.35 s after each beat), `JudgeResult` and `SettleCatch` (see Networking), `RingSweep` (0.1 s: works out any ring nobody reported); game-state class `BP_DRm_GS`, controller `BP_DRm_PC`, pawn `BP_DRm_Ball` |
| `BP_DRm_GS` | `BP_Minigame_GS` | Replicated: `SongStartAt`, `Spots` (the chosen spot for each strike so far, by id), `Owners` (up to three player states for each of the last few rings), `bBigDrum`. Builds the strike list (`Strikes`: id, time, colour, stick, when to show) from `DT_DRm_Pattern` on every machine, identically. `bHideCount` on |
| `BP_DRm_PC` | `BP_Minigame_PC` | Judging Tune values; `RingTick` (local: finds rings passing its own ball, judges, reports, shoves); the song player (`SongTick`: start, seek, resync); `bUseHudFrame` and `FeedHud` |
| `BP_DRm_Ball` | `BP_Character` | `StaggerUntil` (local), `ApproachRing` component (see UI), a blob shadow |
| `BP_DRm_Rings` | Actor, placed once, not replicated | Draws every live ring on every machine from `Strikes`, `Spots` and the server clock: the painted circle and stick shadow before a strike, then instanced arc segments for red rings on the skin and gold hoops in the air, with a stripe in the owner's colour |
| `BP_DRm_Stick` | Actor, placed twice, not replicated | Swings to every second strike, from the clock. Both roll on the middle from 70 to 74 s |
| `DT_DRm_Pattern` | Data table of `S_DRm_Strike` (`Bar`, `Beat`, `Kind` red or gold, `Mult` 1 or 2) | Imported from the CSV that `Tools/audio/drum_pattern.py` writes. |
| `DA_MG_DrumRoll` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (built by Roll Up, Roll Up; specified in [roll-up-roll-up.md](roll-up-roll-up.md#the-owner-judged-result-shared-piece)), with the position history part (1.5 s). The bump referee already keeps a history of every ball, but only about 0.48 s of it (40 samples, 12 ms apart): enough for `JudgeOwners`, too short for `RingSweep`, which looks back a second.
- **Warning circle:** the `SM_Telegraph_Disc` and `SM_Telegraph_Ring` meshes, drawn by `BP_DRm_Rings` itself from the server clock: a filled disc for red, a ring only for gold, so the two differ in shape as well as colour.
- **Fun log.** Events: `score`, `lead`, `own`, `ring` (value = result: 0 caught, 1 jumped, 2 safe), `catch` (value = the owner's index), `resync`, `idle`.
- **World pop** (`UI/Widgets/WBP_WorldPop`), for "+2", "+1" and "-1" over a ball.

## Networking

- **Rings are data.** A ring is a strike from the table: start time and colour, plus the spot the host picked. Its radius at any moment is `HubRadius` + `RingSpeed` x (server time - start). Only `Spots` and `Owners` replicate; every machine computes the rest from `DT_DRm_Pattern` and `SongStartAt`.
- **Spots are sent early.** The host adds a strike's spot to `Spots` 0.5 s before its shadow is due (`ForceNetUpdate`), and each machine shows it at the server time in the strike list. Nobody sees the next circle first.
- **Owners are the host's.** About 0.35 s after the beat, when the news of every ball has arrived, `JudgeOwners` reads where each ball was at the beat from its history and writes the nearest `RingOwners` balls inside the circle to `Owners`. Equal distances go by lot. The stripe, "+2" and the pay come from that. Until then the ring is plain.
- **Rings are owner-judged.** Each machine judges its own ball against each ring as it passes, because a jump's timing against a ring is finer than the lag. The player sees the ring where its own clock puts it, and is judged against what it sees.
- **What is sent** (`ReportResult`), once per ring per ball: `Kind` "ring", `Value` = result (0 caught, 1 jumped, 2 safe), `Data` = (ring id, distance from the strike spot, ball height), `At` = when the ring reached the ball. A ball inside the circle at the beat sends 2.
- **The host's sanity checks** in `JudgeResult` (each refusal logged with a code):
  1. The ring id exists and `At` is within its life (from its start to when it passes the rim); one report per ring per ball.
  2. The host's `PosAt` for that ball, between `At` and `At` + ping + 0.2 s, is within `RingSlack` (250) of the ring's radius at `At`. For a ball that says it was in the circle: within `HubRadius` + 50 of the spot at the beat.
  3. For a red ring jumped (1): in the same window, the ball's bottom is above the skin + `ClearZ`.
  4. For a gold ring called safe (2): in the same window, the ball is at some moment below `GoldLow`.
- **Catches wait for the owners.** `SettleCatch` holds a caught report until `Owners` is known, then takes the point (if the victim has one) and gives it to the next owner in turn, in the order the catches happened.
- **Nothing can be skipped.** `RingSweep` on the host looks at each ball 1 s after a ring passed it. With no report, the host works out the result itself from the ball's history. At 76 s it settles the last ring at once, before the results.
- **The shove is local.** The owner shoves its own ball outward by replacing its input for `ShoveSeconds` (0.3 s), and ignores its jump for `StaggerSeconds` (input, so it is predicted like any other move). No launch, no correction.
- **Risk: shoves at the beat.** At 150 ms the ring may go to the ball that looked second on one screen. The host's answer is the same for everybody.

### The music sync plan

- `SongStartAt` (server time) is set by the host in `StartRound` to now + 0.5 s, and replicates on the game state.
- Each machine starts `S_Music_DrumRoll` when its server clock reaches `SongStartAt`, with `StartTime` = max(0, now - `SongStartAt`), so a late joiner or a slow client seeks into the song rather than starting it late.
- Strikes, sticks and rings are drawn from the clock, **never from the audio's playback position**. The audio is made to follow the clock, not the other way round.
- Each machine checks every 2 s: playback time (from `OnAudioPlaybackPercent` times the song's length) against now - `SongStartAt`. If they differ by more than `DriftMax` (0.06 s), it restarts the song at the right point and logs `resync`. This should only happen after a hitch.
- `AudioOffset` (0.03 s) shifts the drawing of strikes later to match the audio device's output delay. Tune it by eye and ear on Richard's machine.
- The server clock on a client is off by up to half the round trip; at 150 ms a client's song and rings can both be 75 ms off the host's. They are off together, so they still agree with each other on that client, and that client judges its own ball. That is the point of judging on the owner.
- The dev menu's GAME SPEED can't change the song's speed. Drum Roll ignores it (the game mode resets time dilation to 1 at `StartRound`), and the dev doc should say so when the game is built.

## UI

**Definition:**

- `DisplayName` DRUM ROLL.
- `Tagline` "Own the beat".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Be nearest the stick to own its ring: 2 points." / "Jump red rings for 1 point. Stay down for gold." / "Get caught and its owner takes 1 point off you."
- `Controls`: Move, Jump, Boost.
- `AccentColour` stage red (0.9, 0.15, 0.25).
- `Icon`: a ball jumping a red ring on a drum skin.

**Briefing:** the shared screen, with move, jump and boost rows.

**Ring preview** (the depth and timing cues; all four must agree):

1. **The ring itself**, drawn by `BP_DRm_Rings`:
   - Red: a ripple band on the skin, 60 wide and 40 tall at its crest, red with a white crest line. Built from instanced arc segments (`SM_Drum_RingSeg`, about 90 long each) placed round the current radius every frame.
   - Gold: a glowing gold hoop at the gold band's middle height (about 165 above the skin, 30 thick) from `SM_Drum_GoldSeg`, **with a thin dark line on the skin directly under it** so its position reads from above.
   - A stripe in the owner's ball colour runs round it once the owner is known (up to three stripes). Your own ring is brighter on your screen.
2. **Approach circle** (`BP_DRm_Ball.ApproachRing`, your own ball only): a ring on the skin round your ball for the next ring that will reach you.
   - Radius = 40 + 300 x clamp(`TimeToArrive` / 1.0, 0, 1), where `TimeToArrive` = (your distance from its strike spot - its radius) / `RingSpeed`. It closes onto your ball's outline as the ring arrives.
   - Red ring coming: a solid red circle. Gold ring coming: a dashed gold circle with a down chevron. Nothing shows for a ring that can't touch you.
   - The ring after the next shows as a faint thin circle, so two close rings read as two.
3. **Blob shadow** under every ball (a dark disc, radius 25 shrinking slightly with height) for reading who is in the air.
4. **Beat lamp:** the HUD frame's meter (below).

**HUD:** the shared HUD frame (`bUseHudFrame`, filled in `FeedHud`). No HUD widget of this game's own.

- **Beat lamp:** `SetMeter`, filling up to the next strike in that ring's colour, with a drumstick icon that is full on the beat. The tag says "JUMP" for red and "STAY DOWN" for gold, and "x2" on the last ring.
- **Your own state:** `SetStatus`, "YOUR RING!" in your colour while a ring you own is spreading, "NO JUMP" while you are staggered.
- Clock, scores and the boost ring come from the frame itself.

**In the world:**

- **Strike circle:** radius 250, painted on the skin with the stick's shadow closing onto its middle, 2 s before (1.5 s in the fast part). Red and filled for a red strike, a gold ring only for a gold one.
- **Your ball:** the approach circle is your ball's marker. Add the playbook's white arrow 80 above it too, since 12 balls jump at once.
- **Numbers:** gold "+2" over a new owner, white "+1" on a jumped ring, red "-1" over a caught ball.

**Your own news:**

- "YOUR RING! +2" (gold, `PushAlert`).
- "CAUGHT RED! +1" (gold, `PushFeed`) for an owner, with the victim's name.
- "CAUGHT! -1" (red, `PushValue`) for the victim.

**Shouts** (global moments only): "FASTER!" at 40 s, "LAST BEAT! DOUBLE!" at 70 s.

**Camera:** the default follow camera, pitched down to 30 degrees so the rings around the ball show. A caught player gets a short camera shake.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/drum_stage.py`; import with `Tools/drumroll_import.py`; map with `Tools/drumroll_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Drum_Skin` | Disc radius 16 m, 0.2 m thick, a printed logo ring near the edge. Origin at the centre of the top | `Skin` (`MI_Kit_DrumSkin`), `Logo` (`MI_Kit_DrumShell`) | One flat convex box |
| `SM_Drum_SkinLarge` | The same at radius 20 m | Same | One flat box |
| `SM_Drum_Shell` | The drum body under the skin: radius 16.4 m, 4 m deep, with 16 tension rods and lugs. Origin at the top centre (skin height) | `Shell` (`MI_Kit_DrumShell`), `Chrome` (`MI_Kit_Silver`) | None (the skin and rim collide) |
| `SM_Drum_ShellLarge` | The same at radius 20.4 m | Same | None |
| `SM_Drum_Rim` | Hoop, inner radius 16 m, 1 m wide, 0.6 m above the skin, chamfered. Origin at the centre of the skin | `Chrome` | 24 box hulls (`UCX_`) round the ring |
| `SM_Drum_RimLarge` | The same at radius 20 m | Same | 24 box hulls |
| `SM_Drum_Stick` | Giant drumstick 12 m long, 0.5 m across, a round tip. Origin at the grip end (the pivot) | `Wood` (`MI_Kit_DrumStick`), `Tip` (`MI_Kit_Cream`; gold strikes swap it to `MI_Kit_DrumGold` by a material override) | None |
| `SM_Drum_RingSeg` | A ripple segment: 0.9 m long along X, 0.6 m wide, 0.4 m tall at the crest, a white crest stripe. Origin at its bottom centre | `Ring` (`MI_Kit_DrumRing`), `Crest` (`MI_Kit_MilkWhite`; tinted to the owner's colour) | None |
| `SM_Drum_GoldSeg` | A hoop segment: 0.9 m long, 0.3 m thick round tube with a thin stripe. Origin at its centre | `Gold` (`MI_Kit_DrumGold`), `Crest` (as above) | None |
| `SM_Drum_Truss` | Square lighting truss 2 m section, 40 m long, for a square rig over the drum at 18 m. Origin at one end, centre | `Truss` (`MI_Kit_Iron`) | None |
| `SM_Drum_Can` | Stage spotlight can, 0.8 m. Origin at the clamp | `Can` (`MI_Kit_DrumSpeaker`), `Lens` (`MI_Kit_DrumLens`) | None |
| `SM_Drum_Speaker` | Speaker stack 3 x 2 x 6 m with two big cones. Origin at the foot | `Cab` (`MI_Kit_DrumSpeaker`), `Cone` (`MI_Kit_Iron`) | None |
| `SM_Drum_Cymbal` | Cymbal on a stand, 3 m dish, 6 m tall. Origin at the foot | `Brass` (`MI_Kit_Brass`), `Stand` (`MI_Kit_Silver`) | None |
| `SM_Drum_Stage` | Stage floor 60 x 40 m, 3 m below the skin, with a front lip. Origin at the centre of the top | `Floor` (`MI_Kit_DrumStage`) | One flat box |

Reused: `BP_PvB_NPC` (Kind 1, cheering) as the crowd of balls in front of the stage, with hats; `MI_Kit_Silver`, `MI_Kit_Brass`, `MI_Kit_Iron`, `MI_Kit_Cream`, `MI_Kit_MilkWhite`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_DrumSkin` | Pale cream (0.88, 0.84, 0.74) | `Variation` 0.06. Safe floor: pale and matte, so red and gold stand out |
| `MI_Kit_DrumShell` | Deep sparkle blue (0.06, 0.12, 0.45) | Roughness 0.4 |
| `MI_Kit_DrumRing` | Red (0.95, 0.08, 0.12) | Emissive strength 1.5. The hazard: strong contrast |
| `MI_Kit_DrumGold` | Gold (1.0, 0.7, 0.1) | Emissive strength 3, green kept below red |
| `MI_Kit_DrumStick` | Pale maple (0.85, 0.65, 0.4) | |
| `MI_Kit_DrumStage` | Dark plum (0.08, 0.04, 0.1) | |
| `MI_Kit_DrumSpeaker` | Near black (0.03, 0.03, 0.04) | |
| `MI_Kit_DrumLens` | Warm white | Emissive strength 4 |

**Map** (`Tools/drumroll_build.py`, safe to rerun): skin, shell and rim in both sizes tagged `NoExtension` / `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9, `BP_DRm_Rings`, two `BP_DRm_Stick`s on the truss, the stage, speakers, cymbals, spotlight cans, the crowd, invisible walls for both sizes, 12 spawn markers, and a dark sky with coloured spotlights on the drum (the skin must stay bright: light it from above).

Add a `Gallery/Drum` group to `KitGallery`.

## Sound

The song is the level, so it is made first in stage 1 (a plain click-track version is enough for the grey-box) and finished in stage 5.

**`S_Music_DrumRoll`:** 120 beats a minute, 4/4, 38 bars, 76 s, **not looping**. Plain synthesised drum kit, bass and a lead, in the style of the other generated tracks.

| Bars | Section | Music |
|---|---|---|
| 1 to 2 | Intro | Kick on every beat, hi-hat on the off-beats. Played from the countdown so the beat is already going at GO |
| 3 to 8 | Verse 1 | Bass enters. A big tom hit on each red strike, a bell on each gold one |
| 9 to 14 | Verse 2 | Lead enters |
| 15 to 20 | Chorus | Full kit, louder |
| 21 to 35 | Faster | The intense part: double-time hi-hat, rising lead, strikes on every third or fourth beat |
| 36 to 37 | Drum roll | A snare roll building over 4 s. Sound only, no new rings |
| 38 | Last beat | One huge drum hit and a cymbal crash on beat 1, ringing out to 76 s |

There is no separate intense track: the song's own fast part (from 40 s) is its intense version. That differs from the playbook's rule on purpose.

**How the strike table is authored against the song:**

- One source: `Tools/audio/drum_pattern.py` lists every strike as (bar, beat, kind, mult). The script checks that a change of colour always has 4 beats and that no two strikes are closer than 3.
- `Tools/audio/make_drum_audio.py` imports that list, writes the song with a tom hit exactly on each red strike's beat and a bell on each gold one, and writes `Imports/Audio/drum_roll_pattern.csv`.
- The CSV is imported as `DT_DRm_Pattern`. Change the pattern, rerun the script, reimport both: the song and the strikes can't drift apart. The spot isn't in the table, because the host picks it live.
- Strike time = `SongStartAt` + (bar - 1) x 2 + (beat - 1) x 0.5. The circle shows `TelegraphBeats` before (`TelegraphBeatsFast` from 40 s, 8 beats for the last strike), and the stick swings in time to land on the beat.

**Other sounds:**

| Sound | Source | Use |
|---|---|---|
| `S_Drum_Shadow` | New | A rising whoosh as a stick shadow appears. It is the warning; it must be heard |
| `S_Drum_Own` | New | The ring is yours: a bright cymbal choke |
| `S_Drum_Jumped` | New | A light click as you clear a red ring |
| `S_Drum_Caught` | New | A dull boing when a ring catches you |
| `S_Drum_Crowd` | New, 12 s loop | The crowd, louder in the fast part |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_drum_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Does jumping the rings feel like playing the song? Does each ring look as if it lands on the beat?
2. Do you race for the next circle while jumping the last ring, or pick one and ignore the other?
3. Is it clear whose ring it is, and who took your point?
4. Is the shoving at the circle fun, or too rough with a full field? If so, raise `RingOwners`.
5. Are the rings still the main thing, and not just standing on a spot?
6. Mashing jump must be a bad plan. Try it: it should end well under half of what trying gets you.

**Script:** `Tools/mp_test/drum_round.py`, host and one client.

1. The client stands in a circle at the beat with the host outside it: the client gets 2 and both windows show its stripe. With both inside, the nearer one owns it.
2. The client jumps a red ring: 1. It stays down for a gold one: 0, and no penalty.
3. The host's ring catches the client: 1 point moves from the client to the host, and the client can't jump for 1 s. A client on 0 loses nothing and pays nothing.
4. The client skips its reports (a test flag) and stands in a red ring: the host works out the catch itself.
5. The spot is never the same twice running, and both windows show each circle at the same server time.
6. The client mashes jump for one whole song while the host jumps by the strike list: the client ends under half the host's score. Run this step again with four windows, one of them mashing.
7. The last ring pays double, the song is still in time on both machines at the end, both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Drum Roll to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Own the beat"). In its body link docs/minigames/drum-roll.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Drum Roll grey-box from docs/minigames/drum-roll.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md. It needs the owner-judged result (docs/minigames/roll-up-roll-up.md) with a
position history of 1.5 s (the bump referee's is too short for RingSweep). If either isn't built yet, build it
first as that spec describes.
- Create it with Tools/new_minigame.py ("DrumRoll", "DRUM ROLL", modules ["Score", "Timer"]), Timer Duration 76.
- Write Tools/audio/drum_pattern.py with the strike table from the Round timeline, and a first
  Tools/audio/make_drum_audio.py that makes a plain 76 s click track (kick on every beat, a tom on each strike)
  and the pattern CSV; import both (DT_DRm_Pattern).
- Build the drum from an engine cylinder at the sizes in the Arena section, the rim, invisible walls and 12
  spawn markers from a rerunnable Tools/drumroll_build.py. Draw rings with instanced cubes as segments.
- Write the song start and resync, the strike list from the clock, the host's spots and ring owners, each
  machine's own ring judging, shove and reports, the host's checks, catches and RingSweep, with every Tune
  variable as a default.
- Build the approach circle now (it is the game's readability, so it can't wait) as a plain
  ring; use the shared HUD frame otherwise. Fill DA_MG_DrumRoll and leave it disabled until Richard has played it.
Then play one full song with a host and one client and check every rule once, mashing jump included.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't start
art or custom UI.
```

**Stage 2: network**

```
Network-test Drum Roll (docs/minigames/drum-roll.md, Networking, music sync plan and What to check sections). Write
Tools/mp_test/drum_round.py as the spec describes and run it with a host and one client, including
the mashing client and the skipped reports. Check every ring's owner, result and score from the client
side as well as the host, and log the song's drift on the client. Fix what fails, then record results and
lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Build the Drum Roll HUD and ring preview from the UI section of docs/minigames/drum-roll.md and the UI style
in docs/unreal/conventions-and-resources.md, on the shared HUD frame: the beat lamp, the strike circle and
stick shadow, the approach circle (red and gold), the owner's stripe, the gold ring's floor line, the numbers
over balls and the alerts. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Drum Roll art from the Art section of docs/minigames/drum-roll.md, following docs/art-kit.md. Write
Tools/blender/assets/drum_stage.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/drumroll_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_Drum* instances after checking the names are free),
and add a Gallery/Drum group to KitGallery. Show me captures of each piece in the lit gallery before placing
them.
After I approve, switch Tools/drumroll_build.py from grey-box to the real pieces (ring segments too), place the
crowd from BP_PvB_NPC, set the stage lighting so the skin stays bright, and check the intro sweep clears the
truss with captures along its path.
```

**Stage 5: sound**

```
Finish the Drum Roll song and sounds from the Sound section of docs/minigames/drum-roll.md: extend
Tools/audio/make_drum_audio.py (modelled on make_zombie_audio.py) from the click track to the full song
section by section, keeping every strike on its beat from Tools/audio/drum_pattern.py, plus the effects.
Import them, reimport DT_DRm_Pattern, wire the sounds, and set AudioOffset by checking a recorded play-through
against the strike times. Tell me which ones I need to listen to; the song's feel can't be judged by script.
```

**Stage 6: playtest and docs**

```
Drum Roll has been played by hand; my notes are below. Turn each note into a tuning change, a pattern change
or a rule change, explain each in the spec's Playtest notes, apply them (rerun the pattern and song scripts
for pattern changes), and add what was learned to docs/implementation.md and docs/minigame-framework.md. Tick
the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered; Richard enables it after playing
- [ ] Pattern script, click track and data table made; song starts and resyncs from the clock
- [ ] Grey-box playable with the approach circle
- [ ] Mashing jump ends under half of a trying player's score, with 2 and with 4 players
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full song; ring sweep works
- [ ] HUD frame filled; strike circle, approach circle, beat lamp, stripes and alerts built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Song and sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is the race to the circle too close to Buzzer Round's BE ON RED or Hey Presto's spotlights? Only the instant of the beat counts here, and the rings have to stay the main thing. If they don't, lower `OwnPay` to 1 first.
- Is "-1" for being caught too harsh for a beginner, who may sit on 0 for a while?
- Does the dev menu need a way to skip to a song section for testing (a `DevSkipTo` on the game mode)?

## Playtest notes

None yet.
