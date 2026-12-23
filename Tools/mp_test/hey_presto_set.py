"""python Tools/mp_test/run.py Tools/mp_test/hey_presto_set.py with HeyPresto open. One window, so nobody swaps.
PART='walls' or PART='falls' in front runs one half: a round lasts 60 s, so each half needs its own.
Rolls the ball round the stage's edge, pressing outward at every wall and corner, then checks it can roll away again and that it
falls and returns at the pit and both trapdoors. About a minute."""
import json, math, time
from pathlib import Path
G = u.GameplayStatics
PART = globals().get('PART', 'walls')
LAY = json.loads(Path('G:/Documents/Projects/BallMania/Saved/new_games/hey-presto/environment/layout.json').read_text(encoding='utf-8'))


async def go():
    out = dict(problems=[], sticks=[], falls=[])
    st = u.get_default_object(u.LevelEditorPlaySettings)
    before = {k: gp(st, k) for k in ['play_number_of_clients', 'play_net_mode', 'run_under_one_process']}
    try:
        assert await start_pie(1)
        w = srv()
        await asyncio.sleep(1)
        gm().call_method('StartMatch'); await asyncio.sleep(.6)
        if gsv('Phase') != 1: gm().call_method('StartRound')
        await asyncio.sleep(1); assert gsv('Phase') == 1

        def at():
            p = mypawn(w)
            return p.get_actor_location() if p else None

        async def push(d, secs, stop=None):
            t = time.monotonic(); lo = 9999
            while time.monotonic() - t < secs:
                p = mypawn(w)
                if p:
                    q = d(p.get_actor_location()) if callable(d) else d
                    k = max(1e-3, math.hypot(*q)); p.add_movement_input(u.Vector(q[0]/k, q[1]/k, 0), 1.0, True)
                    l = p.get_actor_location(); lo = min(lo, l.z)
                    if abs(l.x) > 1002 or l.y > 652 or l.y < -930: out['problems'].append(('outside', r1(l)))
                    if stop and stop(l): break
                await asyncio.sleep(0)
            return lo

        def to(x, y): return lambda l: (x - l.x, y - l.y)
        # points just inside the walls, each with the way out; reached over the boards by y 400 or the middle
        spots = [((0, 610), (0, 1)), ((560, 600), (.4, 1)), ((790, 430), (1, 1)), ((950, 270), (1, .4)), ((960, -100), (1, 0)), ((960, -350), (1, -.1)),
                 ((960, -100), (1, 0)), ((790, 430), (1, 1)), ((0, 500), (0, 1)), ((-560, 600), (-.4, 1)), ((-790, 430), (-1, 1)), ((-950, 270), (-1, .4)),
                 ((-960, -100), (-1, 0)), ((-960, -350), (-1, -.1)), ((-960, -100), (-1, 0)), ((-790, 430), (-1, 1)), ((0, 500), (0, 1))]
        for (x, y), d in spots if PART == 'walls' else []:
            await push(to(x, y), 2.5, lambda l: math.hypot(l.x - x, l.y - y) < 60)
            await push(d, .7)
            out['ended'] = gsv('Phase') != 1; a = at(); await push((-d[0], -d[1]), .45); b = at()
            moved = math.hypot(b.x - a.x, b.y - a.y) if a and b else -1
            out['sticks'].append((r1(a), round(moved)))
            if moved < 40: out['problems'].append(('stuck', r1(a), round(moved)))
        for name, x, y in [('pit', 0, -800)] + [('trap', *c) for c in LAY['trapdoors']['centres']] if PART == 'falls' else []:
            await push(to(0, 450), 2, lambda l: abs(l.x) < 80 and l.y > 380)
            lo = await push(to(x, y), 3.0, lambda l: l.z < 1830)
            await asyncio.sleep(3.2)
            out['ended'] = gsv('Phase') != 1; p = at(); out['falls'].append((name, round(lo), r1(p) if p else None))
            if lo > 1900 or not p or p.z < 2000: out['problems'].append(('fall', name, round(lo)))
    except Exception as e:
        out['error'] = repr(e)
    finally:
        if worlds():
            stop_pie()
            for _ in range(50):
                await asyncio.sleep(.1)
                if not worlds(): break
        for k, v in before.items(): st.set_editor_property(k, v)
    return json.dumps(out)

await go()
