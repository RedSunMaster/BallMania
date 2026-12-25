# Working in the editor by script

What has tripped up editing Ball Mania through the editor's MCP server. Play testing by script is in [minigame-framework.md](../minigame-framework.md#testing-by-script).

## Starting it

The MCP server doesn't start by itself. Launch the editor with `-ExecCmds="ModelContextProtocol.StartServer"`.

## Blueprint graph DSL

- `Edit` needs a revision from a `Read`, `Write` or `Edit` of the same scope. Compiling, adding a variable or reading another asset can make it stale: read again.
- Edit one event at a time (`EventGraph/<name>`; overrides are `self.<name>`). A large batch fails as a whole.
- `Write` adds or replaces the entries you give and keeps the rest, so new events can be written alone.
- If a positional argument fails to connect, name the pins: ``:`self` ``, ``:`NewRotation` ``.
- `or` and `and` need at least two arguments; `or` accepts three.
- `SpawnActorFromClass` pins differ by class (expose-on-spawn variables). Don't copy the arguments from a call that spawns something else.
- Variables are added and removed with `BlueprintToolset` (`AddVariable`, `RemoveVariable`), or added with `unreal.BlueprintEditorLibrary`.

- A pure node is run again for every node that reads it. A random pick used in a loop must be stored in a variable first, or it changes on each pass.
- The same catches any `bind` of a pure call that reads something you change later: an array length bound before adding to the array, or an `Array_Find` bound before removing the item, gives the new answer. Bowling's scorecard and leaver handling both broke this way. `set` a variable instead.
- `PrimitiveComponent` physics calls need named pins (``:`self` ``, ``:`NewVel` ``).
- `KismetMathLibrary.Ease` can't be placed by DSL; use `FInterpEaseInOut`.
- A text `Edit` that cuts through nested calls can still parse and compile while meaning something else: an extra argument is accepted without complaint. Read the statement back after the edit. Replacing the whole statement is safer than a slice of it.
- `KismetSystemLibrary.LineTraceSingle` works with the first four arguments only (`start end "TraceTypeQuery1" false`); bind `(hit blocked)` and break the hit with `GameplayStatics.BreakHitResult`. To skip actors, add the named pin ``:`ActorsToIgnore` (`|MakeArray` (`self.Target`))`` after the four (it reads back positionally); a trace down from a ball otherwise hits the ball itself (22 December 2026).
- A whole-asset `Write` holding only new entries kept the other entries but **dropped their comment boxes** (`BP_Character` lost four). Add new entries with `Write` and then check `ListCommentBoxes`, or add them with `Edit` on a fresh `Read`. Restore lost comments by `Edit`ing `; text` lines back in before saving.
- **The same goes for `;` comment lines** (22 December 2026): writing one event alone to `BP_ZT_PC` dropped the comments in its other events (16 → 4); `BP_RPS_Ball` went 14 → 8 and `BP_ZT_Ball` 9 → 7. Writing the whole document did not drop them. So `Read` the whole asset, change the text and `Write` all of it back. Count the comment lines before and after. To restore lost comments, take each entry from an older dump: use it if it matches the current one once comments are stripped, otherwise keep the current entry.
- A `LinearColor` has no `.r`/`.g`/`.b` accessors in the DSL (only vector and rotator parts are supported): `(bind (_r _g _b _a) (`KismetMathLibrary.BreakColor` c))`. An enum pin takes its value as a string: `"Movable"`, `"ECC_Camera"`, `"ECR_Ignore"`.
- To scale or move a placed static actor at run time without changing the map, call `SceneComponent.SetMobility` on its root with `"Movable"` first, on every machine (High and Dry's perches, `BP_HD_GS.ReceiveBeginPlay`).
- A variable only shows as a `SpawnActorFromClass` pin when it is both expose-on-spawn and instance editable (`SetVariableInstanceEditable`).
- Set a Blueprint variable's default by setting it on the class default object after compiling, then save; it survives later compiles.
- `"\n"` in a DSL string stays as a backslash and an n. For a line break, keep a String variable whose default is a newline (set on the class default object from Python) and join with it (`WBP_DevMenu.NL`).
- `Read` gives pure binds back inlined and other binds renamed (`_gs` came back as `_asbp_minigame_gs`), so an `Edit` written from your own source text misses. Read the scope and build the edit from what it returns.
- A call on an interface (`EnhancedInputSubsystemInterface.InjectInputVectorForAction`) needs named pins: positionally, the subsystem went to the first data pin, not `self`.
- `and`, `or` and a Select read all their inputs, whatever the first one says. `(and (IsValid x) (> (Member x) 0))` and `(SelectFloat (Height ball) 2000 (IsValid ball))` both raise "Accessed None" when the object is missing. Nest an `if`, or select between two objects that both exist and read from the result.
- An object being destroyed passes a cast but fails when used ("pending kill or garbage"). At a map change the game state is in that condition for a frame, so a tick that reads it needs `IsValid` on it first, not only a cast.
- **Before adding a variable to a shared parent, search every child for that name** (23 December 2026). `StealImmuneUntil` was added to `BP_Character` while `BP_MO_Ball` already had its own. The child then failed to compile each time it loaded and the editor renamed its copy to `StealImmuneUntil_0`. Search the `.uasset` files for the name (`grep -rl Name Content`), then compile everything from disk, which saves nothing: `UnrealEditor-Cmd.exe BallMania.uproject -run=CompileAllBlueprints -IgnoreFolder=/Engine -nullrhi -unattended`. It reads what is saved, so it works with the editor open.
- Setting a class default from Python marks the Blueprint unsaved even if you put the old value back.
- `set_editor_property` on a component of a ball in play (such as its movement's `velocity`) reruns the ball's construction and resets `ColorIndex` to -1, so it turns blue. Assign the attribute instead: `ball.character_movement.velocity = v` (23 December 2026).
- The log is written late: lines from a test's own teleport can land after you noted the file size (24 December 2026). When counting `Server: Error for`, skip lines whose `ServerLoc` is the spot you teleported to.
- After a play test, search `Saved/Logs/BallMania.log` for `Blueprint Runtime Error`: the node, graph and Blueprint are named on each line. Note the log's size before the test and read only what was added.
- A widget can read keys without taking focus: `PlayerController.WasInputKeyJustPressed` on its owning player in `Tick`. The dev menu works this way, so the input mode never changes.

- `make` works for some structs (`SlateColor`, `FontOutlineSettings`) but not for one with its own make function: a font is `SlateFontBlueprintLibrary.MakeSlateFontInfo`. `FindNodeReferences` with the struct's name finds it; `Schema` doesn't describe `make` forms at all.
- `bind` needs a node: `(bind x "text")` fails with "produced no output pin". Write the literal where it is used.
- A pure `bind` nobody reads is dropped when the entry is written, and an exec cast left without its `bind` stays as a bare statement. So after removing statements, read the entry again before editing it further: the text you hold no longer matches.
- A custom event or variable can't share a name with anything the parent class has. On a widget, `ResetCursor` (a function) and `Cursor` (a property) clash; the variable `Cursor` was silently not made, and the write then failed trying to connect an integer to `EMouseCursor`.
- `for` has no index form: count with a member variable (`LoopI`) set before the loop and increased at the end of its body, or loop over `(|MakeArray 0 1 2 ...)` when the numbers are known.
- A statement after an `if` inside a branch is moved out of the branch when the text is read back (it runs after the whole `if`, for every case). Put it before the inner `if` instead.
- **Never write a printed event back unchecked** (23 December 2026). `Edit` rebuilds the whole event from its text, and the text can be wrong. When an `else` holds an `if` followed by more steps, `Read` turns that `if` into an `elif` and prints the later steps after the whole chain, as if they ran for every case. A one-word edit then makes that true, with no compile error. It happened twice in Red Rag Rodeo: held rags were handed out (`Resolve`), and held rags also showed on the ground (the rag's Tick).
  - **Shape to look for:** an `if` with an `elif`, **with or without a final `else`**, followed by more steps at the same level. The text can't tell you which meaning is true, and a saved printout has the same fault. `python Saved/new_games/red-rag-rodeo/opus-review/misprint.py <exports>` lists them. The cause is in the engine's `BlueprintDslRaiseStructure.cpp` (`EShape::Branch`).
  - **Safe edit:** read the event and look for the shape. Without it, edit as usual. With it, put the new behaviour in a function or event it already calls, or move single links with `BlueprintToolset.DisconnectPins` and `ConnectPins`. If it must be edited as text, first put the misplaced steps back inside the `else`, taken from the source or the real links.
  - **Known branch ends:** `Tools/branch_ends.py` lists events where a branch must end (music in Lightning Rod and High and Dry, High and Dry's `WaveTick`, Stampede's `DrawTarget`, Rodeo's `Resolve`) and cuts a wrong join link by link. The HUD scripts call it before they save. Add an event there when you find another.
  - **Check:** compare the real links before and after, not the text. `links.py` in the same folder writes an event's flow from its pins (used on Red Rag Rodeo, Button It and Gate Crashers), and `allflow.py` with `allflow_diff.py` compares every link of a whole Blueprint. When writing new events, avoid the shape: put the later steps before the inner `if`, or in their own event.
- `Write` upserts: a document holding only the new entries adds them and leaves the rest, with a warning per entry left out. Changing an event's parameters makes every call to it read back with default arguments (`0 0 0`), so fix the callers after.
- **A pin left at its default is dropped from the printout** (24 December 2026): `(- 0.0 x)` reads back as `(- x)`, `(MakeVector x y 0.0)` as `(MakeVector x y)` and `(FClamp v 0.0 1.0)` as `(FClamp v)`. Write a negation as `(* -1.0 x)`, so the printout can't be misread.
- **Write a call's trailing default arguments out** (25 December 2026). `(SceneComponent.SetVisibility Wall Shown)` leaves out the last one, so the count fits a call on `self` and the target is read as the first value: "Could not connect ... to bNewVisibility". `(SceneComponent.SetVisibility Wall Shown false)` works.
- Because `Write` upserts, an event taken out of the source stays in the Blueprint: the board's old `LavaLuck` event is still in `BP_Board_GM` after its source was deleted. Delete a removed event by hand in the editor, or write a `:!delete` entry for it (see [Mouse in PIE and synthetic input](#mouse-in-pie-and-synthetic-input-22-december-2026)).
- A function graph made with `AddFunctionGraph` before writing is replaced by the `fn` form in a `Write` of only that entry; there is no duplicate.
- To cut a statement out of DSL text, find its whole balanced form, not its line: the line also carries the closing brackets of the `if` or `else` around it. `_` is a statement that does nothing and can stand in for it.
- `(cast X obj)` is an exec cast: when it fails, **the rest of the graph after it doesn't run**, though `Read` shows it like any `bind`. `WBP_MenuBase.NavShow` tried a Button cast and then a sound-card cast in one function, and a slider (not a Button) never reached the second. Give each cast its own small function (`NavShowButton`, `NavShowSound`), or put it last.
- `make Vector2D` fails ("has a native make function"): use `KismetMathLibrary.MakeVector2D`.
- A child Blueprint overrides its Blueprint parent's function with `AddFunctionGraph` of the same name: the new graph starts as a call to `parent.<name>`. Replace it with a `Write` of the `fn`. `unreal.BlueprintEditorLibrary.reparent_blueprint(bp, parent_class)` reparents (a widget onto a widget Blueprint with no layout of its own is fine).
- `AddVariable` doesn't know "Array of ButtonStyle". Give the struct's path (`/Script/SlateCore.ButtonStyle`) with `options={'containerType':'Array'}`.
- Engine structs take the word Structure: `AddVariable` refuses "Array of Rotator" but takes "Array of Rotator Structure" (and "Array of LinearColor Structure").
- `ListVariables` returns a plain list when called from `execute_python` (a dict with `variables` over MCP); handle both.

## Maps and asset paths

- **`EditorAssetLibrary.duplicate_asset` on a map only makes the copy in memory.** `EditorLoadingAndSavingUtils.load_map` reads from disk, so loading the copy failed without an error and left the previous map open. A build script then rebuilt and saved *that* map: on 19 December 2026 the minigame template was overwritten with the Magma Foundry board and had to be restored from git. Save the copy first (`save_asset(path, only_if_is_dirty=False)`), and have a build script check `get_editor_world().get_path_name()` before it changes anything (`magma_build._check_open`).
- **A package path with `//` in it is a fatal error that closes the editor** ("Attempted to create a package with name containing double slashes"). `load_asset(KIT + "/Engine/BasicShapes/Cube")` did it. Never put a folder in front of a path that may already be a full path.
- **Never pass `None` as the world to `SystemLibrary.execute_console_command`** (24 December 2026). `NetEmulation.PktLoss 0` sent that way failed an engine assertion and closed the editor. Pass `get_editor_world()`.
- After a crash, the editor writes to a new log (`BallMania_2.log`), so check the newest file in `Saved/Logs`. Relaunch with `-ExecCmds="ModelContextProtocol.StartServer"` (the executable is under `G:/Programs/Epic Games/UE_5.9/Engine/Binaries/Win64/`).
- `SceneCaptureToolset.Capture` with the editor world from `ListWorlds`, mode `Lit` and any camera location and rotation renders a map for review without touching the viewport.

## Changing a widget's class by script

`WidgetBlueprintEditorSubsystem.ReplaceWidgetWithTemplate` swaps a widget for another class and keeps its name, slot and variable. Do it in three steps, or the graph is left with broken nodes: remove the graph calls that only the old class has (`TextBlock.SetText`), replace the widget and compile, then write the new calls. A Border holds one child, so replacing is the only way to change its child without re-parenting. A user widget's instance-editable variables are set on the placed widget with `set_editor_property`.

Swapping Buttons for `WBP_Button` (17 December 2026, `Tools/ui_button.py`) added these:

- **Click events don't survive**, even though the new widget has an `OnClicked` with the same (empty) signature. The bound event stays bound to `Button.OnClicked`: `Read` calls it "On Clicked (None)" and then refuses the whole graph, because two entries share the label. Delete the `(event self.X.OnClicked ...)` entries first (`:!delete`), swap, and write them back; they then bind to the new widget's dispatcher.
- **References to a removed wrapper** (the SizeBox round each button) are left calling on `self`: `SetVisibility` with no target hides the whole menu. Point them at the inner widget before removing the wrapper (any widget can be shown or hidden).
- `ReplaceWidgetWithChild` removes a one-child panel and keeps its child in the panel's place; copy the panel's slot settings (padding, alignment, size) across afterwards.
- A panel's child must be moved out (`MoveWidget`) before the panel is replaced by a user widget, then put in the user widget's named slot with `SetNamedSlotContent` (host widget, slot name and the child's name: it finds and moves the existing widget).
- Reloading a package (`EditorLoadingAndSavingUtils.reload_packages`) did **not** undo unsaved changes to a widget Blueprint. Read and keep the DSL before a risky change; the host menu's `Refresh` had to be rebuilt by hand from fragments.
- `find_package_referencers_for_asset` kept listing the deleted widgets' textures until garbage was collected (`unreal.SystemLibrary.collect_garbage()`) and the Blueprints re-saved.
- **Bound-event handler names change with the widget's class:** in `WBP_Button` the inner click is `BndEvt__WBP_Button_Btn_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature`, called on the `WBP_Button`.

## Python (`execute_python`)

- The result is the value of the last expression, not a `result` variable. `print` output isn't returned.
- **Git Bash rewrites `/Game/...` arguments** into `C:/Program Files/Git/Game/...`. On 21 December 2026, a loop of map tests run that way silently stayed on the open map for every game. Set `MSYS_NO_PATHCONV=1` or pass map paths inside the script, and check the map each result reports.
- **A play session can change map under a test.** A round end or the lobby's ready-up travels it to another map, so its world names change. A clean-up that only stops worlds whose names it recorded will then leave its own session running. Record the window count as well, and don't call `execute_console_command` on a world recorded before the travel: the object is gone.
- Top-level `await` works in the script itself but not in code run with `exec(open(...).read())`, so pass a script's text as the content.
- A tool's result in Python is an object with the output schema's fields (`r['dsl']`, `r['revision']`), not wrapped in `returnValue`.
- `call_method` can run a Blueprint event but not a function that returns a value, and can't pass an `FKey` ("call() takes at most 0 arguments"). Add a test event that takes an index into a fixed list of keys (`WBP_Customise.PressKey`).
- A button's `OnClicked` handler can be run from Python: it is the function `BndEvt__<Blueprint>_<Button>_K2Node_ComponentBoundEvent_<n>_OnButtonClickedEvent__DelegateSignature`; find `n` with `unreal.find_object(None, cls.get_path_name() + ':' + name)` for n from 0, then `widget.call_method(name)`.
- After removing widgets from a widget tree by script, call `unreal.SystemLibrary.collect_garbage()` before adding new ones with the same names, or the names resolve to the removed widgets ("TopRow is not a valid Widget").
- A widget in a PIE world is found with `[o for o in unreal.ObjectIterator(cls) if o.get_world() == world]`; `WidgetBlueprintLibrary` isn't in Python. A widget's outer is its owner's `WidgetTree`, whose outer is the owning user widget.
- A `ProgressBar`'s colour is its style's fill tint times `FillColorAndOpacity`, so a pink tint can't be turned yellow at run time. Make the tint white and put the colour in `FillColorAndOpacity` (`WBP_SoundSettings`).
- `InputToolset.ApplyInput` feeds the player controller's input, not Slate: a menu in UI only mode never sees it. Call the menu's own handler instead.
- `GetCachedGeometry` reads zero while the editor isn't drawing the play window (driven by script in the background), so a geometry hit test can't be checked by script.
- `widget.get_desired_size()` does work in a script-driven PIE world (even for a hidden widget that was shown once), so a content-sized widget's height can be measured there.
- A Slate Box (9-slice) brush cuts its margins from the texture's actual pixel size; the brush's `ImageSize` does nothing to it. A margin of 0.25 on a 288 px texture is a 72 unit corner on any widget, and when two corners don't fit, only that direction is clamped, so round corners turn pointed. A texture-drawn pill therefore needed one texture per height; the **Rounded Box** draw type (half-height corners plus an outline) has no such limit, which is why the buttons now use it (`BFL_UI.MakePillLayer`). Measure a brush in a PIE capture rather than trusting its settings.
- A Rounded Box's outline ignores the widget's render opacity unless the outline's `bUseBrushTransparency` is on: the lobby faded to 0 during customise and left white pill outlines on screen.
  - With `bUseBrushTransparency` on, the outline's alpha is replaced by the tint's (`DrawElementTypes.cpp`). So a see-through outline needs it off and an outline colour with alpha 0; that one fades anyway, being invisible.
- The Rounded Box shader (`GetRoundedBoxElementColorInternal` in `SlateShaderCommon.ush`) fills the widget's rectangle to its edge and smooths the outer edge over 1 unit each side. Half of that smoothing is cut at the rectangle's edge, and a rotated rectangle's edge is not smoothed at all, so tilted pills had stair-stepped tops. Draw the shape inside the rectangle instead: a see-through outline a couple of units wide (`MakePillLayer`).
- A soft shadow texture never matched the pill: a 9-slice's ends are drawn at the texture's pixel size, so on a taller button the shadow's ends were flatter than the button's, and a blur that reached the texture's edge ended in a hard line. Draw a shadow with the same brush as the shape it belongs to.
- Driving menus by script: `WidgetExecutor.WidgetExecutorSubsystem.PressKey` sends real Slate key events (`Gamepad_DPad_Down` and so on) and reports which widget handled them. `SlateDebugger.SlateDebuggerSubsystem` `StartFocusRecording` / `GetFocusTimeline` lists every focus change and navigation. Together they found the menu skipping and the focus fight; calling `NavMove` directly had hidden both.
- `ReplaceWidgetWithTemplate` copies properties with the same name from the old widget to the new one. A Border's `Padding` landed on the new `WBP_Pill`'s own `Padding` (UserWidget has one), which pads the pill from outside: the customise chips came out 88 units too wide and overflowed the card, and three lobby cards and DONE had the same stray margin. `ui_button.py` now zeroes it after replacing. Check a converted widget's `padding` when its desired size is bigger than its contents.
- A Size Box's `width_override` and `height_override` set with `set_editor_property` don't take effect: the override flag stays off, and `WBP_LookTile` laid out at 94 × 78 instead of its square. Call `set_width_override()` / `set_height_override()`.
- A widget's `OnMouseMove` also fires every frame while the cursor rests over it (Slate's synthetic move, with a zero cursor delta). Logic that follows the mouse must check `PointerEvent_GetCursorDelta`, or a parked mouse keeps overriding pad and key input.
- A Scene Capture in Base Color mode writes alpha 0 (`SceneCapturePixelShader.usf`), so it can't give a cut-out by itself. With a show-only list, empty pixels are exactly black, which `M_UI_BallPortrait` uses as the mask.
- `ScrollBox.ScrollWidgetIntoView` does nothing for a widget shown in the same frame, since it has no layout yet: on opening a tab the cursor stayed off screen. `WBP_Customise.Refresh` works the offset out from the row instead.
- `ReplaceWidgetWithChild` drops the removed wrapper's visibility: two hidden main-menu buttons showed up after their SizeBoxes went. `convert()` now copies it.
- `UUserWidget` passes focus on to its desired focus widget only when it is itself focusable (`IsFocusable` on the class defaults, then `SetDesiredFocusWidget` in `Construct`; `NativeOnFocusReceived` in `UserWidget.cpp`). `DesiredFocusWidget` isn't reachable from Python.
- A widget Blueprint variable can't be called `Padding` (UserWidget has one): `WBP_Pill` uses `ContentPadding`.
- The widget editor's designer size (Fill Screen, Desired) isn't reachable from Python, so a small reusable widget previews stretched to a screen until it is set by hand.
- A widget can't be named `Tick`; it clashes with the event (`WBP_LookTile` uses `TickMark`).
- Passing a `KeyEvent` to a pin wanting an `InputEvent` (or an `AnalogInputEvent` to `GetKey`) works: the DSL puts in the conversion node itself.
- Rebuilding a widget tree with `customise_widgets.py` leaves the graph's widget nodes unconnected even when names are kept; rewrite the graph's entries after.
- **Reading a UV channel a mesh doesn't have is a fatal error that closes the editor.** `StaticMeshDescription.get_vertex_instance_uv(vi, 3)` on a three-channel mesh did it on 21 December 2026 ("Array index out of bounds"). Check `unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(mesh, 0)` first. `StaticMeshDescription` has no `get_vertex_instances`; loop `unreal.VertexInstanceID(i)` over `get_vertex_instance_count()`.
- In a material, a UV channel the mesh lacks reads as a copy of its last channel, not as zero.
- Importing a mesh while another session's PIE runs can give a mesh with 0 sections and no error. Wait for PIE to stop, check the section count and import again (`Tools/cookie_split_import.py` does this).
- Saving an asset while Play In Editor runs is refused ("The Editor is currently in a play mode"); save again after `StopPIE`.
- Imports go at the top level. `await asyncio.sleep` lets the game tick.
- `execute_python` takes `script={'language':'Python','content':...}`. It runs `await call_tool(name, **args)` for other tools.
- Stop PIE before changing a Blueprint. Adding a variable to `BP_PlayerController_Base` during a play test reinstanced the live controllers and crashed the editor. On 19 December 2026 running `board_setup.setup()` during PIE crashed it again: during PIE `does_asset_exist` returns False for assets that exist, so the script tried to make them again. `board_setup.py` now refuses to run while PIE worlds exist; give any setup script the same guard.
- Python drops a boolean's leading `b`, so `bInDraft` and `Draft` on one Blueprint clashed: `get_editor_property('Draft')` read the boolean. Don't give a boolean the same name as another variable with `b` in front.
- A module that uses `call_tool` loses it on reload: `call_tool` is a global of the `execute_python` script, not of an imported module. After `importlib.reload(race_wire_kit)`, set `race_wire_kit.call_tool = call_tool` before awaiting it, or it fails with a NameError. Its functions are coroutines, so `await` them; calling one without `await` silently does nothing.
- Long Blueprint DSL is easier to send from a file: write it to disk, then `call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=..., dsl=open(path).read())`. Inline in a tool call, its backticks and quotes broke the JSON.
- A widget's "Is Variable" isn't a Python property: use `UMGEditor.WidgetBlueprintEditorSubsystem.ToggleWidgetAsVariable`. Components are added to a Blueprint with `SubobjectDataSubsystem.add_new_subobject`, then set on `SubobjectDataBlueprintFunctionLibrary.get_object`.
- Setting an actor property from Python (`tags`, hidden in game) rebuilds its components and throws away collision changes made on the component just before (`set_collision_enabled`, `set_collision_response_to_channel`). Set the actor's properties first and the component's collision last, then read it back. `Tools/zombietag_build.py` lost its camera-ignore and no-collision settings this way.
- `execute_python` returns nothing if the script raises, including what it had gathered so far. Do the risky call last, or wrap it.
- An actor spawned by Python doesn't rerun its construction script when you set its properties, and there is no `rerun_construction_scripts` in Python. Moving it (`set_actor_location`) reruns it.
- PIE worlds come from `unreal.EditorLevelLibrary.get_pie_worlds(False)`; index 0 is the listen server. Actor names repeat across worlds: `BP_PvB_Character_C_22` in two worlds can be two different pawns, so find a player's pawn from `get_player_controller(world, 0)`.
- The tool's full name is `InputToolset.InputToolset.ApplyInput`. Its key presses don't reach Slate menus (the host menu ignored Enter); for those use `WidgetExecutor.WidgetExecutorSubsystem.PressKey` with `request={'key':'Enter'}`. A key press that makes the map change fails with "target world was destroyed": catch it and carry on.
- `InputToolset.ApplyInput` with `world` set drives that world's local player, so a PIE client can be played by script. A Pins vs Balls run lasts a few seconds, so wait for a state and act on it in one script.
- `ApplyInput` returns only after the keys are released, so the ball has already slowed. To read or screenshot something while a key is held, start it with `asyncio.ensure_future(call_tool(...))`, sleep, act, then await it.
- To test steering, push input every frame from the script's own loop (`pawn.add_movement_input(...)` then `await asyncio.sleep(0)`), on the machine that controls the pawn. Separate `ApplyInput` holds leave gaps that look like speed loss, and a sampler task running beside an awaited `call_tool` collected nothing. This skips the controller's input handling, so it tests the pawn, not the key mapping.
- With HOLD THE START saved on, a scripted round waits at the countdown for ever, and `bDevGo` can't be set from Python. Call the game mode's events instead: `gm.call_method('StartMatch')`, then `gm.call_method('StartRound')`.
- A Blueprint variable that isn't instance editable can be read from Python but not set. Call a custom event instead (`pawn.call_method('RideStart')`).
- The same goes for game state and Game Instance variables in Play In Editor: `set_editor_property` fails with "cannot be edited on instances". Give the game mode or Game Instance a dev event that sets them, and call that from the test (the board's `DevMode`, `DevJar`, `DevPurse` and GI `SetBoardMode`, 20 December 2026).
- A test that shortens a wait (such as the board's `RollWait`) doesn't change a timer that is already running. Call the event the timer would call (`DoRoll`) instead of waiting for it.
- In the editor's Python, `call_tool` returns an object, not a dict with `.get`: read `r["warnings"]`, not `r.get("returnValue")`.
- A script that relies on the injected `call_tool` global (such as `Tools/board_setup.py`) must be `exec`'d in the `execute_python` script, not imported.
- `Tools/board/mcp.py` is a small terminal client for the editor's MCP server: `read` and `write` (a DSL write and compile), `py` (runs a Python file in the editor and returns its last line's value) and `look out.png ex ey ez tx ty tz [fov]` (a scene capture of the editor world from a point toward a target).
- Custom event nodes are found by path, `<asset>.<name>:EventGraph.K2Node_CustomEvent_<n>`, for `GetEventReplication` and `SetEventReplication`; try `n` from 0 upward with `unreal.find_object`. The node's event name isn't readable from Python, but `GetNodeInfos` on the node gives a reference such as `entry Custom|Server_Roll`, so match on that (`Tools/board_setup.py`, `server_events()`), then confirm with `GetEventReplication`.
- **Never `set_editor_property` on a live ball's component in Play In Editor** (such as `velocity` on its Character Movement). It reruns the construction script: Blueprint variables reset every frame and the client logs "Attempted to access Ball ... not valid (pending kill or garbage)". Use `launch_character` and `add_movement_input` (22 December 2026).
- `unreal.Vector` has no `get_safe_normal`; divide by the length.
- A `Capture` camera placed blind is often inside a prop. Trace from the camera to the subject first and use the side that is clear.
- The editor can be shared with another session. "The Unreal Editor is running a slow task" can be someone else's build: read `Saved/Logs/BallMania.log` to see what is running, and check which map is open before starting PIE.

- `PrimitiveComponent.line_trace_component(start, end, trace_complex, show, single_sided)` returns `(location, normal, bone, hit)` with no hit flag in Python; a miss gives a zero location. Use it to place things on one mesh (the Magma terrain) without other actors getting in the way.
- A placed Static Mesh Actor with `use_default_collision` on takes its collision from the mesh again every time the map loads, so a `NoCollision` set by script is lost after a reload. Turn `use_default_collision` off first, then set the profile and channel responses (`magma_build.spawn()`), and check by reloading the map from disk.

- **PIE worlds in Python (22 December 2026).** Every PIE world has the same `get_name()`; key them by `get_path_name()` (`UEDPIE_0_...`). Widgets are found with `unreal.WidgetLibrary.get_all_widgets_of_class(world, unreal.UserWidget, False)` (there is no `WidgetBlueprintLibrary` in Python).
- `Tools/board/mcp.py write` compiles with the object path (`/Game/.../BP_X.BP_X`); the package path alone gave "not a valid object path" for both Blueprints and widgets (fixed 22 December 2026).
- `mcp.py py` prints at most 20,000 characters of the result, and a cut reply is not valid JSON: summarise inside the script.
- `mcp.py read` wants the object path (`/Game/.../BP_X.BP_X`); `mcp.py write` wants the package path (`/Game/.../BP_X`) and adds `.BP_X` itself for the compile.
- **A per-component fade in a material** (22 December 2026): Python has no `MaterialExpressionCustomPrimitiveData`, and `MaterialExpressionPrimitiveData` is a different node. Use a `MaterialExpressionScalarParameter` with `use_custom_primitive_data` on and `primitive_data_index` set. Drive it with `SetCustomPrimitiveDataFloat` on each component: one material instance serves many meshes, each with its own value. Through `DitherTemporalAA` into the opacity mask of a masked material it fades without sorting problems (`M_RPS_FenceFade`).
- **A card that faces the camera without a tick** (22 December 2026, `Tools/shade_parade_fire.py`): put a plane on the actor and move its corners with world position offset, using the camera's right and up. The mesh's own bounds don't follow, so turn on "use attach parent bound" or it is culled at some angles.
- **Reading custom stencil in a translucent Custom node** (22 December 2026, `Tools/shade_parade_fire.py`): wire a `SceneTexture` node for each buffer into the Custom node, or it is not bound; then call `SceneTextureLookup(ViewportUVToSceneTextureUV(uv, PPI_CustomStencil), PPI_CustomStencil, false)` anywhere on screen. It needs `r.CustomDepth=3`, which can also be set live from the console.
- **Volume textures from Python** (22 December 2026): create one with `VolumeTextureFactory`, set `source2d_texture`, and only then `source2d_tile_size_x` and `_y`. Setting the source guesses a tile size and overwrites yours, with no warning; check the asset's `Dimensions` tag.
- `StaticMeshDescription.get_triangle_vertices` returns three empty entries before the real three: use the last three.
- `set_editor_property` on a component of a live PIE actor can rebuild the actor. Move characters with `launch_character`, not by writing `velocity`.
- **Play In Editor tests leave their own map open** (the runner opens `Lobby`). A build script that checks for its map stops there, and the next capture shows the old material: load the map first, and read the script's output.
- `KismetMaterialLibrary` is `unreal.MaterialLibrary` in Python (`get_vector_parameter_value(world, mpc, name)` reads a collection in that world).
- `PrimitiveComponent.get_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA)` reads a response at run time.
- A scripted test that teleports a client-owned ball must set both copies: the server's copy and the client's own (`mypawn(client world)`). Otherwise the owner's moves pull it back. Shade Parade also needs `ResetTrail` after each teleport, or its anti-teleport check snaps the ball back.
- The test helpers live in the script's globals (`L` is the level editor subsystem in the PIE runner). A module-level `L = [...]` in a test broke `stop_pie` and left PIE running for the next script. Use distinctive names in tests.

### UI sharpness checks (22 December 2026)

- A `SaveGame`'s variables can't be set from Python either ("cannot be edited on instances"), so a test can't change the saved look through `load_game_from_slot`. The UI fix copied `Saved/SaveGames/Settings.sav`, wrote the int after `LookHat` (49 bytes after the name: size, flag byte and a 16-byte GUID come first), ran PIE, and copied the original back.
- A texture's mip count isn't in Python. Run the `ListTextures` console command and read the log: the second-last column is `NumMips`.
- `LevelEditorSubsystem.load_level` returns True even when the map doesn't exist, and stays on the open map ("Can't find file" in the log). Give the full package path (`/Game/BallMania/Maps/Sumo/Sumo`) and check `get_editor_world()` afterwards.
- `ddx`/`ddy` work in a UI-domain Custom node. Sample a render target with `Texture2DSampleLevel` at texel centres (`(floor(uv*T)+0.5)/T`) to get exact point samples from a bilinear sampler; filtered samples darken a black-masked capture's edges.
- `MaterialToolset.Recompile` takes `materialOrFunction`, `GetStatistics` takes `material`. `set_editor_property` already runs the property's post-edit change; Python has no `post_edit_change`.
- Saving an unchanged texture still rewrites its `.uasset` (`T_Key_R` this time). Revert a test change before it is saved, not after.
- Scale crops of captures up with nearest-neighbour (`PIL.Image.NEAREST`) to judge edges; any smoothing filter hides the stair steps you are looking for.

- To see what anti-aliasing does over time, save consecutive frames with the console command `shot filename=<path> -nosuffix` from a Slate post-tick callback, under a global time dilation of 0.0001. Don't pause: a paused view keeps its old history. Set `r.TSR.ShadingRejection.Flickering.AdjustToFrameRate 0` meanwhile, and throw the first few pictures away. Always run a control with `r.AntiAliasingMethod 0`. Judge only the part of the picture you mean: grass and water shimmer too. `shot` sent to a client's world still saved the host's window. See `Tools/mp_test/face_change.py`.
- To make TSR forget one object for a frame, let its material say it was far to the LEFT a frame ago (Previous Frame Switch into World Position Offset). Far to the right is stored as 0, which the engine reads as "no motion written", and nothing happens. `r.TSR.Resurrection` must be 0 too. `ShowFlag.VisualizeTemporalUpscaler 1` shows whether the motion arrives. See `Tools/face_crisp.py`.

## Enhanced Input in Blueprint subclasses

A child controller that handles an input action its parent also handles doesn't replace the parent's handler: both run. `BP_PvB_PC` handles `IA_Move` itself, so it sets `bCustomMove`, which turns off the base handler in `BP_PlayerController_Base`.

## Meshes and physics

- Reimporting a mesh with no `UCX_` hulls generates a convex hull again, alongside any simple collision you added. A rolling ball then hops like a die. Remove collisions and add the sphere after every import (`Tools/bowling_import.py` does).
- A `UUserWidget` rounded box defaults to half-height corners, which turns a tall thin bar into a petal. Use fixed radius.

## Scaling a level by script

Skip attached actors when moving and scaling a set of actors about a point. They already follow their parent, so doing both applies it twice: the bowling crowd's hats ended up outside the building.

- For lobby HUD captures, the separate PIE client's `client_window_width` and `client_window_height` control the client viewport. On this Windows setup 1280×718 and 1920×1078 gave 1280×720 and 1920×1080 PNGs. Check the actual image dimensions and restore the settings. The embedded host viewport ignored `new_window_width`.
- With more than one editor process, the live MCP server can be logging to `Saved/Logs/BallMania_2.log`. Check timestamps before interpreting a clean log.

## Board travel and rebuilding widgets

- PIE seamless travel can carry world time into the destination. Time a camera move from the controller’s mode change. Using world time directly skipped a three-second fly-in.
- A widget can render its designer examples before the first valid game-state tick. Collapse results and spectator panels in `Construct`, then let the normal draw event reveal them. Guard reads of the game state as well as the player during teardown.
- `GetWidgets` can list named-slot children with no panel parent. Removing the canvas also invalidates those entries. Remove just the known root and collect garbage before recreating names. After a tree rebuild, rewrite the HUD graph before compiling it because its old widget pins can be disconnected.

## Saving

Save after each change. A dropped session or a closed editor loses whatever wasn't saved, so check what survived before carrying on.

- Setting a widget's brush from Python (`find_object(None, "<path>.<Name>:WidgetTree.<Widget>").set_brush_from_texture(...)`) doesn't mark the Widget Blueprint dirty, so `save_loaded_asset` quietly skips it and the change is lost on restart. Call `bp.modify()` first, or save with `EditorAssetLibrary.save_asset(path, False)`, and check the `.uasset`'s time (22 December 2026: `WBP_JarRow` looked right in PIE but hadn't been written).

### Mouse in PIE and synthetic input (22 December 2026)

- The game captures the mouse permanently (`DefaultViewportMouseCaptureMode=CapturePermanently_IncludingInitialMouseDown`, `LockOnCapture`). While captured with the cursor hidden, `GetMousePosition` never changes, so logic that waits for the cursor to move never starts; and `GetInputMouseDelta` only has a value while the viewport holds capture. Detect a mouse move by either (the board fork does), then show the cursor with `SetInputMode_GameAndUIEx` and `bShowMouseCursor`, and put `SetInputMode_GameOnly` back afterwards.
- `WidgetExecutor.WidgetExecutorSubsystem` drives PIE viewports with real Slate mouse events, the host's editor viewport (`SViewport`, tagged `LevelEditorViewport`) as well as a client window (`SPIEViewport`, its path contains "Client 1"): `WidgetFinder` `StartService` then `Query` with `request={'query': ...}` finds them; `MouseMove` takes `request={'screenPosition':{x,y}}` and moves the real OS cursor; `Click` takes `request={'ref':..., 'position':{x,y}}` with 0 to 1 positions. Its results aren't wrapped in `returnValue`. Call `ReleaseHeldInput` after a test, or a button can stay down.
- A stray key in a probe opened the pause menu and the next synthetic click landed on QUIT, which ended PIE ("Cmd: quit"). Check what is on screen before clicking.
- To change a widget's design-time text or brush by script when you don't know its name: Python can't walk a `WidgetTree` (`root_widget` isn't exposed), but inside `execute_python` `await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets", widgetBlueprint={"refPath": "/Game/X/WBP_Y.WBP_Y"})` lists every widget; index the result as `r["widgets"]` (`r.get(...)` raises, the result isn't a plain dict) and `unreal.find_object(None, w["widget"]["refPath"])` gives the widget. The 22 December 2026 crumbs-and-cookies rename found the host menu's "JARS TO WIN" heading this way. Packages that the board's `assets()` only compiled are left dirty, not saved: save them (`EditorAssetLibrary.save_asset(path, False)`) or the next agent finds them unsaved.
- `unreal.GameplayStatics.break_hit_result` doesn't exist in Python; use `hit.to_tuple()`.
- The DSL can delete an entry: write `(event \`Name\` :!delete)`; the board's generated files use this to remove events whose source was taken out (for example the fork tag events in `BP_BoardForkArrows` and `WBP_BoardHUD`). A widget can be taken out of a Widget Blueprint with the widget tools' `RemoveWidget`.

### Board camera and travel checks

`CaptureGameViewport` caps output dimensions. It does not enforce the aspect ratio. Set PIE client dimensions before starting, restore them after the test, and check the actual PNG dimensions. The embedded editor viewport can stay ultrawide. During seamless travel a cached array of level actors can outlive its entries. Validate each actor and mesh before rotating local puck graphics. Blueprint DSL `range` excludes its upper bound, so use count + 1 for one-based rankings.

### Board dice in PIE

- Destroying an actor inside a Blueprint event leaves later execution pins active. `BP_BoardDie` now disables its tick and sets a short lifespan when the roll-off ends. Destroying it inline caused pending-kill errors on the mesh and ring visibility nodes.
- A UI material cannot be assigned directly to a mesh. `board_setup.dress_faces` duplicates the studio material into the board folder, changes to unlit surface and routes opacity to opacity mask. Engine Plane U follows local +X and V follows +Y. Rotate the plane into the camera-facing frame before applying the inverse face rotation.
- `CaptureGameViewport` takes real time. For a burst, slow both worlds and log game seconds and quaternions. Wait for each world's replicated reveal before comparing results, particularly with multiple PIE windows and packet lag.

### Crater build checks

- Check for PIE before each awaited import in a shared editor. A different session can start after the initial guard. ImportFile can return a mesh with zero LOD0 sections and the save can fail during play. Check section count, the save result and the saved package before rebuilding a map. Reimport interrupted meshes outside PIE.
- The Crater geometry audit reads LOD0 sections in editor Python. Warnings about CPU access in a cooked build do not require enabling CPU access for an editor-only audit. A component camera trace misses collision-disabled scenery. Test the transformed triangles too.

### Meltdown build checks

- Before requesting PIE, capture the editor world object and path, a unique run token and the expected window count. In PIE, `get_editor_world()` can return None and report an error. Keep the original reference and bind the session to the game instances on the expected starting map. They survive travel. Only the script that started play should request the end, after checking the token, map and every live instance again. Two windows can both be named Meltdown. Log their full paths.
- In Blueprint DSL a pure expression bound to a name can run again at each use. Meltdown wrote the current time between refilling the horizontal and vertical movement allowances. The second subtraction then returned zero and every ball stopped at the shaft edge. Update the timestamp after both calculations.
- Look at the reversed mesh in PIE. A negative Y scale passed the transform assertions but hid a one-sided sheet from above. Meltdown uses a private two-sided swirl material. Check the actual image data in catalogue renders too. A completed render target export yielded transparent black here, so the staged shot uses SceneCaptureToolset.Capture.

### Profiling a client on its own (21 December 2026)

- In one-process PIE every frame pays for the editor's Slate UI (12 to 14 ms here) and a scene render per viewport, so its frame time hides a game's own cost. `PerfToolset.StatsToolset.GetFrameTree` (min 0.02 ms, depth 40) shows where the time goes; sum the top-most scopes by name (`Tools/mp_test/cc_perf2.py`).
- For a client's real frame time, run it as its own process: `LevelEditorPlaySettings.run_under_one_process` False and `additional_launch_parameters` `-nosteam -csvCaptureFrames=N -ExecCmds="t.MaxFPS 144"` (`Tools/mp_test/cc_perf_proc.py`). Without `-nosteam` the `-game` process uses the SteamSockets driver and times out connecting to the editor's host. The CSV goes to `%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Profiling/CSV/`, not the project; it is created at the start and only complete when the client's log (`Saved/Logs/BallMania_PIEGame1.log`) says "Capture Ended", so keep PIE running until then. Line the frames up with the host by the client log's `SeamlessTravel to:` time against the host's `servertravel`. Restore the play settings afterwards.
- The CSV's `EVENTS` column can be longer than Python's default CSV field limit: `csv.field_size_limit(10**9)`.
- **Starting a client in its own process saves every dirty package first**, with no prompt when run by script, so the new process loads current content. On 21 December 2026 this saved another agent's unfinished `BP_MD_Ember`. Check that nothing is dirty before turning off "run under one process" (`cc_perf_proc.py` now refuses to run otherwise).

## Changing an inherited component on one child Blueprint

`SubobjectDataBlueprintFunctionLibrary.get_object` on an inherited component returns the parent's own template, so setting a property there changes every child (22 December 2026: a Lightning Rod setting landed on `BP_Character`). Use `get_object_for_blueprint(data, child_bp)`, assert the child's name is in the returned path, and check the dirty packages before saving.

## Two editors on one project (23 December 2026)

- **An editor holds open every package it has loaded, so two editors on one project can only save assets the other hasn't loaded.** The save fails with "Error saving" in the log, and `save_asset` returns `False` after about 5 s: check it. For half an hour every HUD change lived only in memory because the return value was ignored. Compare the file's timestamp too. Close the other editor to save; don't rename or replace a locked file. Until then `Saved<suffix>/Autosaves` holds copies.
- Launch the second with `-ModelContextProtocolPort=8001 -saveddirsuffix=HUD1`; its folder is `Saved_HUD1`. Set `UE_MCP_URL` in **every** shell call: the setting doesn't carry over, and a script without it talks to the first editor.
- The Designer preview without a screen: `UMGEditor.WidgetBlueprintEditorSubsystem.ExportWidgetPreviewToPNG`. It draws widgets that are hidden in play, so the graph's PreConstruct has to hide them at design time.
- A `for` over `(range N)` reads `N` again every time round. A loop that shrinks `N` stops halfway: give it a fixed count.

## Dressing the Hey Presto theatre (23 December 2026)

- `execute_python` refuses an `import` line inside a function ("imports must be at the top level"). `__import__("unreal")` works.
- `SceneCaptureToolset.Capture` of the editor world is brighter and bluer than the play window. Judge lighting with `CaptureGameViewport` in play.
- `get_actor_bounds` on a trigger includes its editor icon. To size a `BP_BreakawayEliminationZone`, measure its `BoxComponent` with `SystemLibrary.get_component_bounds`.
- `line_trace_component` returned `None` on a miss here, not a zero location.

## An installer that can be run again (Hey Presto, 24 December 2026)

Pattern: `Saved/playtest24/hey-presto/install.py`. It ran on the real editor without a fault, twice.

- `ListVariables` gives a variable's `name` and `bWritable`, no type. `AddVariable` on an existing variable does nothing when the type is the same and raises when it isn't: call it for every variable as the type check.
- `CompileBlueprint` raises on errors; what it returns are warnings.
- End each editor script with a marker of your own and look for it. "The Unreal Editor is running a slow task" comes back as ordinary text.
- Write down each event as the editor prints it after writing, and compare with that next time. Then unfinished work of your own isn't taken for somebody else's.
- **`IsValid` after a cast:** at a change of map a player state or game state still casts while it is being destroyed, and reading it logs an error. Check both.
- **A partial DSL `Write` drops the comments of every event it isn't given** (24 December 2026). `Tools/customise_wear.py`'s `write()` sends the commented events along unchanged and checks that nothing else moved.
- **Never call `set_editor_property` on a component of a live PIE ball.** It runs construction again, destroys the worn meshes and floods the log with `TRASH_StaticMeshComponent` errors.
- **Ctrl held while play starts makes the host a spectator** (plain `PlayerController`, no ball): `PlayLevel.cpp`, "If control is pressed". It isn't the map load, as this page said before. `start_pie` checks for it and tries once more, and `who_has_no_ball()` names the window without a ball (26 December 2026; the spectator start was made with Simulate, not by holding the key).
- Boost is off in the Lobby. In a minigame `TryBoost` or the LeftShift key works; run `StartRound` again until `Phase` is 1 when HOLD THE START is saved on.
- A widget put in a named slot (`WBP_Pill`'s Content) has no slot of its own to align with: put it in a box first.
