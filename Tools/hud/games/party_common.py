"""Shared by the six party games' HUD drafts beside this file (HighAndDry, RockPaperStampede, MoleInOne, ShadeParade,
Meltdown, UpAndAway): moving them onto UI/Widgets/WBP_HudFrame, 23 December 2026.

    python Tools/hud/games/<Game>.py --check    offline: every edit is found once in the saved graphs, brackets balance
    python Tools/hud/games/<Game>.py --save     applies it and saves (without --save it stays in the editor's memory): UE_MCP_URL set, editor open and not playing, parent FeedHud in place

Applying twice is safe: events and edits already in place are skipped. --again rewrites the events."""
import difflib, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
B = "/Game/BallMania/"
MG = B + "Minigames/"
UI = B + "UI/"
CORE = MG + "Core/"
TOK = {"@FR": B + "UI/Widgets/WBP_HudFrame", "@POP": B + "UI/Widgets/WBP_WorldPop", "@GS": CORE + "BP_Minigame_GS",
       "@PS": CORE + "BP_Minigame_PS", "@PC": CORE + "BP_Minigame_PC", "@KM": "KismetMathLibrary",
       "@KS": "KismetStringLibrary", "@KA": "KismetArrayLibrary", "@SYS": "KismetSystemLibrary"}


# ---- small writers for the Blueprint text
def cat(*parts):
    out = parts[-1]
    for p in reversed(parts[:-1]):
        out = "(`@KS.Concat_StrStr` %s %s)" % (p, out)
    return out


def num(x):
    return "(`@KS.Conv_IntToString` %s)" % x


def pick(cond, a, b):
    return "(`@KM.SelectString` %s %s %s)" % (a, b, cond)


def col(*rgb):
    return "(`@KM.MakeColor` %s %s %s)" % rgb


def pickcol(cond, a, b):
    return "(`@KM.SelectColor` %s %s %s)" % (a, b, cond)


def tenths(var):
    """1.4 from a variable holding 14 (set it first: pure nodes run again for every use)."""
    v = "(`self.%s`)" % var
    return cat(num("(/ %s 10)" % v), '"."', num("(mod %s 10)" % v))


def feed(*calls):
    """The one override. Each call is a helper event that takes the frame and the game's own state."""
    def text(gs):
        return ("(event `self.FeedHud`\n  (params @SIG)\n  (bind (_state _isstate) (cast `%s` (`GameplayStatics.GetGameState`) :!pure true))\n"
                "  (if _isstate\n%s))\n" % (gs, "\n".join("    (`self.%s` @FRAME _state)" % c for c in calls)))
    return text


# news about somebody else, once per change: bNow is the state that makes it news
NEWS = """
(event `FeedNews`
  (params (Frame :type "@FR Object Reference") (State :type "@GS Object Reference") (Ball :type Integer) (bNow :type Boolean) (Words :type String))
  ; the feed line for another player, once each time bNow turns on. NewsBalls remembers who has been told about
  (bind _known (`@KA.Array_Contains` (`self.NewsBalls`) Ball))
  (if (and bNow (not _known))
    (bind _col (`@FR.BallColour` Frame Ball))
    (`@FR.PushFeed` Frame %s _col)
    (`@KA.Array_Add` (`self.NewsBalls`) Ball)
    (elif (and _known (not bNow))
      (`@KA.Array_RemoveItem` (`self.NewsBalls`) Ball))))
""" % cat("(`@GS.BallName` State Ball)", '" "', "Words")

# something that starts when the clock (whole seconds) reaches a time: a bar over the last ten seconds, words in the last three
LEAD = """
(event `FeedLead`
  (params (Frame :type "@FR Object Reference") (Left :type Integer) (Col :type "LinearColor Structure") (Words :type String))
  ; Left is whole seconds, so the bar slides to where the next second will put it and is full as the thing happens
  (if (and (> Left 0) (<= Left 10))
    (set `self.LeadPct` (`@KM.FInterpTo_Constant` (`self.LeadPct`) (/ (- 11.0 (`@KM.Conv_IntToDouble` Left)) 10.0) (`GameplayStatics.GetWorldDeltaSeconds`) 0.1))
    (`@FR.SetMeter` Frame (`self.LeadPct`) Col 0 0.7 false)
    (`@FR.SetHeldAlert` Frame %s Col)
    (else
      (set `self.LeadPct` 0.0)
      (`@FR.HideMeter` Frame)
      (`@FR.SetHeldAlert` Frame "" Col))))
""" % pick("(<= Left 3)", cat("Words", '" IN "', num("Left")), '""')

