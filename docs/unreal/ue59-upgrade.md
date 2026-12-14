# Upgrading from UE 5.3 to 5.9

5.9 was released on 10 December 2026. Sources: [release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes) (read only in part) and the [announcement thread](https://forums.unrealengine.com/t/unreal-engine-5-9-released/2880274). The notes cover changes since 5.8 only, so changes in 5.4 to 5.8 were **not** reviewed.

**Status, 15 December 2026:** converted in place (`BallMania.uproject` is on 5.9, not committed). No assets have been resaved. In a headless load of a copy, all Blueprints compiled with no errors reported. Play-testing is still to do.

`AutoSettings` and `BlockoutToolsPlugin` are no longer in the project file. Nothing was found referencing AutoSettings.

## Blockout Tools

Not used any more in `Playground`: its geometry was rebuilt with engine cubes at the original positions (ramps are tilted slabs, so their sides are open).

`CookieRun` (four railings) still references the plugin. **Don't save that map** until the pieces are replaced, or they are dropped (git has the originals). `CookieCrumble`'s ground box was replaced with an engine cube.

## Editing from Claude Code

`ModelContextProtocol`, `ToolsetRegistry`, `EditorToolset`, `BlueprintToolsets` and `PythonScriptPlugin` are enabled (all experimental). With the editor open, its MCP server at `http://127.0.0.1:8000/mcp` allows Blueprint and level edits live. Auto-start is set per user in `Saved/Config`.

## Before saving anything in 5.9

1. Work on a branch. Assets saved in 5.9 can't be opened in 5.3.
2. Consider Git LFS first: the repo stores binary assets directly, and resaving them will grow its history.

## Still to check

Open each map (landscape layers, grass, foliage, water, lighting, Niagara), then play with two or more clients.

## Things that matter for this project

| Area | Status |
|---|---|
| Input | Already uses Enhanced Input. The legacy axis entries in `DefaultInput.ini` are leftover defaults |
| Effects | The `PS_` assets checked are Niagara despite the prefix |
| Tone mapping | 5.9 has a new default tone curve; existing content keeps Filmic |
| Lighting | Legacy ray-traced shadows are deprecated in favour of MegaLights. Review only if you enable ray tracing |
| Networking | No migration needed for Iris or Mover; both remain opt-in |
| Toolchain | Blueprint only. If you add C++ later: Visual Studio 2026 recommended, 2022 17.14 minimum |

## Small cleanups noticed

- There are two Playground maps: `Maps/Playground.umap` (2 KB, probably a redirector) and `Maps/Playground/Playground.umap`.
- The `CookieCumble` folder is misspelt. Rename it in the editor only.
