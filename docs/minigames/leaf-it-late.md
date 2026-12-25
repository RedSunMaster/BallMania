# Leaf It Late

**Status:** spec only, written 20 December 2026, rules rewritten as a contest for the lowest leaf 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#26-leaf-it-late); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Everybody falls down the beanstalk together. The last to open a leaf wins the fall, unless they go splat |
| Three words | Open it last |
| Format | Micro-game, free-for-all, four falls, one button, ends after the fourth landing |
| Length | About 25 to 33 s, depending on how early people open |
| Players | 2 to 12 (best 3 to 8) |
| Cost | M. A look-down camera, a tall map, the owner-judged result with the host's position history |
| Modules | Score (`Unit` "points"). No Timer: the falls end it, with a safety cap `MaxSeconds` 50 |
| Folder | `Content/BallMania/Minigames/LeafItLate` |
| Theme | A giant beanstalk above the clouds: huge leaves as landing platforms, a giant's garden at the bottom |

## Rules

1. Balls start on the **top leaf**, a platform round the stalk. Below it are leaf 1, leaf 2, leaf 3 and the garden: **four falls** of 4500 each.
2. **The wilt:** the top leaf wilts at `FirstFold` (1.5 s) and everybody drops together. A wilting leaf loses its collision at a time every machine reads from the server clock.
3. **Free fall:** a falling ball speeds up to that fall's top speed and stays there: 1200, 1350, 1500 and 1650 (`FallSpeeds`). Steering in the air is normal. Balls pass through each other from the wilt until they land.
4. **Your leaf:** press jump to open it, once per fall. It can't be closed or opened again.
   - It opens between `OpenTop` (1400) and `SplatLine` (300) above the landing. Higher up nothing happens: "TOO HIGH".
   - It slows you to `LeafFallSpeed` (400) over `LeafBrake` (0.3 s), then you float down. Any leaf that opens lands safely.
   - The height you open at (ball bottom above the landing, `H`) is what counts.
5. **Splat:** below the red line at 300 the leaf doesn't open. You score nothing for that fall and are squashed for `SplatSeconds` (1.5), then take the next fall with everybody else.
6. **Pay**, once every ball has landed (`FallPay`): the lowest leaf scores 5, the second lowest 3, the third 2, every other safe landing 1, a splat 0.
   - Leaves within `TieRange` (60) of the lowest one in their group share the better pay. The group is measured from its lowest ball, so ties can't chain. The next ball gets the pay for its own place: two level for lowest get 5 each and the next gets 2.
   - If everybody splats, nobody scores.
7. **You only need to outlast the others.** The screen counts how many rivals are still falling. When it says none are, you have won the fall as long as you open above the red line, so open.
8. **The last fall**, to the garden, pays double (`LastFallMult` 2): 10, 6, 4 and 2.
9. **The next wilt** comes `LandRest` (1.5 s) after the last ball lands, or `StageMax` (8.5 s) after the wilt before it at the latest. The leaf creaks and trembles for those 1.5 s. Nobody waits for a fixed clock.
10. **No boost.** Ordinary bumps work on the leaves between falls and do nothing in the air.
11. **The end:** 2 s after the last ball lands in the garden (or at `MaxSeconds` 50), the game finishes. Most points wins.

### Scoring, 25 December 2026

The first version paid for the height you opened at, 1 to 5 points by bands. Nobody was compared, so it was three solo timing tests with a gauge to watch. The only contact was a boost in mid-air to burst a rival's leaf: hard to land, worst under lag, and worth 1 point. Compared on paper only:

| Option | Verdict |
|---|---|
| **Lowest leaf wins the fall** | **Chosen.** A game of chicken: everybody faces the same moment, and you watch the others because you only have to outlast them |
| Height bands and bursting leaves (the old rules) | You always know what a height is worth, but there is no contest |
| Last leaf standing, first to open is out | Very tense, but another last-ball-wins game, and people sit out |
| Fall through hoops for points | A collecting game like Cookie Run, and a crowd at that speed can't be judged fairly under lag |
| Everybody pays in, those who land share it | Opening early is always right, so nobody takes a risk |

After a second look: ties are 60 wide, because at 1650 a ball falls about 27 in one frame at 60 a second; leaves can't open above 1400, or one early opener would keep everybody waiting; and balls pass through each other in the air, because one landing on a slowed rival would be a hard, lag-prone hit.

## Round timeline

Times depend on the players: each fall ends when the last ball lands.

