# Lobby

**Status, 15 December 2026: built, except per-game settings.** Tested by script in Play In Editor with two players. Not played by hand, and **nothing involving Steam has been tried**. It builds on the [minigame framework](minigame-framework.md).

## What Richard asked for

- Hosting loads a lobby map where players roll around and mess about.
- The host invites with a key, or reads out a join code shown on screen.
- Players ready up in the lobby; the host can force start.
- Each minigame has a ready check that auto-readies after some seconds; the host can force start.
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

## Ready rules

| | Lobby | Minigame ready check |
|---|---|---|
| Ready | Press to toggle | Off by default: nobody presses anything. With a check on, press to toggle |
| Timer | None | Off by default. The host can set a check of 10, 15 or 30 s |
| Starts when | Everyone is ready (3 s countdown, cancelled if anyone unreadies) | Everyone has arrived. With a check on: everyone is ready, or the clock runs out |
| Host | Hold to force start | Hold to force start |

- Changing a setting clears everyone's ready.
- A minigame waits up to 10 s for players still loading, and at least 3 s when opened without the lobby (Play In Editor). Players see "Waiting for everyone to arrive".
- Players disliked readying up twice (lobby, then the game), so from 16 December 2026 the minigame ready check is off unless the host turns it on (`ReadySeconds` 0 on `BP_BallMania_GI`; `bReadyCheck` on the game state tells the HUD). The how-to card still shows during the intro countdown.
- The host is the server. If the host quits, everyone is disconnected.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Ready / unready | R | Top face button |
| Game setup (host) | Tab | View button |
| Invite friends | I | D-pad up |
| Force start (host, hold 0.8 s) | Enter | Left face button |
| Use a station (on its pad) | E | R1 (right shoulder) |

## Stations

Added 16 December 2026, after Among Us's lobby: things in the world you roll up to, instead of only menu keys. Two stand at the island's edge either side of the way to the parkour, facing the spawn ring.

| Station | Colour | Use |
|---|---|---|
| Game settings | Pink | Host: opens the host menu (same as Tab); use again to close it. Others: the card says HOST ONLY and flashes ONLY THE HOST CAN |
| Customise | Lilac, a paint palette (`SM_Station_Palette`) spinning over the pad | Opens the customise menu: the ball floats up and you change its colours, pattern and hat. See [Customise](customise.md) |

- **Look:** a frosted kit disc pad under a kit checkpoint arch, in the station's colour, with a sticker sign floating over the pad showing its name.
- **Highlight:** while your ball is on the pad (within `Radius`, 190, of its centre and 250 in height), the pad and the arch's stripes turn gold, the sign's name grows and a card pops up with the key's icon and what it does, e.g. the E key and CHANGE SETTINGS. Only your own screen shows it.
- **How:** `BP_Lobby_PC.UpdateStations` finds the nearest station each frame and calls its `Focus` (prompt token and action); the station stays lit while that keeps coming (0.15 s). `UseStation` acts on E / R1. The token is `{interact}`, drawn by the sign's `KeyLine` (see [Key and button prompts](unreal/conventions-and-resources.md#key-and-button-prompts)).
- **Collision:** a ball loses its collision with other balls while its player is customising (`bCustomising`, set by the host), so nobody can knock it about. The host menu doesn't do this yet.
- **Tested** by script in Play In Editor with one player: the highlight, E opening and closing the host menu, and (17 December 2026) the customise menu with one player and with a client. The gamepad icon was seen by script on 17 December 2026 (a scripted stick push), not with a real pad. Not tried: a client (HOST ONLY), using a station from a gamepad, split screen (two players on two pads share one screen-space sign each).

## Host menu

Only the host can open it. Everyone sees a one-line summary at the top, such as "SHOWDOWN - 5 GAMES".

- **Mode:** one game, showdown (5, 10 or 25 games) or first to a number of cookies (30, 50 or 100).
- **Game:** which one, for a single game. For the other modes, each game can be switched in or out. A new minigame appears by itself.
- **Ready check:** off (the default), 10, 15 or 30 s.

