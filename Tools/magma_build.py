"""Builds the Magma Foundry board map and its kit gallery group. Run in the editor (see docs/board-game.md):

    import importlib, magma_build; importlib.reload(magma_build)
    magma_build.gallery()        # with Art/Stylised/Kit/KitGallery open: the Gallery/Magma group
    magma_build.build()          # with Board/Maps/Board_MagmaFoundry open: the whole board

Both are safe to run again: they delete what they made first (by outliner folder).
Positions come from Tools/magma_layout.py (metres, Blender axes); to_ue converts.
"""
import math
import random
import sys

import unreal

sys.path.insert(0, "G:/Documents/Projects/BallMania/Tools")
import magma_layout as L  # noqa: E402

KIT = "/Game/BallMania/Art/Stylised/Kit/"
MAP = "/Game/BallMania/Board/Maps/Board_MagmaFoundry"

_actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def mesh(name):
    """A kit mesh by name, or any asset by full path (a path must not be prefixed: '//' is a fatal error)."""
    return unreal.load_asset(name if name.startswith("/") else KIT + name)


def spawn(name, label, loc, rot=(0, 0, 0), scale=(1, 1, 1), folder="", collide=True, camera=False, shadow=True):
    """Static mesh actor. loc in cm, rot = (pitch, yaw, roll) in degrees. collide=False: no collision at all;
    camera=False: blocks pieces but not the board camera.

    Collision is set on the component with use_default_collision off. With it on (a StaticMeshActor's default) the
    component copies the mesh's BlockAll settings again whenever it loads, so set_collision_enabled() and
    set_collision_response_to_channel() made here were lost on save (every prop was BlockAll until 21 Dec 2026)."""
    a = _actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc),
                                       unreal.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1]))
    a.static_mesh_component.set_static_mesh(mesh(name) if isinstance(name, str) else name)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    c = a.static_mesh_component            # actor properties first: setting one rebuilds the components
    if not shadow:
        c.set_editor_property("cast_shadow", False)
    c.set_editor_property("use_default_collision", False)
    if not collide:
        c.set_collision_profile_name("NoCollision")
    else:
        c.set_collision_profile_name("BlockAll")
        if not camera:
            c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,
                                                unreal.CollisionResponseType.ECR_IGNORE)
    return a


_terrain = None


def terrain_z(x, y):
    """Height of the real terrain mesh at layout point (x, y) in metres, or None off the mesh. Everything that
    stands on the ground is placed with this, not with magma_layout.height(): the mesh is height() sampled on a
    1.5 m grid, which differs from it on slopes."""
    ux, uy, _ = L.to_ue(x, y)
    loc = _terrain.line_trace_component(unreal.Vector(ux, uy, 20000), unreal.Vector(ux, uy, -5000), True, False,
                                        False)[0]
    return None if (loc.x == 0 and loc.y == 0 and loc.z == 0) else loc.z / 100.0


def ground_ring(x, y, r):
    """(lowest, highest, centre) of the terrain mesh over a footprint of radius r, or None if any sample misses."""
    zs = [terrain_z(x, y)] + [terrain_z(x + 0.7 * r * math.cos(k * math.pi / 4), y + 0.7 * r * math.sin(k * math.pi / 4))
                              for k in range(8)]
    if any(z is None for z in zs):
        return None
    return min(zs), max(zs), zs[0]


def _check_terrain():
    """Refuse to build on a terrain mesh that wasn't built from this layout: along every flat route the mesh must
    match the layout's ledge height (it did not on 20 Dec 2026, and props floated 12 m up)."""
    worst, where = 0.0, None
    for a, b in L.SEGS:
        if abs(a[2] - b[2]) > 0.01:
            continue
        n = max(2, int(math.dist(a[:2], b[:2]) / 2.0))
        for k in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            if (L.fall_near(x, y)[0] < L.FALL_HALF + 3.0 or L.bridge_near(x, y)[0] < L.CORRIDOR
                    or L._poly_near(x, y, L.RIVER)[0] < 5.0):
                continue                   # bridges span these
            z = terrain_z(x, y)
            err = 99.0 if z is None else abs(z - a[2])
            if err > worst:
                worst, where = err, (round(x, 1), round(y, 1))
    if worst > 0.1:
        raise RuntimeError("SM_Magma_Terrain doesn't match magma_layout (off by %.2f m at %s): run build_kit.py -- "
                           "magma and import_magma() first" % (worst, where))


def clear(prefix):
    n = 0
    for a in _actors.get_all_level_actors():
        if str(a.get_folder_path()).startswith(prefix):
            _actors.destroy_actor(a)
            n += 1
    return n


def label(text, loc, folder, size=60):
    a = _actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(*loc), unreal.Rotator(0, 0, 90))
    t = a.text_render
    t.set_text(text)
    t.set_editor_property("world_size", size)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    a.set_actor_label("Magma_Label")
    a.set_folder_path(folder)
    return a


