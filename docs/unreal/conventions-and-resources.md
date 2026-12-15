# Conventions and resources

## UI style

"Sticker book". Richard, 15 December 2026: screens needn't be identical, but the look is consistent throughout the game. Textures and the font (`F_Sticker`, Lilita One) are in `Content/BallMania/UI/Style`.

| Element | Look |
|---|---|
| Button | `T_Sticker_<Colour>` with its `_Hover` and `_Down`, box margin 0.34, white text with a soft shadow, tilted 1 to 3 degrees. Bright colours for actions, Slate for back and close |
| Card or panel | `T_Sticker_White`, box margin 0.34, tilted 1 to 3 degrees, deeper padding at the bottom. Dark ink text, pink titles, blue hints |
| Menu over play | A card in the middle with a background blur behind (pause, game setup) |
| Text straight on the world | White with a dark purple outline and shadow. Big headlines are pink with a white outline |
| Bars | Rounded pill with a dark outline and pink fill |

Don't leave an engine default (grey button, stock progress bar) on screen.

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