| Time | What happens |
|---|---|
| Intro | The shared sweep from above the top leaf, then a dive down the stalk past the red hoops to the garden and back up: the whole drop is shown once |
| 0 to 1.5 s | On the top leaf: it trembles and creaks |
| 1.5 s | Fall 1. A ball that opens at the red line lands about 4.6 s after the wilt, one that opens as early as it can about 6.4 s after |
| About 6 to 8 s | The last ball lands and the fall is paid: "+5", "+3", "+2", "+1". 1.5 s later leaf 1 wilts |
| About 8 to 23 s | Falls 2 and 3, each faster |
| About 19 to 25 s | "LAST DROP! DOUBLE!": the fall to the garden. The music switches to its intense version |
| About 25 to 33 s | Results by score |

## Tuning

All on `BP_MG_LeafItLate_GM`, category `Tune`, except the fall handling, which is on `BP_LL_PC` (category `Tune`) because the owner runs it. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `FallSpeeds` (PC) | 1200, 1350, 1500, 1650 | Make the red line rush up faster | Give more time to watch the others |
| `LeafFallSpeed` (PC) | 400 | Shorter floats | Longer, calmer floats |
| `LeafBrake` (PC) | 0.3 s | Leaves opened at the red line land harder: check the sum below | |
| `OpenTop` | 1400 | Safer, earlier opens, and more waiting | Everybody opens closer together |
| `SplatLine` | 300 | More splats | Not below 280 (see the sum below) |
| `FallPay` | 5, 3, 2, 1 | | |
| `LastFallMult` | 2 | The last fall decides more rounds | 1 turns it off |
| `TieRange` | 60 | More shared places | Under about 30 the frame decides |
| `OpenShowDelay` | 0.3 s | | At 0 the host sees rivals' leaves sooner than anybody else |
| `RedFrom` | 500 | An earlier warning before the red line | A later one |
| `FirstFold` | 1.5 s | | |
| `LandRest`, `StageMax` | 1.5 s, 8.5 s | A longer breather | A faster game. Keep `StageMax` at least 1.5 above the longest float (about 6.4) |
| `SplatSeconds` | 1.5 s | | |

Check every number against the ball: at 1650 a ball is down to a safe 650 after about 280 of braking, inside the 300 line. A fall of 4500 with no leaf takes about 4.4 s at 1200 and 3.6 s at 1650.

## Player counts

| Players | Leaves | Notes |
|---|---|---|
| 2 | Small (radius 1200) | A pure duel: 5 against 3 on each fall and 10 against 6 on the last. Somebody who always opens early gets 15 of a possible 25. No AI |
| 3 to 8 | Small | Three places worth having, and the fourth ball down still gets 1 |
| 9 to 12 | Large (radius 1600, `BP_ArenaExtension`, `MinPlayers` 9) | More room on each leaf; the shaft walls move out with them |

## Finishing order

The Score module ranks by total. Ties share a place and go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points". The game ends on the last landing, not on a clock: `EndGame` calls the parent `FinishMinigame`.

## Controls

`BP_LL_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 650 | Rolling on the leaves between falls |
| `bCanJump` | on, but `BP_LL_PC` replaces what the button does | On, so the briefing and the HUD show the row under the definition's label, "Leaf". In the air it opens the leaf; on a leaf it does nothing (no hops onto the stalk). The same idea as the putt that replaces Mole in One's boost |
| `bCanBoost` | off | One button |
| `AirControlOverride` | 1.0 (keep) | Steering while falling |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 0.8, so bumps on a leaf don't throw balls into the stalk too hard.

## Arena

Units are cm. The garden is at `FloorZ` 2000. Leaves are horizontal discs round the stalk; their centres share X and Y (0, 0). `ArenaCentre` is the top leaf's centre at its surface (0, 0, 20000), so staging and the shared intro happen up there.

```
   side view (not to scale)
   z 20000  ====top leaf====   wilts at 1.5 s
               | stalk |
               |  ..   |  plain hoops at 1400, 1000 and 600, a red one at 300
   z 15500  ====leaf 1======   wilts 1.5 s after the last ball lands
               |       |
   z 11000  ====leaf 2======   the same
               |       |
   z 6500   ====leaf 3======   the same
               |       |
   z 2000   ==garden (solid)==
