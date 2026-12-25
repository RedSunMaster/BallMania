# The part of results_card.py that runs in the editor. Not run by itself.
import ctypes
import json, math, re, time, traceback
ROOT = u.Paths.convert_relative_path_to_full(u.Paths.project_dir())
OUT = ROOT + 'Saved/ResultCards/ue/'
os.makedirs(OUT, exist_ok=True)
assert not worlds(), 'Another PIE session is running'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
G = u.GameplayStatics
LOGD = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())
LOG = max((os.path.join(LOGD, f) for f in os.listdir(LOGD) if re.match(r'BallMania(_\d+)?\.log$', f)), key=os.path.getmtime)
LOG0 = os.path.getsize(LOG)
res = {'files': []}


def screen(w):
    all_ = [x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if 'WBP_ResultsScreen' in x.get_class().get_name() and x.get_world() == w and x.get_outer().get_outer().is_in_viewport()]
    return next((x for x in all_ if gp(x, 'bOpen')), all_[-1] if all_ else None)      # after a travel the old map's is still about


def says(w):
    """What this machine's screen shows."""
    s = screen(w)
    if not s:
        return 'no screen'
    vis = lambda x: x.get_visibility() != u.SlateVisibility.COLLAPSED
    c = gp(s, 'Card')
    d = {'title': gp(s, 'Line1') + ' / ' + gp(s, 'Line2') if vis(gp(s, 'TitleBox')) else None, 'tie': str(gp(s, 'TieRule').get_text()) if vis(gp(s, 'TieLayer')) else None}
    if vis(c):
        d['head'] = [str(gp(c, n).get_text()) for n in ('HeadName', 'HeadFact', 'Story', 'ColLeft', 'ColRight')]
        d['rows'] = []
        for r in gp(c, 'Rows').get_all_children():
            if vis(r):
                d['rows'].append(' | '.join(str(gp(r, n)) for n in ('Place', 'Who', 'Words', 'Move', 'Gain', 'Total', 'Extra')) + (' YOU' if gp(r, 'bYou') else ''))
    return d


async def snap(name, w):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    path = OUT + TAG + '_' + name + '.png'
    open(path, 'wb').write(base64.b64decode(r['image']['data']))
    res['files'].append(path.split('/')[-1])


async def until(fn, secs=10):
    t = time.monotonic()
    while time.monotonic() - t < secs:
        try:
            if fn():
                return True
        except Exception:
            pass
        await asyncio.sleep(0.03)
    return False


def table(m):
    """Everybody's result on machine m, in the order of its FinalOrder."""
    return [dict(ball=gp(p, 'BallIndex'), team=gp(p, 'TeamIndex'), m=gp(p, 'Points'), place=gp(p, 'Placement'), rank=gp(p, 'ResolvedRank'), die=gp(p, 'RollFace'), cookies=gp(p, 'CookiesWon'), words=str(gp(p, 'ResultText')))
            for p in gp(gs(m), 'FinalOrder')]


