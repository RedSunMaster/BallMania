"""Mole in One: putt, then hold S. One short Play session per run (about 60 s), started from a terminal.

    python Tools/mp_test/mio_brake.py --who client --lag 150 --part hold --rule new
    python Tools/mp_test/mio_brake.py --report            table of every saved run, old beside new
    python Tools/mp_test/mio_brake.py --check             offline: does the part sent to the editor compile

--who   client | host      whose ball putts (the host is a player too; its ball has nobody to correct it)
--lag   0 | 50 | 150       one way, ms
--part  hold   S held from 0, 0.05, 0.1, 0.2 and 0.5 s after the release, full putt, flat lawn, twice each
        soft   the same with an 800 putt (the game has no soft putt; this sets it on the live controllers only)
        slope  the same up a mound, then down one (0 to 0.2 s), then a putt over a rise with no key at all
        side   D held during the coast (steering)
        knock  a ball holding S is putted into by the other one: the knock must still carry it, then S must stop it
        bank   a glancing putt off a flower bed with S held: how long and how far until S has stopped it after the bank
        cup    a putt from 4 m along a clear lane at an open cup with S from 0.1 s: does it drop in, or does the host call it too fast
        keys   the same as hold at 0.1 s but with real Left Shift and S key presses
--rule  new | old          old switches the shared brake off on the live balls (needs nothing installed)
--strict                   no unchecked time after a putt, so every disagreement is counted
--fps   44                 frame cap for the test. A steady 60 hides the old fault; 30 and 44 show it. 0: no cap

Needs the editor open with its MCP server and PIE stopped. Results: Saved/playtest24/mole-in-one/runs/*.json
"""
import argparse, ast, json, os, pathlib, sys, time

