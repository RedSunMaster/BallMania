# Customise

**Status, 17 December 2026: built, and reworked the same day after Richard's first try** (equip with A / Enter / click, a tick on what's equipped, a clearer cursor, input taken by the menu itself). Tested by script in Play In Editor with one player and with a listen server and one client. Reworked again that day after his second look: a pedestal, a fixed-size card that scrolls instead of growing, round tiles with the cursor ring centred, a big DONE, and every part a shared widget. Then, after his third look: one colour grid where Q sets main and E sets trim, and a grid that fades at its edges and scrolls smoothly with no scrollbar. Keys were tested as real Slate key events (`WidgetExecutor.PressKey`) on all three tabs, including setting a trim with E and scrolling to the 4th row; clicks, the mouse wheel and a real pad are **untested**.

Players change their ball's look at the lobby's customise station: a main colour, a trim colour, a pattern and a hat. The look is kept on their computer and goes with them into every game.

## What the player sees

1. Roll onto the customise station (the lilac arch with a spinning paint palette) and press E (R1).
2. The ball floats up off the island onto a white stone pedestal (a fluted column with a key-pattern band, `SM_Customise_Pedestal`), and the camera follows it into the sky. Everyone else disappears from your screen; nobody else sees you float.
3. A sticker card on the right has three tabs of equal width: **COLOUR**, **PATTERN** and **HAT**. The ball stands on the left, turning slowly. The card is the same size on every tab: the grid shows three rows of four round tiles. A longer list (COLOUR has 16) shows the next row faded at the bottom edge (and the row above faded at the top once scrolled) and glides to follow the cursor; the mouse wheel scrolls it too. There is no scrollbar and there are no pages.
4. COLOUR is one grid of all 16 colours. **Q** (L2/LT) sets the cursor colour as the **main** colour, **E** (R2/RT) as the **trim**; the MAIN and TRIM chips above the grid show the two current colours with those keys and pop up for a moment when one is set. Clicking a chip does the same; right-clicking a tile sets trim. The main colour has a green tick badge, the trim a pink one at the other corner. The last four colours (CREAM, WHITE, LEMON, SKY) and colours other players have are trim only, and the name line says so ("TRIM ONLY", "TAKEN"). Pressing Q or E on another tab goes back to COLOUR.
5. Move the cursor with the arrows, WASD, the d-pad or the left stick (held, it repeats), or by pointing with the mouse. The cursor tile gets a pink ring round it, centred on the item, a pale yellow disc behind it, and grows a little; the ball tries the item on.
6. **Equip** with A (Cross), Enter, Space or a click. On COLOUR that equips the colour the way the ball is trying it on: as main, or as trim after the last press was E, or when it can only be trim. The equipped tile gets a green tick, and the name line says EQUIPPED. Moving away without equipping puts the ball back to what is equipped, and so does putting the cursor on DONE or the mouse on anything that isn't a tile (a tab, a chip, DONE, off the card): `ShowPreview` shows the equipped look while `bOnDone` or `bPointerOffItems` is set, and `Refresh` calls it again when either changes. `OnMouseMove` ignores moves with no cursor delta, because Slate sends a resting cursor a move every frame, which would override pad and key input.
7. Turn the ball by dragging anywhere off the card, or with the right stick. Let go and it keeps turning a moment.
8. Esc, B (Circle), Start or the DONE button closes the menu. DONE is also on the cursor: Down from the bottom row lands on it (a big green `WBP_Button`; it grows and gets the yellow focus rim: `WBP_Button.SetFocused`), Up goes back to the grid, and A or Enter there closes. Pointing at it with the mouse does the same. The ball sinks back down, the camera returns, and the others see your new look.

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

**Only you see it.** The stage is spawned locally, `BP_Lobby_PC.HideBalls` sets component `HiddenInGame` on Ball, Hat, NameTag and RollingDirt every frame while open (including new arrivals) and clears it on exit, and your real ball stays where it was. The host sets `bCustomising` on your ball, which makes its capsule ignore other balls, so nobody can knock it about while you're away.

