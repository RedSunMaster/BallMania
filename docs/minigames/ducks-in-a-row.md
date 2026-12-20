# Ducks in a Row

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#15-ducks-in-a-row); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Grow a line of rubber ducks, and cut everyone else's in half |
| Three words | Snip their ducks |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. Duck lines laid locally on every machine from each ball's path, with only a count replicated; uses the pull as owner input for the whirlpool |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/DucksInARow` |
| Theme | A giant bathtub: soapy water, floating soap bars and a sponge, chrome taps, tiled walls, a plug on a chain |

## Rules

1. Balls start spread round the tub (12 `BP_MinigameSpawn` markers).
2. **Ducklings.** Loose ducklings bob on the water. There are always `LooseCount` of them: 1.5 per player, at least 4 and at most 14. A collected one is replaced after `LooseRespawn` (2 s), at a random spot at least 300 from every ball.
3. **Collecting.** A ball whose centre comes within `CollectRange` (70) of a loose duckling adds it to the back of its line.
4. **The line follows your exact path.** Duck `k` (0 is nearest) sits on the ball's path `LeadGap` (70) + `k` x `DuckGap` (65) behind it. A line holds at most `MaxDucks` (24); a ball at the cap can't collect.
5. **Ducks pay.** Every `PayEvery` (2 s) each ball scores `PayPerDuck` (1) per duck in its line.
6. **Cutting.** Only a boosting ball cuts:
   - For `CutWindow` (0.6 s) after a boost, if the ball's centre comes within `CutRange` (55) of a rival's duck `k`, every duck from `k` to the end swims to the back of the cutter's line (up to the cap; the rest go loose).
   - The victim keeps ducks 0 to `k`-1.
   - A line just cut can't be cut again for `CutImmune` (1 s), and a cutter can't cut the same line twice in one boost.
   - Plain bumps don't cut; they are the shared bounce at `BumpScale` 1.0.
7. **Your own tail.** If your ball's centre comes within `TailRange` (45) of your own duck 3 or later, you drop your last duck as a loose duckling where it was. At most one every `TailCooldown` (1 s). Coiling up doesn't work.
8. **The plug.** At `PlugAt` (55 s) the plug is pulled. A whirlpool pulls every ball toward the drain in the middle and round it (the shared pull as owner input), from `WhirlStart` (0.1) rising to `WhirlEnd` (0.45) at 75 s, with a swirl of `SwirlRatio` (0.6). Loose ducklings drift in too. Lines tangle, and cuts come thick and fast.
9. **The golden duck.** At `GoldAt` (60 s) one loose golden duck appears 300 from the drain. It counts as `GoldValue` (5) ducks for pay, and moves with cuts like any duck.
10. **Nobody leaves the tub.** Its sides are walled with invisible Pawn-only walls (400 high).

**Changed from the ideas doc:**

