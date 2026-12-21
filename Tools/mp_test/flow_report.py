"""Summarise Saved/MpTest/flow.json or jarflow.json camera samples: speed per second and frame-to-frame jumps.
    python Tools/mp_test/flow_report.py Saved/MpTest/flow.json"""
import json, math, sys
d = json.load(open(sys.argv[1]))
if 'intro' in d:
    ia = d['checks']['intro']['at']
    rows = {1: [], 2: []}
    for t, h, c, st, _ in d['intro']:
        rows[1].append((t, h)); rows[2].append((t, c))
else:
    rows = {1: [(r[0], r[1]) for r in d['rows']], 2: [(r[0], r[2]) for r in d['rows']]}
for side in (1, 2):
    r = []
    for t, c in rows[side]:
        if c and (not r or c != r[-1][1]):
            r.append((t, c))
    v = []
    for (t0, a), (t1, b) in zip(r, r[1:]):
        dt = t1 - t0
        if dt > 0.1:  # a screenshot stall in the sampler, not a frame
            continue
        v.append((t1, math.dist(a[:3], b[:3]) / dt))
    print('host' if side == 1 else 'client', 'frames', len(r))
    for t in range(int(v[0][0]), int(v[-1][0]) + 1):
        sel = [x[1] for x in v if t <= x[0] < t + 1]
        if sel:
            print('  t=%3d speed avg %6.0f max %6.0f' % (t, sum(sel) / len(sel), max(sel)))
    # a jump: one frame much faster than both neighbours
    j = [(round(v[i][0], 2), round(v[i][1])) for i in range(1, len(v) - 1)
         if v[i][1] > 1000 and v[i][1] > 2.0 * max(v[i - 1][1], v[i + 1][1])]
    print('  spikes', j[:10])
