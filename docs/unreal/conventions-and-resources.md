# Conventions and resources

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
