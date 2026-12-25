# Gate Crashers

**Status:** rules redone 25 December 2026 after Richard's playtest: gates from one side, small shaped holes, last ball wins. Quick check by script only (host and one client), long tests pending. Since the same evening a missed gate pushes you instead of throwing you, tested by script only (host and one client, 0 and 75 ms each way). The push is not hand-played yet. The game before that (places, numbers over openings, gold gates, points, random ends) is gone; what it taught is in [older lessons](#older-lessons).

## At a glance

| | |
|---|---|
| Pitch | Gates full of small holes sweep down a castle bridge. Miss and you are pushed along until you find a hole, or run out of bridge |
| Three words | Find a hole |
| Format | Free-for-all, last ball wins |
| Length | About 60 to 90 s. Gate 13 shows at 67 s |
| Players | 2 to 12 |
| Modules | Elimination |
| Folder | `Content/BallMania/Minigames/GateCrashers` |
| Theme | A short castle drawbridge over a green moat, castle at one end and barbican at the other |

## Rules

1. Every gate comes from the castle (+X) and sweeps to the barbican. It is a timber wall as wide as the bridge with one to six holes in it.
2. **Yellow holes** stand on the deck: arch, square, triangle, house, half moon. Roll through.
3. **Blue holes** hang: circle, star, heart, diamond, hexagon, plus. Jump through.
4. Any number of balls may use the same hole. Bumping is what makes that hard.
5. Miss a hole and the wood pushes you along the bridge. You can still roll sideways and jump, and the moment your ball is inside a hole you are through.
6. Whoever is still in front of the gate when it reaches the barbican goes in the moat and is out. Everybody who fails the same gate shares the place. If nobody left gets through, they all come back ("NOBODY MADE IT!"), at most twice a round. After that they share the place, and the dice settle it.
7. A ball that falls in the water before the gate reaches the end has failed it. In between two gates it has failed the next one.
8. The last ball in wins, even if it is the only one that got through. Whoever is still in after gate 30 shares the win.
9. Every gate is harder: faster, less warning, fewer and smaller holes, more to jump for, and from gate eight they slide sideways.

"FASTER!" and the other shouts name what has just changed. "ONLY ONE HOLE!" the first time there is only one.

## Tuning

One entry for each gate in class-default arrays on `BP_MG_GateCrashers_GM`; the last entry goes on. Speeds in cm/s, times in seconds, sizes in cm (half the width a ball has to play with).

| Gate | Speed | Warning | Gap | Holes, 2 to 6 / 7 to 12 | Hole size | Share to jump | Slide |
|---|---|---|---|---|---|---|---|
| 1 | 730 | 1.60 | 2.2 | 4 / 6 | 52 | 0% | no |
| 2 | 800 | 1.55 | 2.1 | 4 / 6 | 52 | 30% | no |
| 3 | 870 | 1.50 | 2.0 | 3 / 5 | 50 | 30% | no |
| 4 | 940 | 1.45 | 1.9 | 3 / 5 | 48 | 35% | no |
| 5 | 1010 | 1.40 | 1.9 | 3 / 4 | 46 | 40% | no |
| 6 | 1080 | 1.35 | 1.8 | 2 / 4 | 45 | 45% | no |
| 7 | 1150 | 1.30 | 1.7 | 2 / 4 | 43 | 50% | no |
| 8 | 1220 | 1.20 | 1.6 | 2 / 3 | 42 | 50% | 60 |
| 9 | 1290 | 1.15 | 1.6 | 2 / 3 | 40 | 50% | 80 |
| 10 | 1360 | 1.10 | 1.5 | 1 / 3 | 38 | 50% | 100 |
| 11 | 1430 | 1.05 | 1.5 | 1 / 2 | 36 | 55% | 120 |
| 12 on | 1500 | 1.00 | 1.5 | 1 / 2 | 34 | 55% | 140 |

