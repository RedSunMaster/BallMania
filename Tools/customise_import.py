"""Import the ball customisation assets and put them in the customise menu (Customise/DA_Looks). First make the files:

    blender --background --python Tools/blender/build_kit.py -- hats_fun hats_fun2 hats_moving hats_moving2 face_extras
    blender --background --python Tools/blender/wear_data.py            (wear.json: menu order, names, how hat parts move)
    blender --background --python Tools/blender/hat_icons.py -- hats_fun hats_fun2 hats_moving hats_moving2 face_extras
    python Tools/ball_patterns.py ; python Tools/ball_faces.py ; python Tools/ball_trails_preview.py icons
    python Tools/mp_test/run.py Tools/ball_trails.py                     (the trail materials, in the editor)

(the first set is in the modules hats and pedestal: only rebuild those if they changed, as every FBX carries the time it was made
and so counts as new)

then, with the editor open and nothing playing, from a terminal:

    python Tools/customise_import.py                 every step, in short calls so the editor can breathe between them
    python Tools/customise_import.py meshes looks    some steps
    python Tools/customise_import.py check           changes nothing: says what is missing or wrong

Steps: icons, patterns, faces, meshes, looks (fills DA_Looks), check. Inside the editor's execute_python the old way still works, in one go:

    exec(open("G:/Documents/Projects/BallMania/Tools/customise_import.py", encoding="utf-8").read()); await import_customise()

Safe to run again. An asset whose source file is the one it was imported from (Unreal keeps the MD5) is not imported or saved again.
DA_Looks only grows: saved looks store indexes, so a choice is found by its asset, new ones go at the end, nothing moves.
Rules: Saved/Customise2/CONTRACT.md, docs/customise.md.
"""
import ast
import hashlib
import json
import os
import sys
import time
try:
    import unreal
except ImportError:
    unreal = None                                           # run from a terminal: see main()

PROJECT = "G:/Documents/Projects/BallMania/"
GAME = "/Game/BallMania/"
KIT = GAME + "Art/Stylised/Kit"
MESH_SRC = PROJECT + "Imports/Meshes/Kit/"
ICON_SRC, ICON_DEST = PROJECT + "Imports/UI/", GAME + "UI/Customise/"          # + Hats, Faces, Extras, Trails
PATTERN_SRC, PATTERN_DEST = PROJECT + "Imports/Textures/Patterns/", GAME + "Art/Stylised/Patterns/"
FACE_SRC, FACE_DEST = PROJECT + "Imports/Textures/Faces/", GAME + "Art/Stylised/Faces/"
TRAIL_DEST = GAME + "Effects/Ball/Trails/M_Trail_"
LOOKS = GAME + "Customise/DA_Looks"
BUDGET = 40.0                                               # seconds a step works before it hands back; the next call goes on from there

# what DA_Looks held before the second set: these indexes are in people's saved looks
OLD_PATTERNS = ["CLASSIC", "PLAIN", "STRIPES", "POLKA DOTS", "BEACH BALL", "CHECKS", "ZIGZAG", "STARS", "SWIRL", "TENNIS", "SPOTS", "HEARTS"]
OLD_HATS = [("Party", "PARTY HAT"), ("TopHat", "TOP HAT"), ("Cap", "CAP"), ("Crown", "CROWN"), ("Beanie", "BEANIE"), ("Cowboy", "COWBOY HAT"),
            ("Chef", "CHEF HAT"), ("Propeller", "PROPELLER"), ("Viking", "VIKING"), ("Cupcake", "CUPCAKE"), ("Flower", "DAISY")]
# menu tab: (assets, names, icons) in DA_Looks. A pattern's tile is drawn from the pattern itself
LISTS = dict(patterns=("Patterns", "PatternNames", None), hats=("Hats", "HatNames", "HatIcons"), faces=("Faces", "FaceNames", "FaceIcons"),
             extras=("Extras", "ExtraNames", "ExtraIcons"), trails=("Trails", "TrailNames", "TrailIcons"))
PART_LISTS = ("PartHat", "PartMesh", "PartPivot", "PartKind", "PartAxis", "PartAmount", "PartSpeed", "PartSlide")


# ---------------------------------------------------------------- what there should be

