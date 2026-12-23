"""One-off wiring of the HUD frame (22 December 2026): the shared controller's HudFrame reference, the two shared HUD
widgets standing back while a frame is up, and Lightning Rod's controller, bolt, game state and game mode feeding it.
Run from a terminal with the editor open and not playing:  python Tools/hud_frame_wire.py
Edits already in place are skipped; kept as a record and as the
pattern for moving the next game over (docs/minigame-framework.md, "HUD frame")."""
import os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "board"))
import mcp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import branch_ends

_call = mcp.call


def call(*a, **k):
    """The editor answers "Not run" while it compiles or saves something: wait and ask again."""
    for _ in range(30):
        r = _call(*a, **k)
        if not (isinstance(r, str) and "slow task" in r.lower()):
            return r
        time.sleep(2)
    return r


mcp.call = call
B = "/Game/BallMania/"
PC, GS = B + "Minigames/Core/BP_Minigame_PC", B + "Minigames/Core/BP_Minigame_GS"
FR, LR = B + "UI/Widgets/WBP_HudFrame", B + "Minigames/LightningRod/"
DSL, BT = "BlueprintToolsets.BlueprintDslToolset", "BlueprintToolsets.BlueprintToolset"


def rv(r):
    return r.get("returnValue", r) if isinstance(r, dict) else r


def ref(p):
    return {"refPath": p + "." + p.split("/")[-1]}


def var(p, name, typ, rep=False):
    have = [v["name"] for v in rv(mcp.call(BT, "ListVariables", blueprint=ref(p)))]
    if name not in have:
        print("var", name, str(mcp.call(BT, "AddVariable", blueprint=ref(p), variableName=name, typeName=typ, options={}))[:160])
    if rep:
        mcp.call(BT, "SetVariableReplication", blueprint=ref(p), variableName=name, replication="Replicated")


def edit(p, scope, pairs):
    r = rv(mcp.call(DSL, "Read", assetPath=ref(p)["refPath"], scope=scope))
    if not isinstance(r, dict):
        sys.exit("READ %s %s: %s" % (p, scope, str(r)[:600]))
    if all(new in r["dsl"] and (old in new or old not in r["dsl"]) for old, new in pairs):
        return print("already", p.split("/")[-1], scope)
    for old, _ in pairs:
        if r["dsl"].count(old) != 1:
            sys.exit("not found once (%d) in %s %s:\n%s\n---\n%s" % (r["dsl"].count(old), p, scope, old, r["dsl"][:3000]))
    e = rv(mcp.call(DSL, "Edit", assetPath=ref(p)["refPath"], scope=scope, revision=r["revision"],
                    edits=[dict(oldString=o, newString=n) for o, n in pairs]))
    if not isinstance(e, dict):
        sys.exit("EDIT %s %s: %s" % (p, scope, str(e)[:1500]))
    print("edited", p.split("/")[-1], scope, e.get("warnings"))


def compile_save(p):
    if "WBP_" in p:
        c = mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=ref(p))
    else:
        c = mcp.call(BT, "CompileBlueprint", blueprint=ref(p))
    branch_ends.ends(p)      # an edit of the whole graph rejoined BP_LR_PC.UpdateMusic's arms on 22 December 2026; stops before the save if it can't tell
    print("compile", p.split("/")[-1], str(c)[:500], mcp.py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % p))


def new_events(p, text):
    """Add events that aren't there yet. Edit on the whole graph, because a partial Write drops other events' comments."""
    r = rv(mcp.call(DSL, "Read", assetPath=ref(p)["refPath"]))
    if "(event `%s`" % re.search(r"\(event `(\w+)`", text).group(1) in r["dsl"]:
        return print("already", p.split("/")[-1], "events")
    first = r["dsl"].index("(event ")
    head = r["dsl"][first:first + 400]
    while r["dsl"].count(head) != 1:
        head = r["dsl"][first:first + len(head) + 200]
    e = rv(mcp.call(DSL, "Edit", assetPath=ref(p)["refPath"], revision=r["revision"], edits=[dict(oldString=head, newString=text.strip() + "\n\n" + head)]))
    if not isinstance(e, dict):
        sys.exit("NEW %s: %s" % (p, str(e)[:2000]))
    print("added to", p.split("/")[-1], e.get("warnings"), "comments", r["dsl"].count("\n  ;"))


