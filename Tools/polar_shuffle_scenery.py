"""Polar Shuffle scenery: floors, paint, shores, landmarks, light and sky. Editor Python, PolarShuffle open, play stopped.
    import polar_shuffle_scenery as s; s.dress()          # or lights() / sky() alone, or undo()
polar_shuffle_build.build() calls dress() last, so a rebuild is always dressed. Meshes: await import_kit("fjord_env") (kit_import.py).
Adds only actors tagged PShE_Env (folder PolarShuffleEnv), none with collision. Replaced scenery is hidden and tagged
PShE_Replaced, never deleted. Pieces already in the map only get material overrides. Safe to run again. undo() puts it back."""
import importlib, json, os, sys
import unreal as u

HERE = os.path.dirname(os.path.abspath(__file__))
PS = "/Game/BallMania/Minigames/PolarShuffle/"
MAP, SKYMAT = PS + "PolarShuffle", PS + "M_PSh_SkyEnv"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
NEW, OLD, FLOOR = "PShE_Env", "PShE_Replaced", 2000
BEFORE = HERE + "/../Saved/new_games/polar-shuffle/environment/lights_before.json"
sys.path.insert(0, HERE)
import polar_shuffle_layout as layout
importlib.reload(layout)


def _actors():
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    if u.EditorLevelLibrary.get_pie_worlds(False) or editor.get_editor_world().get_path_name() != MAP + ".PolarShuffle":
        raise RuntimeError("Open PolarShuffle and stop play first")
    return u.get_editor_subsystem(u.EditorActorSubsystem)


def _mesh_name(a):
    m = a.static_mesh_component.static_mesh if isinstance(a, u.StaticMeshActor) else None
    return m.get_name() if m else ""


def _paths():
    return {p.split("/")[-1].split(".")[0]: p for p in
            u.EditorAssetLibrary.list_assets("/Game/BallMania/Art/Stylised", recursive=True, include_folder=False)}


def _material(name):
    m = u.load_asset(KIT + "MI_Kit_" + name)
    assert m, name
    return m


def _clear(actors):
    for a in actors.get_all_level_actors():
        if a.actor_has_tag(NEW):
            assert actors.destroy_actor(a)


def _replaced(a):
    n, p = _mesh_name(a), a.get_actor_location()
    return n in layout.HIDE or any(n == m and abs(p.x - x) + abs(p.y - y) < 5 for m, x, y in layout.HIDE_AT)


def _old(actors, on):
    """Hide what is replaced and recolour what stays, or put both back."""
    hidden = coloured = 0
    for a in actors.get_all_level_actors():
        if a.actor_has_tag(NEW):
            continue
        if on and _replaced(a) or not on and a.actor_has_tag(OLD):
            a.modify()
            a.static_mesh_component.set_visibility(not on, True)
            a.set_actor_hidden_in_game(on)
            a.set_editor_property("tags", [t for t in a.tags if str(t) != OLD] + ([u.Name(OLD)] if on else []))
            hidden += 1
        colours = layout.RECOLOUR.get(_mesh_name(a))
        if colours and not a.actor_has_tag("PSh_Flash"):         # the red flash keeps its own material
            c = a.static_mesh_component
            c.modify()
            for slot, m in colours.items():
                i = c.static_mesh.get_material_index(slot)
                if i >= 0:
                    c.set_material(i, _material(m) if on else c.static_mesh.get_material(i))
            coloured += 1
    return hidden, coloured


