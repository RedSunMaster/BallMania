"""Mole in One: tee, hold to charge, putter swing. Real Left Shift and WASD presses, one Play session per run (about 60 s).

    python Tools/mp_test/mio_putt.py --part look  --lag 0       tee, club and arrow, pictures from both machines
    python Tools/mp_test/mio_putt.py --part putt  --lag 150     WASD does nothing; hold time against distance; aim; corrections
    python Tools/mp_test/mio_putt.py --part rules --lag 50      hold before GO, no putt while rolling, knocked while charging, sunk, pause
    python Tools/mp_test/mio_putt.py --part round --lag 50      three test players putt at the moles for 55 s: putts, sinks, TOO FAST, steals
    ... --who host | client (whose ball putts), --check (offline: does it compile)

Needs the editor open with its MCP server and PIE stopped. Results: Saved/playtest25/mole-in-one/runs/*.json
"""
import argparse, ast, json, pathlib, sys, time

EDITOR = r'''
import json, math, re, time, os
MAP = '/Game/BallMania/Minigames/MoleInOne/MoleInOne'
FLOOR, LAG, WHO = 2027., A['lag'], A['who']
LOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
G = u.GameplayStatics
st = u.get_default_object(u.LevelEditorPlaySettings)
KEEP = {k: st.get_editor_property(k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
assert not worlds(), 'PIE is already running'
out = dict(A, rows=[], bad=[])
N = 4 if A['part'] == 'round' else 2
def balls(w): return chars(w, 'MO_Ball')
def seat(b): return gp(gp(b, 'player_state'), 'BallIndex')
def twin(w, n): return next((x for x in balls(w) if seat(x) == n), None)
def flat(v): return (v.x*v.x+v.y*v.y)**.5
def off(p, q): return ((p.x-q.x)**2+(p.y-q.y)**2)**.5
def pc(w): return G.get_player_controller(w, 0)
def note(**k): out['rows'].append(k)
def check(ok, what):
    if not ok: out['bad'].append(what)
def errors(at):
    with open(LOG, 'rb') as f:
        f.seek(at); t = f.read().decode('utf-8', 'ignore')
    return t
async def until(f, secs, what):
    t = time.monotonic()
    while not f():
        assert time.monotonic()-t < secs, 'timed out: '+what
        await asyncio.sleep(.02)
PUTS = []
def put(n, x, y, yaw):
    PUTS.append((x, y))
    for w in worlds():
        b = twin(w, n)
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, FLOOR), False, True)
        if mypawn(w) == b:
            pc(w).set_control_rotation(u.Rotator(0, gp(pc(w), 'startPitch'), yaw))
async def still(n, secs=6):
    await until(lambda: all(flat(twin(w, n).get_velocity()) < 45 for w in worlds()), secs, 'at rest')
AT0 = os.path.getsize(LOG)
try:
    if 'MoleInOne' not in u.EditorLevelLibrary.get_editor_world().get_name():
        assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'the open map has unsaved changes'
        L.load_level(MAP)
        await asyncio.sleep(1.5)
    assert await start_pie(N, 30), 'PIE did not start'
    await until(lambda: len(worlds()) == N and all(mypawn(w) for w in worlds()) and 'MoleInOne' in gm().get_class().get_name(), 20, 'both players')
    set_lag(LAG)
    H = srv(); C = next(w for w in worlds() if w != H)
    W, O = (C, H) if WHO == 'client' else (H, C)
    await asyncio.sleep(.8)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1)
    me, ot = seat(mypawn(W)), seat(mypawn(O))
    own, host, seen = twin(W, me), twin(H, me), twin(O, me)
    P = pc(W)
    for w in worlds():
        for b in balls(w):
            check(gp(b, 'bOnTee') and gp(b, 'bTeeOn') and gp(b, 'TeeNow') == 20, 'not on the tee: %s' % b.get_name())
    if A['part'] == 'look':
        await shot(W, 'mio25_tee_countdown')
    early = None
    if A['part'] == 'rules' and gsv('Phase') == 0:
        early = kick(W, ['LeftShift'], 1.6)
        await asyncio.sleep(.5)
        check(not gp(own, 'bOwnCharge'), 'charging before GO')
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    await until(lambda: gsv('Phase') == 1, 10, 'the round')
    if early:
        await asyncio.sleep(.5)
        check(gp(own, 'bOwnCharge'), 'a hold from before GO did not start the charge')
        await until(lambda: not gp(own, 'bOwnCharge'), 3, 'the early putt')
        t, v = time.monotonic(), 0
        while time.monotonic()-t < .5:
            v = max(v, flat(own.get_velocity())); await asyncio.sleep(0)
        await early
        note(early_putt=round(v), early_power=round(gp(P, 'PuttPower'), 2), refused=gp(host.get_controller(), 'BoostRefusals'))
        check(v > 200, 'the early hold did not putt')
    if A['part'] == 'look':
        await asyncio.sleep(.6)
        await shot(W, 'mio25_tee')
        k = kick(W, ['LeftShift'], 1.75)
        await asyncio.sleep(.35); await shot(W, 'mio25_charge_a'); note(a=gp(own, 'ChargeShown'))
        await asyncio.sleep(.35); await shot(W, 'mio25_charge_b'); note(b=gp(own, 'ChargeShown'))
        await until(lambda: gp(own, 'ChargeShown') >= 1, 3, 'full charge'); await shot(W, 'mio25_charge_c')
        await k
        await until(lambda: flat(own.get_velocity()) > 300, 2, 'the putt'); await shot(W, 'mio25_putt')
        await still(me)
        put(me, 0, -738, 0); put(ot, -100, -300, -70)
        await asyncio.sleep(.8)
        k = kick(W, ['LeftShift'], 1.7)
        await asyncio.sleep(1.2); await shot(O, 'mio25_other_charge'); note(other=gp(seen, 'ChargeShown'), other_yaw=gp(seen, 'PutterYaw'))
        await k; await shot(O, 'mio25_other_swing')
    if A['part'] == 'putt':
        p0 = own.get_actor_location()
        await key(W, ['W'], .5); await key(W, ['D'], .4)
        note(wasd_moved=round(off(p0, own.get_actor_location()), 1), tee_kept=gp(own, 'bTeeOn'))
        check(off(p0, own.get_actor_location()) < 1, 'WASD moved the ball')
        for i, (x, y, yaw, hold) in enumerate([(-1570, -738, 0, .06), (-1570, -738, 0, .5), (-1570, -738, 0, .9), (-1570, -738, 0, 1.3), (-1570, -738, 0, 1.7), (1500, -738, 180, 1.0)]):
            put(me, x, y, yaw); put(ot, 325, 1290, 0)
            await asyncio.sleep(.35+2*LAG/1000); await still(me)
            await until(lambda: gp(P, 'bPuttReady'), 3, 'ready')
            at, a0, h0 = os.path.getsize(LOG), own.get_actor_location(), gp(host, 'LastBoostTime') if False else 0
            k = kick(W, ['LeftShift'], hold)
            await until(lambda: gp(own, 'bOwnCharge'), 2, 'charge'); t0 = time.monotonic()
            pw = 0.
            while gp(own, 'bOwnCharge'):
                pw = max(pw, gp(own, 'ChargeShown')); await asyncio.sleep(0)
            t1 = time.monotonic(); top = topo = htop = jump = 0.; prev = None; went = None
            while time.monotonic()-t1 < 5.2:
                p, v = own.get_actor_location(), flat(own.get_velocity())
                if went is None and v > 100: went = time.monotonic()-t1
                dt = G.get_world_delta_seconds(W)
                if prev and went and time.monotonic()-t1 > went+.1: jump = max(jump, off(p, prev[0])-max(v, prev[1])*max(dt, .001))
                prev = (p, v); top = max(top, v); htop = max(htop, flat(host.get_velocity())); topo = max(topo, flat(seen.get_velocity()))
                if went and v < 3 and time.monotonic()-t1 > went+.25: break
                await asyncio.sleep(0)
            await k; await asyncio.sleep(.1+2*LAG/1000)
            e = [float(q) for q in re.findall(r'Server: Error for '+re.escape(host.get_name())+r' at Time=[\d.]+ is ([\d.]+)', errors(at))]
            b = own.get_actor_location()
            note(hold=hold, held=round(t1-t0, 2), power=round(pw, 2), left_after=went and round(went, 3), top=round(top), host_top=round(htop), dist=round(off(a0, b)), side=round(abs(b.y-a0.y)), host_gap=round(off(b, host.get_actor_location()), 1), corrections=len(e), peak=max(e, default=0), jump=round(jump, 1), refused=gp(pc(H) if W == H else host.get_controller(), 'BoostRefusals'), sunk=bool(gp(host, 'SunkIn')))
    if A['part'] == 'rules':
        await still(me)
        put(me, -1570, -738, 0); put(ot, 325, 1290, 0); await asyncio.sleep(.5+2*LAG/1000); await still(me)
        await until(lambda: gp(P, 'bPuttReady'), 5, 'ready')
        await key(W, ['LeftShift'], 1.0)
        await asyncio.sleep(.5); s0 = flat(own.get_velocity())
        k = kick(W, ['LeftShift'], 4.5); await asyncio.sleep(.4)
        check(not gp(own, 'bOwnCharge'), 'charging while rolling at %d' % s0)
        await until(lambda: gp(own, 'bOwnCharge'), 5, 'charge once slow'); note(rolling=round(s0), charge_starts_at=round(flat(own.get_velocity())))
        await asyncio.sleep(.5)
        # a knock while charging: the other ball putts into it
        x = own.get_actor_location(); put(ot, x.x-450, x.y, 0); await asyncio.sleep(.35+LAG/1000)
        q = pc(O); r0 = gp(own, 'bOwnCharge')
        await key(O, ['LeftShift'], .8)
        t = time.monotonic(); lost = False; vmax = 0
        while time.monotonic()-t < 1.2:
            v = flat(own.get_velocity()); vmax = max(vmax, v)
            if v > 450 and not gp(own, 'bOwnCharge'): lost = True
            await asyncio.sleep(0)
        note(knock_speed=round(vmax), charge_before=r0, charge_lost=lost)
        check(lost, 'a knock did not put the club away')
        await k; await still(me, 8)
    if A['part'] == 'round':
        await key(H, ['F6'], .1); await asyncio.sleep(.5)      # TEST PLAYERS: WANDER, through the dev menu's own row
        dm = next(o for o in u.ObjectIterator(u.load_object(None, '/Game/BallMania/UI/WBP_DevMenu.WBP_DevMenu_C')) if o.get_world() == H)
        want = [str(x) for x in gp(dm, 'Ids')].index('auto')
        for _ in range(30):
            if gp(dm, 'Sel') == want: break
            await key(H, ['Down'], .06); await asyncio.sleep(.12)
        await key(H, ['Right'], .06); await asyncio.sleep(.4); await key(H, ['F6'], .1)
        assert gsv('DevAuto') > 0, 'test players did not switch on'
        n = {seat(b): dict(putts=0, sinks=0, last=-1, sunk=False, power=[]) for b in balls(H)}
        shots, t0 = [6, 20, 40], time.monotonic()
        while time.monotonic()-t0 < 55 and gsv('Phase') == 1:
            for b in balls(H):
                d = n.get(seat(b))
                if d is None: continue
                a, k = gp(b, 'PuttAt'), bool(gp(b, 'SunkIn'))
                if a > 0 and a != d['last']:
                    d['last'] = a; d['putts'] += 1; d['power'].append(round(gp(b, 'SwingPower'), 2))
                if k and not d['sunk']: d['sinks'] += 1
                d['sunk'] = k; d['skips'] = gp(b, 'SkipCount'); d['steals'] = gp(b, 'StealSerial')
            if shots and time.monotonic()-t0 > shots[0]:
                shots.pop(0); await shot(H, 'mio25_round_%d' % len(shots)); await shot(C, 'mio25_round_c%d' % len(shots))
            await asyncio.sleep(0)
        u.SystemLibrary.execute_console_command(H, 'set BP_BallMania_GI_C DevAuto 0')
        note(points=pts())
        for k, d in n.items(): note(ball=k, **d)
    await asyncio.sleep(1.2)
    es = [(round(float(a), 1), round(float(x)), round(float(y))) for a, x, y in re.findall(r'Server: Error for \S+ at Time=[\d.]+ is ([\d.]+) .*? ServerLoc\(X=(\S+) Y=(\S+)', errors(AT0))]
    away = [e for e in es if e[0] > 3 and not any(off(V(e[1], e[2], 0), V(x, y, 0)) < 3 for x, y in PUTS)]
    note(corrections_all=len(es), corrections_not_teleport=len(away), some=away[:6])
    note(blueprint_errors=sorted({l[:260] for l in errors(AT0).split('\n') if 'Blueprint Runtime Error' in l and 'MoleInOne' in l})[:6])
    out['complete'] = True
except Exception as e:
    out['failed'] = __import__('traceback').format_exc()[-1200:]
finally:
    if worlds():
        stop_pie(KEEP['play_number_of_clients'])
        for _ in range(100):
            if not worlds(): break
            await asyncio.sleep(.1)
    for k, v in KEEP.items():
        st.set_editor_property(k, v)
json.dumps(out)
'''
HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE.parents[1]/'Saved/playtest25/mole-in-one/runs'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--who', choices=('client', 'host'), default='client')
    p.add_argument('--lag', type=int, default=0)
    p.add_argument('--part', choices=('look', 'putt', 'rules', 'round'), default='putt')
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    src = (HERE/'helpers.py').read_text(encoding='utf-8')+'\nA = %r\n' % dict(who=a.who, lag=a.lag, part=a.part)+EDITOR
    compile(src, 'mio_putt (editor part)', 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    if a.check:
        return print('compiles')
    sys.path.insert(0, str(HERE))
    import run
    run.rpc('initialize', protocolVersion='2025-03-26', capabilities={}, clientInfo=dict(name='mio_putt', version='1'))
    r = run.rpc('tools/call', name='call_tool', arguments=dict(
        toolset_name='editor_toolset.toolsets.python_scripting.PythonScriptingTools', tool_name='execute_python',
        arguments=dict(script=dict(language='Python', content=src))))
    d = r.get('result', {}).get('content', [{}])[0].get('text', json.dumps(r))
    try:
        d = json.loads(d)['returnValue']
        while isinstance(d, str):
            d = json.loads(d)
    except (ValueError, KeyError, TypeError):
        sys.exit('no result: '+str(d)[:3000])
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS/('%s_%s_%d_%s.json' % (a.part, a.who, a.lag, time.strftime('%H%M%S')))).write_text(json.dumps(d), encoding='utf-8')
    for t in d['rows']:
        print(t)
    print('BAD', d['bad'], '| complete', d.get('complete'), '|', d.get('failed', ''))
    sys.exit(0 if d.get('complete') and not d['bad'] else 1)


if __name__ == '__main__':
    main()
