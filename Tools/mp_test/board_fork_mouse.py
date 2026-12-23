# Fork arrows on the ground, the mouse at a fork, and shard bursts (22 December 2026). Run from a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_fork_mouse.py
# The Crater, host + one client. Checks:
#  - the two arrows lie on the ground (their up axis within 50 degrees of the ground's, their base within 15 cm of
#    it), point along their ways, and there is no text at the fork (no ForkTag pills in any HUD);
#  - the mouse, on the client and then on the host: real Slate pointer events on that window's game viewport
#    (WidgetExecutor MouseMove / Click, which also move the OS cursor). A move over the other arrow shows the cursor,
#    hovers it (MouseOver, the highlight on this machine and then the server's ForkPick) and a click takes that way;
#  - shard bursts on both machines: DevPurse +3 then -3 spawns a BP_BoardShardBurst on host and client, gain then
#    loss, with captures of each mid-flight.
# Moves the real mouse cursor. Writes Saved/MpTest/fork_mouse.json and fork_mouse_*.png.
import json, math
MODE = 1
PREFIX = 'fork_mouse'
config = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(config, k) for k in ('client_window_width', 'client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width', 1280)
config.set_editor_property('client_window_height', 718)
log = {}
WE = 'WidgetExecutor.WidgetExecutorSubsystem.'
LMB = u.Key()
LMB.set_editor_property('key_name', 'LeftMouseButton')


async def until(f, n=200):
    for _ in range(n):
        if f():
            return True
        await asyncio.sleep(.05)
    return False


def pc_of(w, seat=0):
    return u.GameplayStatics.get_player_controller(w, seat)


def server_ps(w, seat=0):
    pid = gp(gp(pc_of(w, seat), 'player_state'), 'BallIndex')
    return next(p for p in gsv('player_array') if gp(p, 'BallIndex') == pid)


def arrows(w):
    fa = gp(gs(w), 'ForkArrows')
    return [gp(fa, 'Arrow0'), gp(fa, 'Arrow1')], fa


def screen(pc, p):
    r = u.GameplayStatics.project_world_to_screen(pc, p, False)
    if isinstance(r, tuple):
        r = next((x for x in r if isinstance(x, u.Vector2D)), None)
    return r


async def take_turn(ps):
    for _ in range(6):
        await until(lambda: gsv('Stage') == 1)
        gm().call_method('ClearTurnTimers')
        if gsv('TurnPlayer') == ps:
            return
        gm().call_method('EndTurn')
    raise AssertionError('turn never reached')


async def viewport_of(title_part):
    r = await call_tool('WidgetFinder.WidgetFinderSubsystem.Query', request={'query': 'or(type(SPIEViewport), and(type(SViewport), tag(LevelEditorViewport)))'})
    for m in r['results']:
        if title_part in m['path']:
            return m
    raise AssertionError(('no viewport', title_part, [m['path'][:80] for m in r['results']]))


async def to_fork(ps, before):
    g = gm()
    await take_turn(ps)
    g.call_method('ClearTurnTimers')
    g.call_method('DevPlace', (ps, before))
    g.call_method('Forward', ('', 2, ''))
    g.call_method('BeginMove')
    assert await until(lambda: gsv('Stage') == 4, 200), ('no fork', gsv('Stage'))
    await asyncio.sleep(2.0)                      # grow in, camera settles


def flat_report(w, fork):
    out = []
    (a0, a1), _ = arrows(w)
    for k, a in enumerate((a0, a1)):
        loc = a.get_world_location()
        up = a.get_up_vector()
        fwd = a.get_forward_vector()
        d = (gp(fork, 'AltNext') if k else gp(fork, 'Next')).get_actor_location() - fork.get_actor_location()
        dn = math.hypot(d.x, d.y) or 1
        hit = u.SystemLibrary.line_trace_single(w, loc + V(0, 0, 200), loc - V(0, 0, 400), u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [], u.DrawDebugTrace.NONE, True)
        gz = None
        if hit:
            parts = hit.to_tuple()
            gz = next((p for p in parts if isinstance(p, u.Vector)), None)
        out.append({'visible': a.is_visible(), 'up_z': round(up.z, 3), 'along': round((fwd.x * d.x + fwd.y * d.y) / dn, 3),
                    'base_above_ground': round(loc.z - gz.z, 1) if gz else None, 'scale': round(a.get_world_scale().x, 2)})
    return out


