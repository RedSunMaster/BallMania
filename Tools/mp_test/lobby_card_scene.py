# The part of lobby_card.py that runs in the editor. Not run by itself.
import json, re, time, traceback
ROOT = u.Paths.convert_relative_path_to_full(u.Paths.project_dir())
OUT = ROOT + 'Saved/LobbyUI/ue/'
os.makedirs(OUT, exist_ok=True)
assert not worlds(), 'Another PIE session is running'
G = u.GameplayStatics
LOGD = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())
LOG = max((os.path.join(LOGD, f) for f in os.listdir(LOGD) if re.match(r'BallMania(_\d+)?\.log$', f)), key=os.path.getmtime)
LOG0 = os.path.getsize(LOG)
res = {}
PLAY = u.get_default_object(u.LevelEditorPlaySettings)
KEEP = {k: PLAY.get_editor_property(k) for k in ('client_window_width', 'client_window_height', 'play_number_of_clients', 'play_net_mode', 'run_under_one_process')}


def pc(w, i=0):
    return G.get_player_controller(w, i)


def lob(w):
    return gp(pc(w), 'LobbyWidget')


def text(t):
    return str(t.get_text())


def seen(x):
    return x.get_visibility() not in (u.SlateVisibility.COLLAPSED, u.SlateVisibility.HIDDEN)


def says(w):
    """What this machine's card, strip and title show."""
    l = lob(w)
    c, s = gp(l, 'Party'), gp(l, 'Strip')
    d = {'game': ' / '.join(text(gp(c, n)) for n in ('GameTitle', 'FactA', 'FactB') if seen(gp(c, n))), 'code': text(gp(c, 'CodeTextA')) + ' ' + text(gp(c, 'CodeTextB')) if seen(gp(c, 'CodeBox')) else None,
         'story': text(gp(c, 'Story')) + (' + LOBBY FULL' if seen(gp(c, 'FullText')) else ''), 'who': text(gp(c, 'WhoA')) + text(gp(c, 'WhoYou')) + text(gp(c, 'WhoB')),
         'rows': [gp(r, 'Who') + (' YOU' if gp(r, 'bYou') else '') + (' HOST' if gp(r, 'bHost') else '') + (' ready' if gp(r, 'bReady') else '') for r in gp(c, 'Rows').get_all_children() if seen(r)],
         'free': text(gp(c, 'FreeText')) if seen(gp(c, 'FreeRow')) else None,
         'strip': [(text(gp(b, 'SmallText')) + ' ' if seen(gp(b, 'SmallText')) else '') + text(gp(b, 'BigText')) for b in (gp(s, 'Main'), gp(s, 'Second')) if seen(b)],
         'title': text(gp(l, 'Title')) if seen(gp(l, 'Title')) else None, 'opacity': round(l.get_render_opacity(), 2)}
    return d


async def snap(name, w, size=1920):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=size)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


async def choose(mode, game=None):
    """The host sets the mode, and the game of ONE GAME, on the real settings menu."""
    p = pc(srv())
    p.call_method('ToggleHostMenu'); await asyncio.sleep(.6)
    m = gp(p, 'HostMenu')
    m.call_method('ChooseMode', (mode,)); await asyncio.sleep(.2)
    got = None
    if game:
        m.call_method('OpenShelf'); await asyncio.sleep(.3)
        for page in range(24):
            for slot in range(6):
                m.call_method('PickGame', (slot,))
                got = str(gp(G.get_game_instance(srv()), 'Chosen').get_name())
                if game in got:
                    break
            if game in got:
                break
            m.call_method('CyclePage', (1,)); await asyncio.sleep(.35)
    p.call_method('ToggleHostMenu'); await asyncio.sleep(1.4)
    return got


async def skip_wait():
    """F6, SKIP THE WAIT: HOLD THE START no longer stops this lobby. In the lobby it also presses START NOW."""
    await key(srv(), ['F6'], .1); await asyncio.sleep(.4)
    m = gp(pc(srv()), 'DevMenu')
    ids = [str(x) for x in gp(m, 'Ids')]
    for _ in range((ids.index('skip') - gp(m, 'Sel')) % len(ids)):
        await key(srv(), ['Down'], .05); await asyncio.sleep(.12)
    m.call_method('Run', (1,)); await asyncio.sleep(.2)
    await key(srv(), ['F6'], .1); await asyncio.sleep(.3)
    return bool(gp(G.get_game_instance(srv()), 'bDevGo'))