# a game's own Pop, when it overrides the shared one: straight to the alert zone
POP = """
(event `self.Pop`
  (params (Msg :type String) (Col :type "LinearColor Structure"))
  ; news about you: the frame's alert zone, one at a time
  (bind (_frame _ok) (cast `@FR` (`self.HudFrame`) :!pure true))
  (if _ok
    (`@FR.PushAlert` _frame Msg Col 2 1.4)))
"""


# what somebody else won or lost, in the world where it happened (goes on the ball)
CREDIT = f"""
(event `CreditPop`
  (params (Point :type "Vector Structure") (Award :type Integer))
  ; what somebody else won or lost, where it happened. Your own is the +N beside your ball, or the SUNK! alert
  (for _index (range (`GameplayStatics.GetNumLocalPlayerControllers`))
    (bind _viewer (`GameplayStatics.GetPlayerController` _index))
    (if (`@SYS.IsValid` _viewer)
      (if (and (`Controller.IsLocalPlayerController` _viewer) (!= (`Controller.K2_GetPawn` _viewer) self))
        (bind _pop (`|CreateWidget` "{TOK['@POP']}.WBP_WorldPop_C" _viewer))
        (if (`@SYS.IsValid` _pop)
          (`UserWidget.AddToPlayerScreen` _pop 3)
          (`@POP.Launch` _pop {cat(pick("(> Award 0)", '"+"', '""'), num("Award"))} {pickcol("(> Award 0)", col(1.0, 0.6, 0.02), col(0.94, 0.04, 0.035))} null null Point Point 120.0 0.0 0.9 1.1))))))
"""


# ---- text surgery
def close(s, a):
    """Index of the bracket that closes the one at a, ignoring brackets in strings and comments."""
    d, k, q = 0, a, False
    while k < len(s):
        c = s[k]
        if q:
            q = c != '"'
        elif c == '"':
            q = True
        elif c == ";" and s[s.rfind("\n", 0, k) + 1:k].strip() == "":
            k = s.find("\n", k)
            if k < 0:
                break
            continue
        elif c in "()":
            d += 1 if c == "(" else -1
            if d == 0:
                return k
        k += 1
    raise SystemExit("unbalanced from: " + s[a:a + 200])


def block(s, name):
    m = re.search(r"^\((?:event|fn) `%s`" % re.escape(name), s, re.M)
    return (m.start(), close(s, m.start()) + 1) if m else None


def drop(s, start):
    """Take out the one form that begins with this text."""
    if s.count(start) != 1:
        raise SystemExit("drop: found %d times: %s" % (s.count(start), start[:200]))
    a = s.index(start)
    e = close(s, a) + 1
    a = s.rfind("\n", 0, a)
    return s[:a] + s[e:]


def tokens(t, sig=("Frame", TOK["@FR"])):
    t = t.replace("@SIG", '(%s :type "@FR Object Reference")' % sig[0]).replace("@FRAME", sig[0])
    for k in sorted(TOK, key=len, reverse=True):
        t = t.replace(k, TOK[k])
    return t


def split(t):
    """name -> text for each event or fn in a draft."""
    out, i = {}, 0
    for m in re.finditer(r"^\((?:event|fn) `([\w.]+)`", t, re.M):
        out[m.group(1)] = t[m.start():close(t, m.start()) + 1]
    return out