Gamepad focus starts on the first button, but moving round the menu with a gamepad is untested and the buttons have no separate focused look.

## Pieces

| Piece | Job |
|---|---|
| `Lobby/Lobby`, `BP_Lobby_GM` (child of `BP_Minigame_GM`), `BP_Lobby_PC` | The lobby. It never finishes, so no cookies |
| `bReady` on `BP_Minigame_PS`, `ReadyLeft` on `BP_Minigame_GS`, `ReadyKeys` on `BP_Minigame_PC` | Ready state, shared by the lobby and every minigame |
| `Lobby/WBP_Ready`, `WBP_ReadyCard` | Ball portraits, ticks and prompt |
| `Lobby/WBP_Lobby`, `WBP_HostMenu`, `WBP_GameToggle` | Code card, hints, host menu |
| `Lobby/BP_LobbyStation`, `WBP_StationPrompt` | Stations: pad, arch, prop and sign; `Kind` 0 settings, 1 customise; `Title`, `Colour`, `Radius` are set on each placed one |
| `Lobby/BP_BallStudio`, `M_UI_BallPortrait` | Photographs a ball of each colour off screen for the portraits, in its player's whole look (pattern, trim, hat). The shot is 256 × 320 with one framing for every hat; the material draws a dark disc and white ring at the bottom of a 120 × 150 card and the ball and hat over it with a white outline, so a hat breaks out above the ring. The mask comes from the base colour capture, where empty pixels are exactly black (it writes no alpha). `WBP_ReadyCard.PortraitBox` sits 52 above its slot so the cards keep their height, and `WBP_Ready.PromptCard` has 54 below it to leave room for the hats |
| `LobbyMode`, `ShowdownGames`, `PointTarget`, `ReadySeconds`, `Excluded`, `Chosen` on `BP_BallMania_GI` | The host's choices, kept between maps |
| `Plugins/BallSession` (C++) | Steam lobby, join code and invites |

The lobby map is a small round island over the milk with a parkour loop around it (rebuilt 15 December 2026): stepping stones, a beam, pillar hops, zigzag pads and a climb to a lookout above the start. It has 12 spawn points and no sound pads, cookies or other toys. Falling into the milk (`BP_SplashPool2`) puts you back in the middle of the island; there are no checkpoints. The gaps were sized from the jump settings and **nobody has played the course**.

**Ball look:** portraits are photographs of the ball, so a new pattern or hat needs no 2D art. Customisation isn't built: the only difference between balls is colour, and the studio photographs one per colour. When there is more to a look, give the studio the whole look to apply.

## Steam and join codes

`BallSessionSubsystem` is a small C++ plugin that talks to Steam directly (the Advanced Sessions plugin had no release for 5.9). Building it needs Visual Studio Build Tools and the .NET Framework 4.8 SDK. Close the editor first.

- The join code is seven characters made from the Steam lobby's ID, with no 0, 1, I or O. Joining by code goes straight to that lobby, so it works across countries without searching.
- Connections go through Steam's relay (`SteamSockets`), so no port forwarding is needed.
- The Join box also takes an IP address. That works only when Steam isn't running on the host: a Steam-hosted game doesn't accept IP joins.
- Without Steam (including Play In Editor) the code card is hidden, and join is by IP.
- The app ID is 480, Valve's shared test ID. Friends see it as "Spacewar".

## Not tested

- **All of Steam:** hosting, codes, invites, joining from the friends list. This needs a Standalone or packaged build on two machines with two Steam accounts.
- Playing by hand, more than two players, joining or leaving part way, holding to force start, the game on/off switches, a packaged build.

## Still to build

- Per-game settings (time limit, ring speed and so on) in the host menu.
- No collision for a ball whose player is in the host menu (customising already has it).
- A read-only settings view for players who aren't the host.