def _module(name):
    return ast.parse(open(PROJECT + "Tools/" + name, encoding="utf-8").read()).body


def _assigned(body, name):
    return next(n.value for n in body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name)


def pattern_files():
    """[(T_Pattern_NN_Name, MENU NAME)], all of them, from Tools/ball_patterns.py."""
    body = _module("ball_patterns.py")
    files = [e.elts[0].value for e in _assigned(body, "PATTERNS").elts]
    names = OLD_PATTERNS + ast.literal_eval(_assigned(body, "NAMES"))
    assert len(files) == len(names), "ball_patterns.py: PATTERNS and NAMES don't match"
    return [("T_Pattern_%02d_%s" % (i, f), n) for i, (f, n) in enumerate(zip(files, names))]


def face_files():
    """[(Name, MENU NAME)] from Tools/ball_faces.py. The first is index 1: 0 is NO FACE."""
    return [(e.elts[0].value, e.elts[2].value) for e in _assigned(_module("ball_faces.py"), "FACES").elts]


def trail_files():
    """[(Name, MENU NAME)] from Tools/ball_trails.py. The first is index 1: 0 is WIND."""
    return [(n.targets[0].slice.value, n.value.elts[0].value) for n in _module("ball_trails.py")
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and getattr(n.targets[0].value, "id", "") == "TRAILS"]


def wear():
    return json.load(open(MESH_SRC + "wear.json", encoding="utf-8"))


def new_entries():
    """Menu tab -> [(asset, name, icon)] to follow what DA_Looks starts with, in order. Replacement meshes are not in it."""
    w, icon = wear(), lambda kind, n: ICON_DEST + kind + "/" + n
    return dict(patterns=[(PATTERN_DEST + f, n, None) for f, n in pattern_files()[len(OLD_PATTERNS):]],
                hats=[(KIT + "/" + r["mesh"], r["name"], icon("Hats", r["icon"])) for r in w["hats"] if "replaces" not in r],
                faces=[(FACE_DEST + "T_Face_%02d_%s" % (i + 1, f), n, icon("Faces", "T_Face_%s_Icon" % f)) for i, (f, n) in enumerate(face_files())],
                extras=[(KIT + "/" + r["mesh"], r["name"], icon("Extras", r["icon"])) for r in w["extras"]],
                trails=[(TRAIL_DEST + f, n, icon("Trails", "T_Trail_" + f)) for f, n in trail_files()])


def original_entries():
    """List in DA_Looks -> what it started with. The propeller's mesh may be either: the new one is a body for turning blades."""
    kit, icons = [KIT + "/SM_Hat_" + f for f, _ in OLD_HATS], [ICON_DEST + "Hats/T_Hat_" + f for f, _ in OLD_HATS]
    return dict(Patterns=[PATTERN_DEST + f for f, _ in pattern_files()[:len(OLD_PATTERNS)]], PatternNames=OLD_PATTERNS,
                Hats=[None] + kit, HatNames=["NO HAT"] + [n for _, n in OLD_HATS], HatIcons=[None] + icons,
                Faces=[None], FaceNames=["NO FACE"], Extras=[None], ExtraNames=["NO EXTRA"], Trails=[GAME + "Effects/Ball/M_BoostStreaks"], TrailNames=["WIND"])


def texture_jobs(step):
    """[(asset path, source file)] of a texture step."""
    if step == "patterns":
        return [(PATTERN_DEST + f, PATTERN_SRC + f + ".png") for f, _ in pattern_files()]
    new = new_entries()
    if step == "faces":
        return [(a, FACE_SRC + a.rsplit("/", 1)[1] + ".png") for a, _, _ in new["faces"]]
    icons = [ICON_DEST + "Hats/T_Hat_" + f for f, _ in OLD_HATS] + [ICON_DEST + "Trails/T_Trail_Wind"] + [i for v in new.values() for _, _, i in v if i]
    return [(i, ICON_SRC + i[len(ICON_DEST):] + ".png") for i in icons]


def mesh_jobs():
    """[(mesh, its slots or None if build_kit.py hasn't made it)]: the first hats, the station pieces, then everything in wear.json."""
    manifest, w = json.load(open(MESH_SRC + "manifest.json", encoding="utf-8")), wear()
    names = ["SM_Hat_" + f for f, _ in OLD_HATS] + ["SM_Station_Palette", "SM_Customise_Pedestal"] + [r["mesh"] for r in w["hats"] + w["parts"] + w["extras"]]
    return [(n, manifest[n]["slots"] if n in manifest else None) for n in names]


