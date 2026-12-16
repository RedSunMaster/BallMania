"""Builds the Zombie Tag graveyard in the open ZombieTag map. Safe to run again: it deletes what it made first.

In the editor's Python console, with /Game/BallMania/Minigames/ZombieTag/ZombieTag open:

    import importlib, zombietag_build; importlib.reload(zombietag_build); zombietag_build.build()

The plot has two fence rings. The small one (SMALL) is the arena for 1 to 6 players; BP_ArenaExtension hides it
for 7 or more, which leaves the large ring (LARGE). Gravestones inside the fences are not placed here: the game
mode spawns them in new spots every round (BP_MG_ZombieTag_GM.BuildGraves).
"""
import math
import random

import unreal

MAP = '/Game/BallMania/Minigames/ZombieTag/ZombieTag'
KIT = '/Game/BallMania/Art/Stylised/Kit/'
ZT = '/Game/BallMania/Minigames/ZombieTag/'
CORE = '/Game/BallMania/Minigames/Core/'
FLOOR = 2000.0
SMALL = 1200.0   # half the side of the small plot; 6 fence pieces a side
LARGE = 2000.0   # half the side of the large plot; 10 fence pieces a side
FOLDER = 'Graveyard'

_actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _mesh(name):
    return unreal.load_asset(KIT + name)


def _spawn_mesh(mesh, label, loc, yaw=0.0, scale=(1, 1, 1), folder='', collide=True, tags=()):
    a = _actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + ('/' + folder if folder else ''))
    # tags first: setting an actor property reruns construction, which resets collision changed on the component
    if tags:
        a.set_editor_property('tags', [unreal.Name(t) for t in tags])
    c = a.static_mesh_component
    if collide:
        # scenery never pulls the camera in: the boom ignores it
        c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)
    else:
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a


def _clear():
    for a in _actors.get_all_level_actors():
        folder = str(a.get_folder_path())
        label = a.get_actor_label()
        if folder.startswith(FOLDER) or folder.startswith('Environment') or label.startswith('BlockingVolume') \
                or label in ('ArenaFloor', 'SM_MilkSheet'):
            _actors.destroy_actor(a)


def _ring(half, name, tags):
    """A square fence: visible pieces with no collision, and one tall invisible wall a side that does the blocking."""
    n = int(round(half * 2 / 400.0))
    fence, pillar = _mesh('SM_Grave_Fence'), _mesh('SM_Grave_Pillar')
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    for side in range(4):
        # sides 0 and 1 run along Y at x = -half and +half; 2 and 3 run along X at y = -half and +half
        along_y = side < 2
        sign = -1.0 if side % 2 == 0 else 1.0
        for i in range(n):
            t = -half + 200.0 + i * 400.0
            loc = (sign * half, t, FLOOR) if along_y else (t, sign * half, FLOOR)
            _spawn_mesh(fence, '%s_Fence_%d_%d' % (name, side, i), loc, 0.0 if along_y else 90.0,
                        folder=name, collide=False, tags=tags)
        for i in range(0, n + 1, 2):
            t = -half + i * 400.0
            if side >= 2 and i in (0, n):
                continue  # corners are made once, by the sides along Y
            loc = (sign * half, t, FLOOR) if along_y else (t, sign * half, FLOOR)
            _spawn_mesh(pillar, '%s_Pillar_%d_%d' % (name, side, i), loc, 0.0, folder=name, collide=False, tags=tags)
        wall_tags = ['NoExtensionWall'] if 'NoExtension' in tags else []
        loc = (sign * half, 0.0, FLOOR + 400.0) if along_y else (0.0, sign * half, FLOOR + 400.0)
        scale = (0.5, half * 2 / 100.0 + 0.5, 8.0) if along_y else (half * 2 / 100.0 + 0.5, 0.5, 8.0)
        w = _spawn_mesh(cube, '%s_Wall_%d' % (name, side), loc, 0.0, scale, folder=name + '/Walls', tags=wall_tags)
        w.set_actor_hidden_in_game(True)
        w.static_mesh_component.set_editor_property('cast_shadow', False)
        # again after the actor properties above, which reset it
        w.static_mesh_component.set_collision_response_to_channel(
            unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)


def _light(label, loc, colour, intensity, radius, folder='Lights'):
    a = _actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc))
    c = a.point_light_component
    c.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
    c.set_intensity(intensity)
    c.set_light_color(unreal.LinearColor(*colour))
    c.set_attenuation_radius(radius)
    c.set_cast_shadows(False)
    c.set_mobility(unreal.ComponentMobility.STATIONARY)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + '/' + folder)
    return a


