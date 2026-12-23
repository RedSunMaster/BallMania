"""Branches that must END, and that the Blueprint text tools get wrong.

An `if` with an `elif` or `else`, followed by more steps at the same level, prints the same whether or not its arms really go on to
those steps. Written back from that text, every arm does. In the events below an arm ends, and an edit through the text joins it on
again without a warning. This cuts such a link by itself: no text is written and no node is rebuilt.

    UE_MCP_URL=http://127.0.0.1:<port>/mcp python Tools/branch_ends.py BP_LR_PC BP_HD_PC            look only
    UE_MCP_URL=http://127.0.0.1:<port>/mcp python Tools/branch_ends.py BP_LR_PC BP_HD_PC --cut      cut and compile, no save

Scripts that edit one of these Blueprints call ends(path) after the edit and before the save.
"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "board"))
import mcp

M = "/Game/BallMania/Minigames/"
RAG, STEAL = M + "RedRagRodeo/BP_RRR_Rag", M + "Core/BP_MGModule_Steal"
MUSIC = [("then", "after", "AudioComponent.FadeIn"), ("else", "before", "AudioComponent.FadeIn")]
# asset: {event: [(pin that must lead nowhere, how its node is found, by what)]}
#   "after"   the pin is on the node that calls this          "before"  on the branch whose true arm calls this
#   "asks"    on the branch whose condition reads this        a dict: the call, and what one of its inputs holds: its MakeColor ("r,g,b"), a typed value ("Pin=value") or what is wired in ("Pin<reference")
ENDS = {
    M + "LightningRod/BP_LR_PC": {"UpdateMusic": MUSIC},                 # tense music in, main music stays down
    M + "HighAndDry/BP_HD_PC": {"UpdateMusic": MUSIC},
    M + "HighAndDry/BP_MG_HighAndDry_GM": {"WaveTick": [("then", "after", "KismetSystemLibrary.K2_ClearTimer")]},      # round over: no more waves
    M + "RockPaperStampede/WBP_RPS_HUD": {"DrawTarget": [("then", "after", "Image.SetColorAndOpacity:%s" % c) for c in ("0.005,0.94,0.17", "1.0,0.013,0.045")]},
    M + "UpAndAway/BP_UA_GS": {"ReceiveTick": [("then", "after", "set self.VisualTime:VisualTime=-1.0")]},      # not in play: the picture's clock stays at -1
    M + "PolarShuffle/BP_MG_PolarShuffle_GM": {"Judge": [("then", "after", "self.Queue:due<entry Custom|Judge")]},      # in the sea: nothing more to judge
    "/Game/BallMania/UI/Widgets/WBP_HudFrame": {"SetRowNote": [("then", "after", "KismetArrayLibrary.Array_Remove:TargetArray<self.NoteCols"),      # an empty note: the row's note is gone
                                                              ("else", "before", "KismetArrayLibrary.Array_Remove")]},
    M + "RedRagRodeo/BP_MG_RedRagRodeo_GM": {"Resolve": [("then", "asks", RAG + ".bRetired"), ("then", "after", STEAL + ".AddTarget")]},   # only a free rag may be picked up
}

CODE = r'''
import unreal, json
T = unreal.BlueprintToolset
bp = unreal.load_asset(PATH)
g = next(x for x in T.list_graphs(bp) if x.get_name() == "EventGraph")
I = {i.node.get_name(): i for i in T.get_node_infos(list(T.find_nodes(g, "", None, False)))}
def pin(i, name, out=True): return next((p for p in (i.output_pins if out else i.input_pins) if str(p.name).lower() == name.lower()), None)
def OUT(i, name): return [str(p.name).lower() for p in i.output_pins].index(name.lower())
def near(ps): return [c.node.get_name() for p in ps if p for c in p.connected_pins if c.node]
def color(i):
    for n in near([pin(i, "InColorAndOpacity", False)]):
        return ",".join(str(float(str(pin(I[n], c, False).value))) for c in "RGB")
def reads(i, ref):
    todo, seen = near([p for p in i.input_pins if str(p.name) != "execute"]), set()
    while todo:
        n = todo.pop()
        if n in seen: continue
        seen.add(n)
        if str(I[n].reference) == ref: return True
        if not any(str(p.type_id) == "Exec" for p in list(I[n].input_pins) + list(I[n].output_pins)): todo += near(I[n].input_pins)
    return False
def holds(i, col):
    if "=" in col: n, v = col.split("="); p = pin(i, n, False); return bool(p) and not near([p]) and str(p.value) == v
    if "<" in col: n, v = col.split("<"); return any(str(I[x].reference) == v for x in near([pin(i, n, False)]))
    return color(i) == col
def NAMES(i): return str(i.reference).split('|')[-1].split('.')[-1].strip().strip('()')
out = []
for event, rules in RULES.items():
    start = [n for n, i in I.items() if i.node.get_class().get_name() in ("K2Node_CustomEvent", "K2Node_Event") and NAMES(i) == event]
    todo, mine = list(start), set()
    while todo:
        n = todo.pop()
        if n not in mine:
            mine.add(n); todo += near([p for p in I[n].output_pins if str(p.type_id) == "Exec"])
    for name, how, what in rules:
        call, _, col = what.partition(":")
        hit = []
        for n in sorted(mine):
            i = I[n]
            if how == "after": ok = str(i.reference) == call and (not col or holds(i, col))
            elif how == "before": ok = i.node.get_class().get_name() == "K2Node_IfThenElse" and any(str(I[x].reference) == call for x in near([pin(i, "then")]))
            else: ok = i.node.get_class().get_name() == "K2Node_IfThenElse" and reads(i, call)
            if ok: hit.append(n)
        row = dict(event=event, starts=len(start), rule=[name, how, what], nodes=hit, leads_to=[])
        if len(hit) == 1:
            p = pin(I[hit[0]], name); row["leads_to"] = near([p])
            if CUT:
                for c in list(p.connected_pins):         # our own pin's id, as the other end knows it
                    q = next(x for x in I[c.node.get_name()].input_pins if any(b.node == I[hit[0]].node and int(b.index_id) == int(OUT(I[hit[0]], name)) for b in x.connected_pins))
                    T.disconnect_pins(next(b for b in q.connected_pins if b.node == I[hit[0]].node and int(b.index_id) == int(OUT(I[hit[0]], name))), c)
        out.append(row)
json.dumps(out)
'''


def look(path, cut=False):
    r = mcp.py("PATH, RULES, CUT = %r, %r, %r\n" % (path, ENDS[path], cut) + CODE)
    try:
        return json.loads(r)
    except (TypeError, ValueError):
        sys.exit("branch_ends %s: %s" % (path, str(r)[:1500]))


def compile_(path):
    ref = {"refPath": path + "." + path.split("/")[-1]}
    if "WBP_" in path:
        return mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=ref)
    return mcp.call("BlueprintToolsets.BlueprintToolset", "CompileBlueprint", blueprint=ref)


def ends(path, cut=True):
    """Cut what must end in this Blueprint, if it's one of those above. Stops the script when a branch can't be found: look at it by hand."""
    if path not in ENDS:
        return 0
    rows = look(path, cut)
    bad = [r for r in rows if len(r["nodes"]) != 1]
    joined = [r for r in rows if r["leads_to"]]
    for r in rows:
        print("  branch end", path.split("/")[-1], r["event"], r["rule"][:2], r["nodes"], "led on to %s%s" % (r["leads_to"], ": cut" if cut else "") if r["leads_to"] else "ends")
    if bad:
        sys.exit("branch_ends: not found exactly once in %s: %s. Don't save; check the branch by hand." % (path, bad))
    if cut and joined:
        print("  compile", str(compile_(path))[:300])
        if any(r["leads_to"] for r in look(path)):
            sys.exit("branch_ends: still joined in " + path)
    return len(joined)


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not names or not os.environ.get("UE_MCP_URL"):
        sys.exit(__doc__)
    for p in ENDS:
        if p.split("/")[-1] in names:
            ends(p, "--cut" in sys.argv)
