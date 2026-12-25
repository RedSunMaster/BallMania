# Mole in One

**Changed 25 December 2026 at Richard's request: balls no longer roll by themselves. Everyone starts on a tee, holds boost to power up a putt and lets go to swing.** Tested by script only. Read [Putting](#putting-25-december-2026) first. Notes from before that date about crawling, braking and fixed-power putts describe the old game.

**Playable and enabled, 20 December 2026. Revised 21 December.** Tested by script only. The host still won more fixed-path races at all three lag settings after the timing change. The remote won every moving-cup chase at 50 and 150 ms one way. Fairness and the zero-correction gate remain open. The build uses the proposed handling values. Richard still needs to play the [feel test](#feel-test-first-stage-1-before-the-rules) and listen to the sounds. See [playtest notes](#playtest-notes) before tuning. From [minigame-ideas.md](../minigame-ideas.md#4-mole-in-one) and the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Putt yourself into the molehill before the others, then the mole digs somewhere new |
| Three words | Sink the molehill |
| Format | Free-for-all, score by order into each cup, nobody goes out |
| Length | 70 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | S. The only game in the first five that changes how the ball handles; adds one movement property (`BrakingFriction`). The mole is rigid parts on a timeline |
| Modules | Score (`Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/MoleInOne` |
| Theme | Back garden: a mown lawn inside a hedge, raised beds, a gnome, a pond, a shed, and a mole in a tiny hard hat |

**The putt is the whole game, and its feel can't be judged by script.**

## Rules

1. Every ball starts on its own tee: a mat and a peg, 12 of them spread round the lawn (`BP_MinigameSpawn` markers).
2. **The ball only moves by putting.** The stick and WASD do nothing. Hold boost to power up, for up to 1.4 s, and let go to swing. The ball goes where the camera looks, which an arrow on the grass shows. A tap goes about 1.8 m and full power about 28.7 m, in even steps with the hold. You can putt again once the ball has nearly stopped (under 250 cm/s) and 0.6 s have passed. A hard knock while you power up puts the club away.
3. **Moles.** `MoleCount` moles are surfaced at a time: ceil(players / `PlayersPerMole`), with `PlayersPerMole` 4, **at least 2** (since 21 December 2026) and at most 3. Each sits on a molehill, its cup.
4. **Sinking.** A ball sinks into a cup when, on a host check every 0.05 s, its centre is within `CupRadius` (60) of the cup's centre and its flat speed is under `SinkSpeed` (500; 420 until 25 December 2026, when braking went).
   - Leaving the rim too fast without sinking earns “TOO FAST!”. Slowing below the limit before leaving can still score. A ball 48 cm or more above the cup cannot sink.
   - A ball can sink into each opening of a cup only once.
5. **Ripe cups, order pays.** A cup opens worth `CupBase` (3) to the first sinker and gains 1 every `RipenEvery` (3 s) while nobody has sunk in it, up to `CupCap` (8). The mole's sign shows the value and pops (with a soft pop sound) each time it rises. The places below first get `RipeShare` (1, 0.8, 0.6, 0.4, 0.2) of it, rounded, at least 1: a 7 cup pays 7, 6, 4, 3, 1. After the first sink the cup stays open `CupOpenSeconds` (4) for the rest. `CupPay` is no longer used.
   - **Long shot:** a sink whose last putt started `LongShotDist` (1200) or more from the cup, within 4 s, pays `LongShotBonus` (+2) and the pop says "LONG SHOT!".
   - **The hard hat:** the unique score leader's ball wears the mole's hard hat (none on a tie). A ball that bumps the hat-wearer during its own putt (the shared `BoostHitUntil` window, now 0.45 s plus 1.5 s at full power) steals `HatSteal` (3) points, is thrown clear (`StealOut` 600 out, `StealUp` 300 up) and both balls are safe from steals for `StealGuard` (2 s). Everyone sees "<COLOUR> TAKES THE HAT!" when the hat changes heads. Since the sink-payoff pass on 21 December 2026, every machine also sees a red "-3" over the victim, whose hard hat flies off, and a "+3 STEAL!" in the thief's colour that travels from the victim to the thief (`BP_MO_Ball.StealFX`).
   - The server compares all balls and the cup at a common time. It interpolates rim entry and the speed and height thresholds. The earliest eligible crossing starts a 16.67 ms tie window. The server waits for the full window, then shuffles just that group before paying it. Entrants after the window compete for the next place. The fun log records `draw` with opening ID and group size.
6. **Spat out.** A sunk ball waits in the hole, frozen, for `SpitDelay` (1.5 s). Then the mole spits it out: launched `SpitOut` (700) in a random direction away from the cup and `SpitUp` (500) up.
7. **The mole moves on** when the cup's window ends, when five balls have sunk, or when nobody has sunk for `CupMaxWait` (15 s):
   - it dives, and a ridge of turf travels at `RidgeSpeed` (450) toward the next spot, showing everyone where it is heading;
   - the next spot is a random `BP_MO_CupSpot` between `HopMin` (1200) and `HopMax` (2400) away, and at least `MoleGap` (800) from other moles' spots;
   - it surfaces (0.8 s) and the cup opens.
8. **Bumps.** The shared bounce, `BumpScale` 1.0. A ball arriving on a putt clears waiting balls off the rim.
9. **The golden mole.** At `GoldAt` (50 s) every mole dives. One golden mole surfaces (two from 9 players) and wanders at `GoldSpeed` (150) between nearby spots while open. It follows the same order rule at double pay, `GoldPay` (10, 8, 6, 4, 2). After each window it does a short hop (800 to 1500) under a golden ridge and reopens.
10. **The pond** triggers the shared fall respawn over the centre. There is no timed three-second penalty.

**Changed from the ideas doc:**

- The first sinker gets 5 (the ideas doc only named 4, 3, 2, 1 for those who follow).
- Sunk balls are spat out after 1.5 s, not held for the whole window, so nobody waits more than 3 s (the fun gate's rule).
- A cup nobody sinks for 15 s moves anyway (`CupMaxWait`): no stale cup to camp beside.
- Putts have variable power instead of a fixed length with a brake (25 December 2026).
- This is the game's one "the end pays double" (design rule 4 allows it in a quarter of games). Lightning Rod and Meltdown don't use it.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the lawn and the moles popping up with their pay signs; the first putt sound is heard during the countdown |
| 0 to 8 s | Everyone putts toward the nearest mole. The first "TOO FAST!" teaches using less power |
| 8 to 50 s | About four cups per mole. Races to each new ridge, putt fights on the rims |
| 50 s | Shout "GOLDEN MOLE!"; the music switches to its intense version |
| 50 to 70 s | Chasing a wandering golden cup worth double |
| 70 s | Results by score |

No finale camera: the score builds over many cups.

## Tuning

All on `BP_MG_MoleInOne_GM`, category `Tune`, except movement (on `BP_MO_PC`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `CupRadius` | 60 | Forgive near misses | Demand precision |
| `SinkSpeed` | 500 | Make sinking easier (if putts never go in) | Demand a better judged putt |
| `CupBase`, `RipenEvery`, `CupCap` | 3, 3 s, 8 | Reward waiting for a ripe cup | Make the near cup the obvious choice |
| `RipeShare` | 1, 0.8, 0.6, 0.4, 0.2 | | Flatten the reward for being first |
| `GoldPay` | 10,8,6,4,2 | | |
| `HatSteal`, `StealGuard` | 3, 2 s | Make the leader a bigger target | Protect the leader |
| `StealOut`, `StealUp` | 600, 300 | | |
| `LongShotDist`, `LongShotBonus` | 1200, 2 | | Reward risky putts more |
| `CupOpenSeconds` | 4 | Let more balls in after the first | Make it a pure race |
| `CupMaxWait` | 15 | | Move stale cups sooner |
| `SpitDelay`, `SpitOut`, `SpitUp` | 1.5 s, 700, 500 | | |
| `RidgeSpeed` | 450 | Less time to get there first | More time to read the ridge |
| `HopMin`, `HopMax`, `MoleGap` | 1200, 2400, 800 | Longer putts between cups | Shorter putts |
| `PlayersPerMole` | 4 | Fewer moles, more crowded rims | More moles |
| `GoldAt`, `GoldSpeed` | 50 s, 150 | `GoldSpeed`: harder to sink | |
| `ChargeSeconds` (ball) | 1.4 | Finer control of power | Quicker putts |
| `SwingSeconds` (ball) | 0.1 | A heavier swing, but a later ball | A snappier putt |
| `MinPutt` (controller) | 220 | A tap goes further | Finer taps |
| `SettleSpeed` (controller) | 250 | Putt again sooner, while still rolling | Wait for the ball to stop |
| `KnockSpeed` (controller) | 420 | Harder to knock a player out of a putt | Easier |
| `BoostFixedSpeed` (controller) | 1400 | Longer full-power putts | Shorter |
| `Braking` (controller) | 350 | Shorter coasts | Longer coasts |
| `BoostCooldown` (controller) | 0.6 | Fewer putts | Chain putts |

## Player counts

| Players | Moles | Golden moles | Notes |
|---|---|---|---|
| 2 | 2 | 1 | Two cups from 21 December 2026: take the near cup now or the far one once it ripens. No AI |
| 3 to 4 | 2 | 1 | Two ridges split the field; rim fights and hat steals |
| 5 to 8 | 2 | 1 | Two cups split the field; choosing which to chase matters |
| 9 to 12 | 3 | 2 | Three cups; each pays down to fifth, so most balls score each cycle |

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Four players tied for third in the six-player regression.

## Controls

`BP_MO_PC` (child of `BP_Minigame_PC`), class defaults. The putt itself is described under [Putting](#putting-25-december-2026). The other movement defaults:

| Property | Value | Why |
|---|---|---|
| `bCustomMove` | on | The shared stick movement is switched off, and nothing replaces it |
| `Braking` | 350 | Sets the coast: 1400² / (2 x 350) = 2800 at full power |
| `BrakingFriction` | 0 | Separate braking friction. The live ball has `BrakingFrictionFactor` 1.0. Without the override it uses ground friction. |
| `GroundFriction` | 2 | |
| `bCanJump` | off | A jump would hop the rim at any speed |
| `bCanBoost` | on, "PUTT" | |
| `BoostFixedSpeed` | 1400 | The full-power putt |
| `BoostCarry` | 0 | A lunge that coasts, not a raised top speed |
| `BoostLift` | 0 | |
| `bBoostSteer` | off | The putt goes where the camera looks |
| `BoostCooldown` | 0.6 | The ball must also have nearly stopped |
| `bCanDraft`, `bSlopeSpeed` | off | |

**Shared property `BrakingFriction`** on `BP_PlayerController_Base` (Movement) defaults to -1, leaving existing movement alone. At 0 or above it turns on `bUseSeparateBrakingFriction` and sets `BrakingFriction` on the ball's movement component alongside `Braking`. See [controller defaults](../minigame-framework.md#what-the-bases-provide).

**The brake is unused** since 25 December 2026, because holding a key does nothing. `BrakeMove` and `BrakeGrip` are still on `BP_MO_Ball`.

## Putting (25 December 2026)

Tested by script only. Wired by `Tools/mole_in_one_putt.py`; the club, peg and mat come from `Tools/blender/assets/garden_putt.py`.

1. **Hold.** `BP_MO_PC.TryBoost` marks the button as held. Power starts to build as soon as `CanPutt` agrees, so a hold from before GO, or while the ball is still rolling, starts by itself.
2. **The putter** (`SM_Garden_Putter`) appears beside the ball on every machine and pulls back as the power builds. The owner poses it from their own clock and other machines from replicated `bCharging` and `ChargeAt`.
3. **Let go.** The aim and power are fixed at that moment. The putter slams down for `SwingSeconds` (0.1 s), and then `parent.TryBoost` fires the shared boost, so the host checks a putt just like any other boost. Speed is the square root of a blend between `MinPutt`² and 1400², which makes the distance grow evenly with the hold.
4. **The tee.** `TeeUp` runs when the host places a ball for the round. The ball is only drawn 20 cm up (`TeeLift`), so nothing about its physics changes. The peg flips away on the first putt.
5. **Effects** grow with the power. Below 0.4 there are no wind streaks or whoosh.

**Test players** aim at a mole and pick a power (`DevPlan`). Test: `Tools/mp_test/mio_putt.py --part look|putt|rules|round --lag 150 --who host|client`. The older `mio_brake.py`, `mio_sink.py`, `mio_sink_round.py`, `mio_fixes.py` and `mole_in_one.py` rely on crawling or braking and need rework before they mean anything here.

## Arena

Units are cm, relative to the lawn (`FloorZ`; lawn at z 2000 like the template). `ArenaCentre` is the middle of the lawn. `ViewScale` 1.1.

```
              plan, lawn 3600 x 2800 inside the hedge (not to scale)
   +------------------------------------------------+
   | pond  .        [ planter ]           shed out  |
   | (out) .   o              o          (outside)  |
   |........     ( mound )         birdbath         |
   |   o       gnome          o                o    |
   |       [ planter ]             ( mound )        |
   |   o          o      barrow         o           |
   |        o           [ planter ]           o     |
   |  can         o                [ planter ]   o  |
   +------------------------------------------------+   o = cup spot (16)
```

- **Lawn:** 3600 x 2800 inside the hedge, flat except two gentle mounds (600 across, 50 high, about 10 degrees at the steepest). Invisible Pawn-only walls (400 high) along the hedge line.
- **Pond:** a 700 x 450 kidney in one corner, the water 60 below the lawn, a fall zone at -150. Its edge is flush with the lawn, so a coasting ball rolls straight in.
- **Obstacles** (solid, a putt bounces off them):
  - four raised beds, 300 x 120 x 60 (60 is over the ball's 45 step, so balls bounce rather than climb);
  - a gnome (60 tall), a birdbath (80 across, 100 tall), a watering can (50), a wheelbarrow (140 long).
- **Cup spots:** 16 `BP_MO_CupSpot` markers on flat lawn, at least 300 from any obstacle, mound or the pond, and at least 400 from the hedge.
- **Spawn markers:** 12, spread round the lawn at least 400 from any cup spot, 92 above the lawn.
- **Scale check:** a full coast is 28 m, three quarters of the lawn's length, so a putt can reach any cup from almost anywhere; a tap moves it about 1.8 m.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_MoleInOne_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `OnPlayersKnown`, countdown `Plan`, `StartRound` roster lock; `SinkTick` (0.05 s), `Sink(Ball, Mole)`, `Spit(Ball)`, `Advance`, `Candidate`, `Resolve`, `PickSpot`, `StartGold`, `ResetArena`; `bRespawnOnFall` on; game-state class `BP_MO_GS`, controller `BP_MO_PC`, pawn `BP_MO_Ball` |
| `BP_MO_GS` | `BP_Minigame_GS` | Replicated: `bGold` |
| `BP_MO_Mole` | Actor, replicated, spawned per mole | Replicated `Stage` (0 hidden, 1 surfacing, 2 up, 3 spitting, 4 diving, 5 travelling, 6 closed awaiting spit), `StageTime`, `FromPos`, `ToPos`, `Claimed`, `HeldTo`, `NextPay`, `bGolden`. Every machine plays the parts' timeline from `Stage` and `StageTime`, and moves the ridge (travelling) or the golden mole (wandering) from `FromPos`, `ToPos` and the server clock. `CupPos(Time)` is a pure function the host's sink check uses too |
| `BP_MO_CupSpot` | Actor, placed (16) | A marker; editor-only arrow |
| `BP_MO_Ball` | `BP_Character` | Bank shots, aim guide, local pops, bounded launch trust, replicated `ClaimId`, `Pocket` and `SunkIn` (the mole, or none). While set: the ball mesh drops 40 into the hole (a mesh offset, not a move) on every machine, and the name tag hides |
| `BP_MO_PC` | `BP_Minigame_PC` | Movement defaults; music and pop slots; creates `WBP_MO_HUD` when play starts (`AddToPlayerScreen`) |
| `WBP_MO_HUD` | UserWidget | See UI |
| `DA_MG_MoleInOne` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**The mole is rigid parts** (body, nose, two paws, hat), one mesh each, attached to a scene root. A timeline per stage moves them:

- surfacing: rise 1 m in 0.6 s with an overshoot;
- up: bob, nose twitch, the head turning toward the nearest ball;
- spitting: squash, then paws up;
- diving: drop 1 m in 0.5 s.

No rigging. The golden mole is the same actor with `bGolden` swapping every part's material to `MI_Kit_Gold`.

The shared pieces this game needs (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Join `cup_open` or `gold_open` (slot, opening ID) to `in_cup` (ball, opening ID) and `close_window`, `close_sunk_out`, `close_timeout`, `close_gold`, `close_retired` or `close_end` (slot, opening ID). IDs restart at GO. `sink` records place, `score` records points, `skip` records speed. `lead`, `co_lead`, `putt`, `dig`, `out`, `back`, `pond`, `hit`, `spit`, `resample` and `hop_fallback` explain the action.
- **Per-player pop**, for "+5 FIRST IN!" and "TOO FAST!".
- **Head-count scaling** (`PlayersAtStart`) for the number of moles.

## Networking

- The host decides sinks, order, pay, spits and mole moves. Nothing is judged on a client.
- **Launch checks.** The shared boost calls `LaunchCharacter`. This ball overrides `OnLaunched` with `LaunchWindow` 0.43 s (maximum 0.55), then requires `CheckedSeconds` 0.65 s (minimum 0.5) with corrections enabled. Further hits cannot extend the window. The global `ClientAuthorativePosition=true` remains. A server displacement above `SampleSlack` 190 + `TravelLimit` 2100 × elapsed seconds blocks scoring for 0.16 s and logs `resample`. This is a sanity check, not validation of every move.
- **The brake travels with the move (24 December 2026).** `BP_MO_Ball` binds `OnCharacterMovementUpdated`, which the engine calls after every move on the owner, on the host for each move received, and on replay, with the same time step and input. The wait after a knock (`BrkHold`) is counted on the owner's clock, because over 60 fps the engine redoes frames as one longer move, and in received moves on the host.
- **Banks.** During `BankSeconds` (4 s), a putt above `BankMin` (320 cm/s) can reflect from a tagged solid. The host reflects the previous horizontal velocity about the horizontal impact normal at `BankRetention` 0.79, then multicasts the launch. Pair bounce is unchanged.
- **The server scores its own samples.** Keep 32 accepted positions, speeds and timestamps per ball. Local samples use server time. Subtract the greater of half the remote ping and one frame (frame capped at 50 ms, total capped at 250 ms). Interpolate at the oldest latest timestamp across eligible balls. Never extrapolate. Rejection, freezing and sinking clear the trail. Cup closure and the whistle still cut off pending entries, so late crossings can miss.
- **Sunk and spit.** The host cancels trust, fixes the ball at `Pocket`, ignores pawn contact and sets `Frozen`. Gold pauses until the last occupant leaves. A closing cup stops accepting entries but waits to dive. Reliable multicast `Eject` restores movement at the server position and launches in one event with checks enabled. The opening tracks server identity by unique network ID, falling back to the engine player ID offline. A fresh offline ID cannot identify a returning player.
- **Moles and ridges replicate stages.** Each machine animates from the server clock. The client adds half its local ping up to 250 ms to account for delivery time. `ViewStamp` records the display clock. Compare the historical cup against what the player saw when the sampled movement occurred. Comparing it to the current frame includes the rewind itself.
- **Corrections test at 150 ms:** a client putting forward, sideways and back while turning, braking a putt, being spat out, and being hit by the host's putt. Count `Server: Error for` lines (the pass mark is 0).

## UI

**Definition:**

- `DisplayName` MOLE IN ONE.
- `Tagline` "Sink the molehill".
- Rules: "Hold to power up your putt. Let go to swing." / "Drop into a hole. First ball in gets the most." / "Putt into the hard hat to steal 3." (25 December 2026, [format](../minigame-framework.md#help-text)). `WinRule` "Most points wins".
- `Controls`: Look "Aim", Boost "Hold to putt". Move is left out, so it isn't shown.
- `AccentColour` lawn green (0.3, 0.75, 0.2).
- `Icon`: a mole in a hard hat popping out of a molehill.

**Briefing picture and catalogue card** still show the old game, without tees or a putter.

**HUD:** Built on the [shared HUD frame](../minigame-framework.md) on 23 December 2026 (`Tools/hud/games/MoleInOne.py`), tested by script only. `WBP_MO_HUD` still draws the cup signs and their edge pointers, which now keep clear of the score card and the alert zone. The brake prompt is gone. The golden mole's bar ends in a mole icon (`UI/T_UI_MoleGlyph`, drawn by `Tools/hud/games/party_glyphs.py`). Cup signs stay just under an alert and in line with their cup (`SignAside`); they don't use the frame's `KeepClear`, which moves a sign beside your ball, where it no longer points at a cup.

- **Bar under the clock:** the last ten seconds before the golden mole. **Held warning:** "GOLDEN MOLE IN 3". Both use `GoldLeft` (20) on `BP_MO_PC`: change it with `GoldAt` or the round length.
- **Alerts:** "YOU GOT THE HAT!", "HAT STOLEN!", "TOO FAST!". **Feed:** "TEAL TAKES THE HAT".
- **Putt ring:** the shared boost ring, labelled HOLD TO PUTT. It fills with the power. No status: you can see the hat you wear.
- Your own plain +N is the frame's; the pop over the cup is for everyone else.

**In the world:**

- **Pay sign.** A projected pill follows the mole on the owning screen. It shows the remaining award, OPENING, MOVING or DONE. A paid opening loses its off-screen pointer for that player.
- **Ridge:** the travelling turf hump and flying clods show where the mole will surface.
- **Aim arrow** (local only). It points where the camera looks, shows when you can putt or are powering up, and grows with the power. It doesn't show where the ball will stop.
- **Numbers.** Since 21 December 2026, a world pop over the cup on every screen (`WBP_MO_SinkPop`, see the playtest notes). The floating number and shared scoreboard pop are suppressed here.
- **Ripe ring** (`BP_MO_Mole.RipeRing`): a flat ring round an open cup. It grows from 1.0× to 1.5×, pulses faster and turns from green to orange as the cup ripens from 3 to 8 (the glow makes a ripe ring read yellow in captures), and is gold on a golden mole. The HUD pay sign turns orange and grows by up to 25% as it ripens.
- **Your ball:** the follow camera keeps it in the middle.

**Pops:**

- Sink, on every screen: "+N" (the points paid, without the long-shot bonus) in the sinker's colour over the cup, bigger and longer for bigger values; a second gold "+2 LONG SHOT!" above it.
- Steal, on every screen: "-3" (red) over the victim, "+3 STEAL!" in the thief's colour travelling to the thief.
- "TOO FAST!" (orange) on your own screen when you cross a cup over `SinkSpeed`.

**Shouts** (one at a time, global moments only): "GOLDEN MOLE!" at 50 s. Sinks use pops, never `Shout`.

**Camera.** The follow camera now starts at −24° instead of −32°. Compare a higher framing on the same putts before changing power.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/garden.py`; import with `Tools/kit_import.py` (`await import_kit("garden")`); map with `Tools/mole_in_one_build.py`.

**Made on 20 December 2026** and placed in `KitGallery` as `Gallery/Garden` and in the playable map. Richard's art review is outstanding. What differs from the table below:

- **Reused props.** Straight hedge pieces overlap at corners on a 2 m grid. The builder fits imported bounds to a 60 cm gnome, an 80 × 100 cm birdbath, a 50 cm watering can and a 140 cm wheelbarrow. The shed, fence panels, posts and trees sit beside the hedge. The sealed mound is `SM_Garden_ClosedHill` from `assets/burrow.py`. The lawn and fence use Burrow grass and oak.
- **Collision.** The lawn, beds, hedges and solid props use complex-as-simple collision. Separate pawn boundaries follow the hedge. The pond, moving mole parts, closed mound and travelling ridge have no blocking collision.
- **Lawn layout** (Unreal cm from the lawn's centre): mounds at (-500, 450) and (750, -250); pond hole centred at (-1430, 1155), where `SM_Garden_Pond` goes, 60 below the lawn, unrotated. The mounds are 12 degrees on their steepest facet (10 is only possible as a sharp cone). A flush paving rim 35 cm wide marks the pond's edge.
- **Mole sockets** in the body's space, cm, Unreal axes: nose (47.5, 0, 66.5) pitched up 25 degrees; paws (20, -37, 42) and (20, 37, 42), the second with scale Y -1; hat (5, 0, 80) pitched up 10 degrees. The star nose is 0.3 m across, not 0.22, so it reads from the high camera.
- `MI_Kit_Lawn` reads as a bright playing floor in the gallery; no lighter `MI_Kit_GardenLawn` was needed.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Garden_Lawn` | 38 x 30 m (past the hedge), 1 m thick, two mounds 6 m across and 0.5 m high, a kidney-shaped pond hole 7 x 4.5 m in one corner, a paving path. Origin at the centre of the top | `Grass` (`MI_Kit_Lawn`), `Path` (`MI_Kit_GardenPaving`), `Bank` (`MI_Kit_GardenSoil`) | Four flat boxes round the pond hole, plus 8 wedge hulls per mound |
| `SM_Garden_Pond` | Kidney water surface, 7 x 4.5 m, three lily pads. Origin at the water's centre (placed 0.6 m below the lawn) | `Water` (`MI_Kit_GardenPond`), `Lily` (`MI_Kit_IslandGrass`) | None (the fall zone catches) |
| `SM_Garden_Hedge` | Hedge, 4 m long, 1.4 m high, 0.9 m deep, lumpy top. Origin at the foot, centre | `Hedge` (`MI_Kit_Hedge`) | None (the invisible walls block) |
| `SM_Garden_Bed` | Raised bed, 3 x 1.2 x 0.6 m, plank sides, soil and flower clumps on top. Origin at the foot, centre | `Wood` (`MI_Kit_DockWood`), `Soil` (`MI_Kit_GardenSoil`), `Petal` (`MI_Kit_GardenPetal`), `Leaf` (`MI_Kit_IslandGrassDark`) | One box (`UCX_`) |
| `SM_Garden_Molehill` | Soil ring, 1.8 m across, 0.3 m high, hole 1.1 m across, a dark disc inside. Origin at the ground centre | `Soil`, `Hole` (`MI_Kit_GardenHole`) | None |
| `SM_Garden_Ridge` | Turf hump, 1.2 m long, 0.8 m wide, 0.35 m high, split soil along the top. Origin at the ground centre | `Grass` (`MI_Kit_Lawn`), `Soil` | None |
| `SM_Garden_Clod` | Soil lump, 0.15 m. Origin at the centre | `Soil` | None |
| `SM_Garden_MoleBody` | Pear-shaped body, 0.9 m tall, 0.8 m across. Origin at the base centre | `Fur` (`MI_Kit_GardenMole`) | None |
| `SM_Garden_MoleNose` | Star nose, 0.22 m across. Origin at its back centre | `Nose` (`MI_Kit_GardenNose`) | None |
| `SM_Garden_MolePaw` | Spade paw with four claws, 0.3 m. Origin at the wrist (mirror on Y for the other paw) | `Nose` (pink palm), `Fur` | None |
| `SM_Garden_MoleHat` | Hard hat with a lamp, 0.4 m across. Origin at its base centre | `Hat` (`MI_Kit_Gold`), `Lamp` (`MI_Kit_Sun`) | None |
| `SM_Garden_Gnome` | Gnome, 0.6 m tall, pointed hat, beard. Origin at the foot | `Hat` (`MI_Kit_CandyRed`), `Beard` (`MI_Kit_Cream`), `Coat` (`MI_Kit_Blueberry`), `Face` (`MI_Kit_Peach`) | One convex hull |
| `SM_Garden_Birdbath` | Stone bowl on a column, 0.8 m across, 1 m tall. Origin at the foot | `Stone` (`MI_Kit_MagmaSandstone`), `Water` (`MI_Kit_GardenPond`) | One 12-sided hull |
| `SM_Garden_Can` | Watering can, 0.5 m. Origin at the foot | `Metal` (`MI_Kit_Silver`) | One convex hull |
| `SM_Garden_Barrow` | Wheelbarrow, 1.4 m long. Origin at the foot | `Metal` (`MI_Kit_CandyRed`), `Wood` (`MI_Kit_DockWood`) | One box |
| `SM_Garden_Shed` | Shed, 3 x 2.5 x 2.8 m, felt roof, window. Origin at the foot | `Wood` (`MI_Kit_DockWoodDark`), `Roof` (`MI_Kit_GraveStoneDark`), `Glass` (`MI_Kit_Glass`) | None (outside the hedge) |
| `SM_Garden_Fence` | Panel fence, 2 m long, 1.8 m high. Origin at the foot | `Wood` (`MI_Kit_DockWoodLight`) | None (outside the hedge) |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_GardenSoil` | Dark brown (0.16, 0.09, 0.05) | `Variation` 0.2, `VariationScale` 80 |
| `MI_Kit_GardenHole` | Near black (0.02, 0.015, 0.01) | Roughness 1 |
| `MI_Kit_GardenMole` | Dusky velvet grey-brown (0.18, 0.15, 0.16) | `Variation` 0.1 |
| `MI_Kit_GardenNose` | Bright pink (1.0, 0.4, 0.55) | |
| `MI_Kit_GardenPond` | Deep teal (0.05, 0.3, 0.35) | Roughness 0.3, emissive 0.1 |
| `MI_Kit_GardenPetal` | Bright pink-red (0.95, 0.25, 0.4) | |
| `MI_Kit_GardenPaving` | Pale stone (0.7, 0.68, 0.62) | `Variation` 0.15 |

`MI_Kit_Lawn` and `MI_Kit_Hedge` already exist (made for the kitchen's garden view); check they read as a lawn close up, not only through a window. If the lawn is too dark for a playing floor (safe floor is pale and matte), make `MI_Kit_GardenLawn` lighter rather than changing the kitchen's.

**Map** (`Tools/mole_in_one_build.py`, safe to rerun):

- lawn, pond, hedge ring, four beds, gnome, birdbath, can, barrow, 16 cup spots;
- invisible walls (four boxes, Pawn only, 400 high), a fall zone under the pond, 12 spawn markers;
- shed, fence and a few trees outside the hedge, kept low near the intro path;
- a soft spring afternoon sky, a warm sun at 40 degrees.

Add a `Gallery/Garden` group to `KitGallery`, with the mole's parts assembled.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Garden_Dig` | New, 2 s loop | A soil-churning rumble that moves with the ridge. It tells you a mole is moving and where; it must be heard |
| `S_Garden_Pop` | New | The mole surfacing: a soil pop and a squeak |
| `S_Garden_Putt` | New | A soft wooden tock, layered with `S_Boost` |
| `S_Garden_Sink` | New | A deep plop, pitch rising with each place (first is lowest) |
| `S_Garden_Spit` | New | A comic "ptoo" |
| `S_Garden_Gold` | New | A short fanfare when the golden mole surfaces |
| `S_Garden_Birds` | New, 20 s loop | Ambient birdsong |
| `S_Music_Garden`, `S_Music_GardenIntense` | New, 38 s loops | Music; intense from 50 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_garden_audio.py`, modelled on `make_zombie_audio.py`.

**Made on 20 December 2026** and imported to `/Game/BallMania/Audio` (loops set to loop, music in `SCL_Music`); nobody has heard them. `S_Garden_Sink` is one sound: pitch it in the Blueprint for each place.

## Fun test

### Feel test first (stage 1, before the rules)

In a scratch map copied from the template (open, flat ground), with `BP_MO_PC` on a plain `BP_Minigame_GM` child, one fixed cup (a flat ring and the sink check only), and the dev INFO panel showing speed. No moles, no score.

1. **Measure the numbers** by script on the host, then from a client: coast length after a putt with nothing held, forward held and back held, and how far a sideways key bends a coast. Compare with the arithmetic in Controls.
2. **Richard plays** for about 20 minutes:
   - 10 putts each from 10, 18 and 25 m, aiming with the camera on keyboard and with the stick on a pad;
   - crawling round an obstacle and putting off a bed;
   - a race to the cup against one test player set to CHASE.
3. **Sweep** one setting at a time between tries: `maxRollSpeed` 220 / 260 / 320, `BoostFixedSpeed` 1200 / 1400 / 1700, `Braking` 250 / 350 / 500, `SinkSpeed` 350 / 420 / 520, `GroundFriction` 1.5 / 2 / 3.

| Measure | Pass | Fail |
|---|---|---|
| Sinks from 18 m within three putts | 30 to 70% | Under 20% (frustrating) or over 85% (no skill) |
| Median time to sink from 25 m | Under 6 s | Over 10 s |
| Putts that end in "TOO FAST!" from 10 m | Over 50% without braking, under 30% with | No difference: braking does nothing |
| Richard: "does the putt feel good?" | Yes | No after the sweep |
| Richard: "does crawling feel slow on purpose, or stuck?" | On purpose | Stuck |

**If it fails** after a day of sweeping, stop. Record the numbers here and build Shade Parade in this slot.

### The game (stage 1, after the feel test passes)

**What has to be true:**

1. Putting toward a new ridge, then braking in, is a skill players can see themselves improve at.
2. The rim fights (hard putts clearing crawlers) are funny.
3. The golden mole makes the end matter without making the first 50 s pointless.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Skips per sink | 0.5 to 2 | Over 4: `SinkSpeed` or `CupRadius` too strict. Under 0.2: no skill |
| Seconds from a cup opening to its first sink | 3 to 8 | Over 12: cups too far apart, or putting too hard |
| Cups that move by `CupMaxWait` | Under 15% | Over 30% |
| Share of points scored after 50 s | 25 to 45% | Over 55%: the golden mole decides everything |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: 0.
- WANDER: near 0. Crawling at random it may fall into a cup now and then; it must finish below anyone trying.
- Hold boost the whole round: putts at random, nearly always too fast. Must not win.
- Wait beside a cup spot for the mole to come: the next spot is random and 12 to 24 m away, so camping must lose.

**Kill criteria:** the feel test fails (above), or after two rounds of tuning players still can't say why they skipped a cup, or the skip-per-sink ratio stays over 4. Then rework (a bigger cup, or a putt with a held charge) or drop the game for Shade Parade.

**Original script scenario** for three windows follows. The implemented regression is `Tools/mp_test/mole_in_one.py`. See [playtest notes](#playtest-notes) for coverage.

1. Put a client's ball 200 from an open cup and crawl it in: it sinks on every machine, scores 5, and is spat out after 1.5 s.
2. Putt the host's ball over the same cup at full speed: "TOO FAST!" for the host, no score.
3. Putt a client at the cup from 26 m with nothing held: record its speed as it crosses on both machines (they must agree within 30) and whether it sinks.
4. Wait for the mole to move: the ridge is in the same place on both machines at the same server time.
5. Repeat 1 to 3 at 150 ms of lag and count `Server: Error for` lines (the pass mark is 0).

## Prompts

**The art and sounds already exist** (20 December 2026, see Art and Sound): in the art and sound prompts below, review and adjust what is there instead of making it, and import meshes with `Tools/kit_import.py`, not a new import script.

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Mole in One to the board with Tools/board.py (status Ready to build, priority
High, pitch "Sink the molehill"). In its body link docs/minigames/mole-in-one.md, and say the feel test
comes first with Shade Parade as the fallback. Don't change any other card.
```

**Stage 1: feel test, grey-box and the fun gate**

```
Build the Mole in One grey-box from docs/minigames/mole-in-one.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md. Start with the feel test in the spec's Fun test section.
- Add the BrakingFriction movement property to BP_PlayerController_Base as the Controls section says, and
  document it in docs/minigame-framework.md.
- Make BP_MO_PC with the Controls defaults and a scratch map with one fixed cup and the sink check only.
  Measure the coast lengths by script on the host and on a client, then stop and ask me to play the feel
  test. Sweep the settings I ask for. If it fails after a day, stop and say so: Shade Parade takes this slot.
After the feel test passes:
- Create the game with Tools/new_minigame.py ("MoleInOne", "MOLE IN ONE", modules ["Score", "Timer"]).
- Build the lawn from engine cubes and kit pieces at the sizes in the Arena section (mounds as scaled
  spheres, beds as boxes, a pond hole with a fall zone), with invisible walls, 16 cup spots and 12 spawn
  markers, from a rerunnable Tools/mole_in_one_build.py.
- Write every rule with the Tune variables as game mode defaults, plus BP_MO_GS, BP_MO_Mole (cylinder
  parts on a timeline), BP_MO_CupSpot and BP_MO_Ball.
- If the fun log or head-count scaling don't exist yet, build them as the playbook describes.
- Use only the shared HUD plus a plain text pay number over each mole for now.
- Fill DA_MG_MoleInOne and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting
a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Mole in One (docs/minigames/mole-in-one.md, Networking and Fun test sections). Write
Tools/mp_test/mole_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every putt, sink, skip and spit from the client side as well as the host, and that the handling
properties cause no corrections while turning, braking and reversing. Fix what fails, then record results
and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Mole in One HUD from the UI section of docs/minigames/mole-in-one.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the cup
pointers, the pay sign over the mole and the aim arrow, shown over a screenshot of the grey-box at 8 balls,
and stop for me to pick. After I pick: build WBP_MO_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new
texture per colour), relabel the boost as PUTT, add the brake line to the how-to card, and use the shared
per-player pop (build it if it doesn't exist). Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Mole in One art from the Art section of docs/minigames/mole-in-one.md, following docs/art-kit.md.
Write Tools/blender/assets/garden.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed; the mole as separate rigid parts), build it with build_kit.py, import with a new
Tools/mole_in_one_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_Garden
instances after checking the names are free, reuse MI_Kit_Lawn and MI_Kit_Hedge), and add a Gallery/Garden
group to KitGallery with the mole assembled. Show me captures of each piece in the lit gallery, and the
mole's surfacing and spitting poses, before placing them. After I approve, switch
Tools/mole_in_one_build.py and BP_MO_Mole from grey-box to the real pieces, set the sky and lighting, and
check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Mole in One sounds from the Sound section of docs/minigames/mole-in-one.md with a new
Tools/audio/make_garden_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the dig rumble following each ridge, the pop on surfacing, the putt tock with the boost, the
sink plop rising with place, the spit, the golden fanfare, birdsong, and the intense music from 50 s. Tell
me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Mole in One has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] `BrakingFriction` property added and documented
- [ ] Feel test passed (numbers recorded below), or Shade Parade built instead
- [x] Created with `new_minigame`, definition registered and enabled
- [x] Playable with the Garden assets
- [ ] Fun gate passed (numbers recorded below)
- [x] Returns a finishing order in free play, showdown and the board game
- [ ] Network test with clients at 150 ms, no corrections from putts, braking or spits
- [x] HUD, pay signs, cup pointers, aim arrow and pops built in the shared style
- [ ] Richard's HUD and art review
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

For the first hand test, use no extra immunity after a spit, flat cups and the current −24° follow camera (previously −32°). Compare a camera pitched 10 degrees higher before changing how the putt works.

- Can a keyboard player aim a putt well enough by turning the camera?
- Is 1.4 s to full power right, and should holding on past full power do anything?
- Does a sunk ball need a short immunity after the spit, so it isn't knocked straight into the pond?
- Should cups ever sit on a mound, for a putt that must read the slope? Only after flat cups are fun.

## Playtest notes

### 25 December 2026 · tees and a held putt

**Tested by script only**, one computer, nobody has played it by hand.

| Hold | Power | Distance | Top speed |
|---|---|---|---|
| 0.06 s | 0.03 | 1.8 m | 338 cm/s |
| 0.5 s | 0.34 | 10.5 m | 841 cm/s |
| 0.9 s | 0.63 | 18.4 m | 1119 cm/s |
| 1.3 s | 0.91 | 26.2 m | 1337 cm/s |
| 1.7 s | 1.0 | 28.7 m | 1400 cm/s |

- **Lag:** putts on open lawn at 0, 50 and 150 ms (client) and 50 ms (host) had 0 corrections, 0 cm of jump and no refused putts. The ball left about 0.11 s after letting go. WASD moved it 0 cm.
- **Rules:** a hold from before GO starts at GO, power doesn't build while the ball rolls, and a knock puts the club away (host and client at 150 ms, client at 50 ms).
- **Four-player rounds** (three test players, 55 s): 18 to 24 putts each. 4 sinks each at 50 ms and 3 to 6 at 150 ms, one hat steal at 50 ms, no Blueprint errors.
- **Open:** a client's ball still gets corrected as it drops into a cup and as it is spat out. The host stops or launches it first, and at 150 ms it can slide a metre or more past the hole and be pulled back. The sink and spit code is not part of this change. It wasn't measured against the old version.
- **Not tried:** 12 players, showdowns, the board, the pond, pausing while powering up, a pad, sounds.
- **Learned:** the engine's boost can carry a hold-to-charge game without a new network path. Override `TryBoost` to mark the press, call the parent when the swing lands, and send the charge separately, for show only.

### 24 December 2026 · holding S after a putt

**Tested by script only.** Players found it glitchy to putt and then hold S. The extra brake (`BP_Character.KeepTurnSpeed`) ran on the player's machine only. The host kept the old speed, rejected the braked ball and threw it forward again, even with no lag. It also judged the cup on that old speed, so well-braked putts were called TOO FAST! The brake now runs in the move on both machines, at the same strength.

`Tools/mp_test/mio_brake.py`, a client's full putt on flat lawn with S held from 0 to 0.5 s:

| One way | Corrections per putt, before | Biggest jump, before | After |
|---|---|---|---|
| 0 ms | 2.5 | 40 cm | 0 corrections, 0 cm |
| 50 ms | 5.0 | 169 cm | 0 corrections, 0 cm |
| 150 ms | 9.8 | 383 cm | 0 corrections, 0 cm |

- **Over all cases** (flat, soft, up and down a mound, steering, real key presses, knocks and banks): 165 client putts with 0 corrections, against 75 of 92 putts corrected before. With no unchecked time after a putt, still 0.
- **Into a cup** from 4 m with S from 0.1 s: before, 0 of 12 dropped in. After, 18 of 19 on a client and 6 of 6 on the host. The ball can still slide up to about 40 cm into the hole as the host catches it.
- **Knocked while holding S** (150 ms): the ball still leaves at about 2,400 cm/s, then stops in about 13 m instead of 26 m. The full brake comes back after 0.3 s, for the host's own ball too, which used to brake at once after a bank (1.6 m before, 3.0 m now).
- **Unchanged:** a coast with no key is 28.7 m, as before.
- **Not fixed:** a frame longer than 0.1 s can still cause a correction ([why](../unreal/networking.md#movement-and-bouncing)). Those putts were left out of the counts above, because this computer was busy during the tests. Counted alone (no knocks, banks or cups): 25 of 160 were corrected with the new brake, 7 of them by more than 20 cm and the worst by 808 cm; with the old brake, 47 of 64.
- **Found, not changed:** at 150 ms one way the shared bump referee can judge one touch twice, 0.26 to 0.43 s apart. Its cooldown is 0.2 s, shorter than the round trip. The second launch sometimes stops the knocked ball dead. It happened with the old brake too, and not at 0 or 50 ms.
- A showdown and a board trip passed on host and client. `mole_in_one.py` mode `bank` fails with "overlong trust" both before and after this change.

### 21 December 2026 · sink payoff

**Tested by script only.** No one has seen it move at full speed or heard the sounds. Follows the "burst reads faintly" and "kick reuses BP_BombShake" notes below. The host decides everything; all of this is cosmetic, sent by reliable multicast, and changes no score.

What changed:

- **Sink moment** (`BP_MO_Ball.SinkFX(Pay, Bonus, Place, At)`, reliable multicast, called by the GM's `Sink` just before `AddScore` with the award it pays). On every machine it plays:
  - a burst at the cup (`NS_MO_SinkBurst`): chunky `SM_Garden_Clod` dirt and `SM_Bazaar_Star` stars in dirt, the sinker's colour and gold. It is pooled, has no collision and is capped by its own effect type (`FXT_MO_Sink`: 16 at once, culled beyond 90 m). Pieces: 20 at 3 points, 40 at 8 points, 48 at most. Speed 430 to 730, size 1.2 to 1.9;
  - a "+N" pop and, for a long shot, a gold "+2 LONG SHOT!" above it (`WBP_MO_SinkPop`, described below). The pop is 1.0× for 3 points and 1.6× for 8; it lasts 1.2 s for 3 points and 1.6 s for 8;
  - `S_Garden_Sink` (pitch rises with place) and `S_Beach_Star` (louder and higher for bigger values);
  - on the sinker's own camera only, `CS_MO_SinkPunch`, a 0.22 s Perlin kick (the old kick was Hot Bomb's 0.6 s shake at 0.25). Its scale is 0.55 at 3 points and 1.1 at 8.
  - The old `GulpFX` (the cookie crumb system, a chime and `BP_BombShake`) and the owner-only "+N FIRST IN!" pop are gone.
- **Steal moment** (`BP_MO_Ball.StealFX(Victim, Amount)`, reliable multicast from the GM's `Steal`): the victim's hard hat flies off in a 0.7 s arc. A red "-3" appears over the victim, and a "+3 STEAL!" in the thief's colour arcs from the victim to the thief over 0.5 s. It plays `S_Garden_Pop` at the victim and `S_Beach_Star` at the thief, and gives both cameras a small kick. The owner-only "+3 HAT STEAL!" and "-3 HAT BUMPED!" pops are gone.
- **Ripening shows on the cup**: the new ripe ring and the orange pay sign (see UI).
- **`WBP_MO_SinkPop`** is a child of `UI/WBP_Pop`, so it keeps that pill, rise and fade. It is pinned to a world point or follows a ball, it is made for every local player on each machine, and it stays inside a safe box (8–92% across; from 20% of the height, lower for low pops, to 86%). The box keeps it clear of the timer and score strip. Since 23 December 2026 it also asks the HUD frame (`StepAside`), so it keeps below the alert and beside your own ball.

Sounds used (existing only, none imported, none heard): `S_Garden_Sink`, `S_Beach_Star` (High and Dry's starfish sparkle), `S_Garden_Pop`.

Checks with `Tools/mp_test/mio_sink.py`, host and client, run at 0 ms and at 150 ms one way. Every case passed at both lags, with no runtime errors:

| Case | Paid = points gained | Pop on host and client |
|---|---|---|
| Fresh cup, host | 3 | "+3" in the sinker's colour |
| Value set to 5, client | 5 | "+5" |
| Value set to 8, host; then client | 8 | "+8" |
| Long shot (putt origin set 1500 cm out), host | 5 | "+3" and "+2 LONG SHOT!" |
| Client putts into the hat-wearer | thief +3, holder −3 | "+3 STEAL!" and "-3"; hat in the air on both |

- One burst per machine per sink.
- Camera: the sinker's view turned by 0.08–0.24° at 3 points and 0.28–0.81° at 8 points; the other machine's view did not turn at all (0.00°). Location spread is not usable because the script teleports balls and the camera lags behind them.
- Twelve 8-point `SinkFX` calls in about a second, with 2 Play In Editor windows in one editor: the mean frame went from 19–20 ms to 22–27 ms. The first such burst of each full run had one frame of 65–69 ms (3 of 3 runs). It did not happen on a repeat burst (max 25–40 ms) or in a separate probe (max 34.5 ms). Priming 12 pooled systems did not remove it, and the cause is unknown.
- `Tools/mp_test/mio_sink_round.py`: whole rounds with every window a real network client (no split screen), the clients set to WANDER through the dev menu, and the script dropping a random ball into a cup every 1.5 to 3 s.
  - 4 players: 16 sinks, each pop shown on all 4 machines with the paid value.
  - 8 players: 15 sinks, each pop shown on all 8 machines with the paid value.
  - Both runs: 2 cups on every machine, ripening values the same on every machine, identical results and ranks that match the points, and no runtime errors. 8 windows ran the editor at about 130 ms a frame, so that run says nothing about performance.
- Captures (host left, client right): `Saved/Followup/mole_sink/side_by_side_lag0.png` and `side_by_side_lag150.png`, with the single shots beside them.

Found, not changed:

- **An ordinary cup never really pays 8.** It reaches 8 at 15 s (3 + 1 every 3 s), the same moment `CupMaxWait` (15 s) moves it. Untouched cups in tests reached 7 at 12 s. Something to decide: for example `CupMaxWait` 18, or `RipenEvery` 2.5. Tests set 8 with `SetCupValue`.
- **Shared `WBP_Pop.ShowPop` never paints its colour.** It sets `WBP_Pill.Colour` without `Refresh`, so every `WBP_Pop` is the pill's default pink. `WBP_MO_SinkPop` calls `SetColour` itself. The shared fix is one call (`SetColour` instead of setting the variable), not made here.
- `mio_fixes.py` sinks 14.3–15.0 s after the cup opened, right at `CupMaxWait`. One run in two missed the sink and paid nothing. It is a test timing flake, not a game fault.

Learned:

- A pop pinned to the world must be kept inside a safe box. Seen from beside a cup, "+8" projected off the top of the screen or onto the timer.
- Check a reused widget's colour on screen, not only its variable. The variable said teal and the screen showed pink.
- A burst that reads at the sinker's camera looks like a few chips from 10 m away. The world pop and the sound are what tell the other players.

Not done: hand play, listening to the sounds, Richard's look at the burst size (8 points sends big chunks past the sinker's camera), a check on real machines, split screen (out of scope), and the 3, 6 and 12 player counts.

### 21 December 2026 · hand-playtest fixes

**Tested by script only.** Richard's hand play: it "only feels like first to get in the hole". One cup for 2 to 4 players, a putt that reaches anything, second place nearly as good as first, no way to catch the leader and thin feedback. Changes:

- At least two cups: `Plan` uses `Clamp(Max(2, count), 2, 3)`.
- Ripening cups (`RipenCup`, `SetCupValue` on `BP_MG_MoleInOne_GM`): 3, +1 every 3 s untouched, cap 8; order pay is the ripe value × 1, 0.8, 0.6, 0.4, 0.2. Golden moles keep `GoldPay`.
- The hard hat (`HatTo`, `Steal`, `KeepCredit`): new replicated `bHat`, `StealSerial`, `StealDelta` and a `HardHat` mesh (`SM_Garden_MoleHat`, under `HatPivot`) on `BP_MO_Ball`; the ball's own hat hides while it wears the hard hat. `BP_MO_GS` replicates `HatSerial` and `HatColour` for the "TAKES THE HAT!" pop in `BP_MO_PC.GardenHUD`. Steals run from `OnBump`, after the shared referee.
- Long shot: `BP_MO_Ball.PuttFrom`/`PuttAt` are stored on the host when a putt starts and cleared on a spit.
- Sink juice (`BP_MO_Ball.GulpFX`, every machine): a pooled no-collision crumb burst (the cookie crumb system recoloured in dirt and the ball colour), the putt chime pitched by place (1.3 for first down to 0.9), a light camera kick for the sinker (`BP_BombShake` at 0.25). The mole now hops 40 cm after it gulps a ball and shakes its head on a "TOO FAST!" (replicated `ShakeAt`). The TOO FAST pop plays a low pop. The cup's sign scales up for 0.35 s when its value rises.
- `DA_MG_MoleInOne`: `HowToPlay` "Slow putts drop in. Ripe holes pay more. Bump the hard hat to steal!", `ControlHints` "{move} Crawl, {boost} Putt". Both replaced on 22 December 2026 (see Rules text above).

`Tools/mp_test/mio_fixes.py` (host and client, 150 ms one way) passed every check, with no runtime errors:

| Check | Result |
|---|---|
| Cups with 2 players | 2 on both machines |
| Ripening, untouched | 3 → 4 → 5 → 6 → 7 at 3.07, 6.05, 9.05, 12.06 s on the host; the client showed each step 0.1–0.2 s later |
| Sink at 7 | first paid 7, second paid 6 (rewards 7, 6, 4, 3, 1) |
| Hat | on the leader on both machines; `HatSerial` 1 and the client's pop shown |
| Real client putt into the hat | holder 7 → 4, thief 6 → 9, hat moved to the thief on both machines, thief thrown up (282 cm/s at 0.55 s, the lag included) |
| Putt back within 2 s | no steal |
| Crawl bump, no putt | no steal (contact was not confirmed by the script) |
| Long shot (putt origin set by the script, 1500 cm out) | cup worth 4 paid 6, `bLongShot` on both machines |

The old `Tools/mp_test/mole_in_one.py` round at 150 ms also passed after its fixed-pay assertions were relaxed to the new rules (it now expects two cups and checks the score equals `LastPay`). Its real client putt from 26 m paid 7: a 5 ripe cup plus the long shot. Captures: `Saved/MinigamePass/MoleInOne/` (`mio_cap_hat.png` shows the hard hat on the leader, `mio_cap_pop.png` the hat pop and both cup values).

Not done or open:

- The dirt burst reads faintly: a few small chips, partly behind the pop. A dedicated dirt burst would read better.
- The camera kick reuses Hot Bomb's 0.6 s Perlin shake at a quarter strength, not a 0.15 s kick.
- No lazy test or three-round `fun.md` comparison. Whether a hat-chaser can outscore a cup-sinker is unmeasured.
- 3 to 12 players and the travel modes (lobby, showdown, board) were not rerun with the new rules.

Learned:

- Changing who scores what breaks old tests that assert exact pay. Test against the value the game says it paid (`LastPay`), not a constant.
- A pond fall replaces the pawn. A test that keeps pawn references must park balls on the lawn.

### 20 December 2026 · scripted build

The full game was built directly on the Garden art before the human feel test. The prompts above describe the original staged plan. There was no separate scratch court, player-selected HUD mock-up or play-by-hand tuning pass.

**Build decisions**

- The 36 × 28 m garden stays the same size. `OnPlayersKnown` deals one, two or three moles during countdown and reconciles the live count at GO. The first starts at either end of the clear putting lane. Additional moles start at N and H. The next normal destination is shuffled among legal choices. A closed soil mound marks the last departure site. An old site can be used again on a later hop.
- Gold follows five straight, checked paths between markers. Two golden moles use separate halves of the lawn. The first transition to a valid path may exceed the preferred 8–15 m hop. Travel, waving, ducking, surfacing and spitting use a server-clock timeline on rigid pieces. The mole ducks and the dark cup liner stays visible. Cup and ridge effects have no collision. Solid garden meshes use complex-as-simple collision, with four extra Pawn boundaries.
- Entry and release follow the networking rules above. `ReleaseLead` is obsolete. `RoundSeconds`, `CheckSeconds`, `SurfaceSeconds`, `GoldHopMin`, `GoldHopMax` and `SecondGoldAt` are editable on the GM. Nine players trigger two gold moles independently of the ordinary count. Empty schedules fall back to [5] and [10]. Each opening snapshots its own schedule. Impossible destination constraints use the least-penalty site and log `hop_fallback`.
- Pay pills project from each cup into the local HUD. Off-screen targets use a tinted badge and pay pill. A separate prompt line shows braking during the intro. The controller relabels the shared boost row and meter. The owner-only arrow is on the ball and follows shared boost aim, including current roll direction above 200 with no stick input. The definition uses “Roll in slowly to score!”. All nine existing Garden sounds are wired. The fanfare and music switch at the gold call.
- The two Unreal-look concepts guided the revised sky, shed, oak fence, tree line, mounds and clouds. In the live overview the shed and pond are on opposite sides to the concept. The camera sits higher and farther back than the close-up. Kit proportions, the two clear putt directions, 16 sites, five paths and the player count constrain dressing.

**Checks**

Run `python Tools/mole_in_one_build.py` to validate the layout offline. In the open MoleInOne map, the editor Python function `mole_in_one_build.build()` rebuilds the garden. Run `python Tools/board/mcp.py py Tools/mp_test/mole_in_one.py` while stopped for the two-player regression. Set `MIO_COUNT`, `MIO_LAG` or `MIO_MODE` above the test body to change the run. Travel modes begin in Lobby.

- Reopened map verified 16 flat sites, 12 starts 92 cm above the lawn, 77 complex solids, 129 non-blocking scenery actors, four boundaries and a clear hole above the pond trigger at z 1850.
- Two PIE worlds at 150 ms. A full-speed host putt skipped. A mapped client putt from 26.5 m sank for 5 and the spit reached 700 horizontal speed. The host scored 4. Both saw the new destination, the old cup stopped scoring, the pond respawned the host, and a moving gold cup paid 10. The full 70 s run ended 14–5 on both machines.
- Six worlds at 150 ms agreed on two normal cups, one gold, 14–5 and four tied at zero. Nine players in four worlds with five extra local players agreed on three normal cups, two gold, 14–5 and seven tied at zero. Both used the Timer module to skip the idle middle after the first hop. Both exceeded the GPU budget. The nine-player setup produced widget errors on controllers without attached players and overlapping shared HUDs. The scoring checks passed, split screen did not. Those runs preceded the final skip-on-exit and aim changes.
- High and Dry passed its two-player regression after the shared change. The test saw all four waves and sweeps, the doubled post and tower and both result screens.
- Two clients launched via the F6 menu and via the Lobby free-play shelf. Showdown and Board each used the shelf with the other games excluded for that PIE session. After a 5–0 sink the script called `FinishMinigame` early. Showdown awarded 10 and 7 match points. Board travelled from Magma Foundry to Mole in One and back. Both saw round two with the winner first, indices [5, 0].
- The original 2-, 6- and 9-player passes logged zero `Server: Error for` lines between the mapped client putt and 0.42 s after the spit. A further two-player run logged 14 corrections during the coast, up to 121 cm. Both machines agreed on 18–14 after extra client putts. The fixed-score assertion failed, so the driver now checks each scripted award, then calculates places independently from the final totals. Do not treat the zero-correction gate as passed.

The original two-player round at 150 ms ended 14–5. Both sampled 482 cm/s at 109 cm. The old launch window disabled movement checking during part of the measurement, so zero logged corrections did not establish agreement.

Earlier three-window checks (including a shortened run) at 0 and 150 ms each passed 14–5–0. Both views sampled 465 and 478 cm/s respectively near the cup. Checking was disabled during part of each launch. In a separate three-window `contact` run at 150 ms, the client crawled 2 m at up to 260, scored 5, was spat out at 700 and later took a hit from a host putt. The crawl logged two corrections up to 42.5 cm before the sink, and contact logged six up to 63.4 cm. At the last sample the two views still differed by 63 cm. Check this again at a stable frame rate before changing shared collision or launch behavior.

**Original coast check** (`MIO_MODE="feel"`, two worlds, 150 ms). One trial each on a flat lane with mapped putt, then scripted movement input. No corrections logged during the eight measured moves. Reversal came from continuing to hold reverse input. It was not spontaneous. Checking was disabled during the original launch windows. The defaults are unchanged pending hand play.

| After the putt | Host | Client |
|---|---|---|
| No input to rest | 28.66 m | 28.71 m |
| Forward to crawl | 27.76 m | 27.74 m |
| Back to first reversal | 4.20 m | 4.47 m |
| Side input, lateral displacement at about 0.45 s | 2.86 m | 2.92 m |

### 21 December 2026 · scripted review checks before the common clock

Lag here is one way. 150 ms means roughly 300 ms round trip. At most four PIE windows. Gameplay and diagnostics are separate. The network gate failed.

- **Fairness.** Both owners crawled from opposite sides, 245 cm away. Starts alternated, three trials each way at each lag. The script reset starts and openings but supplied only movement input until payment. Each machine sank six times at 0 ms and six at 150 ms. The host took all six firsts and won 30–24 at each lag. Host index 5 and client index 0 stayed fixed. Separately, forcing opposite endpoints into one server check paid 4/5 and then 5/4 when the nearer entry swapped. Equal entry times used the server draw.
- **Full 70 s rounds.** Forced GO and tee placement, mapped client putt from 26.5 m, scripted host second entry, pond placement and gold entry. At 0 ms the host won 14–5, one correction. At 150 ms the client won 15–4 on both machines. Both sampled 483 cm/s at 107 cm from the marker before the putt slowed enough to sink. Old cup closed, equal-clock ridge positions agreed, gold paused with the ball frozen and spat it out. The 150 ms putt through release logged 21 ignored check messages and 34 corrections up to 247.5 cm. Maximum simultaneous separation was 252.3 cm, ending at 96.5 cm while moving. Comparing to a client sample one nominal delay earlier reduced the final gap to 10.7 cm. This is an estimate.
- **Scaling.** Shortened three-player rounds ended 14–5–0 at zero and 15–4–0 at 150 ms. Six and nine players at 150 ms used four windows plus local seats, skipped the idle middle and agreed on 15–4 with the others tied in third. Two ordinary cups became one gold at six, three became two at nine. 4→5 and 9→8 before GO both yielded two then one. Two successive scripted rounds changed winner without extra cups. A removed and replaced local seat could not earn a second award when given its original offline ID. Real online reconnect remains open. Owned HUD counts passed. Shared widget creation and dev-menu lifetime errors prevent a split-screen pass.
- **Feedback and handling.** One local award appeared and a second forced notice stacked. DONE removed the pointer. Empty schedules fell back to [5] and [10]. Gold music state switched on and off on both machines, unheard. A client bed bank reflected on host and owner at 0 and 150 ms. At 150 ms there were ten corrections. An eight-launch stress test showed two separate 0.43 s windows. At 150 ms host/client coast lengths were 28.73/28.73 m, forward to crawl 27.79/27.79 m and held reverse to reversal 4.05/4.13 m. Side displacement after about 0.45 s was 2.83/2.86 m. Reverse logged two client corrections up to 40.13 cm. Holding reverse caused the reversal.
- **Travel.** Both worlds launched from Dev and the free-play shelf. Forced 5–0 client victories and early finishes yielded Showdown points 10–7 and board round two in order [0, 5] on both machines. The board opening and end-of-round hook were scripted.

### 21 December 2026 · common-time referee

Both owners sank in all 96 races. Firsts include server draws. The draw column counts races within the 16.67 ms band and the next column splits their winners. Every pair below is host / remote. Lag is one way.

| Path | Lag | Firsts | Draws | Draw winners | Points | Mean points |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 0 ms | 12 / 4 | 16 | 12 / 4 | 76 / 68 | 4.75 / 4.25 |
| Fixed | 50 ms | 11 / 5 | 10 | 5 / 5 | 75 / 69 | 4.6875 / 4.3125 |
| Fixed | 150 ms | 12 / 4 | 12 | 8 / 4 | 76 / 68 | 4.75 / 4.25 |
| Moving gold | 0 ms | 9 / 7 | 16 | 9 / 7 | 146 / 142 | 9.125 / 8.875 |
| Moving gold | 50 ms | 0 / 16 | 0 | 0 / 0 | 128 / 160 | 8 / 10 |
| Moving gold | 150 ms | 0 / 16 | 0 | 0 / 0 | 128 / 160 | 8 / 10 |

Two PIE worlds in one process exchanged tees, input call order and colour indices 0 and 5. The script forced the start, openings, tee positions and stops between races. During each approach both owners supplied only crawl input, either constant opposite directions on one clock or steering at the moving mole each saw. The gold test changes target motion and the angle of contact as well as steering. The four synthetic trajectory controls passed separately, including a draw spanning two checks.

**Fairness remains unresolved.** The 0 ms outcomes fit the declared range of 4–12 host firsts. The 150 ms points gaps relative to the smaller mean were 11.76% and 25%. Both meet the declared limit because even a 10–8 sweep gives exactly 25%. At 50 and 150 ms every decisive fixed-path arrival went to the host, while every chase logged the host as the bump victim and paid the remote first. The server still resolves contact on the live positions. Moving chases logged 0, 126 and 223 movement corrections respectively. The fixed paths logged none.

At a historical scoring instant the host's sampled cup agreed with the judge. The remote had seen a cup roughly 12, 12 and 9 ms older at the corresponding instant, a median spatial error below 2 cm. The judge uses the same time for ball and cup. The display now runs ahead of that time while the judge waits for movement. See Saved/mio/history-report.md for the two clock comparisons, raw order, diagnostics and retrieval steps.

**Regression after the change.** All 12 gameplay checks passed. Only the rematch passed diagnostics too. The three full 70 s rounds at 0, 50 and 150 ms finished 14–5, 4–15 and 4–15 on both machines, host first in each pair. The script selected the gold entrant. The 26.5 m client putt through release logged 1, 14 and 32 corrections, up to 8.21, 94.32 and 246.84 cm respectively. The host still received second place in time. Contact, bank and repeated launches also produced corrections. Shortened six- and nine-player rounds agreed across four worlds with extra local seats. Both countdown roster changes and a forced offline rejoin passed their gameplay checks. Shared widget errors persisted in all five cases with extra seats.

**Still owed**. Try ten putts from each of 10, 18 and 25 m on keyboard and pad, with and without braking. Try crawling round the can, banking off a bed and contesting the rim. Record the measures and one-variable sweeps above before accepting the controls. The five-round fun gate, lazy strategies, the full contact and turning matrix, 11–12 players and a listening pass remain open. Check the direction of the digging loop, place pitches, the putt against boost and the music transition at 50 s.