def _lantern(label, x, y, tags=('GraveClear',)):
    # GraveClear: the game mode keeps its random gravestones off anything with this tag
    # the lamp hangs toward local -Y: turn the post so it hangs over the side nearer the middle
    yaw = math.degrees(math.atan2(-x, y)) if (x or y) else 0.0
    _spawn_mesh(_mesh('SM_Grave_Lantern'), label, (x, y, FLOOR), yaw, folder='Lanterns', tags=tags)
    d = math.hypot(x, y) or 1.0
    lx, ly = x - x / d * 60.0, y - y / d * 60.0
    _light(label + '_Light', (lx, ly, FLOOR + 215.0), (1.0, 0.55, 0.2, 1.0), 9000.0, 1100.0)


def _night():
    for a in _actors.get_all_level_actors():
        label = a.get_actor_label()
        if label == 'DirectionalLight':
            a.set_actor_rotation(unreal.Rotator(0, -38, 150), False)
            c = a.get_component_by_class(unreal.DirectionalLightComponent)
            c.set_intensity(1.1)
            c.set_light_color(unreal.LinearColor(0.5, 0.62, 1.0, 1.0))
        elif label == 'FillLight':
            c = a.get_component_by_class(unreal.LightComponent)
            c.set_intensity(0.2)
            c.set_light_color(unreal.LinearColor(0.4, 0.55, 1.0, 1.0))
        elif label == 'SkyLight':
            c = a.get_component_by_class(unreal.SkyLightComponent)
            c.set_intensity(0.45)
            c.set_light_color(unreal.LinearColor(0.45, 0.6, 1.0, 1.0))
        elif label == 'ExponentialHeightFog':
            c = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            a.set_actor_location(unreal.Vector(0, 0, FLOOR), False, False)
            c.set_fog_density(0.035)
            c.set_fog_height_falloff(0.25)
            c.set_start_distance(700.0)
            c.set_fog_max_opacity(0.92)
            c.set_fog_inscattering_color(unreal.LinearColor(0.02, 0.045, 0.07, 1.0))
        elif label == 'SkySphere':
            sky = unreal.load_asset(ZT + 'M_ZT_NightSky')
            if sky:
                a.static_mesh_component.set_material(0, sky)
        elif label == 'PlayerStart':
            a.set_actor_location(unreal.Vector(-900, 0, FLOOR + 92), False, False)
        elif label == 'SpectateCamera':
            a.set_actor_location(unreal.Vector(-2900, 0, FLOOR + 1500), False, False)
            a.set_actor_rotation(unreal.Rotator(0, -27, 0), False)


