"""At a showdown's map change a player state is being destroyed for a few frames and still passes a cast. The roll-off keys and the results
screen read it all the same (about 75 "pending kill" errors on a slow computer). Three IsValid checks, nothing else.

These are shared parents, so no event is written back as text (the reader can misprint an if with an elif, see
docs/unreal/editor-scripting.md). Single nodes are added and single links moved, then every other pin is compared with the start.

    python Tools/hud/games/shared_isvalid.py            look only
    ... --apply     add the checks in memory, compare, compile; puts nothing on disk
    ... --t3d DIR   export both graphs from memory, for rawlinks.py
    ... --children  compile every child controller
    ... --save      save the two parents by name (no other editor open)
Before: Saved/HUD/before-games/shared-isvalid"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "board"))
import mcp

PC, HUD = "/Game/BallMania/Minigames/Core/BP_Minigame_PC", "/Game/BallMania/UI/WBP_MinigameHUD"
OUT, IN = "EGPD_Output", "EGPD_Input"


def do(tool, **a):
    r = mcp.call("BlueprintToolsets.BlueprintToolset", tool, **a)
    if not isinstance(r, dict) or "returnValue" not in r and r.get("error"):
        if r not in ("", None, "null") and "rror" in str(r):
            raise SystemExit("%s: %s" % (tool, str(r)[:600]))
    return r.get("returnValue", r) if isinstance(r, dict) else r


def graph(path):
    return do("GetGraph", blueprint=dict(refPath=path + "." + path.split("/")[-1]), graphName="EventGraph")


def key(pin):
    return pin["node"]["refPath"].split(".")[-1], pin["indexId"], pin["direction"]


class Event:
    """One event's nodes and links as the editor holds them"""

    def __init__(self, path, name):
        self.g = graph(path)
        hit = [n for n in do("FindNodes", graph=self.g, title=name, bEntryPointsOnly=True)]
        info = [i for i in do("GetNodeInfos", nodes=hit) if i["reference"].split("|")[-1] == name]
        assert len(info) == 1, (name, len(info))
        self.root = info[0]["node"]
        self.nodes = {n["node"]["refPath"].split(".")[-1]: n for n in do("GetConnectedSubgraph", node=self.root)}
        self.links = set()
        for n in self.nodes.values():
            for p in n["outputPins"]:
                self.links |= {(key(p["pinId"]), key(q)) for q in p["connectedPins"]}

    def pin(self, node, name, side):
        n = self.nodes[node] if isinstance(node, str) else node
        p = [p for p in n["inputPins" if side == IN else "outputPins"] if p["name"].lower().replace(" ", "") == name.lower().replace(" ", "")]
        assert len(p) == 1, (name, [p["name"] for p in n["inputPins"] + n["outputPins"]])
        return p[0]

    def after(self, pin):
        assert len(pin["connectedPins"]) == 1, pin
        return pin["connectedPins"][0]


def node(ev, ref, near, dx, dy):
    at = ev.nodes[near]["position"]
    n = do("CreateNode", graph=ev.g, reference=ref, pos=dict(x=at["x"] + dx, y=at["y"] + dy))
    return do("GetNodeInfos", nodes=[n])[0]


def link(a, b, on=True):
    do("ConnectPins" if on else "DisconnectPins", outputPin=a, inputPin=b)


def compare(name, was, now, cut, new):
    gone, come = was.links - now.links, now.links - was.links
    ok = gone == cut and all(a[0] in new or b[0] in new for a, b in come) and set(now.nodes) - set(was.nodes) == new and not set(was.nodes) - set(now.nodes)
    print("%s: %d nodes, %d links before; %d nodes, %d links now. %s" % (name, len(was.nodes), len(was.links), len(now.nodes), len(now.links), "as meant" if ok else "NOT AS MEANT"))
    for w, s in (("  link removed", gone), ("  link added", come)):
        for a, b in sorted(s):
            print(w, "%s.%d -> %s.%d" % (a[0], a[1], b[0], b[1]))
    return ok


def by_condition(path, name, apply):
    """the branch that asks 'did the cast work' asks 'is what it gave valid' instead"""
    ev = Event(path, name)
    hit = [(n, p) for n, v in ev.nodes.items() if "K2Node_DynamicCast" in n for p in v["outputPins"] if p["name"] == "bSuccess" and p["connectedPins"]]
    assert len(hit) == 1 and "K2Node_IfThenElse" in ev.after(hit[0][1])["node"]["refPath"], (name, "already done, or not the graph expected", len(hit))
    cast, ok = hit[0]
    branch = ev.after(ok)
    print(name, cast, "bSuccess ->", key(branch))
    if not apply:
        return True
    out = [p for p in ev.nodes[cast]["outputPins"] if p["name"].startswith("As")]
    assert len(out) == 1
    v = node(ev, "KismetSystemLibrary.IsValid", cast, 40, 110)
    link(ok["pinId"], branch, False)
    link(out[0]["pinId"], ev.pin(v, "Object", IN)["pinId"])
    link(ev.pin(v, "ReturnValue", OUT)["pinId"], branch)
    return compare(name, ev, Event(path, name), {(key(ok["pinId"]), key(branch))}, {v["node"]["refPath"].split(".")[-1]})


