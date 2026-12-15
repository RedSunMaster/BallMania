"""Switch the pushers and spinners in the open Race level to the art-kit meshes (run inside the editor).

Gates need nothing: BP_Race_Checkpoint builds the kit arch itself. Hammers are untouched (no kit hammer yet).
Safe to run twice: pieces already on the kit mesh are skipped.

    exec(open("G:/Documents/Projects/BallMania/Tools/race_wire_kit.py").read()); await wire_current_level()
"""
import math
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
EL = unreal.EditorLevelLibrary


def _load(name):
    return unreal.load_asset("%s/%s" % (KIT, name))


def _ignore():
    return [a for a in EL.get_all_level_actors()
            if a.get_class().get_name() == "BP_Race_Hazard_C" or a.get_actor_label().startswith("PusherTrack_")]


async def _floor_under_path(loc, rot, half):
    """True when there is floor under the whole slide path (7 samples along the local Y axis)."""
    yaw = math.radians(rot.yaw)
    for k in range(-3, 4):
        d = half * k / 3.0
        x, y = loc.x - math.sin(yaw) * d, loc.y + math.cos(yaw) * d
        hit = await call_tool("EditorToolset.LevelToolset.TraceWorld", start={"x": x, "y": y, "z": loc.z + 30},
                              end={"x": x, "y": y, "z": loc.z - 30}, actorsToIgnore=_ignore())
        if not hit:
            return False
    return True


async def wire_current_level():
    bar, head, track = _load("SM_Spinner_Bar"), _load("SM_Pusher_Head"), _load("SM_Pusher_Track")
    red = _load("MI_Kit_CandyRed")
    V = unreal.Vector
    hhead = _load("SM_Hammer_Head")
    done = {"spinners": 0, "pushers": 0, "tracks": 0, "hammers": 0, "gantries": 0}
    haz = [a for a in EL.get_all_level_actors() if a.get_class().get_name() == "BP_Race_Hazard_C"]
    tracks = {a.get_actor_label(): a for a in EL.get_all_level_actors() if a.get_actor_label().startswith("PusherTrack_")}
    for a in haz:
        spin = a.get_editor_property("SpinRate")
        slide = a.get_editor_property("SlideOffset")
        if spin != 0.0:
            scale = a.get_editor_property("HitScale")
            if a.get_editor_property("HitMesh") != bar:
                length = scale.x                       # metres (it was a 100 cm cube scaled along X)
                a.set_editor_property("HitMesh", bar)
                a.set_editor_property("HitMaterial", red)
                a.set_editor_property("HitScale", V(length / 10.0, 1.0, 1.0))
                a.set_editor_property("RodScale", V(1.0, 1.0, 1.0))
                done["spinners"] += 1
        elif a.get_editor_property("SwingDegrees") != 0.0:
            if a.get_editor_property("HitMesh") != hhead:
                a.set_editor_property("HitMesh", hhead)
                a.set_editor_property("HitMaterial", red)
                a.set_editor_property("HitScale", V(1.0, 1.0, 1.0))
                a.set_editor_property("RodScale", V(1.0, 1.0, 1.0))
                a.set_editor_property("RodOffset", V(0.0, 0.0, -210.0))
                done["hammers"] += 1
        elif abs(slide.y) > 1.0:
            if a.get_editor_property("HitMesh") != head:
                a.set_editor_property("HitMesh", head)
                a.set_editor_property("HitMaterial", red)
                a.set_editor_property("HitScale", V(1.0, 1.0, 1.0))
                done["pushers"] += 1
            label = "PusherTrack_" + a.get_actor_label()
            loc, rot = a.get_actor_location(), a.get_actor_rotation()
            solid = await _floor_under_path(loc, rot, abs(slide.y) + 115.0)
            if label in tracks and not solid:      # e.g. pushers on climbing beams: a track would hang over the gaps
                tracks[label].destroy_actor()
            elif label not in tracks and solid:
                t = EL.spawn_actor_from_class(unreal.StaticMeshActor, V(loc.x, loc.y, loc.z + 1.0), rot)
                c = t.static_mesh_component
                c.set_mobility(unreal.ComponentMobility.STATIC)
                c.set_static_mesh(track)
                c.set_collision_profile_name("NoCollision")
                t.set_actor_scale3d(V(1.0, (2.0 * abs(slide.y) + 230.0) / 850.0, 1.0))
                t.set_actor_label(label)
                t.set_folder_path("Race/Hazards")
                done["tracks"] += 1
    # hammer gantries (cube bar + cylinder posts: race_course_gen and the hand-built Race map) -> kit beam and pillars,
    # positioned from the nearest hammer: beam centre 40 cm over its pivot, pillar origin at the hammer's height
    beam, post = _load("SM_Hammer_Beam"), _load("SM_Hammer_Post")
    hammers = [h for h in haz if h.get_editor_property("SwingDegrees") != 0.0]
    for a in EL.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(("Gantry_Bar", "Gantry_Post")) or not isinstance(a, unreal.StaticMeshActor) or not hammers:
            continue
        c = a.static_mesh_component
        if c.static_mesh in (beam, post):
            continue
        loc, sc = a.get_actor_location(), a.get_actor_scale3d()
        h = min(hammers, key=lambda q: (q.get_actor_location().x - loc.x) ** 2 + (q.get_actor_location().y - loc.y) ** 2)
        hl = h.get_actor_location()
        if lab.startswith("Gantry_Bar"):
            c.set_static_mesh(beam)
            c.set_material(0, _load("MI_Kit_CandyRed"))
            c.set_material(1, _load("MI_Kit_Cream"))
            a.set_actor_scale3d(V(1.0, sc.y * 100.0 / 900.0, 1.0))      # was a 100 cm cube scaled to the span in metres
            a.set_actor_location(V(loc.x, loc.y, hl.z + h.get_editor_property("PivotHeight") + 40.0), False, False)
        else:
            c.set_static_mesh(post)
            c.set_material(0, _load("MI_Kit_Cream"))
            c.set_material(1, _load("MI_Kit_CandyRed"))
            a.set_actor_scale3d(V(1.0, 1.0, 1.0))
            a.set_actor_location(V(loc.x, loc.y, hl.z), False, False)
        c.set_collision_profile_name("NoCollision")   # same as before: decoration only
        done["gantries"] += 1
    return done
