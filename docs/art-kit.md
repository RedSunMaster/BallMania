# Art kit: how pieces are made

Reusable level pieces (track platforms, pushers, hammers, bridges and so on) are **generated from Blender scripts**, not modelled by hand, so the look can be changed in one place and a new piece reuses the same rules. Started 16 December 2026 with the track platform. Inspiration: Peak for the look (chunky, faceted, hand-shaped), Fall Guys for the kit idea (a small set of readable pieces reused everywhere). See [level-design.md](level-design.md) for the colour language each piece must follow.

## The look

- **Faceted and irregular.** Flat shading, no smoothing. Outlines wobble a little (`jitter`), bodies taper like the rock pillars. Nothing is a perfect box.
- **Few big facets, not many small ones.** Fine random jitter on a dense mesh looks crumpled (the first two platform passes did). Build the body from a *coarse* ring stack (`coarse_indices`, `bridge_fan`) with small jitter; keep the dense outline only where silhouette detail is needed (the frosting drips).
- **Chunky and readable from the intro camera.** One or two big details per piece, not many small ones.
- **Theme:** cookie and cake world. Frosting tops, sponge bodies, a jam band, wafer and candy accents. Natural shapes, not literal props.
- **Slots are named for the job** (`Frosting`, `Sponge`, `Band`), and colours live in material instances, so palettes (mint, pink, blue, gold) are swaps, not new meshes.
- **Ball-friendly:** walking surfaces are flat and collide through simple boxes (`UCX_`), never the visual mesh.

## Materials

One **master material**, `Art/Stylised/Kit/M_Kit_Master`, drives every kit piece. Never make a new material: make an instance (`MI_Kit_<Name>`, parent `M_Kit_Master`) and change values. It keeps the look of the older `M_Stylised` (patchy colour from world position, slightly lighter on upward faces) and adds roughness, metallic and glow controls. Parameter names `Color` and `Variation` match `M_Stylised`, so an old instance can be reparented without losing its colour.

| Group | Parameter | Default | Does |
|---|---|---|---|
| 1 Colour | `Color` | grey | Base colour (linear) |
| 2 Patchiness | `Variation` | 0.1 | Strength of the soft darker/lighter patches (0 = flat colour; the sponge blotches come from this) |
| 2 Patchiness | `VariationScale` | 170 | Patch size in cm (bigger = larger patches) |
| 3 Top light | `ShadeDown`, `ShadeUp` | 0.82, 1.12 | Brightness on downward and upward facing faces (the cheap cel lift) |
| 4 Surface | `Roughness` | 1.0 | 1 = matte, lower = shinier |
| 4 Surface | `Metallic` | 0 | 0 = matte, 1 = metal |
| 5 Glow | `EmissiveColor`, `EmissiveStrength` | white, 0 | Self-lit colour for pads, boosts and highlights; strength 0 = off |

Existing instances: `MI_Kit_Frosting`, `MI_Kit_Sponge`, `MI_Kit_Band`, `MI_Kit_Cream`, `MI_Kit_Chocolate`, `MI_Kit_Mint`, `MI_Kit_Gold` (matte candy yellow, colour 1.0, 0.45, 0.02). Gold was metallic 0.8 until 16 December 2026, and as a road it looked brown: a metallic surface shows little of its own colour and mostly reflects the sand and sky around it. Keep floors and roads at metallic 0 and get "gold" from the colour. Change a colour or shininess in one instance and every piece using it updates. To change something for all pieces at once, change the master's default. The Race map's `MI_Race_*` still use `M_Stylised`; move them over when levels switch to the kit.

## Pipeline

1. **Script** in `Tools/blender/assets/<piece>.py`: builds the mesh from `Tools/blender/kit_lib.py` helpers and lists `ASSETS = [Asset(name, build, ue_slots)]`.
2. **Build:** `"G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- <piece>` (omit the name to build all). Writes `Imports/Meshes/Kit/<name>.fbx`, `Imports/Blender/Kit_<piece>.blend` and `Imports/Meshes/Kit/manifest.json` (asset name to its UE slots and materials).
3. **Import** into `/Game/BallMania/Art/Stylised/Kit` with the editor MCP tool `StaticMeshToolset.ImportFile`: `bImportMaterials false`, `bRecomputeNormals false` (keeps flat shading), `bReplaceExisting true`, `bSave true`. Re-importing a changed piece keeps existing slot materials. Then `StaticMeshToolset.SetMaterial` per slot using `manifest.json` (needed for a new slot or a new asset). **Then turn Nanite off** on a new mesh (`StaticMeshEditorSubsystem.set_nanite_settings`, `enabled=False`): it is on by default and simplified these small pieces, rounding 10-sided cookies to pentagons and dropping the chips. All kit meshes had it switched off on 16 Dec 2026.
4. **Review** in `Art/Stylised/Kit/KitReview` (a copy of the Race map; pieces sit in the sky at y 20000). Look from a few angles in the lit viewport, not the asset thumbnail (the thumbnail has no cel shading and looks grey).
5. **Use in levels** only once approved. Never edit the generated FBX or the imported asset by hand: change the script and rebuild.

## Rules for the scripts

- 1 Blender unit = 1 m. Never rescale on import. Pivot is where the piece is placed (platforms: centre of the walking surface, `z = 0`).
- Seeded RNG (`Mesh(seed=...)`): the same seed gives the same piece. Different seeds give variants.
- Collision: `collision_box()` per piece. Keep it a hair smaller than the visual so nothing floats.
- Put every tunable number at the top of the file, marked `TUNE`.
- Keep triangle counts low (a platform is a few hundred); these appear in the hundreds per level.

## kit_lib.py in short

| Helper | Does |
|---|---|
| `Mesh(name, slots, seed)` | bmesh plus slot list and RNG; `.face(verts, slot)`, `.finish()` |
| `Outline(w, d, r, seg, step)` | Rounded rectangle sampled every `step` m. `.ring(inset, z, rnd, jitter, zjitter)` gives equal-length rings to loft; `edge_ids` says which straight side a point is on |
| `add_ring`, `bridge`, `cap` | Add a ring, close the band between two rings, cap the ends |
| `coarse_indices`, `bridge_fan` | Take every k-th point of a ring for a chunky low-poly ring, and join a fine ring to it |
| `collision_box` | The `UCX_` convex box |
| `export_fbx`, `reset_scene` | Export with the right flags; clean scene |

## Pieces

