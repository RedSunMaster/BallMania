"""Shared by the per-game scripts here, which move one minigame each onto the HUD frame (UI/Widgets/WBP_HudFrame).

    set UE_MCP_URL=http://127.0.0.1:<port>/mcp
    python Tools/hud/games/sumo.py            check only: reads the editor, changes nothing
    python Tools/hud/games/sumo.py --apply    variables, events, class defaults, compile, save (editor open, not playing)

A script lists its steps with var, event, edit, delete, child and defaults, then calls run(). Running it twice is safe.
A step stops the run if the event it changes is no longer the one it was written against (base.json holds the hashes)."""
import hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("UE_MCP_URL", "")
if not URL or ":8000" in URL:
    sys.exit("Set UE_MCP_URL to your own editor first (port 8000 belongs to another agent)")
sys.path.insert(0, os.path.join(HERE, "..", "..", "board"))
import mcp
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import branch_ends

DSL, BT = "BlueprintToolsets.BlueprintDslToolset", "BlueprintToolsets.BlueprintToolset"
WBT = "UMGEditor.WidgetBlueprintEditorSubsystem"
G = "/Game/BallMania/"
MARK = "; HUD frame:"
P = dict(FR="UI/Widgets/WBP_HudFrame", PC="Minigames/Core/BP_Minigame_PC", GS="Minigames/Core/BP_Minigame_GS",
         PS="Minigames/Core/BP_Minigame_PS", CH="Core/Characters/BP_Character", PUCK="Minigames/Core/BP_Puck",
         SPC="Core/Gamemodes/Sumo/BP_Sumo_PC", SGM="Core/Gamemodes/Sumo/BP_Sumo_GM", SGS="Core/Gamemodes/Sumo/BP_Sumo_GS",
         SB="Core/Gamemodes/Sumo/BP_Sumo_Ball", CPC="Core/Gamemodes/CookieCrumble/BP_CookieCrumble_PC",
         HPC="Minigames/HotCookie/BP_HotCookie_PC", HGM="Minigames/HotCookie/BP_MG_HotCookie_GM", HB="Minigames/HotCookie/BP_HotCookie_Ball",
         ZPC="Minigames/ZombieTag/BP_ZT_PC", ZGM="Minigames/ZombieTag/BP_MG_ZombieTag_GM", ZGS="Minigames/ZombieTag/BP_ZT_GS",
         ZB="Minigames/ZombieTag/BP_ZT_Ball", BPC="Minigames/ButtonIt/BP_BI_PC", BGM="Minigames/ButtonIt/BP_MG_ButtonIt_GM",
         BGS="Minigames/ButtonIt/BP_BI_GS", BB="Minigames/ButtonIt/BP_BI_Ball", BY="Minigames/ButtonIt/BP_BI_Yarn",
         RPC="Minigames/RedRagRodeo/BP_RRR_PC", RGM="Minigames/RedRagRodeo/BP_MG_RedRagRodeo_GM", RGS="Minigames/RedRagRodeo/BP_RRR_GS",
         RB="Minigames/RedRagRodeo/BP_RRR_Ball", RBULL="Minigames/RedRagRodeo/BP_RRR_Bull", RAG="Minigames/RedRagRodeo/BP_RRR_Rag",
         RHUD="Minigames/RedRagRodeo/WBP_RRR_HUD", GPC="Minigames/GateCrashers/BP_GC_PC", GGM="Minigames/GateCrashers/BP_MG_GateCrashers_GM",
         GGS="Minigames/GateCrashers/BP_GC_GS", GF="Minigames/GateCrashers/BP_GC_Frame", GHUD="Minigames/GateCrashers/WBP_GC_HUD",
         IPC="Minigames/PolarShuffle/BP_PSh_PC", IGS="Minigames/PolarShuffle/BP_PSh_GS", IB="Minigames/PolarShuffle/BP_PSh_Ball",
         IST="Minigames/PolarShuffle/BP_PSh_Stone", IHUD="Minigames/PolarShuffle/WBP_PSh_HUD", IRING="Minigames/PolarShuffle/WBP_PSh_Ring",
         REF="Core/Characters/BP_BumpReferee", MHUD="UI/WBP_MinigameHUD", HPPC="Minigames/HeyPresto/BP_HP_PC", HPGM="Minigames/HeyPresto/BP_MG_HeyPresto_GM", HPST="Minigames/HeyPresto/BP_HP_Stage", UI="UI/Widgets/BFL_UI")