async def mouse_pick(w, tag, vp, want):
    """Move the cursor over arrow `want` on machine w, check the hover, then click it."""
    pc = pc_of(w)
    (a0, a1), fa = arrows(w)
    target = a1 if want else a0
    p = screen(pc, target.get_world_location() + target.get_up_vector() * 8)
    size = pc.get_viewport_size()
    nx, ny = p.x / size[0], p.y / size[1]
    sx, sy = vp['x'] + nx * vp['width'], vp['y'] + ny * vp['height']
    ent = {'screen': [round(p.x), round(p.y)], 'size': list(size)}
    await call_tool(WE + 'ActivateWindow', request={'ref': vp['ref']})
    # a small wiggle first so the raw mouse delta sees a move, then onto the arrow
    await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': sx - 30, 'y': sy - 20}})
    await asyncio.sleep(.1)
    await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': sx, 'y': sy}})
    ok = await until(lambda: gp(pc, 'MouseOver') == want, 40)
    ent.update({'hovered': ok, 'MouseOver': gp(pc, 'MouseOver'), 'bForkMouse': gp(pc, 'bForkMouse'),
                'cursor': gp(pc, 'bShowMouseCursor'), 'LocalPick': gp(fa, 'LocalPick')})
    ent['server_pick'] = await until(lambda: gsv('ForkPick') == want, 40)
    await asyncio.sleep(.4)
    await shot(w, PREFIX + '_' + tag + '_hover', 1280)
    # off the arrows: nothing is hovered, the highlight stays
    await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': vp['x'] + 40, 'y': vp['y'] + 40}})
    await asyncio.sleep(.2)
    ent['off_MouseOver'] = gp(pc, 'MouseOver')
    ent['off_keeps_pick'] = gsv('ForkPick') == want
    await call_tool(WE + 'MouseMove', request={'screenPosition': {'x': sx, 'y': sy}})
    await asyncio.sleep(.2)
    seen = {'down': False}

    async def watch_lmb():
        for _ in range(30):
            if pc.is_input_key_down(LMB) or pc.was_input_key_just_pressed(LMB):
                seen['down'] = True
            await asyncio.sleep(0)
    watcher = asyncio.ensure_future(watch_lmb())
    r = await call_tool(WE + 'Click', request={'ref': vp['ref'], 'position': {'x': nx, 'y': ny}})
    await watcher
    ent['click'] = str(r['result']) + ' ' + str(r['handler'].get('description'))
    ent['lmb_reached_pc'] = seen['down']
    ent['taken'] = await until(lambda: gsv('Stage') != 4, 60)
    return ent


try:
    await start_board_pie(2, MODE, 3, 8)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 0.)
    g.set_editor_property('ForkWait', 0.)
    await roll_for_order()
    host = srv()
    client = next(w for w in worlds() if w != host)
    spaces = list(gp(g, 'SpaceList'))
    g.call_method('DevJar', (spaces[22],))
    before = spaces[40]
    fork = gp(before, 'Next')
    await asyncio.sleep(3.4)
    await call_tool('WidgetFinder.WidgetFinderSubsystem.StartService')
    for w, tag, title in ((client, 'client', 'Client 1'), (host, 'host', 'LevelEditorViewport')):
        ps = server_ps(w)
        await to_fork(ps, before)
        assert gsv('ForkSpace') == fork
        best = gsv('ForkPick')
        ent = {'best': best, 'flat': {t: flat_report(x, fork) for x, t in ((host, 'host'), (client, 'client'))}}
        ent['hud_tags'] = [n for n in ('ForkTag0', 'ForkTag1') if gp(gp(pc_of(w), 'BoardHUD'), n) not in ('ERR', None)]
        ent['line'] = gp(gp(pc_of(w), 'BoardHUD'), 'Line')
        await shot(w, PREFIX + '_' + tag + '_fork', 1280)
        await shot(host if w == client else client, PREFIX + '_' + tag + '_watch', 1280)
        vp = await viewport_of(title)
        want = 1 - best
        ent['mouse'] = await mouse_pick(w, tag, vp, want)
        if not ent['mouse']['taken']:
            # the click didn't reach the game: take the hovered way with the keyboard so the run goes on
            await key(w, ['SpaceBar'])
            ent['fallback_key'] = await until(lambda: gsv('Stage') != 4, 60)
        target = gp(fork, 'AltNext') if want else gp(fork, 'Next')
        await until(lambda: gp(ps, 'Space') != fork, 100)
        ent['went'] = gp(ps, 'Space').get_actor_label()
        ent['went_right_way'] = gp(ps, 'Space') == target
        await asyncio.sleep(.8)
        ent['cursor_after'] = gp(pc_of(w), 'bShowMouseCursor')
        ent['arrows_hidden'] = [not a.is_visible() for a in arrows(w)[0]]
        log[tag] = ent
        await until(lambda: gsv('Stage') in (1, 5, 6), 200)
        g.call_method('ClearTurnTimers')
        g.call_method('EndTurn')
    # shard bursts, seen on both machines
    ps = server_ps(client)
    await until(lambda: gsv('Stage') == 1, 100)
    g.call_method('ClearTurnTimers')
    burst = {}
    def bursts(w):
        return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'ShardBurst' in a.get_class().get_name()]
    start = gp(ps, 'MatchPoints')
    for sign, label in ((3, 'gain'), (-3, 'loss')):
        now = gp(ps, 'MatchPoints')
        g.call_method('DevPurse', (ps, now + sign, 2))      # two cookies (PS.Jars), so the rows show the cookie icon with a count
        await asyncio.sleep(.3 if sign > 0 else .45)
        burst[label] = {t: [(gp(b, 'Count'), gp(b, 'Gain')) for b in bursts(x)] for x, t in ((host, 'host'), (client, 'client'))}
        await shot(host, PREFIX + '_shards_' + label + '_host', 1280)
        await shot(client, PREFIX + '_shards_' + label + '_client', 1280)
        if sign < 0:
            await asyncio.sleep(.3)      # landed and lying flat, before the shrink at 1.15 s
            await shot(client, PREFIX + '_shards_settled_client', 1280)
        await asyncio.sleep(2.6)
        burst[label + '_after'] = {t: len(bursts(x)) for x, t in ((host, 'host'), (client, 'client'))}
    log['shards'] = burst
    with open(SHOTS + PREFIX + '.json', 'w') as fp:
        json.dump(log, fp, default=str)
    result = log
finally:
    await call_tool(WE + 'ReleaseHeldInput')
    set_lag(0, False)
    if worlds():
        stop_pie()
    for k, v in dims.items():
        config.set_editor_property(k, v)
result
