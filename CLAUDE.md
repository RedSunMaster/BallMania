# Ball Mania

Low-poly multiplayer party game made of minigames: players roll balls, bump each other and earn tokens. Up to 12 online, plus local split screen. Solo project by Richard McNulty.

## Current state (21 December 2026)

- **Split screen: on hold (Richard, 21 December 2026). Don't fix, test or design for it until he says.** Existing state: per-player HUD, lobby startup and [remote guest travel](docs/unreal/networking.md#local-players-on-a-remote-client) fixed, tested by script only. No online second-pad join action found. Remote guest removal leaves a stale seat. See [testing](docs/testing.md#split-screen-tests).

Everything below is **tested by script only** unless it says otherwise; Richard hand-playtested with two players on 21 December 2026; the fixes from that playtest (below) have not been hand-played yet. Next goal: Richard's replay of those fixes.

- **Engine:** converted in place to UE 5.9 (`BallMania.uproject`); assets still saved as 5.3. Game logic is Blueprint; the one C++ piece is `Plugins/BallSession` (Steam lobbies and split-screen travel), which needs VS Build Tools and the .NET Framework 4.8 SDK, built with the editor closed. Read [docs/implementation.md](docs/implementation.md) first.
- **Online:** joining, movement, bounce, jump and one shared boost work. Steam join codes, invites and Steam names over balls are untested on real Steam.
- **Bumps and boost (21 December 2026, tested by script only):**
  - A host-side referee (`Core/Characters/BP_BumpReferee`) now judges bumps.
  - Remote launches go to the owner first, replacing the 0.7 s trust window.
  - The host checks boosts.
  - Rules are in [networking](docs/unreal/networking.md#movement-and-bouncing); results and rollback are in `Saved/collision/report.md`.
  - Open: Shade Parade's devil throw still holds 11 frames at 150 ms (0 corrections after the 21 December retune), and three-ball piles need two real machines.
- **Front end:** main menu, [lobby](docs/lobby.md) (ready-up, host setup, ready check, stations), [customise](docs/customise.md) (colours, patterns, hats), full pad navigation (`UI/WBP_MenuBase`, `Tools/menu_nav.py`; hovering a button selects it, 21 December 2026), key and button icons from Kenney Input Prompts 1.5 (CC0; `Tools/prompt_icons_kenney.py`, staged in `Imports/UI/PromptsKenney`), reusable `WBP_Button`/`WBP_Pill`/`WBP_Badge`. F6 in PIE opens the [dev menu](docs/testing.md) and turns other windows into test players.
- **Minigame framework:** free play, showdowns and a shared results screen with a dice roll-off for ties ([framework](docs/minigame-framework.md#tie-break-dice-roll-off)). Tied players press Jump to throw their own die and re-roll until every place is settled (no cap, no draw, no timeout; 21 December 2026, tested by script only). Still awaiting Richard: visible rolls only for ties at places 1 to 6 outside the board.
- **Pre-minigame briefing (21 December 2026, tested by script only):** `UI/WBP_Briefing` covers the screen before every minigame (picture, rules, controls, players). With the ready check off the game no longer starts by itself: the host holds start. See [first Unreal pass](docs/ui-concepts/pre-minigame/README.md#first-unreal-pass--21-december-2026). Move shows WASD or the left stick. It never shows on the board. No recorded clip, duration or per-game controls yet.
- **Enabled minigames:** Cookie Crumble (`Maps/CookieCumble`), Sumo, Hot Bomb (`HotCookie`), Zombie Tag, Lightning Rod, High and Dry, Rock Paper Stampede, Mole in One, Shade Parade, [Meltdown](docs/minigames/meltdown.md#playtest-notes) (2 to 12, tested by script only on 21 December 2026, movement and chase fairness failed), [Up and Away](docs/minigames/up-and-away.md#playtest-notes) (3 to 12, tested by script only on 21 December 2026, movement and contested rides failed). Each new game has playtest notes in `docs/minigames/<name>.md`. Online fairness for Shade Parade and Up and Away needs two real machines; several games' sounds are unheard.
- **Playtest fixes (21 December 2026, tested by script only):** Zombie Tag (ends at one survivor, AI horde, follow camera, role tags; balls are still only 20 to 26 px when spread out, awaiting Richard's choice of zoom cap or smaller plot), Cookie Crumble (cheaper crumbs, scripted fall, dormancy), Meltdown (stronger pull, narrow brink, flecks for spirals), Mole in One (two or more ripening cups, hard-hat steal), Rock Paper Stampede (pass-through is intended; unaffectable balls fade), Shade Parade (dizzy rule, crown for star), Up and Away (never drawn below 3 players). Logs: `Saved/minigame_pass_progress.md`, `Saved/followup_progress.md`. Mole in One also has sink and steal feedback (burst, value pop, own camera punch, ripening ring; `Saved/mole_sink_progress.md`); open there: a cup reaches 8 only at the 15 s it moves, and `WBP_Pop.ShowPop` never repaints its pill colour. Not done: Rock Paper Stampede fade re-measure under lag, changed games run through showdowns and the board.
- **Disabled:** Pins vs Balls (`DA_MG_PinsVsBalls`, 21 December 2026) until its rules are reworked; a proposed ruleset is in `Saved/plans/minigame_fixes.md`. Don't re-enable unasked.
- **Removed:** Cookie Run deleted, Cookie Dash maps deleted (21 December 2026, not fun). Race Blueprints in `Minigames/Race` and `DA_MG_Race` (disabled) stay for a later rework; lessons are in [level-design.md](docs/level-design.md#races-what-cookie-dash-taught-us). Don't rebuild either unasked.
- **Board game:** race board (Magma Foundry) and cookie-jar board ([The Crater](docs/board-loop.md)). Edit `Tools/board/src/*.bp`, run `python Tools/board/gen.py`, apply with `Tools/board_setup.py`. Tested up to four players. See [board-game.md](docs/board-game.md). 21 December 2026, tested by script only: server-timed intro fly-through and ready screen, no time limits on rolls or choices, world-space fork arrows with labels (highlight starts on the way to the jar), gold route glints, discs that turn to the camera (also on the main menu island). Jar economy: start 5 shards, jar a flat 15, board minigames pay 7/1 for two players and 8 down to 0 for more; jar board defaults to 12 rounds, first to 3. Open: the camera clips rock on the glide to a fork.
- **Art:** stylised kit in `Art/Stylised`, 511-mesh [prop library](docs/art-kit.md#general-prop-library-20-december-2026) (not yet reviewed in engine lighting) and per-minigame art sets, all generated in Blender (`Tools/blender/assets/`) and shown in `KitGallery`.

## Rules

- UI looks consistent throughout the game. Follow [UI style](docs/unreal/conventions-and-resources.md#ui-style) and the approved UE UI reference mockups in [docs/ui-concepts/README.md](docs/ui-concepts/README.md) (`catalogue-ue.png`, `briefing-ue.png`, `hud-ue.png`, `results-ue.png`) for any new screen or HUD. A key or button is shown as its icon with `WBP_PromptLine`, never as text. Build UI from reusable widgets with variables (`WBP_Button`, `WBP_Pill`, `WBP_Badge`), not a texture per colour, state or size.
- `.uasset` and `.umap` files are binary. Don't edit, move or rename them outside the Unreal Editor.
- Save assets as you go.
- Work directly in this folder, not in a copy. With the editor open, edit through its MCP server so changes show live.
- Docs can lag behind the Blueprints; recheck a graph before relying on what a doc says about it.

## Minigames

Every minigame must work in free play, showdowns and the board game. Read [docs/minigame-framework.md](docs/minigame-framework.md) before making or changing one: minigames can differ widely, so the shared bases stay small (no assumed ball, arena, elimination or timer) and shared behaviour goes in optional modules. A minigame returns a finishing order to the match layer and registers itself with a definition data asset. New games start with `Tools/new_minigame.py`.

## Layout

- `Content/BallMania/Core/`: character, player controller, game modes, pickups, input
- `Content/BallMania/Maps/`: `Playground`, `Sumo`, `CookieCumble` (folder name is misspelt)
- `Content/BallMania/Placeables/BreakawayFloor/`: crumbling platforms
- `Content/BallMania/Minigames/`: minigame bases, modules, definitions, active minigames, the template, and the disabled `Race/` Blueprints
- `Tools/`: editor Python scripts
- `Content/BallMania/Playground/`: wander balls, launch pads and other test-map pieces
- `Content/BallMania/Art/`, `Effects/`, `Characters/`
- `Content/BallMania/UI/`: menu, pause and in-round widgets
- `Content/BallMania/Lobby/`: lobby map, ready check and host menu
- `Plugins/BallSession/`: C++ for Steam and split-screen travel
- `Content/BallMania/Maps/MainMenu/`: the start map
- `Content/BallMania/Board/` contains `Maps/Board_MagmaFoundry` (race), `Maps/Board_MagmaLoop` (jars) and shared Core. Tested by script only. Layouts and build scripts live in `Tools/magma_*`.
- `Imports/`: Blender and FBX source files; `Tools/blender/`: kit generator scripts

## Docs

- [Cookie jar board — The Crater](docs/board-loop.md) covers the layout, Blender kit, editor build, route checks and network rules.
- [Implementation](docs/implementation.md): what exists and known problems
- [Game design](docs/game-design.md): design and game modes, including where sources disagree
- [Minigame ideas](docs/minigame-ideas.md): 27 ideas from 20 December 2026 (several now built), design rules from Wii Party, Mario Party and Pummel Party, and the shared pieces they need
- [Minigame specs](docs/minigames/README.md) lists build status, rules, tuning, art, tests and shared pieces for the 27 ideas.
- [Minigame concept renders](MinigameConcepts/prompts.md): approved UE5-style visual guides for upcoming minigames (`08-gate-crashers`, `09-red-rag-rodeo`, `10-hey-presto`, `11-polar-shuffle`, `12-button-it`, `13-shunt`, `15-ducks-in-a-row`, `17-crate-expectations` done in `MinigameConcepts/`; 12 remaining: `14`, `16`, `18`–`27`). Use `Saved/ua/overview.png` and `docs/screenshots/2026-12-19/magma_02_hero.png` as style references when generating the rest.
- [Roadmap](docs/roadmap.md): the live ticket board (private GitHub Project, tickets added with `Tools/board.py`)
- [Minigame framework](docs/minigame-framework.md), [Lobby](docs/lobby.md) and [Customise](docs/customise.md)
- [Board game](docs/board-game.md): scale for a 30 to 40 minute game, the space language and the Magma Foundry board
- [Testing alone](docs/testing.md): the dev menu and test players; every ticket's "How to test" section uses it
- [Art kit](docs/art-kit.md): how reusable level pieces are generated in Blender and imported
- [Level design](docs/level-design.md): principles and checklist for fun, replayable levels
- [Gameplay framework](docs/unreal/framework.md): which class holds what
- [Networking](docs/unreal/networking.md)
- [UE 5.9 upgrade](docs/unreal/ue59-upgrade.md)
- [Conventions and resources](docs/unreal/conventions-and-resources.md)
- [UI direction & approved mockups](docs/ui-concepts/README.md): approved Unreal-faithful target look for the minigame catalogue (`catalogue-ue.png`), intro briefing (`briefing-ue.png`), live HUD (`hud-ue.png`) and results (`results-ue.png`)
- [Working in the editor by script](docs/unreal/editor-scripting.md): MCP and Blueprint DSL gotchas

After building or overhauling a minigame, add what was learned to these docs, not only what was built.