def change(src, asset, spec, again, sig):
    """The whole new graph for one Blueprint and whether anything changed."""
    s = src
    for name, text in split(tokens(spec.get("events", ""), sig)).items():
        at = block(s, name)
        if not at:
            first = re.search(r"^\((?:event|fn) `", s, re.M).start()
            s = s[:first] + text + "\n\n" + s[first:]
        elif again or name in spec.get("replace", ()):
            if s[at[0]:at[1]] != text and (again or spec["done"] not in s):
                s = s[:at[0]] + text + s[at[1]:]
    for op in spec.get("edits", ()):
        if op[0] == "drop":
            start = tokens(op[1], sig)
            if start in s:
                s = drop(s, start)
            else:
                print("  already gone in", asset + ":", start[:90])
        else:
            old, new = tokens(op[1], sig), tokens(op[2], sig)
            if s.count(old) == 1 and not (old in new and new in s):
                s = s.replace(old, new)
            elif new in s:
                print("  already in", asset + ":", new[:90])
            else:
                raise SystemExit("%s: found %d times: %s" % (asset, s.count(old), old[:300]))
    return s


def check(game):
    ok = True
    for path, spec in game["graphs"].items():
        name = path.split("/")[-1]
        src = open(os.path.join(ROOT, "Saved", "HUD", "games", "party", "before", name + ".bp"), encoding="utf-8").read()
        for op in spec.get("edits", ()):
            n = src.count(tokens(op[1]))
            if n != 1:
                ok = False
                print("NOT ONCE (%d) %s: %s" % (n, name, op[1][:160]))
        s = change(src, name, spec, False, ("Frame", TOK["@FR"]))
        for m in re.finditer(r"^\((?:event|fn) `", s, re.M):
            if s[close(s, m.start()) + 1:].lstrip()[:7] not in ("", "(event ", "(fn `") and not s[close(s, m.start()) + 1:].lstrip().startswith("(fn `"):
                ok = False
                print("brackets left over after", s[m.start():m.start() + 60])
        if change(s, name, spec, False, ("Frame", TOK["@FR"])) != s:
            ok = False
            print("NOT SAFE TO RUN TWICE", name)
        body = tokens(spec.get("events", "")) + "".join(tokens(o[2]) for o in spec.get("edits", ()) if o[0] != "drop")
        known = {v[0] for v in spec.get("vars", ())} | set(split(body)) | set(re.findall(r"`self\.(\w+)`", src))
        for v in sorted(set(re.findall(r"`self\.(\w+)`", body)) - known - {"FeedHud", "Pop", "HudFrame"}):
            print("  look up self.%s in %s" % (v, name))
        for t in set(re.findall(r"@\w+", body)):
            ok = False
            print("token left:", t)
        print(name, "%+d lines" % (s.count("\n") - src.count("\n")))
    print("CHECK", "OK" if ok else "FAILED")
    return ok


def hunks(old, new):
    """The line changes between two texts, each widened until its old side is there exactly once."""
    a, b = old.split("\n"), new.split("\n")
    ops = [[i, j, k, l] for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != "equal"]
    out = []
    for i, j, k, l in ops:
        while i == j or old.count("\n".join(a[i:j])) != 1:
            if i:
                i, k = i - 1, k - 1
            if j < len(a) and (i == 0 or old.count("\n".join(a[i:j])) != 1):
                j, l = j + 1, l + 1
        if out and i < out[-1][1]:                               # ran into the one before: one hunk for both
            i, k = out[-1][0], out[-1][2]
            j, l = max(j, out[-1][1]), max(l, out[-1][3])
            out.pop()
        out.append([i, j, k, l])
    return [("\n".join(a[i:j]), "\n".join(b[k:l])) for i, j, k, l in out]


