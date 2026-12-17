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
- `KismetSystemLibrary.LineTraceSingle` works with the first four arguments only (`start end "TraceTypeQuery1" false`); bind `(hit blocked)` and break the hit with `GameplayStatics.BreakHitResult`.
- A whole-asset `Write` holding only new entries kept the other entries but **dropped their comment boxes** (`BP_Character` lost four). Add new entries with `Write` and then check `ListCommentBoxes`, or add them with `Edit` on a fresh `Read`. Restore lost comments by `Edit`ing `; text` lines back in before saving.
- A variable only shows as a `SpawnActorFromClass` pin when it is both expose-on-spawn and instance editable (`SetVariableInstanceEditable`).
- Set a Blueprint variable's default by setting it on the class default object after compiling, then save; it survives later compiles.
- `"\n"` in a DSL string stays as a backslash and an n. For a line break, keep a String variable whose default is a newline (set on the class default object from Python) and join with it (`WBP_DevMenu.NL`).
- `Read` gives pure binds back inlined and other binds renamed (`_gs` came back as `_asbp_minigame_gs`), so an `Edit` written from your own source text misses. Read the scope and build the edit from what it returns.
- A call on an interface (`EnhancedInputSubsystemInterface.InjectInputVectorForAction`) needs named pins: positionally, the subsystem went to the first data pin, not `self`.
- `and`, `or` and a Select read all their inputs, whatever the first one says. `(and (IsValid x) (> (Member x) 0))` and `(SelectFloat (Height ball) 2000 (IsValid ball))` both raise "Accessed None" when the object is missing. Nest an `if`, or select between two objects that both exist and read from the result.
- An object being destroyed passes a cast but fails when used ("pending kill or garbage"). At a map change the game state is in that condition for a frame, so a tick that reads it needs `IsValid` on it first, not only a cast.
- After a play test, search `Saved/Logs/BallMania.log` for `Blueprint Runtime Error`: the node, graph and Blueprint are named on each line. Note the log's size before the test and read only what was added.
- A widget can read keys without taking focus: `PlayerController.WasInputKeyJustPressed` on its owning player in `Tick`. The dev menu works this way, so the input mode never changes.

- `make` works for some structs (`SlateColor`, `FontOutlineSettings`) but not for one with its own make function: a font is `SlateFontBlueprintLibrary.MakeSlateFontInfo`. `FindNodeReferences` with the struct's name finds it; `Schema` doesn't describe `make` forms at all.
- `bind` needs a node: `(bind x "text")` fails with "produced no output pin". Write the literal where it is used.
- A pure `bind` nobody reads is dropped when the entry is written, and an exec cast left without its `bind` stays as a bare statement. So after removing statements, read the entry again before editing it further: the text you hold no longer matches.
- A custom event or variable can't share a name with anything the parent class has. On a widget, `ResetCursor` (a function) and `Cursor` (a property) clash; the variable `Cursor` was silently not made, and the write then failed trying to connect an integer to `EMouseCursor`.
- `for` has no index form: count with a member variable (`LoopI`) set before the loop and increased at the end of its body, or loop over `(|MakeArray 0 1 2 ...)` when the numbers are known.
- A statement after an `if` inside a branch is moved out of the branch when the text is read back (it runs after the whole `if`, for every case). Put it before the inner `if` instead.
- `Write` upserts: a document holding only the new entries adds them and leaves the rest, with a warning per entry left out. Changing an event's parameters makes every call to it read back with default arguments (`0 0 0`), so fix the callers after.
- A function graph made with `AddFunctionGraph` before writing is replaced by the `fn` form in a `Write` of only that entry; there is no duplicate.
- To cut a statement out of DSL text, find its whole balanced form, not its line: the line also carries the closing brackets of the `if` or `else` around it. `_` is a statement that does nothing and can stand in for it.
- `(cast X obj)` is an exec cast: when it fails, **the rest of the graph after it doesn't run**, though `Read` shows it like any `bind`. `WBP_MenuBase.NavShow` tried a Button cast and then a sound-card cast in one function, and a slider (not a Button) never reached the second. Give each cast its own small function (`NavShowButton`, `NavShowSound`), or put it last.
- `make Vector2D` fails ("has a native make function"): use `KismetMathLibrary.MakeVector2D`.
- A child Blueprint overrides its Blueprint parent's function with `AddFunctionGraph` of the same name: the new graph starts as a call to `parent.<name>`. Replace it with a `Write` of the `fn`. `unreal.BlueprintEditorLibrary.reparent_blueprint(bp, parent_class)` reparents (a widget onto a widget Blueprint with no layout of its own is fine).
- `AddVariable` doesn't know "Array of ButtonStyle". Give the struct's path (`/Script/SlateCore.ButtonStyle`) with `options={'containerType':'Array'}`.

