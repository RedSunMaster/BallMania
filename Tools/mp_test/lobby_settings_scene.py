# The part of lobby_settings.py that runs in the editor, between the shared start and end of lobby_card_scene.py. Not run by itself.
OUT += 'settings/'
os.makedirs(OUT, exist_ok=True)
NAMES = ['Mode%d' % i for i in range(5)] + ['Length%d' % i for i in range(4)] + ['Jar%d' % i for i in range(5)] + ['Wait%d' % i for i in range(4)] + ['Pick', 'Done']
PAD = dict(U='Gamepad_DPad_Up', D='Gamepad_DPad_Down', L='Gamepad_DPad_Left', R='Gamepad_DPad_Right', S='Gamepad_FaceButton_Bottom', B='Gamepad_FaceButton_Right', LB='Gamepad_LeftShoulder', RB='Gamepad_RightShoulder')
KEYS = dict(U='Up', D='Down', L='Left', R='Right', S='Enter', B='Escape', LB='Q', RB='E')


def menu(w):
    m = gp(pc(w), 'HostMenu')
    return m if m and u.SystemLibrary.is_valid(m) else None


async def toggle(w, on):
    if bool(menu(w)) != on:
        pc(w).call_method('ToggleHostMenu'); await asyncio.sleep(.7)
    return menu(w)


async def press(k):
    try:
        r = await call_tool('WidgetExecutor.WidgetExecutorSubsystem.PressKey', request={'key': k})
    except Exception as e:
        r = 'KEYERR ' + str(e)[:200]
    await asyncio.sleep(.16)
    return r


def host_has():
    g = G.get_game_instance(srv())
    ch = gp(g, 'Chosen')
    return dict(mode=gp(g, 'LobbyMode'), games=gp(g, 'ShowdownGames'), points=gp(g, 'PointTarget'), rounds=gp(g, 'BoardRounds'), cookies=gp(g, 'BoardJarTarget'), check=gp(g, 'ReadySeconds'),
                out=len(gp(g, 'Excluded')), game=str(ch.get_name()) if ch else None)


def told(w):
    s = gs(w)
    ch = gp(s, 'Chosen')
    return [gp(s, 'Mode'), gp(s, 'Length'), gp(s, 'Cookies'), gp(s, 'ReadyCheck'), gp(s, 'PoolOn'), gp(s, 'PoolAll'), len(gp(s, 'Pool')), str(ch.get_name()) if ch else None]


def readies():
    return [bool(gp(pc(srv()).player_state, 'bReady'))] + [bool(gp(pc(w).player_state, 'bReady')) for w in worlds() if w != srv()]


def screen(w):
    """What the screen shows on this machine: words of all choices with * on the ticked ones, title, notes, focus."""
    m = menu(w)
    if not m:
        return 'closed'

    def row(first, n):
        return [('*' if gp(gp(m, first + str(i)), 'bOn') else '') + str(gp(gp(m, first + str(i)), 'Words')) for i in range(n) if seen(gp(m, first + str(i)))]
    d = {'modes': row('Mode', 5), 'rule': text(gp(m, 'RuleTitle')) + ' / ' + text(gp(m, 'RuleSummary')), 'note': text(gp(m, 'NoteText')), 'players': text(gp(m, 'CountText'))}
    if seen(gp(m, 'BoardBox')):
        d['board'] = text(gp(m, 'BoardName'))
    for r, first, n in (('LengthRow', 'Length', 4), ('JarRow', 'Jar', 5), ('WaitRow', 'Wait', 4)):
        if seen(gp(m, r)):
            d[text(gp(m, first + 'Title')) + (' TO WIN' if seen(gp(m, first + 'Title2')) else '') if first != 'Wait' else 'READY CHECK'] = row(first, n)
    if seen(gp(m, 'PoolRow')):
        d['pool'] = text(gp(m, 'PoolValue'))
    if seen(gp(m, 'OneRow')):
        d['one'] = text(gp(m, 'OneName')) + ' / ' + text(gp(m, 'OneTag'))
    d['focus'] = at(w)
    return d


def at(w):
    m = menu(w)
    return None if not m else NAMES[gp(m, 'FocusIdx')] if not gp(m, 'CatalogueOpen') and not gp(m, 'bView') else 'shelf %d' % gp(m, 'FocusIdx') if gp(m, 'CatalogueOpen') else 'BACK'