# ---- gallery --------------------------------------------------------------------------------------------------------
GALLERY_ROWS = [
    ["SM_Board_Space_Blue", "SM_Board_Space_Red", "SM_Board_Space_Yellow", "SM_Board_Space_Purple",
     "SM_Board_Space_Green", "SM_Board_StartPad", "SM_Magma_Trophy"],
    ["SM_Magma_Totem", "SM_Magma_Crystal", "SM_Magma_Gear_Large", "SM_Magma_Gear_Small", "SM_Magma_Rock_A",
     "SM_Magma_Rock_B", "SM_Magma_Rock_C", "SM_Magma_Columns", "SM_Magma_Vent", "SM_Magma_Brazier", "SM_Magma_Pillar"],
    ["SM_Magma_Tree", "SM_Magma_Fern", "SM_Magma_Grass", "SM_Magma_Shrub", "SM_Magma_Pebbles", "SM_Magma_Stairs",
     "SM_Magma_RopeBridge", "SM_Magma_StoneBridge", "SM_Magma_SeaStack"],
    ["SM_Board_Space_Orange", "SM_Board_Space_Charcoal", "SM_Board_Space_Cyan", "SM_Board_Space_Brown",
     "SM_Board_PlayerDie", "SM_Board_CookieJar", "SM_Magma_MineCart", "SM_Magma_Geyser", "SM_Magma_Ingots",
     "SM_Magma_CrystalBlue"],
    ["SM_Magma_Gantry", "SM_Magma_Smelter", "SM_Magma_IronBridge", "SM_Magma_TunnelArch", "SM_Magma_CrystalBig",
     "SM_Magma_RockArch", "SM_Board_JarBeam", "SM_Board_ForkArrow", "SM_Board_RouteGlint"],
]
GX, GY, GZ = 95000.0, 9000.0, 1500.0
WIDE = {"SM_Board_StartPad": 900, "SM_Magma_RopeBridge": 500, "SM_Magma_StoneBridge": 700, "SM_Magma_Columns": 500,
        "SM_Magma_Gear_Large": 550, "SM_Magma_SeaStack": 900, "SM_Magma_Stairs": 500, "SM_Magma_Tree": 400,
        "SM_Magma_Gantry": 900, "SM_Magma_Smelter": 900, "SM_Magma_IronBridge": 700, "SM_Magma_TunnelArch": 1000,
        "SM_Magma_CrystalBig": 800, "SM_Magma_RockArch": 1500, "SM_Magma_Geyser": 550, "SM_Board_JarBeam": 400}


def gallery():
    folder = "Gallery/Magma"
    clear(folder)
    spawn("/Engine/BasicShapes/Cube", "Magma_Floor", (GX + 2600, GY + 1000, GZ - 50), scale=(66, 40, 1),
          folder=folder)
    floor = [a for a in _actors.get_all_level_actors() if a.get_actor_label() == "Magma_Floor"][0]
    floor.static_mesh_component.set_material(0, unreal.load_asset(KIT + "MI_Kit_MagmaAsh"))
    for r, row in enumerate(GALLERY_ROWS):
        x = GX - 600
        y = GY - 500 + r * 700
        for name in row:
            w = WIDE.get(name, 330)
            x += w / 2
            loc = (x, y, GZ)
            rot = (0, 0, 0)
            scale = (1, 1, 1)
            if name.startswith("SM_Magma_Gear"):
                loc = (x, y, GZ + (200 if "Large" in name else 120) * 0.7)
            if name == "SM_Magma_Stairs":
                scale = (300, 300, 150)
                loc = (x, y - 150, GZ)
            if name in ("SM_Magma_RopeBridge",):
                loc = (x, y - 250, GZ + 60)
                scale = (1, 0.5, 1)
            if name == "SM_Magma_StoneBridge":
                loc = (x, y, GZ + 150)
                scale = (1, 0.5, 1)
            if name == "SM_Magma_SeaStack":
                scale = (0.5, 0.5, 0.5)
            if name == "SM_Board_PlayerDie":
                loc = (x, y, GZ + 60)
            if name == "SM_Magma_IronBridge":
                loc = (x, y, GZ + 60)
                scale = (1, 0.5, 1)
            spawn(name, name.replace("SM_", ""), loc, rot, scale, folder=folder)
            if name == "SM_Magma_Gantry":              # its crucible hangs from the chains
                spawn("SM_Magma_Crucible", "Magma_Crucible", (x, y, GZ + 480), folder=folder)
            x += w / 2
    spawn("SM_Magma_Temple", "Magma_Temple", (GX + 6000, GY + 300, GZ), folder=folder)
    label("Magma Foundry board kit", (GX + 2600, GY + 1600, GZ + 30), folder)
    unreal.EditorLevelLibrary.save_current_level()
    return "ok"


# ---- map ------------------------------------------------------------------------------------------------------------
TEMPLATE = "/Game/BallMania/Minigames/Template/Template"
SKY = "/Game/BallMania/Board/Materials/M_MagmaSky"
KEEP = ("Lighting", "Environment/Clouds")     # folders kept from the template copy


def make_map():
    """Copy the template map (sky sphere, cel shading, fog) to MAP and strip its scenery. Opens it."""
    lib = unreal.EditorAssetLibrary
    if not lib.does_asset_exist(MAP):
        lib.duplicate_asset(TEMPLATE, MAP)
    # duplicate_asset only makes the copy in memory: load_map reads from disk, so save it first, or load_map
    # quietly fails and leaves the previous map open (the template was overwritten this way on 19 Dec 2026)
    lib.save_asset(MAP, only_if_is_dirty=False)
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    _check_open()
    for a in _actors.get_all_level_actors():
        f = str(a.get_folder_path())
        cn = a.get_class().get_name()
        if f.startswith(KEEP) or f.startswith("Board") or cn in ("SkyLight", "WorldSettings", "PlayerStart"):
            continue
        if cn in ("StaticMeshActor", "BlockingVolume", "CameraActor") or cn.startswith("BP_"):
            _actors.destroy_actor(a)
    ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
    ws.set_editor_property("default_game_mode", None)
    unreal.EditorLevelLibrary.save_current_level()