`HolesNarrow`, `HolesWide`, `HoleSizes`, `JumpShares`, `Speeds`, `Warnings`, `Gaps`, `SlideSpeeds`, `Shouts`. Others: `FirstGateAt` 3 s, `FitMargin` 15 cm (how far the ball's middle must be inside the outline; the ball is 25), `SizeJitter` 10%, `SlideReach` 110 cm at most, `AllBackLimit` 2, `AllBackPause` 2.2 s, `LastGate` 30, `SettleWait` 1.9 s (longest wait for a splash after the crash at the end), `WordWait` 0.5 s, `SlipMost` 300 cm, `CrashOut` 0.

On `BP_GC_Ball`: `Standoff` 55 cm, `EndRoom` 50 cm, `ShoveShare` 0.3, `ShoveRate` 500 cm/s, `TrustReach` 500 cm.

- **Easier or harder?** `HoleSizes` and `FitMargin` first. Then `Speeds`.
- **Change the numbers in `Tools/gate_crashers_shapes.py`**, run it (it checks by arithmetic that every gate can be reached from anywhere at 650 cm/s, that holes never touch and that the top of a jump fits every hanging hole), then `python Saved/playtest25b/gate-crashers/install.py numbers`, which writes and saves them. Don't use the older installer in `Saved/playtest25`: it would undo the push. A quick try in the class defaults is fine too, but copy it back into the file.
- **Last chance too short late on?** Lower the last entries of `Speeds`. By arithmetic, at gate 12 a ball in the middle is pushed for 0.80 s: enough for about 150 cm from rest, or a jump with 0.07 s to spare.
- Tightest gate: 12 on the wide bridge needs 1.36 s of the 1.80 s given.

## Shapes: one source

`Tools/gate_crashers_shapes.py` holds the outline of every shape. Three things are made from it and must never be changed on their own:

- `OutlineY`, `OutlineZ`, `FirstPoint` and `HalfWidths` on `BP_GC_Frame`, which every ball and the host judge with (the copies on the game mode judge nothing);
- the hole mask in `M_GC_Gate`, which cuts the drawn wall;
- one rim mesh per shape, from `Tools/blender/assets/gate_crashers_shapes_kit.py`.

A new shape: add it to `FLOOR` or `AIR`, run the file, rebuild the rims, run the installer. Yellow or blue follows from the list it is in.

## How a gate works

- **Layout, on the host:** `MakeGate` deals shapes (none twice before every one of its kind is used), sizes them, and splits the free room at random but never so that a hole is out of reach. `Holes` (across, up, size), `Shapes`, `Speed`, `ShowAt`, `ShowLead`, `SlideReach` and `SlideSpeed` replicate on `BP_GC_Frame`, 0.3 s before the gate shows.
- **Place and slide:** `PlaneAt(time)` and `SlideAt(time)` on the frame. Every machine draws, pushes and judges with them. Clients add half their ping (`GateNow`).
- **Drawing:** one wall mesh, narrow or wide. Its three material instances are made on each machine and get `Hole0` to `Hole5` and `Slide` as parameters. No collision at all.
- **The push:** `BP_GC_Ball` places itself 55 cm in front of the gate's middle inside its own move (`OnCharacterMovementUpdated`), by the shared clock. No launch. Speed along the bridge is 0 while pushed and on slipping through; sideways and up are the player's. Everybody else's ball on your screen is put at the wood by the same clock.
- **Judging:** the ball's own machine tests its middle against the outlines (`FindHole` on the frame) and sends one message a gate (`Server_GateWord`). The host repeats the test at the same place and moment. At the end it waits up to 0.5 s for each ball's word. A refused slip counts in `SlipRefused`. The host takes the player's own place while the gate is near (`TrustUntil`), so corrections say nothing about the push.
- **Balls on the wood** don't block or bump. Each machine moves its own ball out of an overlap, so you can shove a rival along the wood.
- **Settling:** at the barbican `EndGate` throws whoever is left into the moat. `GateDone` waits for the splashes, then `Settle` puts them out or brings them all back. `HoldNext` holds the next gate back if a splash outlasts the gap.
- **See-through window:** the shared driver knows one opening a mesh, so each screen moves the opening to the hole nearest its own line of sight (`PlaceOpening`).

## Arena

Units are cm from the middle of the deck (z 2000). Bridge 2400 long (x -1200 to 1200), 800 wide for 2 to 6 players and 1200 for 7 to 12. Gate 500 tall. Castle and blue towers at +X, barbican and red towers at -X. Water 500 below. Balls start in three rows round the middle and come back near x -80.

`Tools/gate_crashers_layout.py` places the scenery (`END` 1200, `MOAT` 1400), `Tools/gate_crashers_build.py` rebuilds the map. After moving scenery, `blender --background --python Tools/blender/preview_gate_crashers.py -- ground map` refreshes the ground heights and draws the bridge from above.

## HUD and sound

Shared [HUD frame](../minigame-framework.md#hud-frame): a meter to the next gate tagged "GATE n". Your own alerts: THROUGH!, or MISSED! when you are out. While pushed, FIND A HOLE! shows for the first 0.9 s only, and JUMP! stands beside your ball while the hole ahead hangs: a lasting alert covered the hanging holes. A soft thump at the first touch; the crash and the shake come only when you are out. The GATE COMING arrow shows only if you look more than 50 degrees away. Fanfare when a gate shows, grind that rises in pitch with the speed, chime, crash, splash. The second tune starts at gate eight.

## Playtest notes

### The gate pushes, 25 December 2026

Richard: "instead of bounching your ball if you miuss the hole, can it just push you so that you can still clutch up and get through before the end".

- **Checked, host and one client:** `gate_crashers_push.py` at 0 and 75 ms each way: both pushed and then rolled through, the client carried about 2 m and then jumped through a hanging hole, a ball that never moves out only at the barbican, the same places on both machines, no slip refused, no script errors. `gate_crashers_push_feel.py` at 75 ms, every frame of both windows: a pushed ball was exactly in its place in front of the wood, never stepped back, and had no speed along the bridge on release. That includes 1500 cm/s and boosting into the wood. A slip 1.5 to 2 m before the end counted. Two balls caught in line come apart sideways and both got through one hole.
- **Checked once at 75 ms:** nobody through three times: all back twice, then a shared first place.
- **Showdown and board, one round of each, host and one client, no lag:** both balls pushed by gate one at once, the client rolls through late, the idle host is out at the barbican, places and pay right, no script errors.
- **By offline run of the rules' own text only:** a second round, a leaver, a joiner, a ball in the water early, three balls in one place.
- **Learned:**
  - Place a pushed ball by the shared clock inside its own move instead of launching it.
  - Two overlapping balls must compare places from the same moment, or with lag both think they are ahead and slide off together. Hold the chosen side for a moment (0.3 s): chosen anew every frame, balls in one line shook by about 12 cm a frame.
  - Give way slowly (`ShoveShare` 0.3). At 0.7 each ball had cleared the overlap before the other machine saw it, so nobody could shove an idle ball away from a hole.
  - Two balls a test puts in exactly one place throw each other. Stand them in line instead.
- **Not checked:** more than two real players, the wide bridge, more lag than 75 ms each way, hand play, how the thump sounds.
- **For Richard:** is the last chance long enough at the fast gates?

Files: `Saved/playtest25b/gate-crashers/` (plan, installer, backup). `gate_crashers.py`, `gate_crashers_climb.py` and `gate_crashers_shapes.py` in `Tools/mp_test` test the earlier version, where the wood threw you at once, and haven't been run on this one.

### Shaped holes, 25 December 2026

Richard: "I think we should have gates coming from only 1 side, the gate has a bunch of small shapes which players have to go through, if they dont get through they are eliminated, last one standing wins with it getting progressively harder, multiple players can go through the same shapes, it just might be difficult". Later: "we could make the bridge smaller so its less time to think about it, plus make the gates speed up as the game goes on".

- **Checked:** `gate_crashers_shapes.py` and `gate_crashers_climb.py`, host and one client, no script errors. Two balls share one hole; both jump through hanging holes; a ball in front of the wood is out and the other wins, with the same places on both machines. The first twelve gates as the game deals them, 730 to 1500 cm/s, show the same holes on both machines, slide within 0.5 cm of each other, and let through every ball held in a hole. Everybody missing: all back at gates 13 and 14, then a shared first place and the dice at gate 15. The view from the far end of the bridge is clear.
- **In tests:** for a tick after a gate is dealt, `PlaneX` is still where the last gate ended, so wait until it is back in the castle before waiting for it to come near. The judging uses `PlaneAt` and isn't affected.
- **Not checked:** lag, more than two players, the wide bridge in play, showdowns, the board, somebody leaving or joining mid-round in the engine, balance, hand play. By offline run of the rules' own text: shared places, everybody failing three times, falling between gates, the gate 30 cap, a joiner, a leaver and a second round.
- **For Richard:** is the first gate easy enough, do two or more players really fight over a hole, and does the round end between 60 and 90 s?

Files: `Saved/playtest25/gate-crashers/` (plan, installer, previews).

## Older lessons

From the versions of 22 to 24 December 2026, still true:

- **A crash must end in the water.** A ball beside the parapet can catch on it, so a crash throws hard sideways (`CrashSide` 1050) and a stuck ball is sunk after 2.3 s.
- **Time every machine by the host's clock.** A client's own copy runs one trip late and looks punctual when it is late.
- **`GateTick` outlives the map** when the host leaves. `CheckGate` stops it when the frame has gone.
- **What shows through a hole must be pale and plain.** Court and gravel glow a little so shade never makes a hole dark.
- **The play camera sees only about 10 degrees above level.** Landmarks go beside the gate, not above it.
- **Judge light in a play capture.** Editor captures miss the sky light.
- **Bots that know a rule hide its flaws.** Let test players act only on what their own screen shows.
- **Twelve balls on one computer say nothing about corrections.** That needs real machines.