**Late joins, 20 December 2026.** The old `SetActorHiddenInGame` replicated from a listen host to the client even with both looks applied. In two-player PIE with 130 ms lag the client travelled to MainMenu and rejoined by IP while the host was customising. With component hiding both balls stayed visible on the client and returned on the host after closing. Steam invites still need a live test.

**When the look reaches the host.** Picks are saved locally at once but sent with `Server_SetLook` only on close (and at every map start). If the main colour was taken in the meantime, the host keeps your old one.

**Input goes to the menu, not the player controller.** The first version read keys from the player controller each frame in Game and UI mode; Richard found clicks did nothing and the pad didn't navigate properly, because Slate takes mouse clicks over widgets and pad buttons for its own navigation before the player controller sees them. Now `OpenCustomise` sets **UI only** input focused on the menu (`IsFocusable` is on), and the menu overrides:
- `OnKeyDown`: every key and pad button, through `HandleKey`. A, Enter and Space call `Accept`, which equips the cursor tile or, with `bOnDone`, closes (directions move and repeat while held; other keys act once; keys are ignored for 0.25 s after opening, while the E that opened it may still repeat).
- `OnAnalogValueChanged`: both sticks, always handled so Slate never turns them into navigation. The left stick moves the cursor in `Sticks` (one step on a push, repeating after 0.4 s every 0.13 s); the right stick turns the ball.
- `OnMouseButtonDown`, `OnMouseMove`, `OnMouseButtonUp`: clicks are hit-tested with `OverWidget` (the widget's drawn geometry, or Slate's hover); the root canvas is Visible, so clicks off the card arrive too and start a drag. The cursor follows the mouse over the grid.
- Each handler sets the controller's `bUsingGamepad`, which the player controller can't see in UI only mode, so the prompt icons still follow the device. `OnMouseMove` clears it only on a real move (nonzero cursor delta): Slate sends a resting cursor a move every frame, and until 21 December 2026 that put the keyboard icons back a frame after every pad press.

`Move` puts the cursor on DONE (`bOnDone`) when Down would leave the grid, and `Refresh` lights DONE (`WBP_Button.SetFocused`); the tile cursor hides meanwhile. Richard asked for this on 17 December 2026: DONE reachable only by mouse was "kinda pointless".

**Built from the shared widgets.** After Richard's second look (17 December 2026: the cursor ring off centre, a lot of white space, DONE too small, "menus should be made out of actual Widget Blueprints") every part of the card is a reusable widget with variables:

| Part | Widget | Set on the placed copy |
|---|---|---|
| Tabs, card, MAIN/TRIM chips | `UI/Widgets/WBP_Pill` | `Colour`, `CornerRadius` (26 tabs, 34 card; 0 is fully round), `ContentPadding`, tilt. `StyleTab` and `StylePill` call `WBP_Pill.SetColour` |
| DONE | `UI/Widgets/WBP_Button` | Label, green, 300 × 84, font 40 |
| Grid tile | `Customise/WBP_LookTile` | A 112 square: a round `Back` disc and a round pink `Ring` (both Rounded Box brushes, so the ring is centred on the item), the picture, and two `UI/Widgets/WBP_Badge`s: `TickMark` (green, equipped or main) and `TrimMark` (pink, trim). `SetState(bChosen, bCursor, bTaken, bTrim)` |

The card's size is fixed by `CardSize` (540 × 772). The grid sits in `GridScroll` (a Scroll Box, scrollbar collapsed, wheel scrolling animated) inside `GridSize`, centred in the space left. `Refresh` sets `GridSize`'s height: exactly three rows (362) for a list of 12, or `ScrollView` (444: three rows and most of a fourth) for a longer one.