def out_of_date():
    """Files older than the script that makes them: a reminder, not an error (some edits change nothing here)."""
    w, out, when = wear(), [], lambda p: os.path.getmtime(p) if os.path.exists(p) else None
    for r in w["hats"] + w["parts"] + w["extras"]:
        made, files = when(PROJECT + "Tools/blender/assets/%s.py" % r["module"]), [MESH_SRC + r["mesh"] + ".fbx", MESH_SRC + "wear.json"]
        if "icon" in r and "replaces" not in r:
            files.append(ICON_SRC + ("Hats/" if "_Hat_" in r["mesh"] else "Extras/") + r["icon"] + ".png")
        out += [f[len(PROJECT):] + " is older than " + r["module"] + ".py" for f in files if when(f) and when(f) < made and f[len(PROJECT):] + " is older than " + r["module"] + ".py" not in out]
    return out


# ---------------------------------------------------------------- importing (in the editor)

def _path(asset):
    return asset.get_path_name().split(".")[0] if asset else None


def _load(path):
    return unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None


def _unsaved(asset):
    """Changed in memory only, for example because a save was refused last time: it must be saved again."""
    return asset.get_outermost() in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()


def _playing(r, at, jobs):
    """Stops a step when someone has pressed Play since it began: imports and saves fail during play."""
    if not unreal.EditorLevelLibrary.get_pie_worlds(False):
        return False
    r["problems"].append("a play session started: stop it and run this step again")
    r.update(at=at, left=0, stopped=len(jobs) - at)
    return True


def _same_source(path, src):
    """True if the asset was imported from exactly this file."""
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        return False
    tag = unreal.EditorAssetLibrary.find_asset_data(path).get_tag_value("AssetImportData")
    return hashlib.md5(open(src, "rb").read()).hexdigest() in str(tag or "").lower()


def _set(asset, values):
    """Sets only what differs, so an asset that is right stays untouched. True if something changed."""
    todo = {k: v for k, v in values.items() if asset.get_editor_property(k) != v}
    for k, v in todo.items():
        asset.set_editor_property(k, v)
    return bool(todo)


def _texture_settings(step):
    C, G, M, A = unreal.TextureCompressionSettings, unreal.TextureGroup, unreal.TextureMipGenSettings, unreal.TextureAddress
    if step == "patterns":                                  # one channel, linear: M_Ball reads it as a mask and sharpens the soft edge itself
        return dict(compression_settings=C.TC_GRAYSCALE, srgb=False, address_x=A.TA_WRAP, address_y=A.TA_CLAMP)
    if step == "faces":                                     # colour with straight alpha. Mips must be asked for: 1536 x 1024 is not a power of two
        return dict(compression_settings=C.TC_BC7, srgb=True, mip_gen_settings=M.TMGS_SIMPLE_AVERAGE, address_x=A.TA_CLAMP, address_y=A.TA_CLAMP)
    # mips + trilinear: the 256 px icons are drawn at about 70 px (docs/unreal/conventions-and-resources.md#ui-style)
    return dict(compression_settings=C.TC_EDITOR_ICON, lod_group=G.TEXTUREGROUP_UI, mip_gen_settings=M.TMGS_SIMPLE_AVERAGE,
                filter=unreal.TextureFilter.TF_TRILINEAR, never_stream=True)


def _result(step, **more):
    return dict(dict(step=step, imported=[], fixed=[], same=0, at=0, left=0, problems=[]), **more)


def _finish(r, path, asset, imported, changed):
    if not (imported or changed or _unsaved(asset)):
        r["same"] += 1
    elif unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
        r["imported" if imported else "fixed"].append(path.rsplit("/", 1)[1])
    else:
        r["problems"].append("could not be saved: " + path)


