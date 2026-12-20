"""Builds the Lightning Rod arena (the Olympus sky temple look) in the open LightningRod map. Safe to run again: deletes what it made first.

In the editor's Python console, with /Game/BallMania/Minigames/LightningRod/LightningRod open:

    import importlib, lightning_rod_build; importlib.reload(lightning_rod_build); lightning_rod_build.build()

The layout matches the review render in Tools/blender/olympus_scene.py (angles mirrored: FBX flips Y).
See docs/minigames/lightning-rod.md (Arena and Art sections).
"""
import math
import random
import unreal

MAP = "/Game/BallMania/Minigames/LightningRod/LightningRod"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
LR = "/Game/BallMania/Minigames/LightningRod/"
CORE = "/Game/BallMania/Minigames/Core/"
FLOOR = 2000.0
WALL_R = 2540.0
WALL_SEGS = 24
RAMP_R = 2100.0        # low end of each 800 cm ramp (high end meets the 1300 cm terrace edge)
STEP_R = 1460.0        # 300 x 300 x 150 cm puff blocks tucked against the terrace at 45, 135, 225, 315 deg
SPAWN_R = 2300.0
RIM_R = 2635.0         # columns, arches and braziers stand on the parapet blocks, outside the wall
BASE_YAW = 5.0         # turns the floor so a tall parapet block sits on each ramp axis (and every 30 deg)
FOLDER = "Olympus"
OLD_FOLDERS = ("Storm", "Olympus")

_actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _mesh(name):
    return unreal.load_asset(KIT + name)


def _spawn_mesh(mesh, label, loc, yaw=0.0, scale=(1, 1, 1), folder="", collide=True, tags=()):
    a = _actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + ("/" + folder if folder else ""))
    if tags:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    c = a.static_mesh_component
    if collide:
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)
    else:
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a


def _clear():
    for a in _actors.get_all_level_actors():
        folder = str(a.get_folder_path())
        label = a.get_actor_label()
        if (
            folder.startswith(OLD_FOLDERS)
            or folder.startswith("Environment")
            or label.startswith("BlockingVolume")
            or label in ("ArenaFloor", "SM_MilkSheet", "FallZone", "BP_FallZone")
            or "FallZone" in a.get_class().get_name()
        ):
            _actors.destroy_actor(a)


