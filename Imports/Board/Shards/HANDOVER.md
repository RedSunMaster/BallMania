# Board cookie shards

From the project root in PowerShell, run

    & G:/Programs/Blender/blender.exe -b --python-exit-code 1 -P Tools/blender/assets/cookie_shards.py

Blender 5.2.3 uses kit_lib.export_fbx and invokes system python with Pillow, NumPy and Windows Arial Bold for Tools/blender/shard_sheet.py. Standalone build bypasses the shared manifest. Preview.png uses the mesh triangles with approximate stepped lighting and warm bevel highlights. The lower rows show 20/30/40 px widths (crumb at 40% scale) and 24/48 px sticker tests. No engine preview.

## Import

Import these static meshes into /Game/BallMania/Art/Stylised/Kit. Dimensions and slots checked by Blender FBX reimport.

| FBX | XYZ cm | triangles |
|---|---|---|
| SM_Board_CookieShard_A.fbx | 26 × 20 × 7.05 | 306 |
| SM_Board_CookieShard_B.fbx | 24 × 22 × 7.05 | 298 |
| SM_Board_CookieShard_C.fbx | 23 × 21 × 7.05 | 298 |
| SM_Board_CookieShard_Crumb.fbx | 10 × 8 × 4 | 52 |

Uniform scale 1, convert scene units, zero rotation and translation, keep authored origin at biscuit mid-thickness near centre, chips +Z. Import flat normals, no recompute normals, no materials/textures, no auto collision, no Nanite. Assign by slot name. Create MI_Kit_CookieShard_<slot> instances of M_Kit_Master with Color entered as sRGB hex, Variation 0.025, metallic 0, roughness 0.75, glow 0.12 tinted to match Color. No vertex tint. FBX materials are placeholders.

| Index | Slot | sRGB |
|---|---|---|
| 0 | Dough | FFB745 |
| 1 | Toast | C05A20 |
| 2 | Break | FFDA83 |
| 3 | Chocolate | 401B24 |
| 4 | Glaze | 874036 |

Crumb uses only 0–2. Reserve for secondary debris. A/B/C are the currency.

Import T_CookieShard_256.png as /Game/BallMania/UI/Style/T_CookieShard. T_CookieShard_512.png is the high-resolution alternative. Straight RGBA, sRGB on, UserInterface2D (RGBA), texture group UI, NoMipmaps, bilinear, clamp X/Y, Never Stream, preserve alpha. White brush tint.

## Wiring audit

- Tools/board_hud.py shard_material() builds /Game/BallMania/Board/Materials/M_ShardBadge, a masked orange crystal with linear ink (0.023,0.01,0.05). No existing shard texture. Replace both set_brush_from_material calls with set_brush_from_texture using STYLE + "T_CookieShard" and match size false. Board/UI/WBP_JarRow.Shard is 38 × 40 at (232,11). Board/UI/WBP_BoardHUD.ShardIcon sits in CostIcon 40 × 40 on the jar offer. Rebuild with build_board_hud(). Keep adjacent T_Cookie at 37 × 37 for whole-cookie score.
- Tools/board_setup.py shard_burst() called by the board setup assigns Board/Core/BP_BoardShardBurst.Shard0 through Shard9. Cycle A/B/C by i % 3. Remove the MI_Kit_MagmaCrystal assignment AND clear saved component override materials. Keep absolute transforms, initial hidden state, no collision/overlaps/shadows. Previous SM_Board_RouteGlint is a centred 16 × 16 × 26 cm octahedron, slot Glint (Tools/blender/assets/board_wayfinding.py). Keep it and M_Board_RouteGlint for path guidance. Keep MI_Kit_MagmaCrystal for scenery.
- Tools/board/src/BP_Board_GS.bp WatchShards / ShardBurst observes MatchPoints and payout changes. BP_BoardShardBurst.bp animates gains at up to 1.5× and losses at 1.4×. Check loss settling in motion. Final roll/pitch 260/520 degrees and trace offset +8 cm suit the crystal. For flat resting cookies ease roll/pitch to 0 and offset to +4.2 cm at full size. Edit src and regenerate with Tools/board/gen.py if changing motion. No additional mesh binding in generated graphs.
- Tools/board_setup.py cookie_meshes() assigns SM_Pickup_Cookie to BP_BoardJar.Cookie and Crumb0–13. This is a separate prize celebration. Keep the hero and whole-cookie pickups (Tools/blender/assets/cookie_pickups.py). Optional small debris can replace selected Crumb components after checking scale in Tools/board/src/BP_BoardJar.bp. No independent shard pickup found.
- Tools/blender/assets/magma.py builds biscuit glyphs into SM_Board_Space_Blue and SM_Board_Space_Loss geometry. No badge reference. Red uses an arrow. Fork tags were removed per board_hud.py. Fork directions and distances have no shard image. Tools/board/shared/WBP_ResultRow.bp uses numeric GainText. Host menu, match rules, GM, economy and tests reference currency text or amounts only. SM_Blast_Shard is unrelated bomb debris.

Source and filename audit only. No binary asset inspection. Verify moving silhouettes, brightness against lava and five material sections per wedge in engine before approval.