async def set_metres():
    """--metres: the round as if it had gone like that. What bots or a rolling wagon did until now is taken off again."""
    who, teams = list(gsv('player_array')), gp(gm(), 'Teams')
    if not IDLE and abs(len(METRES[0]) - len(METRES[1])) > 1:      # sides the game would never deal, so that team-mates can tie with few windows
        teams.call_method('ClearTeams')
        for k in range(len(who)):
            teams.call_method('DraftPick', ((0, 3, 4, 7)[k] if k < max(map(len, METRES)) else 1,))
        await asyncio.sleep(0.5)
    side = {t: [p for k, p in enumerate(who) if gp(p, 'TeamIndex') == t and k not in IDLE] for t in (0, 1)}
    lists = METRES if len(METRES[0]) == len(side[0]) else METRES[::-1]
    assert [len(x) for x in lists] == [len(side[0]), len(side[1])], (lists, side)
    wagon = [a for a in G.get_all_actors_of_class(S, u.Actor) if a.get_class().get_name() == 'BP_SHU_Wagon_C'][0]
    wagon.call_method('Open')                          # the wagon back in the middle, still, by its own event
    if LEAN:                                           # rammed by the wagon's own event, until it is that far from the middle
        off = lambda: gp(wagon, 'SimPos').x - gp(wagon, 'CentrePoint').x
        end = time.monotonic() + 8
        while off() * LEAN < LEAN * LEAN and time.monotonic() < end:
            if abs(gp(wagon, 'SimVel').x) < 30:
                wagon.call_method('Ram', (G.get_player_controller(S, 0).get_controlled_pawn(), 900.0, 1.0 if LEAN > 0 else -1.0))
            await asyncio.sleep(0.03)
        res['wagon'] = [round(off()), gp(wagon, 'bLive')]
    for t in (0, 1):
        for p, n in zip(side[t], lists[t]):
            teams.call_method('MarkActive', (p,))
            teams.call_method('AddPoints', (p, t, n - gp(p, 'Points')))
        teams.call_method('AddPoints', (None, t, sum(lists[t]) + BOTS[t] - gp(teams, 'TeamPoints')[t]))
        teams.call_method('AddTeamScore', (t, TEAM[t] - gp(gs(S), 'TeamScores')[t]))
    res['sides'] = {'ORANGE': {gp(p, 'BallIndex'): n for p, n in zip(side[0], lists[0])}, 'BLUE': {gp(p, 'BallIndex'): n for p, n in zip(side[1], lists[1])},
                    'did nothing': {gp(who[k], 'BallIndex'): gp(who[k], 'TeamIndex') for k in IDLE}, 'totals': list(gp(teams, 'TeamPoints'))}
    res['active'] = [gp(p, 'BallIndex') for p in gp(teams, 'Active')]


def follow():
    """Every change of the result on the client from now on: seconds, winning team, the order, and the names on the card's rows once it is up."""
    t0, log = time.monotonic(), res.setdefault('client_saw', [])
    def tick(_):
        try:
            c = gp(screen(C), 'Card')
            up = c.get_visibility() != u.SlateVisibility.COLLAPSED
            now = [gp(gs(C), 'TeamWinner'), [(x['ball'], x['rank']) for x in table(C)], [str(gp(r, 'Place')) + ' ' + str(gp(r, 'Who')) for r in gp(c, 'Rows').get_all_children() if r.get_visibility() != u.SlateVisibility.COLLAPSED] if up else None]
            if not log or log[-1][1:] != now:
                log.append([round(time.monotonic() - t0, 2)] + now)
        except Exception as e:
            log.append(repr(e)[:150]) if len(log) < 30 else None
    return u.register_slate_post_tick_callback(tick)


async def check_teams():
    """The rules of a team game's result, on every machine, and that the game goes on after it."""
    bad = []
    def ok(yes, *what):
        if not yes:
            bad.append(' '.join(str(x) for x in what))
    here, on = table(S), [m for m in worlds() if m.get_name() == S.get_name()]        # not the window of somebody who left
    act = [gp(p, 'BallIndex') for p in gp(gp(gm(), 'Teams'), 'Active')]
    for m in on:
        t, win, title = table(m), gp(gs(m), 'TeamWinner'), str(gp(gs(m), 'WinnerName'))
        n = 'host' if m == S else m.get_path_name().split('/')[-1].split('.')[0]
        ok(win in (0, 1) and t and t[0]['team'] == win, n, 'winner', win, t[:1])
        ok(title.startswith('TEAM %s WINS!' % ('ORANGE', 'BLUE')[win == 1]), n, 'title', title)
        level = [0 if x['team'] == win else 1 for x in t if x['ball'] in act]
        ok(level == sorted(level), n, 'a loser above a winner', t)
        ok([x['rank'] for x in t] == list(range(1, len(t) + 1)) and len(t) == len(gs(m).get_editor_property('player_array')), n, 'ranks', t)
        won = [x['cookies'] for x in t]
        ok(won == sorted(won, reverse=True), n, 'cookies', won)
        ok(not any('drew' in x['words'].lower() for x in t) and 'DREW' not in json.dumps(says(m)).upper(), n, 'drew', t)
        ok(t == here, n, 'differs from the host', t)
    if 'board' in MODE:
        order = [int(x) for x in gp(G.get_game_instance(S), 'BoardOrder')]
        ok(order == [x['ball'] for x in here], 'BoardOrder', order)
        res['board_order'] = order
    res['table'] = ['%(ball)s team %(team)s, %(m)s m, place %(place)s, rank %(rank)s, die %(die)s, cookies %(cookies)s, %(words)s' % x for x in here]
    res['title'] = str(gp(gs(S), 'WinnerName'))
    n, was = len(on), S.get_name()
    here = lambda: [m for m in worlds() if m.get_name() != 'MainMenu']
    goes = await until(lambda: len(here()) == n and all(gs(m) and (mypawn(m) or 'Board_' in m.get_name()) for m in here()) and (srv().get_name() != was or all(gp(gs(m), 'Phase') != 2 for m in here())), 40)
    ok(goes, 'nothing came after the results')
    res['then'] = [m.get_name() + (', phase %s' % gp(gs(m), 'Phase')) for m in worlds()]
    res['CHECKS'] = bad or 'all right on %d machines' % len(on)


