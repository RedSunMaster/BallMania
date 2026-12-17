# Customise

**Status, 17 December 2026: built, and reworked the same day after Richard's first try** (equip with A / Enter / click, a tick on what's equipped, a clearer cursor, input taken by the menu itself). Tested by script in Play In Editor with one player and with a listen server and one client. Clicks, mouse hover and real pad input after the rework are **untested**: script input can't reach Slate.

Players change their ball's look at the lobby's customise station: a main colour, a trim colour, a pattern and a hat. The look is kept on their computer and goes with them into every game.

## What the player sees

1. Roll onto the customise station (the lilac arch with a spinning paint palette) and press E (R1).
2. The ball floats up off the island onto a little cake plinth, and the camera follows it into the sky. Everyone else disappears from your screen; nobody else sees you float.
3. A sticker card on the right has three tabs of equal width: **COLOUR**, **PATTERN** and **HAT**. The ball stands on the left, turning slowly.
4. On COLOUR, two chips choose which colour the grid sets: **MAIN** (Q, L2/LT) or **TRIM** (E, R2/RT). Pressing Q or E from another tab jumps back to COLOUR.
5. Move the cursor with the arrows, WASD, the d-pad or the left stick (held, it repeats), or by pointing with the mouse. The cursor tile has a thick pink ring, a pale yellow sticker and grows a little, and the ball tries the item on.
6. **Equip** with A (Cross), Enter, Space or a click. The equipped tile gets a green tick, and the name line says EQUIPPED. Moving away without equipping puts the ball back to what is equipped.
7. Turn the ball by dragging anywhere off the card, or with the right stick. Let go and it keeps turning a moment.
8. Esc, B (Circle), Start or the DONE button closes the menu. DONE is also on the cursor: Down from the bottom row lands on it (it grows and gets the yellow focus rim, `T_Pill_Green_Focus`), Up goes back to the grid, and A or Enter there closes. Pointing at it with the mouse does the same. The ball sinks back down, the camera returns, and the others see your new look.

The hint line at the bottom shows the keys as icons (tabs, move, equip, spin, done) and swaps between keyboard and pad as the player changes device.

## The choices

| Tab | Choices | Notes |
|---|---|---|
| Colour, main | The 12 ball colours | Unique: a colour another player has shows faded with TAKEN and can't be picked. The main colour is also the player's name colour, callout and portrait |
| Colour, trim | The 12, plus CREAM, WHITE, LEMON and SKY | Anyone can share a trim |
| Pattern | CLASSIC, PLAIN, STRIPES, POLKA DOTS, BEACH BALL, CHECKS, ZIGZAG, STARS, SWIRL, TENNIS, SPOTS, HEARTS | CLASSIC is the old two-tone octant ball and the default. Each tile shows the pattern in your own colours |
| Hat | NO HAT, PARTY HAT, TOP HAT, CAP, CROWN, BEANIE, COWBOY HAT, CHEF HAT, PROPELLER, VIKING, CUPCAKE, DAISY | Each hat has one part painted in the trim colour |

The default look is your free colour, CREAM trim, CLASSIC, no hat.

## Hats on a rolling ball

The hat doesn't roll with the ball. It sits on top, faces the way the player is looking, and leans with speed: rolling forward tips it forward, braking or reversing tips it back, and turning leans it sideways. It springs back when the ball slows, with a little wobble.

- `BP_Character.UpdateHat` runs on every machine. Facing comes from the control yaw: your own straight from the controller, others' from `HatYaw`, which the host sets and replicates (a bot with no controller faces where it rolls).
- Lean is speed along the facing and across it, scaled by `HatFullSpeed` (750) to at most `HatMaxTilt` (28 degrees), through a spring (`HatSpring` 140, `HatDamping` 12).
- The hat is on `HatPivot` at the ball's centre, so a hat mesh's origin is the ball's centre. Its scale follows the ball's.

## How it works

