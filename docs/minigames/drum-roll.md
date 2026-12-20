# Drum Roll

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#27-drum-roll); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Giant drumsticks beat a giant drum: jump each red ring as it spreads, stay down for the gold ones, in time with the song |
| Three words | Jump the rings |
| Format | Free-for-all, score through one song, nobody goes out |
| Length | 76 s (the song) |
| Players | 2 to 12 (best 4 to 10) |
| Cost | M. Rings are data from the server clock; each ball judged on its own machine (owner-judged result); a song authored with its strike table |
| Modules | Score (`Unit` "points"), Timer (`Duration` 76, the song's length) |
| Folder | `Content/BallMania/Minigames/DrumRoll` |
| Theme | Concert stage: the arena is the skin of a huge bass drum under stage lights, speakers and a crowd of balls |

## Rules

1. Balls start spread round the drum skin (12 `BP_MinigameSpawn` markers).
2. **The song is the level.** Every strike is written in a table against the song's beats (see Sound). The host starts the song; every machine reads strikes from the server clock.
3. **A strike:** a drumstick's shadow appears on the skin `TelegraphBeats` (2 beats, 1 s) before, with a ring shrinking onto the spot (the telegraph kit). On the beat the stick hits and a ring spreads from that spot at `RingSpeed` (800) until it passes the rim.
4. **Red rings run along the skin.** As a red ring passes your ball:
   - **Clean:** you are in the air (ball bottom at least `ClearZ`, 20, above the skin) **and** you took off between `CleanEarly` (0.7 s) and `CleanLate` (0.05 s) before it reached you. Pays `CleanPay` (1), or `NearPay` (2) if you were within `NearRadius` (600) of the strike spot.
   - **Over:** in the air, but you took off earlier than that. No points, no penalty.
   - **Bonk:** on the skin. You are shoved outward from the strike for `StaggerSeconds` (0.7) and your input is ignored meanwhile. No points lost.
5. **Gold rings float at jump height** (ball bottom from `GoldLow` 50 to `GoldHigh` 230 above the skin). As one passes:
   - on the skin, or above it at the very top of a jump: safe, no points;
   - inside the band: bonk, and lose `GoldLoss` (1) point (not below 0).

   A few gold rings come from 22 s; from 40 s every other strike is gold.
6. **Slam:** ram a rival who is in the air (boosting, or closing faster than `SlamSpeed` 500) and they are slammed down onto the skin (`SlamDown` 900), so the next red ring bonks them.
7. **The drum roll:** in the last 6 s the sticks roll from the centre: eight rings a quarter-beat apart, then one gold crash ring on the last beat.
8. **Nobody falls out.** The rim is walled with invisible Pawn-only walls (800 high).

## Round timeline

The song is 120 beats a minute in 4/4: a bar is 2 s, a beat 0.5 s.

| Time | Bars | What happens |
|---|---|---|
| Intro | | The shared sweep over the drum; the song's count-in plays during the countdown |
| 0 to 4 s | 1 to 2 | Kick drum and hi-hat only, no strikes: the beat is learned |
| 4 to 16 s | 3 to 8 | Verse 1: one red strike per bar, on beat 1, the spots in turn |
| 16 to 28 s | 9 to 14 | Verse 2: red strikes on beats 1 and 3. From bar 12 (22 s) one gold strike every other bar, on beat 3 |
| 28 to 40 s | 15 to 20 | Chorus: two sticks, red strikes from two spots on beats 1 and 3 |
| 40 s | 21 | Shout "GOLD RINGS!" |
| 40 to 56 s | 21 to 28 | Red on beat 1, gold on beat 3, one stick then two |
| 56 to 70 s | 29 to 35 | Finale: beats 1, 2 and 3, red and gold mixed, two sticks |
| 70 to 74 s | 36 to 37 | The drum roll: eight red rings from the centre, a quarter-beat apart. Shout "DRUM ROLL!" |
| 74 to 76 s | 38 | The crash: one gold ring from the centre on beat 1, then the song's last hit at 76 s |
| 76 s | | Results by score |

## Tuning

All on `BP_MG_DrumRoll_GM`, category `Tune`, except the per-ball judging values, which are on `BP_DRm_PC` (category `Tune`) because the owner judges. Change the defaults, not the graph. Strike times are in the pattern table, not here.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `RingSpeed` | 800 | Give less warning | Give more time to read rings |
| `TelegraphBeats` | 2 | More warning | |
| `ClearZ` (PC) | 20 | | |
| `CleanEarly`, `CleanLate` (PC) | 0.7 s, 0.05 s | Make clean jumps easier (but mashing gains) | Make timing count more |
| `CleanPay`, `NearPay`, `NearRadius` | 1, 2, 600 | Pull balls toward strikes | Let balls sit back |
| `StaggerSeconds` (PC) | 0.7 s | Punish bonks | Forgive them |
| `GoldLow`, `GoldHigh` | 50, 230 | | Narrow the gold band |
| `GoldLoss` | 1 | Punish jumping at gold | |
| `SlamSpeed`, `SlamDown` | 500, 900 | Make slams rarer, harder | |
| `JumpZ` (PC) | 0 (keep 700) | | |
| `AudioOffset` (PC) | 0.03 s | Draw strikes later (if they look early against the sound) | Earlier |
| `DriftMax` (PC) | 0.06 s | | Resync the song more often |

Check against the ball: a jump is airborne about 1.43 s and clears 20 for about 1.38 s, so a ball that takes off 0.05 to 0.7 s before a ring is still well up when it passes. A clean window of 0.65 s out of every jump cycle is what makes timing count.

## Player counts

| Players | Drum | Sticks | Notes |
|---|---|---|---|
| 2 | Small (radius 1600) | 1, 2 in the chorus | Slams are rare; it's a rhythm duel. No AI |
| 3 to 4 | Small | 1, 2 in the chorus | Racing to the strike spot for the 2 |
| 5 to 8 | Small | 2 from the chorus on | Crowds at the strike spots; slams matter |
| 9 to 12 | Large (radius 2000, `BP_ArenaExtension`, `MinPlayers` 9) | 2, and a third in the finale | Spots move out to radius 1100 |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_DRm_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Getting to the strike spot in time for the 2 |
| `JumpZ` | 0 (keep 700) | The whole game is this jump; don't change it without re-tuning `GoldHigh` |
| `bCanBoost` | on, "BOOST" | Rushing to a strike spot, and slams |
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
- **Strike spots:** the centre plus six at radius 900, every 60 degrees (large: radius 1100). The pattern table names them 0 (centre) to 6; "R" picks one from a seeded stream every machine shares.
- **Spawn markers:** 12 on a circle of radius 1300, 92 above the skin.
- **The sticks** hang over the drum on a lighting truss 1800 up and swing down to the spot on each strike. They are visual only: no collision.
- **Around the drum:** the stage floor (z -300, off the drum, unreachable behind the walls), speaker stacks, cymbals, a lighting truss and a crowd of cheering balls in the dark. Nothing tall within 2200 x `ViewScale` of the centre except the truss, which must sit outside the intro sweep's path (check with captures).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DrumRoll_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StrikeTick` (0.05 s, telegraphs), `StartSong` (in `StartRound`: sets `SongStartAt` and `PatternSeed`), `JudgeResult` (see Networking), `GoldSweep` (0.1 s: fills in gold hits nobody reported), `OnBump` (slams); game-state class `BP_DRm_GS`, controller `BP_DRm_PC`, pawn `BP_DRm_Ball` |
| `BP_DRm_GS` | `BP_Minigame_GS` | Replicated: `SongStartAt`, `PatternSeed`, `bBigDrum`. Builds the strike list (`Strikes`: id, time, spot, kind, stick) from `DT_DRm_Pattern` on every machine, identically. `bHideCount` on |
| `BP_DRm_PC` | `BP_Minigame_PC` | Judging Tune values; `RingTick` (local: finds rings passing its own ball, judges, reports, staggers); the song player (`SongTick`: start, seek, resync); creates `WBP_DRm_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_DRm_Ball` | `BP_Character` | `LastTakeoffAt` (local), `StaggerUntil` (local), `ApproachRing` component (see UI), a blob shadow |
| `BP_DRm_Rings` | Actor, placed once, not replicated | Draws every live ring on every machine from `Strikes` and the server clock: instanced arc segments for red rings on the skin and gold hoops in the air |
| `BP_DRm_Stick` | Actor, placed 3 times, not replicated | Swings to each strike assigned to it (`Stick` column), from the clock. The shadow under it is the telegraph kit's, spawned by the host |
| `DT_DRm_Pattern` | Data table of `S_DRm_Strike` (`Bar`, `Beat`, `Kind` red, gold or roll, `Spot` 0 to 6 or -1 for R, `Stick` 0 to 2, `MinPlayers`) | Imported from the CSV that `Tools/audio/drum_pattern.py` writes. Rows with `MinPlayers` above the head count are skipped (the third stick) |
| `WBP_DRm_HUD` | UserWidget | See UI |
| `DA_MG_DrumRoll` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (built by Roll Up, Roll Up; specified in [roll-up-roll-up.md](roll-up-roll-up.md#the-owner-judged-result-shared-piece)), with the position history part (built by Leaf It Late, or here if that isn't built).
- **Telegraph kit** (built by High and Dry): the stick shadow with a shrinking ring. The host's `StrikeTick` (0.05 s) calls `Telegraph(Spot, Shape, 150, Lead, none, false)` when a strike is `TelegraphBeats` away: Shape 0 (disc) and red for a red strike, Shape 3 (ring only) and gold for a gold one, so the two differ in shape as well as colour. The kit draws from `StartAt` and `HitAt`, so it stays on the beat even though the spawn arrives late on clients.
- **Fun log.** Events: `score`, `lead`, `ring` (value = result: 0 bonk, 1 over, 2 clean, 3 gold hit, 4 gold safe), `near`, `slam`, `resync`, `idle`.
- **Per-player pop**, for "+2", "BONK!" and "-1".

## Networking

- **Rings are data.** A ring is a strike from the table: centre, start time and kind. Its radius at any moment is `RingSpeed` x (server time - start). Nothing about a ring replicates; every machine computes the same list from `DT_DRm_Pattern`, `SongStartAt` and `PatternSeed`.
- **Owner-judged.** Each machine judges its own ball against each ring as it passes, because a jump's timing against a ring is finer than the lag. The owner sees the ring where its own clock puts it, and judges against what it sees.
- **What is sent** (`ReportResult`), once per ring per ball: `Kind` "ring", `Value` = result (0 to 4), `Data` = (ring id, distance from the strike spot, seconds since takeoff), `At` = when the ring reached the ball.
- **The host's sanity checks** in `JudgeResult` (each refusal logged with a code):
  1. The ring id exists and `At` is within its life (from its start to when it passes the rim); one report per ring per ball.
  2. The host's `PosAt` for that ball, between `At` and `At` + ping + 0.2 s, is within `RingSlack` (250) of the ring's radius at `At`.
  3. For a clean (2): in the same window, the host's history shows the ball's bottom above the skin + `ClearZ`.
  4. For a near pay: the host's own distance to the spot is within `NearRadius` + 150.
- **Gold hits can't be skipped.** A player who doesn't report a gold ring would dodge its penalty, so `GoldSweep` on the host checks each ball 1 s after a gold ring passed it (`PosAt` at the pass time): if there is no report and the ball was inside the gold band, the host applies the loss itself.
- **The bonk is local.** The owner shoves its own ball outward by replacing its input for `StaggerSeconds` (input, so it is predicted like any other move). No launch, no correction.
- **The slam is the host's.** `OnBump` on the host, with the victim in the air on the host's copy: `LaunchCharacter` downward through the shared launch path, so `TrustUntil` covers it. The victim is then on the skin for the next ring, as their own machine sees it.
- **Corrections test:** at 150 ms, count `Server: Error for` lines through a whole song, with the host slamming a client four times. The pass mark is 0 outside the slams and 0 during them (trust covers them).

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
- `Tagline` "Jump the rings".
- `HowToPlay` "Jump red, stay down for gold!" (29 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` stage red (0.9, 0.15, 0.25).
- `Icon`: a ball jumping a red ring on a drum skin.

**How-to card:** the shared card, with jump and boost rows. `HowCardText` for everyone: "Jump red, stay down for gold!".

**Ring preview** (the depth and timing cues; all four must agree):

1. **The ring itself**, drawn by `BP_DRm_Rings`:
   - Red: a ripple band on the skin, 60 wide and 40 tall at its crest, red with a white crest line. Built from instanced arc segments (`SM_Drum_RingSeg`, about 90 long each) placed round the current radius every frame.
   - Gold: a glowing gold hoop at the gold band's middle height (about 165 above the skin, 30 thick) from `SM_Drum_GoldSeg`, **with a thin dark line on the skin directly under it** so its position reads from above.
2. **Approach circle** (`BP_DRm_Ball.ApproachRing`, your own ball only): a ring on the skin round your ball for the next ring that will reach you.
   - Radius = 40 + 300 x clamp(`TimeToArrive` / 1.0, 0, 1), where `TimeToArrive` = (your distance from its strike spot - its radius) / `RingSpeed`. It closes onto your ball's outline as the ring arrives.
   - A shaded band on it marks the clean take-off window for red (`TimeToArrive` 0.5 to 0.15 s, radius 190 to 85): jump while the circle is in it.
   - Red ring coming: a solid red circle. Gold ring coming: a dashed gold circle with a down chevron, and no take-off band.
   - The ring after the next shows as a faint thin circle, so two close rings read as two.
3. **Blob shadow** under every ball (a dark disc, radius 25 shrinking slightly with height) for reading who is in the air.
4. **Beat lamp**, HUD top centre under the clock: a `WBP_Badge` that pulses on every beat (from the clock), white on beats 2 and 4, red on 1 and 3, gold when the next strike is gold.

**HUD (`WBP_DRm_HUD`, over the shared HUD):**

- **Section chip** beside the beat lamp: "VERSE", "CHORUS", "GOLD RINGS", "FINALE", "DRUM ROLL" on a `WBP_Pill`, changing with the song.
- **Streak counter** beside your score: clean jumps in a row ("x4") on a `WBP_Pill`; it resets on a bonk. Display only, no points.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Stick shadow** (telegraph kit): a red disc with a shrinking ring for a red strike, a gold ring only (no disc) for a gold one, 1 s before.
- **Your ball:** the approach circle is your ball's marker. Add the playbook's white arrow 80 above it too, since 12 balls jump at once.
- **Numbers:** a white "+1" or gold "+2" rises over a ball on a clean jump, from the score change; a red "-1" for a gold hit.

**Per-player pops:**

- "+2 NEAR!" (gold), "+1" (white) on a clean jump.
- "BONK!" (Slate) on a red bonk, "GOLD! -1" (red) on a gold hit.
- "SLAMMED!" (Slate) for the slammed player.

**Shouts** (global moments only): "GOLD RINGS!" at 40 s, "DRUM ROLL!" at 70 s.

**Camera:** the default follow camera, pitched down to 30 degrees so the rings around the ball show. The slammed player gets a short camera shake.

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
| `SM_Drum_RingSeg` | A ripple segment: 0.9 m long along X, 0.6 m wide, 0.4 m tall at the crest, a white crest stripe. Origin at its bottom centre | `Ring` (`MI_Kit_DrumRing`), `Crest` (`MI_Kit_MilkWhite`) | None |
| `SM_Drum_GoldSeg` | A hoop segment: 0.9 m long, 0.3 m thick round tube. Origin at its centre | `Gold` (`MI_Kit_DrumGold`) | None |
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

**Map** (`Tools/drumroll_build.py`, safe to rerun): skin, shell and rim in both sizes tagged `NoExtension` / `Extension`, a `BP_ArenaExtension` with `MinPlayers` 9, `BP_DRm_Rings`, three `BP_DRm_Stick`s on the truss, the stage, speakers, cymbals, spotlight cans, the crowd, invisible walls for both sizes, 12 spawn markers, and a dark sky with coloured spotlights on the drum (the skin must stay bright: light it from above).

Add a `Gallery/Drum` group to `KitGallery`.

## Sound

The song is the level, so it is made first in stage 1 (a plain click-track version is enough for the grey-box) and finished in stage 5.

**`S_Music_DrumRoll`:** 120 beats a minute, 4/4, 38 bars, 76 s, **not looping**. Plain synthesised drum kit, bass and a lead, in the style of the other generated tracks.

| Bars | Section | Music |
|---|---|---|
| 1 to 2 | Intro | Kick on every beat, hi-hat on the off-beats. Played from the countdown so the beat is already going at GO |
| 3 to 8 | Verse 1 | Bass enters. A big tom hit on every strike |
| 9 to 14 | Verse 2 | Lead enters. A bell on each gold strike |
| 15 to 20 | Chorus | Full kit, louder; two toms for two-stick strikes |
| 21 to 28 | Gold | A new lead line, a bell on every gold strike |
| 29 to 35 | Finale | The intense part: double-time hi-hat, rising lead |
| 36 to 37 | Drum roll | A snare roll building over 4 s, a tom on each roll ring |
| 38 | Crash | Cymbal crash on beat 1, ringing out to 76 s |

There is no separate intense track: the song's own finale (from 56 s) is its intense version. That differs from the playbook's rule on purpose.

**How the strike table is authored against the song:**

- One source: `Tools/audio/drum_pattern.py` lists every strike as (bar, beat, kind, spot, stick, min players). Beats can be fractions (2.5 is the off-beat) for the drum roll.
- `Tools/audio/make_drum_audio.py` imports that list, writes the song with a tom hit exactly on each red strike's beat and a bell on each gold one, and writes `Imports/Audio/drum_roll_pattern.csv`.
- The CSV is imported as `DT_DRm_Pattern`. Change the pattern, rerun the script, reimport both: the song and the strikes can't drift apart.
- Strike time = `SongStartAt` + (bar - 1) x 2 + (beat - 1) x 0.5. The stick starts its swing `TelegraphBeats` before.

**Other sounds:**

| Sound | Source | Use |
|---|---|---|
| `S_Drum_Shadow` | New | A rising whoosh as a stick shadow appears. It is the warning; it must be heard |
| `S_Drum_Clean` | New | A bright click on a clean jump, pitch rising with the streak |
| `S_Drum_Bonk` | New | A dull boing on a bonk |
| `S_Drum_GoldHit` | New | A harsh bell on a gold hit |
| `S_Drum_Crowd` | New, 12 s loop | The crowd, louder in the finale |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost` | Existing | |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_drum_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Jumping in time with the rings feels like playing the song, and players can tell a clean jump from a lucky one.
2. Gold rings make players stop and think, so mashing jump loses.
3. Moving to the strike spot for the 2 is worth the risk of the crowd there.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Clean share of red rings, trying players | 50 to 85% | Over 90% (too easy) or under 35% (unreadable) |
| Near pays as a share of clean jumps | 20 to 45% | Under 10%: nobody goes to the spots |
| Gold hits per trying player, 40 s on | 1 to 4 | Over 6: gold doesn't read |
| Slams per round (4 players) | 2 to 8 | 0: rule unused |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| `resync` events | 0 to 1 per round | More: the song drifts |
| `reject` events | 0 | Any |

**Lazy tests:**

- STAND STILL: every red ring bonks it, gold is safe. Last on 0.
- **Mashing jump must lose.** A test player jumping again the moment it lands (and a host holding jump) gets a clean jump only when a take-off happens to fall in the window (about a third of rings), and is inside the gold band for most gold rings. Check its total is under half a trying player's, and below a player who only jumps red rings even badly.
- Hold boost: no effect on scoring; it must score about as badly as WANDER.
- WANDER: must finish below anyone trying.
- Hide at the rim: every ring still reaches it; it can't earn near pays. Must not beat a player using the spots.

**Kill criteria:** after two rounds of tuning (`CleanEarly` 0.5 to 0.9, gold density), either mashing scores more than 60% of a trying player, or Richard can't feel the beat in the rings (the song and the strikes don't agree on his machine). Then rework (judge the jump's take-off against the beat instead of the ring) or drop the game.

**Script scenario:** `Tools/mp_test/drum_round.py`, with 3 windows.

1. On a client, jump by script at the right time for each red ring reaching it (from the strike list and its own position), and stay down for gold.
2. Check:
   - the client's clean count and score are the same on every machine;
   - the client never reported a gold hit and the host's `GoldSweep` added none;
   - every machine drew each strike's stick at the same server time (log it).
3. Make the second client mash jump: its score is under half the first client's.
4. Make a client skip its gold reports (a test flag) and stand in the gold band: the host applies the loss.
5. Measure the song against the clock on the client every 2 s for a whole round: no more than one `resync`.
6. Repeat 1 to 3 at 150 ms of lag, with the host slamming the first client four times, and count `Server: Error for` lines (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Drum Roll to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Jump the rings"). In its body link docs/minigames/drum-roll.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Drum Roll grey-box from docs/minigames/drum-roll.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md. It needs the owner-judged result (docs/minigames/roll-up-roll-up.md) with its
position history (docs/minigames/leaf-it-late.md) and the telegraph kit (High and Dry's spec); build any that
aren't built yet exactly as those specs describe.
- Create it with Tools/new_minigame.py ("DrumRoll", "DRUM ROLL", modules ["Score", "Timer"]), Timer Duration 76.
- Write Tools/audio/drum_pattern.py with the strike table from the Round timeline, and a first
  Tools/audio/make_drum_audio.py that makes a plain 76 s click track (kick on every beat, a tom on each strike)
  and the pattern CSV; import both (DT_DRm_Pattern).
- Build the drum from an engine cylinder at the sizes in the Arena section, the rim, invisible walls and 12
  spawn markers from a rerunnable Tools/drumroll_build.py. Draw rings with instanced cubes as segments.
- Write the song start and resync, the strike list from the clock, the owner's ring judging, stagger and
  reports, the host's checks and GoldSweep, and slams in OnBump, with every Tune variable as a default.
- Build the approach circle now (it is the game's readability, so it belongs in the fun gate) as a plain
  ring; use the shared HUD otherwise. Fill DA_MG_DrumRoll and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, mashing jump by hand and with a test
player, and five rounds with 3 windows, and report the fun_report numbers against the spec's Fun test table.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Don't start
art or custom UI.
```

**Stage 2: network**

```
Network-test Drum Roll (docs/minigames/drum-roll.md, Networking, music sync plan and Fun test sections). Write
Tools/mp_test/drum_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag, including
the mashing client, the skipped gold reports and the slams. Check every ring result and score from the client
side as well as the host, and log the song's drift on each client. Fix what fails, then record results and
lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Drum Roll HUD and ring preview from the UI section of docs/minigames/drum-roll.md and the UI style
in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the approach
circle (red and gold), the beat lamp and the section chip, shown over a screenshot of the grey-box with 8
balls and two rings on the skin, and stop for me to pick.
After I pick: build WBP_DRm_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), the
approach circle, the gold ring's floor line, the numbers over balls and the pops. Check it by screenshot on
host and client.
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
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Pattern script, click track and data table made; song starts and resyncs from the clock
- [ ] Grey-box playable with the approach circle
- [ ] Fun gate passed, mashing loses (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections; gold sweep works
- [ ] HUD mock-up picked; approach circle, beat lamp, chips and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Song and sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: a red ring pays only for a **clean** jump (take-off in a window before it arrives), not for being in the air. Being in the air was enough to score in the original, and mashing jump would have won.
- Changed: a gold hit costs a point, and the host fills in gold hits nobody reported, so skipping reports doesn't help a cheat.
- Changed: a bonk shoves the ball by replacing its input, not by a launch, so it predicts on the client. The ideas doc said "bounced toward the rim".
- Changed: gold rings start at 22 s, a few at a time, not all at 40 s, so they are learned before they matter.
- Is a quarter-beat drum roll at the end readable, or just noise? Cut it to half-beats if players can't tell the rings apart.
- Does the dev menu need a way to skip to a song section for testing (a `DevSkipTo` on the game mode)?
- Does the Score module share places on a tie?

## Playtest notes

None yet.
