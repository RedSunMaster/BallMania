# Conventions and resources

## UI style

"Sticker book". Richard, 15 December 2026: screens needn't be identical, but the look is consistent throughout the game. Textures and the font (`F_Sticker`, Lilita One) are in `Content/BallMania/UI/Style`.

| Element | Look |
|---|---|
| Button | A pill: `T_Pill_<Colour>` with its `_Hover`, `_Down` and `_Focus`, white text with a soft shadow, tilted 1 to 3 degrees. Bright colours for actions, Slate for back and close. Give it a fixed height (a SizeBox) |
| One-line strip or chip (ready prompt, hint line, title tag, station prompt) | `T_Pill_White` (or a colour), with side padding at least half its height plus 8 so the words clear the round ends |
| Card or panel | `T_Sticker_White`, box margin 0.34, tilted 1 to 3 degrees, deeper padding at the bottom. Dark ink text, pink titles, blue hints |
| Menu over play | A card in the middle with a background blur behind (pause, game setup) |
| Text straight on the world | White with a dark purple outline and shadow. Big headlines are pink with a white outline |
| Bars | Rounded pill with a dark outline and pink fill |
| Focus (pad or keys on a control) | The sticker's `_Focus` texture: the hover sticker with a thick sun-yellow rim (255, 200, 30), and the control grows 7%. A sound slider's whole row grows 6% and its bar turns the same yellow |

Don't leave an engine default (grey button, stock progress bar) on screen.

**Pills, not squashed boxes** (Richard, 17 December 2026). The square stickers are 9-slice boxes, and on anything shorter than their two corners the corners squash into pointed ovals, and the words run into the ends. A pill brush is drawn as a Box with margins 0.25 left and right, 0 top and bottom, and an image size of (2h, h) for a widget h high, so its ends keep their shape at any size and only the middle stretches. The ends are blunted (superellipse halves, `END` 2.8 in the script), not half-circles: Richard found true half-circle ends still read as pointed on a long, tilted button. `Tools/pill_stickers.py` draws the pills (`make`), imports them (`import_pills`) and converts the widgets listed in it (`await apply()`). Buttons take h from their SizeBox. Strips are content-sized, so their h was measured in play (`get_desired_size()`) and is listed in the script: **after changing a strip's font or padding, measure it again and rerun `apply()`**, then `Tools/menu_nav.py` `fill()` for the focus styles. Square stickers stay for cards and panels with several lines, and for the customise tabs.

### Menu navigation (pad and keys)

Every menu works with the pad and keys as well as the mouse (Richard, 17 December 2026). The one exception is the dev menu, which is keyboard only. Built 17 December 2026; tested by script on the main menu (all three pages), pause, game setup and customise; **not tried with a real gamepad or by hand**.

