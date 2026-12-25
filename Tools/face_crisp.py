"""Crisp face changes (docs/customise.md, "Crisp face changes"). From a terminal, editor open, nothing playing.

    python Tools/face_crisp.py check       changes nothing
    python Tools/face_crisp.py fix         1. Has Pixel Animation on Art/Stylised/M_BallFace
    python Tools/face_crisp.py nudge       2. Fresh on M_BallFace and M_Ball, set for one frame by BP_BallWear.PickCell
    python Tools/face_crisp.py rollback    takes back both

3 is r.TSR.Resurrection=0 in Config/DefaultEngine.ini, by hand. All three are needed. Run nudge again after `customise_wear.py assets`, which rebuilds M_BallFace.
Every step can be run again. It refuses while Play is on, and while one of the assets has somebody else's unsaved changes."""
import json, os, re, shutil, sys, time
sys.dont_write_bytecode = True
ROOT = "G:/Documents/Projects/BallMania"
HERE = ROOT + "/Saved/playtest25b/faces"          # backups from before the change
os.chdir(ROOT)
sys.path.insert(0, ROOT + "/Tools/board")
MAT, WEAR = "/Game/BallMania/Art/Stylised/M_BallFace", "/Game/BallMania/Customise/BP_BallWear"
BALL = "/Game/BallMania/Art/Stylised/M_Ball"
DSL = "BlueprintToolsets.BlueprintDslToolset"
disk = lambda p: "Content/" + p[len("/Game/"):] + ".uasset"
full = lambda p: p + "." + p.split("/")[-1]


def stop(*a):
    print("STOPPED:", *a, flush=True)
    sys.exit(1)


PRE = '''
import unreal as u, json
E, M = u.EditorAssetLibrary, u.MaterialEditingLibrary
assert not u.EditorLevelLibrary.get_pie_worlds(False), 'Play In Editor is running: leave it alone, run this again when it has stopped'
MAT, WEAR, BALL = %r, %r, %r
m = u.load_asset(MAT); assert m, 'M_BallFace does not load'
WPO = u.MaterialProperty.MP_WORLD_POSITION_OFFSET
def state():
    d = {p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()}
    return dict(tick=m.get_editor_property('has_pixel_animation'), blend=str(m.get_editor_property('blend_mode')), scalars=sorted(str(n) for n in M.get_scalar_parameter_names(m)),
                nudged=bool(M.get_material_property_input_node(m, WPO)), colour=bool(M.get_material_property_input_node(m, u.MaterialProperty.MP_BASE_COLOR)),
                mask=bool(M.get_material_property_input_node(m, u.MaterialProperty.MP_OPACITY_MASK)), dirty=[p for p in (MAT, WEAR, BALL) if p in d])
''' % (MAT, WEAR, BALL)


def ed(what, code):
    """editor Python; the last line is one expression"""
    body, last = ("\n" + code.strip()).rsplit("\n", 1)
    for _ in range(90):                 # the editor refuses, changing nothing, while a slow task runs (often another session's)
        r = mcp.py(PRE + body + "\n'FACES ' + json.dumps(%s, default=str)" % last)
        r = r if isinstance(r, str) else json.dumps(r)
        if "slow task" not in r.lower():
            break
        time.sleep(2)
    if not r.startswith("FACES "):
        stop(what, "\n", r.replace("\\n", "\n")[-2500:])
    print("--", what, "|", r[6:1200], flush=True)
    return json.loads(r[6:])


def backup(path):
    """the first copy is the one from before this installer: never overwritten"""
    os.makedirs(HERE + "/backup", exist_ok=True)
    to = HERE + "/backup/" + os.path.basename(disk(path))
    if not os.path.exists(to):
        shutil.copy2(disk(path), to)
        print("-- backup", to)


def save(path):
    was = os.stat(disk(path)).st_mtime_ns
    if ed("save " + path, "E.save_asset(%r, False)" % path) is not True or os.stat(disk(path)).st_mtime_ns == was:
        stop(path, "was NOT saved")


def sane(s, who=(MAT,)):
    if s["blend"].find("MASKED") < 0 or not s["colour"] or not s["mask"] or "Cell" not in s["scalars"]:
        stop("M_BallFace is not the material this was written for:", s)
    bad = [p for p in who if p in s["dirty"]]
    if bad:
        stop("unsaved changes that are not ours in", bad, "- let their owner save them first")


