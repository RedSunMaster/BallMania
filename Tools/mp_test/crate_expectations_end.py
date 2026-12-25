"""The last 15 seconds of Crate Expectations, host and one client (about 100 s). CrateExpectations map open, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/crate_expectations_end.py
No double points, one 3 s beat to the end, a tide of 14 a second. The crane aims by itself except for the very last crate (ForceCell), and the two balls are put on dry tops
by hand before it and on its lid once it has landed. Holding, cracking, points, tide and shouts are the real thing. Uses the helpers of crate_expectations_round.py.
Pictures of the last square, the last lid and the results from both windows: Saved/playtest25b/presto-crates/shots/. Nothing is saved."""
exec(open('G:/Documents/Projects/BallMania/Tools/mp_test/crate_expectations_round.py', encoding='utf8').read().split('\nstart_at = LOG')[0], globals())
SHOTS = 'G:/Documents/Projects/BallMania/Saved/playtest25b/presto-crates/shots/'
said, mine = [], False
ENDKEEP = {k: gp(u.get_default_object(u.LevelEditorPlaySettings), k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
NAMES = {}
drops, tide, shouts = {}, {}, {}


def look():
    """one look at both machines: every crate the crane sent, the water, and the words on screen"""
    for k, w in NAMES.items():
        for c in crates(w):
            if gp(c, 'bGold') and at(c) > 0:
                drops[k][(round(at(c), 1), gp(c, 'Cell'))] = (gp(c, 'Level'), gp(c, 'Worth'))
        t = clock()
        for mark in (45, 59.5):
            if mark <= t < mark + .3 and mark not in tide[k]:
                tide[k][mark] = (round(t, 2), round(gp(of(w, 'BP_CE_Dock')[0], 'WaterZ')) - 2000)
        word = str(gp(gs(w), 'Callout'))
        if word and word not in shouts[k]:
            shouts[k].append(word)


async def till(test, limit, what):
    end = time.monotonic() + limit
    while not test():
        assert time.monotonic() < end, 'timed out: %s at %.1f s' % (what, clock())
        look()
        await asyncio.sleep(.02)


def dry_tops():
    """landed towers two to four high with nothing on its way to them, highest first"""
    out = [(gp(top(host, c), 'Level'), c) for c in {gp(x, 'Cell') for x in crates(host)} if at(top(host, c)) < clock()]
    return [c for n, c in sorted(out, reverse=True) if 2 <= n <= 5]


async def ending():
    g = gm()
    await begin()
    hud_on()
    await till(lambda: clock() > 50.3, 60, '50 s')
    await till(lambda: all({hi, ci} <= set(balls(w)) for w in (host, client)), 2.5, 'both balls in')
    tops = dry_tops()
    stand = next(c for c in tops if height(c) >= 3)
    last_cell = next(c for c in tops if c != stand and height(c) <= 4)
    on_top(hi, stand, 40)
    on_top(ci, stand, -40)
    level = height(last_cell) + 1
    g.set_editor_property('ForceCell', last_cell)            # the crate of 52 s is on its way already: only the last one is aimed after this
    await till(lambda: height(last_cell) == level, 4, 'the last drop is announced')
    await till(lambda: top(client, last_cell) and gp(top(client, last_cell), 'Level') == level, 1, 'the client has it too')
    lid = [top(w, last_cell) for w in (host, client)]
    await asyncio.sleep(.6)
    look()
    await grab('crates_last_square')
    await till(lambda: clock() > at(lid[0]) + .25, 4, 'it lands')
    had = points(host)[ci]
    if ci not in balls(host):
        await till(lambda: all(ci in balls(w) for w in (host, client)), 2.2, 'the client is back in')
    on_top(ci, last_cell)
    await asyncio.sleep(.3)
    look()
    await grab('crates_last_lid')
    await till(lambda: points(host)[ci] != had, 3.5, 'the last lid cracks')
    cracked = clock()
    paid = points(host)[ci] - had
    await agree('last lid')
    assert paid == level and cracked < 60, ('the last lid paid', paid, 'level', level, cracked)
    ok('last lid', 'level %d paid %d, cracked at %.1f s' % (level, paid, cracked))
    await till(lambda: gsv('Phase') != 1, 8, 'the end')
    for k in NAMES:
        late = {x: v for x, v in drops[k].items() if x[0] >= 44}
        assert sorted(x[0] for x in late) == [46, 49, 52, 55], (k, 'crates of the last 15 s', late)
        assert all(a == b for a, b in drops[k].values()), (k, 'a crate is not worth its level', drops[k])
        assert 45 in tide[k] and 59.5 in tide[k] and abs(tide[k][45][1] - 170) <= 8 and abs(tide[k][59.5][1] - 373) <= 9, (k, 'water', tide[k])
        assert 'LAST CRATES!' in shouts[k] and not any('X2' in s.upper() for s in shouts[k]), (k, shouts[k])
        ok(k, 'landed (time, cell: level, worth) %s | water above the floor %s | shouts %s' % (late, tide[k], shouts[k]))
        extra = [c.get_name() for w in (NAMES[k],) for a in crates(w) for c in a.get_components_by_class(u.StaticMeshComponent) if 'Times2' in c.get_name()]
        assert not extra, (k, 'still has the x2 part', extra[:2])
    assert drops['host'] == drops['client'], 'the machines saw different crates'
    ok('same crates on both', '%d in the round' % len(drops['host']))
    await results()
    await again()


end_at = LOG.stat().st_size
try:
    if worlds():
        raise RuntimeError('Play is already running: leave it alone')
    if not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().endswith('CrateExpectations.CrateExpectations'):
        raise RuntimeError('Open the CrateExpectations map first')
    mine = True
    assert await start_pie(2), 'two windows did not start'
    host = srv()
    client = next(w for w in worlds() if w != host)
    NAMES.update(host=host, client=client)
    for k in NAMES:
        drops[k], tide[k], shouts[k] = {}, {}, []
    await until(lambda: all(len(balls(w)) == 2 for w in worlds()), 10, 'both balls on both machines')
    await asyncio.sleep(4)                                   # the client's clock settles, as the briefing lets it in a real game
    hi, ci = index(mypawn(host)), index(mypawn(client))
    if not crates(host):
        gm().call_method('OnPlayersKnown')
        await asyncio.sleep(1)
    await ending()
    said.append('PASSED')
except Exception as e:
    said.append('FAILED ' + repr(e)[:1200])
finally:
    text = LOG.read_bytes()[end_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d' % (text.count('Accessed None'), text.count('Blueprint Runtime Error')))
    if mine:
        stop_pie()
        for k, v in ENDKEEP.items():
            u.get_default_object(u.LevelEditorPlaySettings).set_editor_property(k, v)
'\n'.join(said)
