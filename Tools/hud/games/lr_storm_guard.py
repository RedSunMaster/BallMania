"""BP_LR_Storm: an IsValid check on the game state, which is already going while the world travels. Run once; safe again. --save"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
P = "/Game/BallMania/Minigames/LightningRod/BP_LR_Storm"
r = w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"], scope="EventGraph/self.ReceiveTick"))
old, new = "(if _bsuccess\n", "(if (`KismetSystemLibrary.IsValid` _asbp_lr_gs)\n"
if old in r["dsl"]:
    print(str(w.mcp.call(w.DSL, "Edit", assetPath=w.ref(P)["refPath"], revision=r["revision"], scope="EventGraph/self.ReceiveTick", edits=[dict(oldString=old, newString=new)]))[:600])
    print("compile", w.mcp.call(w.BT, "CompileBlueprint", blueprint=w.ref(P)))
print(w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(P)["refPath"]))["dsl"][:3400])
if "--save" in sys.argv:
    print("saved", w.mcp.py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % P))
