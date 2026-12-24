"""Writes Imports/Meshes/Kit/wear.json: what Tools/customise_import.py puts in DA_Looks for the new hats, their moving parts and the extras.

    "G:/Programs/Blender/blender.exe" --background --python Tools/blender/wear_data.py

Run it again whenever ASSETS, NAMES, PARTS or MOTION change in one of MODULES. It builds no meshes. Nothing is written if a check fails.
  hats, extras   menu order: mesh, name, icon, module, slots. `replaces` = swap that mesh where it already is in the menu, don't append
  parts          one row per moving part, already in Unreal's axes and units (cm, degrees, y mirrored), so the importer copies it as it is
Rules for the modules: Saved/Customise2/CONTRACT.md. Unreal reads the rows in Tools/customise_wear/BP_BallWear.bp.
"""
import sys, os, json, math, importlib, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import kit_lib as K

MODULES = ["hats_fun", "hats_fun2", "hats_moving", "hats_moving2", "face_extras"]      # menu order: only ever add at the end
KINDS = ["SPIN", "SWAY", "FLAP", "BOB", "POP"]                                         # the number is BP_LookCatalog.PartKind
REPLACES = {"SM_Hat_PropellerBody": "SM_Hat_Propeller"}
OUT = os.path.join(K.FBX_DIR, "wear.json")
bad = []


def check(ok, *what):
    if not ok:
        bad.append(" ".join(map(str, what)))
    return ok


def vec(v, scale=1.0, places=4):
    return [round(c * scale, places) + 0.0 for c in v]                                 # + 0.0 turns -0.0 into 0.0


def part_row(hat, part, pivot, m, asset, module):
    """Blender is right-handed and Unreal left-handed, with y mirrored between them: a place or a slide direction flips its y,
    and a turn, whose sense flips too, is the same angle about the opposite of the mirrored axis."""
    kind, slide = m["kind"], bool(m.get("slide", False))
    x, y, z = m["axis"]
    n = math.sqrt(x * x + y * y + z * z)
    check(kind in KINDS, part, "has an unknown kind", kind)
    check(kind == "SWAY" or abs(n - 1) < .02, part, "axis is not a unit vector", m["axis"])
    check(not slide or kind == "POP", part, "slide is only for POP")
    check(kind == "SPIN" or m["amount"], part, "has no amount")
    check(m["speed"] > 0, part, "has no speed")
    slides = kind == "BOB" or slide
    check(abs(m["amount"]) < (.3 if slides else 400), part, "amount", m["amount"], "looks like the wrong unit")
    axis = (0, 0, 0) if kind == "SWAY" or not n else vec((x / n, -y / n, z / n) if slides else (-x / n, y / n, -z / n), places=6)
    return dict(hat=hat, mesh=part, module=module, pivot=vec((pivot[0], -pivot[1], pivot[2]), 100), kind=KINDS.index(kind) if kind in KINDS else -1,
                kind_name=kind, axis=list(axis), amount=0.0 if kind == "SPIN" else round(m["amount"] * (100 if slides else 1), 4),
                speed=float(m["speed"]), slide=slide, slots=asset.slots)


def main():
    out, names = dict(hats=[], extras=[], parts=[]), {}
    for module in MODULES:
        mod = importlib.import_module(module)
        by, parts, motion = {a.name: a for a in mod.ASSETS}, getattr(mod, "PARTS", {}), getattr(mod, "MOTION", {})
        check(len(by) == len(mod.ASSETS), module, "has two assets with one name")
        for name, a in by.items():
            check(1 <= len(a.slots) <= 6, name, "has", len(a.slots), "slots")
            for slot, path in a.slots.items():
                file = os.path.join(K.ROOT, "Content", *path.split("/")[2:]) + ".uasset"
                check(os.path.exists(file), name, "slot", slot, "wants a material that does not exist:", path)
            kind = name.split("_")[1]
            if kind == "HatPart":
                check(sum(p[0] == name for v in parts.values() for p in v) == 1, name, "is not on exactly one hat in PARTS")
                continue
            if not check(kind in ("Hat", "Extra"), name, "is not a hat, a hat part or an extra"):
                continue
            label = getattr(mod, "NAMES", {}).get(name, "")
            check(label and label == label.upper() and len(label) <= 14, name, "needs a menu name in capitals, at most 14 characters:", repr(label))
            check(label not in names, name, "has the same menu name as", names.get(label))
            names[label] = name
            row = dict(mesh=name, name=label, icon=name.replace("SM_", "T_", 1), module=module, slots=a.slots)
            if name in REPLACES:
                row["replaces"] = REPLACES[name]
            out["hats" if kind == "Hat" else "extras"].append(row)
            worn = [a] + [by[p[0]] for p in parts.get(name, []) if p[0] in by]
            check(any("Tint" in w.slots for w in worn), name, "has no Tint slot, on itself or a part")
            check(len(parts.get(name, [])) <= 3, name, "has more than 3 parts")
            for part, pivot, _ in parts.get(name, []):                                 # the third value is only the preview's pose
                if check(part in by and part in motion, part, "of", name, "needs an entry in ASSETS and in MOTION"):
                    out["parts"].append(part_row(name, part, pivot, motion[part], by[part], module))
        check(set(parts) <= set(by), module, "PARTS names a hat that is not in ASSETS:", set(parts) - set(by))
        check(set(motion) <= set(by), module, "MOTION names a part that is not in ASSETS:", set(motion) - set(by))
    for b in bad:
        print("WEAR DATA PROBLEM:", b)
    if bad:
        print("wear.json NOT written:", len(bad), "problems")
        return 1
    with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    os.replace(OUT + ".tmp", OUT)
    print("wrote", OUT, {k: len(v) for k, v in out.items()})
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception:                                                                   # Blender itself would still exit with 0
        traceback.print_exc()
        code = 1
    sys.stdout.flush()
    os._exit(code)
