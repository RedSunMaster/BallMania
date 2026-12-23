"""Rebuild the HeyPresto map's stage, theatre, walls, fall zone, starts and lights from layout.json. Editor only, play stopped,
HeyPresto open with nothing unsaved, after hey_presto_set_import.import_set():

    exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_dress.py").read()); dress()              # changes the map, doesn't save
    exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_dress.py").read()); check()              # reads the map back
    exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_dress.py").read()); save()

Safe to rerun: it leaves Stage/Game (the rules' own actors) alone and clears only the rest of the Stage folder and what the template left: its Environment scenery, floor, blockers and fall zone. No Blueprint is touched.
The rules' actors (BP_HP_Stage, spotlights, wand) aren't made here. Things for them to pick up, by tag:
HPReturn (12), HPTrap (2), HPSpotStart (4), HPCamera (1), HPWandSpot (1), HPFall (1).

The first half is plain Python (plan()), so Tools/blender/check_presto_scripts.py can test it without an editor.
"""
import json
import math
import os

PROJECT = "G:/Documents/Projects/BallMania/"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
CRATES = "/Game/BallMania/Art/Stylised/Props/props_gear/"
HP = "/Game/BallMania/Minigames/HeyPresto/"
CUBE = "/Engine/BasicShapes/Cube"
MARKER = 65             # a start marker stands this far above where the ball's centre will be
BALL = 27               # ball radius
SHADOWS = {"SM_Presto_Hat", "SM_Presto_CardHeart", "SM_Presto_CardSpade", "SM_Presto_CardDiamond", "SM_Presto_CardClub",
           "SM_Presto_Wand", "SM_Gear_Crate_A", "SM_Presto_RopePost", "SM_Presto_Floor"}


def read(name):
    ns = {"__name__": name}
    exec(open(PROJECT + "Tools/%s.py" % name, encoding="utf-8").read(), ns)
    return ns


def layout():
    path = PROJECT + "Tools/hey_presto_layout.json"
    if not os.path.exists(path):
        path = PROJECT + "Saved/new_games/hey-presto/environment/layout.json"
    return json.load(open(path, encoding="utf-8"))


def asset(mesh):
    return (CRATES if mesh.startswith("SM_Gear_") else KIT) + mesh


def walls(lay):
    """Hidden cubes: centre, yaw and size. The line in the layout is the inner face, so the cube sits outside it."""
    w, out = lay["walls"], []
    for q in w["lines"]:
        tag = q["tag"]
        if not lay["use_wings"]:
            if tag == "ExtensionWall":
                continue
            tag = ""
        (x0, y0), (x1, y1) = q["from"], q["to"]
        d = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / d, -(x1 - x0) / d              # away from the stage
        t = w["thickness"]
        out.append(dict(name=q["name"], tag=tag, x=(x0 + x1) / 2 + nx * t / 2, y=(y0 + y1) / 2 + ny * t / 2,
                        z=w["bottom"] + w["height"] / 2, yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)),
                        size=(d + t, t, w["height"])))         # half a thickness longer at each end, so corners overlap
    return out


def plan(lay):
    """Everything to place, in centimetres from the stage top."""
    pieces = read("hey_presto_set")["placements"](lay)
    lit = read("hey_presto_lights")
    up = MARKER + lay["spawn_height"]
    marks = [("HPTrap", "Trap%d" % i, x, y, 0) for i, (x, y) in enumerate(lay["trapdoors"]["centres"])]
    for i, q in enumerate(lay["spotlights"]["loops"]):
        a = math.radians(q["phase_deg"])
        marks.append(("HPSpotStart", "SpotStart%d" % i, q["cx"] + q["rx"] * math.cos(a), q["cy"] + q["ry"] * math.sin(a), 0))
    marks.append(("HPWandSpot", "WandSpot", *lay["giant_wand"]["location"]))
    fall = lay["tank"]["fall_z"] - BALL                     # touched when the ball's centre reaches fall_z
    return dict(pieces=pieces, walls=walls(lay), lights=lit["lights"](lay), sky=lit["SKY"], marks=marks,
                starts=[(x, y, up) for x, y in lay["spawns"]], returns=[(x, y, up) for x, y in lay["respawns"]],
                fall=dict(min=(-2300, -1500, fall - 600), max=(2300, 1200, fall)),
                camera=lay["camera"]["wings" if lay["use_wings"] else "normal"])