def import_textures(step, at=0):
    """One of icons, patterns, faces, from the job numbered at."""
    r, start, jobs, settings = _result(step), time.time(), texture_jobs(step), _texture_settings(step)
    for n in range(at, len(jobs), 6):
        if n > at and time.time() - start > BUDGET:
            r.update(at=n, left=len(jobs) - n)
            break
        if _playing(r, n, jobs):
            break
        tasks = {}
        for path, src in jobs[n:n + 6]:
            if os.path.exists(src) and not _same_source(path, src):
                t = unreal.AssetImportTask()
                for k, v in dict(filename=src, destination_path=path.rsplit("/", 1)[0], destination_name=path.rsplit("/", 1)[1],
                                 automated=True, replace_existing=True, save=False).items():
                    t.set_editor_property(k, v)
                tasks[path] = t
        if tasks:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(list(tasks.values()))
        for path, src in jobs[n:n + 6]:
            tex = _load(path)
            if not os.path.exists(src):
                r["problems"].append("no file: " + src[len(PROJECT):])
            elif not isinstance(tex, unreal.Texture2D) or not _same_source(path, src):
                r["problems"].append("did not import: " + path)
            else:
                _finish(r, path, tex, path in tasks, _set(tex, settings))
    return r


def _dress_mesh(mesh, slots):
    """Kit materials on every slot, no Nanite, no collision (cosmetic: nothing collides with a hat). Returns (changed, problems)."""
    tool, changed, problems, name = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem), False, [], mesh.get_name()
    for i, s in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(s.get_editor_property("material_slot_name"))
        want = _load(slots[slot]) if slot in slots else None
        if not want:
            problems.append("%s slot %s has no material (%s)" % (name, slot, slots.get(slot, "not in manifest.json")))
        elif _path(mesh.get_material(i)) != _path(want):
            mesh.set_material(i, want)
            changed = True
    nanite = tool.get_nanite_settings(mesh)
    if nanite.enabled:
        nanite.enabled = False
        tool.set_nanite_settings(mesh, nanite, True)
        changed = True
    if tool.get_simple_collision_count(mesh) + tool.get_convex_collision_count(mesh):
        tool.remove_collisions(mesh)
        changed = True
    body, flag = mesh.get_editor_property("body_setup"), unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX
    if body and body.get_editor_property("collision_trace_flag") != flag:
        body.set_editor_property("collision_trace_flag", flag)
        changed = True
    return changed, problems


async def import_meshes(at=0):
    r, start, jobs = _result("meshes"), time.time(), mesh_jobs()
    for n, (name, slots) in enumerate(jobs[at:], at):
        if n > at and time.time() - start > BUDGET:
            r.update(at=n, left=len(jobs) - n)
            break
        if _playing(r, n, jobs):
            break
        path, src = KIT + "/" + name, MESH_SRC + name + ".fbx"
        if slots is None or not os.path.exists(src):
            r["problems"].append("not built, run build_kit.py: " + name)
            continue
        old = _load(path)                                   # an import during play can leave a mesh with the right MD5 and nothing in it
        fresh = not _same_source(path, src) or not isinstance(old, unreal.StaticMesh) or not old.get_num_sections(0)
        if fresh:
            try:
                await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name, sourceFile=src, bImportMaterials=False,
                                bImportTextures=False, bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
            except Exception as e:
                r["problems"].append("%s: %s" % (name, str(e)[:200]))
                continue
        mesh = _load(path)
        if not isinstance(mesh, unreal.StaticMesh) or not mesh.get_num_sections(0) or not _same_source(path, src):
            r["problems"].append("did not import: " + path)      # no sections: a play session started during the import
            continue
        changed, problems = _dress_mesh(mesh, slots)
        r["problems"] += problems
        _finish(r, path, mesh, fresh, changed)
    return r


# ---------------------------------------------------------------- DA_Looks

def _plain(v):
    """A list entry as something to compare and print."""
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return round(v, 4)
    return tuple(round(c, 4) for c in (v.x, v.y, v.z)) if isinstance(v, unreal.Vector) else _path(v)


def _read(looks):
    return {k: list(looks.get_editor_property(k)) for k in [k for v in LISTS.values() for k in v if k] + list(PART_LISTS)}