EDITOR = r'''
import json, math, re, time
MAP = '/Game/BallMania/Minigames/MoleInOne/MoleInOne'
FLOOR, LAG, WHO = 2027., A['lag'], A['who']
LOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
G = u.GameplayStatics
st = u.get_default_object(u.LevelEditorPlaySettings)
KEEP = {k: st.get_editor_property(k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
FPS0 = u.SystemLibrary.get_console_variable_float_value('t.MaxFPS')
assert not worlds(), 'PIE is already running'
out = dict(A, trials=[], notes=[])


def con(c):
    u.SystemLibrary.execute_console_command(worlds()[0] if worlds() else u.EditorLevelLibrary.get_editor_world(), c)


def balls(w): return chars(w, 'MO_Ball')
def cli(): return next(w for w in worlds() if w != srv())
def seat(b): return gp(gp(b, 'player_state'), 'BallIndex')
def twin(w, n): return next((x for x in balls(w) if seat(x) == n), None)
def flat(v): return (v.x*v.x+v.y*v.y)**.5
def off(p, q): return ((p.x-q.x)**2+(p.y-q.y)**2)**.5
def size(): return os.path.getsize(LOG)


def text(at):
    with open(LOG, 'rb') as f:
        f.seek(at)
        return f.read().decode('utf-8', 'ignore')


async def until(f, secs, what):
    t = time.monotonic()
    while not f():
        assert time.monotonic()-t < secs, 'timed out: '+what
        await asyncio.sleep(.03)


def rule():
    """Put this run's rule on every live copy. A new pawn starts with the defaults again, so before each putt."""
    on, window = A['rule'] == 'new', 0. if A['strict'] else .43
    for w in worlds():
        for b in balls(w):
            try:
                b.call_method('DevBrake', (on, window))
            except Exception as e:
                assert not on and not A['strict'], 'the shared brake is not installed: '+str(e)[:120]
                continue
            assert gp(b, 'bSharedBrake') == on and abs(gp(b, 'LaunchWindow')-window) < .001


def put(n, pos, yaw):
    for w in worlds():
        b = twin(w, n)
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(pos, False, True)
        if mypawn(w) == b:
            pc = G.get_player_controller(w, 0)
            pc.set_control_rotation(u.Rotator(0, gp(pc, 'startPitch'), yaw))     # roll, pitch, yaw


def controllers(n):
    """The putting player's controller on the host and on its own machine."""
    got = [twin(srv(), n).get_controller()]
    own = G.get_player_controller(mine(n), 0)
    return got if own == got[0] else got+[own]


def mine(n):
    return next(w for w in worlds() if mypawn(w) and seat(mypawn(w)) == n)


async def trial(name, start, yaw, hold, way, me, other, speed=1400., keys=False, knock=False, secs=2.4):
    w, h = mine(me), srv()
    own, host = twin(w, me), twin(h, me)
    fwd = V(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)
    banked = name.startswith('bank')
    line = V(-way.x, -way.y, 0) if banked else fwd      # after a bank, S pulls against the way out
    z = lambda p: p+V(0, 0, 60) if name.startswith('down') else p
    await until(lambda: gp(G.get_player_controller(w, 0), 'bCanBoost') and not gp(host, 'Frozen') and not gp(own, 'Frozen'), 6, 'boost ready')
    rule()
    for c in controllers(me):
        if gp(c, 'BoostFixedSpeed') != speed:       # only the soft part sets it: a full putt must not depend on it being settable
            c.set_editor_property('BoostFixedSpeed', speed)
        assert gp(c, 'BoostFixedSpeed') == speed
    put(other, V(start.x-420, start.y, FLOOR) if knock else V(325, 1290, FLOOR), 0)
    put(me, z(start), yaw)
    await asyncio.sleep(.55+2*LAG/1000)
    await until(lambda: off(own.get_actor_location(), host.get_actor_location()) < (30 if name.startswith('down') else 3) and flat(own.get_velocity()) < (40 if name.startswith('down') else 5), 2, name+' both copies at rest together')
    assert gsv('Phase') == 1, 'the round ended'
    if knock:
        w2 = mine(other)
        await until(lambda: gp(G.get_player_controller(w2, 0), 'bCanBoost'), 5, 'other boost')
    bank, at, S, H, skips = gp(host, 'BankCount'), size(), [], [], gp(host, 'SkipCount')
    at0, t0 = own.get_actor_location(), time.monotonic()
    if knock:
        G.get_player_controller(w2, 0).call_method('TryBoost')
    elif keys:
        kick(w, ['LeftShift'], .06)
    else:
        G.get_player_controller(w, 0).call_method('TryBoost')
    pressed, stopped, sunk, struck = False, None, False, None
    while time.monotonic()-t0 < secs:
        t = time.monotonic()-t0
        if knock or (hold is not None and t >= hold):
            if keys:
                if not pressed:
                    kick(w, ['S'], secs-t)
            else:
                own.add_movement_input(way, 1.)
            pressed = True
        p, v, q, x = own.get_actor_location(), own.get_velocity(), host.get_actor_location(), host.get_velocity()
        S.append((t, p.x, p.y, p.z, v.x*line.x+v.y*line.y, flat(v), G.get_world_delta_seconds(w), twin(w, other).get_actor_location().x))
        H.append((t, q.x, q.y, x.x*line.x+x.y*line.y, flat(x)))
        sunk = sunk or bool(gp(host, 'SunkIn'))
        if struck is None and knock and S[-1][5] > 300 and S[-1][4] > 0:
            struck = t
        if struck is None and banked and len(S) > 1 and t > .1 and (v.x-vel0[0])*fwd.y-(v.y-vel0[1])*fwd.x > 200:
            struck = t                                   # the owner's own ball turned off the bed
        vel0 = (v.x, v.y)
        if stopped is None and t > (.15 if struck is None else struck+.05) and (struck is not None or not (knock or banked)) and S[-1][4] <= 1:
            stopped = t
        if stopped is not None and t > stopped+.35 and way is not None and abs(way.x*line.x+way.y*line.y) > .5:
            break
        await asyncio.sleep(0)
    await asyncio.sleep(.25+LAG/1000)
    new = text(at)
    # the script's own teleport to the start is corrected too, and its log lines can arrive late: ServerLoc is then the start itself
    err = [float(e) for e, x, y in re.findall(r'Server: Error for '+re.escape(host.get_name())+r' at Time=[\d.]+ is ([\d.]+) .*? ServerLoc\(X=(\S+) Y=(\S+)', new)
           if ((float(x)-start.x)**2+(float(y)-start.y)**2)**.5 > 1]
    # a jump: the ball moved further in a frame than its speed allows. A lurch: speed rose along the putt with S held
    jump = lurch = 0.
    for a, b in zip(S, S[1:]):
        if b[0] > .1:
            moved = ((b[1]-a[1])**2+(b[2]-a[2])**2+(b[3]-a[3])**2)**.5
            jump = max(jump, moved-max(a[5], b[5])*max(b[6], b[0]-a[0]))
        if hold is not None and way is not None and a[0] > hold+.1:
            lurch = max(lurch, b[4]-a[4])
    # what the host believes about speed, beside the owner's own speed at the same place (the host takes over the owner's positions exactly)
    gap = 0.
    for r in H:
        near = [s for s in S if -.02 <= r[0]-s[0] <= LAG/1000.+.3 and math.hypot(s[1]-r[1], s[2]-r[2]) < .5]
        if r[0] > .1+LAG/1000. and near:
            s = min(near, key=lambda s: math.hypot(s[1]-r[1], s[2]-r[2]))
            gap = max(gap, abs(r[4]-s[5]))
    slow = next((s[0] for s in S if s[0] > .15 and s[5] < 420), None)
    seen = next((r[4] for r in H if slow is not None and r[0] >= slow+LAG/1000.+.03), None)
    dist = next((((s[1]-at0.x)**2+(s[2]-at0.y)**2)**.5 for s in S if stopped is not None and s[0] >= stopped), None)
    row = dict(name=name, hold=hold, corrections=len(err), peak=max(err, default=0.), jump=round(jump, 1), lurch=round(lurch), gap=round(gap),
               stop=stopped and round(stopped, 3), dist=dist and round(dist), top=round(max(s[5] for s in S)), host_when_slow=seen and round(seen),
               unchecked=new.count('ignore error checks'), sunk=sunk, too_fast=gp(host, 'SkipCount')-skips, frame_ms=round(1000*S[-1][0]/max(1, len(S)-1), 1),
               spoiled='sunk' if sunk and not name.startswith('cup') else 'bank' if gp(host, 'BankCount') != bank and not banked else 'no bank' if banked and (gp(host, 'BankCount') == bank or struck is None) else None if knock or max(s[5] for s in S) > speed*.8 else 'no putt',
               owner=[[round(c, 3) for c in s] for s in S], host=[[round(c, 3) for c in s] for s in H])
    if knock or banked:
        hit, a = struck, next((s for s in S if struck is not None and s[0] >= struck), None)
        b = next((s for s in S if stopped is not None and s[0] >= stopped), None)
        row.update(carry=stopped and hit and round(stopped-hit, 3), carried=a and b and round(math.hypot(b[1]-a[1], b[2]-a[2])))
        row.update(hit=hit, after=[round(next((s[4] for s in S if hit is not None and s[0] >= hit+d), 0)) for d in (0, .1, .2, .3)])
    return row


async def go(name, *a, **k):
    for _ in range(3):
        r = await trial(name, *a, **k)
        out['trials'].append(r)
        stall = max(s[6] for s in r['owner'])
        if not r['spoiled'] and stall <= .1:
            return
        out['notes'].append('%s spoiled: %s' % (name, r['spoiled'] or 'a %.2f s frame' % stall))


try:
    if 'MoleInOne' not in u.EditorLevelLibrary.get_editor_world().get_name():
        assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'the open map has unsaved changes'
        L.load_level(MAP)
        await asyncio.sleep(2)
    assert await start_pie(2, 30), 'PIE did not start'
    await until(lambda: len(worlds()) == 2 and all(mypawn(w) for w in worlds()) and 'MoleInOne' in gm().get_class().get_name(), 20, 'both players')
    set_lag(LAG)
    con('t.MaxFPS %d' % A['fps'])
    await asyncio.sleep(1)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    await until(lambda: gsv('Phase') == 1 and all(len(balls(w)) == 2 and all(isinstance(seat(b), int) for b in balls(w)) for w in worlds()), 15, 'the round')
    ends = time.monotonic()
    me = seat(mypawn(cli() if WHO == 'client' else srv()))
    other = seat(mypawn(srv() if WHO == 'client' else cli()))
    assert me != other
    lane, back, holds = V(-1570, -738, FLOOR), V(-1, 0, 0), (0., .05, .1, .2, .5)
    part = A['part']
    if part in ('hold', 'soft'):
        for i in range(2 if part == 'hold' else 1):
            for s in holds:
                await go('%s %.2f' % (part, s), lane, 0, s, back, me, other, 1400. if part == 'hold' else 800.)
    elif part == 'slope':
        for s in holds:
            await go('up %.2f' % s, V(750-300-1400*s-20, -250, FLOOR), 0, s, back, me, other)
        for s in holds[:4]:
            await go('down %.2f' % s, V(745, -250, FLOOR), 90, s, V(0, -1, 0), me, other)      # 16 m clear this way, 11 m the other
        await go('rise, no key', V(160, -250, FLOOR), 0, None, None, me, other, secs=1.)      # the hedge is 1.3 s away
    elif part == 'side':
        for s in (0., .1, .2):
            await go('side %.2f' % s, lane, 0, s, V(0, 1, 0), me, other, secs=1.2)
    elif part == 'knock':
        for i in range(5):
            await go('knock %d' % i, V(-900, -738, FLOOR), 0, None, back, me, other, knock=True, secs=3.2)
    elif part == 'bank':                                 # the bed at (-580, 1150): its near face is y 1090
        for i in range(3):
            await go('bank %d' % i, V(-796, 938, FLOOR), 30, .1, V(-.866, .5, 0), me, other)
    elif part == 'cup':
        for i in range(6):
            def open_cups():
                return [m.get_actor_location() for m in G.get_all_actors_of_class(srv(), u.Actor) if m.get_class().get_name() == 'BP_MO_Mole_C'
                        and gp(m, 'Stage') == 2 and not len(gp(m, 'Claimed')) and not gp(m, 'Golden')]
            await until(lambda: open_cups() and not gp(twin(srv(), me), 'SunkIn'), 15, 'an open cup')
            if i and out['trials'][-1]['sunk']:
                await asyncio.sleep(1.5)                   # let the ball the mole has just spat out land first
                await until(open_cups, 15, 'an open cup')
            # beds, pond, mounds and props as in Tools/mole_in_one_build.py: centre, half size, then round ones with a radius
            boxes = [(-770, -1270, 150, 60), (370, -1270, 150, 60), (-580, 1150, 150, 60), (-980, 100, 60, 150), (-1430, 1155, 350, 225)]
            rounds = [(-975, 715, 70), (600, 150, 40), (-1580, -500, 70), (-278, -530, 90), (-500, 450, 300), (750, -250, 300)]
            def room(x, y):
                return min([1750-abs(x), 1350-abs(y)]+[math.hypot(max(abs(x-a)-c, 0), max(abs(y-b)-e, 0)) for a, b, c, e in boxes]+[math.hypot(x-a, y-b)-q for a, b, q in rounds])
            _, c, yaw = max(((min(room(c.x+k*math.cos(math.radians(a)), c.y+k*math.sin(math.radians(a))) for k in range(-400, 500, 50)), c, a)
                             for c in open_cups() for a in range(0, 360, 30)), key=lambda z: z[0])
            d = V(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)
            r = await trial('cup %d' % i, V(c.x-400*d.x, c.y-400*d.y, FLOOR), yaw, .1, V(-d.x, -d.y, 0), me, other)
            out['trials'].append(r)
    elif part == 'keys':
        for i in range(3):
            await go('keys 0.10', lane, 0, .1, back, me, other, keys=True)
    out['seconds'] = round(time.monotonic()-ends)
    out['complete'] = True
except Exception as e:
    traceback = __import__('traceback')
    out['failed'] = traceback.format_exc()[-1500:]
finally:
    con('t.MaxFPS %g' % FPS0)
    if worlds():
        stop_pie(KEEP['play_number_of_clients'])
        for _ in range(100):
            if not worlds():
                break
            await asyncio.sleep(.1)
    for k, v in KEEP.items():
        st.set_editor_property(k, v)
json.dumps(out)
'''

HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE.parents[1]/'Saved/playtest24/mole-in-one/runs'


def report():
    rows, stalled = {}, []
    for f in sorted(RUNS.glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        if not d.get('complete'):
            print('NOT COMPLETE', f.name, d.get('failed', '').strip().split('\n')[-1])
        for t in d['trials']:
            # a client moves for at most 0.125 s of a frame (networking.md), so a stalled computer makes both rules disagree: listed, not judged
            if max(s[6] for s in t['owner']) > .1:
                stalled.append((d['rule'], d['who'], d['lag'], d['part'], t['name'], 'corrections', t['corrections'], 'jump', t['jump']))
            elif not t['spoiled']:
                rows.setdefault((d['part'], d['who'], d['lag'], ('strict ' if d['strict'] else '')+('%dfps' % d['fps'] if d['fps'] != 44 else ''), t['name'].split(' ')[0] if d['part'] in ('knock', 'bank', 'cup') else t['name']), {}).setdefault(d['rule'], []).append(t)
    print('%-7s %-4s %-7s %-13s %-4s %4s %5s %6s %6s %6s %6s %6s %6s %6s' % (
        'who', 'lag', '', 'case', 'rule', 'runs', 'corr', 'peak', 'jump', 'lurch', 'gap', 'slow', 'stop', 'dist'))
    bad = 0
    for k in sorted(rows, key=str):
        for r in ('old', 'new'):
            t = rows[k].get(r)
            if not t:
                continue
            m = lambda n, f=max: f([x[n] for x in t if x[n] is not None] or [0])
            avg = lambda v: sum(v)/len(v)
            print('%-7s %-4d %-7s %-13s %-4s %4d %5.1f %6.1f %6.1f %6d %6d %6d %6.2f %6d' % (
                k[1], k[2], k[3], k[4], r, len(t), avg([x['corrections'] for x in t]), m('peak'), m('jump'), m('lurch'), m('gap'),
                m('host_when_slow'), m('stop', avg), m('dist', avg)), *([(x.get('after'), 'S stopped it in', x.get('carry'), 's', x.get('carried'), 'cm') for x in t] if k[0] in ('knock', 'bank') else ['dropped in %d of %d, called too fast %d' % (sum(x['sunk'] for x in t), len(t), sum(x['too_fast'] > 0 for x in t))] if k[0] == 'cup' else []))
            bad += r == 'new' and k[0] not in ('knock', 'bank', 'cup') and (m('corrections') > 0 or m('jump') > 8 or m('lurch') > 60 or m('gap') > 120)
    print('\nnot judged, a frame over 0.1 s:', len(stalled), 'putts;', {n: sum(s[0] == n for s in stalled) for n in ('old', 'new')})
    print('\nnew-rule cases outside the marks (0 corrections, jump 8 cm, lurch 60 cm/s, host speed gap 120 cm/s):', bad)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--who', choices=('client', 'host'), default='client')
    p.add_argument('--lag', type=int, default=0)
    p.add_argument('--part', choices=('hold', 'soft', 'slope', 'side', 'knock', 'bank', 'cup', 'keys'), default='hold')
    p.add_argument('--rule', choices=('old', 'new'), default='new')
    p.add_argument('--strict', action='store_true')
    p.add_argument('--fps', type=int, default=44)
    p.add_argument('--report', action='store_true')
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    if a.report:
        return report()
    args = {k: getattr(a, k) for k in ('who', 'lag', 'part', 'rule', 'strict', 'fps')}
    src = (HERE/'helpers.py').read_text(encoding='utf-8')+'\nA = %r\n' % args+EDITOR
    compile(src, 'mio_brake (editor part)', 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    if a.check:
        return print('compiles')
    sys.path.insert(0, str(HERE))
    import run
    run.rpc('initialize', protocolVersion='2025-03-26', capabilities={}, clientInfo=dict(name='mio_brake', version='1'))
    r = run.rpc('tools/call', name='call_tool', arguments=dict(
        toolset_name='editor_toolset.toolsets.python_scripting.PythonScriptingTools', tool_name='execute_python',
        arguments=dict(script=dict(language='Python', content=src))))
    d = r.get('result', {}).get('content', [{}])[0].get('text', json.dumps(r))
    try:
        d = json.loads(d)['returnValue']
        d = json.loads(d) if isinstance(d, str) else d
        d = json.loads(d) if isinstance(d, str) else d      # the last line's string may arrive quoted twice
    except (ValueError, KeyError, TypeError):
        sys.exit('no result: '+str(d)[:3000])
    RUNS.mkdir(parents=True, exist_ok=True)
    f = RUNS/('%s_%d_%s_%s%s.json' % (a.who, a.lag, a.part, a.rule, ('_strict' if a.strict else '')+('_%dfps' % a.fps if a.fps != 44 else '')))
    if f.exists():
        f = f.with_name(f.stem+time.strftime('_%H%M%S.json'))      # keep every run: --report puts them together
    f.write_text(json.dumps(d), encoding='utf-8')
    for t in d['trials']:
        print({k: v for k, v in t.items() if k not in ('owner', 'host')})
    print('notes', d['notes'], '| complete', d.get('complete'), '| round seconds used', d.get('seconds'), '|', d.get('failed', ''), '\n', f)
    sys.exit(0 if d.get('complete') else 1)


if __name__ == '__main__':
    main()