def ready(w, on):
    """Everybody whose window is w presses R if that changes something."""
    ps = pc(w).player_state
    if bool(gp(ps, 'bReady')) != on:
        return True
    return False


async def set_ready(w, on):
    if ready(w, on):
        await key(w, ['R'], .1)
        await asyncio.sleep(.35)


def put(w, x, y, z):
    for b in [mypawn(w)] + [b for b in chars(srv(), 'BP_') if pname(b) == pname(mypawn(w))]:
        b.set_actor_location(V(x, y, z), False, True)


async def until(fn, secs=10):
    t = time.monotonic()
    while time.monotonic() - t < secs:
        try:
            if fn():
                return True
        except Exception:
            pass
        await asyncio.sleep(0.05)
    return False


HATS = (25, 1)     # DA_Looks: the sand castle and the party hat, the two tallest


def part(name):
    return not ONLY or name in ONLY


async def live(h, c):
    home = {w: mypawn(w).get_actor_location() for w in (h, c)}
    res['settings mode/length'] = says(h)['game'] + '  |  client: ' + says(c)['game']
    if part('few') or part('ready'):
        res['chosen'] = await choose(0, 'UpAndAway')
        res['needs 3 host'], res['needs 3 client'] = says(h), says(c)
        await snap('live_needs3_client', c); await snap('live_needs3_host', h)
        res['needs 3, SKIP THE WAIT and START NOW: bDevGo, launching'] = [await skip_wait(), bool(gp(gm(), 'bLaunching'))]
        await set_ready(c, True); await set_ready(h, True)
        await asyncio.sleep(3)
        res['needs 3, all ready for 3 s: ReadyLeft'] = [gp(gs(h), 'ReadyLeft'), says(h)['story'], says(h)['strip'], says(h)['title']]
        await snap('live_needs3_ready_host', h)
        await choose(1)
        res['mode changed: ready again?'] = says(c)
    if part('ready'):
        res['none host'], res['none client'] = says(h), says(c)
        await snap('live_none_client', c); await snap('live_none_host', h)
        await set_ready(c, True)
        res['client ready, client'], res['client ready, host'] = says(c), says(h)
        await snap('live_some_client', c); await snap('live_some_host', h)
        await set_ready(h, True)
        await until(lambda: gp(gs(c), 'ReadyLeft') >= 0, 4)
        await asyncio.sleep(.3)
        res['countdown'] = says(c)
        await snap('live_countdown_client', c); await snap('live_countdown_host', h)
        await set_ready(h, False)
        await asyncio.sleep(1.2)
        res['after cancel'] = [says(h)['title'], gp(gs(h), 'ReadyLeft')]
        await set_ready(c, False)
    if part('pads'):
        pads = [a for a in G.get_all_actors_of_class(c, u.Actor) if 'BP_LobbyStation' in a.get_class().get_name()]
        for w, who in ((h, 'host'), (c, 'client')):
            for a in pads:
                l = a.get_actor_location()
                put(w, l.x, l.y, l.z + 60)
                await asyncio.sleep(1)
                res['pad %d %s' % (gp(a, 'Kind'), who)] = says(w)['strip']
                await snap('live_pad%d_%s' % (gp(a, 'Kind'), who), w)
            put(w, home[w].x, home[w].y, home[w].z + 20)
        await asyncio.sleep(.8)
        res['off the pads'] = [says(h)['strip'], says(c)['strip']]
    if part('hold'):
        kick(h, ['Enter'], .45)
        await asyncio.sleep(.3)
        res['START NOW held: ForceHeld, fill'] = [gp(pc(h), 'ForceHeld'), round(gp(gp(gp(lob(h), 'Strip'), 'Second'), 'Hold').percent, 2)]
        await snap('live_held_host', h)
        await asyncio.sleep(.6)
        res['let go early'] = [gp(pc(h), 'ForceHeld'), bool(gp(gm(), 'bLaunching'))]
    if part('menus'):
        for w, who in ((h, 'host'),):
            await key(w, ['Tab'], .1); await asyncio.sleep(1)
            res['host menu open'] = says(w)['opacity']
            await snap('live_menu_host', w)
            before = gp(pc(w).player_state, 'bReady')
            await key(w, ['R'], .1); await asyncio.sleep(.4)
            res['R behind the menu'] = [bool(before), bool(gp(pc(w).player_state, 'bReady'))]
            pc(w).call_method('ToggleHostMenu'); await asyncio.sleep(.5)
            res['host menu closed'] = says(w)['opacity']
        pc(c).call_method('OpenCustomise'); await asyncio.sleep(1.5)
        res['customise open'] = says(c)['opacity']
        await snap('live_customise_client', c)
        pc(c).call_method('CloseCustomise'); await asyncio.sleep(2.5)
        res['customise closed'] = says(c)['opacity']