P = {k: G + v for k, v in P.items()}
SHORT = {  # written ~name in the scripts, to keep the drafts readable
    "valid": "`KismetSystemLibrary.IsValid`", "cat": "`KismetStringLibrary.Concat_StrStr`", "str": "`KismetStringLibrary.Conv_IntToString`",
    "selS": "`KismetMathLibrary.SelectString`", "selF": "`KismetMathLibrary.SelectFloat`", "selC": "`KismetMathLibrary.SelectColor`",
    "selI": "`KismetMathLibrary.SelectInt`", "col": "`KismetMathLibrary.MakeColor`", "lerpC": "`KismetMathLibrary.LinearColorLerp`",
    "clamp": "`KismetMathLibrary.FClamp`", "max": "`KismetMathLibrary.FMax`", "ceil": "`KismetMathLibrary.FCeil`",
    "round": "`KismetMathLibrary.Round`", "dbl": "`KismetMathLibrary.Conv_IntToDouble`", "abs": "`KismetMathLibrary.Abs`",
    "state": "`GameplayStatics.GetGameState`", "players": "`GameStateBase.PlayerArray`", "all": "`GameplayStatics.GetAllActorsOfClass`"}
NOW = "(`GameStateBase.GetServerWorldTimeSeconds` (`GameplayStatics.GetGameState`))"
FLOAT, INT, BOOL, STR = "Float (double-precision)", "Integer", "Boolean", "String"
FRAME = '(Frame :type "@FR Object Reference")'      # FeedHud's parameter: must match BP_Minigame_PC's event
RED, ORANGE, GOLD = "(~col 0.95 0.12 0.22)", "(~col 1.0 0.36 0.02)", "(~col 1.0 0.62 0.03)"
BLUE, GREEN, INK = "(~col 0.05 0.3 0.85)", "(~col 0.1 0.55 0.08)", "(~col 0.06 0.03 0.12)"


def x(t):
    t = t.replace("(~now)", NOW)
    t = re.sub(r"~(\w+)", lambda m: SHORT[m.group(1)], t)
    return re.sub(r"@([A-Z]+)", lambda m: P[m.group(1)], t)


def cls(k):
    return "%s.%s_C" % (P[k], P[k].split("/")[-1])


def tenths(v):
    """A whole number of tenths as 1.4"""
    return "(~cat (~str (/ {0} 10)) (~cat \".\" (~str (mod {0} 10))))".format(v)


# --- the plan
STEPS = []
PARTS = set()      # widgets a script lays out itself: ListVariables leaves widgets out


def var(p, name, typ, rep=False): STEPS.append(("var", P[p], name, typ, rep))
def edit(p, scope, *pairs): STEPS.append(("edit", P[p], scope, [(x(a), x(b)) for a, b in pairs]))
def delete(p, name): STEPS.append(("delete", P[p], name))
def child(p, parent): STEPS.append(("child", P[p], P[parent]))
def defaults(p, **props): STEPS.append(("defaults", P[p], props))


def event(p, text):
    for t in entries(x(text)).values():
        assert MARK in t, "every event written here carries the mark:\n" + t[:200]
        STEPS.append(("event", P[p], name_of(t), t))


# --- reading
def py(code):
    """Editor Python, asked again while the editor is busy"""
    for _ in range(40):
        r = mcp.py(code)
        if not (isinstance(r, str) and "slow task" in r.lower()): return r
        time.sleep(1.5)
    sys.exit("The editor is still busy: try again later")


def save_all_of(paths):
    for p in paths:
        r = py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % p)
        print("  save", p.split("/")[-1], r)
        if str(r).lower() != "true": print("  SAVE FAILED (a lock?)", p)


def ref(p): return {"refPath": p + "." + p.split("/")[-1]}


def call(ts, tool, **a):
    for _ in range(40):
        r = mcp.call(ts, tool, **a)
        if not (isinstance(r, str) and "slow task" in r.lower()):
            return r.get("returnValue", r) if isinstance(r, dict) else r
        time.sleep(1.5)
    sys.exit("The editor is still busy: try again later")


def name_of(t): return re.match(r"\((?:event|fn) `([^`]+)`", t).group(1)


def close(t, a):
    q = d = 0
    k = a
    while k < len(t):
        c = t[k]
        if c == '"': q ^= 1
        elif not q:
            if c == ";": k = t.find("\n", k); continue
            d += (c == "(") - (c == ")")
            if c == ")" and d == 0: return k
        k += 1
    raise ValueError("brackets don't close:\n" + t[a:a + 400])


def entries(t):
    out = {}
    for m in re.finditer(r"(?m)^\((?:event|fn) `", t):
        e = t[m.start():close(t, m.start()) + 1]
        out[name_of(e)] = e
    return out


def digest(t): return hashlib.sha1(re.sub(r"\s+", " ", re.sub(r"(?m)^\s*;.*$", "", t)).strip().encode()).hexdigest()[:12]


