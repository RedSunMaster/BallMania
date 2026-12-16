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

## Python (`execute_python`)

- The result is the value of the last expression, not a `result` variable.
- Imports go at the top level. `await asyncio.sleep` lets the game tick.

## Saving

Save after each change. A dropped session or a closed editor loses whatever wasn't saved, so check what survived before carrying on.
