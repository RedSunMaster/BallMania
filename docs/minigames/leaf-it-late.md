# Leaf It Late

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#26-leaf-it-late); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Fall down the beanstalk and open your leaf as late as you dare, without going splat |
| Three words | Open it last |
| Format | Micro-game, free-for-all, three falls, ends after the third landing |
| Length | About 38 s |
| Players | 2 to 12 (best 3 to 8) |
| Cost | M. A look-down camera, a tall map, the owner-judged result with the host's position history |
| Modules | Score (`Unit` "points"). No Timer: the stages end it, with a safety cap `MaxSeconds` 50 |
| Folder | `Content/BallMania/Minigames/LeafItLate` |
| Theme | A giant beanstalk above the clouds: huge leaves as landing platforms, a giant's garden at the bottom |

## Rules

1. Balls start on the **top leaf**, a platform round the stalk. Below it are three more: leaf 1, leaf 2 and the garden.
2. **The fold:** at `FirstFold` (1.5 s) the top leaf wilts and everyone drops. Each later leaf wilts `StageSeconds` (11 s) after the one above it. A wilting leaf loses its collision at a time every machine reads from the server clock.
3. **Free fall:** a falling ball speeds up to `FallSpeed` (1400) and stays there. Steering in the air is normal.
4. **Your leaf:** press jump to open it.
   - It can't open more than `OpenTop` (3000) above the leaf below you ("TOO HIGH" on the altimeter).
   - It slows you to `LeafFallSpeed` (400) over `LeafBrake` (0.3 s), then you float down.
   - **The height you open at** (ball bottom above the leaf below, `H`) sets what the landing pays.
5. **Bands** (`BandTops`, in cm of `H`):

   | `H` when the leaf opens | Pays |
   |---|---|
   | 3000 to 1800 | 1 |
   | 1800 to 1100 | 2 |
   | 1100 to 600 | 3 |
   | 600 to 240 | 5 |
   | Under 240, or never opened | Splat, 0 |

   The splat line isn't a rule of its own: a ball that lands faster than `SafeLandSpeed` (650) splats, and with these numbers that happens to anyone opening lower than about 230. The band edge at 240 is where the altimeter turns red.
6. **Splat:** 0 for that stage, and the ball is squashed and can't move for `SplatSeconds` (1.5). It still rides the next fold.
7. **The lunge:** boost in free fall is a sideways lunge (`BoostFixedSpeed` 1000, no carry). Hit a rival whose leaf is shut while your boost is live, while you are both more than `BurstMinH` (1100) above the leaf, and their leaf **bursts open**: they float from there and score their band (1 or 2). You score `BurstPay` (1). A burst can't happen near the leaf, where it would only help.
8. **Cut away:** once per stage, press jump while your leaf is open and above `CutMinH` (600) to drop it and fall again; jump opens a spare leaf. The last opening counts. This is the answer to a burst.
9. **Landing early:** a ball that opened high floats for a long time, but even an opening at 3000 lands in about 10 s, before the leaf wilts at 11 s.
10. **The end:** 2 s after the last ball lands in the garden (or at `MaxSeconds` 50), the game finishes.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep from above the top leaf, then a dive down the stalk past the band hoops to the garden and back up: the whole drop is shown once |
| 0 to 1.5 s | On the top leaf: the leaf trembles and creaks |
| 1.5 s | Fold 1. Fall 1: the first open teaches the bands; most players open in the 1 or 2 band |
| About 7 to 12 s | Landed on leaf 1; bumping for position under the next fold |
| 12.5 s | Fold 2. Players cut it closer; the first lunges |
| 23.5 s | Fold 3: the last fall to the garden. The music switches to its intense version |
| About 30 to 34 s | The last landings, splats and "+5"s |
| About 36 s | Results by score |

## Tuning

