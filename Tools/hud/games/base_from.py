"""Record the hashes of the events the drafts replace or delete, from the DSL dumps they were written against:
python base_from.py <folder of dumps whose first line is "; /Game/path">"""
import glob, json, os, sys
from kit import HERE, digest, entries

out = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "BP_*.bp")) + glob.glob(os.path.join(sys.argv[1], "WBP_*.bp"))):
    t = open(f, encoding="utf-8").read()
    p = t.split("\n", 1)[0][1:].strip()
    out.update({p + ":" + n: digest(e) for n, e in entries(t).items()})
keep = {k: v for k, v in out.items() if any(s in k for s in (
    "BP_Sumo_PC:", "BP_Sumo_Ball:Smash", "BP_ZT_PC:self.ReceiveTick", "BP_BI_PC:self.ReceiveTick", "BP_RRR_PC:self.ReceiveTick",
    "WBP_RRR_HUD:", "WBP_GC_HUD:"))}
json.dump(keep, open(os.path.join(HERE, "base.json"), "w"), indent=1)
print(len(keep), "events")
