# Lobby

**Status, 15 December 2026: built, except per-game settings.** Tested by script in Play In Editor with two players. Not played by hand, and **nothing involving Steam has been tried**. It builds on the [minigame framework](minigame-framework.md).

## What Richard asked for

- Hosting loads a lobby map where players roll around and mess about.
- The host invites with a key, or reads out a join code shown on screen.
- Players ready up in the lobby; the host can force start.
- Each minigame opens on a briefing screen. With the ready check off (the default) the host holds start to begin; with it on, players ready up, a timer auto-readies them and the host can still force start.
- Everyone sees who is and isn't ready: a 2D picture of each player's ball, with or without a tick. Balls are customised at the Customise station ([Customise](customise.md)).
- Game mode and settings are chosen in the lobby, in an easy menu. Only the host can change them; everyone else can look (26 December 2026).
- Use Steam.

## Flow

```
Menu -> Lobby map -> (host starts) -> Minigame ready check -> countdown -> play -> results
             ^                                ^                                     |
             |                                +------ next game in a showdown ------+
             +------------------------ match over ----------------------------------+
```

Play solo opens the same lobby offline, so there is one flow.

### Local seats

Checked in the live Blueprints on 21 December 2026. `BP_Lobby_GM.ReceiveBeginPlay` calls its parent, which calls `BP_Base_GM.ReceiveBeginPlay`. Only in standalone play does that base call `CreatePlayer` for IDs 1 through `localPlayers - 1`. Both the base and the lobby default to one seat. The project uses horizontal two-way split and no gamepad ID offset.

No second-pad join or leave action was found in the online lobby, menu or BallSession. Hosting, joining by code and readying an existing player do not allocate a second local user. Networked split tests currently add a seat by script on the machine under test. A second PIE window represents another machine.

The standalone two-seat startup reproduced the same early widget failure as a scripted host join. A local controller can run BeginPlay before its LocalPlayer attaches. `BP_Lobby_PC.UpdateKeys` now installs the lobby overlay after the parent has attached the shared layers. Setup, customise and pause belong to the opening player's pane. Menu focus follows that user. In split play customise leaves the other pane's balls visible and uses Game and UI input.

