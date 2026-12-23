"""Mole in One: nothing reads the moles or the hat once the world is going away on travel. Safe to run again. --save"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
M = "/Game/BallMania/Minigames/MoleInOne/"
PC, GM = M + "BP_MO_PC", M + "BP_MG_MoleInOne_GM"
text = lambda p, s: w.rv(w.mcp.call(w.DSL, "Read", assetPath=w.ref(p)["refPath"], scope="EventGraph/" + s))["dsl"]
if "(if _bsuccess\n    (if (`" + M + "BP_MO_Ball.bHat`" not in text(PC, "FeedHat"):
    w.edit(PC, "EventGraph/FeedHat", [("  (if (`%sBP_MO_Ball.bHat` _asbp_mo_ball)\n    (set `self.HatUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.8)))" % M,
           "  (if _bsuccess\n    (if (`%sBP_MO_Ball.bHat` _asbp_mo_ball)\n      (set `self.HatUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.8))))" % M)])
CAST = "(cast `%sBP_MO_Mole` _array_element_2 :!pure true)" % M
if "(`KismetSystemLibrary.IsValid` _array_element_2)" not in text(GM, "SinkTick"):
    w.edit(GM, "EventGraph/SinkTick", [("    (`self.Advance` %s _returnvalue_2)\n    (if _returnvalue_2\n      (`self.RipenCup` %s))" % (CAST, CAST),
           "    (if (`KismetSystemLibrary.IsValid` _array_element_2)\n      (`self.Advance` %s _returnvalue_2)\n      (if _returnvalue_2\n        (`self.RipenCup` %s)))" % (CAST, CAST))])
for p in (PC, GM):
    print("compile", w.mcp.call(w.BT, "CompileBlueprint", blueprint=w.ref(p)))
print(text(PC, "FeedHat")[-330:], text(GM, "SinkTick")[-1300:])
if "--save" in sys.argv:
    for p in (PC, GM):
        print("saved", w.mcp.py("import unreal\nunreal.EditorAssetLibrary.save_asset('%s', False)" % p))