def tick(on):
    s = ed("Has Pixel Animation -> %s" % on, "m.set_editor_property('has_pixel_animation', %r); M.recompile_material(m)\nstate()" % on)
    if s["tick"] is not on:
        stop("the tick did not take")
    save(MAT)


# ---- what makes it crisp: in the frame of a change the face and the ball say they were outside the picture a frame ago, so TSR has nothing old to mix in
# (telling it they came from further away did nothing, measured. They come from the LEFT: a big motion the other way is stored as 0, which
# the engine reads as "no motion written", Common.ush EncodeVelocityToTexture)
SET = '(`MaterialInstanceDynamic.SetScalarParameterValue` (`self.FaceMID`) "%s" %s)'
ASK = "  (if (!= (`self.Cell`) (`self.CellShown`))\n"
CELL = "    " + SET % ("Cell", "(`KismetMathLibrary.Conv_IntToDouble` (`self.Cell`))")
BODY = '(`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Ball`) "Fresh" %s)'
SWAPS = [(ASK, "  (if (`self.bFresh`)\n    (set `self.bFresh` false)\n    " + SET % ("Fresh", "0.0") + "\n    " + BODY % "0.0" + ")\n" + ASK),
         (CELL, CELL + "\n    " + SET % ("Fresh", "1.0") + "\n    " + BODY % "1.0" + "\n    (set `self.bFresh` true)")]
bare = lambda t: re.sub(r"\s+", " ", re.sub(r"(?m)^\s*;.*$", "", t)).strip()


def call(tool, **a):
    r = mcp.call(DSL, tool, assetPath=full(WEAR), **a)
    r = r.get("returnValue", r) if isinstance(r, dict) else r
    return r if isinstance(r, dict) else stop(tool, str(r)[:2000])


def pick_cell(swaps):
    r = call("Read", scope="EventGraph/PickCell")
    t = r["dsl"].replace("\r", "")
    if [t.count(a) for a, _ in swaps] != [1, 1]:
        stop("PickCell is not as it was when this was written; nothing was written:\n" + t)
    want = t
    for a, b in swaps:
        want = want.replace(a, b)
    before = call("Read")["dsl"]
    r = call("Edit", scope="EventGraph/PickCell", revision=r["revision"], edits=[dict(oldString=a, newString=b) for a, b in swaps])
    if not r.get("revision"):
        stop("not applied:", str(r)[:2000])
    if bare(call("Read", scope="EventGraph/PickCell")["dsl"]) != bare(want):
        stop("PickCell reads back differently. Nothing is saved: close BP_BallWear without saving")
    cut = lambda x: [bare(e) for e in re.split(r"(?m)^(?=\((?:event|fn) `)", x) if not e.startswith("(event `PickCell`")]
    if cut(before) != cut(call("Read")["dsl"]):
        stop("another event of BP_BallWear changed too. Nothing is saved: close it without saving")
    ed("compile BP_BallWear", "r = await call_tool('BlueprintToolsets.BlueprintToolset.CompileBlueprint', blueprint={'refPath': %r})\nstr(r)[:600]" % full(WEAR))