def make_sky():
    """Dusk gradient on the sky sphere: hot orange at the horizon, violet above, deep blue at the top."""
    lib, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
    if lib.does_asset_exist(SKY):
        lib.delete_asset(SKY)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_MagmaSky", SKY.rsplit("/", 1)[0], unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("is_sky", True)
    E = unreal

    def node(cls, x, y):
        return mel.create_material_expression(mat, cls, x, y)

    def const3(rgb, x, y):
        n = node(E.MaterialExpressionConstant3Vector, x, y)
        n.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
        return n

    nrm = node(E.MaterialExpressionVertexNormalWS, -1400, 0)
    mask = node(E.MaterialExpressionComponentMask, -1200, 0)
    mask.set_editor_property("r", False)
    mask.set_editor_property("g", False)
    mask.set_editor_property("b", True)
    mel.connect_material_expressions(nrm, "", mask, "")
    # low band: horizon (0) -> violet at about 0.25
    lo = node(E.MaterialExpressionMultiply, -1000, -100)
    mel.connect_material_expressions(mask, "", lo, "A")
    lo.set_editor_property("const_b", 4.0)
    lo_s = node(E.MaterialExpressionSaturate, -850, -100)
    mel.connect_material_expressions(lo, "", lo_s, "")
    hi = node(E.MaterialExpressionMultiply, -1000, 150)
    mel.connect_material_expressions(mask, "", hi, "A")
    hi.set_editor_property("const_b", 1.4)
    hi_s = node(E.MaterialExpressionSaturate, -850, 150)
    mel.connect_material_expressions(hi, "", hi_s, "")
    horizon, violet, top = const3((1.0, 0.36, 0.13), -850, -400), const3((0.32, 0.1, 0.42), -850, -300), \
        const3((0.03, 0.03, 0.12), -850, 350)
    l1 = node(E.MaterialExpressionLinearInterpolate, -600, -250)
    mel.connect_material_expressions(horizon, "", l1, "A")
    mel.connect_material_expressions(violet, "", l1, "B")
    mel.connect_material_expressions(lo_s, "", l1, "Alpha")
    l2 = node(E.MaterialExpressionLinearInterpolate, -350, 0)
    mel.connect_material_expressions(l1, "", l2, "A")
    mel.connect_material_expressions(top, "", l2, "B")
    mel.connect_material_expressions(hi_s, "", l2, "Alpha")
    mel.connect_material_property(l2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    lib.save_loaded_asset(mat)
    return mat


def light_dusk():
    """Low warm sun from the west, violet fill, orange-violet fog, dusk sky."""
    sky = unreal.load_asset(SKY)
    for a in _actors.get_all_level_actors():
        lab, cn = a.get_actor_label(), a.get_class().get_name()
        if lab == "SkySphere":
            a.static_mesh_component.set_material(0, sky)
        elif lab == "DirectionalLight":
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-17, yaw=-35), False)
            c = a.light_component
            c.set_intensity(3.2)
            c.set_light_color(unreal.LinearColor(1.0, 0.62, 0.38, 1.0))
        elif lab == "FillLight":
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-35, yaw=150), False)
            c = a.light_component
            c.set_intensity(0.9)
            c.set_light_color(unreal.LinearColor(0.55, 0.45, 1.0, 1.0))
        elif cn == "SkyLight":
            a.light_component.set_intensity(1.1)
        elif cn == "ExponentialHeightFog":
            c = a.component
            c.set_editor_property("fog_density", 0.006)
            c.set_editor_property("fog_height_falloff", 0.12)
            c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.55, 0.3, 0.32, 1.0))
            a.set_actor_location(unreal.Vector(0, 0, -200), False, False)


def _yaw_y(ax, ay, bx, by):
    """UE yaw that points a mesh's Blender +Y axis (UE -Y) from a to b (both in UE units)."""
    return math.degrees(math.atan2(bx - ax, -(by - ay)))


SPACE_MESH = {"B": "SM_Board_Space_Blue", "R": "SM_Board_Space_Red", "Y": "SM_Board_Space_Yellow",
              "E": "SM_Board_Space_Purple", "Fork": "SM_Board_Space_Green", "W": "SM_Board_Space_Orange",
              "X": "SM_Board_Space_Charcoal", "G": "SM_Board_Space_Cyan", "C": "SM_Board_Space_Brown"}
PROP_MESH = {"Rock": ["SM_Magma_Rock_A", "SM_Magma_Rock_A", "SM_Magma_Rock_B", "SM_Magma_Rock_C", "SM_Magma_Rock_C"], "Columns": ["SM_Magma_Columns"],
             "Crystal": ["SM_Magma_Crystal"], "Totem": ["SM_Magma_Totem"],
             "Gear": ["SM_Magma_Gear_Large", "SM_Magma_Gear_Small"], "Vent": ["SM_Magma_Vent"],
             "Tree": ["SM_Magma_Tree"], "Fern": ["SM_Magma_Fern"], "Grass": ["SM_Magma_Grass"],
             "Shrub": ["SM_Magma_Shrub"], "Pebbles": ["SM_Magma_Pebbles"], "Brazier": ["SM_Magma_Brazier"]}
PROP_COUNTS = {"Totem": 9, "Brazier": 15, "Columns": 22, "Rock": 120, "Gear": 7, "Crystal": 26, "Vent": 13,
               "Tree": 45, "Shrub": 90, "Fern": 144, "Grass": 320, "Pebbles": 48}     # placed in this order; braziers,
# vents and pebbles are as many as fit their rules (with one seed per kind, a count change moves no other kind)
SCENERY_ONLY = ("Fern", "Grass", "Shrub", "Pebbles", "Crystal", "Gear")    # (the gear meshes have no collision)


def _place_island():
    global _terrain
    F = "Board/Island"
    _terrain = spawn("SM_Magma_Terrain", "Terrain", (0, 0, 0), folder=F, camera=True).static_mesh_component
    spawn("SM_Magma_Lava", "Lava", (0, 0, 0), folder=F, collide=False, shadow=False)
    spawn("SM_Magma_Sea", "Sea", (0, 0, 0), folder=F, collide=False, shadow=False)
    spawn("SM_Magma_Foam", "Foam", (0, 0, 0), folder=F, collide=False, shadow=False)


SPACE_BP = "/Game/BallMania/Board/Core/BP_BoardSpace"
GAME_MODE = "/Game/BallMania/Board/Core/BP_Board_GM"
# BP_BoardSpace.Kind: what the game logic does there (docs/board-game.md)
KIND = {"Start": 0, "B": 1, "R": 2, "Y": 3, "E": 4, "Fork": 5, "Goal": 6, "W": 7, "X": 8, "G": 9, "C": 10, "Rail": 11}
FORK_LABELS = ("LONG WAY", "DRAWBRIDGE")       # what the turn player is asked at the fork: Next, then AltNext


def _board_space(kind, mesh_name, label, loc, yaw, folder="Board/Spaces"):
    """A BP_BoardSpace (the game logic's space). Kind first: setting an actor property rebuilds its components."""
    cls = unreal.load_asset(SPACE_BP).generated_class()
    a = _actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_editor_property("Kind", KIND[kind])
    a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(mesh(mesh_name) if mesh_name else None)
    return a