# ---- editor half ----------------------------------------------------------------------------------------------------
def _open():
    u = __import__("unreal")          # the editor refuses import lines inside functions
    ed = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    if u.EditorLevelLibrary.get_pie_worlds(False) or ed.get_editor_world().get_path_name() != HP + "HeyPresto.HeyPresto":
        raise RuntimeError("Open HeyPresto and stop play first")
    return u, ed.get_editor_world(), u.get_editor_subsystem(u.EditorActorSubsystem)


def _aim(u, a, b):
    d = [q - p for p, q in zip(a, b)]
    return u.Rotator(roll=0, pitch=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), yaw=math.degrees(math.atan2(d[1], d[0])))


def relight():
    """Rebuild only the lights, from hey_presto_lights.py: quick to repeat while tuning."""
    u, world, actors = _open()
    lay = layout()
    P, top, house = plan(lay), lay["floor_world_z"], u.load_asset(HP + "M_HP_HouseDark")
    c = P["camera"]
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()).startswith("Stage/Lights"):
            actors.destroy_actor(a)

    def spawn(cls, label, at, rot, folder):
        a = actors.spawn_actor_from_class(cls, u.Vector(at[0], at[1], at[2] + top), rot or u.Rotator())
        a.set_actor_label(label)
        a.set_folder_path("Stage/" + folder)
        return a

    for d in P["lights"]:
        cls = {"spot": u.SpotLight, "point": u.PointLight}[d["kind"]]
        a = spawn(cls, "Light_" + d["name"], d["at"], _aim(u, d["at"], d["to"]) if "to" in d else None, "Lights/" + d["group"])
        l = a.light_component
        l.set_mobility(u.ComponentMobility.MOVABLE)
        l.set_editor_property("intensity_units", u.LightUnits.CANDELAS)
        l.set_intensity(d["candela"])
        l.set_light_color(u.LinearColor(*d["colour"], 1))
        l.set_attenuation_radius(d["radius"])
        l.set_cast_shadows(d["shadow"])
        l.set_editor_property("specular_scale", d["shine"])
        if d["kind"] == "spot":
            l.set_inner_cone_angle(d["inner"])
            l.set_outer_cone_angle(d["outer"])

    # the map's own sky and sun: indoors, so no sun or fog, and the sky is the house's dim blue
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        if isinstance(a, u.DirectionalLight):
            a.get_component_by_class(u.DirectionalLightComponent).set_intensity(0)
        elif isinstance(a, u.SkyLight):
            s = a.get_component_by_class(u.SkyLightComponent)
            s.set_editor_property("real_time_capture", False)
            s.set_cast_shadows(False)            # otherwise the house's own walls shut the ambient light out
            s.set_light_color(u.LinearColor(*P["sky"][0], 1))
            s.set_intensity(P["sky"][1])
            s.recapture_sky()
        elif isinstance(a, u.ExponentialHeightFog):
            a.get_component_by_class(u.ExponentialHeightFogComponent).set_fog_density(0)
        elif label == "SkySphere":
            a.static_mesh_component.set_material(0, house)
        elif label == "PlayerStart":
            a.set_actor_location(u.Vector(0, 200, top + MARKER + BALL), False, True)
        elif label == "SpectateCamera":
            a.set_actor_location(u.Vector(c["location"][0], c["location"][1], c["location"][2] + top), False, True)
            a.set_actor_rotation(_aim(u, c["location"], c["look_at"]), False)
    return len(P["lights"])


