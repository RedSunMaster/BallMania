# Lobby

**Status, 15 December 2026: built, except per-game settings.** Tested by script in Play In Editor with two players. Not played by hand, and **nothing involving Steam has been tried**. It builds on the [minigame framework](minigame-framework.md).

## What Richard asked for

- Hosting loads a lobby map where players roll around and mess about.
- The host invites with a key, or reads out a join code shown on screen.
- Players ready up in the lobby; the host can force start.
- Each minigame opens on a briefing screen. With the ready check off (the default) the host holds start to begin; with it on, players ready up, a timer auto-readies them and the host can still force start.
- Everyone sees who is and isn't ready: a 2D picture of each player's ball, with or without a tick. Balls are customised at the Customise station ([Customise](customise.md)).
- Game mode and settings are chosen in the lobby, in an easy menu only the host has.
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
| Starts when | Everyone is ready (3 s countdown, cancelled if anyone unreadies) | Everyone has arrived. With a check on: everyone is ready, or the clock runs out |
| Host | Hold to force start | Hold to force start |

- Changing a setting clears everyone's ready.
- A minigame waits up to 10 s for players still loading, and at least 3 s when opened without the lobby (Play In Editor). Players see "Waiting for everyone to arrive".
- Players disliked readying up twice (lobby, then the game), so from 16 December 2026 the minigame ready check is off unless the host turns it on (`ReadySeconds` 0 on `BP_BallMania_GI`; `bReadyCheck` on the game state tells the HUD). The how-to card still shows during the intro countdown. From 21 December 2026 a game with the ready check off no longer starts by itself: it waits on the [briefing screen](ui-concepts/pre-minigame/README.md#first-unreal-pass--21-december-2026) until the host holds start (Enter or the pad's left face button, 0.8 s). Tested by script only.
- The host is the server. If the host quits, everyone is disconnected.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Ready / unready | R | Top face button |
| Game setup (host) | Tab | View button |
| Invite friends | I | D-pad up |
| Force start (host, hold 0.8 s) | Enter | Left face button |
| Use a station (on its pad) | E | R1 (right shoulder) |
| Boost | Left Shift | Right face button |

Boost works in the lobby since 25 December 2026 (Richard), with the shared boost settings (about 1000 cm/s from a top speed of 500). `bCanBoost` is on for `BP_Lobby_PC`, and its `CanUseBoost` refuses while the pause menu, the host menu or customise is open. Tested by script only, host and one client: `Tools/mp_test/lobby_boost.py`.

## Stations

Added 16 December 2026, after Among Us's lobby: things in the world you roll up to, instead of only menu keys. Two stand at the island's edge either side of the way to the parkour, facing the spawn ring.

| Station | Colour | Use |
|---|---|---|
| Game settings | Pink | Host: opens the host menu (same as Tab); use again to close it. Others: the card says HOST ONLY and flashes ONLY THE HOST CAN |
| Customise | Lilac, a paint palette (`SM_Station_Palette`) spinning over the pad | Opens the customise menu: the ball floats up and you change its colours, pattern, hat, face, face extra and boost trail. See [Customise](customise.md) |

- **Look:** a frosted kit disc pad under a kit checkpoint arch, in the station's colour, with a sticker sign floating over the pad showing its name.
- **Highlight:** while your ball is on the pad (within `Radius`, 190, of its centre and 250 in height), the pad and the arch's stripes turn gold, the sign's name grows and a card pops up with the key's icon and what it does, e.g. the E key and CHANGE SETTINGS. Only your own screen shows it.
- **How:** `BP_Lobby_PC.UpdateStations` finds the nearest station each frame and calls its `Focus` (prompt token and action); the station stays lit while that keeps coming (0.15 s). `UseStation` acts on E / R1. The token is `{interact}`, drawn by the sign's `KeyLine` (see [Key and button prompts](unreal/conventions-and-resources.md#key-and-button-prompts)).
- **Collision:** a ball loses its collision with other balls while its player is customising (`bCustomising`, set by the host), so nobody can knock it about. The host menu doesn't do this yet.
- **Tested** by script in Play In Editor with one player: the highlight, E opening and closing the host menu, and (17 December 2026) the customise menu with one player and with a client. The gamepad icon was seen by script on 17 December 2026 (a scripted stick push), not with a real pad. Not tried: a client (HOST ONLY), using a station from a gamepad, split screen (two players on two pads share one screen-space sign each).

## Host menu

Only the host can open it. Everyone sees a one-line summary at the top, such as "SHOWDOWN - 5 GAMES".

- **Mode:** select One game, Showdown (5, 10 or 25 games), First to cookies (30, 50 or 100), Board race and Cookie Grab (`LobbyMode` 0 to 4). Board race travels to Magma Foundry. Cookie Grab travels to The Crater, a loop with 15 starting shards and a 15-shard price per jar. The summary includes the board name, target and round limit. For details see [board-game.md](board-game.md).
  - **Board race:** "Rounds: 6/9/12". The summary reads "MAGMA FOUNDRY - RACE - 9 ROUNDS".
  - **Cookie Grab** ("Cookie Jars" until 22 December 2026) offers 6, 9, 12 or No limit for rounds and 2 to 5 (default 3) or No limit for jars. With unlimited jars the summary reads "THE CRATER - MOST COOKIES - 12 ROUNDS". Choosing both limits off in either order gives 12 rounds. Switching from unlimited rounds to race selects 9. `WBP_HostMenu.ChooseMode` remembers the last finite race setting in `RaceRounds` (default 9) and the cookie jar setting in `JarRounds` (default 12). `BoardRounds` holds the active choice. The fifth jar button is focus index 13, followed by ready check 14–17, Edit 18 and Done 19.
  - `BP_Lobby_GM.StartMatch` sets the Game Instance's `BoardMode` (0 race, 1 jars) from `LobbyMode` and passes the rounds (0 for no limit); `BoardSummary` makes the summary. Added 20 December 2026; tested by script only.
- **Game:** which one, for a single game. For the other modes, each game can be switched in or out. A new minigame appears by itself.
- **Ready check:** off (the default), 10, 15 or 30 s.

The split [Game Setup](ui-concepts/playtest/setup-showdown.png) opens on the current mode. Blue marks the selected values, yellow marks focus. Up/down or the left stick move through the modes and pick each as focus lands on it, so the rules panel always shows the focused mode; Down from Cookie Jars reaches Done. Right enters the settings at the top visible row. Bumpers (Q/E) switch modes directly. Up/down in the settings follows the selected values and skips hidden rows. Left/right moves between choices. Select applies immediately. Back returns to the mode list, then closes. Done closes directly. Edit opens the horizontal catalogue and returns focus to Edit.

The [Cookie Grab layout](ui-concepts/playtest/setup-cookie-jars.png) has a separate jar target. [One Game](ui-concepts/playtest/setup-single.png) shows the chosen game in a card (its catalogue render, name and tagline) under the rows.

Layout (spacing pass, 20 December 2026, after a review of the first build): everything sits on one 8 px grid in the 1920x1080 design space. Both papers span y 192 to 872 with about 30 px between them. Both panels share one 96 px row pitch: each rules row lines up with a mode button, and the summary sits level with ONE GAME. Rules rows are built at their Cookie Jars positions and move up by whole rows when a row above is hidden (`PITCH` and `ROW_TOP` in `Tools/setup_menu.py`). Before this, hand-tuned per-mode offsets gave three different row spacings. Option values are the `WBP_Button`'s own label (`SetLabel`, and the new `SetTextColour` for white on blue), not a TextBlock laid over it, so they centre at any size. Text labels are auto-sized and placed by their centre line. The icon, title and summary share one left edge; the prompt pill and Done share one centre line and the papers' outer edges. Timer values read `10 SEC` because the button font uppercases `10s` into something that looks like `105`. Tested with synthetic Slate pad and keyboard input in PIE, including switching from unlimited to Board Race, editing the game pool and returning to the lobby. Physical controller testing remains open.

The saved HostMenu Blueprint uses the shared menu base and prompt lines. To rebuild in editor Python outside PIE, run Tools/catalogue.py and Tools/setup_menu.py in the same namespace, then await install_setup(). The layout helpers reuse any existing widget with the same name, wherever it sits in the tree, so a new setup widget must not share a name with a catalogue widget. The game card's label is `CardName` because `GameName` is the catalogue's preview title. The mode icon sources in Imports/UI/Modes are Unreal scene captures with inverse alpha. The import settings in setup_menu.py restore their opacity.

## Pieces

| Piece | Job |
|---|---|
| `Lobby/Lobby`, `BP_Lobby_GM` (child of `BP_Minigame_GM`), `BP_Lobby_PC` | The lobby. It never finishes, so no cookies |
| `bReady` on `BP_Minigame_PS`, `ReadyLeft` on `BP_Minigame_GS`, `ReadyKeys` on `BP_Minigame_PC` | Ready state, shared by the lobby and every minigame |
| `Lobby/WBP_Ready`, `WBP_ReadyCard` | Ball portraits, ticks and prompt |
| `Lobby/WBP_Lobby`, `WBP_HostMenu`, `WBP_GameToggle` | Code card, hints, host menu |
| `Lobby/BP_LobbyStation`, `WBP_StationPrompt` | Stations: pad, arch, prop and sign; `Kind` 0 settings, 1 customise; `Title`, `Colour`, `Radius` are set on each placed one |
| `Lobby/BP_BallStudio`, `M_UI_BallPortrait` | Photographs a ball of each colour off screen for the portraits, in its player's whole look (pattern, trim, hat). The shot is 512 × 640 (256 × 320 until 22 December 2026) with one framing for every hat; the material draws a dark disc and white ring at the bottom of a 120 × 150 card and the ball and hat over it with a white outline, so a hat breaks out above the ring. The mask comes from the base colour capture, where empty pixels are exactly black (it writes no alpha). Every edge (ball, hat, outline, ring) is smoothed over one screen pixel from `ddx`/`ddy`, whatever size the card is drawn at: 16 point samples over the pixel for the ball, a distance search along 32 rays for the outline. Until 22 December 2026 the edges were fixed half-unit steps and four samples a quarter texel apart, which Richard saw as stair-stepped portraits. The main menu's YOUR BALL card uses the same studio (`WBP_MainMenu.TickPortrait`, 22 December 2026). `WBP_ReadyCard.PortraitBox` sits 52 above its slot so the cards keep their height, and `WBP_Ready.PromptCard` has 54 below it to leave room for the hats |
| `LobbyMode`, `ShowdownGames`, `PointTarget`, `BoardRounds`, `BoardMode`, `ReadySeconds`, `Excluded`, `Chosen` on `BP_BallMania_GI` | The host's choices, kept between maps |
| `Plugins/BallSession` (C++) | Steam lobby, join code and invites |

The lobby map is a small round island over the milk with a parkour loop around it (rebuilt 15 December 2026): stepping stones, a beam, pillar hops, zigzag pads and a climb to a lookout above the start. It has 12 spawn points and no sound pads, cookies or other toys. Falling into the milk (`BP_SplashPool2`) puts you back in the middle of the island; there are no checkpoints. The gaps were sized from the jump settings and **nobody has played the course**.

**Ball look:** portraits are photographs of the ball, so a new pattern or hat needs no 2D art. Customisation isn't built: the only difference between balls is colour, and the studio photographs one per colour. When there is more to a look, give the studio the whole look to apply.

## Lobby HUD and scenery

`WBP_Lobby.Tick` shows invite once on the code card and the host setup shortcut at bottom left. Ready stays on the ready bar. The centred summary sizes to its text. The code wraps at 366 design units. Tested with a temporary 27-character code and the long no-round-limit summary at 1280×720, 1920×1080 and 2207×632 in PIE. The live graph reads the subsystem again.

`Village_Well` uses `SM_Street_Well`. The separate rim stones left a gap between the outside and the water basin. `Tools/blender/assets/props_street.py` joins the two rings before normal recalculation and projects UVs on each face. Reimport just that mesh via `import_props(names=['SM_Street_Well'])`. A capture from (65, -776, 1644) towards (90, -880, 1540) shows water below the bucket.

## Steam and join codes

`BallSessionSubsystem` is a small C++ plugin that talks to Steam directly (the Advanced Sessions plugin had no release for 5.9). Building it needs Visual Studio Build Tools and the .NET Framework 4.8 SDK. Close the editor first.

- Read out four words, for example `PUMP RAMP REED GOAL`. Type them in any case with spaces, hyphens, dots or no separators. The old seven-character code `4PUZE4S` still joins that same lobby.
- Each four-letter word encodes one byte of the lobby's 32-bit account ID, most significant byte first. The other 32 bits come from the fixed Steam lobby flags, account type and universe. Joining goes straight to the lobby without a search or a code server.
- Connections go through Steam's relay (`SteamSockets`), so no port forwarding is needed.
- The Join box also takes an IP address. That works only when Steam isn't running on the host: a Steam-hosted game doesn't accept IP joins.
- Without Steam (including Play In Editor) the code card is hidden, and join is by IP.
- The app ID is 480, Valve's shared test ID. Friends see it as "Spacewar".

Run `python Tools/join_words.py` to regenerate the compiled dictionary in `JoinWords.h`. **Never change the 256 entries or their order after release.** The index of each word is part of the protocol. The standalone test in `Tools/join_code_test.cpp` exercises the same codec without Unreal or Steam. From a Visual Studio developer shell, compile it with `cl /std:c++20 /EHsc /O2 Tools\join_code_test.cpp` and run `.\join_code_test.exe`.

For a UI check, try `WORM WORM WORM WORM` (19 characters) in `WBP_Lobby.CodeText` and `WBP_MainMenu.IPInput`. The lobby card auto-sizes. If the Join field scrolls, increase `WBP_MainMenu.IPBox`'s Width Override or reduce the input's Widget Style → Text Style → Font → Size.

## Not tested

- **All of Steam:** hosting, codes, invites, joining from the friends list. This needs a Standalone or packaged build on two machines with two Steam accounts.
- Playing by hand, more than two players, joining or leaving part way, holding to force start, the game on/off switches, a packaged build.

## Still to build

- Per-game settings (time limit, ring speed and so on) in the host menu.
- No collision for a ball whose player is in the host menu (customising already has it).
- A read-only settings view for players who aren't the host.