| Piece | Script | Status |
|---|---|---|
| `SM_Track_Slab_400`, `SM_Track_Slab_400x800` | `assets/track_platform.py` | Third pass (coarse faceted body after the first two looked crumpled); under review. Frosting top with melted drips, faceted tapering sponge body with a jam band. Materials `MI_Kit_Frosting`, `MI_Kit_Sponge`, `MI_Kit_Band` |
| `SM_Arch_Post`, `SM_Arch_Beam`, `SM_Arch_Beam_Finish` | `assets/checkpoint_arch.py` | First pass; under review. Checkpoint/finish arch in three parts so it fits any gate width: place posts at +/- Width/2 (origin = ground, 4.1 m tall), beam at z 440 with scale Y = (Width + 100) / 900. Finish beam has a checker panel; give the finish posts gold stripes with a per-actor material override. **`BP_Race_Checkpoint` still uses its old cube meshes** (components `PostL`, `PostR`, `Banner`; layout set in its construction script) |
| `SM_Pusher_Head`, `SM_Pusher_Track` | `assets/pusher_arm.py` | First pass; under review. Padded candy-red block (cream pads on the two pushing faces and two top stripes) and a flat chocolate floor track with cream guide lines. Head is 1.3 x 1.9 x 1.3 m, pivot at its centre, box collision. Track is decorative, no collision, scale Y by (2 x SlideOffset + 230) / 850. In `BP_Race_Hazard`: set `HitMesh` to the head, `HitScale` to 1,1,1 and `HitMaterial` to `MI_Kit_CandyRed` (the BP overrides slot 0 with `HitMaterial`, so leaving the Marshmallow there would repaint the body). Wired in (see below) |
| `SM_Track_Slab_400x1600`, `SM_Track_Slab_800`, `SM_Track_Plank_200x800`, `SM_Track_Disc_400`, `SM_Track_Disc_800`, `SM_Track_Turn90_L/_R`, `SM_Track_Turn45_L/_R`, `SM_Track_Ramp_Gentle`, `SM_Track_Ramp_Steep`, `SM_Track_Ramp_Kicker` | `assets/track_pieces.py` | First pass; under review. The approved slab look on other footprints. Straights, plank (2 m wide, narrower body taper) and discs pivot at the centre of the top. **Turns and ramps pivot at the ENTRY** (centre of the low end of the top) and travel +Y: Turn90 centreline radius 6 m (exit 6 m across and 6 m forward), Turn45 exits 1.76 m across and 4.24 m forward at 45 degrees, `_L` curves toward -X, `_R` toward +X. Ramps rise 1.2 m over 8 m (Gentle), 2.4 m over 6 m (Steep), 1.6 m over 4 m (Kicker) and meet a flat slab at the exit height. Collision is convex hulls (15 degree wedges on turns). Built by running the slab through a `post` transform (bend / tilt) so a new shape is a few lines: see the module docstring. Not play-tested |
| `SM_Track_T_Junction`, `SM_Track_Cross_Junction`, `SM_Track_Fork30`, `SM_Track_Taper_400_800`, `SM_Track_Hump_400x1200`, `SM_Track_Dip_400x1200`, `SM_Track_Ramp_S_400x1200`, `SM_Track_Stairs_5` | `assets/track_shapes.py` | First pass; under review. All 4 m lanes, pivot at the ENTRY, travel +Y. T: stem 4 x 6 then a 12 x 4 bar (exits left and right). Cross: 4 way, 12 x 12 with the bar at y 4..8. Fork30: one lane splits into two at +-30 degrees. Taper: 4 m to 8 m over 4 m (corners round off about 27 cm). Hump / Dip: smooth 1.2 m crest or valley over 12 m. Ramp_S: smooth 1.5 m climb over 12 m (rotate 180 degrees to descend). Stairs_5: five 0.3 m steps, 1.5 m up over 7.5 m (blocky, no drips; the riser is under the 45 cm ball step height). Footprints come from `PolyOutline` in `kit_lib.py` (any CCW polygon, rounded convex and concave corners), humps from a `post` height profile plus `top_rings`. Collision is hulls (wedges along the profile). Not play-tested |
| `SM_Spinner_Bar`, `SM_Spinner_Hub` | `assets/spinner.py` | First pass; under review. Candy-red padded sweeper bar (10 x 0.5 x 0.6 m, pivot at centre, cream end caps and four cream bands, box collision) and a chocolate hub with a cream collar and dome (0.95 dia x 1.3 m). In `BP_Race_Hazard`: `HitMesh` = bar, `HitScale` = (length / 10, 1, 1) with length = min(11.4, (lane width - 80) / 100) m (bands stretch slightly, fine for 0.6x-1.15x), `HitMaterial` empty or it repaints slot 0 only; `Rod` mesh = hub with `RodScale` 1,1,1, `PivotHeight` 45. Wired in (see below) |
| `SM_Hammer_Head`, `SM_Hammer_Rod`, `SM_Hammer_Post`, `SM_Hammer_Beam` | `assets/hammer.py` | First pass; under review. Candy-red mallet (axis along the swing, cream pads on the striking ends, a cream band and top boss), chocolate handle with cream collars and an axle cap, and a red gantry (cream pillars with red bands, red beam with cream bands). Head 1.5 x 1.9 x 1.5 m, centre pivot, `HitScale` 1, `HitOffset` z -480, `HitMaterial` `MI_Kit_CandyRed`. Rod 4.2 m, centre pivot, `RodOffset` z -210, `RodScale` 1 (the BP picks it when `SwingDegrees` is not 0). Pillars z -5.5..6.64 from the hazard height, beam 9 m scaled on Y to the span (11.8 m = 1.311) at pivot + 40 cm. Wired into Race, Race_Gumdrop and Race_Ridge (the courses with hammers) |
| `SM_Bumper`, `SM_Bumper_Bar` | `assets/bumper.py` | First pass; under review. Sun-yellow gumdrop dome (1.9 m across, 1.28 m tall) with cream collar and highlight band on a chocolate base, glowing through the new `MI_Kit_Sun` (emissive 0.35). Bright and glowing is the language for bounce and help (`docs/level-design.md`). No new Blueprint: spawn `BP_Race_Hazard` with SpinRate, SwingDegrees, SlideOffset all 0, PivotHeight 0, `HitMesh` = the bumper, `HitMaterial` = `MI_Kit_Sun`, `HitOffset` 0, `HitScale` 1, `RodScale` 0, `KnockSpeed` 900, `KnockLift` 480; with no motion the hazard knocks the ball straight away from its centre. Scale the dome uniformly. The bar is 4 x 1 x 0.9 m, scale X for the length (the knock still pushes away from the hazard's centre). `Tools/race_course_gen.py` has `bumper(b, forward, lateral)` and a `bumper` hazard kind, in no section yet. Shown in the gallery (`Gallery/Bumper`). Not play-tested |
| `SM_Duel_Dot`, `SM_Duel_Centre`, `SM_Duel_Inner`, `SM_Duel_Outer` | `assets/duel_ring.py` | In Sumo. Resort duel arena: pale deck, one flat colour band per ring, red dot (radius 1.2 m) in the middle. Twelve 30 degree wedges per ring, pivot at the arena centre; slot 2 (`Deck`) blinks before a drop. `SM_Dohyo_*` (`assets/sumo_ring.py`, a straw-bale dohyo) were tried first and dropped. |
| `SM_Duel_Pillar`, `SM_Duel_Island`, `SM_Duel_Palm` | `assets/duel_scenery.py` | In Sumo. Stone column with a rock foot (origin at the deck-top centre, sea 15.3 m below), sand-and-grass island (origin at sea level), leaning palm (origin at its foot). Only the pillar has collision |
| `SM_Bomb`, `SM_Bomb_Spark` | `assets/bomb.py` | On the holder in Hot Bomb. 46 cm iron bomb (origin at centre) and the spiky spark at its fuse tip, unlit materials `M_Kit_SparkCore` / `Flame` |
| `SM_Blast_Puff`, `SM_Blast_Shard`, `SM_Blast_Ring` | `assets/bomb.py` | Parts of the Hot Bomb explosion (`BP_BombBlast`). A lumpy 1 m puff used for both fire (`M_Kit_BlastFire`) and smoke (`MI_Kit_Smoke`), an iron shard and a flat shockwave ring |
| `SM_Breakfast_*` | `assets/breakfast.py` | Cookie Crumble's table: table (96 m), bowl (30 m), milk disc, cereal box, glass, mug, spoon, cereal star, sugar cube. All scenery, no collision. The loose cookies and `M_Milk` are the older pieces |
| `SM_Kitchen_*` | `assets/kitchen.py` | The room round the table: 40 m wall panels (counter, window with sink, fridge, cooker, shelves), the garden seen through the windows, and a plank floor with the table legs. Twelve panels at radius 74 m make a closed room. All scenery, no collision |
| `SM_Dock_Deck`, `SM_Dock_Piling`, `SM_Dock_Crate`, `SM_Dock_Barrel`, `SM_Dock_Rail`, `SM_Dock_Mast`, `SM_Dock_Beach`, `SM_Dock_Ramp`, `SM_Dock_Block`, `SM_Dock_Palisade`, `SM_Dock_Bank` | `assets/dock.py` | In Hot Cookie; under review. 4 m plank tile (flat collision), piling (origin at deck height, no collision), 1.3 m crate, 1.4 m barrel, 4 m rope rail, 9 m mast with a furled sail, 14 x 24 m beach with sides sloping into the sea (origin at the centre of the flat top), 4 m wide ramp rising 1.6 m, solid 4 x 4 x 1.6 m lookout, 4 m log fence (collision 5 m tall), grass bank |

Bowling pieces (16 December 2026, `assets/bowling.py`, imported by `Tools/bowling_import.py`, materials `MI_Kit_Bowl_*`; first pass, under review): `SM_Bowling_Pin`, `SM_Bowling_Ball`, `SM_Bowling_Lane` (approach, lane, gutters, pit; collides), `SM_Bowling_Return`, `SM_Bowling_Arrow`, `SM_Bowling_HatParty`/`HatCap`/`HatTop` (made for a 0.25 m radius ball, origin at its centre), `SM_Bowling_Room` (scenery; its ceiling is one-sided so cameras above it see in). Lone flat faces (decals, ceiling panels) must be made with `Mesh.one_sided`, or the normal recalculation turns some of them away. The pin, ball, return and arrow are in the gallery.

Graveyard pieces (17 December 2026, `assets/graveyard.py`, imported by `Tools/graveyard_import.py`, materials `MI_Kit_Grave*`; first pass, under review, used by Zombie Tag): `SM_Grave_Ground` (a hilltop with a flat top 92 m across and dirt paths; one flat collision box), `SM_Grave_Fence` (4 m of iron railings along Y), `SM_Grave_Pillar`, `SM_Grave_Gate`, `SM_Grave_Lantern` (the lamp hangs toward -Y in Unreal), `SM_Grave_Stone_Round`/`Cross`/`Slab`/`Tomb`/`Obelisk` (origin at the foot, one collision box each), `SM_Grave_Tree` and `SM_Grave_Mound` (no collision). The materials glow slightly on their own (0.25 to 0.5) so they stay readable under night lighting; `MI_Kit_GraveGlow` is the lamp. All are in the gallery, on a ground piece at 0.2 scale.

Hats and the palette (17 December 2026, `assets/hats.py`, imported by `Tools/customise_import.py`; first pass, under review): `SM_Hat_Party`, `TopHat`, `Cap`, `Crown`, `Beanie`, `Cowboy`, `Chef`, `Propeller`, `Viking`, `Cupcake`, `Flower`, for a 0.25 m radius ball with the origin at its centre, facing +X. The slot named `Tint` is repainted with the player's trim colour, so every hat has one part in it; the other slots use existing `MI_Kit_*` materials. No collision. `SM_Station_Palette` is the customise station's prop: an upright kidney-shaped board in the XZ plane, paint blobs on both faces and a brush. The hats aren't in the gallery; the customise menu shows them all. See [Customise](customise.md).

Customise pedestal (17 December 2026, `assets/pedestal.py`, `-- pedestal`, imported by `Tools/customise_import.py`): `SM_Customise_Pedestal`, a white stone column the preview ball stands on: round top slab, a key-pattern band (slot `Trim`, `MI_Kit_China`), a 12-flute shaft, two rings and a base slab (slot `Stone`, `MI_Kit_Sugar`). 16 sides, closed mesh, about 450 faces, origin at the top centre. No collision.

Magma Foundry board (19 December 2026, `assets/magma.py`, imported by `Tools/magma_import.py`, materials `MI_Kit_Magma*` and `MI_Kit_Board*`; first pass, reviewed in the board map, see [board-game.md](board-game.md)):

- Board spaces for every board: `SM_Board_Space_Blue`/`Red`/`Yellow`/`Purple`/`Green` (2.2 m pucks with a plus, minus, bolt, question mark or fork icon reading along +X; origin at ground level; no collision), `SM_Board_StartPad` (7 m checkered square on a stone slab) and `SM_Board_Die` (0.7 m rounded die, slots Body and Pip; faces in Unreal local axes +X 1, -Y 2, +Z 3, -Z 4, +Y 5, -X 6).
- Built for this one layout from `Tools/magma_layout.py`, placed at the origin: `SM_Magma_Terrain` (the island as one faceted height field on a 1.5 m grid, about 12,000 triangles, routes as flat ledges, complex collision), `SM_Magma_Lava` (lake, river and fall, crust plates), `SM_Magma_Sea` (350 m faceted disc in three bands) and `SM_Magma_Foam` (surf round the coast).
- Props, origin at the foot: `SM_Magma_Temple` (12 m stepped temple with a foundation 4 m deep, steps toward +X, a plinth for the trophy at 3.51 m), `SM_Magma_Trophy`, `SM_Magma_Totem` (glowing eyes), `SM_Magma_Crystal`, `SM_Magma_Gear_Large`/`_Small` (upright in the XZ plane, origin at the centre), `SM_Magma_Rock_A`/`B`/`C` (convex hulls with matching collision), `SM_Magma_Columns` (basalt columns), `SM_Magma_SeaStack`, `SM_Magma_Vent`, `SM_Magma_Tree` (charred, ember cracks), `SM_Magma_Pillar` (broken ruin), `SM_Magma_Brazier` (flame uses `M_Kit_BlastFire`), and ground cover with no collision: `SM_Magma_Fern`, `_Grass`, `_Shrub`, `_Pebbles`.
- Paths: `SM_Magma_RopeBridge` (10 m along Blender +Y from its origin, deck top at 0), `SM_Magma_StoneBridge` (10 m arched, origin at the middle of the deck) and `SM_Magma_Stairs` (unit stairs rising 1 m over 1 m: scale X for width, Y for run, Z for rise). Stretch the bridges on Y and tilt them with roll (see the Y mirror note in [board-game.md](board-game.md#what-was-learned)).
- New helpers in `magma.py`: `hull` (convex hull of points, for faceted rocks and crystals), `blob` (points on a lumpy ellipsoid), `prism` (extrude any 2D outline, used for icons) and `_ribbon` (a strip along a polyline at a given height). `Mesh.finish(recalc=False)` keeps hand-wound open sheets the right way up.
- In the gallery as `Gallery/Magma` (x 94,500 to 101,000).
- Added 20 December 2026 for the two board modes and the bigger island: `SM_Board_PlayerDie` (the die that picks a player; its body is tinted by a dynamic material's "Color"), `SM_Board_CookieJar` and `SM_Board_JarBeam` (the jar's gold beam, material `M_Board_Beam`), space pucks with icons `SM_Board_Space_Orange` (swap), `_Charcoal` (eruption), `_Cyan` (geyser) and `_Brown` (lava chute), `SM_Magma_MineCart`, `SM_Magma_Track`, `SM_Magma_TunnelArch`, `SM_Magma_Geyser`, the foundry pieces `SM_Magma_Crucible`, `_Gantry`, `_Smelter`, `_IronBridge` and `_Ingots`, `SM_Magma_CrystalBig`/`CrystalBlue` and `SM_Magma_RockArch`. The new colours and `M_Board_Beam` come from `Tools/magma_import.py` (`await import_magma([names])` imports only the named meshes).

## General prop library (20 December 2026)

511 general-purpose meshes in 30 packs, `Tools/blender/assets/props_*.py`, for any minigame arena or board, not tied to the dessert theme. Made by agents (research on stylised low-poly kits and party-game levels, a plan from [minigame-ideas.md](minigame-ideas.md) and the boards, then per pack a builder and an independent reviewer who both rendered and fixed every piece). **Imported into Unreal (`/Game/BallMania/Art/Stylised/Props/<pack>/`, 91 `MI_Kit_Prop*` materials in `Art/Stylised/Kit`); not yet reviewed in engine lighting or played on.** Each module's docstring lists every mesh with its size, pivot and collision.

| Pack (prefix) | Count | What |
|---|---|---|
| `props_broadleaf` (`SM_Broadleaf_`) | 17 | Round, poplar, giant oak, autumn, blossom, fruit, birch, willow, sapling, topiary, bush, stump |
| `props_conifer` (`SM_Conifer_`) | 16 | Pines, snowy pines, cypress, dead trees, stumps, logs, giant toadstool |
| `props_shrub` (`SM_Shrub_`) | 17 | Bushes, flowering and berry bushes, tiling hedges (straight, corner, T, cross, end), ferns, reeds, lily pad, ivy |
| `props_flora` (`SM_Flora_`) | 16 | Grass tufts, flowers, ground cover for foliage scatter (up normals, wind weight in vertex colour R) |
| `props_stone` (`SM_Stone_`) | 16 | Boulders S/M/L, flat stones, a standing stone, pebbles, rubble, edging and steps |
| `props_crag` (`SM_Crag_`) | 15 | Cliff walls, ends, corners, overhang, ledge, steps, pillars, arch, mesa, sea stack |
| `props_cottage` (`SM_Cottage_`) | 16 | Modular walls, roofs, chimney, dormer, porch, plus three whole houses and a shed |
| `props_town` (`SM_Town_`) | 12 | Shops, tavern, clock tower, terraces, market hall, chapel, bandstand, gate arch, statue |
| `props_street` (`SM_Street_`) | 18 | Lamp post, bench, signpost, mailbox, well, fountain, picket and rail fences, stone wall, path tiles, planter, stall awning |
| `props_yard` (`SM_Yard_`) | 18 | Back garden at human scale (the ball reads as a football), greenhouse |
| `props_farm` (`SM_Farm_`) | 20 | Barn, silo, windmill, hay, pumpkins, corn, tractor, fences |
| `props_beach` (`SM_Beach_`) | 17 | Sandcastles, umbrellas, lifeguard tower, surfboard, shells, driftwood |
| `props_harbour` (`SM_Harbour_`) | 16 | Lighthouse, boats, nets, lobster pots, seagull (goes with `SM_Dock_*`) |
| `props_frost` (`SM_Frost_`) | 22 | Ice sheet tiles, a breakable ice shelf in chunks, snow banks and drifts, igloo, ice block and spire, icicles, snowman, sled, snowy pine |
| `props_desert` (`SM_Desert_`) | 18 | Bazaar and wild west: cacti, dune, parasol, stall, rugs, pots, saloon front, wanted board, arena fence, skull, tumbleweed, mesa |
| `props_castle` (`SM_Castle_`) | 16 | Walls, towers, gatehouse, portcullis, drawbridge, battlement walk, stairs, moat edge, banners, torch, keep |
| `props_ruins` (`SM_Ruins_`) | 16 | Mossy jungle temple tiers, columns, jungle tree and plants |
| `props_cavern` (`SM_Cavern_`) | 16 | Cave walls, tunnel mouth, crystals, mine props, dragon hoard |
| `props_haunt` (`SM_Haunt_`) | 15 | Cartoon spooky village: manor, crypt, twisted tree, pumpkins, cauldron, coffin, bat, ghost, swamp pool (goes with `SM_Grave_*`) |
| `props_carnival` (`SM_Carnival_`) | 18 | Balloons, hot-air balloon, striped tent, bunting, carousel, Ferris wheel, game stall, stage, big screen, speakers, light truss, giant drum, confetti cannon |
| `props_arcade` (`SM_Arcade_`) | 15 | Giant pinball table parts, pier arcade, claw machine, skee targets |
| `props_arena` (`SM_Arena_`) | 17 | Podium set, bleachers, scoreboard, arena rims, start gate, goal, target, floor pad, barrier, trophy, small ramp, spotlight |
| `props_works` (`SM_Works_`) | 19 | Rails, buffer stop, signal, open wagon, water tower, scaffold, crane, wrecking ball, cement mixer, skip, car hulk, tyres, oil drum, container |
| `props_freight` (`SM_Freight_`) | 16 | Railway and night train, tunnel portal |
| `props_giant` (`SM_Giant_`) | 19 | School desk, sewing box, bathtub and toys at ball scale (a pencil is a 6 m log) |
| `props_sweets` (`SM_Candy_`) | 16 | Candy canes, lollipop tree, gumdrops, giant cupcake, donut ring, chocolate wall, marshmallow step, licorice fence, swirl hill, gingerbread house (stripes are faceted bands, not textures) |
| `props_critter` (`SM_Critter_`) | 17 | Rigid-part animals: a dragon in parts (body, head, jaw, eyes, lids, wings, tail, legs), a bull, mole and molehill, rabbit, crow, sheep, firefly |
| `props_gear` (`SM_Gear_`) | 25 | Gameplay dressing: crates, barrel, sack, chest (with separate lid), ladder, rope, arrow sign, flags, cannon (in parts), wooden gate, tent, campfire, lantern, coins, torch |
| `props_span` (`SM_Span_`) | 14 | Plank and rope bridges, stone arch, boardwalk pieces, ramp, stepping stones, islands, shore edges, waterfall, pontoon |
| `props_vista` (`SM_Vista_`) | 18 | Backdrops: hill rings, mountains, tree line, sea horizon, clouds, floating islands, beanstalk, sun, rainbow |

How they are made and used:

- **Colours:** `Tools/blender/props_palette.py` (about 75 shared `Prop*` colours, same format as `magma_import.COLOURS`). A pack adds its own as `EXTRA_COLOURS` (named `Prop<Pack>...`). Each becomes `MI_Kit_<Name>` of `M_Kit_Master`.
- **Collision:** solid props carry `UCX_` hulls; each module's `NO_COLLISION` list (85 meshes: ground cover, decals, backdrops) imports without it. Tree canopies have no collision, trunks do.
- **Preview while building:** `blender --background --python Tools/blender/preview_kit.py -- <module> [--only A,B]` exports the FBX without touching the manifest (so packs can build in parallel) and renders `Imports/Previews/<module>/` (front and back 3/4 views beside a pink 0.5 m ball, a lineup, and `stats.json` with triangles and bounds). Backface culling is on so flipped normals show as holes. Preview colours are approximate (Workbench, no cel shading).
- **Build:** `build_kit.py -- props_<a> props_<b> ...` (run once, not in parallel) also records `module` and `collision` per mesh in `manifest.json` and writes `Imports/Meshes/Kit/props_materials.json`.
- **Import:** imported into `Art/Stylised/Props/<pack>/` via `Tools/props_import.py` (supports both in-editor `await import_props(...)` and headless `UnrealEditor-Cmd.exe ... -ExecutePythonScript=Tools/props_import.py`). Makes the `MI_Kit_Prop*` material instances, preserves imported normals and vertex colours, turns Nanite off, and strips collision from `NO_COLLISION` meshes.
- **Open points from the reviews:** a few pieces sit over the medium budget (tractor 2004, game stall 2348, carousel 1812); some multi-part buildings use 5 to 10 collision hulls; snow reads grey in previews, so check it against snow ground in Unreal; the greenhouse glass is opaque (`PropWindow`); several packs say they replace older placeholders (`SM_PuffTree*`, `SM_PineTree`, `SM_Boulder`, `SM_Cliff_A/B/C`, `SM_Cloud_A/B`), but nothing in a level was swapped.

## Minigame art sets (20 December 2026)

Art for six unbuilt minigames, made from their specs in [minigames/](minigames/README.md): 80 meshes in seven modules, 49 new `MI_Kit_*` materials and 47 sounds. First pass: seen in the gallery by script, **not reviewed by Richard, not on any map, sounds unheard**. Each spec's Art section says what was made, what is reused from the prop library and what differs from its table.

| Module | Game | Meshes |
|---|---|---|
| `assets/beach.py` | [High and Dry](minigames/high-and-dry.md) | 10 `SM_Beach_*`: flats, post, mound, castle, lifeguard tower and ramp, rope barrier, wave crest, headland, bucket |
| `assets/telegraph.py` | shared warning shapes | 4 `SM_Telegraph_*`: disc, square, striped square, ring |
| `assets/desk.py` | [Rock Paper Stampede](minigames/rock-paper-stampede.md) | 19 `SM_Desk_*`: desk top and leg, book row, pencil pot, pencil, eraser, case, three notes, ruler, clip, lamp, three ball caps, three glyph icons |
| `assets/garden.py` | [Mole in One](minigames/mole-in-one.md) | 10 `SM_Garden_*`: lawn, pond, bed, molehill, ridge, clod, and the mole in four parts |
| `assets/balloon.py` | [Up and Away](minigames/up-and-away.md) | 19 `SM_Balloon_*`: meadow, two tiers, summit, ramp, step, three baskets with their rigging, envelope, flame, tether, pips, sandbag, fence post |
| `assets/bazaar.py` | [Shade Parade](minigames/shade-parade.md) | 10 `SM_Bazaar_*`: floor, shade disc, parasol, mast, planter and its palm, cable, dust devil, star, arcade wall |
| `assets/foundry.py` | [Meltdown](minigames/meltdown.md) | 8 `SM_Foundry_*`: floor, collar, shaft, wide lip overlay, swirl, wall arc, chimney, ember |

- **One importer for any module:** `Tools/kit_import.py`, `await import_kit("beach", "telegraph")`. It reads the module's own `EXTRA_COLOURS` (new materials), `VARIATION_SCALE`, `NO_COLLISION` and `COMPLEX` lists as text, so there is no second copy of the colours in an import script, and no import script per game. `build_kit.py` now records every mesh's `module` in `manifest.json`, which is how the importer finds a module's meshes. Meshes go to `Art/Stylised/Kit`.
- **Collision:** every mesh a ball can touch is in its module's `COMPLEX` list and collides with its visual mesh (Richard's rule of 20 December 2026, as Lightning Rod's pieces do). This replaces the "simple boxes" line under The look for new pieces. It means the visual mesh is the playing surface: tops flat and closed, marks drawn flush, nothing decorative standing on a walking surface (the castle's crenels are flush for this reason).
- **Sounds:** `Tools/audio/make_beach_audio.py`, `make_desk_audio.py`, `make_garden_audio.py`, `make_balloon_audio.py`, `make_bazaar_audio.py` and `make_foundry_audio.py` write to `Imports/Audio/Final`; all 47 are imported to `/Game/BallMania/Audio` (loops looping, music in `SCL_Music`, the rest in `SCL_Effects`). Levels and loop joins were checked by numbers only.
- **Gallery:** `Gallery/Beach`, `Telegraph`, `Desk`, `Garden`, `Balloon`, `Bazaar` and `Foundry`, from x 120,000 in steps of 7,000, built by `Tools/gallery_minigames.py` (safe to rerun). Each is the game's floor at full size with its pieces on it, assembled where that shows how they fit (the mole, four balloons, the tower and ramp, the whole foundry). View from the +Y side, for example from (group x, 13500, 4800) toward (group x, 7800, 1500). They start that far along because `Magma_Stairs` in `Gallery/Magma` has bounds 34 km wide (x 79,000 to 113,000) and swallowed the first attempt at x 108,000; it looks like a scaling mistake and was left alone.
- **Not made:** maps, Blueprints, HUD glyphs (`T_UI_WaveGlyph`, `SeatGlyph`, `RockGlyph`, `PaperGlyph`, `ScissorsGlyph`, `SwirlGlyph`) and menu icons. Those belong to each game's build stages.

What was learned:

- **Check a glow in engine, not in the Blender preview.** The spec's lip orange (1.0, 0.38, 0.06) at glow 1.5 and `MI_Kit_MagmaGlow` (glow 3) both clipped to the same yellow and hid the floor's rings. Glow strengths near 1 with green at 0.2 to 0.3 of red stay orange.
- **Near-black materials don't make a ring.** `MI_Kit_MagmaCrust` beside `MI_Kit_MagmaBasaltDark` showed no edge at all. Zones that pay differently need clearly different values, not two darks.
- **Downward faces come out black** in the gallery's lighting. Anything seen from below (a balloon's underside) needs its own material with a little glow (`MI_Kit_Balloon*`, glow 0.3), the same fix as walls facing away from the sun.
- **A spec's sizes can be impossible together.** Up and Away's ramps are longer than its tiers are wide; nobody saw it until the pieces were laid out. Lay a spec's plan out to scale before modelling.
- **Reuse rule that worked:** take a prop library mesh when it does the same job at about the right size and no rule depends on its exact size; build new whenever a height or width is in the spec's jump checks. Seven of Mole in One's meshes came from the library; none of Meltdown's could.
- **Give each part of an assembly its own mesh and write the offsets down** (the mole's sockets, the balloon's rigging, flame and envelope heights), in the module's docstring and the spec.

## Gallery

`Art/Stylised/Kit/KitGallery` shows every piece in one place, grouped left to right (platforms, checkpoint arch and finish arch, pusher, spinner) on slab plinths at y 9000, z 1500, with a text label per group. Actors are in outliner folders `Gallery/<group>` with readable names. **When you add a piece, add it here as a new group further along X (spacing about 1,500) with its own folder and label.** View it from the +Y side (camera at y about 11300, yaw -90, pitch -28) so the sun lights the faces. It was copied from the minigame template map, so the template's cliffs and trees still stand around the origin; strip them if they bother you. `KitReview` is the older scratch copy of the Race map and can be deleted once the gallery covers everything.

## Adding a piece

Copy `assets/track_platform.py`, change the builder and slots, build, import, review. Then add a row above. Bumper field (16 Dec 2026): `bBumper` on `BP_Race_Hazard` makes every machine pop the bumper's mesh (scale +30%, decaying over 0.35 s) when a ball touches it; the knock itself is still server-side. A field is 10 `SM_Bumper` in staggered rows of 3 and 2 on `SM_Track_Slab_800` scaled 1.6 x 2.0 (see `Gallery/BumperField` in `KitGallery`); `sec_bumpers` in `race_course_gen.py` builds the same on a course but is not in `compose`, so seeded courses are unchanged. Knock strength and pop feel are untested in play. Likely next: gate, bridge plank, L-corner and wide-angle forks.

## First kit course: Race_Kit (16 Dec 2026)

`Minigames/Race/Courses/Race_Kit` is built entirely from kit pieces by `Tools/race_kit_course.py` (originally 7 gates, 15 hazards: S bend, spinner run, bumper field, steep/S-ramp/dip climb, three hammers with gantries, two pushers and a 45-degree wiggle, finish pad). It is listed in `DA_MG_Race.AltMaps`. To rebuild: duplicate `Race.umap` to `Courses/Race_<Name>`, open it, then `import race_kit_course as k; k.build("<Name>")`, then run `race_wire_kit.wire_current_level()` for the pusher floor inlays. Roads are 4 m pieces scaled 2x in width (8 m); turns scale uniformly 2x. Edit the `layout()` function to change the course; same code, same map. Jump is 450 here (game default 700): a placed `BP_CourseRules` actor (`JumpSpeed`), which `BP_Character` reads at BeginPlay on every machine; a map without one keeps the default. Layout after the design review: 12 m opening and spinner run; checkpoint then a fork after the bumpers (8 m loop, or a 4 m Peach lane with a 400 gap, `GAP`; since 16 Dec a hills loop or a 4 m hammer lane, see below); three-pusher finale on 12 m before the line. 48 pieces, 8 gates, 18 hazards. Each section has its own road colour (`COLOURS` in the script, slot 0 of the track pieces). 39 pieces after adding bends. Fixed 16 Dec: `environment()` was passing yaw as pitch to `spawn_sm` (rot is roll, pitch, yaw), tipping pillars, trees and rocks over; other courses keep the old scenery until regenerated. Script-driven play test only (no jumping or hazard timing); listed in `MapsToCook` (with `Race_Gumdrop`). Knocks were softened after it: spinner 500, hammer 550, bumper 650. `KnockSpeed` is only a minimum (a moving part hits at 1.3x its own speed), so `BP_Race_Hazard` also has `MaxKnockSpeed` (default 1800); set both to soften a moving hazard.

## Cookie Run overhaul (started 16 Dec 2026)

Order agreed: cookie jar, cookie models, bounce pad, wafer bridge, cookie plate, one at a time. `assets/cookie_jar.py` builds `SM_Jar_Body`, a wide open jar (4.7 m) with a heap of cookies, using the new `MI_Kit_Cookie`. A lid and cookie badges on the sides were tried and rejected.

- Jar heap: 12 large cookies (7 leaning on the rim, 4 above, 1 on top) over a plain mound, so each face and its chips show. More, smaller cookies overlapped into what looked like rubble.
- Pickup models done and in the game (`assets/cookie_pickups.py`): `SM_Pickup_Cookie` (1, round chip cookie), `SM_Pickup_Silver` (3, iced cream sandwich), `SM_Pickup_Gold` (5, triple stack with gold caramel and a cherry). The higher the stack, the more it is worth; a flower biscuit and a star were tried and rejected for not reading as cookies. Built at half size because `BP_Cookie` scales its mesh by 2. They use self-lit `MI_Pickup_*` materials so the shaded side of a spinning pickup stays bright. The stacks are turned in Blender so their top points along local -X, which is up in game. `BP_Cookie` swaps the mesh by `CookieType`; the materials in `S_CookieStats` are no longer used (its weights and points still are).
- Bounce pad done (`assets/bounce_pad.py`): a pink ridged jelly (`SM_Bounce_Jelly`, `SM_Bounce_Arrow`; a tart shell round it was rejected) on `Playground/BP_LaunchPad`, so every map with pads has it. The jelly squashes and wobbles for half a second on a hit (tick), and the construction script turns the arrows to the horizontal `LaunchVelocity` (hidden on straight-up pads). Trigger and launch are unchanged.
- In the map (16 Dec): the jar replaces the cake, with a 10 m spinner sweeping round it; kit pushers, `SM_Wafer_Bridge` bridges and `SM_Cookie_Plate` markers (`assets/cookie_run_pieces.py`; rim tinted on spots that always give silver or gold).
- Jar tipping: `Minigames/CookieRun/BP_CookieJar` wobbles for 2 s and every `Period` (20 s) fills the eight `bBurst` spawners, whose cookies arc out of the jar and vanish after 8 s. Untick `bTipping` on the placed jar to turn it off.

## The generated courses on the kit (16 Dec 2026)

The seven generated courses (Meadow, Sunrise, Blueberry, Ridge, Cloudtop, Fudge, Gumdrop) were rebuilt from kit pieces by `Tools/race_kit_gen.py`, in Race_Kit's style: kit roads with one colour per section (`COLOURS` per palette), kit hazards and gantries, `BP_CourseRules` with jump 450, and the same `environment()` scenery. Each keeps its seed, palette and section order (`PLANS`, read from what `race_course_gen.layout()` made for that seed), and Gumdrop keeps its authored order, rest stops and Steps/Hills fork. Their old ribbon meshes (`Courses/Meshes/<Name>/SM_<Name>_S##_Top/_Body`) were deleted; the hill island meshes in the same folders are still used. To rebuild one: `kg.open_course("<Name>")`, `kg.build("<Name>")`, then `race_wire_kit.wire_current_level()` (see the script's header). `layout(name)` runs outside the editor with a stub `unreal` module. Not played by hand.

