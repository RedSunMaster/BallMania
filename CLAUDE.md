# Ball Mania

Low-poly multiplayer party game made of minigames: players roll balls, bump each other and earn tokens. Up to 12 online, plus local split screen. Solo project by Richard McNulty.

## Current state (15 December 2026)

- Converted in place to **UE 5.9** (`BallMania.uproject`); assets are still saved as 5.3. Not yet play-tested.
- Blockout Tools is gone. `Playground` is rebuilt without it; **don't save `CookieRun`** until its pieces are replaced. See [docs/unreal/ue59-upgrade.md](docs/unreal/ue59-upgrade.md).
- **Blueprint only**, no C++ source.
- Current goal: **Cookie Run vertical slice** plus stylised rocks, house, trees and grass.
- Online joining, movement, bounce, jump and boost work; `CookieCrumble` is the vertical slice: main menu, lobby, networked rounds, spectating, intro and winner cameras, test sounds, with stylised art in `Art/Stylised`; `CookieRun` match state is not replicated. The `CookieRun` map has no cookie spawners. Read [docs/implementation.md](docs/implementation.md) first.

## Rules

- UI is allowed: Richard lifted the board's "no UI yet" note on 15 December 2026.
- `.uasset` and `.umap` files are binary. Don't edit, move or rename them outside the Unreal Editor.
- Save assets as you go.
- Work directly in this folder, not in a copy. With the editor open, edit through its MCP server so changes show live.
- `docs/implementation.md` reflects the graphs on 15 December 2026; recheck a Blueprint if it has changed since.

## Layout

- `Content/BallMania/Core/`: character, player controller, game modes, pickups, input
- `Content/BallMania/Maps/`: `Playground`, `CookieRun`, `CookieCumble` (folder name is misspelt)
- `Content/BallMania/Placeables/BreakawayFloor/`: crumbling platforms
- `Content/BallMania/Playground/`: wander balls, launch pads and other test-map pieces
- `Content/BallMania/Art/`, `Effects/`, `Characters/`
- `Content/BallMania/UI/`: menu, pause and in-round widgets
- `Content/BallMania/Maps/MainMenu/`: the start map
- `Imports/`: Blender and FBX source files

## Docs

- [Implementation](docs/implementation.md): what exists and known problems
- [Game design](docs/game-design.md): design and game modes, including where sources disagree
- [Roadmap](docs/roadmap.md): Trello board snapshot
- [Gameplay framework](docs/unreal/framework.md): which class holds what
- [Networking](docs/unreal/networking.md)
- [UE 5.9 upgrade](docs/unreal/ue59-upgrade.md)
- [Conventions and resources](docs/unreal/conventions-and-resources.md)
