"""Builds the Clockwork Square map (Lightning Rod, 22 December 2026). Safe to run again: deletes what it made first.

In the editor, outside PIE:

    import importlib, lightning_square_build as b; importlib.reload(b); b.build()

It makes the map from LightningRod's lighting set-up the first time, opens it, and places everything from the layout in
Tools/blender/assets/clockwork_square.py. See docs/minigames/lightning-rod.md, "Clockwork Square".
"""
import importlib
import math
import random
import unreal
import lightning_rod_build as B
importlib.reload(B)
import clockwork_square as C
importlib.reload(C)

SRC, MAP = B.MAP, "/Game/BallMania/Minigames/LightningRod/LightningSquare"
GM = B.LR + "BP_MG_LightningSquare_GM"
PROPS = "/Game/BallMania/Art/Stylised/Props/"
FLOOR = B.FLOOR
HOLD_LOW, RISE, HOLD_HIGH, SINK = 6.0, 4.0, 6.0, 4.0     # 20 s round trip; the towers run a quarter apart
SPAWN_R, SPAWNS = 520.0, 12


def _house(name, pack, label, r, deg, scale=1.0, z=480.0):
    a = B._scenery(unreal.load_asset(PROPS + pack + "/" + name), label, B._polar(r, deg, z), yaw=deg + 180.0, scale=scale, folder="Town")
    lit = unreal.load_asset(B.KIT + "MI_Kit_PropWindowLit")
    c = a.static_mesh_component
    for slot in ("Window", "Glass"):
        i = c.get_material_index(slot)
        if i >= 0:
            c.set_material(i, lit)
    return a


def _light():
    sky = B._sky_material("M_LR_SquareSky", haze=(0.16, 0.17, 0.33), glow=(0.6, 0.24, 0.24), mid=(0.11, 0.11, 0.3), top=(0.035, 0.03, 0.1))
    for a in B._actors.get_all_level_actors():
        label = a.get_actor_label()
        if label == "DirectionalLight":                  # a low, cool key: storm dusk, towers throw long shadows
            a.set_actor_rotation(unreal.Rotator(0, -44, 65), False)
            c = a.get_component_by_class(unreal.DirectionalLightComponent)
            c.set_intensity(1.7)
            c.set_light_color(unreal.LinearColor(0.82, 0.84, 1.0, 1.0))
        elif label == "FillLight":
            c = a.get_component_by_class(unreal.LightComponent)
            c.set_intensity(0.55)
            c.set_light_color(unreal.LinearColor(1.0, 0.68, 0.55, 1.0))
        elif label == "SkyLight":
            c = a.get_component_by_class(unreal.SkyLightComponent)
            c.set_intensity(2.6)
            c.set_light_color(unreal.LinearColor(0.7, 0.72, 1.0, 1.0))
        elif label == "ExponentialHeightFog":
            c = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            a.set_actor_location(unreal.Vector(0, 0, FLOOR - 1500.0), False, False)
            c.set_fog_density(0.012)
            c.set_start_distance(4500.0)
            c.set_fog_inscattering_color(unreal.LinearColor(0.2, 0.18, 0.36, 1.0))
        elif label == "SkySphere":
            a.static_mesh_component.set_material(0, sky)
        elif label == "PlayerStart":
            a.set_actor_location(unreal.Vector(0, 0, FLOOR + 92), False, False)
        elif label == "SpectateCamera":
            a.set_actor_location(unreal.Vector(-1900, 0, FLOOR + 1900), False, False)
            a.set_actor_rotation(unreal.Rotator(0, -42, 0), False)


def spawn_points():
    """12 places on the first terrace, off the streets, dealt so the first players start far apart."""
    free = [d * 0.5 for d in range(720)
            if all(abs((d * 0.5 - (c0 + n / 2.0) * 3.0 + 180) % 360 - 180) > n * 1.5 + 5 for s, c0, n in C.STREETS if s == 1)]
    pts = [free[int((i + 0.5) * len(free) / SPAWNS)] for i in range(SPAWNS)]
    return [pts[i] for i in (0, 6, 3, 9, 1, 7, 4, 10, 2, 8, 5, 11)]


