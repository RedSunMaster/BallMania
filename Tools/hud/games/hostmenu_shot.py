"""WBP_HostMenu.Refresh: the small picture of the chosen game is its Icon, else its CatalogueArt, else hidden. It used to set
whatever Icon held, so a game with none (Zombie Tag) showed a blank white box.
A shared menu: this only edits and compiles it in memory. Save it by name once every other editor is closed."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
P, C = "/Game/BallMania/Lobby/WBP_HostMenu", "/Game/BallMania/Minigames/Core/"
read = lambda: w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/Refresh"))["dsl"]
CHOSEN = "(`%sBP_BallMania_GI.Chosen` _asbp_ball_mania_gi)" % C
ICON, ART = ("(`%sBP_MinigameDefinition.%s` %s)" % (C, k, CHOSEN) for k in ("Icon", "CatalogueArt"))
VALID = "(`KismetSystemLibrary.IsValid` %s)"
d = read()
if ART not in d:
    shot = "    (`Image.SetBrushFromTexture` (`self.GameShot`) %s false)" % ICON
    show = '    (`self.SetVisibility` (`self.GameShot`) "HitTestInvisible")'
    assert d.count(shot) == 1 and d.count(show) == 1
    brush = '      (`Image.SetBrushFromTexture` (`self.GameShot`) %s false)'
    w.edit(P, "EventGraph/Refresh", [
        (shot + "\n", ""),
        (show, "\n".join(["    (if %s" % (VALID % ICON), brush % ICON,
                          "      (elif %s" % (VALID % ART), "  " + brush % ART + "))",
                          "    (if (or %s %s)" % (VALID % ICON, VALID % ART),
                          '      (`self.SetVisibility` (`self.GameShot`) "HitTestInvisible")',
                          '      (else\n        (`self.SetVisibility` (`self.GameShot`) "Collapsed")))']))])
    print("compile", w.mcp.call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint=w.ref(P)))
t = read()
print("\n".join(l for l in t.split("\n") if "GameShot" in l or "CardName" in l))