All on `BP_MG_LeafItLate_GM`, category `Tune`, except the fall handling, which is on `BP_LL_PC` (category `Tune`) because the owner runs it. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `FallSpeed` (PC) | 1400 | Make the bands rush past (harder) | Give more time to read them |
| `LeafFallSpeed` (PC) | 400 | Shorter floats | Longer, calmer floats |
| `LeafBrake` (PC) | 0.3 s | Raise the splat line | Lower it |
| `SafeLandSpeed` (PC) | 650 | Forgive late openers | Punish them |
| `OpenTop` | 3000 | Allow earlier, safer opens | |
| `BandTops` | 3000, 1800, 1100, 600, 240 | Widen a band | Narrow it |
| `BandPay` | 1, 2, 3, 5 | | |
| `StageSeconds` | 11 s | More time on the leaves | Faster game |
| `FirstFold` | 1.5 s | | |
| `BurstMinH`, `BurstPay` | 1100, 1 | Make bursts rarer or worth more | |
| `CutMinH` | 600 | | Let cuts happen lower |
| `SplatSeconds` | 1.5 s | | |
| `BoostFixedSpeed` (PC) | 1000 | Longer lunges | Shorter |
| `BoostCooldown` (PC) | 3.0 s | Fewer lunges | More |

Check every number against the ball: a fall of 6000 with no leaf takes about 5.0 s (1.43 s to reach 1400, then 3.6 s); the 5 band lasts 0.26 s of free fall and the 3 band 0.36 s.

## Player counts

| Players | Leaves | Notes |
|---|---|---|
| 2 | Small (radius 1200) | A timing duel; lunges are rare. No AI |
| 3 to 4 | Small | Lunges start to matter in falls 2 and 3 |
| 5 to 8 | Small | Crowded falls; cut-aways get used |
| 9 to 12 | Large (radius 1600, `BP_ArenaExtension`, `MinPlayers` 9) | More room on each leaf; the shaft walls move out with them |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". The game ends on the last landing, not on a clock, so call the parent `FinishMinigame` from `EndGame` after setting placements if the Score module doesn't share tied places.

## Controls

`BP_LL_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Rolling on the leaves between falls |
| `bCanJump` | off | The shared jump never fires. `BP_LL_PC` binds `IA_Jump` itself: in the air it opens, cuts and reopens the leaf; on a leaf it does nothing (no hops onto the stalk) |
| `bHowJumpRow` | on, label "LEAF" | A small shared change: the how-to card shows its jump row when `bCanJump` **or** this is on, with this label. Without it the card would hide the game's main button |
| `bCanBoost` | on, "LUNGE" | In the air, the lunge. On a leaf, a normal boost for bumping |
| `BoostFixedSpeed` | 1000 | A set lunge speed |
| `BoostCarry` | 0 | A short lunge, not a raised top speed |
| `BoostCooldown` | 3.0 | |
| `AirControlOverride` | 1.0 (keep) | Steering while falling |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.8, so bumps on a leaf don't throw balls into the stalk too hard.

## Arena

Units are cm. The garden is at `FloorZ` 2000. Leaves are horizontal discs round the stalk; their centres share X and Y (0, 0). `ArenaCentre` is the top leaf's centre at its surface (0, 0, 20000), so staging and the shared intro happen up there.

```
   side view (not to scale)
   z 20000  ====top leaf====   fold at 1.5 s
               | stalk |
               |  ..   |  band hoops at 3000, 1800, 1100, 600, 240 above each leaf
   z 14000  ====leaf 1======   fold at 12.5 s
               |       |
   z 8000   ====leaf 2======   fold at 23.5 s
               |       |
   z 2000   ==garden (solid)==
