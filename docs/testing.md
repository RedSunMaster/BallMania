# Testing alone: dev mode

How Richard can test the game by himself. Built on 17 December 2026 and tested by script with a host and two test players; **Richard has not used it by hand yet**. Each ticket on the board has a "How to test" section that uses it. Testing by script is in [minigame-framework.md](minigame-framework.md#testing-by-script).

## Starting

1. In the editor, open the Play button's menu, then Multiplayer Options. Set **Number of Players** to 2, 3 or 4 and **Net Mode** to Play As Listen Server. (`Tools/dev_play.py` does the same: `dev_play.players(4)`.)
2. Open any minigame map, or `Lobby/Lobby`, and press Play. The first window is the host: play in that one. The others are test players.
3. Press **F6** in the host window for the dev menu.

One player is enough for anything that doesn't need other balls: leave Number of Players at 1.

F6 works in the lobby and in every minigame map. It doesn't work in the main menu, or in a map whose game mode isn't a minigame's (the art kit gallery).

Dev mode exists only in Play In Editor, or in a game started with `-dev` on the command line. A normal build never shows it.

## The dev menu

Arrow keys move and change, Enter runs the row, F6 closes. The ball keeps rolling with WASD while it is open, and the mouse isn't used. Left on a sub-page goes back.

| Row | What it does |
|---|---|
| PLAY A GAME | Lists every enabled minigame, and each Cookie Dash course by name. Takes everyone there in free play: the game repeats until you leave |
| SHOWDOWN OF 3 GAMES | Starts a real showdown of three random games, then returns to the lobby |
| FIRST TO 20 COOKIES | Starts a first-to-20 match, then returns to the lobby |
| BOARD RACE OF 3 ROUNDS | Starts a Magma Foundry board race (first to the temple) of three rounds, with a minigame between rounds, then returns to the lobby |
| COOKIE JAR BOARD OF 3 ROUNDS | The same in the cookie jar mode (`BoardMode` 1): shards, jars and the mine cart. See [board-game.md](board-game.md#two-modes) |
| BACK TO THE LOBBY | Ends any match and takes everyone to the lobby |
| HOLD THE START | ON: no game leaves its waiting phase until you pick SKIP THE WAIT, so there is time to set a test up. It applies to every round and to the lobby, and is remembered between Play sessions (saved with the volume settings). The host sees "START HELD" on the right while it waits |
| SKIP THE WAIT | Skips the wait for players, then the countdown (press it twice). In the lobby it starts the match the host menu has set up |
| END THE ROUND NOW | Finishes the game with the standings as they are, so the results card, payout and next round can be checked quickly |
| CLOCK TO 10 SECONDS | Cuts a timed game's clock to 10 s |
| KNOCK OUT A TEST PLAYER | Treats one other player as having fallen: out in elimination games, respawned in the rest |
| KNOCK ME OUT | The same for you, to see the spectator camera |
| TEST PLAYERS | STAND STILL, WANDER, CHASE (the nearest ball) or RUN AWAY (from it). See below |
| LAG | 0, 60 or 150 ms added to what every machine sends |
| GAME SPEED | Normal, double or half |
| BIG ARENA | ALWAYS opens the big version of an arena that grows with players (Zombie Tag's large plot) from the next round, whatever the player count |
| INFO | A panel on the right: host or client, phase, players, your speed and top speed, slipstream and downhill charge, ping and frame rate |
| SOUND TEST | Plays any sound or music track in `Content/BallMania/Audio` on its own |
| FREE CAMERA | Detaches the camera to fly around; pick it again to return |

A test-player window has F6 too, with only INFO, SOUND TEST and FREE CAMERA: use INFO there to read a client's ping and speed.

The settings stay through map changes until Play stops.

## Test players

The other Play In Editor windows are real network clients, so anything they do is a true online test. With TEST PLAYERS set, each one presses its own move, jump and boost inputs, so a game's own controls run as they would for a person: Sumo test players boost, pins only slide sideways.

- They turn back from edges and away from walls they are stuck on, so they stay in an arena for a while. They still fall off, get caught and lose.
- They don't understand any game: they won't follow a race course, pass the bomb on purpose or dodge. They are bodies to bump, chase, tag and count.
- They don't ready up. In the lobby, use SKIP THE WAIT, or hold Enter.
- To drive one yourself, set STAND STILL and click its window.

## Multiplayer scenarios by script

`Tools/mp_test` plays scripted scenarios in real network sessions (a listen server plus client windows), from a terminal, with the editor open:

    python Tools/mp_test/run.py Tools/mp_test/pvb_round.py

- `run.py` sends a scenario to the editor's Python with `helpers.py` in front of it and prints what the scenario's last line returns.
- `helpers.py`: start and stop Play In Editor with N windows, press keys on any machine's own player (`key`, `kick`), screenshot what a player sees (`shot`, saved to `Saved/MpTest`), add lag (`set_lag`), and for Pins vs Balls wait for the next live run, steer a ball at a pin and record every callout.
- `pvb_round.py`: a whole Pins vs Balls round with three players, one scenario per run (the only pin dodging, a pin walking into a gutter, a pin walking off the back edge, a chain knock). It returns roles, each pin's camera facing, every callout, points before and after, and where everyone ended.
- `pvb_lag.py`: one run at a set lag, marked in the log so the server's movement corrections can be counted.
- `board_turns.py` and `board_paths.py`: the board game with a host and a client: turns and dice, then a yellow boost, a fork chosen from the client and the ending. See [board-game.md](board-game.md#testing).
- `board_minigame.py`: three players, two board rounds with the minigame between them; checks the order it sets and the pieces restored. Set `MODE` (0 race, 1 cookie jars) and `JARS` at the top; it calls the Game Instance's `SetBoardMode`. `board_leave.py`: a client leaves on its turn and rejoins.
- `board_jars.py`: the cookie jar mode and the new spaces with a host and a client: the jar placed away from the start, opened from the host, skipped from the client, the mine-cart ride from the temple to the start, swap, eruption, chance, red, a lava chute in a race, and the last jar winning. It uses the game mode's dev events `DevMode`, `DevJar`, `DevPurse` and `DevPlace`. See [board-game.md](board-game.md#testing).

Lessons from writing it (18 December 2026):

- Runs keep going between scripts, so a scenario must wait for a run and act on it in one script; several "missing" runs were just played out while the next script was being sent.
- With HOLD THE START saved on, call `StartMatch` then `StartRound` on the game mode to release the round. `StartMatch` alone waits on the held countdown; `StartRound` alone leaves the ready check's "Press R" strip on screen through the round.
- Seamless travel passes through the `Transition` map; a scenario that waits for the next map must skip it.
- `ApplyInput` key presses don't reach Slate menus such as the host menu; use `WidgetExecutor.WidgetExecutorSubsystem.PressKey`.
- A character's `Frozen` can't be set from Python. To keep balls out of the way, move them back to the start every 0.05 s.
- A callout that arrives in the same frame as another one is never seen: `Rec` counts how many were sent between two reads.
- Movement corrections are only logged while `p.NetShowCorrections 1` is set, so count them with it on at 0 ms as well, for a baseline.

## What it can't do

- **Feel and fun.** Speeds, knockback and round length can be judged alone, but whether a game is fun with a full lobby needs real players.
- **Steam.** Join codes, invites, Steam names and real internet lag need two machines with two Steam accounts.
- **More than about four players.** Each window costs memory and frame rate. BIG ARENA covers arenas that grow with the player count.
- **A gamepad on a test player**, and split screen.
- **A player leaving mid-game** has no row: close a test-player window instead, or run `disconnect` on it from a script (`board_leave.py`).

## How it is built

- `UI/WBP_DevMenu`: the menu, the info panel and every action. Rows are rebuilt from two arrays (`Labels`, `Ids`) after each key press; `Run` holds the actions.
- `BP_Minigame_PC`: `DevTick` (F6, creates the menu, applies lag and game speed) and `DevDrive` (a test player's inputs, sent through Enhanced Input's `InjectInputVectorForAction`). `bDevOn` is set in `BeginPlay` from the map name's `UEDPIE` prefix or `-dev`. In Play In Editor the host also sets `net.AllowPIESeamlessTravel 1`, so it no longer has to be typed.
- `BP_BallMania_GI`: `DevAuto`, `DevLag`, `DevBig`, `DevSpeed`, `bDevMenu`, `bDevInfo`, so the choices survive map changes. The host's controller copies the first three to the same-named replicated variables on `BP_Minigame_GS` every tick, which is how clients learn them.
- `BP_ArenaExtension` and Zombie Tag's game mode treat `DevBig` as "enough players".
- HOLD THE START: `bDevHold` on `BP_SettingsSave`. `BP_Minigame_GM.CountdownStep` calls `DevCheck` and does nothing while it is on, until SKIP THE WAIT sets `bDevGo` on the game instance (cleared again by `DevReset` at every `BeginPlay` and `NewRound`). It is ignored unless the host's controller set `bDevAllowed`, so a saved setting can't hold a normal build.
- To add a row: add it in `Build` with a new id, and handle the id in `Run`. A game-specific action (give me the bomb, make me the zombie) would go the same way; none exist yet.

## Tested

By script on 17 December 2026 in Play In Editor, host plus two test players: every row; test players roaming Zombie Tag, Sumo (dashing, staying on the ring) and the lobby; lag and game speed reaching all three machines; BIG ARENA opening Zombie Tag's large plot with three players; PLAY A GAME to Sumo, Cookie Crumble, Hot Bomb and Pins vs Balls with the settings kept; a first-to-20 match that ended and returned to the lobby (the first-to rules had never been run before); a showdown starting; BACK TO THE LOBBY mid-match; a client's short menu. HOLD THE START: a game held from the first frame of a new Play session, released by SKIP THE WAIT, and the next round held again (one player).

Not tested: by hand; the sounds from SOUND TEST by ear; `-dev` in a packaged build; four or more windows; FREE CAMERA.