def _verify(now, before=None):
    """The rules that keep saved looks right. before: what the lists held before this run."""
    for lists in list(LISTS.values()) + [PART_LISTS]:
        sizes = {k: len(now[k]) for k in lists if k}
        assert len(set(sizes.values())) == 1, "lists of different lengths: %s" % sizes
    old, new = KIT + "/SM_Hat_Propeller", KIT + "/SM_Hat_PropellerBody"
    same = lambda a, b: a == b or {a, b} == {old, new}
    for k, want in original_entries().items():
        got = [_plain(v) for v in now[k][:len(want)]]
        assert len(got) == len(want) and all(map(same, got, want)), "the first entries of %s have changed: %s" % (k, got)
    for things, names, _ in LISTS.values():
        for k in (things, names):
            v = [_plain(x) for x in now[k]]
            assert len(set(v)) == len(v), "%s has an entry twice: %s" % (k, sorted(str(x) for x in v if v.count(x) > 1))
            if before:
                assert k == names or all(map(same, v, map(_plain, before[k]))), "entries of %s moved" % k
        assert None not in now[things][1:], "%s has an empty entry" % things
    assert all(0 < h < len(now["Hats"]) for h in now["PartHat"]), "a hat part has no hat"
    assert all(now["PartHat"].count(h) <= 3 for h in now["PartHat"]), "a hat has more than 3 parts"


def _part_rows(now, problems):
    """PART_LISTS as rows, with the parts of wear.json up to date: known ones where they are, new ones after them, dropped ones out."""
    V, want, hats = unreal.Vector, {}, [_plain(h) for h in now["Hats"]]
    for p in wear()["parts"]:
        mesh = _ready(KIT + "/" + p["mesh"])
        if not mesh:
            problems.append("hat part is not imported or not saved: " + p["mesh"])
            return None
        want[_path(mesh)] = [hats.index(KIT + "/" + p["hat"]), mesh, V(*p["pivot"]), p["kind"], V(*p["axis"]), p["amount"], p["speed"], p["slide"]]
    rows = []
    for row in zip(*[now[k] for k in PART_LISTS]):
        path = _plain(row[1])
        if path in want:
            rows.append(want.pop(path))
        elif not (path or "").startswith(KIT + "/SM_HatPart_"):
            rows.append(list(row))                          # somebody else's: leave it
    return rows + list(want.values())


def _ready(path):
    """An asset fit for the menu: there, not an empty mesh, and saved, or DA_Looks could point at something that isn't on disk."""
    a = _load(path)
    return None if not a or _unsaved(a) or (isinstance(a, unreal.StaticMesh) and not a.get_num_sections(0)) else a


def fill_looks():
    """Adds what is imported to DA_Looks. A tab with anything missing is left alone, so nothing can take another's index."""
    r, looks = _result("looks", added={}), unreal.load_asset(LOOKS)
    before = _read(looks)
    _verify(before)
    now = {k: list(v) for k, v in before.items()}
    for tab, entries in new_entries().items():
        things, names, icons = LISTS[tab]
        found = [(_ready(a), n, _ready(i) if i else None) for a, n, i in entries]
        missing = [p for e, f in zip(entries, found) for p, o in ((e[0], f[0]), (e[2], f[2])) if p and not o]
        if tab == "hats":
            swaps = [(KIT + "/" + h["replaces"], KIT + "/" + h["mesh"]) for h in wear()["hats"] if "replaces" in h]
            missing += [b for _, b in swaps if not _ready(b)]
        if missing:
            r["problems"].append("%s left as they are, not imported or not saved: %s" % (tab, ", ".join(m.rsplit("/", 1)[1] for m in missing)))
            continue
        if tab == "hats":
            for a, b in swaps:
                have = [_plain(h) for h in now[things]]
                assert (a in have) != (b in have), "%s should be in Hats once, or its replacement" % a
                now[things][have.index(a if a in have else b)] = _load(b)
        if tab == "trails" and now[icons][0] is None:       # WIND started without a picture
            now[icons][0] = _load(ICON_DEST + "Trails/T_Trail_Wind")
        have = [_plain(v) for v in now[things]]
        for asset, name, icon in found:
            if _path(asset) in have:                        # known: only its name or picture can change
                i = have.index(_path(asset))
                now[names][i] = name
                if icons:
                    now[icons][i] = icon
            else:
                now[things].append(asset)
                now[names].append(name)
                if icons:
                    now[icons].append(icon)
                r["added"].setdefault(tab, []).append(name)
        if tab == "hats":
            rows = _part_rows(now, r["problems"])
            if rows is None:                                # a hat without its moving part would look broken
                now.update({k: list(before[k]) for k in LISTS["hats"]})
                r["added"].pop("hats", None)
            else:
                now.update({k: [row[i] for row in rows] for i, k in enumerate(PART_LISTS)})
    _verify(now, before)
    plain = {k: [_plain(x) for x in v] for k, v in now.items()}
    changed = [k for k in now if plain[k] != [_plain(x) for x in before[k]]]
    for k in changed:
        looks.set_editor_property(k, now[k])
    after = {k: [_plain(x) for x in v] for k, v in _read(looks).items()}
    if after != plain:                                      # put it back: nothing has been saved yet
        for k in changed:
            looks.set_editor_property(k, before[k])
        raise AssertionError("DA_Looks did not keep: %s" % [k for k in plain if after[k] != plain[k]])
    save = bool(changed) or _unsaved(looks)
    if save and not unreal.EditorAssetLibrary.save_loaded_asset(looks, False):
        r["problems"].append("could not be saved: " + LOOKS)
        save = False
    r.update(changed=changed, saved=save, counts={k: len(v) for k, v in now.items() if k in ("PartMesh",) or k in [x[0] for x in LISTS.values()]})
    return r