async def set_to(mode, length=None, jar=None, wait=0, game=None):
    m = await toggle(srv(), True)
    m.call_method('ChooseMode', (mode,))
    if jar is not None:
        m.call_method('ChooseCookies', (jar,))
    if length is not None:
        m.call_method('ChooseLength', (length,))
    m.call_method('ChooseWait', (wait,))
    await asyncio.sleep(.2)
    await toggle(srv(), False)
    if game:
        await choose(mode, game)


async def shots(h, c):
    async def one(name, setup, focus=None, guest=False, nogame=False, long_='', pad=False, w=c):
        if ONLY and name not in ONLY:
            return
        if setup:
            await set_to(**setup)
        m = await toggle(w, True)
        m.call_method('DevLook', (not guest, nogame, long_))
        await press('Gamepad_LeftTrigger' if pad else 'LeftAlt')
        if focus is not None:
            m.call_method('DevFocus', (NAMES.index(focus),))
        await asyncio.sleep(1.0)
        res[name] = screen(w)
        await snap(name, w)
        await toggle(w, False)
    A = dict(mode=4, length=2, jar=1, wait=2)
    await one('cookiegrab_pad', A, 'Mode4', pad=True)
    await one('cookiegrab_nolimit_keyboard', dict(mode=4, length=3, jar=1, wait=2), 'Length3')
    await one('cookiegrab_long_name', None, 'Jar4', long_='WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW')
    await one('showdown', dict(mode=1, length=0), 'Mode1', pad=True)
    await one('cookies', dict(mode=2, length=1), 'Length1')
    await one('boardrace', dict(mode=3, length=1), 'Pick', pad=True)
    await one('onegame_none', dict(mode=0), 'Pick', nogame=True)
    await one('onegame', dict(mode=0, game='ZombieTag'), 'Mode0')
    await one('onegame_done', None, 'Done', pad=True)
    await one('guest_onegame', None, guest=True)
    await one('guest_cookiegrab', A, guest=True, pad=True)
    await one('guest_long_name', None, guest=True, long_='WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW')
    await one('guest_showdown', dict(mode=1, length=0), guest=True)
    await one('host_window', None, 'Mode1', w=h)


async def walk(w, K, path):
    """Presses K[..] for every step and notes where the focus is."""
    seen_ = [at(w)]
    for s in path.split():
        await press(K[s]); seen_.append(at(w))
    return seen_