- **Base:** a menu with buttons is a child of `UI/WBP_MenuBase` (main menu, pause and game setup are). The base has no layout, only the navigation:
  - It keeps a list of the menu's controls in screen order and gives focus to one of them.
  - D-pad, left stick and arrow keys move up and down the list (left and right too, except on a slider, which takes them itself). It wraps round.
  - A, Enter and Space press the focused button (Slate's own button handling).
  - B or Esc calls `NavBack`.
  - It lights the focused control.
  - It takes focus back if a click behind the menu took it, so the pad never drives the game behind an open menu.
  - It hides the highlight once the mouse moves (hover takes over), and sets `bUsingGamepad` so prompt icons follow the device.
- **A child menu must:**
  1. In `Construct` (and whenever its page or mode changes), call `NavClear`, then `NavAdd` once per visible control from top to bottom, then `NavDone(Start)`. `Start` is the index to focus, or -1 to stay on the focused control if it's still there.
  2. Call `NavTick` from its `Tick`.
  3. Override `NavBack`: close the menu, or go back a page.

  For example, the main menu's `ShowPage(Page, Start)` switches page and list together, and coming back from settings lands on the gear.
- **Button highlight:** each menu's class defaults hold `FocusNames` / `FocusStyles`, copies of each button's style with the `_Focus` sticker as Normal and Hovered. `Tools/menu_nav.py` (`await fill()`) fills them: **run it after adding a button to a menu or changing its colour**. The `_Focus` textures come from `Tools/sticker_focus.py`, which paints the rim onto the hover stickers. A button not in the list still grows, but without the rim.
- **No engine focus box:** Slate draws its own thin blue rectangle round a control focused by keys or pad. Richard saw it on 17 December 2026 ("like I'm hitting tab"). `RenderFocusRule=Never` in `Config/DefaultEngine.ini` (Project Settings, User Interface, Render Focus Rule) turns it off, leaving only the yellow rim. The editor reads the setting at start-up.
- **Sliders:** `RequiresControllerLock` is off, so left and right change a focused slider straight away, 5% a step. Volumes are saved when the menu closes (`WBP_SoundSettings` `Destruct`), as well as at the end of a mouse drag. `WBP_SoundSettings.Light` lights a row.
- **A menu with its own grid** (customise) doesn't use the base: it takes UI only input and reads the keys itself (below). It still uses the same yellow focus sticker on its DONE button.
- **Opening:** pause and game setup still open in Game and UI input mode. The base keeps focus inside the menu, and the keys it handles never reach the game. Start (Options) still toggles pause, because the menu leaves that key unhandled.

### Key and button prompts

Never write a key's name in text (`[E]`, `(R1)`). Use a `UI/WBP_PromptLine` and put the action in braces: `Press {ready} when you're ready`. Each token is drawn as that action's key or button icon, and swaps between keyboard and gamepad as the player changes device. Built on 17 December 2026 and seen by script on keyboard, PlayStation and Xbox icons; **not tried with a real gamepad**, and the spectator lines haven't been seen on screen.

- **Use:** add a `WBP_PromptLine` where the text would go. Set `Line` in the designer for fixed words, or call `SetLine` from the graph (every frame is fine: it rebuilds only when the words or the device change). Style it with `FontSize`, `Ink`, `OutlineSize`, `OutlineInk`, `ShadowY` and `IconScale` (icon height as a multiple of the font size, 1.8 by default). It is one line and doesn't wrap, so keep a wrapping paragraph in a text block and put the keys under it.
- **Actions:** `boost`, `jump`, `ready`, `start`, `pause`, `next`, `prev`, `overview`, `setup`, `invite`, `interact`, `look`, `move`, and for menus `tabnext` (R1, RB, Tab), `tabprev` (L1, LB, nothing on keyboard), `primary` (L2, LT, Q), `secondary` (R2, RT, E), `spin` (right stick, left mouse button), `back` (Circle, B, Esc) and `select` (Cross, A, Enter). `BP_PlayerController_Base.KeyIcon(Action)` maps each to a texture for keyboard, PlayStation and Xbox. A new action is one more branch there. An unknown token draws nothing.
- **Which gamepad:** `PadGlyphs` on `BP_PlayerController_Base`, 0 Xbox, 1 PlayStation (the default, matching the old labels). **Nothing sets it in game yet**: there is no setting or detection. Xbox has no icon for `pause` (the pack has no Menu button).
- **Icons:** `UI/Prompts/Keyboard`, `PlayStation` and `Xbox` (`T_Key_`, `T_PS_`, `T_Xbox_`), 198 textures from the Input Prompts Pack: the dark `Alt` keyboard keys and `Alt 2` pads, which match the ink colour. `Tools/prompt_icons.py` trims each to its drawing and adds a white sticker border so a dark key shows over a dark level; `Tools/prompt_icons_import.py` imports them. The PNGs are in `Imports/UI/Prompts`; the pack itself isn't in the repo. `T_Key_Enter_Wide` is made by the script (the pack's Enter keys are L-shaped or tall).
- **Words beside an icon need lifting.** Lilita One's capitals sit below the middle of its line box, so words centred by the layout look low next to a key. `WBP_PromptSeg` lifts its words by 9% of the font size with a render translation. A separate text block beside a prompt line needs the same by hand (`ActionText` on the station card has -2.5 at size 28).
- **Made icons:** two keyboard icons are built by `prompt_icons.py`, not taken from the pack: `T_Key_Enter_Wide`, and `T_Key_Mouse_Look` for `look` (mouse with a white wheel, bold button lines and an arrow each side). The pack's plain mouse was a dark blob at hint size and its move-the-mouse icons have hairline arrows. Check any new icon at the size it will be drawn, about 34 pixels high in a hint line.
- **How to play card** (`HowCard` in `WBP_ScoreHUD`, rebuilt 17 December 2026 from a draft Richard picked): the game's text, a rule, then a Controls list with one row per action: its name, a picture of what it does, then its key. `HowJumpRow` shows when the controller's `bCanJump` is on and `HowBoostRow` when the HUD's `bHasBoost` is; with neither, the whole `HowControls` section hides (Zombie Tag). A new action is one more row and one more `ShowPart` line in both `Refresh` and `Tick`, which each drive the card (games with and without a score). The pictures are drawn by `Tools/action_icons.py` into `UI/Prompts/Actions` (`T_Act_Jump`, `T_Act_Boost`). Seen by script in Sumo, Cookie Run and Zombie Tag.
- **How to play text is a tagline, not instructions** (Richard, 17 December 2026): `HowToPlay` on a definition is a few words such as "Last ball standing!" or "Don't get infected!", shown at size 22 on one line. A new game's text should fit about 28 characters; longer wraps at 340. The text block has auto wrap off: with it on, a card with no Controls rows shrank to the title's width and wrapped a three word line.
- **Padding on a sticker card isn't what you see.** The card texture is a box brush with a shadow, so the white area is smaller than the widget and not centred in it: equal padding leaves content low and to one side. The station card took two tries by screenshot to reach 28, 21, 30, 29 (left, top, right, bottom). Judge it in a screenshot, not in numbers.
- **Show a draft before building a screen.** An HTML mock-up with the real font (`Imports/UI/LilitaOne-Regular.ttf`) and the icon PNGs from `Imports/UI/Prompts` took minutes, and let Richard choose between three cards before any widget changed.
- **Pad and mouse in a menu:** don't poll the player controller (`WasInputKeyJustPressed`) for menu keys in Game and UI mode. Slate takes clicks over widgets and pad buttons for its own navigation first, so they never arrive. Give the menu UI only input focused on it and override `OnKeyDown`, `OnAnalogValueChanged` and the mouse events, as `WBP_Customise` does ([Customise](../customise.md#how-it-works)). Set the controller's `bUsingGamepad` from those handlers, since its own device check sees nothing in UI only mode.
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
