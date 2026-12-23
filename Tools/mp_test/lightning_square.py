# Lightning Rod, Clockwork Square map: can balls get about, and do the towers, pay and strikes work? 2 windows, about 45 s.
# Open the LightningSquare map first. python Tools/mp_test/run.py Tools/mp_test/lightning_square.py
# host: rolls up the streets without jumping, then rides a tower. client: jumps straight up the walls, then rides another.
import math, time, sys
for q in ('G:/Documents/Projects/BallMania/Tools/blender/assets',):
    if q not in sys.path: sys.path.append(q)
import clockwork_square as C
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/square/'
FLOOR = 2000.0


def at(r, deg): return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1600)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


def mid(k, i):                                            # middle angle of the i-th street up to level k
    s = [x for x in C.STREETS if x[0] == k][i]
    return (s[1] + s[2] / 2.0) * 3.0


def arc(r, a, b, step=14):                               # points along a terrace, the short way round
    d = (b - a + 180) % 360 - 180
    n = max(1, int(abs(d) / step))
    return [at(r, a + d * (i + 1) / n) for i in range(n)]


a1, a2, a3 = mid(1, 2), mid(2, 0), mid(3, 3)
roll = [at(150, a1), at(330, a1), at(610, a1)] + arc(600, a1, a2) + [at(960, a2)] + arc(960, a2, a3) + [at(1310, a3)]
T = C.layout()['towers']
hop = [at(100, 150), at(560, 150), at(860, 150), at(1240, 150)]
res, legs = {}, {}
try:
    await start_pie(2, timeout=30)
    S = srv(); Cw = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    res['spawn'] = [r1(mypawn(w).get_actor_location()) for w in (S, Cw)]
    towers = sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BP_MovingPlatform' in a.get_class().get_name()],
                    key=lambda a: math.degrees(math.atan2(a.get_actor_location().y, a.get_actor_location().x)) % 360)
    st = {'host': dict(w=S, path=list(roll), i=0, jump=False, tower=3), 'client': dict(w=Cw, path=list(hop), i=0, jump=True, tower=2)}
    for who in st: st[who].update(t0=time.monotonic(), done=None, stuck=0.0, zmax=-9e9, zmin=9e9, last=None, rode=[9e9, -9e9], shots=set(), strikes=0, inward=[])
    seq = gsv('StrikeSeq') or 0; t0 = time.monotonic(); hit_at = {}
    while time.monotonic() - t0 < 42:
        t = time.monotonic() - t0
        for who, s in st.items():
            p = mypawn(s['w'])
            if not p: continue
            l = p.get_actor_location(); z = l.z - FLOOR; r = math.hypot(l.x, l.y)
            s['zmax'] = max(s['zmax'], z); s['zmin'] = min(s['zmin'], z)
            if s['done'] is None:
                to = s['path'][s['i']]
                d = math.hypot(to[0] - l.x, to[1] - l.y)
                if d < 70:
                    s['i'] += 1
                    if s['i'] == len(s['path']): s['done'] = round(t, 1); s['z_at_top'] = round(z)
            else:
                k = s['tower']; tw = towers[k]; to = T[k][:2]; d = math.hypot(to[0] - l.x, to[1] - l.y)
                if d < 180:
                    off = gp(tw, 'Offset'); gap = z - off
                    if abs(gap) < 120: s['rode'] = [min(s['rode'][0], off), max(s['rode'][1], off)]; s.setdefault('gap', []).append(gap)
                    for nm, cond in (('up', gp(tw, 'State') == 2), ('low', gp(tw, 'State') == 0)):
                        if cond and nm not in s['shots']: s['shots'].add(nm); await vp(s['w'], 'pie_%s_%s' % (who, nm))
            if d > 40: p.add_movement_input(u.Vector((to[0] - l.x) / d, (to[1] - l.y) / d, 0), 1.0, False)
            v = p.get_velocity(); sp = math.hypot(v.x, v.y)
            if d > 120 and sp < 60:
                s['stuck'] += 0.03
                if s['jump'] or s['done'] is not None: p.call_method('Jump')
            if s['jump'] and s['done'] is None and d < 330 and sp > 200 and abs(v.z) < 5: p.call_method('Jump')
        if (gsv('StrikeSeq') or 0) != seq:
            seq = gsv('StrikeSeq'); hit_at[seq] = (t, {q.get_name(): math.hypot(q.get_actor_location().x, q.get_actor_location().y) for q in gsv('StrikeBalls') if q})
        for k, (th, b) in list(hit_at.items()):
            if b and 1.5 < t - th < 1.6:
                for n, r0 in b.items():
                    q = next((c for c in chars(S, 'LR_Ball') if c.get_name() == n), None)
                    if q: res.setdefault('strike_r_before_after', []).append((round(r0), round(math.hypot(q.get_actor_location().x, q.get_actor_location().y))))
                b.clear()
        if all(q['done'] is not None and q['rode'][1] - q['rode'][0] > 150 for q in st.values()) and len(res.get('strike_r_before_after', [])) >= 3: break
        await asyncio.sleep(0.03)
    res['ran_s'] = round(time.monotonic() - t0)
    for who, s in st.items():
        g = s.get('gap', [0]); res[who] = dict(climb_s=s['done'], z_at_top=s.get('z_at_top'), legs='%d/%d' % (s['i'], len(s['path'])), stuck_s=round(s['stuck'], 1), z=(round(s['zmin']), round(s['zmax'])),
                         tower_ridden=[round(x) for x in s['rode']], ball_above_tower=(round(min(g)), round(max(g))))
    res['strikes'] = len(hit_at); res['points'] = pts()
finally:
    stop_pie(2)
res
