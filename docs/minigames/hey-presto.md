# Hey Presto

Musical chairs with spotlights on a magician's stage. 2 to 12 players. Redesigned 24 December 2026 at Richard's request; the ball-swapping game before it is gone. Installed 24 December 2026, quick check by script only, long tests pending. Not hand-played.

## Rules

1. Each round has one spotlight fewer than there are players. The lights fly round the stage, then stop. Nobody can tell when: 2.6 to 3.8 s, or 2.2 to 3.2 s with 7 or more players, and a second more in the first round.
2. The first ball into a light holds it. Its ring fills while it stays: 1.5 s with 7 or more players, 2 s with 3 to 6, 3.5 s for the last two of a bigger game, 5 s in a two-player game.
3. A rival in the same light slows the ring to 40%. Knock the holder out and the light is yours. A ball keeps its own ring when it is knocked out; it drains over 5 s.
4. A full ring sets the ball. Set is final for the round: it can't be knocked out, can't boost, rolls itself to the middle and is as solid as a post. It is let go when the lights fly again.
5. When every light is taken, the ball without one is out. One goes each round, and the last ball wins.
6. Falling in the pit costs about two seconds and is not elimination. A set ball that ends up in the water, because it was already flying as it was set, comes back in its own light, still set.

What keeps a round short: after 3, 4, 8 or 10 s of fighting (by the four bands above) every ring fills faster and faster. If lights are still open at 8, 9, 20 or 25 s, the emptiest ring goes out; within 5% of a ring it is the ball furthest from a free light; within 25 cm of that, by lot.

- **Leaving:** a player who leaves is that round's loser and nobody else goes. **Joining:** late players watch until the next game.
- **Players who are out** keep the same view of the stage, with WATCHING on the status pill.
- **Alone (testing):** one light, and the game ends when you are set.

## Tuning

On `BP_MG_HeyPresto_GM`, group Tune. Lists are in the order 7 or more players, 3 to 6, last two, two-player game.

| Name | Value | What it does |
|---|---|---|
| `SweepMin`, `SweepMax` | 2.2, 2.6, 2.6, 2.6 and 3.2, 3.8, 3.8, 3.8 | seconds the lights fly |
| `Holds` | 1.5, 2, 3.5, 5 | seconds alone to fill a ring |
| `RushFroms`, `Rush` | 3, 4, 8, 10 and 0.8 | when rings begin to speed up, and by how much each second |
| `Limits` | 8, 9, 20, 25 | the longest a round's fight can last |
| `Shared`, `DrainTime` | 0.4, 5 | fill rate with a rival in the light; seconds for a full ring to drain |
| `Radii` | by number of lights: 150 for 1, 140, 135, 130, 125, 120, 115, 110, 105, then 100 for 10 and 11 | light radius in cm |
| `PitRoom`, `WallRoom`, `LightGap` | 45, 30, 55 | clear floor between a light's rim and the water, the walls and the next light |
| `BumpScale` | 0.8 | was 1.0 |

## How it is built