def dress(force=False):
    u, world, actors = _open()
    if u.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not force:
        raise RuntimeError("Unsaved map changes. If they are this script's own, use dress(force=True)")
    lay = layout()
    P, top = plan(lay), lay["floor_world_z"]
    # load everything before touching the map
    load = {asset(p["mesh"]) for p in P["pieces"]} | {CUBE, HP + "M_HP_HouseDark"}
    load |= {KIT + "MI_Kit_" + c for p in P["pieces"] for c in (p["mats"] or {}).values()}
    got = {k: u.load_asset(k) for k in load}
    bp = {k: u.load_asset(k) for k in ("/Game/BallMania/Minigames/Core/BP_MinigameSpawn", "/Game/BallMania/Minigames/Core/BP_ArenaExtension",
                                       "/Game/BallMania/Placeables/BreakawayFloor/BP_BreakawayEliminationZone")}
    missing = [k for k, v in {**got, **bp}.items() if not v]
    if missing:
        raise RuntimeError("Missing assets: %s" % missing)
    spawn_cls, ext_cls, zone_cls = (v.generated_class() for v in bp.values())

    removed, kept = [], []
    for a in actors.get_all_level_actors():
        label, folder = a.get_actor_label(), str(a.get_folder_path()).split("/")[0]
        if str(a.get_folder_path()).startswith("Stage/Game"):       # the rules' own actors: never touched here
            continue
        if label.startswith("BlockingVolume") and folder != "Stage":
            o, e = a.get_actor_bounds(False)
            if o.z - e.z > top + 700:           # overhead: out of reach, and the swap test borrows BlockingVolume3
                kept.append(label)
                continue
        if folder in ("Stage", "Environment") or label.startswith(("ArenaFloor", "BlockingVolume", "BP_BreakawayEliminationZone")) \
                or a.get_class() == spawn_cls:
            removed.append(label)
            if not actors.destroy_actor(a):
                raise RuntimeError("Couldn't remove " + label)

    def spawn(cls, label, at, rot=None, folder="Rules", tags=()):
        a = actors.spawn_actor_from_class(cls, u.Vector(at[0], at[1], at[2] + top), rot or u.Rotator())
        a.set_actor_label(label)
        a.set_folder_path("Stage/" + folder)
        a.set_editor_property("tags", [u.Name(t) for t in tags])
        return a

    def mesh(path, label, at, rot, scale, folder, tags=(), hidden=False):
        a = spawn(u.StaticMeshActor, label, at, rot, folder, tags)
        a.set_actor_scale3d(u.Vector(*scale))
        a.set_actor_hidden_in_game(hidden)
        c = a.static_mesh_component
        c.set_static_mesh(got[path])
        c.set_editor_property("use_default_collision", False)       # or a reload takes the mesh's own back
        return a, c

    ignore, block = u.CollisionResponseType.ECR_IGNORE, u.CollisionResponseType.ECR_BLOCK
    pawn, camera = u.CollisionChannel.ECC_PAWN, u.CollisionChannel.ECC_CAMERA
    count = {}
    for p in P["pieces"]:
        name, s = p["mesh"], p["scale"]
        floor = name == "SM_Presto_Floor"
        count[name] = count.get(name, 0) + 1
        # the swap test looks for an actor labelled ArenaFloor
        label = "ArenaFloor" if floor else "%s_%02d" % (name[3:], count[name])
        a, c = mesh(asset(name), label, (p["x"], p["y"], p["z"]), u.Rotator(roll=p["roll"], pitch=p["pitch"], yaw=p["yaw"]),
                    s if isinstance(s, (tuple, list)) else (s,) * 3, p["group"], [p["tag"]] if p["tag"] else ())
        c.set_editor_property("cast_shadow", name in SHADOWS)
        for slot, colour in (p["mats"] or {}).items():
            c.set_material(c.get_material_index(slot), got[KIT + "MI_Kit_" + colour])
        # collision last: setting an actor property rebuilds the component
        c.set_collision_profile_name("BlockAll" if floor else "NoCollision")
        c.set_collision_response_to_channel(camera, ignore)
    for w in P["walls"]:
        a, c = mesh(CUBE, "Wall_" + w["name"], (w["x"], w["y"], w["z"]), u.Rotator(roll=0, pitch=0, yaw=w["yaw"]),
                    [q / 100 for q in w["size"]], "Walls", [w["tag"]] if w["tag"] else (), hidden=True)
        c.set_editor_property("cast_shadow", False)
        c.set_collision_profile_name("BlockAll")
        c.set_collision_response_to_all_channels(ignore)
        c.set_collision_response_to_channel(pawn, block)

    # fall zone, scaled from its own size to the box wanted
    lo, hi = P["fall"]["min"], P["fall"]["max"]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    zone = spawn(zone_cls, "WaterLimit", mid, tags=("HPFall",))
    zone.set_actor_scale3d(u.Vector(1, 1, 1))
    box = zone.get_component_by_class(u.BoxComponent)       # the actor's own bounds include its editor icon
    o, e, _ = u.SystemLibrary.get_component_bounds(box)
    if min(e.x, e.y, e.z) < 1:
        raise RuntimeError("The fall zone has no size: %s" % e)
    zone.set_actor_scale3d(u.Vector(*[(b - a) / 2 / q for a, b, q in zip(lo, hi, (e.x, e.y, e.z))]))
    o, e, _ = u.SystemLibrary.get_component_bounds(box)
    zone.add_actor_world_offset(u.Vector(mid[0] - o.x, mid[1] - o.y, mid[2] + top - o.z), False, True)

    for i, q in enumerate(P["starts"]):
        spawn(spawn_cls, "StageStart%02d" % i, q, u.Rotator(roll=0, pitch=0, yaw=-90), "Starts")
    for i, q in enumerate(P["returns"]):
        spawn(u.TargetPoint, "Return%02d" % i, q, u.Rotator(roll=0, pitch=0, yaw=-90), "Returns", ("HPReturn",))
    for tag, label, x, y, z in P["marks"]:
        spawn(u.TargetPoint, label, (x, y, z), tags=(tag,))
    if lay["use_wings"]:
        spawn(ext_cls, "StageWidth", (0, 0, 0)).set_editor_property("MinPlayers", lay["playing_area"]["wings"]["min_players"])
    c = P["camera"]
    cam = spawn(u.CameraActor, "StageCamera", c["location"], _aim(u, c["location"], c["look_at"]), "Camera", ("HPCamera",))
    cam.camera_component.set_field_of_view(c["fov"])

    relight()
    return dict(removed=removed, kept_overhead=kept, pieces=len(P["pieces"]), walls=len(P["walls"]), lights=len(P["lights"]))