def put(w, path, r, new):
    """Changed events one at a time, only the lines that differ; new events in front of the first one."""
    name, old = path.split("/")[-1], r["dsl"]
    was, now = split(old), split(new)

    def send(rev, edits, scope=None):
        kw = dict(scope=scope) if scope else {}
        e = w.rv(w.mcp.call(w.DSL, "Edit", assetPath=w.ref(path)["refPath"], revision=rev,
                            edits=[dict(oldString=o, newString=n) for o, n in edits], **kw))
        if not isinstance(e, dict):
            sys.exit("EDIT %s %s: %s" % (path, scope, str(e)[:2000]))
        print("edited", name, scope or "new events", e.get("warnings") or "")

    fresh = [t for n, t in now.items() if n not in was]
    if fresh:
        head = old[re.search(r"^\((?:event|fn) `", old, re.M).start():]
        k = 200
        while old.count(head[:k]) != 1:
            k += 200
        send(r["revision"], [(head[:k], "\n\n".join(fresh) + "\n\n" + head[:k])])
    for n, t in now.items():
        if n in was and was[n] != t:
            q = w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(path)["refPath"], scope="EventGraph/" + n))
            if not isinstance(q, dict):
                sys.exit("READ %s %s: %s" % (path, n, str(q)[:600]))
            body = q["dsl"].strip()
            if body != was[n]:
                sys.exit("%s %s reads differently by itself" % (name, n))
            send(q["revision"], hunks(was[n], t), "EventGraph/" + n)
    notes = lambda s: re.findall(r"^\s*;.*", s, re.M)
    left = read_text(w, path)
    lost = [c for c in notes(old) if c.strip() in {x.strip() for x in notes(new)} and c.strip() not in {x.strip() for x in notes(left)}]
    print("comments", name, len(notes(old)), "->", len(notes(left)), "LOST " + str(lost) if lost else "")


def read_text(w, path):
    return w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(path)["refPath"]))["dsl"]


# ---- the editor
def run(game):
    if "--check" in sys.argv:
        sys.exit(0 if check(game) else 1)
    url = os.environ.get("UE_MCP_URL", "")
    if not url:
        sys.exit("set UE_MCP_URL to this job's editor first")
    sys.path.insert(0, os.path.join(ROOT, "Tools"))
    import hud_frame_wire as w
    playing = w.mcp.py("import unreal\nstr(bool(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()))")
    if "False" not in str(playing):
        sys.exit("the editor is playing, or didn't answer: " + str(playing)[:300])

    def read(p):
        r = w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(p)["refPath"]))
        if not isinstance(r, dict):
            sys.exit("READ %s: %s" % (p, str(r)[:600]))
        return r

    parent = read(CORE + "BP_Minigame_PC")["dsl"]
    m = re.search(r"\(event `FeedHud`\s*\(params \((\w+) :type \"([^\"]+)\"\)\)", parent)
    if not m or "WBP_HudFrame" not in m.group(2):
        sys.exit("BP_Minigame_PC has no FeedHud(WBP_HudFrame) yet")
    sig = (m.group(1), TOK["@FR"])
    again = "--again" in sys.argv
    for path, spec in game["graphs"].items():
        for v in spec.get("vars", ()):
            w.var(path, v[0], v[1], len(v) > 2 and v[2])
    for path, spec in game["graphs"].items():
        r = read(path)
        new = change(r["dsl"], path.split("/")[-1], spec, again, sig)
        if new == r["dsl"]:
            print("already", path.split("/")[-1])
        else:
            put(w, path, r, new)
        compile_only(w, path)
    for path, props in game.get("defaults", {}).items():
        print("defaults", w.mcp.py("import unreal\nc=unreal.get_default_object(unreal.load_object(None,'%s.%s_C'))\n%s\nstr([c.get_editor_property(k) for k in %r])"
                                   % (path, path.split("/")[-1], "\n".join("c.set_editor_property(%r, %r)" % kv for kv in props.items()), list(props))))
    if "--save" in sys.argv:
        save(w, game)


def compile_only(w, p):
    if "WBP_" in p:
        c = w.mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=w.ref(p))
    else:
        c = w.mcp.call(w.BT, "CompileBlueprint", blueprint=w.ref(p))
    print("compile", p.split("/")[-1], str(c)[:900])
    import branch_ends       # an edit through the text can join a branch that must end (WBP_RPS_HUD.DrawTarget, 23 December 2026)
    branch_ends.ends(p)


def save(w, game):
    """Each asset by name. False means another editor holds the file (or the disk refused): say so, and leave it."""
    for p in game["graphs"]:
        print("saved" if "true" in str(w.mcp.py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % p)).lower() else "NOT SAVED", p)