def round_call(path, name, call, arg, apply):
    """a branch in front of one call: not valid goes straight on to what follows it"""
    ev = Event(path, name)
    hit = [n for n, v in ev.nodes.items() if v["reference"] == "self." + call]
    assert len(hit) == 1, (name, call, len(hit))
    enter, leave = ev.pin(hit[0], "execute", IN), ev.pin(hit[0], "then", OUT)
    before, rest = ev.after(enter), ev.after(leave)
    assert "K2Node_IfThenElse" in before["node"]["refPath"]
    assert not ev.nodes[before["node"]["refPath"].split(".")[-1]]["inputPins"][1]["connectedPins"][0]["node"]["refPath"].split(".")[-1].startswith("K2Node_CallFunction"), (name, "already done?")
    print(name, key(before), "->", hit[0], "->", key(rest))
    if not apply:
        return True
    b, v = node(ev, find(ev, "Branch"), hit[0], -230, 180), node(ev, "KismetSystemLibrary.IsValid", hit[0], -420, 300)
    source = ev.pin(ev.root["refPath"].split(".")[-1], arg, OUT)["pinId"]
    link(before, enter["pinId"], False)
    link(before, ev.pin(b, "execute", IN)["pinId"])
    link(source, ev.pin(v, "Object", IN)["pinId"])
    link(ev.pin(v, "ReturnValue", OUT)["pinId"], ev.pin(b, "Condition", IN)["pinId"])
    link([p for p in b["outputPins"] if p["name"].lower() in ("then", "true")][0]["pinId"], enter["pinId"])
    link([p for p in b["outputPins"] if p["name"].lower() in ("else", "false")][0]["pinId"], rest)
    return compare(name, ev, Event(path, name), {(key(before), key(enter["pinId"]))}, {x["node"]["refPath"].split(".")[-1] for x in (b, v)})


def find(ev, title):
    r = [x["reference"] for x in do("FindNodeReferences", graph=ev.g, query=title) if x["paletteName"] == title]
    assert r, title
    return r[0]


def main():
    a = sys.argv
    if "--children" in a:
        return children()
    if "--t3d" in a:
        return t3d(a[a.index("--t3d") + 1])
    if "--save" in a:
        return print(mcp.py("import unreal as u\nstr([(p, u.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)) for p in %r])" % [PC, HUD]))
    go = "--apply" in a
    ok = [by_condition(PC, "RollOffKeys", go), by_condition(HUD, "UpdatePhase2Text", go), round_call(HUD, "DrawOneRow", "FillRowAt", "PS", go)]
    if go and all(ok):
        for p in (PC, HUD):
            print("compile", p, json.dumps(do("CompileBlueprint", blueprint=dict(refPath=p + "." + p.split("/")[-1])))[:300])
    print("all as meant" if all(ok) else "STOP: restart the editor without saving")


def t3d(out):
    os.makedirs(out, exist_ok=True)
    print(mcp.py("""import unreal as u
o=[]
for p in %r:
    t=u.AssetExportTask(); t.object=u.load_asset(p); t.exporter=u.ObjectExporterT3D(); t.filename='%s/'+p.split('/')[-1]+'.t3d'; t.automated=True; t.prompt=False; t.replace_identical=True
    o.append((p,u.Exporter.run_asset_export_task(t)))
str(o)""" % ([PC, HUD], out)))


def children():
    print(mcp.py("""import unreal as u
base = u.EditorAssetLibrary.load_blueprint_class('%s')
bad, n = [], []
for a in u.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/BallMania', True):
    if str(a.asset_class_path.asset_name) != 'Blueprint' or not str(a.asset_name).endswith('_PC'): continue
    b = a.get_asset()
    if not b.generated_class() or not isinstance(u.get_default_object(b.generated_class()), type(u.get_default_object(base))): continue
    u.BlueprintEditorLibrary.compile_blueprint(b)
    n.append(str(a.asset_name))
    if not b.generated_class(): bad.append(str(a.asset_name))
str(dict(compiled=len(n), names=n, bad=bad, dirty=[str(p.get_name()) for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()]))""" % PC))


if __name__ == "__main__":
    main()
