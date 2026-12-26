# Conventions and resources

## UI style

"Sticker book". Richard, 15 December 2026: screens needn't be identical, but the look is consistent throughout the game. Textures and the font (`F_Sticker`, Lilita One) are in `Content/BallMania/UI/Style`; the reusable widgets are in `Content/BallMania/UI/Widgets`.

Screens narrower than 16:9 (26 December 2026, tested by script only): the UI scale follows the height, so 16:10 is 1728 units wide and 4:3 is 1440. A centred piece and one hung from a side can then meet. Shrink or move them by the width in the graph (`WBP_HudFrame.FitZones`, `WBP_HostMenu.FitPage`, `WBP_Lobby` Tick, `WBP_ResultsScreen.DrawTitle`), and leave 1920 and wider as it is. A label that may be too long for its button: `LabelRoom` on `WBP_Button` (0 is off).

| Element | Look |
|---|---|
| Button | A `WBP_Button`: a pill with white text, tilted 1 to 3 degrees. Bright colours for actions, Slate (69, 74, 92) for back and close |
| One-line strip or chip (ready prompt, hint line, title tag, station prompt) | A `WBP_Pill` holding the content, white (or coloured), with side padding at least half its height so the content clears the round ends |
| Card or panel | `T_Sticker_White`, box margin 0.34, tilted 1 to 3 degrees, deeper padding at the bottom. Dark ink text, pink titles, blue hints |
| Menu over play | A card in the middle with a background blur behind (pause) |
| Text straight on the world | White with a dark purple outline and shadow. Big headlines are pink with a white outline |
| Bars | Rounded pill with a dark outline and pink fill |
| Focus (pad or keys on a control) | A thicker sun-yellow rim and the control grows 7% (`WBP_Button.SetFocused`). The gear's sticker swaps to its `_Focus` texture instead. A sound slider's whole row grows 6% and its bar turns the same yellow |

Don't leave an engine default (grey button, stock progress bar) on screen.