- Racing line, start to finish: 33,000 to 37,000 units, Gumdrop 39,500 (the ribbon versions were about 29,000; Race_Kit is about 45,000). Kit turns are wide (12 m radius at 2x), so a kit section runs longer than its ribbon version. Cut a section if a course plays long.
- **Cut short, same day.** Richard found the races long and lonely, so `PLANS` now has two or three sections per course, with no rest stop before the finish and a wide, busy section last (spinners, bumps, hills, or Gumdrop's stones) so places can change at the end. Lengths are now Meadow 18,400 (fork, spinners), Sunrise 21,000 (stones, fork, bumps), Blueberry 17,800 (climb, pad, spinners), Ridge 18,500 (pad, hammers, hills), Cloudtop 18,500 (stones, pad, hills), Fudge 17,700 (gaps, pushers, bumps) and Gumdrop 22,300 (gaps, fork, stones). A section averages 3,000 to 5,800 units, the fork 8,700, a rest stop 1,000, and the start and finish together about 2,300.
- **Fork redesign, same day.** The fork's short lane is now `gauntlet`: a 4 m lane with three hammers (a third of a period apart, 300 hop after the first) and narrow gantries (`gantry` takes the road's half width). The long lane is a 12 m hills loop out to one side on 90-degree turns, about 40% longer. Fork section about 8,400 on the short lane. Meadow is now 20,300, Sunrise 24,400 and Gumdrop 25,800 counted along the longer loop; the racing line is about 3,000 shorter. Gumdrop's Steps/Hills fork became the shared one. `Race_Kit` got the same fork and lost its S bend, climb, hammer section and pusher wiggle: about 23,500 units, 5 gates.
- **Gantry posts must clear the swing, not the road.** The narrow lane's first gantries put posts at the lane's edge (240 out) and the hammers swung through them; even the 8 m gantries (440) were clipped at 62 degrees. The head hangs 480 below the pivot and reaches about 550 sin(swing) + 95 cos(swing) to the side, so `KitBuilder.gantry` now places posts at that plus the post radius and a margin (612 at 62 degrees), or at the road's edge if that is further. The 4 m lane's hammers swing 52 degrees (`Swing` in `hazard_props`), which still carries the whole head past the lane's edge, with posts at 574. To check a swing by eye in the editor, set each hammer's `Pivot` component roll to its `SwingDegrees` and set it back to 0 afterwards.
- Rest stops are a 12 m square with 680 of level floor before the gate. Courses start at z 2400 (Race_Kit 2000) so the downhill sections stay above the 1600 floor.
- What was learned:
  - **Measure length along the racing line** (one fork lane), not the x extent or both lanes. The first pass came out 50% longer than the ribbons because the fork's second lane was counted too.
  - **Descend with a ramp laid backwards** (`Course.down`): place it at the far, low end, turned 180 degrees, so its top meets the road at the current height.
  - **Keep the heading within 90 degrees of the course direction** (`pick`, `straighten`): with 45 and 90 degree turns only, that rules out the road crossing itself, and `check` only has to look at neighbouring parts.
  - **Lay out first, spawn later.** `KitBuilder.gantry` spawns at once, so a layout that is retried would leave gantries behind; `Course` records them and `build` spawns them after the layout passes its checks.
  - **Check offline with a plan view.** A top-down SVG of every course (pieces as rectangles, gates and hazards as dots) caught the length problem before anything was built.