async def dev(h, c):
    p = gp(lob(c), 'Party')

    async def show(name, count, late, long_, host, steam, code, mode, length, cookies, shown=False):
        if not part(name):
            return
        p.call_method('DevParty', (count, late, long_, host, steam, code))
        p.call_method('DevGame', (mode, length, cookies))
        await asyncio.sleep(.15)
        if bool(gp(p, 'bShowCode')) != shown:
            p.call_method('ToggleCode')
        await asyncio.sleep(1.6)
        res[name] = says(c)
        await snap('dev_' + name, c)
    code = 'WORM GOWN SWAN COMB'
    await show('host4', 4, ' 0 3 ', False, 0, True, code, 4, 12, 3)
    await show('code4', 4, ' 0 3 ', False, 0, True, code, 1, 5, 0, True)
    await show('done4', 4, ' ', False, 1, True, code, 2, 5, 0)
    await show('guest12', 12, ' 4 6 11 ', False, 1, True, code, 4, 12, 3)
    await show('long12', 12, ' 0 1 4 6 11 ', True, 1, True, code, 3, 12, 0, True)
    await show('five', 5, ' 2 ', True, 0, True, code, 0, 1, 0)
    await show('eight', 8, ' 0 3 ', False, 0, True, code, 4, 0, 0)
    await show('nosteam1', 1, ' 0 ', False, 0, False, '', 1, 5, 0)
    await show('steam1', 1, ' 0 ', False, 0, True, '', 1, 5, 0)
    await show('one', 1, ' 0 ', False, 0, False, '', 0, 1, 0)
    await show('two', 2, ' 0 1 ', False, 0, True, code, 0, 1, 0)
    await show('eleven', 11, ' 0 1 2 3 4 5 6 7 8 9 10 ', True, 0, True, code, 1, 5, 0)


    if 'hats' in ONLY:                       # the tallest hats over the rows, their heads and names above them
        both = [a for a in G.get_all_actors_of_class(h, u.PlayerController)]
        for a, hat in zip(both, HATS):
            a.call_method('Server_SetLook', (-1, 3, 2, hat, 1, 0, 0))
        await asyncio.sleep(2.5)
        for name, n in (('hats4', 4), ('hats8', 8), ('hats12', 12)):
            ONLY.append(name)
            await show(name, n, ' 0 3 ', False, 0, True, code, 0, 1, 0)

    if part('keys'):
        p.call_method('DevParty', (4, ' 0 3 ', False, 0, True, code)); await asyncio.sleep(.3)
        res['H, H'] = []
        for _ in range(2):
            await key(c, ['H'], .1); await asyncio.sleep(.4)
            res['H, H'].append([bool(gp(p, 'bShowCode')), says(c)['code']])
        await key(c, ['Gamepad_DPad_Down'], .1); await asyncio.sleep(1)
        res['pad down'] = [bool(gp(p, 'bShowCode')), bool(gp(pc(c), 'bUsingGamepad'))]
        await snap('dev_pad_icons', c)
        p.call_method('DevParty', (0, '', False, 0, False, '')); await asyncio.sleep(.4)
        res['real again'] = says(c)
        await key(h, ['Enter'], 1.2); await asyncio.sleep(1.5)
        res['host held Enter: launching or gone'] = [w.get_name() for w in worlds()]


