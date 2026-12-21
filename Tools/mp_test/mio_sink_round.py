# Mole in One sink payoff in a whole round (21 December 2026): WINDOWS Play In Editor windows, every one a real
# network client (no split-screen seats), the clients driven as WANDER test players. The script drops a random
# ball into a cup every couple of seconds (sometimes two into the same cup), checks every machine shows the pop
# for the points the host paid, records ripening on every machine, the cup count, placements and runtime errors.
# Run with the editor on any map and PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/mio_sink_round.py
WINDOWS = 4
LAG = 0
import json, math, random, time

MAP = '/Game/BallMania/Minigames/MoleInOne/MoleInOne'
if 'MoleInOne' not in u.EditorLevelLibrary.get_editor_world().get_name():
    L.load_level(MAP)
    await asyncio.sleep(2.0)
st = u.get_default_object(u.LevelEditorPlaySettings)
orig = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
st.set_editor_property('client_window_width', 640)
st.set_editor_property('client_window_height', 360)
ok_start = await start_pie(WINDOWS, 60)
out = {'windows': WINDOWS, 'lag': LAG, 'started': ok_start}
FLOOR = 2027.0
POP = u.load_object(None, '/Game/BallMania/Minigames/MoleInOne/WBP_MO_SinkPop.WBP_MO_SinkPop_C')
random.seed(7)


def balls(w):
    return chars(w, 'MO_Ball')


def moles(w):
    return sorted([a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == 'BP_MO_Mole_C'],
                  key=lambda m: gp(m, 'SlotId'))


def twin(w, b):
    n = pname(b)
    return next((x for x in balls(w) if pname(x) == n), None)


def pops(w):
    return [p for p in u.ObjectIterator(POP) if p.get_world() == w]


def ptext(p):
    t = gp(p, 'PopText')
    return str(t.get_text()) if t and t != 'ERR' else '?'