def build():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE first")
    lib, levels = unreal.EditorAssetLibrary, unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not lib.does_asset_exist(MAP):
        lib.duplicate_asset(SRC, MAP)
        lib.save_asset(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith(MAP + "."):
        levels.load_level(MAP)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith(MAP + "."):
        raise RuntimeError("Could not open " + MAP)
    B.FOLDER, B.OLD_FOLDERS = "Square", ("Storm", "Olympus", "Square")
    B._clear()
    world.get_world_settings().set_editor_property("default_game_mode", unreal.load_asset(GM).generated_class())

    arena = B._spawn_mesh(B._mesh("SM_Square_Arena"), "Arena", (0, 0, FLOOR), folder="Arena")
    arena.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_BLOCK)

    lay = C.layout()
    bands = [150.0, 300.0, 450.0, 570.0]
    tints = [unreal.LinearColor(*c, 1.0) for c in ((0.7, 0.64, 0.56), (0.1, 0.42, 0.62), (0.42, 0.24, 0.68), (0.72, 0.13, 0.12), (1.0, 0.62, 0.08))]
    cls = unreal.load_asset(B.CORE + "BP_MovingPlatform").generated_class()
    period = HOLD_LOW + RISE + HOLD_HIGH + SINK
    for k, (x, y, high) in enumerate(lay["towers"]):
        t = B._actors.spawn_actor_from_class(cls, unreal.Vector(x, y, FLOOR), unreal.Rotator(0, 0, C.TOWER_DEGS[k] + 180.0))
        t.set_actor_label("Tower_%d" % k)
        t.set_folder_path("Square/Arena")
        for name, value in (("LowZ", lay["tower_low"]), ("HighZ", high), ("HoldLow", HOLD_LOW), ("Rise", RISE), ("HoldHigh", HOLD_HIGH),
                            ("Sink", SINK), ("Phase", period * (4 - k) / 4.0), ("WarnSeconds", 1.5), ("Ease", 1.5), ("TintSlot", 0),
                            ("TintHeights", bands), ("TintColours", tints),
                            ("WarnSound", unreal.load_asset("/Game/BallMania/Audio/S_Olympus_LiftWarn"))):
            t.set_editor_property(name, value)
        body = next(c for c in t.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Platform")
        mesh = B._mesh("SM_Square_Tower")
        body.set_static_mesh(mesh)
        for i, sm in enumerate(mesh.static_materials):
            body.set_material(i, sm.material_interface)
        body.set_relative_location(unreal.Vector(0, 0, lay["tower_low"]), False, False)

    # the town round the wall: scenery with no collision, faces turned to the square, windows lit
    near = [("SM_Town_Terrace_A", "props_town"), ("SM_Town_Shop_Bakery", "props_town"), ("SM_Cottage_House_B", "props_cottage"), ("SM_Town_Terrace_B", "props_town"),
            ("SM_Town_Tavern", "props_town"), ("SM_Cottage_House_A", "props_cottage"), ("SM_Town_Shop_General", "props_town"), ("SM_Town_Terrace_A", "props_town"),
            ("SM_Cottage_House_C", "props_cottage"), ("SM_Town_MarketHall", "props_town"), ("SM_Town_Terrace_B", "props_town"), ("SM_Cottage_House_B", "props_cottage"),
            ("SM_Town_Shop_Bakery", "props_town"), ("SM_Town_Terrace_A", "props_town"), ("SM_Cottage_House_A", "props_cottage"), ("SM_Town_Tavern", "props_town")]
    rnd = random.Random(11)
    for i, (n, p) in enumerate(near):
        _house(n, p, "House_%02d" % i, 2120 + rnd.uniform(-60, 90), i * 22.5 + rnd.uniform(-3, 3))
    _house("SM_Town_ClockTower", "props_town", "GreatClock", 2650, 152, 1.5, 440)
    _house("SM_Town_Chapel", "props_town", "Chapel", 2750, 326, 1.15, 400)
    for i in range(12):                                   # a second row down the hill, roofs only just showing
        n, p = [h for h in near if h[0] != "SM_Cottage_House_C"][(i * 4 + 3) % 15]
        _house(n, p, "Far_%02d" % i, 2950 + rnd.uniform(-80, 120), i * 30 + 11 + rnd.uniform(-5, 5), 1.0, 240)
    for i in range(12):
        deg = i * 30.0 + 11.0
        B._scenery(unreal.load_asset(PROPS + "props_street/SM_Street_LampPost"), "Lamp_%02d" % i, B._polar(1530, deg, 480.0), yaw=deg, folder="Town")
        if i % 2 == 0:
            light = B._actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*B._polar(1500, deg, 830.0)))
            light.set_actor_label("LampLight_%02d" % i)
            light.set_folder_path("Square/Town")
            c = light.point_light_component
            c.set_mobility(unreal.ComponentMobility.STATIONARY)
            c.set_intensity(90.0)
            c.set_attenuation_radius(900.0)
            c.set_light_color(unreal.LinearColor(1.0, 0.6, 0.25, 1.0))
            c.set_cast_shadows(False)
    B._scenery(B._mesh("SM_Storm_Thunderhead"), "Thunderhead", (0, 0, FLOOR + 3300.0), scale=0.9)

    wall_r, segs = C.WALL_R * 100.0, 24                   # invisible, balls only, 8 m above the top terrace
    seg_w = 2.0 * wall_r * math.tan(math.pi / segs) + 60.0
    for i in range(segs):
        deg = i * 360.0 / segs
        w = B._spawn_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"), "Wall_%02d" % i, B._polar(wall_r + 30.0, deg, 880.0), yaw=deg, scale=(0.6, seg_w / 100.0, 10.0), folder="Walls")
        w.set_actor_hidden_in_game(True)
        c = w.static_mesh_component
        c.set_editor_property("cast_shadow", False)
        c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_BLOCK)

    cls = unreal.load_asset(B.CORE + "BP_MinigameSpawn").generated_class()
    for i, deg in enumerate(spawn_points()):              # facing outwards, up the hill
        x, y, _ = B._polar(SPAWN_R, deg)
        a = B._actors.spawn_actor_from_class(cls, unreal.Vector(x, y, FLOOR + C.height_ue(x, y) + 92.0), unreal.Rotator(0, 0, deg))
        a.set_actor_label("Spawn_%02d" % i)
        a.set_folder_path("Square/Spawns")
    _light()
    levels.save_current_level()
    return "built LightningSquare: %d towers, %d spawns at %s" % (len(lay["towers"]), SPAWNS, [round(d) for d in spawn_points()])