def _place_spaces():
    """The spaces as linked BP_BoardSpace actors: the start pad, the main route to the goal at the temple, and the
    shortcut from the fork over the drawbridge, rejoining the main route on the ledge."""
    spaces = L.spaces()
    main = {s["index"]: s for s in spaces if s["route"] == "main"}
    short = [s for s in spaces if s["route"] == "short"]
    made = {}
    for s in spaces:
        if s["kind"] == "Start":
            continue
        lab = "Space_%s_%02d_%s" % (s["route"].capitalize(), s["index"], s["kind"])
        loc = L.to_ue(s["x"], s["y"], s["z"])
        # face the numeral up from this space's own turn camera, not along the route (21 of 49 pucks were over 90
        # degrees off their camera with the route yaw)
        made[(s["route"], s["index"])] = _board_space(s["kind"], SPACE_MESH[s["kind"]], lab, loc,
                                                     L.puck_yaw(loc[0], loc[1]))
    # start pad: behind the first space on its own flat plaza, square to the route
    a, b = L.MAIN[0], L.MAIN[1]
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    pad = L.to_ue(L.START_PAD[0], L.START_PAD[1], a[2])
    spawn("SM_Board_StartPad", "StartPad", pad, (0, -yaw, 0), folder="Board/Landmarks")
    start = _board_space("Start", "SM_Magma_StartArch", "Space_Start", pad, -yaw)
    # the goal: the top of the last stairs, in front of the temple (no puck)
    end = L.MAIN[-1]
    goal = _board_space("Goal", None, "Space_Goal", L.to_ue(end[0], end[1], end[2]), 0)
    # links: Next forward, Prev back along the main way (moving back never takes the shortcut)
    last = max(main)
    start.set_editor_property("Next", made[("main", 1)])
    made[("main", 1)].set_editor_property("Prev", start)
    for i in range(1, last):
        made[("main", i)].set_editor_property("Next", made[("main", i + 1)])
        made[("main", i + 1)].set_editor_property("Prev", made[("main", i)])
    made[("main", last)].set_editor_property("Next", goal)
    goal.set_editor_property("Prev", made[("main", last)])
    # the mine-cart ride (cookie jar mode only): goal -> rail stops down the track -> the start. The race ends at the
    # goal, so it never goes this way
    rails = []
    for k, rl in enumerate(L.rails()):
        rails.append(_board_space("Rail", None, "Rail_%02d" % k, L.to_ue(rl["x"], rl["y"], rl["z"]), -rl["yaw"],
                                  folder="Board/Spaces/Rails"))
    chain = [goal] + rails + [start]
    for a, b in zip(chain, chain[1:]):
        a.set_editor_property("Next", b)
    fork = next(i for i, s in main.items() if s["kind"] == "Fork")
    e = L.SHORT[-1]
    rejoin = min((i for i in main if i > fork), key=lambda i: math.hypot(main[i]["x"] - e[0], main[i]["y"] - e[1]))
    f = made[("main", fork)]
    f.set_editor_property("AltNext", made[("short", short[0]["index"])])
    f.set_editor_property("NextLabel", FORK_LABELS[0])
    f.set_editor_property("AltLabel", FORK_LABELS[1])
    made[("short", short[0]["index"])].set_editor_property("Prev", f)
    for s, t in zip(short, short[1:]):
        made[("short", s["index"])].set_editor_property("Next", made[("short", t["index"])])
        made[("short", t["index"])].set_editor_property("Prev", made[("short", s["index"])])
    made[("short", short[-1]["index"])].set_editor_property("Next", made[("main", rejoin)])
    # fewest spaces to the goal from each space (the shortcut counts)
    dist = {goal.get_path_name(): 0}

    def to_goal(sp):
        key = sp.get_path_name()
        if key not in dist:
            best = 1 + to_goal(sp.get_editor_property("Next"))
            alt = sp.get_editor_property("AltNext")
            if alt:
                best = min(best, 1 + to_goal(alt))
            dist[key] = best
        return dist[key]

    for sp in list(made.values()) + [start]:
        sp.set_editor_property("ToGoal", to_goal(sp))
    # Index: what the game instance saves a player's space as while a minigame is played (start 0, then the
    # route, the goal and the rails)
    for i, sp in enumerate([start] + list(made.values()) + [goal] + rails):
        sp.set_editor_property("Index", i)
    return len(made)


def spaces_only():
    """Rebuild only the spaces (and the start pad) in the open board map, and set its game mode."""
    _check_open()
    clear("Board/Spaces")
    for a in _actors.get_all_level_actors():
        if a.get_actor_label() == "StartPad":
            _actors.destroy_actor(a)
    n = _place_spaces()
    _set_game_mode()
    unreal.EditorLevelLibrary.save_current_level()
    return n


def _set_game_mode():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", unreal.load_asset(GAME_MODE).generated_class())


def _along(a, b, dist_a, dist_b):
    """The points dist_a in from a and dist_b in from b on a -> b (layout metres), with a's and b's own heights."""
    ln = math.dist(a[:2], b[:2])
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    return (a[0] + ux * dist_a, a[1] + uy * dist_a, a[2]), (b[0] - ux * dist_b, b[1] - uy * dist_b, b[2])