async def keys(h, c):
    await set_to(1, 0, None, 0)
    names = {}
    for kind, K in (('pad', PAD), ('keyboard', KEYS)):
        await set_ready(h, True)
        res[kind + ' ready before'] = readies()
        await toggle(h, True)
        was = host_has(), told(h), told(c), readies()
        out = {}
        # modes, then every row left to right, back, and to DONE
        out['modes and done'] = await walk(h, K, 'U D D D D D D U L R D L')
        out['shoulders'] = await walk(h, K, 'LB RB')
        res[kind + ' focus'] = out
        res[kind + ' nothing changed by moving'] = was == (host_has(), told(h), told(c), readies())
        res[kind + ' screen'] = screen(h)
        log = []
        # every mode and every value by select
        for mode in (0, 1, 2, 3, 4):
            m = menu(h); m.call_method('DevFocus', (mode,)); await asyncio.sleep(.2)
            f0 = at(h); await press(K['S']); await asyncio.sleep(.2)
            log.append([f0, '->', at(h), told(h)[:4], told(c)[:4], readies()])
            tour = [at(h)]
            await press(K['R'])
            for row in range(5):
                for d in ('L', 'R'):                    # to the row's first value, stopping short of the modes, then to its last
                    while True:
                        was_ = at(h); tour.append(was_)
                        if d == 'L' and (was_ in ('Pick', 'Done') or was_.endswith('0')):
                            break
                        await press(K[d])
                        if at(h) == was_:
                            break
                if at(h) == 'Done':
                    break
                await press(K['D'])
            back = []
            while at(h) not in back:
                back.append(at(h)); await press(K['U'])
            tour += ['back up:'] + back
            shown = [n for i, n in enumerate(NAMES) if n in ('Pick', 'Done') or seen(gp(menu(h), n)) and (i < 5 or seen(gp(menu(h), {'L': 'LengthRow', 'J': 'JarRow', 'W': 'WaitRow'}[n[0]])))]
            log.append(['not reached', [n for n in shown if n not in tour and not n.startswith('Mode')]])
            log.append(['walk', tour, 'reached %d' % len(set(tour))])
        res[kind + ' modes'] = log
        await toggle(h, False)
    # every value once, twice pressed: the second press must clear nobody
    log = []
    for mode in (4, 3, 2, 1):
        await toggle(h, True); menu(h).call_method('ChooseMode', (mode,)); await asyncio.sleep(.2)
        spots = [i for i in range(5, 18) if seen(gp(menu(h), NAMES[i])) and seen(gp(menu(h), {'L': 'LengthRow', 'J': 'JarRow', 'W': 'WaitRow'}[NAMES[i][0]]))]
        for i in spots:
            await mark(c, True)
            menu(h).call_method('DevFocus', (i,)); await asyncio.sleep(.12)
            on = bool(gp(gp(menu(h), NAMES[i]), 'bOn'))
            before = told(c)
            await press(PAD['S']); await asyncio.sleep(.25)
            a, ra = told(c), readies()
            await mark(c, True)
            await press(PAD['S']); await asyncio.sleep(.25)
            log.append([mode, NAMES[i], 'was on' if on else 'new', a[:4], 'same' if a == before else 'changed', 'client ready' if ra[1] else 'cleared', '2nd: ' + ('same' if told(c) == a else 'CHANGED') + (' ready kept' if readies()[1] else ' CLEARED'), at(h)])
        await toggle(h, False)
    res['values'] = log
    # rounds and cookies both NO LIMIT
    await set_to(4, 2, 1, 0)
    await toggle(h, True)
    out = []
    for i in ('Length3', 'Jar4', 'Length3', 'Jar2', 'Length3', 'Jar4'):
        menu(h).call_method('DevFocus', (NAMES.index(i),)); await asyncio.sleep(.12)
        await press(KEYS['S']); await asyncio.sleep(.3)
        s = screen(h)
        out.append([i] + [v for k, v in s.items() if k in ('ROUNDS', 'COOKIES TO WIN')] + [told(c)[:3]])
    res['no limit twice'] = out
    await press(KEYS['B']); await asyncio.sleep(.6)
    res['Escape closes from a value'] = [menu(h) is None, says(h)['game'], says(c)['game'], says(h)['opacity']]
    await toggle(h, True)
    await walk(h, PAD, 'U U U U D D D D D')
    res['DONE'] = [at(h)]; await press(PAD['S']); await asyncio.sleep(.6)
    res['DONE'] += [menu(h) is None, says(h)['game'], says(c)['game']]
    await press('Tab')


async def mark(w, on):
    """Ready set by the key, in the client's game (its menu is closed)."""
    if ready(w, on):
        await key(w, ['R'], .1)
        await until(lambda: bool(gp(pc(w).player_state, 'bReady')) == on, 2)


async def games(h, c):
    await set_to(1, 0, None, 0)
    await toggle(h, True)
    menu(h).call_method('DevFocus', (18,)); await asyncio.sleep(.2)
    await mark(c, True)
    await press(PAD['S']); await asyncio.sleep(.5)
    res['catalogue open'] = [at(h), told(c), readies()]
    await snap('catalogue_host', h)
    await press(PAD['B']); await asyncio.sleep(.4)
    res['out and back without a pick'] = [at(h), screen(h)['pool'], told(c), 'ready ' + str(readies())]
    await press(PAD['S']); await asyncio.sleep(.5)
    for i in range(2):
        await press(PAD['S']); await press(PAD['R'])
    await asyncio.sleep(.3)
    res['two switched off'] = [told(h), told(c), 'ready ' + str(readies()), host_has()['out']]
    await press(PAD['B']); await asyncio.sleep(.4)
    res['back'] = [at(h), screen(h)['pool'], told(c)]
    await press(PAD['S']); await asyncio.sleep(.5)
    menu(h).call_method('PickGame', (0,)); menu(h).call_method('PickGame', (1,)); await asyncio.sleep(.3)
    res['on again'] = told(c)
    await press(PAD['B']); await asyncio.sleep(.4)
    # one game, and the whole menu left from the catalogue
    menu(h).call_method('DevFocus', (0,)); await asyncio.sleep(.2)
    await press(PAD['S']); await asyncio.sleep(.3)
    menu(h).call_method('DevFocus', (18,)); await asyncio.sleep(.2)
    await press(PAD['S']); await asyncio.sleep(.6)
    await mark(c, True)
    old = told(c)[-1]
    for i in (3, 1):
        if told(c)[-1] == old:
            menu(h).call_method('NavFocus', (i,)); await asyncio.sleep(.2)
            await press(PAD['S']); await asyncio.sleep(.3)
    res['one game picked, menu still open'] = [old, told(c), 'ready ' + str(readies()), at(h)]
    if not gp(menu(h), 'CatalogueOpen'):
        res['picking closes the catalogue'] = screen(h)
        await press(PAD['S']); await asyncio.sleep(.5)
    await mark(c, True)
    now = told(c)[-1]
    menu(h).call_method('NavFocus', (2,)); await asyncio.sleep(.2)
    await press(PAD['S']); await asyncio.sleep(.1)
    await toggle(h, False)
    res['left the whole menu from the catalogue'] = [now, told(c), 'ready ' + str(readies()), says(c)['game']]