The classic `Race.umap` still has its hand-built track (its gates and hazards are kit pieces). `Tools/race_course_gen.py` still makes ribbon tracks; use `race_kit_gen.py` for new courses.

## Wired into Race

16 December 2026: the arch, pusher and spinner are live in `Race` and the seven generated courses (`Minigames/Race/Courses`).
- `BP_Race_Checkpoint` builds the kit arch itself (posts at +/-Width/2, beam scaled Y = (Width + 100) / 900, `bFinish` picks the checker beam and gold stripes), so every gate in every course changed.
- `BP_Race_Hazard` shows the kit hub on the Rod whenever `SpinRate` is not 0. The bar and head are set per instance (`HitMesh`, `HitMaterial` = `MI_Kit_CandyRed`, `HitScale` 1 for the pusher, length / 10 on X for the spinner).
- `Tools/race_wire_kit.py` upgraded the existing hazards in place (open the map, run it in the editor); it also adds a `PusherTrack_*` floor inlay under pushers that have solid floor along their whole path (none on climbing beams: it would hang over the gaps). It is safe to run twice. `Tools/race_course_gen.py` now creates kit hazards for new courses (it does not add the tracks; run the wire script afterwards).
- The generated courses have since been rebuilt on kit roads (see above); only the classic `Race` map keeps its old track.
- Not play-tested: check gate collision, spinner and pusher knock-back, and how the hub and bar read at speed.