def _place_bridges_stairs():
    """Stairs and bridges start a landing's length in from the spaces at their ends (L.LAND), so no step or plank
    is under a puck; the layout keeps the ground flat on the landings and under the decks."""
    F = "Board/Paths"
    for a, b in L.stairs():
        a2, b2 = _along(a, b, L.LAND, L.LAND)
        ax, ay, az = L.to_ue(*a2)
        bx, by, bz = L.to_ue(*b2)
        run = math.hypot(bx - ax, by - ay)
        spawn("SM_Magma_Stairs", "Stairs_%d" % int(a[2]), (ax, ay, az), (0, _yaw_y(ax, ay, bx, by), 0),
              (4.4, run / 100.0, (bz - az) / 100.0), folder=F, camera=True)
    for name, route, i in L.BRIDGES:
        r = L.SHORT if route == "short" else L.MAIN
        a, b = r[i], r[i + 1]
        a2, b2 = _along(a, b, *L.bridge_ends(a, b))
        ax, ay, az = L.to_ue(*a2)
        bx, by, bz = L.to_ue(*b2)
        run = math.hypot(bx - ax, by - ay)
        length = math.hypot(run, bz - az)
        tilt = math.degrees(math.atan2(bz - az, run))
        yaw = _yaw_y(ax, ay, bx, by)
        if name == "RopeBridge":
            spawn("SM_Magma_RopeBridge", "RopeBridge", (ax, ay, az), (0, yaw, tilt), (1.2, length / 1000.0, 1),
                  folder=F, camera=True)
            # winch gears either side of the shore end, half sunk in the ground, outside the corridor (the scatter
            # keeps props off them)
            for k, (gx, gy) in enumerate(L.bridge_gears()):
                spawn("SM_Magma_Gear_Small", "BridgeGear_%d" % k, L.to_ue(gx, gy, ground_ring(gx, gy, 0.7)[0] + 0.45),
                      (0, yaw + 90, 0), (0.6, 0.6, 0.6), folder=F, collide=False)
        else:
            # the stone bridge mesh's deck is 10 m long and centred on its origin
            spawn("SM_Magma_StoneBridge", name, ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2), (0, yaw, tilt),
                  (0.95, length / 1000.0, 1), folder=F, camera=True)
    for c in L.crossings():
        rad = math.radians(c["yaw"])
        dx, dy = math.cos(rad) * 100, -math.sin(rad) * 100
        if c["what"] == "Fall":
            # the foundry's iron bridge spans the whole gap but stops a landing short of the spaces at its ends
            a, b = next((p, q) for p, q in zip(L.MAIN, L.MAIN[1:]) if L._gap(p, q)
                        and L._seg_dist(c["x"], c["y"], p, q)[0] < 0.5)
            ln = math.dist(a[:2], b[:2]) - 2 * L.LAND
            x, y, z = L.to_ue((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2])
            spawn("SM_Magma_IronBridge", "Bridge_Fall", (x, y, z), (0, _yaw_y(0, 0, dx, dy), 0),
                  (1.15, ln / 12.1, 1), folder=F, camera=True)
        else:
            x, y, z = L.to_ue(c["x"], c["y"], c["z"])
            spawn("SM_Magma_StoneBridge", "Bridge_%s" % c["what"], (x, y, z), (0, _yaw_y(0, 0, dx, dy), 0),
                  (1.25, 1.4, 1), folder=F, camera=True)


def _place_landmarks():
    F = "Board/Landmarks"
    tx, ty = L.TEMPLE
    a = L.MAIN[-1]
    face = math.degrees(math.atan2(a[1] - ty, a[0] - tx))          # steps face the last stairs
    x, y, z = L.to_ue(tx, ty, L.TOP)
    spawn("SM_Magma_Temple", "Temple", (x, y, z - 10), (0, -face, 0), folder=F, camera=True)
    spawn("SM_Magma_Trophy", "Trophy", (x, y, z - 10 + 351), (0, -face, 0), (1.3, 1.3, 1.3), folder=F, collide=False)
    # broken columns round the temple, on flat plateau ground, off the goal path, the gantry pad and the track
    k, n = 0, 0
    while k < 36 and n < 6:
        ang = math.radians(face + 40 + k * 10)
        k += 1
        for rr in (10.0, 9.6, 10.6):
            px, py = tx + rr * math.cos(ang), ty + rr * math.sin(ang)
            if (L.route_dist(px, py, plazas=False) < L.CORRIDOR + 1.2 or L.track_near(px, py)[0] < L.TRACK_W + 2.0
                    or math.hypot(px - L.GANTRY[0], py - L.GANTRY[1]) < L.GANTRY_R + 1.5):
                continue
            g = ground_ring(px, py, 1.0)
            if g is None or g[1] - g[0] > 0.4 or abs(g[0] - L.TOP) > 0.6:
                continue
            spawn("SM_Magma_Pillar", "Ruin_%d" % n, L.to_ue(px, py, g[0] - 0.1), (0, k * 53.0, 0), folder=F)
            n += 1
            k += 2                                         # leave a gap before the next one
            break
    if n < 4:
        unreal.log_warning("magma_build: only %d ruins round the temple" % n)
    _place_track()
    _place_geysers()
    _place_foundry()
    _place_grotto()
    # sea stacks
    rnd = random.Random(5)
    cx, cy = L.ISLAND_C
    for k in range(9):
        ang = 2 * math.pi * k / 9 + rnd.uniform(-0.2, 0.2)
        r = 1.0
        while L.coast(cx + r * math.cos(ang), cy + r * math.sin(ang)) < 1.15:
            r += 1.0
        r += rnd.uniform(4, 18)
        s = rnd.uniform(0.6, 1.3)
        spawn("SM_Magma_SeaStack", "SeaStack_%d" % k, L.to_ue(cx + r * math.cos(ang), cy + r * math.sin(ang), L.SEA),
              (0, rnd.uniform(0, 360), 0), (s, s, s * rnd.uniform(0.8, 1.3)), folder="Board/Sea", collide=False)