def roster(w):
    return {p.get_player_name()[-4:]: (gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in gs(w).get_editor_property('player_array')}


def place(b, pos):
    for w in worlds():
        x = twin(w, b)
        if x is None:
            continue
        x.character_movement.stop_movement_immediately()
        x.set_actor_location(pos, False, True)


def errors_since(n0):
    t = open(LOG, encoding='utf-8', errors='ignore').read()[n0:]
    return t.count('Blueprint Runtime Error'), [l for l in t.splitlines() if 'Blueprint Runtime Error' in l][:3]


LOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
log0 = len(open(LOG, encoding='utf-8', errors='ignore').read())
sinks, ripen, fails = [], {}, []
try:
    for _ in range(300):
        await asyncio.sleep(0.1)
        if len(worlds()) == WINDOWS and all(mypawn(w) for w in worlds()) and gm().get_class().get_name() == 'BP_MG_MoleInOne_GM_C':
            break
    gi = u.GameplayStatics.get_game_instance(srv())
    # TEST PLAYERS: WANDER, through the dev menu's own action (the Game Instance's DevAuto can't be set from Python)
    try:
        DM = u.load_object(None, '/Game/BallMania/UI/WBP_DevMenu.WBP_DevMenu_C')
        await key(srv(), ['F6'], 0.1)
        await asyncio.sleep(0.5)
        dm = next((o for o in u.ObjectIterator(DM) if o.get_world() == srv()), None)
        out['dev_menu'] = bool(dm)
        if dm:
            ids = [str(x) for x in gp(dm, 'Ids')]
            want = ids.index('auto') if 'auto' in ids else -1
            sels = []
            for _ in range(30):
                sels.append(gp(dm, 'Sel'))
                if sels[-1] == want or want < 0:
                    break
                await key(srv(), ['Down'], 0.06)
                await asyncio.sleep(0.12)
            out['dev_rows'] = (ids, want, sels)
            if want >= 0 and sels[-1] == want:
                await key(srv(), ['Right'], 0.06)
                await asyncio.sleep(0.3)
            await key(srv(), ['F6'], 0.1)
    except Exception as e:
        out['dev_auto_err'] = str(e)[:200]
    await asyncio.sleep(1.0)
    out['dev_auto'] = [gp(gi, 'DevAuto'), gp(gs(), 'DevAuto')]
    set_lag(LAG)
    await asyncio.sleep(1.0)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.2)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    want_cups = min(3, max(2, math.ceil(WINDOWS / 4)))
    for _ in range(300):
        if all(gp(gs(w), 'Phase') == 1 and len(moles(w)) == want_cups for w in worlds()):
            break
        await asyncio.sleep(0.05)
    out['cups'] = dict(want=want_cups, seen=[len(moles(w)) for w in worlds()])
    out['players'] = len(balls(srv()))
    t0 = time.monotonic()
    next_sink = t0 + 2.0
    deltas = []
    while time.monotonic() - t0 < 140 and gsv('Phase') == 1:
        now = u.GameplayStatics.get_time_seconds(srv())
        # ripening, per machine: (seconds since the cup opened on the host, value) whenever it changes
        hm = {gp(m, 'SlotId'): m for m in moles(srv())}
        for wi, w in enumerate(worlds()):
            for m in moles(w):
                s = gp(m, 'SlotId')
                k = (wi, s)
                v = (gp(m, 'Stage'), gp(m, 'NextPay'), gp(m, 'bGolden'))
                if not ripen.get(k) or ripen[k][-1][1:] != v:
                    ripen.setdefault(k, []).append((round(now - gp(hm[s], 'Opened'), 1) if s in hm else None,) + v)
        deltas.append(u.GameplayStatics.get_world_delta_seconds(srv()))
        if time.monotonic() >= next_sink:
            open_cups = [m for m in moles(srv()) if gp(m, 'Stage') == 2]
            free = [b for b in balls(srv()) if not gp(b, 'SunkIn') and pname(b) != 'AI']
            if open_cups and free:
                m = random.choice(open_cups)
                group = random.sample(free, min(len(free), 2 if random.random() < 0.35 else 1))
                c = m.get_actor_location()
                seen = {w: set(pops(w)) for w in worlds()}
                p0 = {pname(b): gp(gp(b, 'player_state'), 'Points') for b in group}
                pay_before = gp(m, 'NextPay')
                got = []
                for b in group:
                    for _ in range(20):
                        place(b, V(c.x, c.y, FLOOR))
                        await asyncio.sleep(0.04)
                        if gp(b, 'SunkIn'):
                            break
                    got.append(b)
                await asyncio.sleep(0.45 + LAG / 500.0)
                for b in got:
                    n = pname(b)
                    if not gp(b, 'SunkIn'):
                        fails.append(('not sunk', n[-4:], gp(m, 'Stage')))
                        continue
                    paid = gp(b, 'LastPay')
                    bonus = 2 if gp(b, 'bLongShot') else 0
                    delta = gp(gp(b, 'player_state'), 'Points') - p0[n]
                    want = '+%d' % (paid - bonus)
                    shown = [sum(1 for p in pops(w) if p not in seen[w] and ptext(p) == want) for w in worlds()]
                    rec = (n[-4:], gp(m, 'SlotId'), pay_before, gp(b, 'SinkPlace'), paid, delta, bool(gp(m, 'bGolden')), shown)
                    sinks.append(rec)
                    if delta != paid or min(shown) < 1:
                        fails.append(('pop or pay', rec))
            next_sink = time.monotonic() + random.uniform(1.5, 3.0)
        await asyncio.sleep(0.05)
    for _ in range(200):
        if all(gp(gs(w), 'Phase') == 2 for w in worlds()):
            break
        await asyncio.sleep(0.1)
    await asyncio.sleep(1.0)
    res = [roster(w) for w in worlds()]
    out['phase_end'] = [gp(gs(w), 'Phase') for w in worlds()]
    out['results'] = res[0]
    out['results_same_everywhere'] = all(r == res[0] for r in res)
    ranks_ok = all(rk == 1 + sum(o[0] > pts for o in res[0].values()) for pts, rk, _ in res[0].values())
    out['ranks_match_points'] = ranks_ok
    await shot(srv(), 'mio_round%d_results' % WINDOWS, 1280)
    out['sinks'] = len(sinks)
    out['sink_rows'] = sinks
    out['fails'] = fails
    # ripening summary: per host cup, the values it went through while open, and whether every machine saw the same values
    host_r = {k[1]: [x[2] for x in v if x[1] == 2] for k, v in ripen.items() if k[0] == 0}
    out['ripen_host'] = {s: v[:40] for s, v in host_r.items()}
    out['ripen_same'] = all([x[1:] for x in ripen[(wi, s)]] == [x[1:] for x in ripen[(0, s)]] for (wi, s) in ripen if (0, s) in ripen)
    ds = sorted(deltas)
    out['frame_ms'] = dict(mean=round(1000 * sum(ds) / max(1, len(ds)), 1), p95=round(1000 * ds[int(len(ds) * 0.95)], 1) if ds else None, max=round(1000 * ds[-1], 1) if ds else None)
    out['errors'] = errors_since(log0)
finally:
    try:
        out['moving'] = [round(b.get_velocity().length()) for b in balls(srv())]
        u.SystemLibrary.execute_console_command(srv(), 'set BP_BallMania_GI_C DevAuto 0')
    except Exception:
        pass
    stop_pie()
    for k, v in orig.items():
        st.set_editor_property(k, v)
json.dumps(out, default=str)
