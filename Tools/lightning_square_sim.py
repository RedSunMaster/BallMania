"""Bot simulation of Lightning Rod's rules on the Clockwork Square layout (no engine needed).

    python Tools/lightning_square_sim.py

Checks the LAYOUT, not the feel: does one spot win, do players meet, does the highest place move, at 2 to 12 players.
Bots have three habits: chaser (rides towers, bails late), lurker (sits one step under the top), camper (parks on the
top terrace and never moves). Distances in cm. Rules copied from docs/minigames/lightning-rod.md.
"""
import math, random, statistics as st, sys

LEVELS = (0, 160, 320, 480)
BANDS = (150, 300, 450, 570)                  # surface heights that pay 1, 2, 3, 4
SPEED, DT = 650.0, 0.05


class Arena:
    def __init__(s, R=1550.0, moving=True, tower_r=150.0, hold_low=6., rise=4., hold_high=6., sink=4., low=500., high=755., live=4):
        s.R, s.moving, s.tr = R, moving, tower_r
        s.t = (hold_low, rise, hold_high, sink); s.low, s.high, s.live = low, high, live
        k = R / 1550.0
        s.rings = (380 * k, 760 * k, 1130 * k)
        s.towers = [(1330 * k * math.cos(math.radians(a)), 1330 * k * math.sin(math.radians(a))) for a in (20, 118, 205, 295)]

    def tower_z(s, i, t):
        a, b, c, d = s.t; T = a + b + c + d
        if not s.moving: return s.high - 20 * i
        if s.live == 2 and i % 2 or s.live == 1 and i: return s.low - 60          # parked for a small group
        p = (t + i * T / 4) % T
        if p < a: return s.low
        if p < a + b: return s.low + (s.high - s.low) * (p - a) / b
        if p < a + b + c: return s.high
        return s.high - (s.high - s.low) * (p - a - b - c) / d

    def tower_at(s, x, y):
        for i, (tx, ty) in enumerate(s.towers):
            if (x - tx) ** 2 + (y - ty) ** 2 < s.tr ** 2: return i
        return -1

    def z(s, x, y, t):
        i = s.tower_at(x, y)
        if i >= 0: return s.tower_z(i, t)
        r = math.hypot(x, y)
        return LEVELS[sum(r > q for q in s.rings)]


def band(z): return sum(z >= b for b in BANDS)