def _place_track():
    """The mine-cart track (its own mesh, at the origin), the tunnel arch over it, and an empty cart by the start."""
    F = "Board/Track"
    spawn("SM_Magma_Track", "Track", (0, 0, 0), folder=F, collide=False, shadow=True)
    tx, ty = L.TUNNEL
    best = min(L.TRACK_SEGS, key=lambda ab: L._seg_dist(tx, ty, ab[0], ab[1])[0])
    (a, b), (_, t) = best, L._seg_dist(tx, ty, best[0], best[1])
    px, py, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t   # on the track
    ax, ay, az = L.to_ue(*a)
    bx, by, bz = L.to_ue(*b)
    tilt = math.degrees(math.atan2(bz - az, math.hypot(bx - ax, by - ay)))    # along the grade, like the bridges
    spawn("SM_Magma_TunnelArch", "TunnelArch", L.to_ue(px, py, z - L.SHELF - 0.03), (0, _yaw_y(ax, ay, bx, by), tilt),
          folder=F,
          collide=False)
    # a parked cart on the end of the line, beside the start pad, past the ride's last stop
    x, y, z, _ = L.track_point(L.TRACK_LEN - 1.2)
    fx, fy, _, _ = L.track_point(L.TRACK_LEN - 2.2)
    ex, ey, ez = L.to_ue(x, y, z)
    fx, fy, _ = L.to_ue(fx, fy, 0)
    spawn("SM_Magma_MineCart", "ParkedCart", (ex, ey, ez), (0, _yaw_y(fx, fy, ex, ey), 0), folder=F, collide=False)
    # two braziers by the head of the line at the temple, where the ride starts: clear of the track, the last
    # stairs and the cart's hop from the goal onto the first rail stop
    r0, goal = L.rails()[0], L.MAIN[-1]
    spots = []
    for k in range(48):
        a = 2 * math.pi * (k % 24) / 24
        rad = 2.6 if k < 24 else 3.4
        x, y = r0["x"] + rad * math.cos(a), r0["y"] + rad * math.sin(a)
        if (L._seg_dist(x, y, goal, (r0["x"], r0["y"]))[0] < 1.6 or L.track_near(x, y)[0] < L.TRACK_W + 0.7
                or L.route_dist(x, y, plazas=False) < L.CORRIDOR + 0.8):
            continue
        g = ground_ring(x, y, 0.6)
        if g and g[1] - g[0] < 0.36:
            spots.append((x, y, (g[0] + g[2]) / 2))
    pair = max(((p, q) for p in spots for q in spots), key=lambda pq: math.dist(pq[0][:2], pq[1][:2]), default=None)
    if not pair:
        unreal.log_warning("magma_build: no room for the braziers at the head of the line")
    for k, (x, y, z) in enumerate(pair or []):
        spawn("SM_Magma_Brazier", "TrackLamp_%d" % k, L.to_ue(x, y, z - 0.05), folder=F)


def _place_geysers():
    F = "Board/Geysers"
    rnd = random.Random(19)
    for k, (gx, gy) in enumerate(L.GEYSERS):
        s = rnd.uniform(0.85, 1.05)                    # L.GEYSER_MOUND assumes 1.05 at most
        g = ground_ring(gx, gy, 2.0 * s)
        sz = s * rnd.uniform(0.9, 1.3)
        # the steam column is 7 m tall at scale 1: shorter where it would stand between a space and its camera
        while sz > 0.45 and L.blocks_camera(gx, gy, g[0], 1.2 * s, 7.0 * sz + 1.0):
            sz -= 0.05
        spawn("SM_Magma_Geyser", "Geyser_%d" % k, L.to_ue(gx, gy, g[0] - 0.1), (0, rnd.uniform(0, 360), 0),
              (s, s, sz), folder=F)
    stones = []
    for k, (px, py, pr) in enumerate(L.POOLS):          # crust stones round the pools, spread evenly
        a0 = rnd.uniform(0, 2 * math.pi)
        j = 0
        for t in range(12):                              # up to 3 per pool, on the rim (not the pit), spread round
            if j >= 3:
                break
            a = a0 + (t + (0.5 if t >= 6 else 0.0)) * 2 * math.pi / 6 + rnd.uniform(-0.2, 0.2)
            x, y = px + (pr * 1.6 + 0.9) * math.cos(a), py + (pr * 1.6 + 0.9) * math.sin(a)
            if (L.route_dist(x, y) < L.CORRIDOR + 1.0
                    or any(math.hypot(x - gx, y - gy) < L.GEYSER_MOUND for gx, gy in L.GEYSERS)
                    or any(math.hypot(x - qx, y - qy) < 1.6 for qx, qy in stones)):
                continue
            g = ground_ring(x, y, 0.9)
            if g is None or g[1] - g[0] > 0.35:
                continue
            stones.append((x, y))
            spawn("SM_Magma_Pebbles", "PoolStones_%d_%d" % (k, j), L.to_ue(x, y, (g[0] + g[2]) / 2 - 0.02),
                  (0, rnd.uniform(0, 360), 0), folder=F, collide=False)
            j += 1


