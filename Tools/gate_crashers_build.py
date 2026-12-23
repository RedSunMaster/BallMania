"""Rebuild the bridge and its scenery in the open GateCrashers map from the Unreal Python console with build().
Import first: import_castle() and import_env() in Tools/gate_crashers_import.py. Scenery and light: Tools/gate_crashers_layout.py."""
import importlib
import sys
import unreal as u

sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + "Tools")
import gate_crashers_layout as layout
importlib.reload(layout)

ROOT = "/Game/BallMania/Minigames/"
GC = ROOT + "GateCrashers/"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
V = u.Vector


def build():
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    if editor.get_game_world() or editor.get_editor_world().get_path_name() != GC + "GateCrashers.GateCrashers":
        raise RuntimeError("Open GateCrashers and stop play first")
    for a in actors.get_all_level_actors():
        if (str(a.get_folder_path()).split("/")[0] in ("Castle", "Environment")
                or a.get_actor_label().startswith(("BP_MinigameSpawn", "ArenaFloor", "BlockingVolume", "BP_BreakawayEliminationZone"))):
            actors.destroy_actor(a)

    def spawn(cls, name, x, y, z=0, yaw=0, tags=()):
        a = actors.spawn_actor_from_class(cls, V(x, y, 2000+z), u.Rotator(0, 0, yaw))
        a.set_actor_label(name)
        a.set_folder_path("Castle/" + (tags[0] if tags else "Scenery"))
        a.set_editor_property("tags", list(tags))
        return a

    def mesh(name, x, y, z=0, yaw=0, scale=1, tags=(), solid=False):
        path = name if name.startswith("/") else KIT + "SM_" + name
        asset = u.load_asset(path)
        assert asset, path
        a = spawn(u.StaticMeshActor,
                  path.split("/")[-1], x, y, z, yaw, tags)
        c = a.static_mesh_component
        c.set_static_mesh(asset)
        a.set_actor_scale3d(V(*(scale if isinstance(scale, tuple) else (scale,)*3)))
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
        if not solid:
            c.set_collision_profile_name("NoCollision")
        return a

    def wall(x, y, sx, sy, tag):
        a = mesh("/Engine/BasicShapes/Cube", x, y, 400, scale=(sx, sy, 8), tags=(tag,), solid=True)
        a.set_actor_hidden_in_game(True)
        c = a.static_mesh_component
        c.set_editor_property("cast_shadow", False)
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)


    for x in range(-1800,2000,400):
        mesh("GC_BridgeDeck",x,0,scale=(1,2/3,1),solid=True)
        for side in (-1,1):
            mesh("GC_BridgeDeck",x,side*500,scale=(1,1/6,1),tags=("Extension",),solid=True)
            for width,tag in [(400,"NoExtension"),(600,"Extension")]:
                mesh("GC_Parapet",x,side*(width-20),tags=(tag,),solid=True)
    for side in (-1,1):
        mesh("GC_Gatehouse" if side>0 else "GC_Barbican",side*2000,0)
        wall(side*2050,0,1,15,"Boundary")
        for sign in (-1,1):
            tower=mesh("GC_Tower",side*2180,sign*1100,-500).static_mesh_component
            if side>0:   # blue at the castle end, red at the barbican, so you can tell which way you face
                tower.set_material(tower.static_mesh.get_material_index("Red"),u.load_asset(KIT+"MI_Kit_DuelBlue"))
    scenery(actors)
    gate=spawn(u.load_asset(GC+"BP_GC_Frame").generated_class(),"GC_Frame",2000,0)
    gate.tags=[u.Name("SeeThrough")]
    spawn(u.load_asset("/Game/BallMania/Effects/SeeThrough/BP_SeeThroughView").generated_class(),"SeeThroughView",0,0)
    ext=spawn(u.load_asset(ROOT+"Core/BP_ArenaExtension").generated_class(),"BridgeWidth",0,0)
    ext.set_editor_property("MinPlayers",7)
    marker=u.load_asset(ROOT+"Core/BP_MinigameSpawn").generated_class()
    for row in (-1,0,1):
        for col in range(4):
            spawn(marker,"Start_%s_%d"%(row,col),225*row,(col-1.5)*200+row*25,92)
    for side in (-1,1):
        for row in range(4):
            for i in range(6):
                spawn(u.TargetPoint,"Return_%s_%d_%d"%(side,row,i),side*(1025-row*125),(i-2.5)*118,92,
                      tags=("GCSlot","CastleReturn" if side>0 else "BarbicanReturn"))
    zone=spawn(u.load_asset("/Game/BallMania/Placeables/BreakawayFloor/BP_BreakawayEliminationZone").generated_class(),
               "GC_Fall",0,0,-900)
    zone.set_actor_scale3d(V(60,45,1))
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label()=="PlayerStart":
            actor.set_actor_location(V(0,0,2092),False,False)
        if actor.get_actor_label()=="SkySphere":
            actor.static_mesh_component.set_material(0,u.load_asset(ROOT+"MoleInOne/M_MO_SpringSky"))
        if isinstance(actor,u.SkyLight):
            actor.get_component_by_class(u.SkyLightComponent).set_editor_property("real_time_capture",False)
        if actor.get_actor_label() in layout.LIGHT:
            light(actor,layout.LIGHT[actor.get_actor_label()])
    mode=u.load_asset(GC+"BP_MG_GateCrashers_GM")
    defaults=u.get_default_object(mode.generated_class())
    if any(list(defaults.get_editor_property(key))!=list(values) for key,values in PATTERNS.items()):
        for key,values in PATTERNS.items():
            defaults.set_editor_property(key,list(values))
        u.EditorAssetLibrary.save_loaded_asset(mode)
    u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()