def check():
    """Looks at everything and changes nothing."""
    r, new = _result("check", notes=out_of_date()), new_entries()
    for step in ("icons", "patterns", "faces"):
        want = _texture_settings(step)
        for path, src in texture_jobs(step):
            tex = _load(path)
            if not isinstance(tex, unreal.Texture2D):
                r["problems"].append("texture missing: " + path)
                continue
            off = [k for k, v in want.items() if tex.get_editor_property(k) != v]
            if off:
                r["problems"].append("%s has the wrong %s" % (path, ", ".join(off)))
            if step == "faces" and (tex.blueprint_get_size_x(), tex.blueprint_get_size_y()) != (1536, 1024):
                r["problems"].append("%s is not 1536 x 1024" % path)
            if not os.path.exists(src) or not _same_source(path, src):
                r["problems"].append("its file is gone or newer: " + path)
            r["same"] += 1
    built = {p["mesh"]: p["slots"] for v in wear().values() for p in v}
    for name, slots in mesh_jobs():
        mesh, src = _load(KIT + "/" + name), MESH_SRC + name + ".fbx"
        if slots is not None and built.get(name, slots) != slots:
            r["problems"].append("built before its slots changed, run build_kit.py: " + name)
        if not isinstance(mesh, unreal.StaticMesh) or not mesh.get_num_sections(0):
            r["problems"].append("mesh missing or empty: " + name)
            continue
        for i, s in enumerate(mesh.get_editor_property("static_materials")):
            slot, on = str(s.get_editor_property("material_slot_name")), _path(mesh.get_material(i))
            if not on or not on.startswith(GAME) or on != (slots or {}).get(slot, on):
                r["problems"].append("%s slot %s has the wrong material: %s" % (name, slot, on))
        if not os.path.exists(src) or not _same_source(KIT + "/" + name, src):
            r["problems"].append("its file is gone or newer: " + name)
        r["same"] += 1
    r["problems"] += ["trail material missing, run Tools/ball_trails.py: " + a for a, _, _ in new["trails"] if not isinstance(_load(a), unreal.MaterialInterface)]
    now = _read(unreal.load_asset(LOOKS))
    try:
        _verify(now)
    except AssertionError as e:
        r["problems"].append(str(e))
    for tab, entries in new.items():
        things, names, icons = LISTS[tab]
        have, start = [_plain(v) for v in now[things]], len(original_entries()[things])
        want = [a for a, _, _ in entries]
        r["problems"] += ["not in the menu: " + a for a in want if a not in have]
        r["problems"] += ["in the menu but no longer made (don't delete it, saved looks count on its index): %s %s" % (i, have[i]) for i in range(start, len(have)) if have[i] not in want]
        if set(have[start:]) == set(want) and have[start:] != want:
            r["notes"].append("%s are in another order than their script's: fine, they were added at different times" % tab)
        if icons:
            r["problems"] += ["no icon: " + n for n, i in zip(now[names][1:], now[icons][1:]) if not i]
    hats = [_plain(h) for h in now["Hats"]]
    rows = {_plain(m): i for i, m in enumerate(now["PartMesh"])}
    for p in wear()["parts"]:
        i = rows.get(KIT + "/" + p["mesh"])
        want = [KIT + "/" + p["hat"]] + [_plain(p[k]) if not isinstance(p[k], list) else tuple(round(c, 4) for c in p[k]) for k in ("pivot", "kind", "axis", "amount", "speed", "slide")]
        got = None if i is None else [hats[now["PartHat"][i]]] + [_plain(now[k][i]) for k in PART_LISTS if k not in ("PartHat", "PartMesh")]
        if got != want:
            r["problems"].append("hat part is not as in wear.json: %s %s" % (p["mesh"], got))
    mine = [_path(_load(a)) for a in [x for x, _ in texture_jobs("icons") + texture_jobs("patterns") + texture_jobs("faces")] + [KIT + "/" + n for n, _ in mesh_jobs()] + [LOOKS]]
    r["problems"] += ["not saved: " + d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name() in mine]
    r["counts"] = {k: len(now[k]) for k in [v[0] for v in LISTS.values()] + ["PartMesh"]}
    return r