## Changing a widget's class by script

`WidgetBlueprintEditorSubsystem.ReplaceWidgetWithTemplate` swaps a widget for another class and keeps its name, slot and variable. Do it in three steps, or the graph is left with broken nodes: remove the graph calls that only the old class has (`TextBlock.SetText`), replace the widget and compile, then write the new calls. A Border holds one child, so replacing is the only way to change its child without re-parenting. A user widget's instance-editable variables are set on the placed widget with `set_editor_property`.

## Python (`execute_python`)

- The result is the value of the last expression, not a `result` variable. `print` output isn't returned.
- Top-level `await` works in the script itself but not in code run with `exec(open(...).read())`, so pass a script's text as the content.
- A tool's result in Python is an object with the output schema's fields (`r['dsl']`, `r['revision']`), not wrapped in `returnValue`.
- `call_method` can run a Blueprint event but not a function that returns a value, and can't pass an `FKey` ("call() takes at most 0 arguments"). Add a test event that takes an index into a fixed list of keys (`WBP_Customise.PressKey`).
- A button's `OnClicked` handler can be run from Python: it is the function `BndEvt__<Blueprint>_<Button>_K2Node_ComponentBoundEvent_<n>_OnButtonClickedEvent__DelegateSignature`; find `n` with `unreal.find_object(None, cls.get_path_name() + ':' + name)` for n from 0, then `widget.call_method(name)`.
- A widget in a PIE world is found with `[o for o in unreal.ObjectIterator(cls) if o.get_world() == world]`; `WidgetBlueprintLibrary` isn't in Python. A widget's outer is its owner's `WidgetTree`, whose outer is the owning user widget.
- A `ProgressBar`'s colour is its style's fill tint times `FillColorAndOpacity`, so a pink tint can't be turned yellow at run time. Make the tint white and put the colour in `FillColorAndOpacity` (`WBP_SoundSettings`).
- `InputToolset.ApplyInput` feeds the player controller's input, not Slate: a menu in UI only mode never sees it. Call the menu's own handler instead.
- `GetCachedGeometry` reads zero while the editor isn't drawing the play window (driven by script in the background), so a geometry hit test can't be checked by script.
- `widget.get_desired_size()` does work in a script-driven PIE world (even for a hidden widget that was shown once), so a content-sized widget's height can be measured there (`Tools/pill_stickers.py` STRIPS).
- A widget can't be named `Tick`; it clashes with the event (`WBP_LookTile` uses `TickMark`).
- Passing a `KeyEvent` to a pin wanting an `InputEvent` (or an `AnalogInputEvent` to `GetKey`) works: the DSL puts in the conversion node itself.
- Rebuilding a widget tree with `customise_widgets.py` leaves the graph's widget nodes unconnected even when names are kept; rewrite the graph's entries after.
- Saving an asset while Play In Editor runs is refused ("The Editor is currently in a play mode"); save again after `StopPIE`.
- Imports go at the top level. `await asyncio.sleep` lets the game tick.
- `execute_python` takes `script={'language':'Python','content':...}`. It runs `await call_tool(name, **args)` for other tools.
- Stop PIE before changing a Blueprint. Adding a variable to `BP_PlayerController_Base` during a play test reinstanced the live controllers and crashed the editor.
- Python drops a boolean's leading `b`, so `bInDraft` and `Draft` on one Blueprint clashed: `get_editor_property('Draft')` read the boolean. Don't give a boolean the same name as another variable with `b` in front.
- A module that uses `call_tool` loses it on reload: `call_tool` is a global of the `execute_python` script, not of an imported module. After `importlib.reload(race_wire_kit)`, set `race_wire_kit.call_tool = call_tool` before awaiting it, or it fails with a NameError. Its functions are coroutines, so `await` them; calling one without `await` silently does nothing.
- Long Blueprint DSL is easier to send from a file: write it to disk, then `call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=..., dsl=open(path).read())`. Inline in a tool call, its backticks and quotes broke the JSON.
- A widget's "Is Variable" isn't a Python property: use `UMGEditor.WidgetBlueprintEditorSubsystem.ToggleWidgetAsVariable`. Components are added to a Blueprint with `SubobjectDataSubsystem.add_new_subobject`, then set on `SubobjectDataBlueprintFunctionLibrary.get_object`.
- Setting an actor property from Python (`tags`, hidden in game) rebuilds its components and throws away collision changes made on the component just before (`set_collision_enabled`, `set_collision_response_to_channel`). Set the actor's properties first and the component's collision last, then read it back. `Tools/zombietag_build.py` lost its camera-ignore and no-collision settings this way.
- `execute_python` returns nothing if the script raises, including what it had gathered so far. Do the risky call last, or wrap it.
- An actor spawned by Python doesn't rerun its construction script when you set its properties, and there is no `rerun_construction_scripts` in Python. Moving it (`set_actor_location`) reruns it.
- PIE worlds come from `unreal.EditorLevelLibrary.get_pie_worlds(False)`; index 0 is the listen server. Actor names repeat across worlds: `BP_PvB_Character_C_22` in two worlds can be two different pawns, so find a player's pawn from `get_player_controller(world, 0)`.
- The tool's full name is `InputToolset.InputToolset.ApplyInput`. A key press that makes the map change fails with "target world was destroyed": catch it and carry on.
- `InputToolset.ApplyInput` with `world` set drives that world's local player, so a PIE client can be played by script. A Pins vs Balls run lasts a few seconds, so wait for a state and act on it in one script.
- `ApplyInput` returns only after the keys are released, so the ball has already slowed. To read or screenshot something while a key is held, start it with `asyncio.ensure_future(call_tool(...))`, sleep, act, then await it.
- To test steering, push input every frame from the script's own loop (`pawn.add_movement_input(...)` then `await asyncio.sleep(0)`), on the machine that controls the pawn. Separate `ApplyInput` holds leave gaps that look like speed loss, and a sampler task running beside an awaited `call_tool` collected nothing. This skips the controller's input handling, so it tests the pawn, not the key mapping.
- With HOLD THE START saved on, a scripted round waits at the countdown for ever, and `bDevGo` can't be set from Python. Call the game mode's events instead: `gm.call_method('StartMatch')`, then `gm.call_method('StartRound')`.
- A Blueprint variable that isn't instance editable can be read from Python but not set. Call a custom event instead (`pawn.call_method('RideStart')`).
- Custom event nodes are found by path, `<asset>.<name>:EventGraph.K2Node_CustomEvent_<n>`, for `GetEventReplication` and `SetEventReplication`; try `n` from 0 upward with `unreal.find_object`. The node's event name isn't readable from Python, so match by order in the DSL and confirm in play.
- `unreal.Vector` has no `get_safe_normal`; divide by the length.
- A `Capture` camera placed blind is often inside a prop. Trace from the camera to the subject first and use the side that is clear.
- The editor can be shared with another session. "The Unreal Editor is running a slow task" can be someone else's build: read `Saved/Logs/BallMania.log` to see what is running, and check which map is open before starting PIE.

## Enhanced Input in Blueprint subclasses

A child controller that handles an input action its parent also handles doesn't replace the parent's handler: both run. `BP_PvB_PC` handles `IA_Move` itself, so it sets `bCustomMove`, which turns off the base handler in `BP_PlayerController_Base`.

## Meshes and physics

- Reimporting a mesh with no `UCX_` hulls generates a convex hull again, alongside any simple collision you added. A rolling ball then hops like a die. Remove collisions and add the sphere after every import (`Tools/bowling_import.py` does).
- A `UUserWidget` rounded box defaults to half-height corners, which turns a tall thin bar into a petal. Use fixed radius.

## Scaling a level by script

Skip attached actors when moving and scaling a set of actors about a point. They already follow their parent, so doing both applies it twice: the bowling crowd's hats ended up outside the building.

## Saving

Save after each change. A dropped session or a closed editor loses whatever wasn't saved, so check what survived before carrying on.