def close(r, a):
    """Index of the bracket that closes the one at a."""
    d = 0
    for k in range(a, len(r)):
        d += (r[k] == "(") - (r[k] == ")")
        if d == 0:
            return k


STACK = """      ; two balls hit side by side: the later label drops under the earlier one
      (set `self.bPast` false)
      (bind _pops (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` "/Game/BallMania/UI/Widgets/WBP_WorldPop.WBP_WorldPop_C" true))
      (for _pop _pops
        (if (== _pop self)
          (set `self.bPast` true))
        (bind (_other _isp) (cast `/Game/BallMania/UI/Widgets/WBP_WorldPop` _pop :!pure true))
        (if (and _isp (not (`self.bPast`)))
          (if (and (< (`KismetMathLibrary.Abs` (- (`/Game/BallMania/UI/Widgets/WBP_WorldPop.PopX` _other) (`self.PopX`))) 290.0) (< (`KismetMathLibrary.Abs` (- (`/Game/BallMania/UI/Widgets/WBP_WorldPop.PopY` _other) (`self.PopY`))) 95.0))
            (set `self.PopY` (+ (`/Game/BallMania/UI/Widgets/WBP_WorldPop.PopY` _other) 95.0)))))
"""


def prompts():
    """One option on the shared prompt line, off by default so menus and the briefing look as before. bReserveIcon: the
    line is as tall as the WASD cluster it draws, instead of letting it hang over, and the words stay on its centre line."""
    seg, line = B + "UI/WBP_PromptSeg", B + "UI/WBP_PromptLine"
    for p in (seg, line):
        var(p, "bReserveIcon", "Boolean")
        mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=ref(p))
        mcp.call(BT, "SetVariableInstanceEditable", blueprint=ref(p), variableName="bReserveIcon", bInstanceEditable=True)
    trim = "(* (- IconHeight _returnvalue) 0.5)"
    edit(seg, "EventGraph/Setup", [
        ("(make `Margin` 2.0 %s 2.0 %s)" % (trim, trim), "(make `Margin` 2.0 (`KismetMathLibrary.SelectFloat` 0.0 {0} (`self.bReserveIcon`)) 2.0 (`KismetMathLibrary.SelectFloat` 0.0 {0} (`self.bReserveIcon`)))".format(trim)),
        ("(`KismetMathLibrary.Conv_IntToDouble` FontSize) -0.09)", "(`KismetMathLibrary.Conv_IntToDouble` FontSize) (`KismetMathLibrary.SelectFloat` 0.0 -0.09 (`self.bReserveIcon`)))")])
    compile_save(seg)
    for w in ("_aswbp_prompt_seg", "_aswbp_prompt_seg_2"):
        call_ = "(`/Game/BallMania/UI/WBP_PromptSeg.Setup` %s " % w
        edit(line, "EventGraph/Refresh", [(call_, "(set `/Game/BallMania/UI/WBP_PromptSeg.bReserveIcon` {0} (`self.bReserveIcon`))\n        ".format(w) + call_)])
    compile_save(line)