## Giant rooms and props

- **Walls around a level go dark** on the sides facing away from the sun. Give their materials some glow (`EmissiveColor` = `Color`, strength about 0.3) and turn off their shadow casting.
- **Keep tall props well behind the camera paths** (the intro fly-up starts 20 m out; here the props are 25 to 40 m out).
- **A few very large, familiar objects set the scale** better than lots of small scenery.
- **Check each part shows its own colour.** `chamfer_box` used to leave a box's six big faces on the mesh's first material, so cupboards and appliances came out wall-coloured (fixed 16 December 2026). Meshes exported before then keep their look until rebuilt, and may change when they are.
- **A room is read from its fixtures.** Tiles and flat window shapes didn't look like a kitchen; cupboards, worktops, a sink, fridge, cooker and shelves did.
- **Make windows real holes** with something outside (lawn, fence, trees). A painted pane looks fake as soon as the camera moves.
- **Ring-shaped cereal reads as doughnuts** at this scale, and many of them swamp the scene. Use a distinct shape (stars) and only a small spill.
- **Carry walls above the view** (80 m here), or sky shows over the top of the room.

## Effects built from kit meshes

`BP_BombBlast` is the example: a few low-poly meshes moved and scaled by a short Blueprint, spawned replicated by the host.

- **Order the layers.** Fire first, smoke a beat later; together, the dark smoke hid the fire.
- **Bright unlit colours clip.** An emissive with high red and green turns yellow or white. For orange keep green low (`M_Kit_BlastFire`: 2.2, 0.32, 0.01).
- **Check a material name isn't taken** before making an instance. `MI_Kit_Rope` already existed and had its colour overwritten.