async def guest(h, c):
    await set_to(4, 1, 2, 2)
    await mark(h, True)
    a = told(h), told(c), host_has()
    res['strip and card'] = says(c)['strip']
    await key(c, ['Tab'], .1); await asyncio.sleep(1)
    res['Tab opens'] = screen(c)
    out = []
    for K in (KEYS, PAD):
        out.append(await walk(c, K, 'U D L R LB RB'))
    res['moves'] = out
    m = menu(c)
    for i in range(19):
        m.call_method('Press', (i,))
    m.call_method('ChooseMode', (1,))
    await asyncio.sleep(.5)
    res['nothing changed'] = [a == (told(h), told(c), host_has()), 'ready ' + str(readies()), screen(c) != 'closed']
    # the host changes something while the guest looks
    host = menu(h)
    await press(KEYS['S']); await asyncio.sleep(.8)
    res['Enter is BACK'] = [menu(c) is None, says(c)['opacity']]
    await key(c, ['Gamepad_Special_Left'], .1); await asyncio.sleep(1)
    res['pad opens'] = screen(c) != 'closed'
    gi = G.get_game_instance(h)
    await toggle(h, True); menu(h).call_method('ChooseMode', (2,)); menu(h).call_method('ChooseLength', (2,)); await asyncio.sleep(.8)
    res['host changed it meanwhile'] = [screen(c)[k] for k in ('modes', 'rule', 'COOKIES TO WIN')]
    await toggle(h, False)
    await press(PAD['B']); await asyncio.sleep(.8)
    res['B is BACK'] = menu(c) is None
    await toggle(c, False)
    pads = [x for x in G.get_all_actors_of_class(c, u.Actor) if 'BP_LobbyStation' in x.get_class().get_name() and gp(x, 'Kind') == 0]
    for w, who in ((c, 'client'), (h, 'host')):
        l = pads[0].get_actor_location(); put(w, l.x, l.y, l.z + 60); await asyncio.sleep(1)
        res['on the pad, ' + who] = says(w)['strip']
        await snap('pad_' + who, w)
        await key(w, ['E'], .1); await asyncio.sleep(.8)
        res['on the pad, ' + who] += [screen(w) != 'closed']
        await toggle(w, False)
        put(w, l.x + 900, l.y, l.z + 200)          # off again, or the next ball is pushed off the pad
        await asyncio.sleep(.5)


async def start(h, c):
    await choose(0, 'UpAndAway'); await skip_wait()          # needs three players, so SKIP THE WAIT doesn't start it at once
    want = {0: dict(game='Sumo'), 1: dict(length=1), 2: dict(length=2), 3: dict(length=0, wait=1), 4: dict(length=2, jar=3, wait=3)}[MODE]
    await set_to(MODE, **want)
    res['chosen'] = [host_has(), told(c), says(c)['game']]
    await set_ready(h, True); await set_ready(c, True)
    res['left the lobby'] = await until(lambda: len(worlds()) == 2 and all('Lobby' not in w.get_name() for w in worlds()) and all('Board' in w.get_name() or mypawn(w) for w in worlds()), 40)
    res['maps'] = [w.get_name() for w in worlds()]
    await asyncio.sleep(6)
    c = next(w for w in worlds() if w != srv())
    res['host has'] = host_has()
    s = gs(c)
    res['client state'] = {k: str(gp(s, k)) for k in ('Rounds', 'MaxRounds', 'TotalRounds', 'JarTarget', 'Round', 'GameNumber', 'GamesTotal', 'Target') if has(s, k)}
    await snap('start_mode%d_client' % MODE, c)