def main():
    prompts()
    if str(mcp.py("import unreal\nlen(unreal.EditorLevelLibrary.get_pie_worlds(False))")) != "0":
        sys.exit("Stop Play In Editor first")
    # --- shared: one reference on the controller, removed with the other screens
    var(PC, "HudFrame", "UserWidget Object Reference")
    edit(PC, "EventGraph/self.ReceiveEndPlay", [("(if (`KismetSystemLibrary.IsValid` (`self.OwnedBriefing`))",
         "(if (`KismetSystemLibrary.IsValid` (`self.HudFrame`))\n    (`Widget.RemoveFromParent` (`self.HudFrame`)))\n  (if (`KismetSystemLibrary.IsValid` (`self.OwnedBriefing`))")])
    compile_save(PC)

    # --- shared score HUD: with a frame up it draws nothing in play
    S = B + "UI/WBP_ScoreHUD"
    var(S, "bFramed", "Boolean")
    parts = "BoardCard HowCard CalloutText PopText BoostBar BoostText PlaceText PlaceOf DraftBar DraftText".split()
    new_events(S, "(event `HideForFrame`\n  ; this game draws its own HUD through WBP_HudFrame (BP_Minigame_PC.HudFrame): nothing here may show twice\n" +
               "\n".join("  (`self.ShowPart` (`self.%s`) false)" % p for p in parts) + ")")
    edit(S, "EventGraph/self.Tick", [
        ("  (if (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetGameState`))\n",
         "  (set `self.bFramed` false)\n  (if _bsuccess\n    (set `self.bFramed` (`KismetSystemLibrary.IsValid` (`%s.HudFrame` _asbp_minigame_pc))))\n  (if (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetGameState`))\n" % PC),
        ("(if (and (`KismetSystemLibrary.IsValid` _asbp_minigame_gs) (>", "(if (`self.bFramed`)\n        (`self.HideForFrame`)\n        (elif (and (`KismetSystemLibrary.IsValid` _asbp_minigame_gs) (>"),
        ("(`self.UpdateHow`))))))", "(`self.UpdateHow`)))))))")])
    compile_save(S)

    # --- shared minigame HUD: countdown numbers, spectating, toasts and results stay; clock, "you are" and title go
    M = B + "UI/WBP_MinigameHUD"
    new_events(M, "(event `HideForFrame`\n  ; WBP_HudFrame (BP_Minigame_PC.HudFrame) draws the title, the clock and who you are\n  (`self.Show` (`self.TitleBox`))\n"
                  "  (`self.Show` (`self.ClockPill`))\n  (`self.Show` (`self.InfoPanel`)))")
    edit(M, "EventGraph/self.Tick", [("(`self.DrawChampion` _asbp_minigame_gs)", "(`self.DrawChampion` _asbp_minigame_gs)\n"
         "    (if (`KismetSystemLibrary.IsValid` (`%s.HudFrame` _asbp_minigame_pc))\n      (`self.HideForFrame`))" % PC)])
    compile_save(M)

    # --- world pops step aside for the local ball and its marker
    P = B + "UI/Widgets/WBP_WorldPop"
    for v in ("PopX", "PopY"):
        var(P, v, "Float (double-precision)")
    var(P, "bPast", "Boolean")
    new_events(P, "(event `StepAside`\n  ; the HUD frame, when this game has one, keeps the local ball and its YOU marker clear\n"
                  "  (bind (_pc _ok) (cast `%s` (`self.GetOwningPlayer`) :!pure true))\n  (if _ok\n"
                  "    (bind (_frame _ok2) (cast `%s` (`%s.HudFrame` _pc) :!pure true))\n    (if _ok2\n"
                  "      (bind (_nx _ny) (`%s.KeepClear` _frame (`self.PopX`) (`self.PopY`)))\n      (set `self.PopX` _nx)\n      (set `self.PopY` _ny)\n" + STACK +
                  "      ; off to the side or behind, no label is pinned to the edge: the feed has that news. A struck ball thrown up out of view keeps its label\n"
                  "      (bind (_at _on) (`WidgetLayoutLibrary.ProjectWorldLocationToWidgetPosition` (`self.GetOwningPlayer`) (`self.WorldAt`) true))\n"
                  "      (bind (_ax _ay) (`KismetMathLibrary.BreakVector2D` _at))\n"
                  "      (bind (_w _h) (`KismetMathLibrary.BreakVector2D` (/ (`WidgetLayoutLibrary.GetViewportSize`) (`WidgetLayoutLibrary.GetViewportScale`))))\n"
                  "      (if (or (< _ax 0.0) (> _ax _w) (< _ay (* -0.6 _h)) (> _ay _h))\n        (`self.SetRenderOpacity` (`self.PopPill`) 0.0)))))" % (PC, FR, PC, FR))
    r = rv(mcp.call(DSL, "Read", assetPath=ref(P)["refPath"], scope="EventGraph/Place"))["dsl"]
    if "StepAside" not in r:
        a = r.index("(`CanvasPanelSlot.SetPosition`")
        b = r.index("\n", a)
        line = r[a:b]
        i = line.index("(`KismetMathLibrary.MakeVector2D` ") + len("(`KismetMathLibrary.MakeVector2D` ")
        args, depth, cur = [], 0, ""
        for ch in line[i:]:
            if ch == ")" and depth == 0:
                break
            cur += ch
            depth += (ch == "(") - (ch == ")")
            if depth == 0 and ch == ")":
                args.append(cur.strip()); cur = ""
        slot = line[len("(`CanvasPanelSlot.SetPosition` "):].split(" ")[0]
        tail = line[len("(`CanvasPanelSlot.SetPosition` %s (`KismetMathLibrary.MakeVector2D` %s %s))" % (slot, args[0], args[1])):]
        edit(P, "EventGraph/Place", [(line, "(set `self.PopX` %s)\n    (set `self.PopY` %s)\n    (`self.StepAside`)\n    (`CanvasPanelSlot.SetPosition` %s (`KismetMathLibrary.MakeVector2D` (`self.PopX`) (`self.PopY`)))%s" % (args[0], args[1], slot, tail))])
    compile_save(P)

    # --- Lightning Rod
    # the host's Pop never reached a remote player; the frame shows "+N" beside the ball on the collector's own machine
    scope = "EventGraph/SparkTick"
    r = rv(mcp.call(DSL, "Read", assetPath=ref(LR + "BP_MG_LightningRod_GM")["refPath"], scope=scope))["dsl"]
    a = r.find("(`%s.Pop`" % PC)
    if a > 0:
        k = close(r, a)
        ws = len(r[:a]) - len(r[:a].rstrip())
        edit(LR + "BP_MG_LightningRod_GM", scope, [(r[a - ws - 40:k + 1], r[a - ws - 40:a - ws])])
    compile_save(LR + "BP_MG_LightningRod_GM")

    C = LR + "BP_LR_PC"
    var(C, "StunTenths", "Integer")
    new_events(C, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hud", "BP_LR_PC_frame.bp"), encoding="utf-8").read()
               .replace("@PC.", PC + ".").replace("@FR.", FR + ".").replace("@FR`", FR + "`").replace("@FR ", FR + " ").replace("@GS.", GS + ".").replace("@LR", LR[:-1]))
    r = rv(mcp.call(DSL, "Read", assetPath=ref(C)["refPath"], scope="EventGraph/self.ReceiveTick"))["dsl"]
    if "EnsureFrame" not in r:
        a = r.index("(bind _returnvalue (`|CreateWidget`")
        b = r.index("(bind _returnvalue_2 (`GameplayStatics.SpawnSound2D`")
        edit(C, "EventGraph/self.ReceiveTick", [(r[a:b], ""), ("(if (and (not (`self.bLRHud`))", "(`self.EnsureFrame`)\n      (`self.FeedFrame` _asbp_lr_gs)\n      (if (and (not (`self.bLRHud`))")])
    compile_save(C)

    A = LR + "BP_LR_Bolt"
    new_events(A, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hud", "BP_LR_Bolt_frame.bp"), encoding="utf-8").read()
               .replace("@PC`", PC + "`").replace("@PC ", PC + " ").replace("@PC.", PC + ".").replace("@FR.", FR + ".").replace("@FR`", FR + "`").replace("@GS`", GS + "`").replace("@GS.", GS + ".")
               .replace("@PS`", B + "Minigames/Core/BP_Minigame_PS`").replace("@PS.", B + "Minigames/Core/BP_Minigame_PS."))
    r = rv(mcp.call(DSL, "Read", assetPath=ref(A)["refPath"], scope="EventGraph/Fire"))["dsl"]
    a = r.find("(`%s.Pop`" % PC)
    if a < 0:
        return print("already", "BP_LR_Bolt")
    k = close(r, a)
    zap = "(`self.WorldPops` (`KismetStringLibrary.Concat_StrStr` \"ZAP! -\" (`KismetStringLibrary.Conv_IntToString` (`self.Loss`))))"
    edit(A, "EventGraph/Fire", [(r[a:k + 1], "(`self.TellStruck` _asbp_minigame_pc)"),
                                (zap, "(`self.WorldPops` (`KismetMathLibrary.SelectString` (`KismetStringLibrary.Concat_StrStr` \"ZAP! -\" (`KismetStringLibrary.Conv_IntToString` (`self.Loss`))) \"ZAP!\" (> (`self.Loss`) 0)))")])
    r = rv(mcp.call(DSL, "Read", assetPath=ref(A)["refPath"], scope="EventGraph/WorldPops"))["dsl"]
    old = "(bind _returnvalue_2 (`|CreateWidget`"
    edit(A, "EventGraph/WorldPops", [(old, "(`self.TellFeed` _returnvalue)\n          " + old)])
    compile_save(A)


if __name__ == "__main__":
    main()
