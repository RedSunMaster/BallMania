"""WBP_Briefing, three changes. DrawFoot: "NEEDS 3 PLAYERS" in place of the player count while a game is short of the players it can't start
without. A shared parent: this only edits and compiles it in memory. Save it by name once every other editor is closed.

BP_Minigame_GM.StartMatch starts with anyone there, so a game for 2 or more does let one player start alone, and nothing is
said. A game whose definition asks for 3 or more must refuse the start itself, as BP_MG_UpAndAway_GM does.
While it is short, Ready goes and the host's line reads "Hold for lobby"; BP_UA_PC.ReadyKeys makes the keys match.
DrawInfo: a game with no CatalogueArt gets a plain panel in its accent colour. The Designer's picture (Lightning Rod's card)
used to stay up."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
P, C, K = "/Game/BallMania/UI/WBP_Briefing", "/Game/BallMania/Minigames/Core/", "`KismetStringLibrary.Concat_StrStr`"
read = lambda: w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/DrawFoot"))["dsl"]
d = read()
if '"NEEDS "' not in d:
    line = next(l for l in d.split("\n") if "(`TextBlock.SetText` (`self.ReadyCountText`)" in l)
    a = line.index("Conv_StringToText` ") + len("Conv_StringToText` ")
    now = line[a:-2]                                            # the string shown until today
    minimum = "(`%sBP_MinigameDefinition.MinPlayers` (`%sBP_Minigame_GS.Definition` GS))" % (C, C)
    needs = '(%s "NEEDS " (%s (`KismetStringLibrary.Conv_IntToString` %s) " PLAYERS"))' % (K, K, minimum)
    w.edit(P, "EventGraph/DrawFoot", [(line, line[:a] + "(`KismetMathLibrary.SelectString` %s %s (and (> %s 2) (< _returnvalue %s)))))" % (needs, now, minimum, minimum))])
    print("compile", w.mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=w.ref(P)))
d = read()
if "Hold for lobby" not in d:
    minimum = "(`%sBP_MinigameDefinition.MinPlayers` (`%sBP_Minigame_GS.Definition` GS))" % (C, C)
    short = "(and (> %s 2) (< _returnvalue %s))" % (minimum, minimum)
    pick = "(`KismetMathLibrary.SelectString` \"{start}   Hold for lobby\" \"{start}   Hold to start%s\" " + short + ")"
    w.edit(P, "EventGraph/DrawFoot", [
        ("(`self.ShowPart` (`self.ReadyPill`) (or _breadycheck _returnvalue_2))",
         "(`self.ShowPart` (`self.ReadyPill`) (or (and _breadycheck (not %s)) (and (not _breadycheck) _returnvalue_2)))" % short),
        ("(`self.ShowPart` (`self.HostLine`) (and _breadycheck _returnvalue_2))",
         "(`self.ShowPart` (`self.HostLine`) (and _breadycheck _returnvalue_2))\n  (`/Game/BallMania/UI/WBP_PromptLine.SetLine` (`self.HostLine`) %s)" % (pick % " now")),
        ("(`self.ShowPart` (`self.WaitText`) (and (not _breadycheck) (not _returnvalue_2)))",
         "(`self.ShowPart` (`self.WaitText`) (and (not %s) (and (not _breadycheck) (not _returnvalue_2))))" % short),
        ('(`self.ReadyLine`) "{start}   Hold to start")', "(`self.ReadyLine`) %s)" % (pick % ""))])
    print("compile", w.mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=w.ref(P)))
print(read()[-3300:])

info = lambda: w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/DrawInfo"))["dsl"]
d = info()
if "AccentColour" not in d:
    D = "(`%sBP_MinigameDefinition." % C
    old = d[d.index("    (if (`KismetSystemLibrary.IsValid` " + D + "CatalogueArt` _definition))"):].rstrip()
    art = "(`Image.SetBrushFromTexture` (`self.ClipImage`) %sCatalogueArt` _definition) true)" % D
    assert art in old, old
    # The picture is always set, so none clears the last one; an Image with no texture is a plain white rectangle, which the
    # tint makes the panel. Its size only follows a real picture (matching none would shrink it to nothing).
    new = """    (`Image.SetColorAndOpacity` (`self.ClipImage`) (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0) %sAccentColour` _definition) (`KismetSystemLibrary.IsValid` %sCatalogueArt` _definition))))
    (`Image.SetBrushFromTexture` (`self.ClipImage`) %sCatalogueArt` _definition) (`KismetSystemLibrary.IsValid` %sCatalogueArt` _definition)))))""" % (D, D, D, D)
    w.edit(P, "EventGraph/DrawInfo", [(old, new)])
    print("compile", w.mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=w.ref(P)))
print(info()[-1100:])
