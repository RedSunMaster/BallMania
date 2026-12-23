"""BP_LR_PC.ReadPay: skip the height test while there is no ball (the world is going away on travel). Safe to run again. --save"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
P = "/Game/BallMania/Minigames/LightningRod/BP_LR_PC"
r = w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/ReadPay"))
d = r["dsl"]
if "KismetSystemLibrary.IsValid" not in d:
    a = d.index("  (for _index")
    b = d.index("  (if (`/Game/BallMania/Minigames/LightningRod/BP_LR_GS.bLastStrike`")
    loop = d[a:b].rstrip("\n")
    new = "  (if (`KismetSystemLibrary.IsValid` (`self.K2_GetPawn`))\n" + "\n".join("  " + l for l in loop.split("\n")) + ")"
    print(str(w.mcp.call(w.DSL, "Edit", assetPath=w.ref(P)["refPath"], revision=r["revision"], scope="EventGraph/ReadPay", edits=[dict(oldString=loop, newString=new)]))[:200])
    print("compile", w.mcp.call(w.BT, "CompileBlueprint", blueprint=w.ref(P)))
print(w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/ReadPay"))["dsl"])
if "--save" in sys.argv:
    w.branch_ends.ends(P)
    print("saved", w.mcp.py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % P))