def _flat(name, colour, folder=LR):
    if unreal.EditorAssetLibrary.does_asset_exist(folder + name):
        return unreal.load_asset(folder + name)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    m = tools.create_asset(name, folder.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    lib = unreal.MaterialEditingLibrary
    node = lib.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    node.set_editor_property("constant", unreal.LinearColor(*colour))
    lib.connect_material_property(node, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def _sky_material():
    """Unlit gradient by view height: warm haze at the horizon, blue above, storm indigo overhead."""
    name = "M_LR_OlympusSky"
    lib = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(LR + name):
        m = unreal.load_asset(LR + name)
        lib.delete_all_material_expressions(m)          # rebuilt every run, so colour changes here take effect
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, LR.rstrip("/"), unreal.Material,
                                                                    unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)

    def node(cls, x, y, **props):
        n = lib.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n

    def colour(c, y):
        return node(unreal.MaterialExpressionConstant3Vector, -700, y, constant=unreal.LinearColor(*c, 1.0))

    cam = node(unreal.MaterialExpressionCameraVectorWS, -1500, 0)
    mask = node(unreal.MaterialExpressionComponentMask, -1300, 0, r=False, g=False, b=True, a=False)
    lib.connect_material_expressions(cam, "", mask, "")
    up = node(unreal.MaterialExpressionMultiply, -1100, 0, const_b=-1.0)      # 0 at the horizon, 1 straight up
    lib.connect_material_expressions(mask, "", up, "A")

    def ramp(scale, bias, y):
        mul = node(unreal.MaterialExpressionMultiply, -900, y, const_b=scale)
        lib.connect_material_expressions(up, "", mul, "A")
        add = node(unreal.MaterialExpressionAdd, -750, y + 60, const_b=bias)
        lib.connect_material_expressions(mul, "", add, "A")
        sat = node(unreal.MaterialExpressionSaturate, -600, y + 60)
        lib.connect_material_expressions(add, "", sat, "")
        return sat

    low = node(unreal.MaterialExpressionLinearInterpolate, -400, 0)
    under = node(unreal.MaterialExpressionLinearInterpolate, -500, -300)                 # below the horizon: haze
    lib.connect_material_expressions(colour((0.78, 0.8, 0.97), -450), "", under, "A")
    lib.connect_material_expressions(colour((1.0, 0.78, 0.58), -350), "", under, "B")    # horizon glow
    lib.connect_material_expressions(ramp(6.0, 1.0, -500), "", under, "Alpha")
    lib.connect_material_expressions(under, "", low, "A")
    lib.connect_material_expressions(colour((0.22, 0.4, 0.95), -100), "", low, "B")      # blue sky
    lib.connect_material_expressions(ramp(3.5, 0.0, 100), "", low, "Alpha")
    high = node(unreal.MaterialExpressionLinearInterpolate, -200, 0)
    lib.connect_material_expressions(low, "", high, "A")
    lib.connect_material_expressions(colour((0.07, 0.05, 0.2), 300), "", high, "B")      # storm overhead
    lib.connect_material_expressions(ramp(1.8, -0.55, 400), "", high, "Alpha")
    lib.connect_material_property(high, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def _sky_and_light():
    sky_mat = _sky_material()
    for a in _actors.get_all_level_actors():
        label = a.get_actor_label()
        if label == "DirectionalLight":
            # golden afternoon sun (the thunderhead casts no shadow, so it can stand high)
            a.set_actor_rotation(unreal.Rotator(0, -36, 125), False)
            c = a.get_component_by_class(unreal.DirectionalLightComponent)
            c.set_intensity(3.4)
            c.set_light_color(unreal.LinearColor(1.0, 0.86, 0.66, 1.0))
        elif label == "FillLight":
            c = a.get_component_by_class(unreal.LightComponent)
            c.set_intensity(1.0)
            c.set_light_color(unreal.LinearColor(0.7, 0.72, 1.0, 1.0))
        elif label == "SkyLight":
            c = a.get_component_by_class(unreal.SkyLightComponent)
            c.set_intensity(1.8)
            c.set_light_color(unreal.LinearColor(0.72, 0.78, 1.0, 1.0))
        elif label == "ExponentialHeightFog":
            c = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            a.set_actor_location(unreal.Vector(0, 0, FLOOR - 1500.0), False, False)
            c.set_fog_density(0.006)
            c.set_fog_height_falloff(0.08)
            c.set_start_distance(4000.0)
            c.set_fog_max_opacity(0.6)
            c.set_fog_inscattering_color(unreal.LinearColor(0.8, 0.78, 0.95, 1.0))
        elif label == "SkySphere":
            a.static_mesh_component.set_material(0, sky_mat)
        elif label == "PlayerStart":
            a.set_actor_location(unreal.Vector(SPAWN_R, 0, FLOOR + 92), False, False)
        elif label == "SpectateCamera":
            a.set_actor_location(unreal.Vector(-3800, 0, FLOOR + 2200), False, False)
            a.set_actor_rotation(unreal.Rotator(0, -28, 0), False)


def _polar(r, deg, z=0.0):
    return (math.cos(math.radians(deg)) * r, math.sin(math.radians(deg)) * r, FLOOR + z)


def _scenery(mesh, label, loc, yaw=0.0, scale=1.0, folder="Scenery"):
    a = _spawn_mesh(mesh, label, loc, yaw=yaw, scale=(scale, scale, scale), folder=folder, collide=False)
    a.static_mesh_component.set_editor_property("cast_shadow", False)
    return a


def build():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE before running lightning_rod_build.build()")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith(MAP):
        raise RuntimeError("Open %s first" % MAP)

    _clear()
    block = (unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_BLOCK)

    # Floor (with its parapet and rock underside), Greek key band, terrace
    base = _spawn_mesh(_mesh("SM_Olympus_Base"), "Base", (0, 0, FLOOR), yaw=BASE_YAW, folder="Arena")
    base.static_mesh_component.set_collision_response_to_channel(*block)
    _spawn_mesh(_mesh("SM_Olympus_Meander"), "Meander", (0, 0, FLOOR), folder="Arena", collide=False) \
        .static_mesh_component.set_editor_property("cast_shadow", False)
    terrace = _spawn_mesh(_mesh("SM_Olympus_Terrace"), "Terrace", (0, 0, FLOOR), folder="Arena")
    terrace.static_mesh_component.set_collision_response_to_channel(*block)

    # Four ramps at 0, 90, 180, 270 deg (low end at RAMP_R, rising along local +Y toward the centre) and four jump
    # plinths between them. Each ramp has an arch behind it on the parapet, outside the wall: arches over the ramp
    # feet stood between the spawns and the ramps, and the scripted players got stuck on the pillars.
    for i in range(4):
        deg = i * 90.0
        _spawn_mesh(_mesh("SM_Olympus_Ramp"), "Ramp_%d" % i, _polar(RAMP_R, deg), yaw=deg + 90.0, folder="Arena")
        _spawn_mesh(_mesh("SM_Olympus_Arch"), "Arch_%d" % i, _polar(RIM_R, deg, 50.0), yaw=deg + 90.0,
                    folder="Rim")
        _spawn_mesh(_mesh("SM_Olympus_Step"), "Step_%d" % i, _polar(STEP_R, deg + 45.0), yaw=deg + 45.0,
                    folder="Arena")

    # Small dome (<9 players) and large dome (9-12 players) behind BP_ArenaExtension
    _spawn_mesh(_mesh("SM_Olympus_Dome"), "Dome_Small", (0, 0, FLOOR + 300.0), folder="Arena", tags=["NoExtension"])
    _spawn_mesh(_mesh("SM_Olympus_DomeLarge"), "Dome_Large", (0, 0, FLOOR + 300.0), folder="Arena",
                tags=["Extension"])
    ext = _actors.spawn_actor_from_class(unreal.load_asset(CORE + "BP_ArenaExtension").generated_class(),
                                         unreal.Vector(0, 0, FLOOR + 600.0))
    ext.set_actor_label("ArenaExtension")
    ext.set_folder_path(FOLDER)
    ext.set_editor_property("MinPlayers", 9)

    # Parapet (tall blocks at 0, 30, 60 ... deg, short ones between): a column on each tall block that is not under
    # an arch, two of them broken; a brazier under each arch and on the short blocks either side of each diagonal.
    # All outside the wall, so no ball reaches them.
    n = 0
    for k in range(12):
        deg = 30.0 * k
        if k % 3 == 0:
            continue
        n += 1
        _spawn_mesh(_mesh("SM_Olympus_ColumnBroken" if n in (3, 6) else "SM_Olympus_Column"), "Column_%02d" % k,
                    _polar(RIM_R, deg, 109.0), yaw=deg, folder="Rim")
    spots = [(90.0 * k, 109.0, True) for k in range(4)]
    spots += [(90.0 * k + 45.0 + d, 48.0, d < 0) for k in range(4) for d in (-5.0, 5.0)]
    for k, (deg, z, lit) in enumerate(spots):
        _spawn_mesh(_mesh("SM_Olympus_Brazier"), "Brazier_%02d" % k, _polar(RIM_R - 5.0, deg, z), yaw=deg,
                    folder="Rim")
        if not lit:
            continue
        light = _actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*_polar(RIM_R - 5.0, deg, z + 280.0)))
        light.set_actor_label("BrazierLight_%02d" % k)
        light.set_folder_path(FOLDER + "/Rim")
        c = light.point_light_component
        c.set_mobility(unreal.ComponentMobility.STATIONARY)
        c.set_intensity(350.0)
        c.set_attenuation_radius(700.0)
        c.set_light_color(unreal.LinearColor(1.0, 0.5, 0.15, 1.0))
        c.set_cast_shadows(False)

    # Thunderhead ring overhead (open eye over the dome for the intro sweep)
    _scenery(_mesh("SM_Storm_Thunderhead"), "Thunderhead", (0, 0, FLOOR + 3500.0))

    # Clouds: a collar hugging the island below its rim, a cloud sea further down, and towers on the horizon
    rnd = random.Random(7)
    banks = [_mesh("SM_Olympus_CloudBankA"), _mesh("SM_Olympus_CloudBankB")]
    for i in range(16):
        deg = i * 22.5 + rnd.uniform(-6, 6)
        _scenery(banks[i % 2], "CloudCollar_%02d" % i, _polar(rnd.uniform(3100, 3600), deg, rnd.uniform(-900, -600)),
                 yaw=deg + 90 + rnd.uniform(-25, 25), scale=rnd.uniform(0.9, 1.25), folder="Clouds")
    for i in range(14):                                  # fills the gap under the collar seen from above
        deg = i * 360.0 / 14 + rnd.uniform(-8, 8)
        _scenery(banks[1], "CloudUnder_%02d" % i, _polar(rnd.uniform(3600, 5200), deg, rnd.uniform(-1700, -1200)),
                 yaw=rnd.uniform(0, 360), scale=rnd.uniform(1.6, 2.3), folder="Clouds")
    for i in range(26):
        deg = i * 360.0 / 26 + rnd.uniform(-8, 8)
        _scenery(banks[1], "CloudSea_%02d" % i, _polar(rnd.uniform(5000, 9500), deg, rnd.uniform(-2400, -1500)),
                 yaw=rnd.uniform(0, 360), scale=rnd.uniform(1.8, 2.8), folder="Clouds")
    for i in range(9):
        deg = i * 40.0 + rnd.uniform(-10, 10)
        _scenery(_mesh("SM_Olympus_CloudTower"), "CloudTower_%d" % i,
                 _polar(rnd.uniform(15000, 19000), deg, rnd.uniform(-4500, -3000)), yaw=rnd.uniform(0, 360),
                 scale=rnd.uniform(0.9, 1.4), folder="Clouds")

    # Floating islets with temples and cypresses
    for n, (deg, r, z, temple) in enumerate(((325, 6200, 400, True), (200, 7000, 900, True), (105, 5800, -200, False),
                                             (60, 8000, 1200, True))):
        c = _polar(r, deg, z)
        _scenery(_mesh("SM_Olympus_Islet"), "Islet_%d" % n, c, yaw=deg, folder="Islets")
        if temple:
            _scenery(_mesh("SM_Olympus_Temple"), "Temple_%d" % n, (c[0], c[1], c[2] + 30.0), yaw=deg - 90.0,
                     folder="Islets")
        for k in range(3):
            ang = k * 2.1 + math.radians(deg)
            _scenery(_mesh("SM_Olympus_Cypress"), "Cypress_%d_%d" % (n, k),
                     (c[0] + 550.0 * math.cos(ang), c[1] + 550.0 * math.sin(ang), c[2] + 10.0), folder="Islets")

    # 24 invisible Pawn-only wall boxes around WALL_R, 800 cm high
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    seg_w = 2.0 * WALL_R * math.tan(math.pi / WALL_SEGS) + 60.0
    for i in range(WALL_SEGS):
        deg = i * (360.0 / WALL_SEGS)
        ang = math.radians(deg)
        w = _spawn_mesh(cube, "Wall_%02d" % i,
                        (math.cos(ang) * WALL_R, math.sin(ang) * WALL_R, FLOOR + 400.0),
                        yaw=deg, scale=(0.6, seg_w / 100.0, 8.0), folder="Walls", collide=True)
        w.set_actor_hidden_in_game(True)
        c = w.static_mesh_component
        c.set_editor_property("cast_shadow", False)
        c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_BLOCK)

    # 12 spawn markers at radius 2300, angles 15, 45, 75 ... (clear of the ramps and arch pillars), facing inward
    spawn_cls = unreal.load_asset(CORE + "BP_MinigameSpawn").generated_class()
    for i in range(12):
        deg = 15.0 + i * 30.0
        ang = math.radians(deg)
        a = _actors.spawn_actor_from_class(
            spawn_cls,
            unreal.Vector(math.cos(ang) * SPAWN_R, math.sin(ang) * SPAWN_R, FLOOR + 92.0),
            unreal.Rotator(0, 0, deg + 180.0),
        )
        a.set_actor_label("Spawn_%02d" % i)
        a.set_folder_path(FOLDER + "/Spawns")

    _sky_and_light()
    unreal.EditorLevelLibrary.save_current_level()
    return "built LightningRod (Olympus)"
