"""Offline check of the Hey Presto import and map scripts (plain Python, no editor or Blender)."""
import ast, json, math, os, re, sys
ROOT = "G:/Documents/Projects/BallMania/"
bad = []
def ok(c, m):
    if not c: bad.append(m)
for f in ("hey_presto_dress", "hey_presto_set_import", "hey_presto_set", "hey_presto_lights"):
    ast.parse(open(ROOT + "Tools/%s.py" % f, encoding="utf-8").read())
ns = {}
exec(open(ROOT + "Tools/hey_presto_dress.py", encoding="utf-8").read(), ns)
man = json.load(open(ROOT + "Imports/Meshes/Kit/manifest.json"))
new = {k for k, v in man.items() if v.get("module") in ("presto_stage", "presto_house")}
colours = set()
for m in ("presto_stage", "presto_house"):
    for n in ast.parse(open(ROOT + "Tools/blender/assets/%s.py" % m, encoding="utf-8").read()).body:
        if isinstance(n, ast.Assign) and n.targets[0].id == "EXTRA_COLOURS" if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else False:
            colours |= set(ast.literal_eval(n.value))
def on_disk(p): return os.path.exists(ROOT + "Content/" + p[6:] + ".uasset")
base = ns["layout"]()
used = set()
for wings in (False, True):
    lay = dict(base, use_wings=wings)
    P = ns["plan"](lay)
    for p in P["pieces"]:
        used.add(p["mesh"])
        path = ns["asset"](p["mesh"])
        ok(p["mesh"] in new or on_disk(path), "no mesh " + path)
        ok(p["group"] != "Rules", "group")
        for slot, c in (p["mats"] or {}).items():
            ok(slot in man[p["mesh"]]["slots"], "%s has no slot %s" % (p["mesh"], slot))
            ok(c in colours, "no colour " + c)
    key = "wings" if wings else "normal"
    poly = lay["playing_area"][key]["outline"]
    cx, cy = 0, -150
    for w in P["walls"]:
        # the inner face must look at the stage, and the cube must not reach in past it
        a = math.radians(w["yaw"]); t = w["size"][1]
        n = (math.sin(a), -math.cos(a))
        ok((w["x"] - cx) * n[0] + (w["y"] - cy) * n[1] > 0, "wall %s faces the wrong way" % w["name"])
        if wings and w["tag"] == "NoExtensionWall": continue
        for x, y in poly:
            d = (x - w["x"]) * n[0] + (y - w["y"]) * n[1] + t / 2
            s = abs((x - w["x"]) * math.cos(a) + (y - w["y"]) * math.sin(a))
            ok(d <= 1 or s > w["size"][0] / 2, "wall %s covers %s" % (w["name"], (x, y)))
    lim = lay["tank"]["bounds"]
    f = P["fall"]
    ok(f["min"][0] < -1500 and f["max"][0] > 1500 and f["min"][1] < -1000 and f["max"][1] > 700, "fall zone too small")
    ok(f["max"][2] + ns["BALL"] == lay["tank"]["fall_z"] == lay["trapdoors"]["fall_z"], "fall height")
    ok(len(P["starts"]) == len(P["returns"]) == 12, "starts")
    ok(all(l["kind"] in ("spot", "point") and l["inner"] <= l["outer"] < 80 for l in P["lights"]), "lights")
    ok(len({l["name"] for l in P["lights"]}) == len(P["lights"]), "light names")
    print(key, "pieces", len(P["pieces"]), "walls", len(P["walls"]), "lights", len(P["lights"]), "with shadows", sum(l["shadow"] for l in P["lights"]))
src = open(ROOT + "Tools/hey_presto_set_import.py", encoding="utf-8").read()
gal = {"SM_Presto_" + k for k in re.findall(r'\("(\w+)", -?\d+, -?\d+, -?\d+, 1\)', src)}
ok(gal == new - {"SM_Presto_Shell"}, "gallery differs: %s" % (gal ^ new))
ok(new <= used | set(), "never placed: %s" % (new - used))
slots = {v for k in new for v in man[k]["slots"].values()}
ok(all(v.rsplit("MI_Kit_", 1)[-1] in colours or v.endswith("M_HP_LampGlow") for v in slots), "slot material not made by the import")
for k in new: ok(os.path.exists(ROOT + "Imports/Meshes/Kit/" + man[k]["fbx"]), "no fbx " + k)
for p in re.findall(r'"(/Game/[\w/]+)"', open(ROOT + "Tools/hey_presto_dress.py").read()):
    ok(on_disk(p) or p.endswith("HeyPresto/HeyPresto") or os.path.isdir(ROOT + "Content/" + p[6:]), "no asset " + p)
print("colours", len(colours), "meshes", len(new)); print("\n".join(bad) or "ALL SCRIPT CHECKS PASS")
sys.exit(bool(bad))