_dsl, _vars, _base = {}, {}, os.path.join(HERE, "base.json")
BASE = json.load(open(_base)) if os.path.exists(_base) else {}


def read(p):
    if p not in _dsl:
        r = call(DSL, "Read", assetPath=ref(p)["refPath"])
        if not isinstance(r, dict): sys.exit("READ %s: %s" % (p, str(r)[:400]))
        _dsl[p] = r["dsl"]
    return _dsl[p]


def variables(p):
    if p not in _vars:
        r = call(BT, "ListVariables", blueprint=ref(p))
        if not isinstance(r, list): sys.exit("VARIABLES %s: %s" % (p, str(r)[:400]))
        _vars[p] = [v["name"] for v in r]
    return _vars[p]


# --- check: nothing below here writes until --apply
def check():
    bad, new, made = [], {}, {s[1] for s in STEPS if s[0] == "child"}
    for s in STEPS:
        if s[0] in ("var", "event"):
            new.setdefault(s[1], set()).add(s[2])
    for s in STEPS:
        kind, p = s[0], s[1]
        n = p.split("/")[-1]
        if p in made or kind == "child":
            continue
        have = entries(read(p))
        if kind in ("event", "delete") and s[2] in have and MARK not in have[s[2]]:
            if BASE.get(p + ":" + s[2]) != digest(have[s[2]]):
                bad.append("%s %s has changed since this was written" % (n, s[2]))
        elif kind == "edit":
            t = have.get(s[2].split("/", 1)[-1])
            if t is None:
                bad.append("%s has no %s" % (n, s[2])); continue
            for a, b in s[3]:
                if not b and a not in t: print('  note: already gone from', n, s[2], a.strip()[:50]); continue
                if t.count(a) != 1 and not (b and b in t):
                    bad.append("%s %s: found %d times: %s" % (n, s[2], t.count(a), a[:160]))
                t = t.replace(a, b, 1)
            try:
                if close(t, 0) != len(t) - 1: bad.append("%s %s: brackets" % (n, s[2]))
            except ValueError as e:
                bad.append("%s %s: %s" % (n, s[2], e))
    # every member these texts name on one of our classes must exist, there or in what the class inherits
    text = "\n".join([s[3] for s in STEPS if s[0] == "event"] + [b for s in STEPS if s[0] == "edit" for _, b in s[3]])
    known = set().union(*new.values()) if new else set()
    for p in sorted(set(re.findall(r"`(/Game/[^`.]+)\.\w+`", text))):
        if p in made: continue
        members = set(variables(p)) | {e.replace("self.", "") for e in entries(read(p))} | new.get(p, set()) | set(re.findall(r"`self\.(\w+)`", read(p)))
        for m in sorted(set(re.findall(r"`%s\.(\w+)`" % re.escape(p), text))):
            if m not in members: bad.append("%s has no %s" % (p.split("/")[-1], m))
        known |= members
    for p in {s[1] for s in STEPS if s[0] in ("event", "edit")} - made:
        known |= set(re.findall(r"`(?:self|parent|\w+)\.(\w+)`", read(p))) | set(variables(p))
    known |= set(variables(P["PC"])) | {"FeedHud", "HasAuthority", "ForceNetUpdate", "K2_GetPawn", "Counter", "Shout", "GetController", "GetOwner", "PlayerState"}
    known |= PARTS
    for m in sorted(set(re.findall(r"`self\.(\w+)`", text)) - known):
        bad.append("self.%s isn't known" % m)
    feed = entries(read(P["PC"])).get("FeedHud")
    if feed is None: print("  note: BP_Minigame_PC has no FeedHud yet")
    elif x(FRAME) not in feed: bad.append("BP_Minigame_PC.FeedHud's parameter differs:\n" + feed[:300])
    for v in ("bUseHudFrame",):
        if v not in variables(P["PC"]): print("  note: BP_Minigame_PC has no %s yet" % v)
    return bad


# --- apply
def _edit(p, scope, pairs):
    r = call(DSL, "Read", assetPath=ref(p)["refPath"], **({"scope": scope} if scope else {}))
    if not isinstance(r, dict): sys.exit("READ %s %s: %s" % (p, scope, str(r)[:600]))
    todo = [(a(r["dsl"]) if callable(a) else a, b) for a, b in pairs]
    todo = [(a, b) for a, b in todo if (b or a in r["dsl"]) and not (b and b in r["dsl"] and (a in b or a not in r["dsl"]))]
    if not todo: return print("  already", p.split("/")[-1], scope)
    e = call(DSL, "Edit", assetPath=ref(p)["refPath"], revision=r["revision"], edits=[dict(oldString=a, newString=b) for a, b in todo],
             **({"scope": scope} if scope else {}))
    if not isinstance(e, dict): sys.exit("EDIT %s %s: %s" % (p, scope, str(e)[:1800]))
    _dsl.pop(p, None)
    print("  edited", p.split("/")[-1], scope or "", e.get("warnings") or "")


