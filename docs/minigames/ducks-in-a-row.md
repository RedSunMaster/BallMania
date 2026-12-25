# Ducks in a Row

**Status:** built 25 December 2026, tested by script only, enabled (Richard, 25 December 2026), played once by hand by Richard, before the balls were lowered ([as built](#as-built-25-december-2026), [playtest notes](#playtest-notes)). Rules revised the same day ([what changed](#changes-25-december-2026)). Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#15-ducks-in-a-row), whose version is older; build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Grow a line of rubber ducks, and cut everyone else's in half |
| Three words | Snip their ducks |
| Format | Free-for-all, ducks counted at five bells, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. Duck lines laid locally on every machine from each ball's path, with only a count replicated; uses the pull as owner input for the whirlpool |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/DucksInARow` |
| Theme | A giant bathtub: soapy water, floating soap bars and a sponge, chrome taps, tiled walls, a plug on a chain |

## Rules

1. Balls start in a ring round the drain (12 `BP_MinigameSpawn` markers), each already leading `StartDucks` (3) ducks. There is something to steal from the first second.
2. **The duck patch.** Loose ducklings bob in one patch of bubbles (`PatchRadius` 450, or 600 from 7 players). A patch holds `PatchPerPlayer` (2) ducks per player, at least 6 and at most 24. The first patch is at the drain, the same distance from everybody. Taken ducks are **not** replaced: once the patch is empty, the only way to grow is to steal.
3. **The patch moves at every bell**, to a random place at least 800 away. Bubbles rise there 3 s before. Ducks nobody took dip under and come up in the new patch with the fresh ones. At the fourth bell it moves to the drain.
4. **Collecting.** A ball whose centre comes within `CollectRange` (70) of a loose duckling adds it to the back of its line. If two balls reach it together, the nearer one gets it.
5. **The line follows your exact path.** Duck `k` (0 is nearest) sits on the ball's path `LeadGap` (70) + `k` x `DuckGap` (65) behind it. A line holds at most `MaxDucks` (24); a ball at the cap can't collect.
6. **Cutting.** Only a boosting ball cuts:
   - For `CutWindow` (0.8 s) after a boost launches, if the ball's centre comes within `CutRange` (70) of a rival's duck `k`, every duck from `k` to the end swims to the back of the cutter's line (up to the cap; the rest go loose where they were).
   - The victim keeps ducks 0 to `k`-1. Points already scored are never lost.
   - If the same boost goes on to touch a duck nearer the victim's ball, those ducks come too. So curling your line round you doesn't protect it.
   - If a player leaves, their ducks go loose where they were.
   - Plain bumps don't cut; they are the shared bounce at `BumpScale` 1.0.
7. **Bells.** With 60, 45, 30, 15 and 1 s left a bell rings and every ball scores 1 point per duck in its line (`BellPay`). Nothing is paid between bells. The last three seconds before each bell tick aloud.
8. **The last bell pays double** (`LastBellPay` 2).
9. **The plug.** At the fourth bell (15 s left) the plug is pulled. A whirlpool pulls every ball toward the drain and gently round it (a pull added to each owner's own input), from `WhirlStart` (0.16) rising to `WhirlEnd` (0.45), with a swirl of `SwirlRatio` (0.35). The last patch is there too, so everyone meets in the middle for the double bell. A ball can always drive out.
10. **Nobody leaves the tub.** Its sides are walled with invisible Pawn-only walls (400 high).

**Changed from the ideas doc:** jump is off. A boosting jump over a line would dodge the rule that lines are cut by rolling through them.

### Changes, 25 December 2026

Richard approved the first two in principle. The rest came from checking the game against the built ones ([below](#fit-with-the-built-games)) and need his look.

| Was | Now | Why |
|---|---|---|
| Touching your own line dropped a duck | Gone. A boost that reaches deeper into a curled line takes more | It punished normal turning. Curling is now a risk without a rule about it |
| No reward for ducks held at the end | The last bell pays double | A late cut can win the game |
| 1 point per duck every 2 s | Ducks are counted at five bells | Lightning Rod's steady pay made its danger pointless until it paid only at the strike |
| Ducks spread over the tub, replaced after 2 s | One moving patch, refilled only at a bell | In Cookie Run cookies kept coming back all round, so there was always something to collect |
| Lines start empty | Everyone starts with three ducks | Stealing is there from the first second |
| Cuts counted for 0.6 s within 55, judged by the host | 0.8 s within 70, seen by the cutter's machine and checked by the host | Richard found Red Rag Rodeo's boost steals too hard. A longer window, touches seen by the thief's machine and a boost that starts at the press raised steals there in script tests. He hasn't replayed it |
| A line was safe for 1 s after a cut | Gone | Losing one duck would have protected the other ten |
| Golden duck worth five at 60 s | Gone | One more rule at the busiest moment, and a prize for being nearest. The last patch does its job |
| Swirl 0.6 and a spiral on the water | Swirl 0.35 and drifting foam flecks | Meltdown's spiral distracted Richard, and the softer swirl came with about ten times fewer corrections |

### Fit with the built games

No game here is proven fun in its current rules: most changed after Richard last played them. He has said he liked two, in earlier rules: Lightning Rod, and Gate Crashers ("its a good game"). Both have one announced moment that everybody faces together, as the bells are here. This table uses what he said, then what tests measured. The deleted games are used only for what went wrong.

| Question | Evidence | This game |
|---|---|---|
| Is it Cookie Run again? | Richard: "its bad". Cookies scored at the touch, and a ram knocked at most three points loose for anyone to grab. Which part he disliked was never recorded | A boost can take most of a line and it joins yours at once, and after a few seconds stealing is the only way to grow. Being able to lose what you hold isn't new by itself. **Still the main risk** |
| Can the leader hide? | Button It: "someone could just get ahead and dodge the ball, no motivation to claim it again". Mole in One: his playtest found no way to catch the leader | Running shows everyone the line, and misses the next patch. Points already scored stay safe; the double last bell is the way back |
| Steady pay or moments? | [Lightning Rod](lightning-rod.md#payday-rules-22-december-2026-as-built): steady pay made dodging the strike free. But for Button It he asked to "score people also based on how long they have the yarn ball", and it now pays every second | Five announced moments, because a cut just before a bell should hurt. If holding a long line feels unrewarded between bells, go back to steady pay |
| Do steals land? | Red Rag Rodeo: "that needs to be easier also" | A wide, long target, with Rodeo's window and boost at the press |
| Do players meet? | Races were boring, "like no competitiveness": players were alone, and nobody could win back places | One patch at a time, first and last at the drain |
| Does the end build up, readably? | Lightning Rod's closing barrage was a mess nobody could react to, but he asked for Gate Crashers' gates to "speed up as the game goes on" | Lines grow at every bell. One change with 15 s left, on the bell's usual rhythm |
| Is it different enough? | Red Rag Rodeo is about boosting into a rival to take the prize, Button It about ramming harder than the last player | You take part of a line, not one prize, and everyone is both thief and target |

## As built, 25 December 2026

Where this differs from the plan above and below, this is what is in the game.

- **Cuts travel on the controller.** `Server_Cut` is on `BP_DR_PC`, not the ball. Only one actor's reliable calls are sure to arrive in order, and a cut must not overtake its boost.
- **Everything is judged in time order.** Cuts are dated at the touch and applied up to 0.15 s later, in that order; ducks are given out at the same moment. Bells are paid that much late too, so a cut just before a bell counts.
- **Leaving.** The ball hands over its ducks as it is destroyed. By the time the game mode hears that a player left, their ball is already gone.
- **`BP_DR_Tub`** is one per map and local. It draws the patch rings, the plug, the foam flecks and the water sounds.
- **The plug's chain is short.** It lies on the water and whips away with the plug. The hanging chain in the first mock-up crossed the balls.
- **Patches.** The ring goes when its patch is empty. From 7 players the first patch keeps within 500 of the drain, so no duck comes up on a waiting ball. A patch holds 36 ducks at most, counting those carried over. Ducks dropped from a line (over the cap, or by a player who left) stay where they fell until somebody takes them; the bell doesn't move them.
- **Pops** add up everything one pass took within 0.2 s, so a curled line gives one number.
- **`M_DR_Kit`** and its six `MI_DR_*` draw the lines. It is a copy of the kit material marked for instanced meshes; the shared one isn't marked.
- **Water** is a deeper teal than first planned, closer to the concept, and yellow stands out better on it.

After the review the same day (in the game, tested by script only):

- **A client's bell.** `BP_DR_GS.ToBell` takes the trip (half the ping) off on a client, so its meter and ticks reach zero with the host's. The clock digits are the shared HUD's and still change a trip later.
- **Finding yourself and the ducks.** The YOU tag stays on all round. `BP_DR_Tub.Pointer`, the board's flat arrow, lies beside your own ball and points to the next patch while it is off screen.
- **Bandanas.** `BP_DR_Ball.BandK` darkens teal, green, yellow and black so that each colour stands out from the water and from the others. Yellow reads as gold, the least different from a loose duck.

Different from the concept: a roll-top tub standing in a room, suds on the rim and not in the water (they could hide a ball), and no golden duck.

| For | Use |
|---|---|
| Blueprints | `Saved/new_games/2026-12-25/ducks/game/install.py` (`check`, `graphs`, `verify`, `save`). Its `src/` holds the graphs as text; `logic_test.py` runs them without the editor |
| Map and gallery | `Tools/ducks_build.py`, placements in `Tools/ducks_layout.py` |
| Meshes, sounds, icons | `Tools/ducks_import.py`, `Tools/audio/make_bath_audio.py`, `Tools/ducks_icons.py` |
| Foam round the balls | `Tools/ducks_foam.py` (`check`, `preview`; `material()` and `card()` in the editor) |
| Test in Play | `Tools/mp_test/ducks_round.py` (`rules`, `round`, `leave`), `Tools/mp_test/ducks_float.py` (depth and foam), `Tools/mp_test/ducks_obstacles.py` (soaps, sponge and swim ring stop a ball) |

### Floating balls and foam (25 December 2026, tested by script only)

Richard: "the balls should be semi submerged with foam effects around them when they move".

- **Depth** is `SINK` (24) in `Tools/ducks_layout.py`: 43% of a ball is under. After changing it, run `ducks_build.sink()` with the map open. It lowers floor, solids, walls and start markers together. Past about 26 the mouths go under.
- **Faces** look 28 degrees higher in this game (`BP_DR_Ball.FaceUp`), or the mouth would be under water. The hat tips back with them.
- **Foam** is one flat card per ball (`FoamCard`, `M_DR_BallFoam`, `Tools/ducks_foam.py`): a thin ring at rest, a bow wave and a wake when rolling, bigger in a boost. Every machine works it out from the ball it sees; nothing is sent. The numbers are in the ball's `Water` category.
- `BP_DR_Ball.FxDust` replaces the shared dust and landing rings. Chosen boost trails stay.
- Ducks have no foam of their own: white behind every duck would hide the bandanas.
- **Lesson:** an unlit white of 0.95 comes out grey after the game's tone curve. The foam's white is 1.5.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the tub shows the balls with their three ducks, the patch bobbing and the plug chain in the middle |
| 0 to 5 s | A dash for the first patch. It empties fast |
| 5 to 15 s | Nothing left to collect: everyone hunts lines, longest first. Ticks from 12 s, bell at 15 s |
| 15 to 60 s | The same beat three more times (bells at 30, 45 and 60 s): new patch, scramble, hunt, bell. Lines grow each time |
| 57 s | A gurgle from the drain (the warning) |
| 60 s | The fourth bell. Alert "LAST BELL: X2!"; the music turns intense; the whirlpool starts and the last patch comes up at the drain |
| 60 to 74 s | Lines dragged into the middle, big cuts |
| 74 s | The last bell, double. Results at 75 s |

How much each bell is worth, if ducks were shared evenly between 4 players: 5, 7, 9 and 11 points, then 13 x 2 = 26. The last bell is about 45% of the total, so the early bells still count.

## Tuning

All on `BP_MG_DucksInARow_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `StartDucks` | 3 | More to steal at once | Start gentler |
| `PatchPerPlayer` (min, max) | 2, 6, 24 | Grow lines faster | Make cutting matter more |
| `PatchRadius` (from 7 players) | 450 (600) | Spread the scramble | Tighten it |
| `CollectRange` | 70 | | |
| `MaxDucks` | 24 | Bigger swings | Cap the leader |
| `LeadGap`, `DuckGap` | 70, 65 | Longer lines, easier to cut | Tighter lines |
| `BellsAtLeft` | 60, 45, 30, 15, 1 s | | |
| `BellPay`, `LastBellPay` | 1, 2 | Make the end matter more (last) | Less |
| `CutWindow`, `CutRange` | 0.8 s, 70 | More cuts (if lines feel uncuttable) | Fewer |
| `CutProof` | 130 | Accept more laggy cuts | Refuse more |
| `WhirlStart`, `WhirlEnd`, `SwirlRatio` | 0.16, 0.45, 0.35 | A harder finish | A gentler one |

`maxRollSpeed` and `BoostPower` are on the controller (see [Controls](#controls)).

## Player counts

| Players | Ducks per patch | Notes |
|---|---|---|
| 2 | 6 | One rival, so every cut is a swing. No AI |
| 3 to 4 | 6 to 8 | Lines cross often; the longest is hunted |
| 5 to 8 | 10 to 16 | Every boost can cut something |
| 9 to 12 | 18 to 24 | The tub is crowded. `ViewScale` 1.2 |

At 12 players there are 36 ducks at the start and 156 at the end, about 100 m of line in a 640 m² tub. That is a tangle on purpose, but check it in a screenshot with BIG ARENA test players.

## Finishing order

The Score module ranks by total. Ties share a place and go to the shared [dice roll-off](../minigame-framework.md#tie-break-dice-roll-off). `ResultText` is "`N` points".

## Controls

`BP_DR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | A long line swings wide behind a fast ball |
| `bCanJump` | off | Lines are cut by rolling through them |
| `bCanBoost` | on, "CUT" | The only way to cut |
| `BoostPower` | 2.5 | 700 x 2.5 x 0.7 = 1225: one quick slash across a line |
| `BoostCooldown` | 2.5 | Default |
| `bBoostSteer` | on | Aim the cut |
| `bCanDraft`, `bSlopeSpeed` | off | |
| Camera | arm 900, pitch -55 | See your own line. The default shows only two ducks behind the ball |
| `bUseHudFrame` | on | The shared HUD |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the water (`FloorZ`; water at z 2000 like the template). `ArenaCentre` is the drain. `ViewScale` 1.0 (1.2 from 9 players).

```
                 plan, water 3200 x 2000 inside the tub (not to scale)
   +-----------------------------------------------------------+  taps
   |   ~      [ soap ]          ~             ~        [sponge]|  at this
   |       ~             ~           [ soap ]       ~          |  end
   |   ~          ~           ( drain )         ~         ~    |
   |        [ soap ]     ~            ~       ~          ~     |
   |    ~         ~         ~     ~        [ swim ring ]  ~   |
   +-----------------------------------------------------------+
                                                ~ = loose duckling
```

- **Water:** drawn at z 2000, 3200 x 2000, rounded at the ends like a tub. It has no collision. Balls roll on a hidden floor 24 under it (`DR_Bed`), so they [float](#floating-balls-and-foam-25-december-2026-tested-by-script-only) 43% under. Soaps, sponge and swim ring stand on that floor too, so 24 of their height is under water. Invisible Pawn-only walls run along the inside of the tub, up to 400 above the water.
- **Obstacles** (solid, 60 to 80 high; `BP_DR_Ball` steps up 10 instead of the shared 45, so nothing rolls onto them):
  - three soap bars, 250 x 150 x 60;
  - a sponge, 300 x 200 x 80;
  - a striped swim ring, 300 across and 80 high.

  Lines wrap round them, and a cutter has to read the way round.
- **Drain:** at the centre, a flat chrome ring 200 across, with the plug and its chain. Visual only; nothing falls in.
- **Spawn markers:** 12 in a ring round the drain, about 700 out, facing it, 92 above the hidden floor. That leaves room for three ducks behind each ball.
- **Patch spots:** random, the whole patch inside the walls. Each duck at least 100 from walls and obstacles, and 150 from every ball where there is room.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DucksInARow_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StartMatch` override (patch size from `PlayersAtStart`, start ducks); `CollectTick` (0.05 s; finds every ball in range of a duck, gives it to the nearest and shuffles exact ties), `OfferCut(Cutter, Victim, Index)`, `Cut(Cutter, Victim, Index)`, `RingBell` (if the clock jumps past several bells, only the latest rings), `MovePatch`, `PullPlug`, `ResetArena`; game-state class `BP_DR_GS`, controller `BP_DR_PC`, pawn `BP_DR_Ball` |
| `BP_DR_GS` | `BP_Minigame_GS` | Replicated: `WhirlNow` (0 before the plug), `SwirlSign`, `NextBell` (server time), `PatchSpot`. `GetPull(Ball)`, copied from Meltdown: inward toward `ArenaCentre` at `WhirlNow` plus a swirl at `SwirlRatio`, fading to zero over the last 200 before the centre, and zero before the plug |
| `BP_DR_Ball` | `BP_Character` | Replicated `DuckCount`. Local on every machine: `Trail` (positions every 5 cm of travel, 350 longer than the longest line, seeded straight back from the spawn), and an instanced mesh with up to 24 ducks wearing the ball's colour. `DuckPos(k)` (pure, from the trail) places them each tick. While its own boost can cut, the owner's machine tests its ball against the lines it draws and sends `Server_Cut(Victim, Index)`. `Multicast_Cut(Victim, Index, Count)` (unreliable) plays the swim |
| `BP_DR_Loose` | Actor, replicated | A loose duckling, bobbing and drifting (with the whirlpool, from the server clock and its spawn point). Destroyed by the host when collected |
| `BP_DR_PC` | `BP_Minigame_PC` | Movement defaults; `FeedHud` fills the shared HUD |
| `DA_MG_DucksInARow` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**How lines stay cheap:**

- Only `DuckCount` replicates. Each machine records every ball's path as it sees it and lays the ducks along it.
- An owner's own path, and the host's copy of it, are the same path a few frames apart, so their ducks are in the same places. Another machine's view of a remote ball is smoothed and late, so its ducks sit further back.
- When a count grows past the trail's recorded length (after a big cut), the extra ducks bunch at the end of the trail until the ball has rolled far enough.
- Ducks have no collision and are never physics.
- A cut is a count change, so every machine re-lays both lines. `Multicast_Cut` only adds the show: a splash at the cut duck, and the cut ducks swimming over to the cutter's tail for 0.4 s.

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score` (at each bell), `lead`, `collect`, `cut` (value = ducks taken), `line` (value = ducks held, at each bell).
- **Per-player pop**, for "SNIP! 6 DUCKS" and "LOST 6 DUCKS".
- **Pull as owner input** for the whirlpool. It isn't in the shared bases: copy `GetPull` from `BP_MD_GS`, and the pull and the stick-aimed boost from `BP_MD_PC`, as Polar Shuffle did (see [meltdown.md](meltdown.md#shared-piece-pull-as-owner-input)). The boost must aim from the stick, not the pull, or a cut aimed across the whirlpool goes into the drain.
- **Head-count scaling** (`PlayersAtStart`) for the patch size.
- **Owner-seen touches**, the way [Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only) does them: the thief's machine reports, the host checks. A cut touches a drawn duck, not a ball, so copy the pattern, not the graph.

## Networking

- The host decides collects, bells, pay and the patch. It also applies every cut.
- **The cutter's machine sees the cut.** At 150 ms a client sees a rival's line about 100 behind where the host has it, and the line has moved another 100 by the time a report arrives. So the cutter's own machine tests its ball against the line on its screen and sends the victim and the duck. The host accepts if:
  - that ball's boost launched within `CutWindow` plus 0.3 s for the trip;
  - its own copy of the cutter was within `CutProof` (130, Rodeo's number) of where duck `Index` has been in the last 0.5 s. That is the piece of the victim's trail from the duck back 350, so nothing extra is recorded.

  It cuts at the reported duck. If that duck has already gone, nothing happens. The host's own ball and bots are tested on the host.
- **The price:** a victim at high ping can lose ducks they had just pulled clear on their own screen. Rodeo takes the same side. Two cuts on one line both count: each takes what is left behind the duck it touched.
- **The boost starts at the press** (the shared default). Making clients wait for the host's answer cut their steals in Rodeo.
- **The cut is a count change,** not a launch: no movement is touched, so it can't cause corrections. The cutting boost is the shared boost.
- **The whirlpool** is the pull as owner input: `WhirlNow` replicates on the game state, and each owner adds it to its own moves.
- **Loose ducklings** are replicated actors placed from the server clock and their spawn point. They don't replicate movement.
- **Corrections check at 150 ms:** a client collecting and turning tightly for 10 s, boosting across the host's line, and rolling in the whirlpool with nothing held and while boosting out. Count `Server: Error for` lines (the aim is 0). Boosting **into a ball** still makes small jumps at 150 ms in every built game; lines let you cut without touching the ball, so aim the check there.

## UI

**Definition:**

- `DisplayName` DUCKS IN A ROW.
- `WinRule` "Most points wins".
- `HowToPlay` (three lines, [format](../minigame-framework.md#help-text)):
  - "Roll over ducks to grow your line."
  - "Boost through a rival's line to steal ducks."
  - "Bells score your ducks. The last is double."
- `Tagline` "Snip their ducks".
- `Controls`: Move "Move", Boost "Cut".
- `AccentColour` duck yellow (1.0, 0.82, 0.1).
- `Icon`: a ball leading three rubber ducks, a pair of scissors across the last one.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame), filled from `BP_DR_PC.FeedHud`. No HUD widget of its own.

- **Meter:** time to the next bell, with a duck icon (`T_UI_DuckGlyph`, a white glyph drawn by `Tools/action_icons.py`). Pink with an "x2" tag for the last bell only: Richard read a plain "x1" as a multiplier.
- **Status:** "NEXT BELL: +7", as Lightning Rod shows its next strike.
- **Alert:** "LAST BELL: X2!" with 15 s left (alerts wrap at about 16 letters). The gurgle, the plug and the whirlpool show the rest.
- **By your ball:** the frame's own "+7" when a bell pays.

**In the world:**

- **Line colour:** each duck wears a bandana in its owner's ball colour. Every line also starts at its ball and trails behind it, so ownership is read from shape (the line's path to a ball) as well as colour.
- **A cut must be obvious on every screen:** white foam at the cut duck, a snip, and the ducks swimming to their new line.
- **Patch:** a ring of bubbles, so it can be found from across the tub. Nothing else in the tub floats or spins like a pickup.

**Per-player pops:** "SNIP! 6 DUCKS" (gold) for the cutter, "LOST 6 DUCKS" (red) for the victim. A plain "+N" always means points, so cuts never use one. Cuts use pops, never `Shout`.

**Camera:** the follow camera pulled back and up: arm 900, pitch -55, set on the controller. The default (400, -35) shows only two ducks behind the ball; this shows about six, and more when the line bends. Check it with a line of 24.

**Results:** "`N` points".

## Art

Concept: `MinigameConcepts/15-ducks-in-a-row.jpg`. Ignore its golden duck; that rule is gone.

Script `Tools/blender/assets/bathtub.py`; import with `Tools/ducks_import.py`; map with `Tools/ducks_build.py`.

As built, 27 meshes and 26 materials. All `/Game/BallMania/Art/Stylised/Kit/SM_Bath_<name>`. Sizes in metres.

| Name | Size | Triangles | Origin | Slots (material without `MI_Kit_`) | Collision |
|---|---|---|---|---|---|
| Duck | 0.51 x 0.34 x 0.45 | 420 | waterline, centre; faces +X | `Duck` BathDuck, `Beak` BathBeak, `Tint` Cream, `Trim` Sugar, `Eye` PropBlack | none |
| Tub | 34.4 x 22.4 x 9.0 (z -8.5 to 0.5) | 2538 | water's centre | `Enamel` Enamel, `Paint` BathTubPaint, `Feet` Brass | none: the invisible walls block |
| Water | 32.1 x 20.1, flat sheet, scum scraps 6 mm up | 1233 | centre of the top | `Water` BathWater, `Light` BathWaterLight, `Deep` BathWaterDeep, `Edge` BathWaterEdge, `Foam` BathFoam | 1 flat box 32 x 20 x 0.5, top at 0 |
| Soap | 2.5 x 1.5 x 0.6 (0.82 with bubbles) | 1058 | foot, centre | `Soap` BathSoap, `Dark` BathSoapDark, `Foam` BathFoam | 1 hull of its outline |
| Sponge | 3 x 2 x 0.8 | 577 | foot, centre | `Sponge` Sponge, `Hole` BathSpongeHole | 1 hull |
| Float | 2.93 across, 0.8 tall (valve 0.9) | 566 | foot, centre | `Ring` BathTowel, `Foam` BathFoam | 12 hulls, hole open |
| Drain | 2.0 across, 25 mm proud of the water | 332 | centre | `Chrome` BathChrome, `Grate` PropMetalDark | none |
| Plug | 0.9 across, 0.43 tall | 380 | base | `Plug` BathPlug, `Chrome` BathChrome | none |
| Chain | 1 m along Z | 350 | bottom | `Chrome` BathChrome | none |
| Fleck | 0.16, flat | 24 | centre | `Foam` BathFoam | none |
| Bubbles | 1.43 x 1.39 x 0.88 | 916 | foot | `Foam` BathFoam, `Shade` BathFoamShade | none |
| PatchRing | radius 4.5, up to 0.31 tall | 4044 | centre, on the water | `Foam` BathFoam, `Shade` BathFoamShade | none |
| Taps | 4.0 tall, spout reaches 3.45 along +X | 1442 | foot | `Chrome` BathChrome, `Handle` China, `Hot` CandyRed, `Cold` ChinaBlue, `Dark` PropMetalDark | none |
| Wall | 20 x 20, towel rail | 1504 | foot, centre; face at x 0 looks +X | `Tile` BathTilePale, `TileAlt` BathTileSage, `Rose` BathTileRose, `Grout` Grout, `Chrome` BathChrome, `Towel` BathTowel, `Stripe` BathFoam | none |
| WallPlain | 20 x 20 | 768 | as Wall | `Tile` BathTilePale, `TileAlt` BathTileSage, `Rose` BathTileRose, `Grout` Grout | none |
| WallWindow | 20 x 20, real hole, blind | 740 | as Wall | `Tile` BathTilePale, `TileAlt` BathTileSage, `Rose` BathTileRose, `Grout` Grout, `Frame` China, `Blind` BathTowel | none |
| WallTop | 20 x 20, tile edge then paint | 142 | as Wall | `Tile` BathTilePale, `TileAlt` BathTileSage, `Rose` BathTileRose, `Grout` Grout, `Trim` China, `Paint` BathWall | none |
| Ledge | 10 deep x 20 x 9 | 328 | foot, at the wall; sticks out along +X | `Tile` BathTilePale, `TileAlt` BathTileSage, `Rose` BathTileRose, `Grout` Grout, `Top` Enamel | none |
| Floor | 80 x 60 | 1922 | centre of the top | `Floor` BathFloor, `Alt` BathFloorAlt, `Joint` BathFloorJoint | none |
| Mat | 12 x 6 x 0.54 | 516 | foot | `Mat` BathMat, `Stripe` BathTowel | none |
| Bottle | 6.4 tall | 256 | foot | `Body` BathBottleSage, `Label` BathLabel, `Band` BathBottleRose, `Cap` China | none |
| PumpBottle | 5.62 tall | 308 | foot | `Body` BathBottleRose, `Label` BathLabel, `Cap` ChinaBlue | none |
| Jar | 2.6 tall | 194 | foot | `Salt` BathSoap, `Glass` Glass, `Cork` Worktop | none |
| Shelf | 12 long, 4 deep | 966 | at the wall; sticks out along +X | `Wood` Worktop, `Chrome` BathChrome, `Towel` BathTowel, `Rose` BathBottleRose, `White` BathFoam, `Glass` Glass | none |
| Towels | 3.12 tall | 612 | foot | `Towel` BathTowel, `Rose` BathBottleRose, `Stripe` BathLabel | none |
| BrushCup | 6.87 tall | 344 | foot | `Cup` China, `Band` BathBottleSage, `Towel` BathTowel, `Rose` BathBottleRose, `Bristle` BathFoam | none |
| Slipper | 5.2 long | 635 | foot | `Upper` BathBottleRose, `Lining` BathFoam, `Sole` BathLabel | none |

**Materials.** Instances of `M_Kit_Master`, made by the import script from `EXTRA_COLOURS`. Colours are linear. `ShadeDown` 0.82 and `ShadeUp` 1.12 as the rest of the kit.

| `MI_Kit_` | Colour | Variation | Glow | Roughness |
|---|---|---|---|---|
| BathDuck | 1, 0.7, 0.035 | 0.03 | 0.06 | 0.5 |
| BathBeak | 1, 0.26, 0.02 | 0.03 | 0.05 | 0.5 |
| BathWater | 0.115, 0.5, 0.5 | 0.05 | 0.04 | 0.55 |
| BathWaterLight | 0.155, 0.565, 0.555 | 0.05 | 0.04 | 0.55 |
| BathWaterDeep | 0.088, 0.44, 0.455 | 0.05 | 0.04 | 0.55 |
| BathWaterEdge | 0.27, 0.65, 0.62 | 0.05 | 0.04 | 0.55 |
| BathFoam | 0.93, 0.96, 1 | 0.03 | 0.1 | 0.9 |
| BathFoamShade | 0.72, 0.84, 0.9 | 0.03 | 0.1 | 0.9 |
| BathTubPaint | 0.3, 0.47, 0.43 | 0.06 | 0.05 | 0.7 |
| BathSoap | 0.95, 0.42, 0.55 | 0.05 | 0.03 | 0.6 |
| BathSoapDark | 0.8, 0.27, 0.41 | 0.05 | 0.03 | 0.6 |
| BathSpongeHole | 0.42, 0.22, 0.075 | 0.05 | 0.0 | 1.0 |
| BathPlug | 0.05, 0.05, 0.06 | 0.05 | 0.0 | 0.6 |
| BathTileRose | 0.7, 0.53, 0.46 | 0.05 | 0.12 | 0.8 |
| BathTileSage | 0.46, 0.6, 0.49 | 0.05 | 0.12 | 0.8 |
| BathTilePale | 0.7, 0.74, 0.62 | 0.05 | 0.12 | 0.8 |
| BathChrome | 0.38, 0.42, 0.49 | 0.04 | 0.1 | 0.3 |
| BathWall | 0.66, 0.7, 0.6 | 0.03 | 0.22 | 1.0 |
| BathFloor | 0.52, 0.4, 0.33 | 0.07 | 0.04 | 0.9 |
| BathFloorAlt | 0.43, 0.33, 0.275 | 0.07 | 0.04 | 0.9 |
| BathFloorJoint | 0.31, 0.235, 0.195 | 0.05 | 0.03 | 1.0 |
| BathBottleSage | 0.36, 0.53, 0.33 | 0.04 | 0.08 | 0.6 |
| BathBottleRose | 0.66, 0.27, 0.25 | 0.04 | 0.08 | 0.6 |
| BathLabel | 0.84, 0.74, 0.62 | 0.03 | 0.1 | 0.9 |
| BathMat | 0.8, 0.62, 0.52 | 0.1 | 0.04 | 1.0 |
| BathTowel | 0.16, 0.36, 0.78 | 0.06 | 0.02 | 0.9 |

**Map** (`Tools/ducks_build.py`, safe to rerun):

- tub, water, three soaps, sponge, float, drain, plug and chain, foam flecks (hidden until the plug goes), taps;
- invisible walls (a ring of boxes following the tub's inside, Pawn only, 400 high), 12 spawn markers;
- bathroom walls on all four sides, far enough out (25 m or more) for the intro sweep, with a window for sky;
- warm indoor lighting: a soft overhead light and a bright window.

`Gallery/Bath` in `KitGallery` is at X 290000: every piece once, and a line of five ducks in five colours. Refresh it with `ducks_build.gallery()`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Bath_Squeak` | New | Collecting a duckling: a rubber squeak, pitch rising with your line's length |
| `S_Bath_Snip` | New | A cut: a scissor snip, a splash and a flurry of squeaks |
| `S_Bath_Bell` | New | The bell. Its three ticks before are `S_Countdown_Tick` |
| `S_Bath_Bubbles` | New | Bubbles rising where the next patch will be |
| `S_Bath_Gurgle` | New | The drain gurgling from 57 s. It warns of the plug; it must be heard |
| `S_Bath_Plug` | New | The plug popping out |
| `S_Bath_Drain` | New, 6 s loop | The whirlpool, louder as it strengthens |
| `S_Bath_Drip` | New, 20 s loop | Ambient drips and echo |
| `S_Music_Bath`, `S_Music_BathIntense` | New, 38 s loops | Music; intense from the fourth bell |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_bath_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**Richard judges the fun and the balance by playing** (25 December 2026). Scripts only check that the rules work. Don't run bot rounds, models or player-count sweeps for balance.

**What has to be true:**

1. Cutting a long line feels great, and players go for the longest one.
2. The ten seconds after the patch empties are the best part, not a lull.
3. Players agree with where their cuts landed.
4. Somebody behind at the fourth bell believes they can still win, and sometimes does.

**Questions after Richard's rounds:**

- Were you stealing or just collecting? Mostly collecting means it is Cookie Run again: lower `PatchPerPlayer`.
- Did you ever see a cut that should have counted and didn't?
- Could the leader just drive away?
- Was the last bell too big, or did it settle nothing?
- With a full lobby, did it matter where you aimed?
- Did you just save your boost for the last three seconds before a bell? If the wait drags, try bells 12 s apart.

**What to read in the fun log of those rounds:**

| Measure | Healthy | Unhealthy |
|---|---|---|
| Ducks gained by cutting, as a share of all gained | 40% or more | Under 25%: it's a collecting game |
| Cuts per player per minute | 2 to 6 | Under 1: raise `CutRange` or `CutWindow`. Over 8: lines are pointless |
| Leader at the fourth bell still wins | Under 60% of rounds | Over 75%: raise `LastBellPay` to 3 |
| Leader changes per round | 2 or more | Under 1 |

**Lazy play that must lose:** standing still (it keeps its three ducks only until somebody passes), and collecting once then parking in a corner.

**Kill criteria:** after two rounds of tuning, either Richard is mostly collecting, or players call a third or more of their cuts wrong. Then rework or drop the game.

**Script scenario:** `Tools/mp_test/ducks_round.py`, host and one client, at 0 and once at 150 ms.

1. Both balls start with three ducks on both machines.
2. Give the host's ball 8 ducks by driving it over the patch, then roll it in a straight line.
3. On the client, boost across the host's line at duck 4 as the client draws it. The host's count becomes 4 and the client's grows by the rest, on both machines.
4. Curl the host's line and boost through it once: the cut is at the nearest duck touched.
5. Refused: a cut with no boost, a cut reported from too far away, a cut at a duck that has already gone.
6. Each bell pays every ball its duck count, once, on both machines; the last pays double. The patch moves and refills.
7. After the fourth bell a client with nothing held drifts inward and round, the same way on both machines, and can drive out.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Ducks in a Row to the board with Tools/board.py (status Ready to build, priority
Medium, pitch "Snip their ducks"). In its body link docs/minigames/ducks-in-a-row.md, and note it needs the
pull as owner input (Meltdown). Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Ducks in a Row grey-box from docs/minigames/ducks-in-a-row.md, following
docs/minigames/README.md (stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("DucksInARow", "DUCKS IN A ROW", modules ["Score", "Timer"]).
- Reuse the fun log and the head-count scaling. Copy Meltdown's pull (it is local to BP_MD_PC and BP_MD_GS) and
  how Red Rag Rodeo reports a touch from the thief's machine.
- Set the camera from the Controls table first: the default hides your own line.
- Build the tub from engine cubes and kit pieces at the sizes in the Arena section (a flat floor, soap and
  sponge boxes, a ring, a drain disc), with invisible walls and 12 spawn markers, from a rerunnable
  Tools/ducks_build.py.
- Write every rule with the Tune variables as game mode defaults, plus BP_DR_GS, BP_DR_Ball (the local trail
  and an instanced mesh of small yellow cubes as ducks, replicating only DuckCount), BP_DR_Loose
  and BP_DR_PC. The cutter's machine sees a cut, the host checks and applies it.
- Turn on the shared HUD frame and fill it from FeedHud. Put the help text in Tools/help_text.py.
- Fill DA_MG_DucksInARow but leave it disabled until Richard has played it.
Check by script that each rule works on host and one client. Don't run balance rounds: Richard playtests.
Save as you go. Restart the editor before trusting a play test after editing graphs by script. Then stop and
tell me how to play it. Don't start art.
```

**Stage 2: network**

```
Network-test Ducks in a Row (docs/minigames/ducks-in-a-row.md, Networking and Fun test sections). Write
Tools/mp_test/ducks_round.py as the spec describes and run it on host and one client at 0 and 150 ms of lag.
Check every collect, cut and bell from the client side as well as the host, that a cut lands on the duck the
cutter saw, and that false cuts are refused. Count corrections in the whirlpool. Record results and lessons in
the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Finish the Ducks in a Row screen from the UI section of docs/minigames/ducks-in-a-row.md. Use the shared HUD
frame through FeedHud, with no new HUD widget. Draw T_UI_DuckGlyph with Tools/action_icons.py, and make the cut
splash, the pops and the bubble ring. Check it by screenshot on host and
client at 8 balls with long lines, and show me.
```

**Stage 4: art**

```
Make the Ducks in a Row art from the Art section of docs/minigames/ducks-in-a-row.md, following
docs/art-kit.md. Write Tools/blender/assets/bathtub.py (kit_lib helpers, TUNE values at the top, seeded,
coarse facets, UCX collision as listed; the duck about 200 triangles with a Tint slot like the hats),
build it with build_kit.py, import with a new Tools/ducks_import.py (Nanite off, materials from
manifest.json, create the listed MI_Kit_Bath instances after checking the names are free, reuse
MI_Kit_Enamel, MI_Kit_Tile, MI_Kit_Grout and MI_Kit_Sponge), and add a Gallery/Bath group to KitGallery with
a line of five ducks. Show me captures of each piece in the lit gallery, and a line of ducks in several ball
colours, before placing them. After I approve, switch Tools/ducks_build.py and the duck instances from
grey-box to the real pieces, set the lighting, and check the intro sweep is clear with captures along its
path.
```

**Stage 5: sound**

```
Make the Ducks in a Row sounds from the Sound section of docs/minigames/ducks-in-a-row.md with a new
Tools/audio/make_bath_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the squeak rising with line length, the snip on each cut, the bell and its ticks, the bubbles, the
gurgle from 57 s, the plug pop and whirlpool loop, the drips, and the intense music from the fourth bell. Tell
me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Ducks in a Row has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame`; definition registered, enabled (Richard, 25 December 2026)
- [x] Grey-box playable; lines laid locally from a replicated count
- [x] Rules work by script on host and client
- [ ] Richard has played the grey-box and wants another go
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with a client at 150 ms: cuts land where the cutter saw them, no corrections in the whirlpool
- [x] HUD frame filled; cut splash, bubble ring and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- Is stealing enough to lift it above a collecting game? Only playing will tell.
- Should a cut also slow the victim (a stagger), or is losing ducks enough?

## Playtest notes

**25 December 2026, tested by script only.** Host and one client on one computer. Nobody has played it by hand.

| Check | Result |
|---|---|
| A normal 75 s round, nothing forced | Five bells at 60, 45, 30, 15 and 1 s. 46 cuts, none refused. Both windows agreed (93 and 61). The next round started clean |
| Cut by a client across a rolling line, places forced | The client and the host agreed on the duck at 0 and 150 ms. The host saw the gap as 84 to 92; it accepts 130 |
| Curled line | One boost reached the front duck in three steps |
| Refusals, asked of the host directly | Old boost, duck already gone and too far were all refused |
| Bells, duck counts and clock forced | Four paid 1 a duck, the last paid 2 |
| Whirlpool | Dragged a still ball about 400 toward the drain; it rolled out again |
| Line at the cap, counts forced | The cutter stopped at 24, the other four went loose |
| A client leaves holding 24 ducks | All 24 went loose. This failed first: nothing was dropped. Fixed and run again |
| After the review: bell clock, client against host | 0.008 s apart at 0 ms and 0.007 s at 150 ms. At 150 ms the clock digits still change 0.16 s after the client's meter is full |
| After the review: a client's real cut 0.08 to 0.20 s before its own bell, places and counts forced | All eight paid by that bell (four at 0 ms, four at 150 ms) |
| After the review: arrow to the next patch | Pointed right at 0 and 150 ms, gone when the patch was on screen or taken, not drawn on the host for the client's ball |
| After the review: host HUD and results at 0 ms | On screen. Earlier pictures without them were the capture's fault |
| After the review: normal round and a leaver, 0 ms | 92 and 56, 37 cuts, second round clean. All 24 of the leaver's ducks went loose |
| 25 December 2026, floating balls and foam, 0 ms | On both machines: 43% under at rest, foam ring at rest, bow wave and a 120 cm wake rolling, 181 cm in a boost, fading over a second or two after a stop. A ball thrown up loses its foam and makes a splash of it on landing. The swim ring and the tub's side still stop a ball. Pictures: `Saved/playtest25b/ducks/shots/` |
| Faces, hats and extras with the lifted head | Eight looks seen close up: eyes and mouths clear of the water. A scarf and a pipe touch it |
| Rules run again with the lowered balls, 0 ms | Collecting, cuts, refusals, five bells, whirlpool and results agreed on both machines; 13 corrections, balls moved by force |
| 25 December 2026, soaps stop balls (Richard), 0 ms | Before: balls got over a soap in 79 of 96 tries, since its collision has a gentle shoulder 42 above the floor and a ball stepped up 45. With the step at 10: 0 of 160, rolling and boosting at all five obstacles from eight sides, host and client; at 75 ms each way 0 of 80 from four sides, no corrections. Floating and rules tests passed again |
| A ball standing beside a soap, rammed into it by a boost | Can still be thrown up onto the soap (4 of 6 at 0 ms, 1 of 6 at 75 ms each way): that is a launch through the air, left as it is |
| `Accessed None` | 0 in every run |
| Corrections | Normal round, 0 ms: 15 and 7 in two runs, up to 64 cm, mostly in boosts. Rules at 150 ms: 54, of which 35 were the test moving balls and one boost gave five of 21 to 30 cm. After the review: 11 in the normal round at 0 ms; 97 in the rules at 150 ms, which now move the balls by force more often, so the two can't be compared |

**Not tried:** the foam with lag or with more than two balls, more than two real players, a full round at 150 ms, how the sounds sound. Showdown and board: one short round of each passed (host and one client, no lag, ended by the test after about 10 s).

**For Richard:** does losing the ducks behind the one that was touched feel fair? Is the double last bell right? Is the teal too deep?