```

- **Leaves:** discs of radius 1200 (large 1600), 60 thick, flat top, round a hole of radius 200 for the stalk. Spawn markers on the top leaf: 12 on a circle of radius 800, 92 above the surface.
- **Stalk:** a twisting column of radius 150 from the garden to z 21000. It is solid; a ball falling against it slides down it.
- **Shaft walls:** invisible Pawn-only cylinder of radius 1250 (large 1650) from the garden to z 21000, as a ring of 24 boxes, so a ball can't fall past a leaf. Tagged `NoExtensionWall` and `ExtensionWall` for the two sizes.
- **Hoops** round the stalk above each landing: one bright red ring at 300, the splat line, and plain pale ones at 600, 1000 and 1400 (where leaves start to open). Radius 300. Scenery, no collision.
- **The wilt:** each leaf actor (`BP_LL_Leaf`, placed) has `FoldAt` from the game state. At that server time every machine turns its collision off and plays the wilt (the leaf droops 30 degrees and fades). Nothing moves under a ball before that moment; the collision is simply gone.
- **Garden:** the bottom, a big lawn disc radius 3000 with giant vegetables round the edge outside the walls. It never wilts.
- **Sky:** open above the top leaf for the intro; clouds as a layer at z 13500 between leaf 1 and leaf 2, scenery only, thin enough not to hide the leaf below from the look-down camera (check by capture).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LeafItLate_GM` | `BP_Minigame_GM` (from `new_minigame`, module Score) | Tune variables; `Stage` (1 to 4), `ScheduleFold` (writes the next time in `FoldTimes`, at least 1.5 s ahead), `StageTick` (0.1 s: has everybody landed, or is the fall out of time), `JudgeResult` (see Networking), `PayStage` (sorts the reported heights, groups ties, pays), `EndGame`; game-state class `BP_LL_GS`, controller `BP_LL_PC`, pawn `BP_LL_Ball` |
| `BP_LL_GS` | `BP_Minigame_GS` | Replicated: `FoldTimes` (array of server times, each added as it is decided), `Stage`. `bHideCount` on |
| `BP_LL_PC` | `BP_Minigame_PC` | Fall Tune values; `LeafTick` (local: landing, splat, reports), `OpenLeaf`; camera (`ChooseView`); `bUseHudFrame` and `FeedHud` |
| `BP_LL_Ball` | `BP_Character` | Replicated `LeafState` (0 shut, 1 open, 2 landed, 3 splat), `OpenH`, `OpenAt`. `FallMove` (the fall's top speed and the leaf's braking, see Networking). Ignores other balls while falling. The leaf mesh is shown on every machine from `LeafState`, a rival's only `OpenShowDelay` after `OpenAt`. `ShadowRing` component placed every tick on every machine (see UI) |
| `BP_LL_Leaf` | Actor, placed 4 times | `LeafIndex`; reads its `FoldAt` from the game state; wilts and drops its collision at that server time. Small and large meshes, tagged `NoExtension` and `Extension` |
| `DA_MG_LeafItLate` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces (see the [playbook](README.md#shared-pieces)):

- **Owner-judged result** (built by Roll Up, Roll Up; specified in [roll-up-roll-up.md](roll-up-roll-up.md#the-owner-judged-result-shared-piece)). It needs the position history part (`PosHistory`, `PosAt`). The bump referee already keeps one for every ball, about 0.48 s long (40 samples, 12 ms apart). The checks here look back about 0.35 s at 150 ms, so try that before building a longer one.
- **Fun log.** Events: `score`, `lead`, `open` (value = `H`), `land` (value = pay), `splat`, `idle`.
- **World pop** (`UI/Widgets/WBP_WorldPop`), for the pay and "SPLAT!" over each ball.

## Networking

- **Owner-judged.** The opening height and the landing are judged on the owning machine and reported, because on the last fall 150 ms is about 250 of height. The host compares the reported heights, so lag doesn't choose the winner.
- **The fall runs the same on both machines.** `FallMove` caps the falling speed and brakes an open leaf inside `OnCharacterMovementUpdated`, using only the move's own time step and `LeafState`, so the host gets the same answer when it replays the owner's moves ([networking](../unreal/networking.md#movement-and-bouncing)). Movement checks stay on for the whole fall.
- **Order matters.** The owner sends its reliable "open" report before the first braking move, and the two arrive in that order. The host sets `LeafState` on its copy as the report comes in, so the braking moves that follow match. If the host refuses a report, its copy keeps falling and the normal correction puts the owner right. This is the part to try first.
- **What is sent** (`ReportResult`):
  - On opening: `Kind` "open", `Value` = `H`, `Data` = ball location, `At` = when.
  - On landing: "land", `Value` = 1 for a safe landing and 0 for a splat, `Data` = (`H` of the opening, stage, 0).
- **The host's sanity checks** in `JudgeResult` (each refusal logged with a code):
  1. "open": the ball is in its fall (`FoldAt` has passed, not yet landed) and hasn't opened this fall; `H` is between `SplatLine` - 30 and `OpenTop` + 100; the host's `PosAt` for that ball between `At` and `At` + ping + 0.2 s comes within `OpenSlack` (300) of the reported height. Lag makes the host's copy late, not early, so the window looks forward from `At`.
  2. "land": follows an "open" this fall, or is a splat with none; the host's `PosAt` in the same window is within 150 of the landing's surface plus 25.
  3. The ranking rests on the owner's reported `H`, within these checks. A cheat could gain up to `OpenSlack`; that is accepted, as in Roll Up, Roll Up.
- **Pay waits** for every ball's "land", or until `StageMax` - `LandRest` (7 s) after the wilt. A ball with no report by then counts as a splat. Players who left are skipped.
- **Nobody sees rivals sooner than others do.** The host hears of a client's leaf about 0.15 s late at most and another client about 0.3 s late, which would let the host open 250 lower on the last fall. So every machine, the host's too, shows a rival's open leaf and takes it off the falling count at `OpenAt` + `OpenShowDelay` (0.3 s). Your own leaf shows at once.
- **Balls ignore each other** from the wilt until they land, on every machine. A ball that lands inside another keeps ignoring it until the two are apart, with one gentle push outward from its owner.
- **Leaf state** replicates on the ball; every machine shows the leaf, the splat squash and the shadow ring from it. `ForceNetUpdate` after each change.
- **The wilt** is data: `FoldTimes` on the game state, read against `GetServerWorldTimeSeconds` by every machine, so leaves wilt together. Each time is written at least 1.5 s ahead, so it always arrives before the leaf goes.

## UI

**Definition:**

- `DisplayName` LEAF IT LATE.
- `Tagline` "Open it last".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Press jump to open your leaf and float down." / "Open it lowest to score most. Too low? Splat!" / "The last fall is worth double."
- `Controls`: Move "Move", Jump "Leaf".
- `AccentColour` beanstalk green (0.3, 0.75, 0.2).
- `Icon`: a ball under a leaf, a red splat below.

**Briefing:** the shared screen, with move and jump rows (jump labelled Leaf).

**Depth cues.** Reading height from above is the game's main risk, so there are four cues and all must agree.

1. **Shadow ring** (`BP_LL_Ball.ShadowRing`, every ball, every machine): a flat ring mesh placed each tick on the first solid surface below the ball (a trace down against WorldStatic, ignoring wilted leaves), 2 above it.
   - Outer radius = 40 + 260 x clamp(`H` / 1400, 0, 1): it shrinks to the ball's own size as it lands. Above `OpenTop` it stays at 300.
   - Your own ring is 12 thick: pale grey while it is too high to open, leaf green from `OpenTop`, red from `RedFrom` (500), and red and dashed below the splat line. The dashes mean it no longer depends on colour alone.
   - Other balls' rings are 5 thick, white, plain, with a dark disc (radius 30, 40% opacity) in the middle like a real shadow.
   - Hidden once that ball's leaf is seen to open.
2. **Height bar** in the HUD (below).
3. **Hoops** in the world (see Arena): you fall past plain ones, then the red one.
4. **Sound:** the wind rises with speed, a soft tick plays at each plain hoop, and one clear warning plays at `RedFrom`, just above the red line.

**HUD:** the shared HUD frame (`bUseHudFrame`, filled in `FeedHud`). No HUD widget of this game's own.

- **Height bar:** `SetMeter`, your height above the landing out of `OpenTop`: it stays full with the tag "TOO HIGH" above that, empties as you fall, and is red from `RedFrom`. It never shows a pay or a place.
- **Who is left:** `SetHeldAlert` with the number of rivals still falling with their leaf shut, "3 STILL FALLING". When none are, "ALL OPEN!" in gold. It uses the same 0.3 s delay for everybody.
- **Which fall:** `SetStatus`, "FALL 2 OF 4", then "LAST FALL x2".
- Scores come from the frame itself.

**In the world:**

- **Leaf** (`SM_Bean_Leaf`) over each ball whose leaf is open, swaying, attached to the capsule (not the rolling mesh). A rival who has opened floats up out of view, so the falling count tells you too.
- **Numbers:** when the fall is paid, a white "+3" rises over each ball, gold for the lowest leaf. "SPLAT!" in red over a splat, as it lands.
- **Your ball:** the shadow ring is the "your ball" marker in this game (thick, coloured); add a small white arrow 80 over your ball too, because twelve balls fall together.

**Your own news** (`PushAlert`): "LOWEST! +5" (gold), "SPLAT!" (red). A press while too high plays a dull click and the "TOO HIGH" tag flashes.

**Shouts:** "LAST DROP! DOUBLE!" as leaf 3 wilts, only then.

**Camera:** `BP_LL_PC.ChooseView` (`SetViewMode` 11). In a fall: 900 above the ball and 250 behind along the camera's yaw, looking at a point 600 below the ball (about 70 degrees down). It is held rigidly to the ball during a fall (no lag at these speeds) and eased over 0.3 s at each wilt and landing. On a leaf: the shared follow camera, pitched down a little more (35 degrees). The intro is a custom `ChooseView` too: the shared sweep above the top leaf, then the dive down the stalk.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/beanstalk.py`; import with `Tools/leafitlate_import.py`; map with `Tools/leafitlate_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Bean_Pad` | Leaf platform: a disc of radius 12 m, 0.6 m thick, with a leaf outline (pointed tip, wavy edge) cut no smaller than 11.5 m from the centre, a 2 m hole in the middle, veins painted on top. Origin at the centre of the top | `Leaf` (`MI_Kit_BeanLeaf`), `Vein` (`MI_Kit_BeanVein`), `Under` (`MI_Kit_BeanLeafDark`) | 16 wedge hulls (`UCX_`) round the hole |
| `SM_Bean_PadLarge` | The same at radius 16 m | Same | 16 wedge hulls |
| `SM_Bean_Stalk` | Twisting stalk segment, radius 1.5 m, 20 m tall, 8 coarse facets, a slight spiral groove. Stacked 10 high. Origin at the bottom centre | `Stalk` (`MI_Kit_BeanStalk`), `Groove` (`MI_Kit_BeanLeafDark`) | One convex hull (8-sided prism) |
| `SM_Bean_Leaf` | The parachute leaf over a ball: 1.4 m long, 1 m wide, cupped down, a short stem. Origin at the stem tip (attach point, 0.6 m above the ball centre) | `Leaf`, `Vein` | None |
| `SM_Bean_Hoop` | Flat ring, radius 3 m, 0.15 m wide, 0.05 m thick. Origin at the centre | `Hoop` (`MI_Kit_BeanHoop`, or `MI_Kit_BeanHoopRed` for the splat line, set per actor) | None |
| `SM_Bean_ShadowRing` | Flat ring, radius 1 m, 0.1 m wide, made with `Mesh.one_sided`, plus `SM_Bean_ShadowRing_Dash` (a dashed ring). Scaled per tick. Origin at the centre | `Ring` (`MI_Kit_BeanRing`, unlit-looking: emissive 1, colour set by a dynamic instance) | None |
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
| `MI_Kit_BeanHoop` | Pale cream (0.9, 0.88, 0.75) | Emissive strength 0.5 |
| `MI_Kit_BeanHoopRed` | Red (1.0, 0.1, 0.1) | Emissive strength 2 |
| `MI_Kit_BeanRing` | White | Emissive 1; the Blueprint sets a dynamic instance's colour |

**Map** (`Tools/leafitlate_build.py`, safe to rerun): the four leaves that wilt as `BP_LL_Leaf` (small and large meshes tagged `NoExtension` / `Extension`), a `BP_ArenaExtension` with `MinPlayers` 9, the stalk segments, hoops above each landing, tendrils and pods, the cloud layer, the garden and vegetables, shaft walls for both sizes, 12 spawn markers on the top leaf, and a bright high-altitude sky with the sun high so shadows fall straight down.

Add a `Gallery/Beanstalk` group to `KitGallery` (a leaf at 0.2 scale, the stalk, the parachute leaf on a ball, hoops, the shadow ring variants).

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Bean_Creak` | New, 1.5 s | The leaf about to wilt. It is the warning before each wilt; it must be heard |
| `S_Bean_Wind` | New, 3 s loop | Falling; volume and pitch from fall speed |
| `S_Bean_Tick` | New | Passing a plain hoop: soft, the same each time |
| `S_Bean_Warn` | New | Just above the red line. It must be heard |
| `S_Bean_Open` | New | The leaf opening: a leafy whump |
| `S_Bean_Land` | New | A soft leafy landing; a bright chime when you were lowest |
| `S_Bean_Splat` | New | Splat |
| `S_Music_Bean`, `S_Music_BeanIntense` | New, 24 s loops | Music; intense from the last fall (the game is too short for a 15 s rule) |
| `S_Hit_Soft`, `S_Hit_Hard` | Existing | Bumps on the leaves |
| `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win` | Existing | |

Synthesise with `Tools/audio/make_beanstalk_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Can you judge your height from the look-down camera, with the ring, the bar, the hoops and the warning? Try this first, with plain shapes.
2. Do you watch the others and hold on because they do?
3. Do people splat now and then, and laugh? Never splatting means the red line is too easy to read; splatting every time means it can't be read.
4. Is "3 STILL FALLING" easy to take in while falling?
5. Do the falls feel lonely without contact? If so, bring rivals closer in view before adding a rule.
6. Is waiting for an early opener to land dull?

**Script:** `Tools/mp_test/leaf_round.py`, host and one client.

1. Fall 1: the client opens at 900 and the host at 600. The host gets 5 and the client 3, on both windows.
2. Fall 2: the client opens at 400 and the host at 440. Both get 5.
3. Fall 3: the client never opens. It splats for 0 on both windows, is squashed, and takes the next fall.
4. Last fall: the client opens lowest and gets 10. Each window shows the other's leaf 0.3 s after it opened.
5. Send an "open" with `H` 400 while the host's copy is 1300 up: refused.
6. The two balls fall through each other, and stand apart after landing on the same spot. Neither is thrown or pulled back during a fall.
7. Both windows agree on the results, and a second round starts clean.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Leaf It Late to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Open it last"). In its body link docs/minigames/leaf-it-late.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Leaf It Late grey-box from docs/minigames/leaf-it-late.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. It needs the owner-judged result from docs/minigames/roll-up-roll-up.md;
if that isn't built yet, build it first exactly as that spec describes.
- Create it with Tools/new_minigame.py ("LeafItLate", "LEAF IT LATE", modules ["Score"]).
- Build the four leaves and the garden (scaled cylinders with a hole made of wedge boxes), the stalk (a tall cylinder),
  hoops (flat cylinders), shaft walls for both sizes and 12 spawn markers from a rerunnable
  Tools/leafitlate_build.py.
- Write the wilts from the server clock, the fall (speed cap, open, brake, float, land, splat) as a rule inside
  OnCharacterMovementUpdated, the reports and the host's sanity checks, the ranking and ties, the delayed view of
  rivals' leaves, and balls passing through each other in the air.
- Build the shadow ring, the hoops and the HUD frame's height bar and falling count now: they are the game's
  readability. Use cube and flat-cylinder placeholders for the leaf.
- Fill DA_MG_LeafItLate and leave it disabled until Richard has played it.
Then play one full round with a host and one client and check every rule once.
Save as you go. Restart the editor before trusting a play test after editing graphs by
script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Leaf It Late (docs/minigames/leaf-it-late.md, Networking and What to check sections). Write
Tools/mp_test/leaf_round.py as the spec describes and run it with a host and one client, including
the forged report. Check every opening, landing and score from the client side as well as the
host. Fix what fails, then record results and lessons
in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Finish the Leaf It Late HUD and depth cues from the UI section of docs/minigames/leaf-it-late.md and the UI
style in docs/unreal/conventions-and-resources.md, on the shared HUD frame: the height bar, the falling count,
which fall it is, the shadow ring's states, the arrow, the numbers over balls and the alerts.
Check it by screenshot on host and client: too high, open, red, and splat.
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
wire them: the creak before each wilt, wind from fall speed, a tick per plain hoop, the red-line warning,
open, landing, splat, and the intense music from the last fall. Tell me which ones I need to listen to.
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
- [ ] Created with `new_minigame`; definition registered; Richard enables it after playing
- [ ] Grey-box playable with the shadow ring, hoops, height bar and falling count
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round; forged report refused
- [ ] HUD frame filled; rings, numbers and alerts built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is the look-down camera right, or does a three-quarter view read height better? If height can't be read, try a side-on camera for the falls.
- With very good players a fall comes down to a few centimetres above the red line. Is 60 the right width for a tie?
- Should rivals' heights show as marks beside the height bar? The shared HUD frame's meter can't do that today, so for now you see rivals in the world and in the count.

## Playtest notes

None yet.