- **`BP_HP_GS`** (game state) holds the whole replicated schedule: when the lights set off and stop, a seed, the stopping points, who holds and who is set, and each ring as a value, a time and a rate. `Grow` and `Progress` turn that into a ring at any moment, on the host and on every client, so a ring is sent only when its rate changes.
- **`BP_HP_Stage`** draws the lights from it on each machine. A light's place is a sum of the seed and the server clock, eased into its stop over the last 0.7 s. The stops are sent 1.2 s early. If news comes late the light glides from where it is drawn; it never jumps. A client adds half its ping to its copy of the server clock.
- **`BP_MG_HeyPresto_GM`** judges 50 times a second at one moment in the past, old enough that the news of every loose ball has arrived (the bump referee's `BmpAge`, 0.25 s at most), from the referee's own history of each ball. The host's ball and a ball 150 ms away are measured alike: at 150 ms the host counted a client's ball as in no later than that client saw it (24 December 2026, few samples). When there is no news of a ball for that moment, as after a hitch on the host, it keeps the light it was in: only a ball seen outside has left, and one that isn't there. Moving lights are never judged.
- **No ball in play is ever moved by hand.** A set ball is rolled to the middle by its own machine with ordinary movement input, and the host skips launches on it (`bSet`, `BP_HP_Ball.LchServerLaunch`). A ball that fell comes back as a new ball at the return spot furthest from the others; a set one in its own light (`PlaceHome`: the middle, or the roomiest of six places 60 cm round it when a ball is near). From a return spot it would roll straight to its light, and in 8 to 14% of cases that line crosses the water, so it could have fallen in again and again. `PlaceBall` then sets the new ball falling: it is made at a start spot, and if a ball stands there the engine throws the new one off its head on its next move, after it has been put in its light (`JumpOff`, about 700 cm/s).
- **Ties:** first in goes by time, true ties by lot. List order, ball number and being the host decide nothing.
- **Elimination** is the shared `BP_MGModule_Elimination`; the Score and Timer modules are gone.
- **`M_HP_Spot`** (source: `Tools/hey_presto_spot.py`) draws every light: soft while it flies, walking dashes when open, a ring in the holder's colour, white stripes while it is fought over, a solid pool with a second ring when taken. It leaves out the water and the walls.

## HUD and sound

The pill under N LEFT says ROUND n, the meter is your own ring, and the status pill says WAIT FOR THE LIGHTS, GET IN A LIGHT!, HOLD IT!, KNOCK THEM OUT!, SET!, SAFE!, NO LIGHT! or WATCHING. The hum and the music play while the lights fly; the music drops when they stop. A tick for each light taken, a drum roll when one is left, applause when you are set, the trombone when you are out.

## Checks

`python Saved/playtest24/hey-presto/dslrun.py` runs the real graphs' rules without the editor. `Saved/playtest24/hey-presto/test_install.py` runs the installer against a stand-in for the editor. `Tools/mp_test/hey_presto_lights.py` plays it in the editor (every mode reports host against clients; `share` adds up several runs), `hey_presto_lights_trip.py` in a showdown and on the board.

Bots in an offline model: a game lasts 17 s with 2 players, 35 s with 4, 78 s with 8 and 121 s with 12. Where the lights stop explains 1 to 2% of who goes out with 2 or 12 players, 7 to 8% with 6 and 15 to 18% with 3. In the editor, three bots took 23 to 28 s.

## Controls

`BP_HP_PC` class defaults: `maxRollSpeed` 750, no jump (`bCanJump` off, Richard, 25 December 2026), boost on (cooldown 2.5 s, refused while you are set). The camera is fixed (`ChooseView`).

## Arena

**As built, 23 December 2026, tested by script only (one and two players, no lag).** This replaces the 36 m design below.

- The stage is 20 x 13 m for every player count, with a bowed front, cut back corners, a water pit 1 m down and two octagonal trapdoors.
- Every size is in `Tools/hey_presto_layout.json`. Rebuild the map with `Tools/hey_presto_build.py`; it leaves the outliner folder `Stage/Game` to the rules.
- Names, tags and sizes for the rules are in `Saved/new_games/hey-presto/environment/handover.md`. The comparison with the concept is `compare-engine.png` beside it.
- Wings to 28 m exist as an option, seen only in Blender.

The unused design for a 36 m stage and its asset list are in the old document (`Saved/playtest24/hey-presto/backup/hey-presto-doc-before.md`).

## Art

The theatre is imported by `Tools/hey_presto_set_import.py`, the wand, sounds and icon by `Tools/hey_presto_import.py`, and the map is built by `Tools/hey_presto_build.py`. The lights (`Tools/hey_presto_spot.py`) and the puff (`Tools/hey_presto_fx.py`) are drawn live.

## Playtest notes

**No jumping, 25 December 2026, tested by script only (host and one client, no lag).** At Richard's request. The jump key does nothing, and the HUD and briefing show only Move and Boost. Nothing needed a jump: the stage is flat, and a ball that falls in comes back by itself (1.5 s in the test). `Tools/mp_test/hey_presto_nojump.py`. One showdown round and one board round of this version also passed, host and one client, no lag.

**Install, 24 December 2026, quick check by script only, long tests pending.** `Tools/mp_test/hey_presto_lights.py`, results in `Saved/playtest24/hey-presto/tests/`.

- **Three windows, whole games and a second game, at 0 and 150 ms:** two lights then one, one ball out each round, one winner, the same places on every machine. The lights stood in the same place on every machine (0 cm apart once stopped).
- **A straight fight (host and one client, 0 and 150 ms):** first in holds, the ring slows with a rival in the light, a boost takes the light, the winner is set and can't be launched or boost.
- **A set ball that is lost comes back in its light,** client's and host's, at 0 and 150 ms. At first it was sometimes thrown 3 m out of it; fixed (see `PlaceBall` above).
- **Leaving the map in every step:** no script errors, after one missing check in `BP_HP_PC.ReadMe` was added.
- **Open: at 150 ms one way a player's own ball jumps in a fight,** 1.7 to 5.4 m at worst, about 100 correction lines in two games. The two worst were a boost at a rival that hit on one machine and missed on the other. With no lag the worst was 23 cm. Rounds and rings still agreed.
- **Speeds:** the lights fly at up to 16 m/s, cross to their stop at up to 35 m/s and glide to a new round's start faster than that. In fast flight two machines can draw a light up to about 1.5 m apart, because a client's clock is up to 0.1 s out.
- **Not run:** 12 balls, joiners and leavers, both in the water, fairness by machine over many rounds. Commands: `Saved/playtest24/hey-presto/pending-tests.md`. Sounds and feel are unheard and unplayed.

**Theatre, 23 December 2026, tested by script only.** The set matches the concept closely; the water, trapdoors and side ropes are additions. All 12 lobby ball colours read on the boards and the runner; brown on the boards is the weakest. One ball pushed at 17 places round the walls never stuck or got out.

## First version, scrapped 24 December 2026

Pairs of balls swapped places and speed every few seconds. Richard asked for something completely different after playing it. Balls moved between machines also stepped on screen: all six jump limits failed (3 of 150 swaps at 50 ms, 55 of 183 at 150 ms). The old document, graphs and assets are in `Saved/playtest24/hey-presto/backup/`; what was learned is in [networking](../unreal/networking.md#movement-and-bouncing). The old swap tests and tools (`Tools/mp_test/hey_presto.py`, `hey_presto_trip.py`, `Tools/hud/games/hey_presto.py`, `presto_checks.py`) and `M_HP_Trail` no longer fit the game and are kept until Richard says.