def _place_foundry():
    """The foundry works: a gantry whose crucible pours into the head of the lava fall, and on the ledge below a
    yard cut into the cliff with the smelter, stacks of ingots, gears and two braziers."""
    F = "Board/Foundry"
    # the crucible's stream falls 2.5 m out from its pivot along its local +X: point that at the fall's head
    gx, gy = L.GANTRY
    hx, hy = L.FALL[0][0], L.FALL[0][1]
    face = math.degrees(math.atan2(hy - gy, hx - gx))
    gz = L.PLAZAS[2][2]                                  # the pad is flat (the fall's channel stays between the feet)
    spawn("SM_Magma_Gantry", "Gantry", L.to_ue(gx, gy, gz - 0.1), (0, -face, 0), folder=F)
    spawn("SM_Magma_Crucible", "Crucible", L.to_ue(gx, gy, gz - 0.1 + 4.8), (0, -face, 0), folder=F, collide=False)
    cx, cy = L.FOUNDRY_C
    qx, qy = L.nearest_route_point(cx, cy)
    out = math.atan2(cy - qy, cx - qx)                  # from the route into the yard
    # the smelter at the back of the yard, its front to the route: the biggest one, nearest the back, that the board
    # cameras of the ledge's spaces don't see in front of their pieces (the yard is on their side of the route)
    def smelter_spot():
        for sc in (1.0, 0.85, 0.75, 0.65):
            for dist in (2.2, 3.0, 3.8, 4.4):
                for turn in (0.0, -0.5, 0.5, -0.9, 0.9, -1.3, 1.3):
                    x, y = cx + dist * math.cos(out + turn), cy + dist * math.sin(out + turn)
                    if (math.hypot(x - cx, y - cy) + 3.0 * sc <= L.FOUNDRY_R + 0.3
                            and not L.blocks_camera(x, y, L.T1, 2.6 * sc, 12.1 * sc + 0.5)):
                        return x, y, sc
        unreal.log_warning("magma_build: the smelter stands in a board camera's view")
        return cx + 2.2 * math.cos(out), cy + 2.2 * math.sin(out), 1.0
    sx, sy, ssc = smelter_spot()
    spawn("SM_Magma_Smelter", "Smelter", L.to_ue(sx, sy, terrain_z(sx, sy) - 0.05),
          (0, -math.degrees(math.atan2(sy - qy, sx - qx)) + 90, 0), (ssc, ssc, ssc), folder=F)
    # ingots and gears round the smelter, inside the yard and off the route's corridor (the yard is a plaza, so
    # the distance is to the route's centre line)
    done = [(sx, sy, 3.2 * ssc)]
    for k, side in enumerate((-1, 1)):                   # braziers at the yard's mouth, either side, on the yard
        for spread in (1.25, 1.1, 1.4, 0.95):
            a = out + math.pi + side * spread
            x, y = cx + (L.FOUNDRY_R - 0.9) * math.cos(a), cy + (L.FOUNDRY_R - 0.9) * math.sin(a)
            g = ground_ring(x, y, 0.6)
            if L.route_dist(x, y, plazas=False) >= L.CORRIDOR + 0.9 and g and g[1] - g[0] < 0.1:
                spawn("SM_Magma_Brazier", "FoundryFire_%d" % k, L.to_ue(x, y, g[0] - 0.05), folder=F)
                done.append((x, y, 0.7))
                break
    rnd = random.Random(23)
    n = 0
    for k in range(200):
        if n >= 5:
            break
        a = out + rnd.uniform(-math.pi, math.pi)
        rr = rnd.uniform(1.5, L.FOUNDRY_R - 0.5)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        name = "SM_Magma_Ingots" if n % 2 else ("SM_Magma_Gear_Large" if n % 4 == 0 else "SM_Magma_Gear_Small")
        r = 0.8 if "Ingots" in name else (2.0 if "Large" in name else 0.9)
        if (L.route_dist(x, y, plazas=False) < L.CORRIDOR + 0.5 + r
                or math.hypot(x - cx, y - cy) > L.FOUNDRY_R + 0.5 - r
                or any(math.hypot(x - px, y - py) < pr + r + 0.2 for px, py, pr in done)):
            continue
        g = ground_ring(x, y, r)
        if g is None or g[1] - g[0] > 0.3 or L.blocks_camera(x, y, g[0], r, 2.0 * r):
            continue
        done.append((x, y, r))
        z = g[0] + (0.0 if "Ingots" in name else (1.4 if "Large" in name else 0.85))
        yaw = rnd.uniform(0, 360) if "Ingots" in name else -math.degrees(out) + 90   # gears face the route
        spawn(name, "Foundry_%d" % n, L.to_ue(x, y, z), (0, yaw, 0), folder=F, collide=False)
        n += 1
    if n < 4:
        unreal.log_warning("magma_build: only %d pieces in the foundry yard" % n)


def _grotto_spaces():
    """The board spaces on the grotto's gorge, in order."""
    return [s for s in L.spaces() if s["route"] == "main"
            and min(L._seg_dist(s["x"], s["y"], a, b)[0] for a, b in zip(L.GROTTO, L.GROTTO[1:])) < 0.1]


