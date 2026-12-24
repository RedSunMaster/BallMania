"""Button It: are the points for having the yarn right, and does a leader who hides get caught? (24 December 2026)

Editor open on the ButtonIt map, not playing. A case plays a whole 70 s round, so about 90 seconds each:

    python Tools/mp_test/button_it_hold.py books --players 4 --lag 0      a whole round: hold points against the yarn's own state, on every machine
    python Tools/mp_test/button_it_hold.py books --players 4 --lag 150
    python Tools/mp_test/button_it_hold.py dodge --players 4              the last player is put 6 points clear at 15 s and then only runs away
    python Tools/mp_test/button_it_hold.py contest --players 4            the same lead, but it goes on fighting
    python Tools/mp_test/button_it_hold.py guard --players 4              one player only keeps the yarn away from the others, from 0-0
    python Tools/mp_test/button_it_hold.py leave --players 4              whoever holds the yarn leaves while the rest play on, somebody joins, then a second round
    python Tools/mp_test/button_it_hold.py trip showdown                  Lobby map open instead: a showdown (or `trip board`), 15 s of play, results, the way out

The lead is given with the scoreboard's own AddScore, part seconds with the game mode's own BankHold: Python can't set a variable on a live
actor (docs/unreal/editor-scripting.md). Everything else is played with movement and boosts. The leaver is a second player on the host's
machine: taking out a remote second player leaves a dead seat behind (docs/testing.md).
The record goes to Saved/new_games/button-it/hold/<case>.json, captures to Saved/MpTest/BI_hold_*.png. Exit code 1 if a check failed.
Saved/playtest24/button-it/rehearse.py plays every case against a stand-in for the editor."""
import argparse, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCENARIO = r'''
import math, time, json, sys
from pathlib import Path
SRC = Path(ROOT) / 'Tools/mp_test/button_it.py'
exec(SRC.read_text('utf-8').split('async def run_case')[0], globals())      # its players' hands: drive(), go(), scores(), ys(), stamp()
OUT = D / 'hold'
OUT.mkdir(exist_ok=True)
log = max((p for p in (D.parents[1] / 'Logs').glob('BallMania*.log') if 'backup' not in p.name), key=lambda p: p.stat().st_mtime)      # a second editor writes BallMania_2.log
state_of = lambda pc: gp(pc, 'player_state')
index_of = lambda pc: gp(state_of(pc), 'BallIndex')
# everything read below, so that a renamed or missing variable is named at once and not taken for an 'ERR' value
NEEDS = dict(mode='HoldRate HoldLag ButtonPoints GoldenMult ChargeDrain RoundEnd Score', state='Phase LobbyOpen TimeLeft player_array', player='BallIndex Points Placement',
             yarn='GlowOwner Charge ChargedAt ChargeDrain SimVel bGolden PaidTo', control='HoldBank HudFrame BoostEndTime player_state')


def left(y):
    """The yarn's charge now, worked out as its own ChargeLeft does."""
    return max(0, gp(y, 'Charge') - gp(y, 'ChargeDrain') * max(0, stamp(y.get_world()) - gp(y, 'ChargedAt')))


def holder(y):
    o = gp(y, 'GlowOwner')
    return gp(o, 'BallIndex') if o and left(y) > 0 else -1


def flee(pc, b, yarns, t):
    """Never touches the yarn: away from every one, not into the rim, a boost when one is coming close."""
    p, a = xy(b), 0j
    for y in yarns:
        v = gp(y, 'SimVel')
        d = p - xy(y) - .25 * complex(v.x, v.y)
        a += norm(d) * (1100 / max(200, abs(d))) ** 2
    a -= norm(p) * max(0, abs(p) - 900) / 250
    near = min(yarns, key=lambda y: abs(xy(y) - p))
    q = norm(a) if abs(a) > .5 else 0j
    b.add_movement_input(V(q.real, q.imag, 0), 1., False)
    if abs(xy(near) - p) < 420: go(pc, 'TryBoost')


def guard(pc, b, yarns, t):
    """Wants the seconds, not the buttons: takes the yarn, pushes it away from the others and tops it up before it dies."""
    p, me = xy(b), index_of(pc)
    mine = [y for y in yarns if holder(y) == me]
    rest = [y for y in yarns if holder(y) != me]
    y = min(rest or mine, key=lambda a: abs(xy(a) - p))
    others = [a for a in chars(b.get_world(), 'BI_Ball') if a != b]
    if not others: return
    d, v = xy(y) - p, gp(y, 'SimVel')
    if not rest and left(y) > 330 and abs(d) < 420:
        q = norm(complex(v.x, v.y))
        b.add_movement_input(V(q.real, q.imag, 0), 1., False)
        return
    rival = min(others, key=lambda a: abs(xy(a) - xy(y)))
    aim = d + complex(v.x, v.y) * min(.38, abs(d) / 1550) - norm(xy(y) - xy(rival)) * min(135, .16 * abs(d))
    q = norm(aim)
    b.add_movement_input(V(q.real, q.imag, 0), 1., False)
    if abs(d) < 560: go(pc, 'TryBoost')


def turn(seats, plan, t):
    """One step of everybody's hands. `plan` is what the last seat does instead of fighting for the yarn."""
    for j, pc in enumerate(seats):
        b, yarns = pc.get_controlled_pawn(), ys(pc.get_world())
        if not b or not yarns: continue
        if plan and j == len(seats) - 1: plan(pc, b, yarns, t)
        else: drive(pc, b, yarns, 'aim', t)


def host_pcs(host): return {index_of(c): c for c in G.get_all_actors_of_class(host, u.PlayerController) if state_of(c)}
def banks(host): return {i: gp(c, 'HoldBank') for i, c in host_pcs(host).items()}


class Books:
    """Works out the seconds each player had each yarn from the replicated owner and charge alone, on the host's copy."""
    def __init__(s): s.held, s.last, s.weighted, s.longest, s.run = {}, None, {}, 0, {}
    def step(s, t, end):
        dt, s.last = (0 if s.last is None else min(t, end) - s.last), min(t, end)
        for y in ys(srv()):
            k = holder(y)
            was, since = s.run.get(y.get_name(), (-1, t))
            if k != was: s.run[y.get_name()] = (k, t)
            elif k >= 0: s.longest = max(s.longest, t - since)
            if k >= 0 and dt > 0:
                s.held[k] = s.held.get(k, 0) + dt
                s.weighted[k] = s.weighted.get(k, 0) + dt * (gp(gm(), 'GoldenMult') if gp(y, 'bGolden') else 1) * gp(gm(), 'HoldRate')


def fun_since(offset):
    with log.open('rb') as f:
        f.seek(offset)
        lines = f.read().decode('utf8', 'replace').splitlines()
    return [l.split('FUN|', 1)[1].split('|') for l in lines if 'FUN|' in l], [l for l in lines if 'Accessed None' in l or 'Blueprint Runtime Error' in l]


def paid(offset, kind):
    out = {}
    for f in fun_since(offset)[0]:
        if f[1] == kind: out[int(f[2])] = out.get(int(f[2]), 0) + int(f[3])
    return out


def settle(bad, when, host, books, offset, before, lag):
    """Whole points paid, plus the part second still in the bank, against the seconds the yarn itself showed."""
    told, now, out = paid(offset, 'held'), banks(host), {}
    for i in set(told) | set(books.weighted):
        got, worth = told.get(i, 0) + now.get(i, 0) - before.get(i, 0), books.weighted.get(i, 0)
        out[i] = [told.get(i, 0), round(got, 2), round(worth, 2)]
        if i in now and abs(got - worth) > 1 + .06 * worth + lag / 100: bad.append('%s: player %s was paid %.1f for %.1f seconds' % (when, i, got, worth))
    return out


def status(w):
    f = gp(G.get_player_controller(w, 0), 'HudFrame')
    return str(gp(f, 'StatusShown')) if f and f != 'ERR' else ''


def pill(w):
    c = gp(gp(gp(G.get_player_controller(w, 0), 'HudFrame'), 'ZoneStatus'), 'Colour')
    return '%.2f %.2f %.2f' % (c.r, c.g, c.b) if hasattr(c, 'r') else str(c)


async def ready(n, lag):
    windows = min(n, 3)
    assert await start_pie(windows, 35)
    host = srv()
    peers = [host] + [w for w in worlds() if w != host]
    extra = [G.create_player(peers[i % windows], -1, True) for i in range(n - windows)]
    for _ in range(100):
        if len(scores(host)) == n: break
        await asyncio.sleep(.1)
    assert len(scores(host)) == n, scores(host)
    set_lag(lag, False)
    if gsv('LobbyOpen'): go(gm(), 'StartMatch')
    for _ in range(65):
        if gsv('Phase') == 1: break
        await asyncio.sleep(.1)
    if gsv('Phase') != 1: go(gm(), 'StartRound')
    await asyncio.sleep(.3)
    check_names(host)
    clock, end = gsv('TimeLeft'), gp(gm(), 'RoundEnd') - stamp(host)
    assert abs(clock - end) < 1.6, 'the clock shows %s s but the yarn stops paying in %.1f s: Duration is not 70' % (clock, end)
    return host, peers, extra


def check_names(host):
    lost = [k + '.' + n_ for k, o in dict(mode=gm(), state=gs(host), player=gp(gs(host), 'player_array')[0], yarn=ys(host)[0], control=G.get_player_controller(host, 0)).items() for n_ in NEEDS[k].split() if gp(o, n_) == 'ERR']
    assert not lost, 'not there, is install.py applied? ' + ', '.join(lost)


def seats_of(peers): return [G.get_player_controller(w, i) for w in peers for i in range(G.get_num_local_player_controllers(w))]


async def play(host, peers, seats, mode, seconds, rec, bad, lead=6, switch=15):
    """Everybody fights for the yarn except the last seat, which plays `mode`."""
    books, start, end = Books(), stamp(host), gp(gm(), 'RoundEnd')
    tints = {}
    odd, given, said, shown, led = index_of(seats[-1]), 0, set(), set(), False
    while gsv('Phase') == 1 and stamp(host) - start < seconds:
        t = stamp(host)
        books.step(t, end)
        now = {i: p for i, p, _ in scores(host)}
        if mode in ('dodge', 'contest') and not led and t - start > switch:
            want = max(p for i, p in now.items() if i != odd) + lead
            given, led = want - now[odd], True
            go(gp(gm(), 'Score'), 'AddScore', host_pcs(host)[odd], given)          # forced: a lead to defend
            now = {i: p for i, p, _ in scores(host)}
            rec['lead'] = dict(at=round(t - start, 1), given=given, points=now, had_held=round(books.held.get(odd, 0), 1))
            if now[odd] != want: bad.append('the lead was not given: %s' % now)
        if led and 'caught' not in rec and max(p for i, p in now.items() if i != odd) >= now[odd]: rec['caught'] = round(t - start - switch, 1)
        turn(seats, guard if mode == 'guard' else flee if mode == 'dodge' and led else None, t)
        for w in peers:
            s = status(w)
            said.add(re_words(s))
            if s.endswith('HAS IT'): tints.setdefault(s, set()).add(pill(w))
            kind = 'mine' if s.startswith('YOUR YARN') else 'theirs' if s.endswith('HAS IT') else 'free' if s == 'YARN IS FREE' else ''
            if kind and kind not in shown and t - start > 3:
                shown.add(kind)
                await shot(w, 'BI_hold_' + kind, 960)
        rec.setdefault('trace', []).append([round(t - start, 2), now])
        if t - start > 1 + .5 * len(rec.setdefault('seen', [])):      # what each machine shows at the same moment: points, and who has each yarn
            rec['seen'].append([round(t - start, 2)] + [[{i: p for i, p, _ in scores(w)}, sorted((y.get_name(), holder(y)) for y in ys(w))] for w in peers])
        if 'pair' not in shown and t - start > switch + 6:
            shown.add('pair')
            for k, w in enumerate(peers[:2]): await shot(w, 'BI_hold_' + ('host', 'client')[k], 960)
        await asyncio.sleep(.02)
    rec['said'] = sorted(said)
    rec['tints'] = {k: sorted(v) for k, v in tints.items()}
    bad += ['%s was shown in %d colours' % (k, len(v)) for k, v in tints.items() if len(v) > 1]      # it once kept the last holder's
    return books, given, odd


def re_words(s): return ' '.join(''.join(c for c in s if not c.isdigit()).split())


async def play_on(host, seats, seconds, until=None):
    """Everybody fights. Gives the books, and what `until` found, if it did."""
    books, start, end = Books(), stamp(host), gp(gm(), 'RoundEnd')
    while gsv('Phase') == 1 and stamp(host) - start < seconds:
        books.step(stamp(host), end)
        turn(seats, None, stamp(host))
        found = until and until()
        if found: return books, found
        await asyncio.sleep(.02)
    return books, None


async def leaving(host, peers, extra, lag, rec, bad):
    """The holder goes in the middle of the fight, the rest play on; then a joiner; then a second round."""
    who, seats, gone = extra[0], seats_of(peers), index_of(extra[0])
    _, yarn = await play_on(host, seats, 45, lambda: next((y for y in ys(host) if holder(y) == gone and left(y) > 200), None))
    if not yarn: bad.append('the leaver never had the yarn'); return
    seats, offset, before = [pc for pc in seats if pc != who], log.stat().st_size, banks(host)
    G.remove_player(who, True)
    await asyncio.sleep(.02)
    if holder(yarn) == gone: bad.append('the yarn still glows for the player who left')
    books, _ = await play_on(host, seats, 5)
    await asyncio.sleep(.5)
    rec['after_leaving'] = settle(bad, 'after the holder left', host, books, offset, before, lag)
    if paid(offset, 'held').get(gone): bad.append('the leaver was still paid')
    if any(i == gone for i, _, _ in scores(host)): bad.append('the leaver is still listed')

    late = G.create_player(host, -1, True)
    _, there = await play_on(host, seats, 2, lambda: late.get_controlled_pawn() and state_of(late) and index_of(late) >= 0)
    rec['joiner'] = [gp(state_of(late), 'Points'), gp(late, 'HoldBank')] if there else 'never arrived'
    if rec['joiner'] != [0, 0]: bad.append('the joiner starts with %s' % rec['joiner'])
    await play_on(host, seats_of(peers), 3)

    for pc in host_pcs(host).values(): go(gm(), 'BankHold', state_of(pc), .9 - gp(pc, 'HoldBank'))      # part seconds left over on purpose
    rec['left_over'] = banks(host)
    if any(abs(v - .9) > .01 for v in rec['left_over'].values()): bad.append('could not leave part seconds over: %s' % rec['left_over'])
    go(gm(), 'FinishMinigame')
    await asyncio.sleep(1)
    ended = scores(host)
    await asyncio.sleep(1.5)
    if scores(host) != ended: bad.append('points moved after the end')
    go(gm(), 'NewRound')
    await asyncio.sleep(1.5)
    if any(p for _, p, _ in scores(host)): bad.append('points before the second round')
    offset = log.stat().st_size
    if gsv('Phase') != 1: go(gm(), 'StartRound')
    rec['carried_over'] = banks(host)
    if any(rec['carried_over'].values()): bad.append('part seconds carried over: %s' % rec['carried_over'])
    await asyncio.sleep(.3)
    books, _, _ = await play(host, peers, seats_of(peers), 'books', 15, rec, bad)
    await asyncio.sleep(.5)
    rec['second_round'] = settle(bad, 'second round', host, books, offset, {}, lag)
    if sum(p for _, p, _ in scores(host)) < 5: bad.append('the second round pays nothing')


async def whole_round(host, peers, mode, n, lag, offset, rec, bad):
    books, given, odd = await play(host, peers, seats_of(peers), mode, 80, rec, bad)
    await asyncio.sleep(1 + lag / 250)
    fun, _ = fun_since(offset)
    if not fun: bad.append('no FUN lines in %s: is that this editor\'s log?' % log.name)
    told, press, final = paid(offset, 'held'), paid(offset, 'score'), {i: p for i, p, _ in scores(host)}
    if fun and not told: bad.append('nobody was paid for having the yarn')
    order = sorted(final, key=lambda i: -final[i])
    rec.update(final=final, held_points=told, button_points=press, seconds={k: round(v, 1) for k, v in books.held.items()}, longest_hold=round(books.longest, 1),
               paid_against_seconds=settle(bad, 'round', host, books, offset, {}, lag), odd_player=dict(index=odd, place=order.index(odd) + 1, points=final[odd]),
               steals=sum(f[1] == 'steal' for f in fun), steals_by={i: sum(f[1] == 'steal' and int(f[2]) == i for f in fun) for i in final}, presses=sum(f[1] == 'button' and f[2] != '-1' for f in fun), leads=sum(f[1] == 'lead' for f in fun))
    for i in final:
        if final[i] != told.get(i, 0) + press.get(i, 0) + (given if i == odd else 0): bad.append('player %s: %s points, but %s held and %s for buttons' % (i, final[i], told.get(i, 0), press.get(i, 0)))
    if any(scores(w) != scores(host) for w in peers): bad.append('machines disagree on the scores')
    if gsv('Phase') != 2: bad.append('the round did not end')
    await asyncio.sleep(2)
    for k, w in enumerate(peers[:2]): await shot(w, 'BI_hold_results_' + ('host', 'client')[k], 960)
    if not any(s.endswith('HAS IT') for s in rec['said']): bad.append('no pill said who has the yarn')
    if not any(s.startswith('YOUR YARN') for s in rec['said']): bad.append('no pill said YOUR YARN')
    if books.longest > 30: bad.append('somebody kept the yarn for %.0f s without a break' % books.longest)      # the model's longest in 60 two-player rounds was 24 s
    if mode in ('dodge', 'contest'):
        after = rec['leader_held_after'] = round(books.held.get(odd, 0) - rec['lead']['had_held'], 1) if 'lead' in rec else None
        if after is None: bad.append('no lead was given')
        elif mode == 'dodge':
            if after > 6.5: bad.append('the leader was meant to hide but had the yarn for %s s' % after)       # a glow it had when it went into hiding lasts 5.9 s at most
            if 'caught' not in rec: bad.append('the leader hid for the rest of the round and was never caught')
        elif after < 2: bad.append('the leader was meant to fight but had the yarn for only %s s' % after)
    if mode == 'guard' and books.held.get(odd, 0) < 5: bad.append('the guard hardly had the yarn: %.1f s' % books.held.get(odd, 0))


async def case(mode, n, lag):
    assert not worlds(), 'stop playing first'
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'ButtonIt', 'open the ButtonIt map'
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    restore = {k: gp(settings, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
    rec, bad = dict(case=[mode, n, lag]), ['the case stopped before its end']
    try:
        offset = log.stat().st_size
        host, peers, extra = await ready(n, lag)
        rec['tuning'] = {k: gp(gm(), k) for k in ('HoldRate', 'HoldLag', 'ButtonPoints', 'GoldenMult', 'ChargeDrain')}
        rec['seats'] = {i: [index_of(G.get_player_controller(w, j)) for j in range(G.get_num_local_player_controllers(w))] for i, w in enumerate(peers)}      # ball indices by window, 0 is the host
        found = []
        if mode == 'leave': await leaving(host, peers, extra, lag, rec, found)
        else: await whole_round(host, peers, mode, n, lag, offset, rec, found)
        rec['errors'] = fun_since(offset)[1][:5]
        if rec['errors']: found.append('Blueprint errors in the log')
        bad = found
        return dict({k: v for k, v in rec.items() if k not in ('trace', 'seen')}, bad=bad)
    finally:
        rec['bad'] = bad
        (OUT / ('%s-%d-%d.json' % (mode, n, lag))).write_text(json.dumps(rec, default=str))
        if worlds(): stop_pie(restore['play_number_of_clients'])
        for _ in range(60):
            if not worlds(): break
            await asyncio.sleep(.2)
        for k, v in restore.items(): settings.set_editor_property(k, v)
await case(*CASE)
'''
TRIP = SCENARIO.rsplit("await case(*CASE)", 1)[0] + r'''
async def inside(host, client):
    """15 s of the round: the yarn pays in a match as it does in free play."""
    check_names(host)
    offset = log.stat().st_size
    books, _, _ = await play(host, [host, client], seats_of([host, client]), 'books', 15, rec, bad)
    await asyncio.sleep(.5)
    rec.pop('trace')
    rec['paid_against_seconds'] = settle(bad, 'trip', host, books, offset, {}, 0)
    if not paid(offset, 'held'): bad.append('nobody was paid for having the yarn')
'''


