# Ball Mania

Low-poly multiplayer party game made of minigames: players roll balls, bump each other and earn tokens. Up to 12 online, plus local split screen. Solo project by Richard McNulty.

## Current state (20 December 2026)

- Converted in place to **UE 5.9** (`BallMania.uproject`); assets are still saved as 5.3. Not yet play-tested.
- Blockout Tools is gone. `Playground` is rebuilt without it; the old `Maps/CookieRun`, the last map using it, was deleted on 16 December 2026. See [docs/unreal/ue59-upgrade.md](docs/unreal/ue59-upgrade.md).
- **Blueprint game logic.** The one C++ piece is `Plugins/BallSession` (Steam lobbies). Building it needs Visual Studio Build Tools and the .NET Framework 4.8 SDK, with the editor closed.
- **Lobby** is built (ready-up, host setup menu, ready check before every minigame), with Among Us style stations to roll up to (game settings, customise); tested only by script. **Steam join codes and invites are untested.** See [docs/lobby.md](docs/lobby.md).
- Current goal: **Cookie Run vertical slice** plus stylised rocks, house, trees and grass.
- Online joining, movement, bounce, jump and boost work; `CookieCrumble` is the vertical slice: main menu, lobby, networked rounds, spectating, intro and winner cameras, test sounds, with stylised art in `Art/Stylised`; Read [docs/implementation.md](docs/implementation.md) first.
- **Sumo** (`Maps/Sumo`) is a first version, tested only by script; not yet played by hand.
- **Minigame framework** is built, with Cookie Crumble, Sumo, Cookie Run, Cookie Dash, Hot Bomb (folder `HotCookie`), Pins vs Balls and Zombie Tag on it, free play and showdowns; tested only by script.
- **Cookie Run** is rebuilt in `Minigames/CookieRun` (the old map and `Core/Gamemodes/CookieRun` were deleted); not yet played by hand.
- **Cookie Dash** (race, `Minigames/Race`): obstacle course to a finish line. Richard has played it and says it works well; network play only tested by script. All courses except the classic `Race` map are built from art kit pieces (`Tools/race_kit_gen.py`); not yet played by hand. Richard found races boring (alone, decided early, long), so on 16 December 2026 they got a slipstream, downhill momentum, live places on the HUD, forks with a hammer lane against a longer hills loop, and generated courses (and `Race_Kit`) cut to two or three sections; tested by script only.
- **Pins vs Balls** (`Minigames/PinsVsBalls`): half the players are bowling balls and half are pins, swapping each run; tested only by script. It replaced Bowling, which was deleted on 16 December 2026; its meshes stay in the art kit (`SM_Bowling_*`, `MI_Kit_Bowl_*`) and its spectator balls became `BP_PvB_NPC`. Reworked on 18 December 2026 after Richard's playtest (sides split on arrival, a card per side every run, customised balls, the hall given collision, no jump or boost, free pins behind a pin line, no AI pins except solo, balls pass through balls, gutter penalties), then fixed after a scripted three-player test (`Tools/mp_test/`: callouts, pin camera, sliding pins, rubber-banding); tested by script only. See [docs/implementation.md](docs/implementation.md#pins-vs-balls).
- **v1.5 playtest fixes** (16 December 2026, tested by script only): balls no longer block the camera, turning keeps speed, launches don't stutter on clients, Sumo's dash works for clients, plus fixes in Pins vs Balls, Hot Bomb and Cookie Crumble. See [docs/implementation.md](docs/implementation.md#v15-playtest-fixes-16-december-2026).
- **Zombie Tag** (`Minigames/ZombieTag`, 17 December 2026): AI zombie balls chase players round a night graveyard, the infected turn and hunt too, survivors win at 2 minutes. Map built by `Tools/zombietag_build.py`; tested only by script with two players, and its music and bite sound are unheard.
- **Dev mode** (17 December 2026): F6 in Play In Editor opens a dev menu (jump to any game, skip waits, end rounds, lag, sound test) and makes the other play windows drive themselves as test players. See [docs/testing.md](docs/testing.md); tested by script only.
- **One boost for every game** (17 December 2026): Sumo's separate dash is gone, and Sumo now uses the base boost settings too (no fixed speed, hop or "DASH" label); roll, jump and boost are shared code set up by properties on each game's controller, a frozen ball can't boost, and the boost goes the way the player is pressing (not in Pins vs Balls). See [docs/minigame-framework.md](docs/minigame-framework.md#what-the-bases-provide); tested by script only.
- **Key and button icons** (17 December 2026): prompts show icons from the Input Prompts Pack for keyboard, PlayStation and Xbox, not bracketed text. Seen by script only; nothing in game picks which gamepad's icons to show yet. See [Key and button prompts](docs/unreal/conventions-and-resources.md#key-and-button-prompts).
- **Customise** (17 December 2026): at the lobby's customise station the ball floats up (on your screen only) into a tabbed menu: main and trim colour (Q/E, L2/R2), 12 patterns, 11 hats that lean with speed. Saved per computer, shown in every game and on the ready cards. Reworked the same day: a stone pedestal, one fixed card size with a fading, smooth-scrolling grid, one colour grid where Q sets main and E sets trim, round tiles, a big DONE, all built from `WBP_Pill`/`WBP_Button`/`WBP_Badge`. Tested by script with two players and real key events; the mouse is untested. See [docs/customise.md](docs/customise.md).
- **Pad navigation in every menu** (17 December 2026): the main menu, pause and game setup move with the d-pad, stick and arrows, and the focused button gets a yellow sticker rim (`UI/WBP_MenuBase`, `Tools/menu_nav.py`); customise has DONE on its cursor and equal-width tabs. Tested by script only. See [Menu navigation](docs/unreal/conventions-and-resources.md#menu-navigation-pad-and-keys).
- **Reusable buttons and pills** (17 December 2026): every pill button is a `UI/Widgets/WBP_Button` and every one-line strip a `WBP_Pill`, with colour, hover colour, size, tilt and label as variables on the placed copy; drawn by the engine (`BFL_UI.MakePill`), no texture per colour or size. Tested by script only. See [UI style](docs/unreal/conventions-and-resources.md#ui-style).
- **Board game** (19 and 20 December 2026): the first board, **Magma Foundry** (`Board/Maps/Board_MagmaFoundry`), a volcanic island at dusk with 48 spaces from the start to a golden temple and a drawbridge shortcut. All of it comes from `Tools/magma_layout.py`, `Tools/blender/assets/magma.py`, `Tools/magma_import.py` and `Tools/magma_build.py`. Turns, dice, forks, space effects, a board camera and HUD are in `Board/Core` (`Tools/board_setup.py`; graph sources in `Tools/board/src/*.bp`, expanded by `Tools/board/gen.py`). A minigame after every round sets the next round's turn order; pieces, shards and jars are kept on the Game Instance across the travel, and a player who leaves and rejoins gets them back. On 20 December 2026 it got two modes, picked in the lobby's host menu: **Board race** (first to the temple, 6, 9 or 12 rounds, no cookies) and **Board cookie jars** (a loop: past the temple a mine cart rides back to the start; minigames pay cookie shards, 20 shards open the cookie jar, first to 2 to 5 jars wins, rounds 6, 9, 12 or no limit). New spaces (swap, eruption, geyser, lava chute, a chance die that favours trailing players) and a player die; the island was rebuilt much bigger (about 180 × 160 m, spaces 6 m apart, 48 spaces to the temple) with a geyser field, foundry works, crystal grotto and the mine-cart track. The dev menu has BOARD RACE and COOKIE JAR BOARD rows. Tested by script only, with up to four players; never played by hand. See [docs/board-game.md](docs/board-game.md).
- **General prop library** (20 December 2026): 511 general-purpose meshes in 30 packs (`Tools/blender/assets/props_*.py`: trees, rocks, cliffs, ground cover, houses, town, beach, snow, desert, castle, farm, carnival, railway, giant household, backdrops and more), imported into `Content/BallMania/Art/Stylised/Props/<pack>/` with 91 `MI_Kit_Prop*` material instances in `Art/Stylised/Kit` via `Tools/props_import.py`; not yet reviewed in engine lighting or played on. See [General prop library](docs/art-kit.md#general-prop-library-20-december-2026).
- **Lightning Rod** (`Minigames/LightningRod`, 20 December 2026): king of the hill on a dome, where lightning strikes whoever is highest and scatters a third of their points as sparks. The first game built from the minigame specs, with the fun log (`Tools/fun_report.py`), `BP_MGModule_ZonePay`, `PlayersAtStart` and `WBP_Pop` as shared pieces. Its map is a marble and gold sky temple (`Tools/blender/assets/olympus.py`, `Tools/lightning_rod_import.py`, `Tools/lightning_rod_build.py`), with complex collision on everything a ball touches. Tested by script only with three players; its sounds are unheard. See [docs/minigames/lightning-rod.md](docs/minigames/lightning-rod.md).
- **Art and sounds for six minigames** (20 December 2026): High and Dry, Rock Paper Stampede, Mole in One, Up and Away, Shade Parade and Meltdown have their meshes (80, in `Tools/blender/assets/beach.py`, `telegraph.py`, `desk.py`, `garden.py`, `balloon.py`, `bazaar.py`, `foundry.py`), materials and 47 synthesised sounds imported, and gallery groups from x 120,000 in `KitGallery`. Imported with the shared `Tools/kit_import.py`. High and Dry now has a playable map, Blueprints and HUD. See [scripted results](docs/minigames/high-and-dry.md#playtest-notes). See [Minigame art sets](docs/art-kit.md#minigame-art-sets-20-december-2026).
- **Player names** float over balls: Steam names with Steam (untested on real Steam), otherwise colours.

## Rules

- UI is allowed: Richard lifted the board's "no UI yet" note on 15 December 2026.
- UI looks consistent throughout the game. Follow [UI style](docs/unreal/conventions-and-resources.md#ui-style) and the approved UE UI reference mockups in [docs/ui-concepts/README.md](docs/ui-concepts/README.md) (`catalogue-ue.png`, `briefing-ue.png`, `hud-ue.png`, `results-ue.png`) for any new screen or HUD. A key or button is shown as its icon with `WBP_PromptLine`, never as text. Build UI from reusable widgets with variables (`WBP_Button`, `WBP_Pill`, `WBP_Badge`), not a texture per colour, state or size.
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
- `Content/BallMania/Board/`: board maps (`Maps/Board_MagmaFoundry`) and their materials; concepts in `BoardConcepts/`
- `Imports/`: Blender and FBX source files; `Tools/blender/`: kit generator scripts

## Docs

- [Implementation](docs/implementation.md): what exists and known problems
- [Game design](docs/game-design.md): design and game modes, including where sources disagree
- [Minigame ideas](docs/minigame-ideas.md): 27 unbuilt ideas (20 December 2026) with a first five to build, design rules from Wii Party, Mario Party and Pummel Party, and the shared pieces they need
- [Minigame specs](docs/minigames/README.md): a build-ready spec for each of the 27 ideas (rules, tuning, arena, Blueprints, UI, art, sound, fun test, and a paste-in prompt for each build stage), plus the playbook and shared pieces; none built yet
- [Roadmap](docs/roadmap.md): the live ticket board (private GitHub Project, tickets added with `Tools/board.py`) and the old Trello snapshot
- [Minigame framework](docs/minigame-framework.md), [Lobby](docs/lobby.md) and [Customise](docs/customise.md)
- [Board game](docs/board-game.md): scale for a 30 to 40 minute game, the space language and the Magma Foundry board
- [Testing alone](docs/testing.md): the dev menu and test players; every ticket's "How to test" section uses it
- [Art kit](docs/art-kit.md): how reusable level pieces are generated in Blender and imported (platform done, rest of the kit planned)
- [Level design](docs/level-design.md): principles and checklist for fun, replayable levels; first paper design is [Gumdrop Gauntlet](docs/levels/gumdrop-gauntlet.md) (not built)
- [Gameplay framework](docs/unreal/framework.md): which class holds what
- [Networking](docs/unreal/networking.md)
- [UE 5.9 upgrade](docs/unreal/ue59-upgrade.md)
- [Conventions and resources](docs/unreal/conventions-and-resources.md)
- [UI direction & approved mockups](docs/ui-concepts/README.md): approved Unreal-faithful target look for the minigame catalogue (`catalogue-ue.png`), intro briefing (`briefing-ue.png`), live HUD (`hud-ue.png`) and results (`results-ue.png`)
- [Working in the editor by script](docs/unreal/editor-scripting.md): MCP and Blueprint DSL gotchas

After building or overhauling a minigame, add what was learned to these docs, not only what was built.
