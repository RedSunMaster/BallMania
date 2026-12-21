"""Rebuild Rock Paper Stampede with the map open, PIE stopped. Run in editor Python.

    import rps_build
    rps_build.build()

Distances are cm from the desktop. Stampede/ is reserved for generated actors.
The one-time template cleanup is deliberately outside this rebuild.
"""
import math
import unreal as u

ROOT = "/Game/BallMania/Minigames/"
RPS = ROOT + "RockPaperStampede/"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
BOOKS = "/Game/BallMania/Art/Stylised/Props/props_giant/SM_Giant_BookStack"
V = u.Vector
FLOOR = 2000
SIZES = [("Small", "NoExtension", 1300, 900, 900), ("Wide", "Extension", 2000, 1400, 1300)]
BOOK_MATS = dict(BookA="DeskCover", BookB="ChinaBlue", BookC="CandyRed", Pages="DeskPaper")


def preflight():
    def required(path):
        asset = u.load_asset(path)
        if not asset:
            raise RuntimeError("Stampede dependency missing: "+path)
        return asset

    names = ["Desk_"+s for s in "Top PencilPot Leg BookRow Pencil Eraser Lamp Ruler Clip".split()]
    names += ["Classroom_"+s for s in "Window Wall Chair Floor".split()]
    names += ["Stampede_"+s for s in "NoteRock NotePaper NoteScissors Case".split()]
    paths = [KIT+"SM_"+name for name in names] + [BOOKS, "/Engine/BasicShapes/Cube"]
    meshes = {p: required(p) for p in paths}
    for path, sm in meshes.items():
        if not isinstance(sm, u.StaticMesh):
            raise RuntimeError("Invalid static mesh: "+path)
        if path == BOOKS or path.endswith(("_Top", "_PencilPot", "_Pencil", "_Eraser", "_Case")):
            if sm.get_editor_property("body_setup").get_editor_property("collision_trace_flag") != u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
                raise RuntimeError("Expected complex-as-simple: "+path)
    materials = {}
    for slot, colour in BOOK_MATS.items():
        if meshes[BOOKS].get_material_index(slot) < 0:
            raise RuntimeError("Book slot missing: "+slot)
        materials[slot] = required(KIT+"MI_Kit_"+colour)
    classes = [required(p).generated_class() for p in (
        ROOT+"Core/BP_ArenaExtension", ROOT+"Core/BP_MinigameSpawn", RPS+"BP_RPS_Ruler")]
    if not all(classes):
        raise RuntimeError("Compile the Stampede level dependencies first")
    for cls, field in [(classes[0], "MinPlayers"), (classes[2], "Side")]:
        u.get_default_object(cls).get_editor_property(field)
    return meshes, materials, classes