def scenery(actors):
    """The castle, banks, moat and country. No collision, ignored by the camera, nothing in the play space."""
    found={}
    for path in u.EditorAssetLibrary.list_assets("/Game/BallMania/Art/Stylised",recursive=True,include_folder=False):
        found[path.split("/")[-1].split(".")[0]]=path
    for i,row in enumerate(layout.rows()):
        at=V(row["x"],row["y"],2000+row["z"])
        rot,scale=u.Rotator(0,0,row["yaw"]),row["scale"]
        scale=V(*(scale if isinstance(scale,tuple) else (scale,)*3))
        if row["end"]:   # a chain hangs down its own -Z: aim that at its ring on the deck
            back=at-V(row["end"][0],row["end"][1],2000+row["end"][2])
            rot,scale=u.MathLibrary.make_rot_from_z(back),V(1,1,back.length()/975.0)
        a=actors.spawn_actor_from_class(u.StaticMeshActor,at,rot)
        a.set_actor_label("Env_%03d_%s"%(i,row["mesh"][3:]))
        a.set_folder_path("Castle/Env")
        a.set_editor_property("tags",["GC_Env"]+list(row["tags"]))
        c=a.static_mesh_component
        asset=u.load_asset(found[row["mesh"]])
        c.set_static_mesh(asset)
        a.set_actor_scale3d(scale)
        for slot,name in row["over"].items():
            k=asset.get_material_index(slot)
            if k>=0:   # the castle colours list slots that some pieces lack
                m=u.load_asset(KIT+"MI_Kit_"+name)
                assert m,name
                c.set_material(k,m)
        c.set_collision_profile_name("NoCollision")
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
        c.set_editor_property("generate_overlap_events",False)
        c.set_editor_property("can_character_step_up_on",u.CanBeCharacterBase.ECB_NO)
        if any(k in row["mesh"] for k in ("Vista","Cloud","Foam","GCE_Water")):
            c.set_editor_property("cast_shadow",False)


def light(actor,v):
    if isinstance(actor,u.ExponentialHeightFog):
        at=actor.get_actor_location()
        actor.set_actor_location(V(at.x,at.y,2000+v["z"]),False,False)
        c=actor.get_component_by_class(u.ExponentialHeightFogComponent)
        for key,prop in dict(density="fog_density",falloff="fog_height_falloff",start="start_distance",opacity="fog_max_opacity").items():
            c.set_editor_property(prop,v[key])
        for prop in ("fog_inscattering_luminance","fog_inscattering_color"):
            try:
                c.set_editor_property(prop,u.LinearColor(*v["colour"],1))
                break
            except Exception:
                continue
        return
    c=actor.get_component_by_class(u.LightComponentBase)
    if "yaw" in v:
        actor.set_actor_rotation(u.Rotator(0,v["pitch"],v["yaw"]),False)
    c.set_intensity(v["intensity"])
    c.set_light_color(u.LinearColor(*v["colour"],1))
    if actor.get_actor_label()=="FillLight":
        c.set_cast_shadows(False)


# Signed codes encode Y+1000, negative for a window. Row-major, two or three per row.
PATTERNS = {
    "NarrowPatterns": (800,-1200, 800,1100, -900,1200, 800,1200,
                       -800,1100, 900,-1200, -800,-1200, 900,1200),
    "WidePatterns": (600,-1000,1400, 700,1000,-1300, -600,900,1300, 600,900,1200,
                     -700,1000,-1400, 600,-900,1300, -600,1000,1400, 700,-1100,1400),
}