**No fixed sizes** (Richard, 22 December 2026): size from content and padding, not from a `SizeBox` or a fixed canvas slot. Something with no size of its own (bar, ring, dot, portrait) takes it from the text beside it. A maximum is only for what would run into the middle of the screen, and there the words wrap; list it in the docs. The in-round HUD follows this ([how, and its exceptions](../minigame-framework.md#hud-frame)); older screens don't all do so yet. `WBP_Badge` (`Size`) and `WBP_PromptSeg` (icon height from the font size) still use a `SizeBox` inside.

**Centre text with equal padding above and below.** `WBP_Pill`'s shadow takes no layout room, so extra padding at the bottom lifts the words.

**Keeping UI crisp** (22 December 2026, after Richard saw stair-stepped portraits and ticks in the lobby):

- **A texture drawn smaller than its source needs mips.** The UI texture group defaults to no mips, so a 256 px icon drawn at 44 px (the ready tick) sampled one texel in six and came out jagged. Icons, glyphs, hat tiles, mode icons and preview cards are now UI group, Simple Average mips, never stream and **Trilinear** filter. Slate takes its sampler from the texture's own filter, or the group's otherwise, and the UI group's is anisotropic with *point* mips, which snaps to the nearest mip and can pick one smaller than the drawn size. Non-power-of-two textures get mips too (the 244 × 256 key prompts have 9). Give any new UI texture these settings. The 9-slice `T_Sticker_*` stickers and `T_UI_FadeV` are drawn at their own size and stay without mips.
- **A ball is shown with the portrait studio, never a hat icon over a drawn ball.** `BP_BallStudio` photographs the whole look and `M_UI_BallPortrait` draws it ([lobby](../lobby.md#pieces)); the lobby, briefing, results, board HUD and main menu all use it.
- **A UI material must smooth its own edges.** Work out the pixel size with `ddx`/`ddy` and smooth over it, rather than fixed widths in design units, which are too sharp when the widget is drawn small and too soft when drawn big.
- Text is drawn by Slate at its final size (F_Sticker is a runtime font), so it stays sharp at any DPI scale. A tilted strip (`PromptCard`, -1.5°) resamples its text and icons and softens them slightly; that is the price of the tilt.

### Approved UI target look (20 December 2026)

Richard approved four Unreal-faithful UMG reference mockups in [docs/ui-concepts/README.md](../ui-concepts/README.md). Match these when building or updating screens:

| Screen | Approved reference | Key layout & widget details |
|---|---|---|
| Minigame catalogue | [catalogue-ue.png](../ui-concepts/catalogue-ue.png) | Blurred Lobby behind; pink tilted `MINIGAMES` title + `18 / 32 ENABLED` pill; `WBP_Pill` category tabs (`ALL` blue active, others white); left white card with 3×2 low-poly arena thumbnails, green `WBP_Badge` ticks, `#FFC800` yellow focus rim, `< PAGE 1 / 6 >`; right preview/detail card with `2–12 PLAYERS • 60 SEC` blue pill, short objective, green `ENABLED` `WBP_Button`, slate `ALL / CLEAR`; bottom `WBP_PromptLine` strip + tilted green `DONE` `WBP_Button` |
| Minigame briefing & ready-up | [briefing-ue.png](../ui-concepts/briefing-ue.png) | Live intro camera sweep; mid-left tilted white card evolving `HowCard` (blue mode/round pill, pink title + `60 SEC` pill, thin rules, two flat thick-navy-outlined icon lines for objective & twist, `CONTROLS` rows with action icons and key/pad glyphs); bottom-centre white `WBP_PromptLine` ready bar + hat-topped circular portraits with green `WBP_Badge` ticks and `3 / 4 READY` pill |
| Live gameplay HUD | [hud-ue.png](../ui-concepts/hud-ue.png) | Edges only, centre unobstructed: compact tilted `SCORES` card top-left (yellow local highlight + ball colour dots), timer + zone multiplier `WBP_Pill` pair top-centre, `YOU ARE <COLOUR>` pill top-right, pink white-outlined floating event callouts (`MORE BOLTS!`), bottom-centre `BOOST READY` prompt + dark-outlined pink pill bar |
| Results & turn order | [results-ue.png](../ui-concepts/results-ue.png) | **Layout replaced 26 December 2026 by the [side card](../ui-concepts/README.md#3-explain-the-outcome), not built yet.** Subtle blur over board/arena + geometric confetti; mode pill top-left; centred tilted white card with blue game/round pill, bold winner headline, pale yellow (`#FFF3B0`) winner/local row highlight, hat-topped circular portraits, score column, coloured `NEXT TURN` pills (`ROLLS 1ST` green, `2ND`/`3RD` blue, `4TH` slate), blue countdown footer, and green bottom next-roller pill banner |

Keep every panel a crisp Slate Rounded Box (`#FAFAFF`) with subtle 1°–2° tilts and soft drop shadows — no scalloped/wavy borders, no hand-drawn rays or sparkles, and no cartoon faces painted on balls in mockups (a player can choose a face for their own ball since 24 December 2026, see [customise](../customise.md)).

**Reusable sticker widgets** (Richard, 17 December 2026: "UI elements should be built to be reusable and changeable"). Every button and one-line strip is a copy of one widget, set up by variables on the placed copy, not a texture per colour, state or size:

- **`WBP_Button`** (a pill button). In the designer, set on the placed copy (category Button):
  - `Label`, `Colour`, `TextColour` and `FontSize`.
  - `Height` (the ends are always half circles) and `Width` (0 fits the words).
  - `Tilt` in degrees.
  - Optionally `HoverColour` and `PressedColour`. Left clear (alpha 0), they are `Colour` lightened 20% and darkened 18%.
  - `RimColour`, `RimWidth` (8), `FocusColour`, `FocusRimWidth` (11), `ShadowColour` and `ShadowDrop`, which only need changing for something special.

  A menu handles a click with the copy's `OnClicked` event, exactly as on a plain Button. At run time it calls `SetLabel`, `SetColour` and `SetTextColour` (white on a selected blue value, ink otherwise). `SetFocused` is called by `WBP_MenuBase`.

  The label sits 3 units below the middle (normal padding 3 on top and 0 below; pressed 6 on top). The Sticker font keeps room for descenders under all-caps text, and the old 0 top / 3 bottom padding left every label about 3 units high (fixed 20 December 2026). Show a value in a pill as the button's own label, not as a TextBlock laid over the button, so it centres at any size. Write values that the font's capitals can't misread: `10 SEC`, not `10s`, which reads as `105`.
- **`WBP_Pill`** (a pill or rounded panel holding anything, in its `Content` slot): `Colour`, `CornerRadius`, `ContentPadding`, `ContentHAlign` and `ContentVAlign`, plus the same rim and shadow variables; `SetColour` and `SetFocused` at run time.
- **`WBP_Badge`** (a small round sticker with a white glyph, such as the equipped tick): `Colour`, `Size` (42), `Icon` (a white glyph texture; the tick `T_UI_TickGlyph` is in the designer). The disc is `MakePillLayer` on a square, so any colour needs no new texture; `SetColour` at run time.
- **`WBP_RollDie`** (in `UI/Widgets/`): a square sticker die built on `WBP_Pill`, with pips drawn by the material `M_DieFace` from two parameters (`Face` 1 to 6, `PipColour`), so there is no texture per face or colour. `SetFace`, `SetStyle`, `AnimateRoll` and `SetStaticPose` drive it. `WBP_ResultRow` holds one in a 34 px box (`RollDieBox`) for the results roll-off, placed between the portrait and the name, so board rows, which shift the reason text left, never cover it (21 December 2026). It reads as a die on a full screen; at twelve rows in split screen it is too small to read. Tested by script only.
- **How they draw:** three layers, bottom to top:
  1. `Shadow`: an Image drawn with the same pill as the button (`MakePillLayer(ShadowColour, 2)`) and moved `ShadowDrop` units down, so it is always exactly the button's shape. It is a crisp sticker shadow; there is no texture.
  2. `Rim`: an Image.
  3. The fill: the Button's style, or `WBP_Pill`'s `Body` Border.

  Layers 2 and 3 each use `BFL_UI.MakePillLayer(Colour, Inset, Radius)`. That is Slate's **Rounded Box** brush; with `Radius` 0 its corners are half its height, so the ends are round at any size, and a larger panel (a card, a tab) passes a fixed radius instead: `WBP_Pill`'s `CornerRadius` variable (0 by default) feeds all three layers. On a square, half-height corners make a circle, which is how `WBP_LookTile` draws its round tiles. Its outline is see-through and `Inset` wide, so the visible shape stops short of the widget's edge. The rim uses an inset of 2 and the fill 2 + `RimWidth`, so the rim is one width all round.
- **Why the inset:** the Rounded Box shader draws its shape to the widget's edge and cuts its smoothing there. That gave hard edges, stair-stepped on a tilted button. With a see-through outline as the outer band, every visible edge is the shader's smooth one.
- **Change a colour or size** on the placed copy. Nothing needs regenerating or rerunning. Leave the placed copy's own `Padding` (in the Details panel, under the widget's layout) at 0: it pads the whole pill from outside. Space inside goes in `ContentPadding`.
- **Change the look of every button** in `WBP_Button`, or in `MakePillLayer` for both widgets.
- **Make a new kind** (a round icon button, say) as a child Blueprint or a new widget that stacks `MakePillLayer` brushes the same way.

Old buttons were converted by `Tools/ui_button.py` (`convert` for buttons, `convert_strips` for strips). It keeps names, slots, click handlers and graph calls; see [editor-scripting.md](editor-scripting.md#changing-a-widgets-class-by-script) for what that took.

Before this (until 17 December 2026) every pill was a texture per colour, state and height, about 70 of them. Slate cuts a 9-slice Box by the texture's own pixel size, so each texture only kept round ends on a widget its own height. Square stickers (`T_Sticker_*`) still draw cards, panels, the customise tabs and the gear; making them reusable widgets too is a later step.

### Menu navigation (pad and keys)

Every menu works with the pad and keys as well as the mouse (Richard, 17 December 2026). The one exception is the dev menu, which is keyboard only. Built 17 December 2026; tested by script on the main menu (all three pages), pause, game setup and customise; **not tried with a real gamepad or by hand**.

- **Base:** a menu with buttons is a child of `UI/WBP_MenuBase` (main menu, pause and game settings are). The base has no layout, only the navigation:
  - It keeps a list of the menu's controls in screen order and gives focus to one of them.
  - D-pad, left stick and arrow keys move up and down the list (left and right too, except on a slider or text box, which takes them itself). It wraps round. Each press moves exactly one item in list order.
  - The keys are handled in `OnPreviewKeyDown`, which runs before the focused control sees them. In `OnKeyDown` they never arrived: a focused Button answers arrows itself with Slate's own navigation. That jumps to whatever control is nearest on screen in that direction, and on the tilted buttons it skipped items (Main Menu to Master volume, past Quit).
  - `OnAnalogValueChanged` keeps the stick's axis. The stick also sends `Gamepad_LeftStick_*` key presses, which move the list; without this, Slate moved focus a second time from the axis.
  - A, Enter and Space press the focused button (Slate's own button handling).
  - B or Esc calls `NavBack`.
  - It lights the focused control.
  - It takes focus back if a click behind the menu took it, so the pad never drives the game behind an open menu. It leaves focus alone if another open menu has it (`NavOtherHasFocus`). Without that, pause opened over game setup fought it for focus every frame.
  - **Hover selects, and the selection is never lost** (21 December 2026, after Richard found the main menu's rim and its Accept on different buttons; plan in `Saved/plans/main_menu_focus.md`). `FocusIdx` is the one selection, and the yellow rim is always on exactly that control:
    - The mouse moving over a control selects it (`NavHoverIndex` in `NavTick`).
    - Moving off every control, or clicking empty space, keeps the last selection.
    - Keys and pad move on from the current selection; Accept presses the control with the rim.
    - A real mouse move hands back to the mouse anywhere on screen. `NavTick` polls `GetMousePositionOnPlatform` (`NavMouse`, `NavMouseTime`) because `OnMouseMove` only fires over the menu's hit-testable widgets. While the cursor is hidden after a pad press Slate reports it far off screen (-2^31); that is not a move.
    - It sets `bUsingGamepad` so prompt icons follow the device.
  - A child menu must not draw a hover selection of its own: read `FocusIdx` (the main menu's `Tick` now lights `Clamp(FocusIdx)` instead of picking the hovered button), and call `parent.NavPad` from an overriding `NavPad`.
  - Tested by script only, in PIE: main menu (the plan's 10 cases), pause and game setup. In game settings neither keys nor hover choose anything since 26 December 2026: only select does. Customise already worked this way (hover sets `Sel`, clicks off items do nothing).
- **A child menu must:**
  1. In `Construct` (and whenever its page or mode changes), call `NavClear`, then `NavAdd` once per visible control from top to bottom, then `NavDone(Start)`. `Start` is the index to focus, or -1 to stay on the focused control if it's still there.
  2. Call `NavTick` from its `Tick`.
  3. Override `NavBack`: close the menu, or go back a page.

  For example, the main menu's `ShowPage(Page, Start)` switches page and list together, and coming back from settings lands on the gear.
- **Button highlight:** `NavShow` tries each kind of control in its own function (a failed cast stops a graph). A `WBP_Button` lights itself (`SetFocused`: yellow rim, 7% bigger), so a new button needs nothing more. A plain sticker Button (only the gear now) swaps to a copy of its style with the `_Focus` sticker, from the menu's `FocusNames` / `FocusStyles`, which `Tools/menu_nav.py` (`await fill()`) fills: run it after adding or restyling one of those. The `_Focus` stickers come from `Tools/sticker_focus.py`.
- **Focus into a reusable widget:** `NavFocus` focuses the item in the list. `WBP_Button` is focusable and names its inner Button as its desired focus widget (`SetDesiredFocusWidget` in `Construct`), so the focus goes on to the Button and A, Enter and Space press it.
- **No engine focus box:** Slate draws its own thin blue rectangle round a control focused by keys or pad. Richard saw it on 17 December 2026 ("like I'm hitting tab"). `RenderFocusRule=Never` in `Config/DefaultEngine.ini` (Project Settings, User Interface, Render Focus Rule) turns it off, leaving only the yellow rim. The editor reads the setting at start-up.
- **Sliders:** `RequiresControllerLock` is off, so left and right change a focused slider straight away, 5% a step. Volumes are saved when the menu closes (`WBP_SoundSettings` `Destruct`), as well as at the end of a mouse drag. `WBP_SoundSettings.Light` lights a row.
- **A menu with its own grid** (customise) doesn't use the base: it takes UI only input and reads the keys itself (below). Its DONE is a `WBP_Pill` lit with `SetFocused`, the same yellow rim.
- **Opening:** pause and game setup still open in Game and UI input mode. The base keeps focus inside the menu, and the keys it handles never reach the game. Start (Options) still toggles pause, because the menu leaves that key unhandled.

### Key and button prompts

Never write a key's name in text (`[E]`, `(R1)`). Use a `UI/WBP_PromptLine` and put the action in braces: `Press {ready} when you're ready`. Each token is drawn as that action's key or button icon, and swaps between keyboard and gamepad as the player changes device. Built on 17 December 2026 and seen by script on keyboard, PlayStation and Xbox icons; **not tried with a real gamepad**, and the spectator lines haven't been seen on screen.

- **Use:** add a `WBP_PromptLine` where the text would go. Set `Line` in the designer for fixed words, or call `SetLine` from the graph (every frame is fine: it rebuilds only when the words or the device change). Style it with `FontSize`, `Ink`, `OutlineSize`, `OutlineInk`, `ShadowY` and `IconScale` (icon height as a multiple of the font size, 1.8 by default). It is one line and doesn't wrap, so keep a wrapping paragraph in a text block and put the keys under it.
- **Actions:** `boost`, `jump`, `ready`, `start`, `pause`, `next`, `prev`, `overview`, `setup`, `invite`, `interact`, `look`, `move`, and for menus `tabnext` (R1, RB, Tab), `tabprev` (L1, LB, nothing on keyboard), `primary` (L2, LT, Q), `secondary` (R2, RT, E), `spin` (right stick, left mouse button), `back` (Circle, B, Esc) and `select` (Cross, A, Enter). `BP_PlayerController_Base.KeyIcon(Action)` maps each to a texture for keyboard, PlayStation and Xbox. A new action is one more branch there. An unknown token draws nothing.
- **Which gamepad:** `PadGlyphs` on `BP_PlayerController_Base`, 0 Xbox, 1 PlayStation (the default, matching the old labels). **Nothing sets it in game yet**: there is no setting or detection. It can't be set on a PIE instance by script; to see Xbox icons, set it on the class default object before PIE and put it back to 1 afterwards. Don't reload the dirtied controller packages to clear the flag: `ReloadPackages` on them crashed the editor (21 December 2026).
- **`move`, `look` and `pause` (21 December 2026):** `move` is the WASD cluster on keyboard and the left stick with arrows on a pad; `look` is the mouse (`T_Key_Mouse_Look`) or the right stick with arrows; Xbox `pause` is `T_Xbox_Menu` (it used to draw nothing).
- **Icons:** `UI/Prompts/Keyboard`, `PlayStation` and `Xbox` (`T_Key_`, `T_PS_`, `T_Xbox_`), 51 textures from **Kenney Input Prompts 1.5 (CC0)** since 21 December 2026 (until then the Input Prompts Pack). Two scripts:
  - `Tools/prompt_icons_kenney.py` builds the PNGs into `Imports/UI/PromptsKenney` (tracked) from the pack, unzipped to `Imports/UI/KenneyInputPrompts` (git-ignored). It trims each icon, recolours it to the ink colour, adds the white sticker border so a dark key shows over a dark level, and writes `contact_sheet.png` for review.
  - `Tools/prompt_icons_kenney_import.py`: `import_all()` imports them in place over the old textures (UI group, editor-icon compression, mips on), and `repoint()` rewrites the `move`, `look` and `pause` branches of `KeyIcon`.
- **Made icons** (built by `prompt_icons_kenney.py` from pack parts, not single pack files): `T_Key_WASD` and `T_Key_Arrows` (key clusters), `T_PS_L_Move` / `T_PS_R_Move` / `T_Xbox_L_Move` / `T_Xbox_R_Move` (stick with four arrows), `T_Key_Enter_Wide`, `T_Key_Mouse_Look` (from `mouse_horizontal`: `mouse_move`'s hairline arrows vanished at hint size), and `T_PS_Options` / `T_PS_Share` (the glyph only, white on an ink disc, because Kenney's PS5 Options and Create buttons carry tiny words).
- **Key clusters are drawn bigger.** `WBP_PromptSeg` draws a texture whose name contains `WASD` or `Arrows` 1.4 times as tall as other icons, since each key in it is half the icon's height, and trims its slot's top and bottom by the extra so the line's height doesn't change.
- **Words beside an icon need lifting.** Lilita One's capitals sit below the middle of its line box, so words centred by the layout look low next to a key. `WBP_PromptSeg` lifts its words by 9% of the font size with a render translation. A separate text block beside a prompt line needs the same by hand (`ActionText` on the station card has -2.5 at size 28).
- Check any new icon at the size it will be drawn, about 34 pixels high in a hint line.
- **The main menu's hint strip** can't use `WBP_PromptLine` (its controller, `BP_Menu_PC`, isn't a `BP_PlayerController_Base`). Its icons sit in `HintBar` (an Overlay: the `HelpPill` behind a `HintRow` Horizontal Box), each in a slot sized to its texture's aspect, so wide keys keep their shape and the gaps are set once. `Tools/main_menu_hints.py` (`await hint_bar()`) builds it.
- **How to play card** (`HowCard` in `WBP_ScoreHUD`, rebuilt 17 December 2026 from a draft Richard picked): the game's text, a rule, then a Controls list with one row per action: its name, a picture of what it does, then its key. `HowJumpRow` shows when the controller's `bCanJump` is on and `HowBoostRow` when the HUD's `bHasBoost` is; with neither, the whole `HowControls` section hides (Zombie Tag). A new action is one more row and one more `ShowPart` line in `UpdateHow`, which both `Refresh` and `Tick` call (games with and without a score). A game can change the card for one player from that player's controller (`BP_PlayerController_Base`): `HowCardTitle` replaces HOW TO PLAY, `HowCardText` replaces the definition's line, and `bHowCardShow` shows the card during play too (Pins vs Balls: a card per side before each run). Leave them empty and off and the card behaves as before. The pictures are drawn by `Tools/action_icons.py` into `UI/Prompts/Actions` (`T_Act_Jump`, `T_Act_Boost`). Seen by script in Sumo, Cookie Run and Zombie Tag.
- **Help text has one format since 22 December 2026** ([minigame framework](../minigame-framework.md#help-text)): up to three rule lines. The countdown card shows them at size 20, wrapped at 380, with the tagline under them in blue (`HowTag`) and rows from the definition's `Controls`. It must stay narrow: at 500 it covered a ball in Zombie Tag. The rest of this entry is the older rule
- *Superseded:* **How to play text is a tagline, not instructions** (Richard, 17 December 2026): `HowToPlay` on a definition is a few words such as "Last ball standing!" or "Don't get infected!", shown at size 22 on one line. A new game's text should fit about 28 characters; longer wraps at 340. The text block has auto wrap off: with it on, a card with no Controls rows shrank to the title's width and wrapped a three word line.
- **Padding on a sticker card isn't what you see.** The card texture is a box brush with a shadow, so the white area is smaller than the widget and not centred in it: equal padding leaves content low and to one side. The station card took two tries by screenshot to reach 28, 21, 30, 29 (left, top, right, bottom). Judge it in a screenshot, not in numbers.
- **Show a draft before building a screen.** An HTML mock-up with the real font (`Imports/UI/LilitaOne-Regular.ttf`) and the icon PNGs (now `Imports/UI/PromptsKenney`) took minutes, and let Richard choose between three cards before any widget changed.
- **Pad and mouse in a menu:** don't poll the player controller (`WasInputKeyJustPressed`) for menu keys in Game and UI mode. Slate takes clicks over widgets and pad buttons for its own navigation first, so they never arrive. Give the menu UI only input focused on it and override `OnKeyDown`, `OnAnalogValueChanged` and the mouse events, as `WBP_Customise` does ([Customise](../customise.md#how-it-works)). Set the controller's `bUsingGamepad` from those handlers, since its own device check sees nothing in UI only mode. In `OnMouseMove`, set it false only when the cursor delta is nonzero: Slate sends a resting cursor a move every frame, which turned customise's pad prompts back to keys (fixed 21 December 2026).
- **Not converted:** the dev menu's hint line (F6, arrows, Enter), which is keyboard only.

## Asset naming

Follow the prefixes for new assets. Rename old ones only in the editor, followed by fixing up redirectors.

| Asset | Prefix |
|---|---|
| Blueprint | `BP_` |
| Game mode, game state, player state, controller | `BP_..._GM`, `_GS`, `_PS`, `_PC` |
| Static mesh | `SM_` (some existing meshes use `S_`) |
| Material, material instance | `M_`, `MI_` |
| Texture | `T_` |
| Niagara system, emitter | `NS_`, `NE_` (some existing assets use `PS_`) |
| Input action, mapping context | `IA_`, `IMC_` |
| Map landscape layer info | `..._LayerInfo` |

The board links the [Allar UE5 style guide](https://github.com/Allar/ue5-style-guide). Its main branch is written for UE4 and was last committed to in March 2022; its README points UE5 users to the `v2` branch (not reviewed). Treat it as background, not as current 5.9 guidance.

## Documenting a feature

1. State the problem and goal.
2. Write a user story.
3. Sketch a wireframe or mockup.
4. Write technical notes: how it works, data and algorithms.
5. Write player instructions.
6. Test with a few players and adjust.
7. Record known issues and workarounds.
8. Update the docs as the feature changes.
9. Keep them in the repo where they're easy to find.
10. Review them periodically.

## Links

- [Epic documentation](https://dev.epicgames.com/documentation/unreal-engine) (check the version selector says 5.9)
- [Epic Developer Community forums](https://forums.unrealengine.com/)
- [Unreal Slackers Discord](https://discord.com/invite/unreal-slackers)
- [r/unrealengine](https://www.reddit.com/r/unrealengine/)
- [Fab](https://www.fab.com/): replaced the Unreal Marketplace linked on the board