async def finish_round():
    """End the round with the wanted result, as the game would."""
    pcs = [p.get_owner() for p in gs(S).get_editor_property('player_array')]
    if METRES:
        await set_metres()
    elif TEAM:                                         # Shunt!: that many crashes for ORANGE, BLUE
        for t, n in enumerate(TEAM):
            gp(gm(), 'Teams').call_method('AddTeamScore', (t, n))
        for k, pc in enumerate(pcs):                   # somebody who did nothing all round shares last place
            ps = pc.get_editor_property('player_state')
            gp(gm(), 'Teams').call_method('MarkActive', (ps,))
            gp(gm(), 'Teams').call_method('AddPoints', (ps, gp(ps, 'TeamIndex'), 9 if TIE else 9 - k))
    if SCORES and gp(gm(), 'Score') != 'ERR':
        for pc, n in zip(pcs, SCORES):
            gp(gm(), 'Score').call_method('AddScore', (pc, n))
    if FLY:                                            # Up and Away played to its end: player 0 takes the gold balloon (or, 'low', a first one); player 1 stands on the top
        t0 = lambda: gsv('VisualTime')
        put = lambda k, x, y, z: pcs[k].get_controlled_pawn().call_method('LaunchCharacter_Multicast', (pcs[k].get_controlled_pawn(), u.Vector(0, 0, 0))) or pcs[k].get_controlled_pawn().set_actor_location(u.Vector(x, y, z), False, True)
        if FLY == 'low':
            put(0, 1990, 0, 2027)
        else:
            assert await until(lambda: t0() > 26.8, 40), 'gold balloon'
            for _ in range(6):                           # it has to come in from above
                if gp(pcs[0].get_controlled_pawn(), 'SeatedIn'):
                    break
                put(0, 0, 0, 3325)
                pcs[0].get_controlled_pawn().call_method('ResetTrail')
                await asyncio.sleep(1.2)
            res['seat'] = gp(pcs[0].get_controlled_pawn(), 'SeatedIn')
        if FLY == 'top':
            assert await until(lambda: t0() > 38.6, 40), 'last seconds'
            put(1, 0, 0, 2927)
        assert await until(lambda: gsv('Phase') == 2, 45), 'end of the round'
    if OUTP >= 0:
        if GAME == 'ZombieTag':                         # bitten: a lone survivor is lifted out as the winner
            gm().call_method('Infect', (pcs[OUTP].get_controlled_pawn(),))
        else:
            gm().call_method('EliminatePlayer', (pcs[OUTP],))
        await asyncio.sleep(0.3)
    if gsv('Phase') == 1:
        gm().call_method('FinishMinigame')


def off_camera(m):
    """How many degrees the winner's face is turned from machine m's own camera, sideways; None without a ball."""
    b = gp(gs(m), 'WinnerBall')
    if not hasattr(b, 'get_actor_location') or gp(b, 'HeadYawNow') == 'ERR':
        return None
    d = u.MathLibrary.find_look_at_rotation(gp(b, 'Ball').get_world_location(), G.get_player_camera_manager(m, 0).get_camera_location())
    return round((gp(b, 'HeadYawNow') - d.yaw + 180) % 360 - 180, 1)