async def full(all_):
    await asyncio.sleep(2)
    for w in all_[1::2]:
        await set_ready(w, True)
    await asyncio.sleep(1.5)
    res['host'], res['client'] = says(all_[0]), says(all_[1])
    res['agree'] = len({json.dumps(sorted(r.replace(' YOU', '') for r in says(w)['rows'])) for w in all_}) == 1
    await snap('full%d_client' % N, all_[1]); await snap('full%d_client2' % N, all_[-1]); await snap('full%d_host' % N, all_[0])


async def trip(h, c):
    await choose(0, 'UpAndAway'); await skip_wait()
    res['chosen'] = await choose(0, 'Sumo')
    res['lobby'] = says(c)['game']
    await set_ready(h, True); await set_ready(c, True)
    ok = await until(lambda: len(worlds()) == 2 and all('Lobby' not in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 30)
    res['in the game'] = [ok, [w.get_name() for w in worlds()]]
    await asyncio.sleep(3)
    h, c = srv(), next(w for w in worlds() if w != srv())
    bar = lambda w: gp(pc(w), 'ReadyWidget')
    show = lambda w: [round(gp(bar(w), n).get_render_opacity(), 2) for n in ('PromptCard', 'Strip')] + [str(bar(w).get_visibility())]
    res['briefing: ready bar'] = [show(h), show(c)]
    await snap('trip_briefing_client', c)
    await set_ready(c, True)
    await snap('trip_briefing_one_ready', c)
    await set_ready(h, True)
    await snap('trip_briefing_all_ready', c)
    res['skip'] = await skip_wait()
    res['round began'] = await until(lambda: gp(gs(h), 'Phase') == 1, 20)
    await asyncio.sleep(1.5)
    tags = [str(gp(b, 'NameTag').get_widget().get_class().get_name()) for b in chars(c, 'BP_')]
    res['name tags in the game'] = tags
    await snap('trip_round_client', c)
    gm().call_method('PlayerFell', (next(b for b in chars(h, 'BP_') if pname(b) == pname(mypawn(c))),))
    res['results'] = await until(lambda: gp(gs(h), 'Phase') >= 2, 20)
    await asyncio.sleep(6)
    res['results: phase, ready bar'] = [gp(gs(h), 'Phase'), show(c)]
    await snap('trip_results_client', c)
    await set_ready(c, True); await snap('trip_results_ready', c); await set_ready(h, True)
    back = await until(lambda: len(worlds()) == 2 and all('Lobby' in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40)
    await asyncio.sleep(4)
    h, c = srv(), next(w for w in worlds() if w != srv())
    res['back in the lobby'] = [back, says(h), says(c)]
    await snap('trip_back_client', c); await snap('trip_back_host', h)


async def start(h, c):
    await choose(0, 'UpAndAway'); await skip_wait()
    await choose(MODE, 'Sumo' if MODE == 0 else None)
    res['lobby'] = [says(h)['game'], says(c)['game']]
    await set_ready(h, True); await set_ready(c, True)
    res['left the lobby'] = await until(lambda: len(worlds()) == 2 and all('Lobby' not in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40)
    res['maps'] = [w.get_name() for w in worlds()]
    await asyncio.sleep(2)


big = N <= 5
PLAY.set_editor_property('client_window_width', 1904 if big else 1600 if N < 9 else 1120)
PLAY.set_editor_property('client_window_height', 1071 if big else 900 if N < 9 else 630)
try:
    n = N if WHAT == 'full' else 2
    res['pie'] = str(await start_pie(n, 90))
    await asyncio.sleep(3)
    H = srv()
    C = next(w for w in worlds() if w != H)
    if WHAT == 'full':
        await full([H] + [w for w in worlds() if w != H])
    else:
        await globals()[WHAT](H, C)
except Exception:
    res['ERR'] = traceback.format_exc()[-1500:]
finally:
    stop_pie(KEEP['play_number_of_clients'])
    for k, v in KEEP.items():
        PLAY.set_editor_property(k, v)
with open(LOG, encoding='utf-8', errors='replace') as f:
    f.seek(LOG0)
    errs = [l.split('LogScript: ')[-1].split('PIE: ')[-1].strip()[:330] for l in f if 'Blueprint Runtime Error' in l or ('Error:' in l and 'Blueprint' in l)]
res['blueprint errors'] = [[errs.count(e), e] for e in sorted(set(errs))][:12]
json.dumps(res, default=str)