Script checks passed for ready and unready, host guest removal and rejoin, and two simultaneous pause menus. The [native game-mode parent](unreal/networking.md#local-players-on-a-remote-client) keeps a remote guest connected across map changes. On a remote client, forcing `RemovePlayer` took away the pane but left the guest on the server roster. A server-approved leave path is still needed. See [split-screen testing](testing.md#split-screen-tests).

## Ready rules

| | Lobby | Minigame ready check |
|---|---|---|
| Ready | Press to toggle | Off by default: nobody presses anything. With a check on, press to toggle |
| Timer | None | Off by default. The host can set a check of 10, 15 or 30 s |
| Starts when | Everyone is ready (3 s countdown, cancelled if anyone unreadies) and the chosen game has enough players | Everyone has arrived. With a check on: everyone is ready, or the clock runs out |
| Host | Hold to force start | Hold to force start |

- Changing a setting clears everyone's ready, also a game picked in the catalogue. Selecting what is already chosen doesn't.
- **Too few players (26 December 2026, tested by script only):** in ONE GAME, with 2 or more players but fewer than the chosen game's `MinPlayers`, nothing starts: no countdown, and START NOW does nothing. The card says NEEDS 3 PLAYERS. Before, a random game that fitted was started instead. One player alone may still start any game. The rule is `BP_Lobby_GM.MissingPlayers`; the other modes are unchanged.
- A minigame waits up to 10 s for players still loading, and at least 3 s when opened without the lobby (Play In Editor). Players see "Waiting for everyone to arrive".
- Players disliked readying up twice (lobby, then the game), so from 16 December 2026 the minigame ready check is off unless the host turns it on (`ReadySeconds` 0 on `BP_BallMania_GI`; `bReadyCheck` on the game state tells the HUD). The how-to card still shows during the intro countdown. From 21 December 2026 a game with the ready check off no longer starts by itself: it waits on the [briefing screen](ui-concepts/pre-minigame/README.md#first-unreal-pass--21-december-2026) until the host holds start (Enter or the pad's left face button, 0.8 s). Tested by script only.
- The host is the server. If the host quits, everyone is disconnected.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Ready / unready | R | Top face button |
| Game settings (guests can only look) | Tab | View button |
| Invite friends | I | D-pad up |
| Show or hide the join code | H | D-pad down |
| Force start (host, hold 0.8 s) | Enter | Left face button |
| Use a station (on its pad) | E | R1 (right shoulder) |
| Boost | Left Shift | Right face button |

Boost works in the lobby since 25 December 2026 (Richard), with the shared boost settings (about 1000 cm/s from a top speed of 500). `bCanBoost` is on for `BP_Lobby_PC`, and its `CanUseBoost` refuses while the pause menu, the host menu or customise is open. Tested by script only, host and one client: `Tools/mp_test/lobby_boost.py`.

## Stations

Added 16 December 2026, after Among Us's lobby: things in the world you roll up to, instead of only menu keys. Two stand at the island's edge either side of the way to the parkour, facing the spawn ring.

| Station | Colour | Use |
|---|---|---|
| Game settings | Pink | Opens the [game settings](#game-settings-screen) (same as Tab); use again to close them. A guest can only look |
| Customise | Lilac, a paint palette (`SM_Station_Palette`) spinning over the pad | Opens the customise menu: the ball floats up and you change its colours, pattern, hat, face, face extra and boost trail. See [Customise](customise.md) |

- **Look:** a frosted kit disc pad under a kit checkpoint arch, in the station's colour, with a sticker sign floating over the pad showing its name.
- **Highlight:** while your ball is on the pad (within `Radius`, 190, of its centre and 250 in height), the pad and the arch's stripes turn gold, the sign's name grows, and the second button of the [bottom strip](#party-card) becomes the E key and GAME SETTINGS or CUSTOMISE. The sign slides along to stay left of the party card, and fades when its pad is off the picture (`WBP_StationPrompt.SlideIn`). Its old key card stays hidden. Only your own screen shows it.
- **How:** `BP_Lobby_PC.UpdateStations` finds the nearest station each frame and calls its `Focus` (prompt token and action); the station stays lit while that keeps coming (0.15 s). `UseStation` acts on E / R1. The token is `{interact}`, drawn by the sign's `KeyLine` (see [Key and button prompts](unreal/conventions-and-resources.md#key-and-button-prompts)).
- **Collision:** a ball loses its collision with other balls while its player is customising (`bCustomising`, set by the host), so nobody can knock it about. The host menu doesn't do this yet.
- **Tested** by script in Play In Editor with one player: the highlight, E opening and closing the host menu, and (17 December 2026) the customise menu with one player and with a client. The gamepad icon was seen by script on 17 December 2026 (a scripted stick push), not with a real pad. 26 December 2026, by script: the settings pad on host and client. Not tried: using a station from a gamepad, split screen (two players on two pads share one screen-space sign each).

## Game settings screen

Rebuilt 26 December 2026 from the approved pictures in `Saved/LobbyUI/a2/` (`3_settings.png` and `s_*.png`), in the look of the [party card](#party-card). Tested by script only: host and one client, no lag. It is the Setup part of `Lobby/WBP_HostMenu`; the minigame catalogue in the same widget is unchanged. Everyone can open it. The host changes things, a guest only looks.

- **Left:** the five modes (`LobbyMode` 0 to 4). The chosen one is blue with a tick.
- **Right:** always the chosen mode: its rule in one line, the board's name for the two board modes, then its settings in this order.

| Mode | Length | Cookies to win | Ready check | Minigames |
|---|---|---|---|---|
| ONE GAME | | | OFF, 10, 15, 30 SEC | PICK A GAME, with the game's picture |
| SHOWDOWN | GAMES 5, 10, 25 | | same | PICK GAMES, with a few pictures and +10 for the rest |
| FIRST TO COOKIES | COOKIES TO WIN 30, 50, 100 | | same | same |
| BOARD RACE | ROUNDS 6, 9, 12 | | same | same |
| COOKIE GRAB | ROUNDS 6, 9, 12, NO LIMIT | 2, 3, 4, 5, NO LIMIT | same | same, in one low row |

- **Focus never changes anything.** The yellow rim is where you are, blue with a tick is what counts, and only select changes it. Selecting the value that already counts does nothing and clears nobody's ready. Until 26 December 2026 moving through the modes picked each one, and Q, E and the shoulder buttons switched modes; now those do nothing here.
- **Moving:** the focus starts on the chosen mode and stays there when another mode is selected. Right goes into the settings, on the value that counts. Up and down go from row to row, again to the value that counts. Left from a row's first value goes back to the chosen mode. Down from the last mode, or from PICK GAMES, reaches DONE.
- **DONE, B or Escape** closes the screen from anywhere. In the catalogue, B goes back to the settings.
- **Rounds and cookies can't both be NO LIMIT.** When the second is picked, the tick for rounds moves to 12. BOARD RACE and COOKIE GRAB each remember their own rounds (`RaceRounds`, default 9, and `JarRounds`, default 12; `BoardRounds` is the one in use).
- **Every real change clears everyone's ready at once,** also a game picked or switched off in the catalogue (`Announce`). Before, that only happened on leaving the catalogue with B or DONE, so closing the whole menu from there changed the game and left everybody ready.
- **A guest's view:** Tab, the View button or the GAME SETTINGS pad opens it. A blue pill says who the host is, the values that count are blue, the rest is flat grey, and the only button is BACK. It follows the host's changes while it is open. The values come from `BP_Lobby_GS`: mode, length, cookies, ready check, how many minigames are on and the first ten of them.
- **NO GAME YET** is built, but hardly ever shows: opening the screen or a mode change already picks a first game.
- **Starting a match:** `BP_Lobby_GM.StartMatch` sets the Game Instance's `BoardMode` (0 race, 1 jars) from `LobbyMode` and passes the rounds (0 for no limit). For the boards see [board-game.md](board-game.md).

To change it: move things in the Designer, or edit `Tools/lobby/WBP_HostMenu.bp`, `WBP_SettingsChoice.bp` and `WBP_GameTile.bp` and run `python Tools/lobby_settings.py graphs`. `rebuild --force` lays the widgets out anew and loses changes made by hand. A mode button, a value and PICK GAMES are all `Lobby/UI/WBP_SettingsChoice` (`Kind` 0, 1, 2); a picture, +10 and ? are `WBP_GameTile`. `python Tools/mp_test/lobby_settings.py shots`, `keys`, `games`, `guest`, `mouse`, `focus` and `start --mode 0` to `4` take the pictures and checks, into `Saved/LobbyUI/ue/settings/`. `Tools/setup_menu.py` built the old screen: don't run it any more. The old layout is in git only.

Learned:

- `WBP_Pill` draws its shape 2 inside its own edge, so the padding between two pills is 4 smaller than the gap you see. Its shadow hangs below and takes no room.
- The page is laid out 1920 wide and shrinks as a whole on screens narrower than 16:9 (checked at 1280 x 800). Letting the columns get narrower instead pushed words out of their buttons.
- A widget that is itself a button for `WBP_MenuBase` needs `is_focusable` on its class defaults, and hands the focus on with `SetDesiredFocusWidget`.
- A menu that opens under a resting mouse gave its focus to whatever lay below. The pointer jumps when the game lets go of it, and when it comes back on the change from pad to keys, and `WBP_MenuBase` takes that for a mouse move. So the mouse doesn't count for 0.4 s after opening and 0.3 s after a key (`Age`). Other menus still have this.
- Click events are bound to a widget's class. Delete them before removing or swapping the widget, and write them again after.
- `lobby_settings.py graphs menu` rewrites the whole `WBP_HostMenu` graph and took about 11 minutes, `rebuild --force menu` 2 to 3. The editor doesn't answer meanwhile. Wait; don't close it.
- `WidgetFinder` needs about 3 s after `StartService`, and can give a widget's place from before the last layout change. Python's `get_cached_geometry` gave zeros.

## Pieces

| Piece | Job |
|---|---|
| `Lobby/Lobby`, `BP_Lobby_GM` (child of `BP_Minigame_GM`), `BP_Lobby_PC` | The lobby. It never finishes, so no cookies |
| `bReady` on `BP_Minigame_PS`, `ReadyLeft` on `BP_Minigame_GS`, `ReadyKeys` on `BP_Minigame_PC` | Ready state, shared by the lobby and every minigame |
| `Lobby/WBP_Ready`, `WBP_ReadyCard` | Ball portraits, ticks and prompt. In the lobby its bar and prompt are invisible, but it runs on: it makes the portraits |
| `Lobby/WBP_Lobby`, `WBP_HostMenu`, `WBP_GameToggle` | Holds the [party card](#party-card), strip and countdown title; [game settings](#game-settings-screen) and catalogue |
| `Lobby/UI/` | The widgets and materials of the party card and the game settings, and `BP_Lobby_GS` |
| `Lobby/BP_LobbyStation`, `WBP_StationPrompt` | Stations: pad, arch, prop and sign; `Kind` 0 settings, 1 customise; `Title`, `Colour`, `Radius` are set on each placed one |
| `Lobby/BP_BallStudio`, `M_UI_BallPortrait` | Photographs a ball of each colour off screen for the portraits, in its player's whole look (pattern, trim, hat). The shot is 512 × 640 (256 × 320 until 22 December 2026) with one framing for every hat; the material draws a dark disc and white ring at the bottom of a 120 × 150 card and the ball and hat over it with a white outline, so a hat breaks out above the ring. The mask comes from the base colour capture, where empty pixels are exactly black (it writes no alpha). Every edge (ball, hat, outline, ring) is smoothed over one screen pixel from `ddx`/`ddy`, whatever size the card is drawn at: 16 point samples over the pixel for the ball, a distance search along 32 rays for the outline. Until 22 December 2026 the edges were fixed half-unit steps and four samples a quarter texel apart, which Richard saw as stair-stepped portraits. The main menu's YOUR BALL card uses the same studio (`WBP_MainMenu.TickPortrait`, 22 December 2026). `WBP_ReadyCard.PortraitBox` sits 52 above its slot so the cards keep their height, and `WBP_Ready.PromptCard` has 54 below it to leave room for the hats |
| `LobbyMode`, `ShowdownGames`, `PointTarget`, `BoardRounds`, `BoardMode`, `ReadySeconds`, `Excluded`, `Chosen` on `BP_BallMania_GI` | The host's choices, kept between maps |
| `Plugins/BallSession` (C++) | Steam lobby, join code and invites |

The lobby map is a small round island over the milk with a parkour loop around it (rebuilt 15 December 2026): stepping stones, a beam, pillar hops, zigzag pads and a climb to a lookout above the start. It has 12 spawn points and no sound pads, cookies or other toys. Falling into the milk (`BP_SplashPool2`) puts you back in the middle of the island; there are no checkpoints. The gaps were sized from the jump settings and **nobody has played the course**.

**Ball look:** portraits are photographs of the ball, so a new pattern or hat needs no 2D art. Customisation isn't built: the only difference between balls is colour, and the studio photographs one per colour. When there is more to a look, give the studio the whole look to apply.

## Lobby HUD and scenery

### Party card

Built 26 December 2026 from the approved pictures in `Saved/LobbyUI/a2/`, as the twin of the [results card](minigame-framework.md). Tested by script only.

- **Card, top right (`WBP_PartyCard`):** the game (picture for ONE GAME, icon for the other modes), the join code, one pink headline, who is being waited for, a row for each player (you first, then by seat) and the free seats. Rows get lower from 5 players on, and long names shrink, never cut.
- **Join code:** four words on two lines, hidden in every new lobby. Showing it changes only your own screen. INVITE goes when the lobby is full. Without Steam the heading, box and INVITE are gone.
- **Strip, bottom centre (`WBP_LobbyStrip`):** at most two buttons. READY UP or CANCEL, then the host's START NOW (a hold fills it from the left) or the station you stand on.
- **Title:** STARTING IN 3 at the top left while the countdown runs.
- **Ready marks over the balls (`WBP_LobbyTag`):** `BP_Lobby_PC.TagBall` swaps it in for `WBP_NameTag`, only in the lobby. With 9 or more players the two farthest balls show only their mark.
- **What guests see:** `BP_Lobby_GS`, a child of `BP_Minigame_GS`, sends mode, length, cookies to win, chosen game, ready check, the minigames that are on and the host's seat. `BP_Lobby_GM.PublishGame` and `PublishHost` fill it.
- **Settings menu or customise open:** card and strip hide, and R and Enter no longer ready up or start behind them.
- **Old pieces:** code card, mode pill and setup hint are still in `WBP_Lobby`, collapsed.

To change it: move things in the Designer, or edit `Tools/lobby/*.bp` and run `python Tools/lobby_card.py graphs`. `rebuild --force` lays the widgets out anew and loses changes made by hand. Sizes for each player count are the `@SIZE[..]` lists in `WBP_PartyRow.bp`. `python Tools/mp_test/lobby_card.py live`, `dev`, `full`, `trip` and `start` take the pictures and checks, into `Saved/LobbyUI/ue/`.

`bGuestSettings` on `WBP_PartyCard` is on since 26 December 2026: guests get the GAME SETTINGS key hint and pad button too, for their [read-only view](#game-settings-screen).

Learned:

- The editor doesn't keep an image's `SetDesiredSizeOverride`. Set the brush's `image_size` instead.
- HOLD THE START also stops the lobby's one-second step (`CheckAutoStart`), so nothing the card needs may hang on it alone.
- Variables of `BP_BallMania_GI` can't be set by script in play, not even with the console's `set`. The test uses the real host menu and dev menu.
- 26 December 2026, tested by script only: the game's picture has an even blue frame with smooth edges, and each ball stands in the middle of its row.
  - Two faults were behind it. The material's cut edge was turned with the card and had no soft edge, so blue showed unevenly. And a slot that is centred in a box counts an uneven margin twice, so the ball stood too high: use Fill and work out the padding in the graph.
  - `M_UI_CoverPicture` now fades all four edges over the last screen pixel. `python Tools/lobby_card.py cover` makes the material and the two picture slots anew without touching the rest of the layout.
  - A `WBP_Pill` draws its body 2 units inside its widget, so measure gaps from the body.
  - `python Tools/mp_test/lobby_card.py dev --only hats` shows rows with the tallest hats, `one` and `two` a ONE GAME card.
- Play In Editor made 10 windows when asked for 12. For 11 and 12 use the card's `DevParty`.

`Village_Well` uses `SM_Street_Well`. The separate rim stones left a gap between the outside and the water basin. `Tools/blender/assets/props_street.py` joins the two rings before normal recalculation and projects UVs on each face. Reimport just that mesh via `import_props(names=['SM_Street_Well'])`. A capture from (65, -776, 1644) towards (90, -880, 1540) shows water below the bucket.

**Narrow screens (26 December 2026, tested by script only):** the strip is centred, but on 16:10 and 4:3 `WBP_Lobby`'s Tick moves it left so that it ends 600 from the right, clear of the card. If the card gets wider, change that 600 and `CardEdge` in `WBP_StationPrompt`. The game catalogue shrinks below 1600 wide (0.9 at 4:3), and its eight game buttons shrink a name longer than `LabelRoom` (244).

## Steam and join codes

`BallSessionSubsystem` is a small C++ plugin that talks to Steam directly (the Advanced Sessions plugin had no release for 5.9). Building it needs Visual Studio Build Tools and the .NET Framework 4.8 SDK. Close the editor first.

- Read out four words, for example `PUMP RAMP REED GOAL`. Type them in any case with spaces, hyphens, dots or no separators. The old seven-character code `4PUZE4S` still joins that same lobby.
- Each four-letter word encodes one byte of the lobby's 32-bit account ID, most significant byte first. The other 32 bits come from the fixed Steam lobby flags, account type and universe. Joining goes straight to the lobby without a search or a code server.
- Connections go through Steam's relay (`SteamSockets`), so no port forwarding is needed.
- The Join box also takes an IP address. That works only when Steam isn't running on the host: a Steam-hosted game doesn't accept IP joins.
- Without Steam (including Play In Editor) the party card has no join code, and join is by IP.
- The app ID is 480, Valve's shared test ID. Friends see it as "Spacewar".

Run `python Tools/join_words.py` to regenerate the compiled dictionary in `JoinWords.h`. **Never change the 256 entries or their order after release.** The index of each word is part of the protocol. The standalone test in `Tools/join_code_test.cpp` exercises the same codec without Unreal or Steam. From a Visual Studio developer shell, compile it with `cl /std:c++20 /EHsc /O2 Tools\join_code_test.cpp` and run `.\join_code_test.exe`.

For a UI check, try `WORM WORM WORM WORM` (19 characters) in `WBP_MainMenu.IPInput`, and `WBP_PartyCard.DevParty` for the lobby. If the Join field scrolls, increase `WBP_MainMenu.IPBox`'s Width Override or reduce the input's Widget Style → Text Style → Font → Size.

## Not tested

- **All of Steam:** hosting, codes, invites, joining from the friends list. This needs a Standalone or packaged build on two machines with two Steam accounts.
- Playing by hand, more than 10 real players, leaving part way, the game on/off switches, a packaged build.
- The party card with a real Steam code, with a real gamepad (its icons), and with lag.
- The game settings by hand, with a real gamepad, with lag, and with more than two players.

## Still to build

- Per-game settings (time limit, ring speed and so on) in the game settings.
- No collision for a ball whose player has the game settings open (customising already has it).