- **The fade** is the scroll box's own scroll hint: its top and bottom "shadow" brushes are `UI/Style/T_UI_FadeV` (white, opaque to clear, 84 high; the bottom one mirrored), tinted the card's colour. Slate draws each only while there is more to scroll that way, fading it in over the first 32 units (`SScrollBox::GetStartShadowOpacity`), so the top edge is crisp until you scroll.
- **The scrolling** is worked out, not `ScrollWidgetIntoView` (which does nothing on the frame a tab opens, since the newly shown tiles have no layout yet). When the tab or cursor changes (`ScrollKey`), `Refresh` picks the smallest move that keeps the cursor row `FadeMargin` (40) clear of a fade (none at the first and last row), from `RowHeight` (120: tile plus slot padding), into `ScrollTarget`; `Tick` eases there with `FInterpTo` (speed 14) and then stops, so the wheel isn't pulled back.
- Tiles past the list's end are Collapsed, not Hidden, so they don't make the list scroll.
- `CanBeMain(Index)`: one of the first 12 and not taken. `EquipColour(Index, bTrim)` sets one or the other and saves; `bPreviewTrim` remembers whether the last set was trim, which decides what the ball tries on and what A equips.

While the stage exists, `BP_Lobby_PC.UpdateKeys` skips pause, ready-up and stations. For scripted tests, `PressKey(KeyIndex, bRepeat)` calls `HandleKey` with one of a fixed list of keys (its comment lists them), since Python can't pass a `Key` or call a function that returns a value.

## Assets and tools

- Hats: `Tools/blender/assets/hats.py` (11 hats and the station's `SM_Station_Palette`), built with `blender --background --python Tools/blender/build_kit.py -- hats`. Each hat's origin is the ball's centre (a 0.25 m ball), facing +X, and its slot named `Tint` takes the trim colour.
- Hat icons: `Tools/blender/hat_icons.py` renders each hat on a white ball into `Imports/UI/Hats`. They are customise tiles only: each shows the hat on a grey dummy ball, so never lay one over a ball as its hat. The main menu's YOUR BALL card did until 22 December 2026 (a tiny hat on a grey dome); it now uses the studio portrait like the lobby ([lobby](lobby.md#pieces)). The icons have mips and trilinear filtering since then, so the 256 px renders stay smooth on 70 px tiles.
- Patterns: `Tools/ball_patterns.py` draws the 12 textures into `Imports/Textures/Patterns`, computed on the sphere so nothing stretches at the poles.
- Pedestal: `Tools/blender/assets/pedestal.py` (`SM_Customise_Pedestal`: top slab, key-pattern band in the `Trim` slot, 12-flute shaft, rings and a base; `Stone` slot uses `MI_Kit_Sugar`, `Trim` uses `MI_Kit_China`), built with `-- pedestal` and imported by `customise_import.py`. `BP_CustomiseStage.Plinth` uses it at scale 1, 25 below the ball's origin.
- `Tools/customise_import.py` imports them all. `Tools/customise_widgets.py` built the first layouts and is **out of date**: the shared widgets, the fixed card and the scroll box above were made by hand in the editor and with `Tools/ui_button.py`. Rebuilding with it would undo them.

To add a hat: add a builder to `HATS` in `hats.py`, build, render its icon, import, then add its mesh, name and icon to the end of `DA_Looks`' lists. Shade Parade's fire goes round any hat by itself (22 December 2026). Add a pattern the same way through `ball_patterns.py`. Keep list order: saved looks store indexes.

## Not done

- Nothing in the menu shows a 4th tab; Richard's sketch had four icons and only three were named.
- Clicks, hover, drag and the mouse wheel are untested. Keys can be sent through Slate with `WidgetExecutor.PressKey` (see [editor scripting](unreal/editor-scripting.md)); mouse input hasn't been tried that way.
- Saved looks store indexes, so reordering `DA_Looks` changes people's looks.
- Two copies of the game on one PC share the save slot, so both ask for the same colour; the second gets a free one.
- No sound on picks or for the float up.
- Split screen: the stage camera and the hidden balls are per player controller, but it hasn't been tried.