def nudge():
    s = ed("state", "state()")
    sane(s, (MAT, WEAR, BALL))
    if not s["tick"]:
        stop("run fix and the test first")
    for p in (MAT, WEAR, BALL):
        backup(p)
    live = HERE + "/backup/BP_BallWear.dsl"
    if not os.path.exists(live):
        open(live, "w", encoding="utf8", newline="\n").write(call("Read")["dsl"])
    for p in (MAT, BALL):
        if not ed("is it in " + p, "bool(M.get_material_property_input_node(u.load_asset(%r), WPO))" % p):
            ok = ed("material nodes in " + p, '''
m = u.load_asset(%r)
N = lambda c, x, y: M.create_material_expression(m, c, x, y)
fresh = N(u.MaterialExpressionScalarParameter, -1300, 900); fresh.set_editor_property('parameter_name', 'Fresh'); fresh.set_editor_property('default_value', 0.0)
side, turn = N(u.MaterialExpressionConstant3Vector, -1300, 700), N(u.MaterialExpressionTransform, -1100, 700)
side.set_editor_property('constant', u.LinearColor(-1, 0, 0, 0)); turn.set_editor_property('transform_source_type', u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_VIEW); turn.set_editor_property('transform_type', u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
here, eye, far = N(u.MaterialExpressionWorldPosition, -1300, 1000), N(u.MaterialExpressionCameraPositionWS, -1300, 1100), N(u.MaterialExpressionDistance, -1100, 1040)
a, b, c = N(u.MaterialExpressionMultiply, -900, 760), N(u.MaterialExpressionMultiply, -900, 960), N(u.MaterialExpressionMultiply, -700, 800)
b.set_editor_property('const_b', 10.0)
none, was = N(u.MaterialExpressionConstant3Vector, -700, 680), N(u.MaterialExpressionPreviousFrameSwitch, -500, 740)
was.set_editor_property('desc', 'Fresh is 1 for the one frame in which the face changes: it says it was far outside the picture a frame ago, so TSR has no old picture to mix in')
ok = [M.connect_material_expressions(*x) for x in ((side, '', turn, ''), (here, '', far, 'A'), (eye, '', far, 'B'), (far, '', b, 'A'), (turn, '', a, 'A'), (fresh, '', a, 'B'), (a, '', c, 'A'), (b, '', c, 'B'), (none, '', was, 'Current Frame'), (c, '', was, 'Previous Frame'))]
ok.append(M.connect_material_property(was, '', WPO)); assert all(ok), ok
M.recompile_material(m)
[bool(M.get_material_property_input_node(m, WPO)), sorted(str(n) for n in M.get_scalar_parameter_names(m))]''' % p)
            if not ok[0] or "Fresh" not in ok[1]:
                stop("the nodes did not take. Nothing is saved: reload", p)
    ed("variable bFresh", '''
lib, bp = u.BlueprintEditorLibrary, u.load_asset(WEAR)
if 'bFresh' not in {str(n) for n in lib.list_member_variable_names(bp)}:
    assert lib.add_member_variable(bp, 'bFresh', lib.get_basic_type_by_name('bool')); lib.set_blueprint_variable_category(bp, 'bFresh', 'Worn'); lib.compile_blueprint(bp)
'bFresh' in {str(n) for n in lib.list_member_variable_names(bp)}''')
    if '"Fresh"' not in call("Read", scope="EventGraph/PickCell")["dsl"]:
        pick_cell(SWAPS)
    save(MAT)
    save(BALL)
    save(WEAR)


def rollback():
    s = ed("state", "state()")
    sane(s, (MAT, WEAR, BALL))
    if '"Fresh"' in call("Read", scope="EventGraph/PickCell")["dsl"]:
        pick_cell([(b, a) for a, b in SWAPS])          # bFresh stays, unused
        save(WEAR)
    for p in (MAT, BALL):
        if ed("take the nodes out of " + p, '''
m = u.load_asset(%r)
todo, seen = [M.get_material_property_input_node(m, WPO)], []
while todo:
    n = todo.pop()
    if n and n not in seen: seen.append(n); todo += list(M.get_inputs_for_material_expression(m, n))
for n in seen: M.delete_material_expression(m, n)
if seen: M.recompile_material(m)
len(seen)''' % p) and p == BALL:
            save(BALL)
    tick(False)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "check"
    if step not in ("check", "fix", "nudge", "rollback"):
        stop(__doc__)
    try:
        import mcp
    except Exception as e:
        stop("the editor does not answer:", repr(e)[:200])
    if step == "check":
        s = ed("state", "state()")
        sane(s)
        t = call("Read", scope="EventGraph/PickCell")["dsl"].replace("\r", "")
        print("PickCell", "is nudged" if '"Fresh"' in t else "would take the fallback" if [t.count(a) for a, _ in SWAPS] == [1, 1] else "has CHANGED: the fallback would stop")
    elif step == "fix":
        s = ed("state", "state()")
        half = s["tick"] and s["dirty"] == [MAT] and os.path.exists(HERE + "/backup/M_BallFace.uasset")      # an earlier run ticked it and could not save
        sane(s, () if half else (MAT,))
        if half:
            save(MAT)
        elif s["tick"]:
            print("already on")
        else:
            backup(MAT)
            tick(True)
    else:
        dict(nudge=nudge, rollback=rollback)[step]()
    print("DONE", step)