def dress(save=True):
    actors = _actors()
    paths, rows = _paths(), layout.rows()
    lost = {r["mesh"] for r in rows} - set(paths)
    assert not lost, lost                                        # check everything before touching the map
    for m in {m for d in [r["over"] for r in rows] + list(layout.RECOLOUR.values()) for m in d.values()}:
        _material(m)
    with u.ScopedEditorTransaction("Dress Polar Shuffle"):
        _clear(actors)
        hidden, coloured = _old(actors, True)
        for i, r in enumerate(rows):
            a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(r["x"], r["y"], FLOOR + r["z"]), u.Rotator(roll=0, pitch=0, yaw=r["yaw"]))
            a.set_actor_label("Env_%03d_%s" % (i, r["mesh"][3:]))
            a.set_folder_path("PolarShuffleEnv")
            a.set_editor_property("tags", [u.Name(NEW)] + [u.Name(t) for t in r["tags"]])
            c = a.static_mesh_component
            if any(t.startswith("PSh_") for t in r["tags"]):
                c.set_mobility(u.ComponentMobility.MOVABLE)      # BP_PSh_Sheet turns, sinks or hides these
            mesh = u.load_asset(paths[r["mesh"]])
            c.set_static_mesh(mesh)
            a.set_actor_scale3d(u.Vector(*(r["scale"] if isinstance(r["scale"], tuple) else (r["scale"],) * 3)))
            for slot, m in r["over"].items():
                k = mesh.get_material_index(slot)
                assert k >= 0, (r["mesh"], slot)
                c.set_material(k, _material(m))
            c.set_editor_property("use_default_collision", False)
            c.set_collision_profile_name("NoCollision")
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
            c.set_editor_property("generate_overlap_events", False)
            c.set_editor_property("can_character_step_up_on", u.CanBeCharacterBase.ECB_NO)
            c.set_editor_property("cast_shadow", r["shadow"])
            if "PSh_BandsShort" in r["tags"] or "PSh_Wide" in r["tags"]:
                a.set_actor_hidden_in_game(True)                 # as polar_shuffle_build does; the sheet shows them when due
    lights()
    sky()
    if save:
        assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    return dict(added=len(rows), hidden=hidden, coloured=coloured)


FOG = dict(density="fog_density", falloff="fog_height_falloff", start="start_distance", opacity="fog_max_opacity")


def _parts(actors):
    for a in actors.get_all_level_actors():
        name = a.get_actor_label()
        if name in layout.LIGHT:
            yield name, a, a.get_component_by_class(u.ExponentialHeightFogComponent if "Fog" in name else u.LightComponentBase)


def _fog_colour(c, value=None):
    for key in ("fog_inscattering_luminance", "fog_inscattering_color"):
        try:
            old = c.get_editor_property(key)
        except Exception:
            continue
        if value:
            c.set_editor_property(key, u.LinearColor(*value, 1))
        return [old.r, old.g, old.b]


def _skysphere(actors):
    return next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "SkySphere")


def _read(actors):
    out = {}
    for name, a, c in _parts(actors):
        r, z = a.get_actor_rotation(), a.get_actor_location().z - FLOOR
        if "Fog" in name:
            out[name] = dict({k: c.get_editor_property(p) for k, p in FOG.items()}, z=z, colour=_fog_colour(c))
        else:
            k = c.get_light_color()
            out[name] = dict(pitch=r.pitch, yaw=r.yaw, intensity=c.get_editor_property("intensity"), colour=[k.r, k.g, k.b],
                             shadows=c.get_editor_property("cast_shadows"))
    s = _skysphere(actors)
    k = s.get_actor_scale3d()
    out["SkySphere"] = dict(material=s.static_mesh_component.get_material(0).get_path_name(), scale=[k.x, k.y, k.z])
    return out


def _write(actors, values):
    for name, a, c in _parts(actors):
        v = values.get(name)
        if not v:
            continue
        a.modify(); c.modify()
        if "Fog" in name:
            p = a.get_actor_location()
            a.set_actor_location(u.Vector(p.x, p.y, FLOOR + v["z"]), False, False)
            for k, prop in FOG.items():
                c.set_editor_property(prop, v[k])
            _fog_colour(c, v["colour"])
            continue
        if "yaw" in v and name != "SkyLight":
            a.set_actor_rotation(u.Rotator(roll=0, pitch=v["pitch"], yaw=v["yaw"]), False)
        c.set_intensity(v["intensity"])
        c.set_light_color(u.LinearColor(*v["colour"], 1))
        if "shadows" in v and name != "SkyLight":
            c.set_cast_shadows(v["shadows"])


def _remember(actors):
    if not os.path.exists(BEFORE):                               # the first run records the way back
        json.dump(_read(actors), open(BEFORE, "w"), indent=1)


def lights():
    actors = _actors()
    _remember(actors)
    _write(actors, layout.LIGHT)
    return _read(actors)