## Gotcha: FBX flips Y

A Blender +Y arrives in UE as -Y (X and Z are unchanged). `track_pieces.py` bends and tilts toward -Y in Blender for this reason, so the piece travels +Y in UE. Symmetric pieces do not care, but anything directional must be checked with `GetActorBounds` after import.

## Gotcha: bent caps

Blender's ear-clipping flips triangles when a big cap is bent into a concave shape (the first turns had a filled-in inner edge). `cap(..., fill=True)` in `kit_lib.py` uses a constrained triangle fill instead; `build_slab` uses it for any piece with a `post` transform. Check new bent shapes from straight above (and in wireframe) before importing.

## Scaling pieces in levels

Platforms are built to be scaled in the level (actor scale); collision scales with them. Tested in `KitGallery` under `Gallery/ScaleTest`.

| Piece | Scale it like this | Result |
|---|---|---|
| Slabs, plank | X = width, Y = length, **keep Z = 1** (keeps the thickness and the frosting depth) | width = 4 m x Sx, length = piece length x Sy. 3 x 3 looks fine; past about 4x the drips get wide |
| Discs | X and Y (an ellipse is fine), Z = 1 | diameter = 4 m or 8 m x scale |
| Turns | **uniform only** (same on X, Y, Z) | radius = 6 m x s, lane = 4 m x s, exit = s x (6, 6) for 90 degrees; pivot stays at the entry |
| Ramps | Y = length, X = width, Z = rise (and thickness) | slope = rise x Sz / (length x Sy); for the same slope as the original use Sy = Sz, for a longer gentler ramp raise Sy only |

Uniform scaling of any platform keeps the proportions exactly. Non-uniform scaling stretches the lip and drips by the same factor, which reads as chunkier frosting and is fine up to about 3 to 4 times. If a very large flat area is needed (a start pad for 12), scale `SM_Track_Slab_800` rather than a small slab. A real level should keep scales to round numbers (2, 3, 4) so neighbouring pieces meet cleanly.
