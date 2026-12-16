# Ball Mania

Low-poly multiplayer party game made of minigames: players roll balls, bump each other and earn tokens. Up to 12 online, plus local split screen. Solo project by Richard McNulty.

## Current state (17 December 2026)

- Converted in place to **UE 5.9** (`BallMania.uproject`); assets are still saved as 5.3. Not yet play-tested.
- Blockout Tools is gone. `Playground` is rebuilt without it; the old `Maps/CookieRun`, the last map using it, was deleted on 16 December 2026. See [docs/unreal/ue59-upgrade.md](docs/unreal/ue59-upgrade.md).
- **Blueprint game logic.** The one C++ piece is `Plugins/BallSession` (Steam lobbies). Building it needs Visual Studio Build Tools and the .NET Framework 4.8 SDK, with the editor closed.
- **Lobby** is built (ready-up, host setup menu, ready check before every minigame), with Among Us style stations to roll up to (game settings, customise: not built yet); tested only by script. **Steam join codes and invites are untested.** See [docs/lobby.md](docs/lobby.md).
- Current goal: **Cookie Run vertical slice** plus stylised rocks, house, trees and grass.
- Online joining, movement, bounce, jump and boost work; `CookieCrumble` is the vertical slice: main menu, lobby, networked rounds, spectating, intro and winner cameras, test sounds, with stylised art in `Art/Stylised`; Read [docs/implementation.md](docs/implementation.md) first.
- **Sumo** (`Maps/Sumo`) is a first version, tested only by script; not yet played by hand.
- **Minigame framework** is built, with Cookie Crumble, Sumo, Cookie Run, Cookie Dash, Hot Bomb (folder `HotCookie`), Pins vs Balls and Zombie Tag on it, free play and showdowns; tested only by script.
- **Cookie Run** is rebuilt in `Minigames/CookieRun` (the old map and `Core/Gamemodes/CookieRun` were deleted); not yet played by hand.
- **Cookie Dash** (race, `Minigames/Race`): obstacle course to a finish line. Richard has played it and says it works well; network play only tested by script. All courses except the classic `Race` map are built from art kit pieces (`Tools/race_kit_gen.py`); not yet played by hand. Richard found races boring (alone, decided early, long), so on 16 December 2026 they got a slipstream, downhill momentum, live places on the HUD, forks with a hammer lane against a longer hills loop, and generated courses (and `Race_Kit`) cut to two or three sections; tested by script only.
- **Pins vs Balls** (`Minigames/PinsVsBalls`): half the players are bowling balls and half are pins, swapping each run; tested only by script. It replaced Bowling, which was deleted on 16 December 2026; its meshes stay in the art kit (`SM_Bowling_*`, `MI_Kit_Bowl_*`) and its spectator balls became `BP_PvB_NPC`.
- **v1.5 playtest fixes** (16 December 2026, tested by script only): balls no longer block the camera, turning keeps speed, launches don't stutter on clients, Sumo's dash works for clients, plus fixes in Pins vs Balls, Hot Bomb and Cookie Crumble. See [docs/implementation.md](docs/implementation.md#v15-playtest-fixes-16-december-2026).
- **Zombie Tag** (`Minigames/ZombieTag`, 17 December 2026): AI zombie balls chase players round a night graveyard, the infected turn and hunt too, survivors win at 2 minutes. Map built by `Tools/zombietag_build.py`; tested only by script with two players, and its music and bite sound are unheard.
- **Player names** float over balls: Steam names with Steam (untested on real Steam), otherwise colours.

## Rules

- UI is allowed: Richard lifted the board's "no UI yet" note on 15 December 2026.
- UI looks consistent throughout the game. Follow [UI style](docs/unreal/conventions-and-resources.md#ui-style) for any new screen or HUD.
- `.uasset` and `.umap` files are binary. Don't edit, move or rename them outside the Unreal Editor.
- Save assets as you go.
- Work directly in this folder, not in a copy. With the editor open, edit through its MCP server so changes show live.
- `docs/implementation.md` reflects the graphs on 15 December 2026; recheck a Blueprint if it has changed since.

## Minigames

Every minigame must work in free play, showdown and the future board game. Read [docs/minigame-framework.md](docs/minigame-framework.md) before making or changing one: minigames can differ widely, so the shared bases stay small (no assumed ball, arena, elimination or timer) and shared behaviour goes in optional modules. A minigame returns a finishing order to the match layer and registers itself with a definition data asset. New games start with `Tools/new_minigame.py`.

## Layout

- `Content/BallMania/Core/`: character, player controller, game modes, pickups, input
- `Content/BallMania/Maps/`: `Playground`, `Sumo`, `CookieCumble` (folder name is misspelt)
- `Content/BallMania/Placeables/BreakawayFloor/`: crumbling platforms
- `Content/BallMania/Minigames/`: minigame bases, modules, definitions and the template
- `Tools/`: editor Python scripts
- `Content/BallMania/Playground/`: wander balls, launch pads and other test-map pieces
- `Content/BallMania/Art/`, `Effects/`, `Characters/`
- `Content/BallMania/UI/`: menu, pause and in-round widgets
- `Content/BallMania/Lobby/`: lobby map, ready check and host menu
- `Plugins/BallSession/`: C++ for Steam
- `Content/BallMania/Maps/MainMenu/`: the start map
- `Imports/`: Blender and FBX source files; `Tools/blender/`: kit generator scripts

## Docs

- [Implementation](docs/implementation.md): what exists and known problems
- [Game design](docs/game-design.md): design and game modes, including where sources disagree
- [Roadmap](docs/roadmap.md): the live ticket board (private GitHub Project, tickets added with `Tools/board.py`) and the old Trello snapshot
- [Minigame framework](docs/minigame-framework.md) and [Lobby](docs/lobby.md)
- [Art kit](docs/art-kit.md): how reusable level pieces are generated in Blender and imported (platform done, rest of the kit planned)
- [Level design](docs/level-design.md): principles and checklist for fun, replayable levels; first paper design is [Gumdrop Gauntlet](docs/levels/gumdrop-gauntlet.md) (not built)
- [Gameplay framework](docs/unreal/framework.md): which class holds what
- [Networking](docs/unreal/networking.md)
- [UE 5.9 upgrade](docs/unreal/ue59-upgrade.md)
- [Conventions and resources](docs/unreal/conventions-and-resources.md)
- [Working in the editor by script](docs/unreal/editor-scripting.md): MCP and Blueprint DSL gotchas

After building or overhauling a minigame, add what was learned to these docs, not only what was built.