def off_face(m):
    """The whole angle between the winner's face and the way to machine m's camera, up and down included."""
    b = gp(gs(m), 'WinnerBall')
    if off_camera(m) is None:
        return None
    face = u.MathLibrary.conv_rotator_to_vector(u.Rotator(roll=0, pitch=gp(b, 'HeadPitchNow'), yaw=gp(b, 'HeadYawNow')))
    way = u.MathLibrary.normal(G.get_player_camera_manager(m, 0).get_camera_location() - gp(b, 'Ball').get_world_location())
    return round(math.degrees(math.acos(max(-1, min(1, face.x * way.x + face.y * way.y + face.z * way.z)))), 1)


async def watch_face(t0):
    """--face: the winner's face against each machine's own camera, thirty times a second for eight seconds and without pictures, as a picture holds the game
    up for longer than the feed lasts (0.25 s). Seven windows do so all the time on one computer, 4 frames a second, so more than four run in slow motion.
    Seconds are the game's own."""
    t0 = G.get_time_seconds(S)
    clock = lambda: G.get_time_seconds(S) - t0
    row, look = {m: [] for m in worlds()}, {m: {} for m in worlds()}
    while clock() < 8:
        for m in row:
            t = round(clock(), 2)
            if off_camera(m) is not None:
                row[m].append((t, off_camera(m), off_face(m)))
            for x in gp(gs(m), 'Lives') if MODE in ('cookiegrab', 'race') else ():
                if x and gp(x, 'Who'):
                    seen = look[m].setdefault(('winner ' if gp(x, 'Piece') == gp(gs(m), 'WinnerBall') else '') + str(gp(gp(x, 'Who'), 'BallIndex')), {})
                    seen[gp(x, 'Shown')] = seen.get(gp(x, 'Shown'), 0) + 1
        await asyncio.sleep(1 / 30)
    for m, r in row.items():
        far = [x[0] for x in r if x[2] > 15]
        late = [x for x in r if x[0] > 0.5]
        res['face_' + ('host' if m == S else m.get_path_name().split('/')[-1].split('_')[1])] = {
            'reads': len(r), 'at the start': r[:1], 'last over 15 degrees at': far[-1] if far else None, 'share over 15 after 0.5 s': round(sum(x[2] > 15 for x in late) / max(1, len(late)), 2),
            'worst after 0.5 s: sideways': max((abs(x[1]) for x in late), default=None), 'whole': max((x[2] for x in late), default=None), 'last': r[-1:], 'over 15': [x for x in r if x[2] > 15 and x[0] > 0.3][:40], 'looks at': look[m]}


def tracks():
    return {gp(p, 'BallIndex'): [round(x, 1) for x in gp(p, 'Track').to_tuple()] for p in gsv('player_array')}