def build():
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    if u.EditorLevelLibrary.get_pie_worlds(False) or editor.get_editor_world().get_path_name() != RPS + "RockPaperStampede.RockPaperStampede":
        raise RuntimeError("Stop PIE and open RockPaperStampede first")
    world = editor.get_editor_world()
    if any(p.get_name() == RPS+"RockPaperStampede" for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()):
        raise RuntimeError("Save or discard your level edits before rebuilding")
    meshes, materials, (extension, start, ruler) = preflight()
    owned = [a for a in actors.get_all_level_actors()
             if str(a.get_folder_path()).split("/")[0] == "Stampede"]
    if owned and not actors.destroy_actors(owned):
        raise RuntimeError("Couldn't remove the previous Stampede actors")

    def spawn(cls, label, x, y, z=0, yaw=0, tags=(), group="Desk"):
        a = actors.spawn_actor_from_class(cls, V(x, y, FLOOR+z), u.Rotator(yaw=yaw))
        a.set_actor_label(label)
        a.set_folder_path("Stampede/" + group)
        a.set_editor_property("tags", list(tags))
        if "Extension" in tags:
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(True)
        return a

    def mesh(name, x, y, z=0, yaw=0, scale=1, tags=(), solid=False, group="Desk", shadow=True):
        path = name if name.startswith("/") else KIT + "SM_" + name
        sm = meshes[path]
        a = spawn(u.StaticMeshActor, path.rsplit("/", 1)[-1], x, y, z, yaw, tags, group)
        a.set_actor_scale3d(V(*(scale if isinstance(scale, tuple) else (scale,)*3)))
        c = a.static_mesh_component
        c.set_static_mesh(sm)
        c.set_editor_property("use_default_collision", False)
        c.set_collision_profile_name("BlockAll" if solid else "NoCollision")
        c.set_editor_property("cast_shadow", shadow)
        return a

    def wall(x, y, sx, sy, tag):
        a = mesh("/Engine/BasicShapes/Cube", x, y, 400, scale=(sx, sy, 8), tags=(tag,), group="Bounds", shadow=False)
        a.set_actor_label(tag)
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
        c = a.static_mesh_component
        c.set_editor_property("use_default_collision", False)
        c.set_collision_profile_name("BlockAll")
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)
        c.set_editor_property("cast_shadow", False)

    mesh("Desk_Top", 0, 0, solid=True)
    mesh("Desk_PencilPot", 0, 0, solid=True)
    for sign in (-1, 1):
        for side in (-1, 1):
            mesh("Desk_Leg", 1900*sign, 1300*side, -100)
    ext = spawn(extension, "DeskSize", 0, 0)
    ext.set_editor_property("MinPlayers", 7)
    for prefix, tag, width, depth, radius in SIZES:
        for sign in (-1, 1):
            wall((width+35)*sign, 0, .7, depth/50+1.4, tag+"Wall")
            wall(0, (depth+35)*sign, width/50+1.4, .7, tag+"Wall")
            stack = mesh(BOOKS, radius*sign, 0, yaw=-sign*12, scale=1.15, tags=(tag,), solid=True, group=prefix)
            c = stack.static_mesh_component
            for slot, material in materials.items():
                c.set_material(c.static_mesh.get_material_index(slot), material)
            row_tags = (tag,)
            nx, ny = (5, 3) if prefix == "Small" else (7, 5)
            for i in range(nx):
                mesh("Desk_BookRow", (i+.5-nx/2)*(2*width+120)/nx, sign*(depth+30), yaw=90+90*sign,
                     scale=((2*width+120)/nx/600, 1, 1), tags=row_tags, group=prefix)
            for i in range(ny):
                mesh("Desk_BookRow", sign*(width+30), (i+.5-ny/2)*depth*2/ny, yaw=90*sign,
                     scale=(depth*2/ny/600, 1, 1), tags=row_tags, group=prefix)
        for k, kind in enumerate(("Rock", "Paper", "Scissors")):
            # Mirror Y to face the window and pull the far note inside the ruler.
            angle = math.radians(90+120*k)
            x = radius * math.cos(angle)
            y = max(-depth+190, -radius * math.sin(angle))
            mesh("Stampede_Note"+kind, x, y, .12, -90, tags=(tag,), group=prefix, shadow=False)
            for j, (dx, dy) in enumerate(((-100, 100), (100, -100), (-100, -100), (100, 100))):
                slot = prefix+str(3*j+k)
                spawn(start, slot+"_"+kind, x+dx, y+dy, 92, -90, (tag, slot), "Starts")
    for side in (-1, 1):
        a = spawn(ruler, "Ruler_"+str(side), 0, side*900, 60, tags=("Ruler",), group="Rulers")
        a.set_editor_property("Side", side)
    mesh("Stampede_Case", 0, 350, yaw=4, solid=True, tags=("Extension",), group="Wide")
    for i, (x, y, angle) in enumerate([
            (-590, -610, 27), (565, -620, 146), (-330, 590, -38), (330, 600, 214),
            (-1130, 470, -73), (1130, 460, 75),
            (-1530, -970, 143), (1410, -1020, 30), (-1680, 860, -43), (1620, 845, 202)]):
        # Move the two outside pencils when the wider notes occupy their tips.
        tags = () if i < 4 else ("NoExtension",) if i < 6 else ("Extension",)
        mesh("Desk_Pencil", x, y, yaw=angle, solid=True, tags=tags, group="Pencils")
        if i in (4, 5):
            mesh("Desk_Pencil", x*1.55, y, yaw=angle, solid=True, tags=("Extension",), group="Pencils")
    for i, (x, y) in enumerate([(-1030, -560), (1010, -570), (-660, 785), (690, 785), (-1590, 180), (1720, -470)]):
        mesh("Desk_Eraser", x, y, yaw=34+i*71, solid=True, tags=() if i < 4 else ("Extension",), group="Erasers")

    mesh("Classroom_Window", 0, -4200, group="Room", shadow=False)
    mesh("Classroom_Wall", 0, 4200, yaw=180, group="Room", shadow=False)
    for sign in (-1, 1):
        mesh("Classroom_Wall", sign*5600, 0, yaw=sign*90, group="Room", shadow=False)
    mesh("Classroom_Chair", 0, -2900, group="Room")
    mesh("Classroom_Floor", 0, 0, -3100, group="Room")
    bounce = spawn(u.DirectionalLight, "WindowBounce", 0, 2300, 1700, group="Room")
    light = bounce.get_component_by_class(u.DirectionalLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    bounce.set_actor_rotation(u.Rotator(pitch=-24, yaw=-102), False)
    light.set_cast_shadows(False)
    light.set_intensity(2.1)
    light.set_light_color(u.LinearColor(1, .82, .66, 1))
    # The lamp is on an adjacent desk, out of reach even with the extension open.
    mesh("Desk_Top", -3490, -1910, -220, scale=(.55, .73, 1), group="Room")
    mesh("Desk_Lamp", -2490, -1740, -220, 36, 1.25, group="Room")
    glow = spawn(u.PointLight, "ReadingLight", -2150, -1490, 840, group="Room").point_light_component
    glow.set_mobility(u.ComponentMobility.MOVABLE)
    glow.set_editor_property("intensity_units", u.LightUnits.UNITLESS)
    glow.set_intensity(72000)
    glow.set_light_color(u.LinearColor(1, .58, .15, 1))
    glow.set_attenuation_radius(1700)
    glow.set_cast_shadows(False)
    for x, y, yaw in [(-3190, -2470, 0), (-2650, -2510, -7), (-3220, -950, 17)]:
        mesh("Desk_BookRow", x, y, -220, yaw, (1.08, 3.5, 3.6), group="Room")
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        if label == "SkyLight":
            light = a.get_component_by_class(u.SkyLightComponent)
            light.set_editor_property("real_time_capture", False)
            light.set_intensity(1.25)
        elif label == "DirectionalLight":
            a.set_actor_rotation(u.Rotator(pitch=-48, yaw=59), False)
            light = a.get_component_by_class(u.DirectionalLightComponent)
            light.set_light_color(u.LinearColor(1, .71, .46, 1))
            light.set_intensity(4.7)
            light.set_editor_property("light_source_angle", 3.5)
        elif label == "FillLight":
            a.get_component_by_class(u.LightComponent).set_intensity(1.1)
        elif label == "PlayerStart":
            a.set_actor_location(V(0, -710, FLOOR+92), False, False)
            a.set_actor_rotation(u.Rotator(yaw=90), False)
    if editor.get_editor_world() != world or not u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level():
        raise RuntimeError("Stampede level was not saved")
    return "Stampede saved"
