"""Which files of these games some editor still holds: python locks.py ButtonIt GateCrashers"""
import glob, sys
for g in sys.argv[1:]:
    held = []
    for f in glob.glob("Content/BallMania/%s/*.u*" % (g if "/" in g else "Minigames/" + g)):
        try: open(f, "r+b").close()
        except OSError: held.append(f.replace("\\", "/").split("/")[-1])
    print(g, "held:", held or "nothing")
