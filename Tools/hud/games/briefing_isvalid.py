"""At a map change the briefing (WBP_Briefing.DrawFoot) and the ready check (WBP_Ready's Tick) draw once more after the player's state is destroyed.
A destroyed state still passes their cast, so reading bReady logs one error each. One IsValid check each, nothing else.

Shared by every minigame: no event is written back as text. One node is added and links moved, then every node and link is compared with the start.
UE_MCP_URL set, not playing; for --apply and --save every OTHER editor must be closed.

    python Tools/hud/games/briefing_isvalid.py             look only
    ... --rehearse   the whole fix and compile on copies in memory (/Game/BallMania/Dev/IsValidRehearsal), never saved
    ... --apply      backup, fix in memory, compare, compile; puts nothing on disk. If it stops: close the editor without saving
    ... --save       save the two widgets by name
Before, and the exports compared: Saved/HUD/before-briefing-isvalid"""
import os, shutil, subprocess, sys
import shared_isvalid as si
from shared_isvalid import IN, OUT, Event, by_condition, compare, do, key, link, mcp, node

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BACK = ROOT + "/Saved/HUD/before-briefing-isvalid"
BRIEF, READY = "/Game/BallMania/UI/WBP_Briefing", "/Game/BallMania/Lobby/WBP_Ready"
TRY = "/Game/BallMania/Dev/IsValidRehearsal/"
MACRO = "/Engine/EditorBlueprintResources/StandardMacros.IsValid"


class Tick(Event):
    """The event holding this node, found by the node"""
    def __init__(self, path, has):
        self.g = si.graph(path)
        hit = [n for n in do("FindNodes", graph=self.g, title="") if n["refPath"].split(".")[-1] == has]
        assert len(hit) == 1, (path, has, "not the graph expected")
        self.root = hit[0]
        self.nodes = {n["node"]["refPath"].split(".")[-1]: n for n in do("GetConnectedSubgraph", node=self.root)}
        self.links = {(key(p["pinId"]), key(q)) for n in self.nodes.values() for p in n["outputPins"] for q in p["connectedPins"]}


def by_exec(path, cast, apply):
    """what runs once the cast worked runs once what it gave is valid too"""
    ev = Tick(path, cast)
    then = [p for p in ev.nodes[cast]["outputPins"] if p["name"].lower() == "then"][0]
    given = [p for p in ev.nodes[cast]["outputPins"] if p["name"].startswith("As")]
    follow = ev.after(then)
    aim = ev.nodes[follow["node"]["refPath"].split(".")[-1]]
    assert len(given) == 1 and aim["reference"].endswith("SetLine"), ("already done, or not the graph expected", aim["reference"])
    print("Tick", cast, "then ->", key(follow))
    if not apply:
        return True
    v = node(ev, MACRO, cast, 330, -170)
    names = lambda ps: {p["name"].lower().replace(" ", ""): p["pinId"] for p in ps}
    i, o = names(v["inputPins"]), names(v["outputPins"])
    link(then["pinId"], follow, False)
    link(then["pinId"], i["exec"])
    link(given[0]["pinId"], i["inputobject"])
    link(o["isvalid"], follow)
    return compare("Tick", ev, Tick(path, cast), {(key(then["pinId"]), key(follow))}, {v["node"]["refPath"].split(".")[-1]})


def export(paths, out):
    si.PC, si.HUD = paths
    si.t3d(out)


def main():
    a = sys.argv[1:]
    if "--save" in a:
        return print(mcp.py("import unreal as u\nstr([(p, u.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)) for p in %r])" % [BRIEF, READY]))
    paths, go = [BRIEF, READY], "--apply" in a or "--rehearse" in a
    if "--rehearse" in a:
        paths = [TRY + p.split("/")[-1] for p in paths]
        print("copies:", mcp.py("import unreal as u\nt = u.AssetToolsHelpers.get_asset_tools()\nstr([bool(t.duplicate_asset(p.split('/')[-1], %r, u.load_asset(p))) for p in %r])" % (TRY[:-1], [BRIEF, READY])))
    elif go:
        os.makedirs(BACK, exist_ok=True)
        for p in paths:
            f = p.split("/")[-1] + ".uasset"
            if not os.path.exists(BACK + "/" + f):
                shutil.copy2(ROOT + "/Content" + p[5:] + ".uasset", BACK + "/" + f)
    out = BACK + ("/rehearsal" if "--rehearse" in a else "")
    if go:
        export(paths, out + "/before")
    ok = [by_condition(paths[0], "DrawFoot", go), by_exec(paths[1], "K2Node_DynamicCast_29", go)]
    if go and all(ok):
        for p in paths:
            print("compile", p, str(do("CompileBlueprint", blueprint=dict(refPath=p + "." + p.split("/")[-1])))[:400])
        export(paths, out + "/after")
        for p in paths:
            f = "/" + p.split("/")[-1] + ".t3d"
            print("----", p); subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/rawlinks.py", out + "/before" + f, out + "/after" + f])
    print("all as meant" if all(ok) else "STOP: restart the editor without saving")


if __name__ == "__main__":
    main()