def check():
    """Reads the open map back. Run it again after reloading the map from disk: collision set by script can be lost there."""
    u, world, actors = _open()
    lay = layout()
    P, top = plan(lay), lay["floor_world_z"]
    bad, all_ = [], list(actors.get_all_level_actors())
    def tagged(t):
        return [a for a in all_ if a.actor_has_tag(t)]
    want = dict(HPReturn=12, HPTrap=2, HPSpotStart=len(lay["spotlights"]["loops"]), HPCamera=1, HPWandSpot=1, HPFall=1)
    bad += ["%s: %d, not %d" % (t, len(tagged(t)), n) for t, n in want.items() if len(tagged(t)) != n]
    floors = [a for a in all_ if a.get_actor_label() == "ArenaFloor"]
    if len(floors) != 1:
        return ["%d floors" % len(floors)]
    floor = floors[0]
    c = floor.static_mesh_component
    o, e = floor.get_actor_bounds(False)
    if abs(o.z + e.z - top) > 1 or abs(e.x - lay["stage"]["half_width"]) > 5 or abs(o.y + e.y - lay["stage"]["back"]) > 5:
        bad.append("floor doesn't match layout.json within 5 cm: %s %s" % (o, e))
    pawn, camera, mode = u.CollisionChannel.ECC_PAWN, u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType
    def ray(x, y):                          # height of the boards there, or 0
        hit = c.line_trace_component(u.Vector(x, y, top + 300), u.Vector(x, y, top - 15), True, False, False)
        return hit[0].z if hit else 0
    for x, y, _ in P["starts"] + P["returns"]:
        if abs(ray(x, y) - top) > 1:
            bad.append("no boards under %s, %s" % (x, y))
    for x, y in lay["trapdoors"]["centres"]:
        if abs(ray(x, y) - top) < 1:
            bad.append("trapdoor %s, %s is covered" % (x, y))
    for a in all_:
        if str(a.get_folder_path()).split("/")[0] != "Stage" or str(a.get_folder_path()).startswith("Stage/Game") or not isinstance(a, u.StaticMeshActor):
            continue
        m, wall = a.static_mesh_component, a.get_actor_label().startswith("Wall_")
        solid = m.get_collision_response_to_channel(pawn) == mode.ECR_BLOCK and m.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION
        if solid != (wall or a == floor) or (solid and m.get_collision_response_to_channel(camera) == mode.ECR_BLOCK):
            bad.append("collision on " + a.get_actor_label())
        if wall and not a.get_editor_property("hidden"):
            bad.append("visible wall " + a.get_actor_label())
    o, e, _ = u.SystemLibrary.get_component_bounds(tagged("HPFall")[0].get_component_by_class(u.BoxComponent)) if tagged("HPFall") else (u.Vector(), u.Vector(), 0)
    if abs(o.z + e.z - top - P["fall"]["max"][2]) > 2:
        bad.append("fall zone top at %s" % (o.z + e.z))
    if e.x < 2250 or e.y < 1300:
        bad.append("fall zone too small: %s" % e)
    post = [a.get_actor_label() for a in all_ if isinstance(a, u.PostProcessVolume)]
    return dict(problems=bad, post_process=post, other=[a.get_actor_label() for a in all_ if str(a.get_folder_path()).split("/")[0] != "Stage"])


def save():
    u, world, actors = _open()
    return u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()], False)
