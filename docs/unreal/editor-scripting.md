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

## Python (`execute_python`)

- The result is the value of the last expression, not a `result` variable.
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
- `InputToolset.ApplyInput` with `world` set drives that world's local player, so a PIE client can be played by script. A Pins vs Balls run lasts a few seconds, so wait for a state and act on it in one script.
- `ApplyInput` returns only after the keys are released, so the ball has already slowed. To read or screenshot something while a key is held, start it with `asyncio.ensure_future(call_tool(...))`, sleep, act, then await it.
- To test steering, push input every frame from the script's own loop (`pawn.add_movement_input(...)` then `await asyncio.sleep(0)`), on the machine that controls the pawn. Separate `ApplyInput` holds leave gaps that look like speed loss, and a sampler task running beside an awaited `call_tool` collected nothing. This skips the controller's input handling, so it tests the pawn, not the key mapping.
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