STEPS = ("icons", "patterns", "faces", "meshes", "looks", "check")


async def step(name, at=0):
    """One call's worth of a step. `left` above 0: call it again with the `at` it returned."""
    assert not unreal.EditorLevelLibrary.get_pie_worlds(False), "stop PIE first"
    if name == "meshes":
        return await import_meshes(at)
    return import_textures(name, at) if name in ("icons", "patterns", "faces") else dict(looks=fill_looks, check=check)[name]()


async def import_customise(*steps):
    """Every step in one call. Blocks the editor for minutes the first time: from a terminal, use main()."""
    out = []
    for name in steps or STEPS:
        out.append(await step(name))
        while out[-1]["left"]:
            out.append(await step(name, out[-1]["at"]))
    return out


# ---------------------------------------------------------------- from a terminal

def call(name, at=0):
    """Runs one step in the open editor and returns its result."""
    sys.path.insert(0, PROJECT + "Tools/mp_test")
    import run
    if "Mcp-Session-Id" not in run.HEAD:
        run.rpc("initialize", protocolVersion="2025-03-26", capabilities={}, clientInfo=dict(name="customise_import", version="1"))
    src = 'import json\nexec(open("%sTools/customise_import.py", encoding="utf-8").read())\njson.dumps(await step("%s", %d))' % (PROJECT, name, at)
    for _ in range(60):
        r = run.rpc("tools/call", name="call_tool", arguments=dict(toolset_name="editor_toolset.toolsets.python_scripting.PythonScriptingTools",
                    tool_name="execute_python", arguments=dict(script=dict(language="Python", content=src))))
        text = r.get("result", {}).get("content", [{}])[0].get("text", json.dumps(r))
        if not text.startswith("Not run: the Unreal Editor is running a slow task"):
            break                                           # refused without doing anything while the last import is still being built: ask again
        time.sleep(3)
    try:
        value = json.loads(text)["returnValue"]
        return json.loads(value) if isinstance(value, str) else value
    except (ValueError, KeyError, TypeError):
        raise SystemExit("%s failed in the editor:\n%s" % (name, text[:4000]))


def main(steps, call=call):
    assert set(steps) <= set(STEPS), "steps are %s" % ", ".join(STEPS)
    problems = []
    for name in steps or STEPS:
        at, left = 0, 1
        while left:
            start, r = time.time(), call(name, at)
            at, left = r["at"], r["left"]
            print("%-9s %5.1f s  %d imported, %d set right, %d as they were%s%s" % (name, time.time() - start, len(r["imported"]), len(r["fixed"]), r["same"],
                  ", %d to go" % left if left else "", "".join("  %s: %s" % (k, r[k]) for k in ("added", "saved", "counts") if k in r)))
            for n in r.get("notes", []):
                print("    note:", n)
            for p in r["problems"]:
                print("    PROBLEM:", p)
            problems += r["problems"]
    print("%d problems" % len(problems))
    return 1 if problems else 0


if unreal is None and __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