- The golden duck appears loose by the drain for anyone to grab, rather than joining "the back of one line". Giving it to a line is either a handout or random; loose, it is a race into the whirlpool.
- `CutImmune` and the one-cut-per-boost rule are new, so one boost through a tangle doesn't strip a line twice.
- Jump is off (the ideas doc didn't say). A boosting jump over a line would dodge the rule that lines are cut by rolling through them.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the tub shows the loose ducklings bobbing and the plug chain in the middle |
| 0 to 15 s | Everyone collects. Lines grow to 4 to 8 |
| 15 to 55 s | The first cuts. Long lines become targets; their owners run and curl to protect them |
| 52 s | A gurgle from the drain (the warning) |
| 55 s | Shout "PLUG PULLED!"; the music switches to its intense version; the whirlpool starts |
| 60 s | Shout "GOLDEN DUCK!" |
| 60 to 75 s | Lines dragged into the middle, mass cutting, a scramble for the golden duck |
| 75 s | Results by score |

## Tuning

All on `BP_MG_DucksInARow_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `LooseCount` (per player, min, max) | 1.5, 4, 14 | Grow lines faster | Make cutting the main way to grow |
| `LooseRespawn` | 2 s | | |
| `CollectRange` | 70 | | |
| `MaxDucks` | 24 | Bigger swings | Cap the leader |
| `LeadGap`, `DuckGap` | 70, 65 | Longer lines, easier to cut | Tighter lines |
| `PayEvery`, `PayPerDuck` | 2 s, 1 | | |
| `CutWindow`, `CutRange` | 0.6 s, 55 | More cuts (if lines feel uncuttable) | Fewer |
| `CutImmune` | 1 s | Protect a victim | Let a tangle strip a line |
| `TailRange`, `TailCooldown` | 45, 1 s | Punish tight turns more | Forgive them |
| `PlugAt`, `GoldAt` | 55, 60 s | | |
| `WhirlStart`, `WhirlEnd`, `SwirlRatio` | 0.1, 0.45, 0.6 | A harder finish | A gentler one |
| `GoldValue` | 5 | Make the end matter more | Less |

`maxRollSpeed` and `BoostPower` are on the controller (see [Controls](#controls)).

## Player counts

| Players | Loose ducklings | Notes |
|---|---|---|
| 2 | 4 | Two lines in a big tub: cuts need hunting. No AI |
| 3 to 4 | 5 to 6 | Lines cross often; the leader is hunted |
| 5 to 8 | 8 to 12 | Lines cover much of the water; every boost can cut something |
| 9 to 12 | 14 | The tub is crowded. `ViewScale` 1.2. If 12 lines of 24 can't fit, lower `MaxDucks` to 16 from `PlayersAtStart` 9 (the head-count scaling piece) |

At 12 players with full lines, 288 ducks at 65 apart is about 190 m of line in a 640 m² tub. That is a tangle on purpose, but check it in a screenshot with BIG ARENA test players.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building.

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
| `bUsePull` | on | The whirlpool (zero before 55 s) |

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
   |    ~         ~         ~     ~        [ duck float ]  ~   |
   +-----------------------------------------------------------+
                                                ~ = loose duckling
```

- **Water:** a flat floor, 3200 x 2000, rounded at the ends like a tub. Balls roll on the soapy surface (the floor is the water; nothing sinks). Invisible Pawn-only walls (400 high) along the inside of the tub.
- **Obstacles** (solid, 60 to 80 high, over the 45 step):
  - three soap bars, 250 x 150 x 60;
  - a sponge, 300 x 200 x 80;
  - a big rubber duck float, a ring 300 across and 80 high.

  Lines wrap round them, and a cutter has to read the way round.
- **Drain:** at the centre, a flat chrome ring 200 across, with the plug and its chain. Visual only; nothing falls in.
- **Spawn markers:** 12 in a ring round the drain, about 800 out, 92 above the water.
- **Duckling spots:** random, at least 300 from every ball, 200 from walls and obstacles.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_DucksInARow_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `StartMatch` override (`LooseCount` from `PlayersAtStart`); `CollectTick` and `CutTick` (0.05 s), `Cut(Cutter, Victim, Index)`, `TailTick`, `PayTick` (2 s), `SpawnLoose`, `PullPlug`, `SpawnGold`, `ResetArena`; game-state class `BP_DR_GS`, controller `BP_DR_PC`, pawn `BP_DR_Ball` |
| `BP_DR_GS` | `BP_Minigame_GS` | Replicated: `WhirlNow` (0 before the plug), `SwirlSign`. Overrides `GetPull(Ball)`: inward toward `ArenaCentre` at `WhirlNow` plus a swirl at `SwirlRatio`, zero before the plug |
| `BP_DR_Ball` | `BP_Character` | Replicated `DuckCount`, `GoldIndex` (-1 for none). Local on every machine: `Trail` (positions every 5 cm of travel, enough for the longest line), an instanced mesh with up to 24 ducks wearing the ball's colour, and a separate golden duck mesh. `DuckPos(k)` (pure, from the trail) places them each tick; the host's game mode calls the same function on its own copy to judge cuts and tails. `Multicast_Cut(Victim, Index, Count)` (unreliable) plays the swim |
| `BP_DR_Loose` | Actor, replicated | A loose duckling: `bGolden`, bobbing and drifting (with the whirlpool, from the server clock and its spawn point). Destroyed by the host when collected |
| `BP_DR_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_DR_HUD` when play starts (`AddToPlayerScreen`) |
| `WBP_DR_HUD` | UserWidget | See UI |
| `DA_MG_DucksInARow` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**How lines stay cheap:**

- Only `DuckCount` and `GoldIndex` replicate. Each machine records every ball's path as it sees it and lays the ducks along it.
- An owner's own path, and the host's copy of it, are the same path a few frames apart, so their ducks are in the same places. Another machine's view of a remote ball is smoothed, so its ducks may sit a few centimetres off.
- When a count grows past the trail's recorded length (after a respawn or a big cut), the extra ducks bunch at the end of the trail until the ball has rolled far enough.
- Ducks have no collision and are never physics. They are cosmetic; the rules use the host's `DuckPos`.
- A cut is a count change, so every machine re-lays both lines. `Multicast_Cut` only adds the show: a splash at the cut duck, and the cut ducks swimming over to the cutter's tail for 0.4 s.

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `collect`, `cut` (value = ducks taken), `tail` (a duck dropped on your own tail), `gold` (who holds the golden duck, at each change).
- **Per-player pop**, for "SNIP! +6", "CUT! -6" and "OWN TAIL!".
- **Pull as owner input** (built by Meltdown; see [meltdown.md](meltdown.md#shared-piece-pull-as-owner-input)) for the whirlpool. The boost must aim from the stick, not the pull, or a cut aimed across the whirlpool goes into the drain; Meltdown's piece covers it.
- **Head-count scaling** (`PlayersAtStart`) for the duckling count.

## Networking

- The host decides collects, cuts, tails, pay and the golden duck, from its own copy of every ball's path. Nothing is judged on a client.
- **What a player sees versus what the host cuts** (the ideas doc's risk): a line moves with its ball, about 700 a second. At 150 ms a client sees a rival's line about 100 behind where the host has it, about one and a half ducks. So a client who boosts through duck 5 on screen may be judged to have cut at duck 4 or 6, or to have missed the line's end. `CutRange` 55 (wider than a duck's half-length) covers most of it, and the show (splash and swim) always plays at the host's index, so what happens is clear even when it isn't what was aimed at.
- **If that feels unfair in stage 2,** switch the cut to an owner-judged result. The cutter's machine reports "cut line X at duck k"; the host checks the cutter was in its boost window and within 200 of its own duck k, then applies it. That is the owner-judged result piece (`ReportResult`), first planned for Roll Up, Roll Up; build it here if this game needs it first.
- **The cut is a count change,** not a launch: no movement is touched, so it can't cause corrections. The cutting boost is the shared boost.
- **The whirlpool** is the pull as owner input: `WhirlNow` replicates on the game state, and each owner adds it to its own moves.
- **Loose ducklings** are replicated actors placed from the server clock and their spawn point. They don't replicate movement.
- **Corrections test at 150 ms:** a client collecting and turning tightly for 10 s, boosting across the host's line, and rolling in the whirlpool after 55 s with nothing held and while boosting out. Count `Server: Error for` lines (the pass mark is 0). Also measure the cut index the client aimed at (its own `DuckPos` at the moment it passed) against the host's, over 20 cuts.

## UI

**Definition:**

- `DisplayName` DUCKS IN A ROW.
- `Tagline` "Snip their ducks".
- `HowToPlay` "Grow your line, cut theirs!" (27 characters).
- `ControlHints`: move, boost (shown as CUT).
- `AccentColour` duck yellow (1.0, 0.82, 0.1).
- `Icon`: a ball leading three rubber ducks, a pair of scissors across the last one.

**How-to card:** the shared card, with the boost row labelled CUT.

**HUD (`WBP_DR_HUD`, over the shared HUD):**

- **Your line chip**, beside your score: a `WBP_Badge` with a duck glyph and a `WBP_Pill` reading "x7, +7 every 2 s". It pops 6% on each change, and flashes red when your line is cut.
  - The glyph is `T_UI_DuckGlyph`, a white glyph drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Pay tick:** the chip's pill pulses gold on each 2 s pay, so the rhythm is felt.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Line colour:** each duck wears a bandana in its owner's ball colour. Every line also starts at its ball and trails behind it, so ownership is read from shape (the line's path to a ball) as well as colour.
- **Cut splash:** at the cut duck, white foam and the cut ducks swimming to their new line.
- **Numbers:** a white "+6" over the cutter and a red "-6" over the victim.
- **Golden duck:** gold, glowing slightly, with a small crown, so it reads in a tangle.
- **Your ball:** the follow camera keeps it in the middle.

**Per-player pops:**

- For the cutter: "SNIP! +6" (gold).
- For the victim: "CUT! -6" (red).
- For a tail touch: "OWN TAIL!" (orange).
- For whoever picks up the golden duck: "GOLDEN DUCK! x5" (gold).

**Shouts** (one at a time, global moments only): "PLUG PULLED!" at 55 s, "GOLDEN DUCK!" at 60 s. Cuts are per player and use pops, never `Shout`.

**Camera:** the default follow camera. Check that a line of 24 behind your ball shows in the view; if the camera hides most of it, raise the boom 10 degrees on `BP_DR_PC`.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/bathtub.py`; import with `Tools/ducks_import.py`; map with `Tools/ducks_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Bath_Tub` | Giant roll-top tub: inner water area 32 x 20 m with rounded ends, sides rising 3 m above the water, a rolled rim 1.2 m thick, four claw feet. Origin at the water's centre | `Enamel` (`MI_Kit_Enamel`), `Feet` (`MI_Kit_Brass`) | None (the invisible walls block) |
| `SM_Bath_Water` | The playing floor: 32 x 20 m with rounded ends, 0.5 m thick, a soap-scum ring and foam patches near the edges. Origin at the centre of the top | `Water` (`MI_Kit_BathWater`), `Foam` (`MI_Kit_BathFoam`) | One flat box |
| `SM_Bath_Duck` | Rubber duck, 0.5 m long, 0.45 m tall, about 200 triangles: body, head, beak, a bandana. Origin at the waterline centre, facing +X | `Duck` (`MI_Kit_BathDuck`), `Beak` (`MI_Kit_BathBeak`), `Tint` (`MI_Kit_Cream`, repainted with the owner's colour like the hats' `Tint`) | None |
| `SM_Bath_DuckCrown` | Small crown for the golden duck, 0.15 m. Origin at its base | `Gold` (`MI_Kit_Gold`) | None |
| `SM_Bath_Soap` | Rounded soap bar, 2.5 x 1.5 x 0.6 m, a few bubbles on top. Origin at the foot, centre | `Soap` (`MI_Kit_BathSoap`), `Foam` | One box |
| `SM_Bath_Sponge` | Sponge, 3 x 2 x 0.8 m, holes. Origin at the foot, centre | `Sponge` (`MI_Kit_Sponge`) | One box |
| `SM_Bath_Float` | Duck-head swim ring, 3 m across, 0.8 m tall. Origin at the foot, centre | `Duck`, `Beak` | 12 hulls round the ring (the hole is open) |
| `SM_Bath_Drain` | Chrome drain ring, 2 m across, flush with the water, a dark grate. Origin at the centre | `Chrome` (`MI_Kit_Silver`), `Grate` (`MI_Kit_Iron`) | None |
| `SM_Bath_Plug` | Rubber plug 0.9 m across with a ring on top. Origin at its base | `Plug` (`MI_Kit_BathPlug`), `Chrome` | None |
| `SM_Bath_Chain` | Ball chain, unit 1 m along Z, scaled. Origin at the bottom | `Chrome` | None |
| `SM_Bath_Whirl` | Flat spiral of foam, radius 1 to 12 m, 1 cm thick, one-sided. Origin at the centre | `Foam` | None |
| `SM_Bath_Taps` | Pair of chrome taps on a stand, 4 m tall, on the rim at one end. Origin at the foot | `Chrome`, `Handle` (`MI_Kit_China`) | None |
| `SM_Bath_Wall` | Tiled bathroom wall panel, 20 x 20 m, a towel rail. Origin at the foot, centre | `Tile` (`MI_Kit_Tile`), `Grout` (`MI_Kit_Grout`), `Towel` (`MI_Kit_BathTowel`) | None |
| `SM_Bath_Bubbles` | Foam heap, 1.5 m, lumpy. Origin at the foot | `Foam` | None |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_BathWater` | Pale soapy aqua (0.62, 0.85, 0.9) | Roughness 0.3, `Variation` 0.08 |
| `MI_Kit_BathFoam` | White (0.95, 0.97, 1.0) | Emissive 0.1 |
| `MI_Kit_BathDuck` | Rubber yellow (1.0, 0.78, 0.08) | Roughness 0.5 |
| `MI_Kit_BathBeak` | Orange (1.0, 0.4, 0.05) | |
| `MI_Kit_BathSoap` | Pastel pink (0.95, 0.6, 0.7) | |
| `MI_Kit_BathPlug` | Black rubber (0.05, 0.05, 0.06) | Roughness 0.6 |
| `MI_Kit_BathTowel` | Soft blue (0.4, 0.6, 0.9) | |

The water must stay pale and the ducks bright (safe floor against help or score). Check in the lit gallery that a bandana in each of the 12 ball colours reads against yellow.

**Map** (`Tools/ducks_build.py`, safe to rerun):

- tub, water, three soaps, sponge, float, drain, plug and chain, whirl (hidden until 55 s), taps;
- invisible walls (a ring of boxes following the tub's inside, Pawn only, 400 high), 12 spawn markers;
- bathroom walls on all four sides, far enough out (25 m or more) for the intro sweep, with a window for sky;
- warm indoor lighting: a soft overhead light and a bright window.

Add a `Gallery/Bath` group to `KitGallery`, with a line of five ducks.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Bath_Squeak` | New | Collecting a duckling: a rubber squeak, pitch rising with your line's length |
| `S_Bath_Snip` | New | A cut: a scissor snip, a splash and a flurry of squeaks |
| `S_Bath_Tail` | New | Your own tail: a sad low squeak |
| `S_Bath_Gurgle` | New | The drain gurgling from 52 s. It warns of the plug; it must be heard |
| `S_Bath_Plug` | New | The plug popping out |
| `S_Bath_Drain` | New, 6 s loop | The whirlpool, louder as it strengthens |
| `S_Bath_Gold` | New | A bright chime when the golden duck appears and when it changes line |
| `S_Bath_Drip` | New, 20 s loop | Ambient drips and echo |
| `S_Music_Bath`, `S_Music_BathIntense` | New, 38 s loops | Music; intense from 55 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_bath_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Cutting a long line feels great, and players hunt the leader's line.
2. Protecting a line (curling, running, using soap bars) is a real choice, not hopeless.
3. Players agree with where their cuts landed.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Cuts per player per minute | 1 to 4 | Under 0.5: raise `CutRange` or `CutWindow`. Over 6: lines are pointless |
| Share of cuts on the line that was longest at the time | Over 40% | Under 20%: the leader isn't being hunted |
| Longest line at 55 s, as a share of `MaxDucks` | 30 to 80% | 100%: lower `LooseCount` or `MaxDucks` |
| Tail drops per player per round | Under 3 | Over 5: `TailRange` too big |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: 0.
- WANDER: collects a few by luck and is cut by anyone trying. Must finish below them.
- Hold boost the whole round: boosts every 2.5 s at random. Must not win.
- Collect a line, then park in a corner: the line lies straight out behind and is easy to cut. Must lose to a player who keeps moving.

**Kill criteria:** after two rounds of tuning (`CutRange` 45 to 80, `LooseCount` per player 1 to 2.5), either players call a third or more of their cuts wrong (asked after each round), or the leader's line is never cut. Then rework (owner-judged cuts, or wider ducks) or drop the game.

**Script scenario:** `Tools/mp_test/ducks_round.py`, with 3 windows.

1. Give the host's ball 8 ducks by driving it over loose ducklings, then roll it in a straight line.
2. On a client, boost across the host's line at duck 4 (by the client's own `DuckPos`). Check:
   - the host's count becomes 4 to 5 and the client's grows by the rest, on every machine;
   - the splash plays at the same duck on every machine;
   - record the client's aimed index against the host's.
3. Roll the host into its own duck 5: it drops one, on every machine.
4. Wait for 55 s and let a client sit with nothing held: it drifts inward and round, the same way on both machines.
5. Repeat 2 and 4 at 150 ms of lag and count `Server: Error for` lines (the pass mark is 0). Do 20 cuts at 150 ms and report how many hit an index more than one away from the aimed one.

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
- If the pull as owner input (docs/minigames/meltdown.md, Shared piece) doesn't exist yet, build it as that
  spec says. If the fun log or head-count scaling don't exist yet, build them as the playbook describes.
- Build the tub from engine cubes and kit pieces at the sizes in the Arena section (a flat floor, soap and
  sponge boxes, a ring, a drain disc), with invisible walls and 12 spawn markers, from a rerunnable
  Tools/ducks_build.py.
- Write every rule with the Tune variables as game mode defaults, plus BP_DR_GS, BP_DR_Ball (the local trail
  and an instanced mesh of small yellow cubes as ducks, replicating only DuckCount and GoldIndex), BP_DR_Loose
  and BP_DR_PC. The host judges cuts and tails with the same DuckPos function every machine uses to draw.
- Use only the shared HUD plus a plain text duck count for now.
- Fill DA_MG_DucksInARow and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting
a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Ducks in a Row (docs/minigames/ducks-in-a-row.md, Networking and Fun test sections). Write
Tools/mp_test/ducks_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every collect, cut and tail from the client side as well as the host, count corrections in the
whirlpool, and report how far the host's cut index is from the one the client aimed at. If more than a
third of cuts at 150 ms land two or more ducks away, propose the owner-judged cut the spec describes before
building it. Record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Ducks in a Row HUD from the UI section of docs/minigames/ducks-in-a-row.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the line chip
with its pay pulse and the cut and tail pops, shown over a screenshot of the grey-box at 8 balls with long
lines, and stop for me to pick. After I pick: build WBP_DR_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine
(no new texture per colour), draw T_UI_DuckGlyph with Tools/action_icons.py, relabel the boost as CUT, use
the shared per-player pop (build it if it doesn't exist), and the cut splash and numbers over balls. Check
it by screenshot on host and client.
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
wire them: the squeak rising with line length, the snip on each cut, the tail squeak, the gurgle from 52 s,
the plug pop and whirlpool loop, the golden chime, the drips, and the intense music from 55 s. Tell me which
ones I need to listen to.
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
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; lines laid locally from a replicated count
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections in the whirlpool, cut index error measured
- [ ] HUD mock-up picked; HUD, cut splash and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is the cut index at 150 ms close enough, or does this game need the owner-judged cut?
- Should a cut also slow the victim (a stagger), or is losing ducks enough?
- Does the tail rule make tight turns feel bad? Try `TailRange` 35 if players complain.
- Should the whirlpool pull loose ducklings into the drain (lost), or only toward it?

## Playtest notes

None yet.