def has(o, k):
    try:
        gp(o, k); return True
    except Exception:
        return False


WE = 'WidgetExecutor.WidgetExecutorSubsystem.'


async def mouse(h, c):
    """Real pointer events on the host's settings screen: hover moves the focus and changes nothing, a click selects."""
    await call_tool('WidgetFinder.WidgetFinderSubsystem.StartService'); await asyncio.sleep(3)
    q = await call_tool('WidgetFinder.WidgetFinderSubsystem.Query', request={'query': 'or(type(SPIEViewport), and(type(SViewport), tag(LevelEditorViewport)))'})
    res['viewports'] = [[x['path'][-60:], x['x'], x['y'], x['width'], x['height']] for x in q['results']]
    vp = [x for x in q['results'] if 'LevelEditorViewport' in x['path']][0]
    await call_tool(WE + 'ActivateWindow', request={'ref': vp['ref']})
    await set_to(4, 2, 1, 0)
    m = await toggle(h, True)
    await press('LeftAlt'); await asyncio.sleep(.5)          # the mouse counts again 0.3 s after a key
    was, out = (host_has(), told(c)), []

    async def over(n):
        q = await call_tool('WidgetFinder.WidgetFinderSubsystem.Query', request={'query': 'name(%s)' % n})
        # it can give a place from before the row changed, so only one mode is clicked here
        q = [x for x in q['results'] if x['width'] > 1 and 'SPIEViewport' not in x['path']]
        res.setdefault('found', {})[n] = [len(q)] + [round(q[0][k]) for k in ('x', 'y', 'width', 'height')] if q else 'no'
        p = u.Vector2D(q[0]['x'] + q[0]['width'] / 2, q[0]['y'] + q[0]['height'] / 2)
        await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': p.x - 3, 'y': p.y}}); await asyncio.sleep(.05)
        await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': p.x, 'y': p.y}}); await asyncio.sleep(.2)
        return p
    for n in NAMES[:18] + ['PickLow', 'DoneBtn']:
        await over(n); out.append([n, at(h)])
    res['hover'] = out
    res['hover off by'] = [a for a in out if a[0] not in (a[1], 'PickLow', 'DoneBtn')]
    res['hover changed nothing'] = was == (host_has(), told(c))

    async def click(n):
        p = await over(n)
        r = await call_tool(WE + 'Click', request={'ref': vp['ref'], 'position': {'x': (p.x - vp['x']) / vp['width'], 'y': (p.y - vp['y']) / vp['height']}})
        await asyncio.sleep(.4)
    for n in ('Jar3', 'Wait2', 'Length0', 'Length2', 'Mode3'):
        await click(n); out.append(['click ' + n, told(c)[:4], at(h)])
    res['clicks'] = out[-5:]
    await click('PickTall'); res['click PICK GAMES'] = at(h)
    m.call_method('CloseShelf'); await asyncio.sleep(.4)
    await click('DoneBtn'); await asyncio.sleep(.4)
    res['click DONE closes'] = menu(h) is None
    await call_tool(WE + 'ReleaseHeldInput')


async def focus(h, c):
    SD = 'SlateDebugger.SlateDebuggerSubsystem.'
    await set_to(4, 0, 0, 0)
    await toggle(h, True)
    path, went, own = [at(h)], [], 0
    for k in 'U U U U D D D D R R R R D R R R R D R R R D D'.split():      # the record gives only its newest part, so a new one for each key
        await call_tool(SD + 'StartFocusRecording')
        await press(PAD[k]); path.append(at(h))
        r = await call_tool(SD + 'GetFocusTimeline')
        await call_tool(SD + 'StopFocusRecording')
        r = r if isinstance(r, list) else r.get('events', r.get('returnValue', []))
        went += [re.sub(r'.*\[(.*)\]', r'\1', e['toLeaf']) for e in r if e['eventType'] == 'FocusReceived' and e['toLeaf'].startswith('WBP_HostMenu [')]
        own += len([e for e in r if e['navDirection']])
    res['walk'] = path
    res['focus received, by the engine'] = went
    res['navigations by the engine itself'] = own
    res['not visited'] = [n for n in NAMES[:18] + ['PickLow', 'DoneBtn'] if n not in went]