def sky():
    """Pale, slightly warm horizon. Same unlit graph as M_PSh_Sky (setup_psh.fjord_sky) with other colours, in its own asset."""
    actors = _actors()
    _remember(actors)
    E, lib = u.EditorAssetLibrary, u.MaterialEditingLibrary
    m = u.load_asset(SKYMAT) if E.does_asset_exist(SKYMAT) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_PSh_SkyEnv", PS.rstrip("/"), u.Material, u.MaterialFactoryNew())
    m.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    lib.delete_all_material_expressions(m)

    def node(cls, x, y, **props):
        o = lib.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            o.set_editor_property(k, v)
        return o
    view = node(u.MaterialExpressionCameraVectorWS, -1200, 300)
    z = node(u.MaterialExpressionComponentMask, -1000, 300, r=False, g=False, b=True, a=False)
    steep = node(u.MaterialExpressionMultiply, -800, 300, const_b=-1.8)
    height = node(u.MaterialExpressionSaturate, -600, 300)
    blend = node(u.MaterialExpressionLinearInterpolate, -250, 0)
    low = node(u.MaterialExpressionConstant3Vector, -600, -200, constant=u.LinearColor(*layout.SKY["horizon"], 1))
    top = node(u.MaterialExpressionConstant3Vector, -600, 40, constant=u.LinearColor(*layout.SKY["top"], 1))
    for a, b, pin in ((view, z, ""), (z, steep, "A"), (steep, height, ""), (height, blend, "Alpha"), (low, blend, "A"), (top, blend, "B")):
        assert lib.connect_material_expressions(a, "", b, pin)
    assert lib.connect_material_property(blend, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    assert E.save_loaded_asset(m, False)
    s = _skysphere(actors)
    s.modify()
    s.static_mesh_component.set_material(0, m)
    radius = s.get_actor_bounds(False)[1].x
    if radius < layout.SKY["radius"] - 100:                      # the new sea reaches 400 m
        k, f = s.get_actor_scale3d(), layout.SKY["radius"] / radius
        s.set_actor_scale3d(u.Vector(k.x * f, k.y * f, k.z * f))
    return radius


def undo(save=True):
    actors = _actors()
    with u.ScopedEditorTransaction("Undress Polar Shuffle"):
        _clear(actors)
        shown, coloured = _old(actors, False)
        if os.path.exists(BEFORE):
            old = json.load(open(BEFORE))
            _write(actors, old)
            s = _skysphere(actors)
            s.static_mesh_component.set_material(0, u.load_asset(old["SkySphere"]["material"].split(".")[0]))
            s.set_actor_scale3d(u.Vector(*old["SkySphere"]["scale"]))
    if save:
        assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    return dict(shown=shown, coloured=coloured)


GX, GY = 268000, 6500                                       # a clear stretch past Gallery/CastleEnv
GALLERY = dict(SnowFloor=(0, 0, 1), IceFloor=(0, 0, 1), PaintLong=(0, 0, 1), BankEnd=(0, -1675, 1),
               SnowFloorSide=(0, 5400, 1), IceFloorSide=(0, 5400, 1), PaintShort=(0, 3600, 1),
               IceFoot=(-1500, -2500, 1), Drift=(-600, -2700, 1), Cabin=(400, -2700, 1), Skerry=(2000, -2900, 1),
               Shore_L=(-1500, -3600, .2), Shore_R=(-700, -4600, .2), Headland=(900, -4300, .1), Sea=(2600, -4500, .02))    # too big at full size


def gallery():
    """Refresh Gallery/FjordEnv in KitGallery, leaving every other bay alone."""
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert world.get_path_name() == "/Game/BallMania/Art/Stylised/Kit/KitGallery.KitGallery"
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    sub, paths = u.get_editor_subsystem(u.EditorActorSubsystem), _paths()
    _clear(sub)
    for name, (x, y, size) in GALLERY.items():
        a = sub.spawn_actor_from_class(u.StaticMeshActor, u.Vector(GX + x, GY + y, 1500))
        a.static_mesh_component.set_static_mesh(u.load_asset(paths["SM_FjordEnv_" + name]))
        a.set_actor_scale3d(u.Vector(size, size, size))
        a.set_folder_path("Gallery/FjordEnv")
        a.set_editor_property("tags", [u.Name(NEW)])
        a.set_actor_label("FjordEnv_" + name)
    return u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()], False)