def play(ar, habits, rnd):
    n = len(habits); P = []
    for i, h in enumerate(habits):
        a = 2 * math.pi * i / n + rnd.random()
        P.append(dict(h=h, x=300 * math.cos(a), y=300 * math.sin(a), vx=0, vy=0, z=0., pts=0, imm=-9, stun=-9, air=0., goal=None,
                      gt=0, bail=rnd.uniform(.5, 1.6) if h == 'chaser' else rnd.uniform(1.2, 2.4), struck=0, bands=[0] * 5, met=0, side=rnd.random()))
    sparks = []; t = 0.; strike = rnd.uniform(5, 6.5); rodspots = []; lead = None; changes = 0; at75 = None; nextpay = 1.; coll = 0
    alone = 0; ticks = 0
    while t < 60:
        t += DT; left = 60 - t
        cap = max(1, n // 2); base = math.ceil(n / 4) + (2 if left < 8 else 1 if left < 15 else 0); N = min(cap, base)
        order = sorted(range(n), key=lambda i: (-round((P[i]['z'] + P[i]['air']) / 15), -P[i]['pts']))
        cand = [i for i in order if P[i]['imm'] < t]
        hot = set(cand[:N])
        for i, p in enumerate(P):
            if p['stun'] > t: p['vx'] *= .96; p['vy'] *= .96
            else:
                tl = strike - t
                if p['h'] == 'camper':
                    if p['goal'] is None:
                        a = 2 * math.pi * p['side']; p['goal'] = (ar.R * .93 * math.cos(a), ar.R * .93 * math.sin(a), -1)
                elif i in hot and tl < p['bail'] and rnd.random() < .5:      # duck: roll down towards the middle
                    r = math.hypot(p['x'], p['y']) or 1; k = max(0, r - 420) / r
                    p['goal'] = (p['x'] * k, p['y'] * k, -1); p['gt'] = strike + .1
                elif t > p['gt']:
                    p['gt'] = t + rnd.uniform(.4, .9)
                    best = None
                    near = [(math.hypot(q['x'] - p['x'], q['y'] - p['y']), q) for q in sparks]
                    opts = []
                    for k, (tx, ty) in enumerate(ar.towers):
                        d = math.hypot(tx - p['x'], ty - p['y']); eta = d / SPEED + .3
                        now = ar.tower_at(p['x'], p['y']) == k
                        if not now and ar.tower_z(k, t + eta) - 480 > 225: continue
                        crowd = sum(ar.tower_at(q['x'], q['y']) == k for q in P if q is not p)
                        v = sum(band(ar.tower_z(k, t + eta + s)) for s in (1, 3, 5, 7)) / 4 * (1 - eta / 9) - .35 * max(0, crowd - 1)
                        if p['h'] == 'lurker': v -= 1.1 * (ar.tower_z(k, t + 2) > 700)
                        opts.append((v + rnd.uniform(-.3, .3), (tx + rnd.uniform(-60, 60), ty + rnd.uniform(-60, 60), k)))
                    r = math.hypot(p['x'], p['y']) or 1; a = math.atan2(p['y'], p['x']) + rnd.uniform(-.6, .6)
                    opts.append((2.7 * (1 - abs(ar.R * .85 - r) / SPEED / 9) + rnd.uniform(-.3, .3), (ar.R * .85 * math.cos(a), ar.R * .85 * math.sin(a), -1)))
                    for d, q in near:
                        if d < 900: opts.append((q['v'] * 1.2 - d / 400, (q['x'], q['y'], -1)))
                    p['goal'] = max(opts, key=lambda o: o[0])[1]
                gx, gy, _ = p['goal']; dx, dy = gx - p['x'], gy - p['y']; d = math.hypot(dx, dy)
                sp = min(SPEED, d * 4)
                wx, wy = (dx / d * sp, dy / d * sp) if d > 5 else (0, 0)
                p['vx'] += (wx - p['vx']) * .16; p['vy'] += (wy - p['vy']) * .16
            nx, ny = p['x'] + p['vx'] * DT, p['y'] + p['vy'] * DT
            r = math.hypot(nx, ny)
            if r > ar.R: nx *= ar.R / r; ny *= ar.R / r
            nz = ar.z(nx, ny, t)
            up = nz - p['z']
            if up > 225: p['vx'] *= -.3; p['vy'] *= -.3; nz = ar.z(p['x'], p['y'], t)      # too tall to jump: bounce off
            else:
                if up > 45: p['air'] = 90; p['vx'] *= .75; p['vy'] *= .75                 # a jump, and what it costs
                p['x'], p['y'] = nx, ny
            p['z'] = nz; p['air'] = max(0, p['air'] - 250 * DT)
        for i in range(n):
            for j in range(i):
                a, b = P[i], P[j]; dx, dy = a['x'] - b['x'], a['y'] - b['y']; d = math.hypot(dx, dy) or 1
                if d < 55 and abs(a['z'] - b['z']) < 60:
                    coll += 1; f = 420
                    a['vx'] += dx / d * f; a['vy'] += dy / d * f; b['vx'] -= dx / d * f; b['vy'] -= dy / d * f
        for p in P:
            ticks += 1
            if n > 1 and min(math.hypot(p['x'] - q['x'], p['y'] - q['y']) for q in P if q is not p) < 600: p['met'] += 1
            for q in sparks[:]:
                if math.hypot(q['x'] - p['x'], q['y'] - p['y']) < 80: p['pts'] += q['v']; sparks.remove(q)
        sparks = [q for q in sparks if q['t'] > t]
        if t >= nextpay:
            nextpay += 1
            for p in P: b = band(p['z'] + p['air']); p['bands'][b] += 1; p['pts'] += b
            l = max(range(n), key=lambda i: P[i]['pts'])
            if lead is not None and l != lead and P[l]['pts'] > P[lead]['pts']: changes += 1; lead = l
            elif lead is None: lead = l
            if at75 is None and t > 45: at75 = lead
        if t >= strike:
            for i in list(hot):
                p = P[i]; loss = int(p['pts'] / 3); p['pts'] -= loss; p['imm'] = t + 2; p['stun'] = t + 1; p['struck'] += 1
                r = math.hypot(p['x'], p['y']) or 1; rodspots.append((math.degrees(math.atan2(p['y'], p['x'])) % 360, p['z']))
                p['vx'] = -p['x'] / r * 1300; p['vy'] = -p['y'] / r * 1300
                c = min(8, loss)
                for k in range(c):
                    a = rnd.random() * 6.283; d = rnd.uniform(300, 900); x = p['x'] * .55 + d * math.cos(a) * .7; y = p['y'] * .55 + d * math.sin(a) * .7
                    q = math.hypot(x, y)
                    if q > ar.R - 60: x *= (ar.R - 60) / q; y *= (ar.R - 60) / q
                    sparks.append(dict(x=x, y=y, v=loss // c + (loss % c if k == 0 else 0), t=t + 10))
            strike = t + (3 if left < 15 else 2 + rnd.uniform(5, 6.5))
    w = max(range(n), key=lambda i: P[i]['pts'])
    return dict(P=P, w=w, changes=changes, held=at75 == w, coll=coll / n, met=sum(p['met'] for p in P) / ticks, rods=rodspots)


def one(job):
    """One round (a pool job). Seeded by its own number, so the answer does not depend on how jobs are shared out."""
    c, kw, n, mix, g = job
    h = [mix[(i + g) % len(mix)] for i in range(n)]
    r = play(Arena(**kw), h, random.Random(g * 1009 + n))
    q = [0] * 4
    for a, z in r['rods']: q[int(a // 90) % 4] += 1
    s = [p['struck'] for p in r['P']]
    return c, n, dict(win=h[r['w']], pts=[(p['h'], p['pts']) for p in r['P']], bands=[sum(p['bands'][b] for p in r['P']) for b in range(5)],
                      ch=r['changes'], held=r['held'], coll=r['coll'], met=r['met'], q=q, share=max(s) / max(1, sum(s)))


def show(name, n, rs):
    m = lambda k: st.mean(r[k] for r in rs)
    pts, wins = {}, {}
    for r in rs:
        wins[r['win']] = wins.get(r['win'], 0) + 1
        for h, v in r['pts']: pts.setdefault(h, []).append(v)
    b = [sum(r['bands'][i] for r in rs) for i in range(5)]; q = [sum(r['q'][i] for r in rs) for i in range(4)]
    print('%-14s n=%2d rounds %d | pts %s | wins%% %s | lead changes %.1f | leader at 45 s wins %2.0f%% | hits/player %.1f | someone within 6 m %2.0f%% | most-struck %2.0f%% | time at pay 0-4 %s | strikes by quarter %s' % (
        name, n, len(rs), {k: round(st.mean(v)) for k, v in sorted(pts.items())}, {k: round(100 * v / len(rs)) for k, v in sorted(wins.items())},
        m('ch'), 100 * m('held'), m('coll'), 100 * m('met'), 100 * m('share'), [round(100 * x / sum(b)) for x in b], [round(100 * x / max(1, sum(q))) for x in q]))


ALL, NOCAMP = ('chaser', 'lurker', 'camper'), ('chaser', 'lurker')
T = dict(R=1400., tower_r=230.)
CASES = [('4 towers', T, ALL, (2, 3, 8, 12)), ('  no campers', T, NOCAMP, (2, 3, 4)), ('2 towers live', dict(T, live=2), NOCAMP, (2, 3, 4)), ('1 tower live', dict(T, live=1), NOCAMP, (2, 3))]

if __name__ == '__main__':
    import os, time
    from concurrent.futures import ProcessPoolExecutor
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    jobs = [(c[0], c[1], n, c[2], g) for c in CASES for n in c[3] for g in range(rounds)]
    jobs.sort(key=lambda j: -j[2])                                     # big rounds first, so no core is left with a long tail
    t0 = time.time(); out = {}
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) // 2)) as ex:
        for c, n, r in ex.map(one, jobs, chunksize=4): out.setdefault((c, n), []).append(r)
    for c in CASES:
        for n in c[3]: show(c[0], n, out[c[0], n])
        print()
    print('%.0f s' % (time.time() - t0))