def _flat(name, colour, folder=ZT):
    """An unlit one-colour material, for the night sky and the moon."""
    if unreal.EditorAssetLibrary.does_asset_exist(folder + name):
        return unreal.load_asset(folder + name)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    m = tools.create_asset(name, folder.rstrip('/'), unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    lib = unreal.MaterialEditingLibrary
    node = lib.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    node.set_editor_property('constant', unreal.LinearColor(*colour))
    lib.connect_material_property(node, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def build(seed=13):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith(MAP):
        raise RuntimeError('Open %s first' % MAP)
    rng = random.Random(seed)
    _clear()
    _flat('M_ZT_NightSky', (0.006, 0.012, 0.03, 1.0))
    moon_mat = _flat('M_ZT_Moon', (2.4, 2.6, 2.2, 1.0))

    ground = _spawn_mesh(_mesh('SM_Grave_Ground'), 'Ground', (0, 0, FLOOR), folder='', collide=True)
    ground.static_mesh_component.set_collision_response_to_channel(
        unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_BLOCK)

    _ring(SMALL, 'SmallFence', ['NoExtension'])
    _ring(LARGE, 'LargeFence', [])
    # the way in: a gate outside the fence on the -X side, at the end of the path
    _spawn_mesh(_mesh('SM_Grave_Gate'), 'Gate', (-LARGE - 60.0, 0, FLOOR), 0.0, folder='LargeFence', collide=False)

    # the middle: a tomb, and the mounds the dead rise from
    _spawn_mesh(_mesh('SM_Grave_Stone_Tomb'), 'CentreTomb', (0, 0, FLOOR), 90.0, folder='Centre')
    for i in range(3):
        ang = math.radians(90 + i * 120)
        _spawn_mesh(_mesh('SM_Grave_Mound'), 'ZombieGrave_%d' % i, (math.cos(ang) * 330, math.sin(ang) * 330, FLOOR),
                    math.degrees(ang) + 90.0, folder='Centre', collide=False, tags=['ZombieGrave'])
    _light('CentreGlow', (0, 0, FLOOR + 140.0), (0.3, 1.0, 0.25, 1.0), 2500.0, 700.0)

    # start markers: a ring inside the small plot, used for both sizes
    spawn_cls = unreal.load_asset(CORE + 'BP_MinigameSpawn').generated_class()
    for i in range(12):
        ang = math.radians(i * 30)
        a = _actors.spawn_actor_from_class(spawn_cls, unreal.Vector(math.cos(ang) * 930, math.sin(ang) * 930, FLOOR + 92),
                                           unreal.Rotator(0, 0, math.degrees(ang) + 180))
        a.set_actor_label('Spawn_%02d' % i)
        a.set_folder_path(FOLDER + '/Spawns')

    # lanterns inside the play area are part of the cover
    for i, (sx, sy) in enumerate([(-1, -1), (-1, 1), (1, -1), (1, 1)]):
        _lantern('Lantern_Small_%d' % i, sx * 560.0, sy * 560.0)
    for i, (sx, sy) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]):
        r = 1650.0 if 0 in (sx, sy) else 1700.0
        _lantern('Lantern_Large_%d' % i, sx * r, sy * r)

    # between the two fences: gravestones that are only there for the small game; the large game spawns its own
    stones = ['SM_Grave_Stone_Round', 'SM_Grave_Stone_Cross', 'SM_Grave_Stone_Slab', 'SM_Grave_Stone_Obelisk']
    placed = []
    tries = 0
    while len(placed) < 16 and tries < 600:
        tries += 1
        x, y = rng.uniform(-LARGE + 150, LARGE - 150), rng.uniform(-LARGE + 150, LARGE - 150)
        if max(abs(x), abs(y)) < SMALL + 180 or any(math.hypot(x - px, y - py) < 420 for px, py in placed):
            continue
        if any(math.hypot(x - lx * 1680, y - ly * 1680) < 320 for lx in (-1, 0, 1) for ly in (-1, 0, 1)):
            continue
        placed.append((x, y))
        _spawn_mesh(_mesh(rng.choice(stones)), 'BandStone_%02d' % len(placed), (x, y, FLOOR),
                    rng.choice([0, 90, 180, 270]) + rng.uniform(-14, 14), folder='BandStones', tags=['NoExtension'])

    # outside the fence: more graves, dead trees and a moon. No collision, nobody gets out there
    placed = []
    tries = 0
    while len(placed) < 34 and tries < 900:
        tries += 1
        x, y = rng.uniform(-3900, 3900), rng.uniform(-3900, 3900)
        if max(abs(x), abs(y)) < LARGE + 200 or math.hypot(x, y) > 4100:
            continue
        if x < -LARGE and abs(y) < 320:
            continue  # keep the path to the gate clear
        if any(math.hypot(x - px, y - py) < 380 for px, py in placed):
            continue
        placed.append((x, y))
        if len(placed) % 3 == 0:
            s = rng.uniform(1.0, 1.7)
            _spawn_mesh(_mesh('SM_Grave_Tree'), 'Tree_%02d' % len(placed), (x, y, FLOOR - 10), rng.uniform(0, 360),
                        (s, s, s), folder='Outside', collide=False)
        else:
            _spawn_mesh(_mesh(rng.choice(stones + ['SM_Grave_Stone_Tomb'])), 'OutStone_%02d' % len(placed), (x, y, FLOOR),
                        rng.choice([0, 90, 180, 270]) + rng.uniform(-18, 18), folder='Outside', collide=False)
    moon = _spawn_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'), 'Moon', (16000, 9000, FLOOR + 9500), 0.0,
                       (14, 14, 14), folder='Outside', collide=False)
    moon.static_mesh_component.set_material(0, moon_mat)
    moon.static_mesh_component.set_editor_property('cast_shadow', False)

    # 7 or more players open the large plot
    ext = _actors.spawn_actor_from_class(unreal.load_asset(CORE + 'BP_ArenaExtension').generated_class(),
                                         unreal.Vector(0, 0, FLOOR + 600))
    ext.set_actor_label('ArenaExtension')
    ext.set_folder_path(FOLDER)
    ext.set_editor_property('MinPlayers', 7)

    _night()
    unreal.EditorLevelLibrary.save_current_level()
    return 'built'