def in_the_way(m):
    """The end of a board match on machine m: each other piece's least distance to the line from the camera to the middle of the winner's ball, for points
    0, 35, 60 and 80 above its own middle (its face, hat and the hat's top), and how much further from the camera than the winner it stands."""
    pieces = {gp(p, 'BallIndex'): gp(p, 'Piece') for p in gs(m).get_editor_property('player_array')}
    mid = {k: gp(b, 'Ball').get_world_location() for k, b in pieces.items() if hasattr(b, 'get_actor_location')}
    best = gp(gs(m), 'WinnerBall')
    win = next(k for k, b in pieces.items() if b == best)
    eye = G.get_player_camera_manager(m, 0).get_camera_location()
    d = lambda a, b: ((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2) ** .5
    line, out = mid[win] - eye, {}
    for k, v in mid.items():
        if k == win:
            continue
        gaps = []
        for up in (0, 35, 60, 80):
            q = v + V(0, 0, up)
            t = max(0, min(1, ((q.x - eye.x) * line.x + (q.y - eye.y) * line.y + (q.z - eye.z) * line.z) / (line.x ** 2 + line.y ** 2 + line.z ** 2)))
            gaps.append(d(q, eye + line * t))
        s = G.project_world_to_screen(G.get_player_controller(m, 0), v, False)
        s, view = s[-1] if isinstance(s, tuple) else s, u.WidgetLayoutLibrary.get_viewport_size(m)
        out[k] = dict(least=round(min(gaps)), behind=round(d(v, eye) - d(mid[win], eye)), x=round(s.x * 1920 / view.x) if s else None, y=round(s.y * 1080 / view.y) if s else None)
    all_ = list(mid.values())
    return dict(winner=win, eye=[round(x) for x in eye.to_tuple()], nearest=min(mid, key=lambda k: d(mid[k], eye)) == win, others=out,
                closest_two=round(min([d(a, b) for i, a in enumerate(all_) for b in all_[:i]], default=0)), at={k: [round(x, 1) for x in v.to_tuple()] for k, v in mid.items()})


async def results(w):
    """Pictures of one results screen, timed on the client."""
    assert await until(lambda: gp(gs(w), 'Phase') == 2, 40 if FACE or N > 4 else 12), 'no results'
    t0 = time.monotonic()
    if TIE:
        roll = gp(gm(), 'RollOff')
        for f in TIE:
            roll.call_method('DevPushRoll', (f,))
        assert await until(lambda: gp(gs(w), 'RollOffState') == 2, 6), 'no tie-break'
        await asyncio.sleep(0.5)
        await snap('tie1_before', w)
        s = screen(w)
        res['tie_fit'] = {n: gp(s, n) for n in ('Wide', 'WideAll', 'HighAll')} | dict(scale=round(gp(s, 'TileFit').get_editor_property('user_specified_scale'), 3))
        res['tie1'] = says(w)
        ps = [p for p in gsv('player_array') if gp(p, 'bRollWaiting')]
        res['rolling'] = [gp(p, 'BallIndex') for p in ps]
        if LEAVE:
            keep = [gp(G.get_player_controller(m, 0).get_editor_property('player_state'), 'BallIndex') for m in (S, w)]
            gone = next(p for p in ps if gp(p, 'BallIndex') not in keep)
            res['left'] = gp(gone, 'BallIndex')
            m = next(m for m in worlds() if gp(G.get_player_controller(m, 0).get_editor_property('player_state'), 'BallIndex') == res['left'])
            u.SystemLibrary.execute_console_command(m, 'disconnect')
            assert await until(lambda: len(gsv('player_array')) == N - 1, 6), 'still there'
            ps = [p for p in ps if p in list(gsv('player_array')) and gp(p, 'bRollWaiting')]
        roll.call_method('ThrowFor', (ps[0],))
        await asyncio.sleep(1.45)
        await snap('tie2_one_thrown', w)
        for p in ps[1:]:
            roll.call_method('ThrowFor', (p,))
        await asyncio.sleep(1.6)
        await snap('tie3_all_thrown', w)
        for again in range(5):                              # level dice: roll again until it is settled
            await until(lambda: gp(gs(w), 'RollOffState') == 5 or any(gp(p, 'bRollWaiting') for p in gsv('player_array')), 6)
            if gp(gs(w), 'RollOffState') == 5:
                break
            await asyncio.sleep(0.5)
            if not again:
                await snap('tie4_again', w)
            for p in gsv('player_array'):
                roll.call_method('ThrowFor', (p,))
        t0 = time.monotonic() - 1.0
    if FACE:
        await watch_face(t0)
        return
    for a in AT:
        while time.monotonic() - t0 < a:
            await asyncio.sleep(0.02)
        await snap('%gs' % a, w)
        wb = gp(gs(w), 'WinnerBall')
        if wb and wb != 'ERR':
            q = G.project_world_to_screen(G.get_player_controller(w, 0), wb.get_actor_location(), False)
            v = u.WidgetLayoutLibrary.get_viewport_size(w)
            q = q[-1] if isinstance(q, tuple) else q
            for m in ((w, S) if HOST else (w,)):         # how far the face is turned from this machine's camera, in degrees
                if off_camera(m) is not None:
                    res['face_%gs%s' % (a, '_host' if m == S else '')] = off_camera(m)
            res['winner_%gs' % a] = [round(q.x * 1920 / v.x), round(q.y * 1080 / v.y)] if q else None
        res['client_%gs' % a] = says(w)
        if HOST:
            await snap('%gs_host' % a, S)
        if MODE in ('cookiegrab', 'race'):
            for m in (S, w):
                res['pose_%gs_%s' % (a, 'host' if m == S else 'client')] = in_the_way(m)
    res['host'] = says(S)


async def on_board():
    """A short board match; for 'board' and 'jarboard' on to its first minigame, whichever comes."""
    await start_board_pie(N, 1 if MODE in ('jarboard', 'cookiegrab') else 0, 0, 3 if 'board' in MODE else 1)
    await asyncio.sleep(1)
    if 'board' in MODE and GAME != 'Board':              # this game alone may be drawn: on the running game instance, never the asset
        gi = G.get_game_instance(srv())
        for x in gp(gi, 'All'):                          # the property itself is closed to Python in play, the array in it isn't
            if x.get_name() != 'DA_MG_' + GAME and x not in gp(gi, 'Excluded'):
                gp(gi, 'Excluded').append(x)
        assert [x.get_name() for x in gp(gi, 'All') if x not in gp(gi, 'Excluded')] == ['DA_MG_' + GAME], 'Excluded'
    await roll_for_order()
    if 'board' in MODE:
        gm().call_method('ClearTurnTimers')
        gm().call_method('EndBoardRound')
        assert await until(lambda: len(worlds()) == N and all('Board_' not in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40), 'no minigame\n' + who_has_no_ball()
        res['minigame'] = srv().get_name()
        assert GAME == 'Board' or GAME in res['minigame'], res['minigame']
        await asyncio.sleep(1)


def rows_measured(w):
    """--dev: where the ball's ring stands in each row, in the card's own units. Worked out from what the layout asks for (the row's wanted height, its
    padding, the picture's slot), as get_cached_geometry is all zeros from Python here; check the picture too. 'off' is the ring's middle from the row's
    middle, 'under' what is left between the ring and the row's bottom edge. The picture is 1.5 rings high, the ring's middle 0.98 down."""
    n = {}
    for r in gp(gp(screen(w), 'Card'), 'Rows').get_all_children():
        if r.get_visibility() == u.SlateVisibility.COLLAPSED:
            continue
        slot = gp(r, 'Portrait').get_editor_property('slot')
        pad, inside, high = slot.get_editor_property('padding'), gp(gp(r, 'Card'), 'ContentPadding'), gp(r, 'Card').get_desired_size().y
        fill = slot.get_editor_property('vertical_alignment') == u.VerticalAlignment.V_ALIGN_FILL
        line = high - inside.top - inside.bottom
        want = gp(r, 'Portrait').get_desired_size()
        tall = line - pad.top - pad.bottom if fill else want.y
        top = inside.top + (pad.top if fill else (line - tall + pad.top - pad.bottom) / 2)
        o = json.dumps(dict(kind=gp(r, 'Kind'), row=round(high, 1), pic=(round(want.x, 1), round(tall, 1)), top=round(top, 1), fill=fill,
                            off=round(top + 0.98 / 1.5 * tall - high / 2, 2), under=round(high - top - tall * 1.48 / 1.5, 1)))
        n[o] = n.get(o, 0) + 1
    return ['%d x %s' % (c, k) for k, c in n.items()]


async def dev(w):
    """Made-up players on the real screen: (name, players, mode, your row, long names)."""
    s = screen(w)
    for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):      # the round goes on behind the made-up card
        if 'WBP_HudFrame' in x.get_class().get_name():
            x.set_render_opacity(0.0)
    cases = [('l4', 4, 1, 1, False), ('m8', 8, 1, 5, False), ('m8_you2', 8, 1, 1, False), ('s12', 12, 1, 7, False), ('s12_you11', 12, 1, 10, False), ('l4_long', 4, 1, 1, True), ('l4_long_you1', 4, 1, 0, True),
             ('one4', 4, 0, 1, False), ('board12', 12, 2, 3, False), ('board12_long_you1', 12, 2, 0, True), ('board12_you12', 12, 2, 11, False), ('board4', 4, 2, 1, False), ('board2', 2, 2, 1, False),
             ('final8', 8, 3, 1, False), ('final12_long', 12, 3, 1, True), ('final4', 4, 3, 1, False), ('cookiegrab6', 6, 4, 1, False), ('race6', 6, 5, 3, False),
             ('two', 2, 1, 1, False), ('late', 5, 1, 1, False), ('late1', 5, 0, 1, False), ('late9', 9, 1, 8, False),
             ('level2', 5, 1, 1, False), ('level3', 6, 1, 2, False), ('level_all', 4, 1, 3, False), ('level_all2', 2, 1, 0, False), ('level_repeat', 12, 1, 10, False)]
    if 'hats' in DEV:                                   # m8_hats, s12_hats and board12_hats alone: the two tallest hats of DA_Looks, the sand castle and the party hat
        cases = [('m8_hats', 8, 1, 5, False), ('s12_hats', 12, 1, 7, False), ('board12_hats', 12, 2, 3, False)]
        for m, hat in zip(worlds(), (25, 1)):
            G.get_player_controller(m, 0).call_method('Server_SetLook', (-1, 3, 2, hat, 1, 0, 0))
        await asyncio.sleep(2)
    LEVEL = {'level2': (2, 1), 'level3': (3, 2), 'level_all': (4, 4), 'level_all2': (2, 0), 'level_repeat': (2, 0)}      # how many share the top, and how many did before
    for name, n, mode, you, long in cases:
        if DEV and name not in DEV.split(','):
            continue
        s.call_method('DevCard', (n, mode, you, long))
        if name.startswith('late'):                         # the last one only came during the game
            gp(s, 'Card').call_method('DevLate')
        if name in LEVEL:
            gp(s, 'Card').call_method('DevLevel', LEVEL[name])
        if name == 'l4':
            await asyncio.sleep(2.6)
            await snap(name + '_game_order', w)
            await asyncio.sleep(1.9)
        else:
            await asyncio.sleep(4.3)
        await snap(name, w)
        res[name] = says(w)
        await asyncio.sleep(0.1)
        res[name + '_rows'] = rows_measured(w)
    s.call_method('DevCard', (0, 0, 0, False))
    for n, long in ((2, False), (3, False), (2, True), (4, False), (7, False), (12, True)):
        name = 'tie%d%s' % (n, '_long' if long else '')
        if DEV and name not in DEV.split(','):
            continue
        s.call_method('DevTie', (n, long))
        await asyncio.sleep(0.4)
        await snap(name, w)
    s.call_method('DevTie', (0, False))


_st = u.get_default_object(u.LevelEditorPlaySettings)
_keep = {k: _st.get_editor_property(k) for k in ('client_window_width', 'client_window_height', 'play_number_of_clients')}
_home = u.EditorLevelLibrary.get_editor_world().get_path_name().split('.')[0]
try:
    _m = ctypes.windll.user32.GetSystemMetrics          # the biggest 16:9 window that fits on the desktop, as in hud_shots
    _fit = min(1.0, (_m(0) - 16) / 1920.0, (_m(1) - 80) / 1080.0)
    if FACE and N > 4:                                   # small windows and, below, slow motion: see watch_face
        _fit = 0.2
    _st.set_editor_property('client_window_width', int(1920 * _fit))
    _st.set_editor_property('client_window_height', int(1080 * _fit))
    if MODE in ('board', 'jarboard', 'cookiegrab', 'race'):
        await on_board()
    _map = '' if MODE in ('board', 'jarboard', 'cookiegrab', 'race') else str(u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + GAME).get_editor_property('MapPath'))
    _name = _map.split('/')[-1]
    if MODE in ('showdown', 'final'):
        L.load_level('/Game/BallMania/Lobby/Lobby')
        assert await start_pie(N, timeout=40), who_has_no_ball()
        await asyncio.sleep(1)
        G.get_game_instance(srv()).call_method('BeginMatch', (1, 3) if MODE == 'showdown' else (2, 10))
        u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + _map)
        assert await until(lambda: len(worlds()) == N and all(_name in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40), 'travel\n' + who_has_no_ball()
    elif _map:
        L.load_level(_map)
        assert await start_pie(N, timeout=40), who_has_no_ball()
    await asyncio.sleep(1.5)
    S = srv()
    C = next(w for w in worlds() if w != S)
    if _map or 'board' in MODE:
        if gsv('LobbyOpen'):
            gm().call_method('StartMatch')
        await asyncio.sleep(0.5)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    res['in_play'] = await until(lambda: gp(gs(C), 'Phase') == 1, 15)
    await asyncio.sleep(1.5 if _map or 'board' in MODE else 0)
    if FIRST:
        # an earlier game of the showdown, so that there are totals to move up and down in; then whichever game comes next
        pcs = [p.get_owner() for p in gsv('player_array')]
        for pc, n in zip(pcs, FIRST):
            gp(gm(), 'Score').call_method('AddScore', (pc, n))
        gm().call_method('FinishMinigame')
        assert await until(lambda: gsv('MatchPoints') and gsv('Phase') == 2 and len(gsv('FinalOrder')) == N, 6), 'first game'
        await asyncio.sleep(1)
        gm().call_method('AfterMatchGame')
        assert await until(lambda: len(worlds()) == N and all(gp(gs(w), 'Phase') == 0 and mypawn(w) for w in worlds()), 40), 'second game\n' + who_has_no_ball()
        await asyncio.sleep(2)
        S = srv()
        C = next(w for w in worlds() if w != S)
        if gsv('LobbyOpen'):                             # else the ready check stays up over the results
            gm().call_method('StartMatch')
        await asyncio.sleep(0.5)
        if gsv('Phase') == 0:
            gm().call_method('StartRound')
        res['second_game'] = S.get_name()
        assert await until(lambda: gp(gs(C), 'Phase') == 1, 15), 'second round'
        await asyncio.sleep(1)
    if MODE == 'dev':
        await dev(C)
    elif MODE in ('cookiegrab', 'race'):
        gm().set_editor_property('bMinigames', False)
        if MODE == 'cookiegrab':
            for k, (p, n) in enumerate(zip(gsv('player_array'), (2, 3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0))):
                n = n if WINNER < 0 else 3 if k == WINNER else k % 3
                gm().call_method('DevPurse', (p, 5 + n, n))
        if SPACE >= 0 or WINNER >= 0 and (MODE == 'race' or ALONE):
            spots = gp(gm(), 'SpaceList')
            for k, p in enumerate(gsv('player_array')):
                gm().call_method('DevPlace', (p, spots[SPACE if SPACE >= 0 else 20 if k == WINNER else 4]))
            gm().call_method('SettlePieces')
            await asyncio.sleep(1)
        res['pose_before'] = tracks()
        gm().call_method('ClearTurnTimers')
        if N > 4:                                        # slow motion, so that --at counts four times too
            G.set_global_time_dilation(S, 0.25)
        gm().call_method('EndBoardRound')
        await results(C)
        res['pose_after'] = tracks()
    else:
        saw = follow() if METRES else None
        try:
            await finish_round()
            await results(C)
        finally:
            if saw:
                u.unregister_slate_post_tick_callback(saw)
        if METRES:
            await check_teams()
except Exception:
    res['ERROR'] = traceback.format_exc()[-1500:]
finally:
    if worlds():
        stop_pie(2)
    for k, v in _keep.items():
        _st.set_editor_property(k, v)
await asyncio.sleep(1.0)
if u.EditorLevelLibrary.get_editor_world().get_path_name().split('.')[0] != _home:
    L.load_level(_home)
with open(LOG, encoding='utf-8', errors='replace') as f:
    f.seek(LOG0)
    _bad = [l.strip()[-330:] for l in f if 'Blueprint Runtime Error' in l or 'LogPython: Error' in l]
_n = {}
for l in _bad:
    l = re.sub(r'^.*?(LogScript|PIE|LogBlueprint)', r'\1', l)
    _n[l] = _n.get(l, 0) + 1
if PIE_NOTES:
    res['pie_notes'] = PIE_NOTES
res['blueprint_errors'] = _n or 'none'
res