def _place_grotto():
    """The crystal grotto: arches over the gorge between spaces, big blue crystals on the walls' crests, small ones
    at their foot leaning away from the path."""
    F = "Board/Grotto"
    g = L.GROTTO
    rnd = random.Random(29)
    arches = L.grotto_arches()
    for k, (x, y, yaw) in enumerate(arches):             # the arch spans across the route
        spawn("SM_Magma_RockArch", "GrottoArch_%d" % k, L.to_ue(x, y, g[0][2] - 0.6), (0, -(yaw + 90), 0),
              (1.0, 1.0, 1.15), folder=F, collide=False)
    n, nbig, done = 0, 0, []
    for i, (a, b) in enumerate(zip(g, g[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        for k in range(5):
            t = (k + 0.5) / 5
            for side in (-1, 1):
                big = (k + i + (side > 0)) % 2 == 0
                s = rnd.uniform(0.7, 1.0) if big else rnd.uniform(0.9, 1.4)
                r = (3.2 if big else 1.3) * s
                # big ones stand back on the wall's crest (the flattest spot across it), small ones at its foot,
                # clear of the corridor
                jit = rnd.uniform(-0.4, 0.6)
                offs = [L.CORRIDOR + o + jit for o in (6.6, 6.0, 7.2, 5.4, 7.8, 4.8)] if big else [L.CORRIDOR + 0.4 + r]
                best = None
                for off in offs:
                    x, y = a[0] + dx * t - uy * off * side, a[1] + dy * t + ux * off * side
                    gr = ground_ring(x, y, r * (0.5 if big else 0.6))
                    if gr is None or L.route_dist(x, y) < L.CORRIDOR + 0.3 + r * 0.8:
                        continue
                    if big and (L.grotto_wall(x, y) < 3.0 or gr[1] - gr[0] > 2.2):
                        continue                           # only on a crest, not where the gorge opens out
                    if big and L.blocks_camera(x, y, gr[0] - 0.5, r * 0.6, 8.0 * s):
                        continue                           # the grotto's turn cameras look down from high above
                    if best is None or gr[1] - gr[0] < best[2][1] - best[2][0]:
                        best = (x, y, gr)
                if best is None:
                    continue
                x, y, gr = best
                if any(math.hypot(x - px, y - py) < pr + r * 0.6 for px, py, pr in done):
                    continue
                if not big and any(math.hypot(x - ax_, y - ay_) < 5.5 for ax_, ay_, _ in arches):
                    continue                               # clear of the arches' legs
                done.append((x, y, r * 0.6))
                to_route = math.degrees(math.atan2(uy * side, -ux * side))    # +X toward the route: tops lean out
                spawn("SM_Magma_CrystalBig" if big else "SM_Magma_CrystalBlue", "GrottoCrystal_%02d" % n,
                      L.to_ue(x, y, gr[0] - (0.5 if big else 0.2)), (rnd.uniform(4, 12), -to_route, 0), (s, s, s),
                      folder=F, collide=False)
                n += 1
                nbig += big
    if nbig < 3:                 # (the crests under the grotto's high cameras stay bare, so 3 or 4 is normal)
        unreal.log_warning("magma_build: only %d big crystals on the grotto's crests" % nbig)
    lt = _actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*L.to_ue(g[1][0], g[1][1], g[1][2] + 4)))
    c = lt.point_light_component
    c.set_intensity(40)
    c.set_light_color(unreal.LinearColor(0.2, 0.55, 1.0, 1.0))
    c.set_attenuation_radius(2400)
    c.set_cast_shadows(False)
    lt.set_actor_label("GrottoGlow")
    lt.set_folder_path(F)


def _place_props():
    """Scattered props on the real terrain mesh (L.scatter with a traced ground)."""
    rnd = random.Random(L.SEED)
    spots = L.scatter(PROP_COUNTS, ground=ground_ring)
    n = 0
    short = []
    for kind, pts in spots.items():
        F = "Board/Props/" + kind
        if len(pts) < PROP_COUNTS[kind]:
            short.append("%s %d/%d" % (kind, len(pts), PROP_COUNTS[kind]))
        for i, (x, y, z, yaw, s, r) in enumerate(pts):
            m = rnd.choice(PROP_MESH[kind])
            zz = z - (0.02 if kind in ("Grass", "Pebbles") else 0.08)
            sc = (s, s, s)
            if kind == "Gear":
                rad = 2.0 if "Large" in m else 1.18
                zz = z + rad * s * 0.35
            spawn(m, "%s_%02d" % (kind, i), L.to_ue(x, y, zz), (0, -yaw, 0), sc, folder=F,
                  collide=kind not in SCENERY_ONLY, shadow=kind not in ("Grass", "Pebbles"))
            n += 1
    if short:
        unreal.log_warning("magma_build: fewer props than asked: " + ", ".join(short))
    return n


def _place_fx():
    """Orange lights over the lava. (No static smoke over the vents: solid puffs read as rocks in the air.)"""
    F = "Board/FX"
    for (x, y), power, radius in [(L.LAKE_C, 80, 4500), (L.RIVER[2][:2], 25, 1800), (L.FALL[1][:2], 25, 1800),
                                  (L.FALL[3][:2], 25, 1800), (L.GEYSER_C, 30, 2200), (L.CREEK[2][:2], 20, 1500)]:
        z = L.height(x, y) + 3.0
        lt = _actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*L.to_ue(x, y, z)))
        c = lt.point_light_component
        c.set_intensity(power)
        c.set_light_color(unreal.LinearColor(1.0, 0.35, 0.08, 1.0))
        c.set_attenuation_radius(radius)
        c.set_cast_shadows(False)
        lt.set_actor_label("LavaGlow")
        lt.set_folder_path(F)


def _place_clouds():
    """The template's clouds sit round a small arena: spread them into a wide ring high over the sea."""
    rnd = random.Random(11)
    clouds = [a for a in _actors.get_all_level_actors() if str(a.get_folder_path()).startswith("Environment/Clouds")]
    for i, a in enumerate(clouds):
        ang = 2 * math.pi * i / max(1, len(clouds)) + rnd.uniform(-0.1, 0.1)
        r = rnd.uniform(22000, 36000)
        a.set_actor_location(unreal.Vector(r * math.cos(ang), r * math.sin(ang), rnd.uniform(5000, 11000)), False, False)
        s = rnd.uniform(3.0, 5.5)
        a.set_actor_scale3d(unreal.Vector(s, s, s * 0.7))


def _place_cameras():
    cx, cy = L.ISLAND_C
    for name, loc, rot in [("Cam_Overview", L.to_ue(cx - 105, cy - 150, 105), (-26, -54, 0)),
                           ("Cam_Top", L.to_ue(cx, cy, 260), (-89, 0, 0))]:
        c = _actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*loc),
                                           unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
        c.set_actor_label(name)
        c.set_folder_path("Board/Cameras")


def _check_open():
    world = unreal.EditorLevelLibrary.get_editor_world().get_path_name()
    if not world.startswith(MAP + "."):
        raise RuntimeError("Open %s first (the editor has %s open)" % (MAP, world))


def _collision_report():
    """Collision as saved on every actor the build made, by what it should be: {'ok': n, 'wrong': [labels]}."""
    wrong, ok = [], 0
    for a in _actors.get_all_level_actors():
        if not str(a.get_folder_path()).startswith("Board") or not isinstance(a, unreal.StaticMeshActor):
            continue
        c = a.static_mesh_component
        if c.get_editor_property("use_default_collision"):
            wrong.append(a.get_actor_label())
        else:
            ok += 1
    return {"ok": ok, "wrong": wrong[:20]}


def build():
    """Everything in the open board map. Safe to run again. Needs a terrain mesh built from this layout."""
    _check_open()
    problems = L.check()
    if problems:
        raise RuntimeError("magma_layout.check() failed: " + "; ".join(problems))
    clear("Board")
    light_dusk()
    _place_island()
    _check_terrain()
    n = _place_spaces()
    _place_bridges_stairs()
    _place_landmarks()
    p = _place_props()
    _place_fx()
    _place_clouds()
    _place_cameras()
    _set_game_mode()
    for a in _actors.get_all_level_actors():             # the template's player start goes on the start pad
        if a.get_class().get_name() == "PlayerStart":
            x, y, z = L.to_ue(L.START_PAD[0], L.START_PAD[1], L.T0 + 1.2)
            a.set_actor_location(unreal.Vector(x, y, z), False, False)
    unreal.EditorLevelLibrary.save_current_level()
    return "spaces %d, props %d, collision %s" % (n, p, _collision_report())
