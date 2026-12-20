"""Rebuild the beach in the open HighAndDry map from the Unreal Python console with build()."""
import unreal as u

ROOT = "/Game/BallMania/Minigames/"
HD = ROOT + "HighAndDry/"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
PROPS = "/Game/BallMania/Art/Stylised/Props/"
V = u.Vector


def build():
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    if editor.get_game_world() or editor.get_editor_world().get_path_name() != HD + "HighAndDry.HighAndDry":
        raise RuntimeError("Open HighAndDry and stop play first")
    for a in actors.get_all_level_actors():
        if (str(a.get_folder_path()).split("/")[0] in ("Beach", "Environment")
                or a.get_actor_label().startswith(("ArenaFloor", "BlockingVolume", "BP_BreakawayEliminationZone"))):
            actors.destroy_actor(a)

    def spawn(cls, name, x, y, z=0, yaw=0, tags=()):
        a = actors.spawn_actor_from_class(cls, V(x, y, 2000+z), u.Rotator(0, 0, yaw))
        a.set_actor_label(name)
        a.set_folder_path("Beach/" + (tags[0] if tags else "Scenery"))
        a.set_editor_property("tags", list(tags))
        return a

    def mesh(name, x, y, z=0, yaw=0, scale=1, tags=(), solid=False, movable=False, bp=None, mat=None):
        path = name if name.startswith("/") else KIT + "SM_" + name
        asset = u.load_asset(path)
        assert asset, path
        a = spawn(u.load_asset(HD+"BP_HD_"+bp).generated_class() if bp else u.StaticMeshActor,
                  path.split("/")[-1], x, y, z, yaw, tags)
        c = a.static_mesh_component
        if movable:
            c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(asset)
        if mat:
            for i in range(c.get_num_materials()):
                c.set_material(i, u.load_asset(KIT+"MI_Kit_"+mat))
        a.set_actor_scale3d(V(*(scale if isinstance(scale, tuple) else (scale,)*3)))
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
        if not solid:
            c.set_collision_profile_name("NoCollision")
            c.set_editor_property("cast_shadow", False)
        return a

    def wall(x, y, sx, sy, tag):
        a = mesh("/Engine/BasicShapes/Cube", x, y, 400, scale=(sx, sy, 8), tags=(tag,), solid=True)
        a.set_actor_hidden_in_game(True)
        c = a.static_mesh_component
        c.set_editor_property("cast_shadow", False)
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)

    mesh("Beach_Flats", -250, 0, solid=True)
    mesh("/Engine/BasicShapes/Plane", -250, 0, -12, scale=(52, 46, 1), tags=("Tide",), movable=True, mat="BeachShallow")
    mesh("/Engine/BasicShapes/Plane", -12600, 0, -24, scale=(200, 460, 1), mat="BeachSea")
    mesh("Beach_WaveCrest", -2900, 0, -35, tags=("Crest",), movable=True)
    for i, (x, y, yaw) in enumerate([(-5000, -2600, 20), (-7050, 1800, 120), (-4200, 4100, 160)]):
        mesh(PROPS+"props_harbour/SM_Harbour_Sailboat", x, y, -38, yaw, 1.8 + i*.2)
    for j in range(9):
        mesh("Olympus_CloudBankA", -12000+j%3*700, -16000+j*4000, 900+j%4*430, j*47, 1.3)
    for j in range(17):
        mesh(PROPS+"props_beach/SM_Beach_Shell_A", -2390+(j*67)%380, -1400+j*175, -2, j*113, .8)
    for j in range(6):
        mesh(PROPS+"props_beach/SM_Beach_Umbrella", 2020, -1300+j*520, -10, 74*j, .88)
        mesh("Beach_Bucket", 1940, -1200+j*520, 0, j*46, .8)
    for x in (-2530, 2030):
        wall(x, 0, .6, 42, "Boundary")
    for sign in (-1, 1):
        for limit, tag in [(1500, "NoExtension"), (2000, "Extension")]:
            wall(-250, sign*(limit+30), 47, .6, tag+"Wall")
            mesh("Beach_Headland", 2100, sign*(limit+380), -5, scale=(2.4, sign, 1.25), tags=(tag,))
            for j in range(4):
                mesh(PROPS+"props_beach/SM_Beach_Palm_A", 1610-j*800, sign*(limit+350), 420-j*85,
                     93*j, 0.82, (tag,))
    ext = spawn(u.load_asset(ROOT+"Core/BP_ArenaExtension").generated_class(), "BeachWidth", 0, 0)
    ext.set_editor_property("MinPlayers", 9)
    for j in range(11):
        y = (j-5)*490
        mesh(PROPS+"props_crag/SM_Crag_Wall_Tall", 2410+(j%3)*45, y, -120, 85+j%3*5, (1.62, 1.5, 1.0+j%4*.11), mat="BeachRock")
        mesh(PROPS+"props_beach/SM_Beach_Palm_B", 2150+(j%2)*120, y, -20, 71*j, 0.62+j%3*.19)
    for j in range(12):
        spawn(u.load_asset(ROOT+"Core/BP_MinigameSpawn").generated_class(), "Shore_%02d"%j,
              1710, (j-5.5)*225, 92, 180, ("Shore",))
    mesh("Beach_Tower", 600, 0, 0, -90, solid=True, tags=("Tower",))
    mesh("Beach_TowerRamp", -990, 0, 0, -90, solid=True)
    mesh("Beach_RopeBarrier", -1020, 0, 0, -90, tags=("Rope",))
    # A foot barrier alone lets players jump onto the ramp from either side.
    wall(-242, 0, 15.6, 1.85, "TowerGate")
    for kind, sites in {
        "Castle": [(-780, -820), (590, 810), (610, -830), (-740, 810)],
        "Mound": [(-1330, 395), (10, -1160), (1180, 405), (10, 1180), (-670, -1690)],
        "Post": [(-1350, -455), (1170, -450), (60, 550), (60, -550), (660, 1670)]
    }.items():
        for x, y in sites:
            tags = ("Site", kind) + (("Wide",) if abs(y)>1500 else ())
            mesh("Beach_"+kind, x, y, tags=tags, solid=True, bp="Perch")
            mesh("Telegraph_Ring", x, y, 6, tags=("Warning",), movable=True)
    mesh("Telegraph_Ring", 600, 0, 457, tags=("Warning","Summit"), movable=True)
    for j, y in enumerate([-350, 350, -1050, 1050]):
        mesh(PROPS+"props_beach/SM_Beach_Starfish", -2080, y, 36, scale=1.25,
             tags=("Star","Star%d"%j), movable=True, bp="Star", mat="BeachStar")
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == "SkySphere":
            a.static_mesh_component.set_material(0, u.load_asset(ROOT+"LightningRod/M_LR_OlympusSky"))
        elif a.get_actor_label() == "SkyLight":
            light = a.get_component_by_class(u.SkyLightComponent)
            light.set_editor_property("real_time_capture", False)
            light.set_intensity(1.35)
        elif a.get_actor_label() == "PlayerStart":
            a.set_actor_location(V(1710, 0, 2092), False, False)
            a.set_actor_rotation(u.Rotator(0, 0, 180), False)
    u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    return "Beach saved"