def compile_(p):
    r = call(WBT, "CompileWidgetBlueprint", widgetBlueprint=ref(p)) if "/WBP_" in p else call(BT, "CompileBlueprint", blueprint=ref(p))
    print("  compile", p.split("/")[-1], str(r)[:600])
    branch_ends.ends(p)      # an edit through the text can join a branch that must end (Red Rag Rodeo's Resolve, 23 December 2026)


def apply():
    if str(py("import unreal\nlen(unreal.EditorLevelLibrary.get_pie_worlds(False))")) != "0":
        sys.exit("Stop Play In Editor first")
    touched = []
    for s in STEPS:
        if s[1] not in touched: touched.append(s[1])
    notes = {p: re.findall(r"(?m)^\s*;.*$", read(p)) for p in touched if p not in {s[1] for s in STEPS if s[0] == "child"}}
    for s in STEPS:
        if s[0] == "child":
            print(py("""import unreal
if not unreal.EditorAssetLibrary.does_asset_exist('%s'):
    f = unreal.BlueprintFactory()
    f.set_editor_property('parent_class', unreal.EditorAssetLibrary.load_blueprint_class('%s'))
    unreal.AssetToolsHelpers.get_asset_tools().create_asset('%s', '%s', unreal.Blueprint, f)
unreal.EditorAssetLibrary.does_asset_exist('%s')""" % (s[1], s[2], s[1].split("/")[-1], s[1].rsplit("/", 1)[0], s[1])))
    grown = []
    for s in STEPS:
        if s[0] == "var":
            _, p, name, typ, rep = s
            if name not in variables(p):
                print("  var", p.split("/")[-1], name, str(call(BT, "AddVariable", blueprint=ref(p), variableName=name, typeName=x(typ).replace("[]", ""), options={"containerType": "Array"} if typ.startswith("[]") else {}))[:120])
            if rep: call(BT, "SetVariableReplication", blueprint=ref(p), variableName=name, replication="Replicated")
            if p not in grown: grown.append(p)
    for p in grown: compile_(p)
    for s in STEPS:
        kind, p = s[0], s[1]
        if kind in ("event", "delete"):
            there = s[2] in entries(read(p))
            new = s[3] if kind == "event" else "(event `%s` :!delete)" % s[2]
            if there and kind == "delete": _edit(p, None, [(lambda d, n=s[2]: entries(d)[n], new)])   # a scoped delete can't read itself back
            elif there: _edit(p, "EventGraph/" + s[2] if "event" in entries(read(p))[s[2]][:7] else s[2], [(lambda d, n=s[2]: entries(d)[n], new)])
            elif kind == "event":
                first = next(iter(entries(read(p)).values()), None)
                if first is None:      # a brand new Blueprint: nothing to stand in front of
                    print(mcp.write(p, new)[:1500]); _dsl.pop(p, None); continue
                _edit(p, None, [(first, new + "\n\n" + first)])
        elif kind == "edit": _edit(p, s[2] if "/" in s[2] else "EventGraph/" + s[2], s[3])
    for p in touched: compile_(p)
    for s in STEPS:
        if s[0] == "defaults":
            print(py("""import unreal
d = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class('%s'))
for k, v in %r.items():
    if isinstance(v, str) and v.startswith('/Game/'):
        v = unreal.EditorAssetLibrary.load_blueprint_class(v)
    d.set_editor_property(k, v)
str({k: str(d.get_editor_property(k)) for k in %r})""" % (s[1], s[2], list(s[2]))))
    for p, old in notes.items():      # an edit must not cost another event its comments
        _dsl.pop(p, None)
        now = {c.strip() for c in re.findall(r"(?m)^\s*;.*$", read(p))}
        lost = sorted({c.strip() for c in old} - now)
        print("  comments", p.split("/")[-1], len(old), "->", len(now), "distinct; lost:", lost)
    if "--nosave" in sys.argv: return
    save_all_of(touched)


def run():
    print(os.path.basename(sys.argv[0]))
    bad = check()
    for b in bad: print("  PROBLEM", b)
    print("  %d steps, %d problems" % (len(STEPS), len(bad)))
    if "--save" in sys.argv: return save_all_of(dict.fromkeys(s[1] for s in STEPS))
    if "--apply" in sys.argv:
        if bad: sys.exit("Not applied")
        apply()
    elif bad: sys.exit(1)