| Piece | Job |
|---|---|
| `Customise/DA_Looks` (`BP_LookCatalog`) | The lists: colours and names, pattern textures and names, hat meshes, names and icons. Menu order is list order. A new choice is a new entry in each matching list |
| `Customise/BFL_Look` | `Catalog` returns `DA_Looks`. `ApplyLook(Ball, Hat, Colour, Secondary, Pattern, HatIndex)` paints a ball mesh and sets its hat; used by the character, the preview and the portrait studio |
| `Art/Stylised/M_Ball` | `Color`, `Secondary` and `Pattern` parameters. The pattern is a black and white texture mapped round the ball from its mesh position (equirectangular): black shows the main colour, white the trim |
| `BP_Minigame_PS` | `LookSecondary`, `LookPattern`, `LookHat` (replicated, copied across seamless travel). The main colour is `BallIndex` |
| `BP_Minigame_PC` | `Server_SetLook` (the host clamps each choice and takes the main colour only if no one else has it), `Server_SetCustomising`, `SendLook` (sends the saved look at every map start) |
| `BP_Minigame_GM.FreeColour` | A new player gets the first colour nobody has |
| `BP_SettingsSave` | `LookColour` (-1 until chosen), `LookSecondary`, `LookPattern`, `LookHat`, in the "Settings" slot |
| `Lobby/BP_Lobby_PC` | `OpenCustomise`, `CloseCustomise`, `UpdateCustomise` (each frame while open), `HideBalls`, `ShowLobbyWidgets`, `SaveLook` |
| `Customise/BP_CustomiseStage` | The floating preview: ball, hat, plinth and camera, spawned on the player's own machine only. `Setup`, `SetLook`, `Turn`, `Leave`, `IsDown` |
| `Customise/WBP_Customise`, `WBP_LookTile` | The menu, and one grid tile (a ball drawn by `UI/Customise/M_UI_PatternBall`, or a hat icon) |
| `Lobby/BP_BallStudio` | Photographs each colour's ball for the ready cards, now with its player's whole look, again whenever the look changes |

**Only you see it.** The stage is spawned locally, the other balls are hidden with `SetActorHiddenInGame` on your machine only (again every frame, so a player who joins meanwhile is hidden too), and your real ball stays where it was. The host sets `bCustomising` on your ball, which makes its capsule ignore other balls, so nobody can knock it about while you're away.

**When the look reaches the host.** Picks are saved locally at once but sent with `Server_SetLook` only on close (and at every map start). If the main colour was taken in the meantime, the host keeps your old one.

**Input goes to the menu, not the player controller.** The first version read keys from the player controller each frame in Game and UI mode; Richard found clicks did nothing and the pad didn't navigate properly, because Slate takes mouse clicks over widgets and pad buttons for its own navigation before the player controller sees them. Now `OpenCustomise` sets **UI only** input focused on the menu (`IsFocusable` is on), and the menu overrides:
- `OnKeyDown`: every key and pad button, through `HandleKey`. A, Enter and Space call `Accept`, which equips the cursor tile or, with `bOnDone`, closes (directions move and repeat while held; other keys act once; keys are ignored for 0.25 s after opening, while the E that opened it may still repeat).
- `OnAnalogValueChanged`: both sticks, always handled so Slate never turns them into navigation. The left stick moves the cursor in `Sticks` (one step on a push, repeating after 0.4 s every 0.13 s); the right stick turns the ball.
- `OnMouseButtonDown`, `OnMouseMove`, `OnMouseButtonUp`: clicks are hit-tested with `OverWidget` (the widget's drawn geometry, or Slate's hover); the root canvas is Visible, so clicks off the card arrive too and start a drag. The cursor follows the mouse over the grid.
- Each handler sets the controller's `bUsingGamepad`, which the player controller can't see in UI only mode, so the prompt icons still follow the device.

`Move` puts the cursor on DONE (`bOnDone`) when Down would leave the grid, and `Refresh` swaps DONE's sticker and scale to show it; the tile cursor hides meanwhile. Richard asked for this on 17 December 2026: DONE reachable only by mouse was "kinda pointless".

While the stage exists, `BP_Lobby_PC.UpdateKeys` skips pause, ready-up and stations. For scripted tests, `PressKey(KeyIndex, bRepeat)` calls `HandleKey` with one of a fixed list of keys (its comment lists them), since Python can't pass a `Key` or call a function that returns a value.

## Assets and tools

- Hats: `Tools/blender/assets/hats.py` (11 hats and the station's `SM_Station_Palette`), built with `blender --background --python Tools/blender/build_kit.py -- hats`. Each hat's origin is the ball's centre (a 0.25 m ball), facing +X, and its slot named `Tint` takes the trim colour.
- Hat icons: `Tools/blender/hat_icons.py` renders each hat on a white ball into `Imports/UI/Hats`.
- Patterns: `Tools/ball_patterns.py` draws the 12 textures into `Imports/Textures/Patterns`, computed on the sphere so nothing stretches at the poles.
- `Tools/customise_import.py` imports all three; `Tools/customise_widgets.py` builds the two widgets' layouts.

To add a hat: add a builder to `HATS` in `hats.py`, build, render its icon, import, then add its mesh, name and icon to the end of `DA_Looks`' lists. Add a pattern the same way through `ball_patterns.py`. Keep list order: saved looks store indexes.

## Not done

- Nothing in the menu shows a 4th tab; Richard's sketch had four icons and only three were named.
- Clicks, hover and drag after the rework are untested by script: Python's input reaches the player controller, not Slate, and widget geometry reads as zero while the editor isn't drawing the play window.
- Saved looks store indexes, so reordering `DA_Looks` changes people's looks.
- Two copies of the game on one PC share the save slot, so both ask for the same colour; the second gets a free one.
- No sound on picks or for the float up.
- Split screen: the stage camera and the hidden balls are per player controller, but it hasn't been tried.