```

- **Leaves:** discs of radius 1200 (large 1600), 60 thick, flat top, round a hole of radius 200 for the stalk. Spawn markers on the top leaf: 12 on a circle of radius 800, 92 above the surface.
- **Stalk:** a twisting column of radius 150 from the garden to z 21000. It is solid; a ball falling against it slides down it.
- **Shaft walls:** invisible Pawn-only cylinder of radius 1250 (large 1650) from the garden to z 21000, as a ring of 24 boxes, so a ball can't fall past a leaf. Tagged `NoExtensionWall` and `ExtensionWall` for the two sizes.
- **Band hoops** round the stalk at each band edge above each leaf (3000, 1800, 1100, 600 and 240): flat glowing rings of radius 300 in the band colours. Scenery, no collision.
- **The fold:** each leaf actor (`BP_LL_Leaf`, placed) has `FoldAt` from the game state. At that server time every machine turns its collision off and plays the wilt (the leaf droops 30 degrees and fades). Nothing moves under a ball before that moment; the collision is simply gone.
- **Garden:** the bottom, a big lawn disc radius 3000 with giant vegetables round the edge outside the walls. It never folds.
- **Sky:** open above the top leaf for the intro; clouds as a layer at z 11000 between leaf 1 and leaf 2, scenery only, thin enough not to hide the leaf below from the look-down camera (check by capture).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LeafItLate_GM` | `BP_Minigame_GM` (from `new_minigame`, module Score) | Tune variables; `Stage` (0 to 3), `ScheduleFolds` (in `StartRound`: writes `FoldTimes` on the game state), `StageTick` (0.1 s), `JudgeResult` (see Networking), `OnBump` (bursts), `PayStage`, `EndGame`; game-state class `BP_LL_GS`, controller `BP_LL_PC`, pawn `BP_LL_Ball` |
| `BP_LL_GS` | `BP_Minigame_GS` | Replicated: `FoldTimes` (array of server times), `Stage`. `bHideCount` on |
| `BP_LL_PC` | `BP_Minigame_PC` | Fall Tune values; `LeafTick` (local: opening, braking, cutting, landing, splat), `OpenLeaf`, `CutLeaf`, `ForceLeaf` (client RPC from the host: a burst); camera (`ChooseView`); creates `WBP_LL_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_LL_Ball` | `BP_Character` | Replicated `LeafState` (0 shut, 1 open, 2 cut and falling, 3 landed, 4 splat), `OpenH`. Leaf mesh shown from `LeafState` on every machine. `ShadowRing` component placed every tick on every machine (see UI) |
| `BP_LL_Leaf` | Actor, placed 4 times | `LeafIndex`; reads its `FoldAt` from the game state; wilts and drops its collision at that server time. Small and large meshes, tagged `NoExtension` and `Extension` |
| `WBP_LL_HUD` | UserWidget | The altimeter. See UI |
| `DA_MG_LeafItLate` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (built by Roll Up, Roll Up; specified in [roll-up-roll-up.md](roll-up-roll-up.md#the-owner-judged-result-shared-piece)). This game builds its **position history** part (`PosHistory`, `PosAt`).
- **Fun log.** Events: `score`, `lead`, `open` (value = `H`), `land` (value = pay), `splat`, `burst` (value = the victim's index), `cut`, `idle`.
- **Per-player pop**, for "+5", "SPLAT!", "BURST!" and "BURST BY RED!".

## Networking

- **Owner-judged.** The opening height and the landing are judged on the owning machine and reported, because the 5 band lasts about a quarter of a second and 150 ms of lag is most of that.
- **The fall is the owner's.** The owner opens the leaf, brakes and floats, changing its own velocity and gravity. The host keeps `TrustUntil` ahead of now for every ball from its leaf's `FoldAt` until it reports its landing, so the server takes the client's position as it comes for the whole fall (the networking rule for anything that moves a ball by setting velocity). The host also applies `LeafState` to its copy when the report arrives, so its own simulation is close anyway.
- **What is sent** (`ReportResult`):
  - On opening (and reopening after a cut): `Kind` "open", `Value` = `H`, `Data` = ball location, `At` = when.
  - On a cut: "cut", `Value` = `H`.
  - On landing: "land", `Value` = landing speed, `Data` = (`H` of the last opening, stage, 0).
- **The host's sanity checks** in `JudgeResult` (each refusal logged with a code):
  1. "open": the reporting ball's leaf is in its fall (`FoldAt` has passed, not yet landed); `H` is under `OpenTop` + 100; the host's `PosAt` for that ball between `At` and `At` + ping + 0.2 s is within `OpenSlack` (300) of the reported height. Lag makes the host's copy late, not early, so the window looks forward from `At`.
  2. "cut": the leaf is open and no cut has been used this stage.
  3. "land": follows an "open" this stage (or is a splat with none); the host's `PosAt` in the same window is within 150 of the leaf's surface plus 25.
  4. The band is worked out on the host from the reported `H`; a splat is decided from the reported landing speed. The host trusts both, within the checks.
- **Bursts are the host's.** `OnBump` on the host checks the boost window (`BoostHitUntil`), both balls falling, the victim's `LeafState` 0, and `H` over `BurstMinH` from the host's copy. It then sends the victim `ForceLeaf` (client RPC), which opens their leaf on their own machine, and they report the "open" as usual. The victim's opening is a few tens of ms late on their screen; that is accepted.
- **Leaf state** replicates on the ball; every machine shows the leaf, the splat squash and the shadow ring colour from it. `ForceNetUpdate` after each change.
- **The fold** is data: `FoldTimes` on the game state, read against `GetServerWorldTimeSeconds` by every machine, so leaves wilt together.
- **Corrections test:** at 150 ms, count `Server: Error for` lines from each fold to each landing. The pass mark is 0. Count them during the 3 s after each landing too, when trust has ended and the ball is rolling on a leaf.

## UI

**Definition:**

- `DisplayName` LEAF IT LATE.
- `Tagline` "Open it last".
- `HowToPlay` "Open your leaf last!" (20 characters).
- `ControlHints`: move, jump (as LEAF), boost (as LUNGE).
- `AccentColour` beanstalk green (0.3, 0.75, 0.2).
- `Icon`: a ball under a leaf, a red splat below.

**How-to card:** the shared card, with jump (LEAF, through `bHowJumpRow`) and boost (LUNGE) rows.

**Depth cues.** Reading height from above is the game's main risk, so there are four cues and all must agree.

1. **Shadow ring** (`BP_LL_Ball.ShadowRing`, every ball, every machine): a flat ring mesh placed each tick on the first solid surface below the ball (a trace down against WorldStatic, ignoring wilted leaves), 2 above it.
   - Outer radius = 40 + 260 x clamp(`H` / 3000, 0, 1): it shrinks to the ball's own size as it lands. Above `OpenTop` it stays at 300.
   - Your own ring is 12 thick and coloured by band: white above `OpenTop`, blue in the 1 band, teal 2, yellow 3, gold 5, red under 240. Its shape changes too: plain, one tick, two ticks, three ticks, a full target (four ticks and a dot) for the 5, dashed for splat.
   - Other balls' rings are 5 thick, white, plain, with a dark disc (radius 30, 40% opacity) in the middle like a real shadow.
   - Hidden once the leaf is open (the leaf shadow takes over: the same ring, frozen in the band colour you opened in).
2. **Altimeter** (`WBP_LL_HUD`), on the right edge, centred vertically:
   - A vertical `WBP_Pill` bar, 460 px tall and 36 wide, for 0 to 3000 above the leaf below. Above it a Slate cap reading "FALL".
   - Coloured segments for the bands, each with a `WBP_Badge` at its left showing its pay (1, 2, 3, 5; the 5 gold), and a red badge with a cross at the bottom (splat).
   - Your marker: a round badge in your ball colour with a white rim and a pointer, sliding down. In the 5 band the 5 badge pulses at 6 Hz.
   - Rivals: small ticks in their ball colours on the bar's right side.
   - When you open: your marker becomes a leaf glyph and a line stays at the height you opened, with its pay beside it ("+3").
   - Under the bar: `WBP_PromptLine` "{jump} LEAF" while falling, "{jump} CUT" while open and a cut is left, nothing on a leaf.
3. **Band hoops** in the world (see Arena): you fall through the colours, so the bands go past the camera.
4. **Sound:** the wind rises with speed, and a short tick plays as you pass each hoop, higher for each band.

**HUD, also:**

- **Stage chip**, top centre where the clock would be: "LEAF 1 OF 3" on a green `WBP_Pill`, then "LEAF 2 OF 3", then "THE GARDEN".
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.
- **The leaf glyph** `T_UI_LeafGlyph`: a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.

**In the world:**

- **Leaf** (`SM_Bean_Leaf`) over each ball whose `LeafState` is 1, swaying, attached to the capsule (not the rolling mesh). A burst leaf flashes red once.
- **Numbers:** a white "+3" rises over each ball as it lands (from its replicated pay), gold for a 5. "SPLAT!" in red over a splat.
- **Your ball:** the shadow ring is the "your ball" marker in this game (thick, coloured); add a small white arrow 80 over your ball too, because twelve balls fall together.

**Per-player pops:**

- "+5" (gold), "+3", "+2", "+1" (white), "SPLAT!" (red) on landing.
- "BURST! +1" (gold) for the lunger; "BURST BY RED!" (Slate, the attacker's colour named) for the victim, with "{jump} CUT" in the line under it.

**Shouts:** "LAST DROP!" at fold 3 only.

**Camera:** `BP_LL_PC.ChooseView` (`SetViewMode` 11). In a fall: 900 above the ball and 250 behind along the camera's yaw, looking at a point 600 below the ball (about 70 degrees down). It is held rigidly to the ball during a fall (no lag at 1400 a second) and eased over 0.3 s at each fold and landing. On a leaf: the shared follow camera, pitched down a little more (35 degrees). The intro is a custom `ChooseView` too: the shared sweep above the top leaf, then the dive down the stalk.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/beanstalk.py`; import with `Tools/leafitlate_import.py`; map with `Tools/leafitlate_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Bean_Pad` | Leaf platform: a disc of radius 12 m, 0.6 m thick, with a leaf outline (pointed tip, wavy edge) cut no smaller than 11.5 m from the centre, a 2 m hole in the middle, veins painted on top. Origin at the centre of the top | `Leaf` (`MI_Kit_BeanLeaf`), `Vein` (`MI_Kit_BeanVein`), `Under` (`MI_Kit_BeanLeafDark`) | 16 wedge hulls (`UCX_`) round the hole |
| `SM_Bean_PadLarge` | The same at radius 16 m | Same | 16 wedge hulls |
| `SM_Bean_Stalk` | Twisting stalk segment, radius 1.5 m, 20 m tall, 8 coarse facets, a slight spiral groove. Stacked 10 high. Origin at the bottom centre | `Stalk` (`MI_Kit_BeanStalk`), `Groove` (`MI_Kit_BeanLeafDark`) | One convex hull (8-sided prism) |
| `SM_Bean_Leaf` | The parachute leaf over a ball: 1.4 m long, 1 m wide, cupped down, a short stem. Origin at the stem tip (attach point, 0.6 m above the ball centre) | `Leaf`, `Vein` | None |
| `SM_Bean_BandHoop` | Flat ring, radius 3 m, 0.15 m wide, 0.05 m thick. Origin at the centre | `Hoop` (`MI_Kit_BeanHoop`, emissive; colour set per actor with a material override for each band, or one instance per band: `MI_Kit_BeanHoop1`, `2`, `3`, `5`) | None |
| `SM_Bean_ShadowRing` | Flat ring, radius 1 m, 0.1 m wide, made with `Mesh.one_sided`, plus `SM_Bean_ShadowRing_Tick` (one tick) and `SM_Bean_ShadowRing_Dash` (a dashed ring). Scaled per tick. Origin at the centre | `Ring` (`MI_Kit_BeanRing`, unlit-looking: emissive 1, colour set by a dynamic instance) | None |
| `SM_Bean_Tendril` | Curling side shoot 6 m long with two small leaves, scenery on the stalk. Origin at the stalk end | `Stalk`, `Leaf` | None |
| `SM_Bean_Pod` | Hanging bean pod 2.5 m long. Origin at its stem | `Pod` (`MI_Kit_BeanPod`) | None |
| `SM_Bean_Cloud` | Flat lumpy cloud 20 m across, 2 m thick. Origin at the centre | `Cloud` (`MI_Kit_MilkWhite`) | None |
| `SM_Bean_Garden` | Lawn disc radius 30 m, 1 m thick, with a soil ring round the stalk. Origin at the centre of the top | `Grass` (`MI_Kit_Lawn`), `Soil` (`MI_Kit_GraveDirt`) | One flat box |
| `SM_Bean_Veg_Cabbage`, `_Carrot`, `_Pumpkin` | Giant vegetables 6 to 10 m, round the garden outside the walls. Origin at the foot | `Veg` (`MI_Kit_Hedge`, `MI_Kit_Peach`, `MI_Kit_BeanPumpkin`), `Leaf` | None |

Reused: `MI_Kit_Lawn`, `MI_Kit_Hedge`, `MI_Kit_Peach`, `MI_Kit_GraveDirt`, `MI_Kit_MilkWhite`.

**New materials** (instances of `M_Kit_Master`; none of these names exists on 20 December 2026, check again before making them):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_BeanLeaf` | Fresh green (0.35, 0.72, 0.18) | `Variation` 0.12. Safe floor: pale enough to read under the look-down camera |
| `MI_Kit_BeanLeafDark` | Deep green (0.1, 0.32, 0.08) | Undersides and grooves |
| `MI_Kit_BeanVein` | Pale lime (0.75, 0.9, 0.45) | |
| `MI_Kit_BeanStalk` | Stalk green (0.22, 0.52, 0.12) | `Variation` 0.18, `VariationScale` 400 |
| `MI_Kit_BeanPod` | Yellow green (0.6, 0.75, 0.2) | |
| `MI_Kit_BeanPumpkin` | Orange (0.95, 0.45, 0.05) | Green kept low |
| `MI_Kit_BeanHoop1`, `MI_Kit_BeanHoop2`, `MI_Kit_BeanHoop3`, `MI_Kit_BeanHoop5`, `MI_Kit_BeanHoopSplat` | Blue (0.2, 0.45, 1.0), teal (0.1, 0.8, 0.75), yellow (1.0, 0.85, 0.1), gold (1.0, 0.6, 0.05), red (1.0, 0.1, 0.1) | Emissive strength 2 |
| `MI_Kit_BeanRing` | White | Emissive 1; the Blueprint sets a dynamic instance's colour |

**Map** (`Tools/leafitlate_build.py`, safe to rerun): the four leaves as `BP_LL_Leaf` (small and large meshes tagged `NoExtension` / `Extension`), a `BP_ArenaExtension` with `MinPlayers` 9, the stalk segments, band hoops above each lower leaf, tendrils and pods, the cloud layer, the garden and vegetables, shaft walls for both sizes, 12 spawn markers on the top leaf, and a bright high-altitude sky with the sun high so shadows fall straight down.

Add a `Gallery/Beanstalk` group to `KitGallery` (a leaf at 0.2 scale, the stalk, the parachute leaf on a ball, hoops, the shadow ring variants).

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Bean_Creak` | New, 1.5 s | The leaf about to wilt. It is the warning before each fold; it must be heard |
| `S_Bean_Wind` | New, 3 s loop | Falling; volume and pitch from fall speed |
| `S_Bean_Tick` | New | Passing a band hoop; pitch per band, highest at the 5 |
| `S_Bean_Open` | New | The leaf opening: a leafy whump |
| `S_Bean_Cut` | New | Cutting the leaf away: a snip |
| `S_Bean_Land` | New | A soft leafy landing; brighter for a 5 |
| `S_Bean_Splat` | New | Splat |
| `S_Music_Bean`, `S_Music_BeanIntense` | New, 24 s loops | Music; intense from fold 3 (the game is too short for a 15 s rule) |
| `S_Hit_Soft`, `S_Hit_Hard`, `S_Boost` | Existing | Bumps and the lunge |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_beanstalk_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Players can read their height from the look-down camera: they open on purpose in the band they aimed for.
2. Going for the 5 is tempting and sometimes costs a splat.
3. The lunge is used and the cut-away answers it, so the falls are a contest, not three solo timing tests.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Aim accuracy: the host names a band before each fall; share landed in it | Over 60% | Under 40%: the depth cues don't work |
| Splats per trying player per round | 0.3 to 1 | 0 (no risk) or over 1.5 (too hard) |
| Share of openings in the 3 and 5 bands, trying players | 40 to 70% | Under 25%: bands too narrow |
| Bursts per round (4 players) | 1 to 4 | 0: raise `BoostFixedSpeed` or `BurstMinH` lower |
| Leader after fall 2 still wins | Under 65% of rounds | Over 80% |
| Seconds waiting on a leaf with nothing to do | Under 4 | Over 6: shorten `StageSeconds` |

**Lazy tests:**

- STAND STILL: never opens, three splats, last on 0.
- Hold jump: opens at `OpenTop` every fall, 3 points. Must lose to anyone aiming for 3s.
- Hold boost: lunges about and never opens: 0.
- WANDER: random opens; must finish below a trying player.

**Kill criteria:** after two rounds of tuning (`FallSpeed` 1100 to 1600, band edges), either the aim accuracy stays under 40% (height can't be read from above), or the player who opens safely at 3 every time wins more than half the rounds. Then rework (try a side-on camera for the falls) or drop the game.

**Script scenario:** `Tools/mp_test/leaf_round.py`, with 3 windows.

1. On a client, open the leaf at set heights by script (press jump when the client's own `H` crosses 2000, 900 and 400 in the three falls).
2. Check:
   - the client's pay is 2, 3 and 5, on every machine;
   - the host's refusals are 0;
   - every machine showed that ball's leaf from the same stage.
3. Open at 150 (a splat) and check 0 and the squash on every machine.
4. Make the host lunge into the client above `BurstMinH` and check the client's leaf opens on its own machine, its "open" report arrives, and the host gets +1.
5. Send a forged "open" from a client with `H` 400 while the host's copy is 2500 up: refused, logged as `reject`.
6. Repeat 1 to 4 at 150 ms of lag and count `Server: Error for` lines during falls and after landings (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Leaf It Late to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Open it last"). In its body link docs/minigames/leaf-it-late.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Leaf It Late grey-box from docs/minigames/leaf-it-late.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. It needs the owner-judged result from docs/minigames/roll-up-roll-up.md;
if that isn't built yet, build it first exactly as that spec describes.
- Create it with Tools/new_minigame.py ("LeafItLate", "LEAF IT LATE", modules ["Score"]).
- Build the four leaves (scaled cylinders with a hole made of wedge boxes), the stalk (a tall cylinder), band
  hoops (flat cylinders), shaft walls for both sizes and 12 spawn markers from a rerunnable
  Tools/leafitlate_build.py.
- Write the folds from the server clock, the owner's fall (open, brake, float, cut, land, splat) with TrustUntil
  held through each fall on the host, the reports and the host's sanity checks, bursts in OnBump, and the
  position history part of the owner-judged result (PosHistory, PosAt).
- Build the shadow ring and a plain altimeter (a text height and band number) now: they are the game's
  readability, so they belong in the fun gate. Use cube and flat-cylinder placeholders for the leaf.
- Fill DA_MG_LeafItLate and enable it.
Then run the fun gate: the lazy tests with dev-mode test players (hold jump and hold boost by hand too), and five
rounds with 3 windows, naming a target band before each fall, and report the fun_report numbers against the
spec's Fun test table. Save as you go. Restart the editor before trusting a play test after editing graphs by
script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Leaf It Late (docs/minigames/leaf-it-late.md, Networking and Fun test sections). Write
Tools/mp_test/leaf_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag, including
the burst and the forged report. Check every opening, landing and score from the client side as well as the
host, and count corrections during falls and after landings. Fix what fails, then record results and lessons
in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Leaf It Late HUD and depth cues from the UI section of docs/minigames/leaf-it-late.md and the UI
style in docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the altimeter,
the shadow ring's band shapes and the stage chip, shown over a screenshot of the grey-box from the look-down
camera mid-fall with 8 balls, and stop for me to pick.
After I pick: build WBP_LL_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_LeafGlyph with Tools/action_icons.py, finish the shadow ring and arrow, the numbers over balls and the
pops. Check it by screenshot on host and client in each band.
```

**Stage 4: art**

```
Make the Leaf It Late art from the Art section of docs/minigames/leaf-it-late.md, following docs/art-kit.md.
Write Tools/blender/assets/beanstalk.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/leafitlate_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_Bean* instances after checking the names are free), and
add a Gallery/Beanstalk group to KitGallery. Show me captures of each piece in the lit gallery before placing
them.
After I approve, switch Tools/leafitlate_build.py from grey-box to the real pieces, set the sky and lighting,
check from the fall camera that the leaf below is never hidden by the clouds, and check the intro with
captures along its path.
```

**Stage 5: sound**

```
Make the Leaf It Late sounds from the Sound section of docs/minigames/leaf-it-late.md with a new
Tools/audio/make_beanstalk_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the creak before each fold, wind from fall speed, a tick per hoop pitched by band, open, cut,
landing, splat, and the intense music from fold 3. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Leaf It Late has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable with the shadow ring and a plain altimeter; position history built
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections during falls; forged report refused
- [ ] HUD mock-up picked; altimeter, rings, numbers and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Changed from the ideas doc: a burst only works more than 1100 above the leaf. Lower down, forcing a rival's leaf open would hand them a 5.
- Changed: a leaf can't open above 3000, so an early opener still lands before the next fold, and the stages stay on a fixed 11 s clock.
- Changed: the ideas doc said "almost no rolling". The 3 to 5 s on each leaf between falls are for bumping and lining up under rivals; if they feel like waiting, shorten `StageSeconds` rather than adding a task.
- Is the look-down camera right, or does a three-quarter view read height better? The kill criterion decides.
- Should the last fall pay more? Not unless the leader after fall 2 wins too often (the ideas doc's design rules limit double-points endings).
- `bHowJumpRow` is a change to `WBP_ScoreHUD.UpdateHow` and `BP_PlayerController_Base`; Roll Up, Roll Up has the same need for its KICK row and solves it by leaving `bCanBoost` on with a frozen pawn. Pick one way for both when the first is built.
- Does the Score module share places on a tie?

## Playtest notes

None yet.