def report(bad):
    print("FAILED: " + "; ".join(bad) if bad else "PASSED")
    sys.exit(bool(bad))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("case", choices=["books", "dodge", "contest", "guard", "leave", "trip"])
    p.add_argument("how", nargs="?", choices=["showdown", "board"], help="for trip")
    p.add_argument("--players", type=int, default=4)
    p.add_argument("--lag", type=int, default=0)
    a = p.parse_args()
    if a.case == "leave" and a.players < 4: p.error("leave needs 4 players: the fourth seat is the one that goes")
    if (a.case == "trip") != bool(a.how): p.error("trip wants showdown or board, the other cases want neither")
    sys.path.insert(0, HERE)
    if a.case == "trip":
        import game_trip
        report(game_trip.go("ButtonIt", a.how, TRIP))
    import run
    root = os.path.abspath(os.path.join(HERE, "..", "..")).replace("\\", "/")
    out = os.path.join(root, "Saved/new_games/button-it/hold", "%s-%d-%d.json" % (a.case, a.players, a.lag))
    if os.path.exists(out): os.remove(out)      # an old record must not stand in for a run that never got going
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "case.py")
        open(f, "w", encoding="utf-8").write("ROOT = %r\nCASE = %r\n" % (root, (a.case, a.players, a.lag)) + SCENARIO)
        run.main(f)
    bad = json.load(open(out)).get("bad", ["no record"]) if os.path.exists(out) else ["the scenario stopped before it began: see above"]
    report(bad)


if __name__ == "__main__": main()
