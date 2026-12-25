# Minigame build playbook

How to take a game from [minigame-ideas.md](../minigame-ideas.md) to a finished, played minigame, written 20 December 2026. Each game has a spec in this folder. Check each spec for build and playtest status. Its numbers are starting points to tune by playing.

Read [minigame-framework.md](../minigame-framework.md) before starting any of them.

## The specs

| Game | Spec | Cost | Tier |
|---|---|---|---|
| Lightning Rod | [lightning-rod.md](lightning-rod.md) | S | Build first |
| High and Dry | [high-and-dry.md](high-and-dry.md) | S | Playable, scripted tests |
| Rock Paper Stampede | [rock-paper-stampede.md](rock-paper-stampede.md) | S | Playable, scripted tests. Host advantage at 150 ms |
| Mole in One | [mole-in-one.md](mole-in-one.md) | S | Playable, scripted only. Hold-to-putt from tees since 25 December 2026. Host advantage and corrections observed. Feel and split-screen checks open |
| Up and Away | [up-and-away.md](up-and-away.md) | S | Playable and enabled, tested by script only. [Fairness, networking and fun gates remain open](up-and-away.md#playtest-notes) |
| Shade Parade | [shade-parade.md](shade-parade.md) | S | Playable with common-time scoring, tested by script only. Network and fun gates open |
| Meltdown | [meltdown.md](meltdown.md) | S | Playable and enabled, tested by script only. [Movement and two chase comparisons failed](meltdown.md#playtest-notes). Hand play due. |
| Gate Crashers | [gate-crashers.md](gate-crashers.md) | M | Built. Enabled. Rules redone 25 December 2026: gates from one side with small shaped holes, a missed gate pushes you to the far end, last ball wins. Quick check by script only, long tests pending. |
| Red Rag Rodeo | [red-rag-rodeo.md](red-rag-rodeo.md) | M | Built. Enabled 24 December 2026. Tested by script only. 24 December 2026, quick check by script only: boost steals count for longer and the bull aims ahead of the holder. Not shown to be harder to dodge in whole rounds. Check crowded contacts under lag and late comebacks. |
| Hey Presto | [hey-presto.md](hey-presto.md) | S | Rebuilt 24 December 2026 as musical chairs with spotlights. Enabled. Quick check by script only, long tests pending. Own-ball jumps in fights at 150 ms. No jump button since 25 December 2026. |
| Polar Shuffle | [polar-shuffle.md](polar-shuffle.md) | M | Built, reviewed and fixed 23 December 2026, with stones. Enabled 24 December 2026, tested by script only. The run-up speed bar, which showed where you would land, was removed the same day. Corrections after long frames remain. |
| Button It | [button-it.md](button-it.md) | M | Built, reviewed 23 December 2026, enabled 24 December 2026, tested by script only. Rams now count at the touch. A point a second for having the yarn added 24 December 2026, quick check by script only, long tests pending. Check pace, lead changes and crowded jumps under lag. |
| Shunt! | [shunt.md](shunt.md) | M | Built 25 December 2026, tested by script only (host and one client, 0 and 150 ms). Enabled by Richard the same day, not hand-played yet. Not tried: more than two real players, showdowns, the board |
| Scrap Heap | [scrap-heap.md](scrap-heap.md) | M | Strong. Not built. [Points rules](scrap-heap.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Ducks in a Row | [ducks-in-a-row.md](ducks-in-a-row.md) | M | Built 25 December 2026, tested by script only (host and one client, 0 and 150 ms). Enabled by Richard the same day and hand-played once; the floating balls and foam that followed are not hand-played yet. One short showdown and board round passed. Not tried: more than two real players |
| Light Sleeper | [light-sleeper.md](light-sleeper.md) | M | Strong. Not built. Rules revised 25 December 2026 against the built games. Closest to Cookie Run, so play the grey-box before any art |
| Crate Expectations | [crate-expectations.md](crate-expectations.md) | M | Built, reviewed and fixed 25 December 2026, tested by script only (host and one client, 0 and 150 ms). Enabled by Richard the same day and hand-played once; the calmer end without double points that followed is not hand-played yet. Not tried: more than two real players (the large dock only with two balls). One short showdown and board round passed |
| Demolition Day | [demolition-day.md](demolition-day.md) | M | Strong. Not built. [Points rules](demolition-day.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Wet Paint | [wet-paint.md](wet-paint.md) | M | Strong. Not built. [Points rules](wet-paint.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Buzzer Round | [buzzer-round.md](buzzer-round.md) | M | Strong. Not built. [Points rules](buzzer-round.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Roll Up, Roll Up | [roll-up-roll-up.md](roll-up-roll-up.md) | M | Strong. Not built. [Points rules](roll-up-roll-up.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Order Up | [order-up.md](order-up.md) | M | Stretch. Not built. [Points rules](order-up.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Bale Out | [bale-out.md](bale-out.md) | M | Stretch. Not built. [Points rules](bale-out.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Ball in Play | [ball-in-play.md](ball-in-play.md) | L | Stretch. Not built. [Points rules](ball-in-play.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Glow Net | [glow-net.md](glow-net.md) | M | Stretch. Not built. [Points rules](glow-net.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Leaf It Late | [leaf-it-late.md](leaf-it-late.md) | M | Stretch. Not built. [Points rules](leaf-it-late.md#scoring-25-december-2026) changed 25 December 2026, on paper only |
| Drum Roll | [drum-roll.md](drum-roll.md) | M | Stretch. Not built. [Points rules](drum-roll.md#scoring-25-december-2026) changed 25 December 2026, on paper only |

### Points rules: what to avoid

Learned from Richard's playtests and used to revise the unbuilt specs on 25 December 2026:

- Don't pay for sitting somewhere (Lightning Rod, first version). Pay for doing something others can stop.
- Don't make it a pure race to be first (Mole in One, first version). Give rivals a moment to fight for it.
- A leader mustn't be able to get ahead and dodge (Button It). Taking something off a rival has to be easy.
- One target for four or more balls leaves people idle. Offer at least two.
- Don't put most of the points in the last 15 seconds, and don't stack several changes there. Double the last one only.
- In team games the team result decides places, or somebody can win the match and come second.

## The stages

Every game goes through the same seven stages, numbered 0 to 6. Each spec has a ready-to-paste prompt for each stage. Start each stage in a fresh Claude Code session, with the editor open and not playing.

| Stage | What it produces | Gate before the next stage |
|---|---|---|
| 0. Ticket | A Minigame card on the board (`Tools/board.py`) with the spec linked | None |
| 1. Grey-box | The rules, running on cubes and kit pieces, with the shared HUD and the game's modules (Score, or placements written by the game mode) | **The fun gate** (below). Stop here if it fails |
| 2. Network | Works from a client, at 150 ms of lag, with 2 to 4 windows and a `Tools/mp_test` scenario | No movement corrections from the game's own systems, and the same scores seen on every machine |
| 3. UI | The game's HUD and callouts, built from the HTML mock-up Richard picked | Readable in a screenshot at 12 balls, and by a first-time player in ten seconds |
| 4. Art | Blender scripts, imported meshes, a map build script and a gallery group | Each piece reviewed in the lit viewport and in the gallery |
| 5. Sound | Synthesised or reused sounds and music, wired in | Heard by Richard; a script can't judge it |
| 6. Playtest | Played by hand with real players; lessons added to the docs | Richard says it's fun |

**Grey-box before art, always.** Most of these ideas will change when played. Art made before the fun gate is usually thrown away.

## The fun gate (stage 1)

Run after the grey-box works. A game passes only if all of these hold.

1. **Lazy tests** (dev menu, TEST PLAYERS):
   - STAND STILL: a ball that does nothing finishes last, or tied for last on zero.
   - WANDER: a wandering ball finishes below anyone actually trying.
   - Hold one button the whole round (boost or jump): it must not win. Check each separately.
   - Hide in a corner or on the safest spot: it must not win.
2. **Pace and readability, measured from the fun log** (below):
   - Everyone scores, or is in contention, at least once every 15 s. In a game that pays at set moments (waves, gates, balloons), everyone must have a real chance at every one.
   - The leader changes at least twice in a typical round with 3 or more players.
   - The result isn't settled before the last 15 s. Check whether the player first at 75% of the clock still won.
   - No ball is out of control, flattened or waiting for more than 3 s at a time.
3. **By hand:** Richard plays three rounds against test players and answers:
   - Did I always know what to do?
   - Did I want another go?
   - Did losing feel funny or fair, rather than random?

   Any "no" means tune or rework before stage 2.

Each spec lists its own hypotheses, metrics and kill criteria on top of these. A failed kill criterion means rework the rules or drop the game. Don't push it through to art.

### The fun log

Built on `BP_Minigame_GM`. Call `FunLog` for each event. Check `bFunLog` and the active PIE log before drawing conclusions.

- Each game mode prints one line per meaningful event to the output log:

  ```
  FUN|<seconds since start>|<event>|<player index>|<value>
  ```

  Events: `score` (points added), `lead` (new leader), `hit` (bump, with speed), `out` (setback start), `back` (setback end), `idle` (no input for 3 s) and the game's own events.
- `Tools/fun_report.py` reads `Saved/Logs/BallMania.log` and prints, per round:
  - final score spread and whether the leader at 75% won
  - leader changes
  - longest gap without scoring, per player
  - longest setback
  - hits per minute
  - each game event per minute
- `bFunLog` gates the print. The game supplies its event names and values. Document any slot IDs that take the place of player IDs.

## UI rules for every game

From [UI style](../unreal/conventions-and-resources.md#ui-style). Every spec's UI section follows these.

- **Definition text:**
  - `DisplayName` in capitals.
  - `HowToPlay` is up to three plain rule lines and `WinRule` the badge ([format](../minigame-framework.md#help-text), 22 December 2026). The unbuilt specs here still quote the old one-line `HowToPlay` and `ControlHints`: rewrite them when a game is built.
  - `Tagline` is the short pitch, shown on the countdown and host menu only.
  - `Controls` renames or hides actions; leave it empty for the usual ones.
- **How-to card:** the shared `HowCard` in `WBP_ScoreHUD`. Jump and boost rows show only when the game has them. Per-player text goes in `HowCardTitle` / `HowCardText` on the controller, with `bHowCardShow` to show it during play.
- **Keys** are icons, never text. Use `WBP_PromptLine` with `{boost}`, `{jump}` and so on.
- **Strips and chips** are `WBP_Pill`; badges are `WBP_Badge`; buttons are `WBP_Button`. Never a new texture per colour or size.
- **Callouts:** `Shout` on the game mode has one replicated slot, so two shouts in one frame show only the second. For per-player events (catches, steals, strikes), use the per-player pop below, not `Shout`.
- **Per-player pop:** built for Lightning Rod and reused by Stampede.
  - `BP_Minigame_PC.Pop` is a local event. Trigger feedback on the owning screen from replicated state. `WBP_Pop` rises for 1.2 s. Mole in One offsets the root of each widget to stack up to three.
  - A number over a ball (`+4`) is a world-space text widget spawned locally from a multicast or a replicated counter, white with a dark purple outline.
- **Your ball:** at 12 players the player must never lose their own ball. Any game with a fixed or far camera adds a ring or arrow under the local ball.
- **Colour and shape:** every role or team marker differs in shape as well as colour (ring vs. triangle, solid vs. dashed) for colour-blind players.
- **Show a draft first:** each spec's UI prompt asks for an HTML mock-up with the real font (`Imports/UI/LilitaOne-Regular.ttf`) and icon PNGs (`Imports/UI/Prompts`), with two or three options. Richard picks before any widget is built.

## Art rules for every game

From [art-kit.md](../art-kit.md) and [level-design.md](../level-design.md).

- **Scripts:**
  - One script per set: `Tools/blender/assets/<game>.py`.
  - Helpers from `kit_lib.py`; every tunable number at the top marked `TUNE`.
  - Built with `blender.exe --background --python Tools/blender/build_kit.py -- <game>`.
- **Import:**
  - Into `/Game/BallMania/Art/Stylised/Kit`, then set materials from `manifest.json` and turn Nanite off.
  - Use a `Tools/<game>_import.py` like `graveyard_import.py`.
- **Materials:**
  - Only instances of `M_Kit_Master` (`MI_Kit_<Name>`).
  - Check the name isn't taken first, and reuse an existing instance where one fits.
- **Map:** a `Tools/<game>_build.py` like `zombietag_build.py`. It deletes what it made, then places everything, so it can be rerun.
- **Colour language** (one meaning per look in every map):
  - Safe floor: pale and matte.
  - Will move or break: warm edge.
  - Hazard: strong contrast, always moving before it can reach you.
  - Help or score: bright and glowing.
  - Out: water, lava or open air, never hidden.
- **Gallery:** add a group to `KitGallery` further along X, with a folder and a label.
- **Animated props** (dragon, bull, mole, crane) are rigid parts, one mesh each, moved by a Blueprint timeline from a replicated stage number. The pipeline has no rigging.
- **Gotchas:** FBX flips Y. Lone flat faces need `Mesh.one_sided`. Use simple collision boxes (`UCX_`) on walking surfaces.

## Sound rules for every game

- **Reuse what is in `Content/BallMania/Audio`** before making anything:
  - `S_Hit_Soft`, `S_Hit_Hard` for bumps.
  - `S_Boost`, `S_Jump`, `S_Splash`, `S_Milk_Splash`.
  - `S_Countdown_Tick`, `S_Countdown_Go` for countdowns.
  - `S_Win` for the winner.
  - `S_Music_Main`, `S_Music_Intense` for music.
- **New sounds** are synthesised by a numpy script like `Tools/audio/make_zombie_audio.py`. It writes WAVs to `Imports/Audio/Final`, which are imported to `/Game/BallMania/Audio` (music looping, in `SCL_Music`; effects in `SCL_Effects`).
- **Music** loops without a click, and each game gets an intense version for its last 15 to 20 s.
- **Sounds carry warnings** (a crackle before a strike, a horn before a wave). Each spec names the sounds that do, and those must be heard by Richard before the game is called done.

## Networking rules for every game

From [networking.md](../unreal/networking.md) and the design rules in the ideas doc.

- **The host decides:**
  - Every score, catch and touch, by distance on a timer, never by hit events.
  - Read speed from before contact.
- **Never move collision under or against predicted balls.** Movers are overlap-only planes that launch balls from the host. Currents, wind and tilt are a pull added as owner input.
- **Precise timing, height or stillness** is judged on the owning machine and reported to the host (the bowling-lane trust pattern), or given a generous dead zone.
- **Per-ball state** (role, carried count, flattened) is a replicated variable applied in every machine's tick. Call `ForceNetUpdate` after changing it.
- **Scenery that changes between rounds** is replicated actors with an expose-on-spawn variable, or placed actors switched by replicated state.
- **Test every ability from a client, while turning, reversing and with nothing held** (see the framework's testing notes).

## Shared pieces

Several games need the same pieces. Build each one the first time a game needs it, in the shared bases, then reuse it. Each spec says which it needs.

| Piece | First needed by | Specified in | Where it goes |
|---|---|---|---|
| Fun log and `Tools/fun_report.py` | Lightning Rod | [lightning-rod.md](lightning-rod.md) | `BP_Minigame_GM` (`FunLog(Event, Player, Value)`) |
| Per-player pop | Lightning Rod | [lightning-rod.md](lightning-rod.md) | `BP_Minigame_PC` and a `UI/WBP_Pop` |
| Zone pay helper. `PayForZ` handles height. Shade Parade added `RankDistances` and `RewindSeconds`. The game supplies eligible distances at each payment. | Lightning Rod | [lightning-rod.md](lightning-rod.md), [shade-parade.md](shade-parade.md) | A module, `BP_MGModule_ZonePay` |
| Head-count scaling (`PlayersAtStart`, set in `StartMatch`) and the `MinPlayers` filter fixed for free play and a match's first game | Lightning Rod (bolts per player) | [high-and-dry.md](high-and-dry.md) | `BP_Minigame_GM`, `BP_MatchRules` |
| Telegraph kit (ground shadow with a shrinking ring, horn, countdown) | High and Dry | [high-and-dry.md](high-and-dry.md) | Never built as a shared piece. Only the `SM_Telegraph_*` meshes exist; each game drives its own |
| Pull as owner input. The owner records stick input before adding `GetPull` and uses it for boost aim. Shared steering is unchanged. | Meltdown | [meltdown.md](meltdown.md) | Local to `BP_MD_PC` and `BP_MD_GS` |
| `BrakingFriction` movement property, so a coast or slide doesn't stop within a metre | Mole in One | [mole-in-one.md](mole-in-one.md) | Built on `BP_PlayerController_Base`, default -1 leaves braking unchanged |
| Per-ball speed scale and boost mode (`SetSpeedScale`, `SetBoostMode`: normal, refused, replaced by a game action), lifted from Zombie Tag's ball | Red Rag Rodeo | [red-rag-rodeo.md](red-rag-rodeo.md) | Built in `BP_Character` and `BP_PlayerController_Base`. Opt in with `bUseBallSpeed`. |
| Steal helper (a swept distance check inside the boost window, not a hit event; launch the thief clear, immunity, callout) | Red Rag Rodeo | [red-rag-rodeo.md](red-rag-rodeo.md) | Built in `BP_MGModule_Steal`. The game mode supplies the targets and pays the winner. |
| Built, flattened state with immunity (`Flatten(Seconds, ImmuneAfter)`) | Button It | [button-it.md](button-it.md) | `BP_Character` |
| Built, host-driven puck (swept contacts for Button It, position plus velocity, extrapolated on clients; a one-axis mode for Shunt!) | Button It | [button-it.md](button-it.md) | `Minigames/Core/BP_Puck` |
| Built, team support for two sides: the split, a ring for each team that differs in shape, team scores, winners above losers, fillers. Not built: pairs, more than two teams, a playlist rule against back-to-back team games | Shunt! | [shunt.md](shunt.md#shared-team-support) | New classes a game picks: `BP_MGModule_Teams` (in Score's place), `BP_Team_GS`, `BP_TeamRing`, all in `Minigames/Core` |
| Owner-judged result (`ReportResult` from the client, `JudgeResult` sanity check on the host) | Roll Up, Roll Up | [roll-up-roll-up.md](roll-up-roll-up.md) | `BP_Minigame_PC`, `BP_Minigame_GM` |
| Owner-applied move (`ReportSnap`, `ClientMoveTo`): the host tells the owner where its ball now is, the owner moves it, with `TrustUntil` | Hey Presto (removed 24 December 2026; the old graphs are in `Saved/playtest24/hey-presto/backup`) | [hey-presto.md](hey-presto.md) | `BP_Minigame_PC`. Overlaps the owner-judged result: build them together if both are near |

Build order matters where specs depend on each other:

- Lightning Rod's stage 1 builds the fun log, the per-player pop, the zone pay helper's Height mode and `PlayersAtStart`.
- Bale Out and Glow Net come after Shunt!.
- Order Up comes after Red Rag Rodeo.
- Demolition Day and Scrap Heap can use the flattened state from Button It.

### Rules that apply to several specs

- **Clock-driven events read time left, not time since the start,** so the dev menu's CLOCK TO 10 SECONDS still reaches every ending.
- **The finale freezes balls.** A game whose ending is itself play (Buzzer Round) skips the finale camera or freezes only after the last moment.
- **A fixed or indoor camera** needs its own `ChooseView` and its own intro camera; the shared sweep needs open sky above the arena.
- **Intense music** for the last 15 to 20 s, unless the game is a song (Drum Roll) or under 45 s (Up and Away, Leaf It Late).

### Still to settle when first built

- **How-to card for a replaced action:** the card shows a jump row only when `bCanJump` is on. Roll Up, Roll Up and Order Up replace an action rather than remove it. Pick one fix (a `bHowJumpRow` flag, or a custom row) when the first of them is built.
- **Dev menu GAME SPEED** doesn't change music, so Drum Roll can't be tested at double speed.

When a shared piece is built, update [minigame-framework.md](../minigame-framework.md) and mark it built here.

## After each game

- Add what was learned to the docs, not only what was built:
  - a section in [implementation.md](../implementation.md);
  - lessons in [minigame-framework.md](../minigame-framework.md);
  - pieces in [art-kit.md](../art-kit.md).
- Update the game's spec with what changed and why, and tick its checklist.

## Hand-playtest pass, 21 December 2026

Richard hand-played a two-player lobby and decided the changes below. Each was built and **tested by script only** (PIE, host plus client); none has been played by hand since. Details and numbers are in each game's playtest notes.

- **Pins vs Balls:** disabled (`DA_MG_PinsVsBalls.Enabled` off, like `DA_MG_Race`) until its rules are reworked. Blueprints and map kept; the "One roll each" proposal is in `Saved/plans/minigame_fixes.md` §1.
- **Up and Away:** 3+ only, no two-player version. The player-count filter now covers the lobby's chosen game and the playlist's fallback, so a two-player lobby never draws it ([notes](up-and-away.md#playtest-notes)). Lesson: a default pick (`Chosen = All[0]`) is a draw too.
- **Zombie Tag:** ends at one survivor, a horde of extra AI zombies every 30 s so it always ends, an overhead camera with screen-relative controls that follows the action (whole plot at its widest), and ground rings for survivors, zombies and your own ball. Balls went from about 16 to 19 px tall at 1080p to 20 to 26 px with everyone spread out and 55 to 64 px together ([notes](zombie-tag.md#playtest-notes)). Lesson: a square arena on a wide screen is limited by its depth, so a whole-map shot can't make balls big; let the camera close in.
- **Cookie Crumble:** the lag on mass breaks came from the crumb effect (2 to 3 unpooled CPU bursts of 50 particles with ray-traced collision, several per piece). One pooled two-colour burst of 16, no collision, an effect type capping live bursts at 12: frame p95 under a 20-piece break 89 → 45 ms, the same as an idle round ([notes](../implementation.md#cookie-crumble)). Lesson: measure first; the cheapest fix (the effect) took the whole cost, so the riskier material, physics and replication changes weren't made.
- **Meltdown:** stronger, wider-reaching pull (`PullExp` 1.5, lip 0.60), a narrower brink that pays 5 (420 cm), nothing on the rim, no late widening, flecks instead of the spinning spiral ([notes](meltdown.md#hand-playtest-fixes-21-december-2026-third-pass)). Movement corrections fell about tenfold in the mirror pairs, but scores swing far harder (248–100, 165–268). Lesson: a narrow, rich ring turns small position errors into big score gaps, so check score spread as well as corrections after narrowing a paying zone.
- **Mole in One:** at least two cups, cups ripen from 3 to 8 while untouched, the leader wears a hard hat that a putting ball can bump to steal 3, long shots pay +2, and sinks get a burst, chime, camera kick and a mole hop ([notes](mole-in-one.md#21-december-2026--hand-playtest-fixes)). Lesson: a choice between two cups only exists if the far one is worth the trip; ripening makes waiting a strategy.
- **Rock Paper Stampede:** passing through other balls stays (it is what makes catches fair). A ball you can't affect now fades to half on your screen with a soft whoosh, and shielded balls sit at 0.7, all local ([notes](rock-paper-stampede.md#21-december-2026--pass-through-cue-after-hand-play-scripted-pie-only)). Lesson: when a rule looks like a bug, show it rather than change it.
- **Shade Parade:** a ball thrown by a dust devil earns nothing for 2.5 s ("DIZZY! NO POINTS"), devils are bigger (230 cm) and faster (300 cm/s), hunt the crowned leader and throw about 6.7 m out of the shade; the spinning star is now a crown sitting on the ball plus a gold floor ring ([notes](shade-parade.md#21-december-2026--hand-playtest-fixes-dizzy-crown-harder-devils-tested-by-script-only)). Devil-throw held checks at 150 ms 11 (was 14), corrections after the throw 0 (was 2). Lessons: a launch that doesn't cost score has no felt effect; a floating, spinning marker reads as a pickup.
