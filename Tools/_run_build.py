import sys
sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
import unreal
import race_course_gen as g
if unreal.EditorAssetLibrary.does_asset_exist("/Game/BallMania/Minigames/Race/Courses/SM_TestRibbon"):
    unreal.EditorAssetLibrary.delete_asset("/Game/BallMania/Minigames/Race/Courses/SM_TestRibbon")
for n, s, p in g.COURSES_LIST:
    b = g.build_course(n, s, p)
    xs = [q[0] for q in b.trace]; ys = [q[1] for q in b.trace]; zs = [q[2] for q in b.trace]
    unreal.log("BUILT %s plan=%s x[%d,%d] y[%d,%d] z[%d,%d]" % (n, b.plan, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
