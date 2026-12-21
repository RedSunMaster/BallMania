"""Check projected raised numerals from board_puck_view.py telemetry.

Run with Python and one or more Saved/MpTest/puck{0,1}.json paths.
Use the same 90-degree 16:9 reference frustum for both machines.
All centres in that frustum count, even if another object hides them.
"""
import json
import sys
from collections import Counter
from math import atan2, cos, degrees, radians, sin
from pathlib import Path


def audit(path):
    meshes, samples = json.loads(Path(path).read_text())
    for name, vertices in meshes.items():
        # Vertical bars have ends at X = -47 +/- 22.5. A three has
        # its only long digit stroke on the right (+Y). Eight has both.
        bars = {round(y) for x,y,z in vertices if abs(x+24.5)<.1 and y>0}
        assert bars == ({3,12,26,35} if name in ('Cyan','Brown') else {26,35}), (name,bars)
    stats = Counter()
    worst = []
    min_right = 1
    for label, tag, eye, yaw, pitch, roll, targets in samples:
        assert abs(roll)<.01
        y,p = radians(yaw), radians(pitch)
        for name, kind, pos, scale, angle, tilt, bank in targets:
            assert min(scale)>0 and abs(tilt)+abs(bank)<.01
            delta = radians(angle-yaw)
            x0,y0,z0 = [q-r for q,r in zip(pos,eye)]
            z0 += 29.5
            x = -x0*sin(y)+y0*cos(y)
            h = x0*cos(y)+y0*sin(y)
            d = h*cos(p)+z0*sin(p)
            v = z0*cos(p)-h*sin(p)
            stats['pairs'] += 1
            stats['move' if label.startswith('move') else 'turn'] += 1
            stats[tag] += 1
            min_right = min(min_right,cos(delta))
            stats['right dot failures'] += cos(delta)<=0
            if d<=0 or abs(x)>=d or abs(v)>=d*9/16:
                continue
            stats['in frame'] += 1
            stats[kind] += 1
            # Perspective divide derivative on the ink plane. +X is the
            # local up stroke, +Y points right. Omit common 1/depth factor.
            a,b = x*cos(p)/d,-sin(p)-v*cos(p)/d
            right_x = cos(delta)+a*sin(delta)
            right_y = -b*sin(delta)
            up_x = sin(delta)-a*cos(delta)
            up_y = b*cos(delta)
            det = right_x*up_y-up_x*right_y
            slope = abs(degrees(atan2(up_x,up_y)))
            stats['handedness failures'] += det<=0
            stats['projected right failures'] += right_x<=0
            stats['up failures'] += slope>45
            stats['camera yaw alone >45'] += abs(degrees(atan2(-a,b)))>45
            worst.append((round(slope,2),label,tag,name))
    print(path,dict(stats),'minimum right dot',round(min_right,4),'worst',max(worst))
    return not any(stats[k] for k in stats if k.endswith('failures'))


if __name__ == '__main__':
    results = [audit(path) for path in sys.argv[1:]]
    sys.exit(0 if results and all(results) else 1)
