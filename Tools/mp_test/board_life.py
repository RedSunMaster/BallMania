# The pieces on the board look, react and hop (Richard, 25 December 2026). From a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_life.py
# Cookie Grab, host and one client, about 50 s. Both machines are read and must show:
#  - waiting for the roll: the roller looks up at the die, the other piece looks at the roller; both faces to the camera
#  - the roll: effort on the jump; then the roller passes the other piece: each looks at the other, and it leans away
#  - a swap: the picked piece is shocked, both are dizzy after the flight, no longer than a few seconds
#  - small hops never move the piece itself, and never show under the die
#  - not fed any more, a piece is an ordinary ball again: ball and hat back in place
# Captures: Saved/MpTest/life_<wait|pass|dizzy>_<host|client>.png
import sys, json, math
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Tools')
import importlib, magma_loop_layout as layout
importlib.reload(layout)
log, bad = {}, []
NAMES = ('host', 'client')
norm = lambda a: (a + 180) % 360 - 180
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()


def ok(name, good, seen):
    log[name] = seen
    if not good:
        bad.append(name)


async def until(f, secs=20, what=''):
    for _ in range(int(secs * 30)):
        if f():
            return
        await asyncio.sleep(1 / 30)
    raise AssertionError((what, gsv('Stage'), gsv('EventText'), log))


def life(w, ball):
    """the brain of the piece with this colour on that machine"""
    for b in gp(gs(w), 'Lives'):
        if b and gp(b, 'Who') and gp(gp(b, 'Who'), 'BallIndex') == ball:
            return b


def read(w, ball):
    b = life(w, ball)
    c = gp(b, 'Piece')
    wear = gp(c, 'Wear')
    now = u.GameplayStatics.get_time_seconds(w)
    at, mesh = c.get_actor_location(), gp(c, 'Ball').get_world_location()
    cam, me = gp(b, 'Cam'), gp(b, 'MyPos')
    face = norm(gp(c, 'HeadYawNow') - math.degrees(math.atan2(cam.y - me.y, cam.x - me.x)))
    return dict(topic=gp(b, 'Topic'), shown=gp(b, 'Shown'), stage=gp(b, 'Stage'), pitch=round(gp(c, 'HeadPitchNow')), from_camera=round(face), mood=gp(wear, 'Mood') if gp(wear, 'MoodUntil') > now else 0,
                lift=round(gp(b, 'Lift'), 1), lean=round(gp(b, 'Lean').length(), 1), off=round((mesh - at).length(), 1), fed=gp(c, 'BrdUntil') > now)


async def watch(done, secs):
    """reads both pieces on both machines every frame or so until done() or time is up: [machine][piece] -> list"""
    out = [[[], []], [[], []]]
    for _ in range(int(secs * 30)):
        for m, w in enumerate(machines):
            for i, ball in enumerate((mover, other)):
                out[m][i].append(read(w, ball))
        if done():
            break
        await asyncio.sleep(1 / 30)
    return out


async def both(tag):
    for name, w in zip(NAMES, machines):
        await shot(w, 'life_%s_%s' % (tag, name), 1280)


settings = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(settings, k) for k in ('new_window_width', 'new_window_height', 'client_window_width', 'client_window_height')}
for k in dims:
    settings.set_editor_property(k, 1280 if k.endswith('width') else 718)
try:
    await start_board_pie(2, 1, 3, 30)
    g = gm()
    for k, v in dict(bMinigames=False, RollWait=90., ForkWait=.4).items():
        g.set_editor_property(k, v)
    for w, (hat, face) in zip([srv()] + [w for w in worlds() if w != srv()], ((12, 3), (6, 5))):        # faces and hats for this session only, never the settings file
        c = u.GameplayStatics.get_player_controller(w, 0)
        c.call_method('Server_SetLook', (gp(gp(c, 'player_state'), 'BallIndex'), 12, 0, hat, face, 0, 0))
    await roll_for_order()
    machines = [srv()] + [w for w in worlds() if w != srv()]
    spaces = list(gp(g, 'SpaceList'))
    me = gsv('TurnPlayer')
    you = next(p for p in gsv('Order') if p != me)
    mover, other = gp(me, 'BallIndex'), gp(you, 'BallIndex')
    g.call_method('ClearTurnTimers')
    # the other piece one space ahead, so every roll meets it, and the jar more than a roll away
    step = {s['id']: layout.exits(s) for s in layout.SPACES}
    start = next(s['id'] for s in layout.SPACES if s['kind'] == 'B' and len(step[s['id']]) == 1 and len(step[step[s['id']][0]]) == 1)
    way, near = [start, step[start][0]], layout.distances(start)
    g.call_method('DevJar', (next(spaces[s['id']] for s in layout.SPACES if s['jar_ok'] and near.get(s['id'], 0) > 8),))
    g.call_method('DevPlace', (me, spaces[start])); g.call_method('DevPlace', (you, spaces[way[1]]))
    await asyncio.sleep(1.6)

    s = await watch(lambda: False, 1.0)
    for m in (0, 1):
        # a sample with its eyes on the die: now and then it looks at the camera instead
        a, b = next((x for x in reversed(s[m][0]) if x['shown'] == 1), s[m][0][-1]), s[m][1][-1]
        ok('wait ' + NAMES[m], a['topic'] == 1 and a['pitch'] > 25 and abs(a['from_camera']) < 40 and b['topic'] == 5 and a['fed'] and b['fed'], (a, b))
    await both('wait')

    g.call_method('DoRoll')
    s = await watch(lambda: gsv('Stage') == 3, 5)
    for m in (0, 1):
        ok('jump ' + NAMES[m], 2 in {x['mood'] for x in s[m][0]} and max(x['off'] for x in s[m][0]) < 2, sorted({x['mood'] for x in s[m][0]}))
    s = await watch(lambda: gsv('Stage') not in (3, 4), 12)
    for m in (0, 1):
        mine, theirs = s[m]
        ok('pass ' + NAMES[m], 6 in {x['topic'] for x in mine} and max(x['lean'] for x in theirs) > 2 and max(x['lift'] for x in theirs) < 29 and 5 in {x['topic'] for x in theirs},
           dict(roller=sorted({x['topic'] for x in mine}), lean=max(x['lean'] for x in theirs), hop=max(x['lift'] for x in theirs)))
    await both('pass')

    # a swap: the other one is the only name on the die
    await until(lambda: gsv('Stage') in (0, 1), 45, 'next turn')
    await until(lambda: gsv('Stage') == 1, 10, 'next turn')
    g.call_method('ClearTurnTimers')
    for _ in range(3):
        if gsv('TurnPlayer') == me:
            break
        g.call_method('EndTurn'); await asyncio.sleep(.3)
        await until(lambda: gsv('Stage') == 1, 10, 'my turn'); g.call_method('ClearTurnTimers')
    swap = next(x['id'] for x in layout.SPACES if x['kind'] == 'W')
    g.call_method('DevPlace', (me, spaces[swap])); await asyncio.sleep(.5)
    g.call_method('Land')
    s = await watch(lambda: gsv('Stage') == 10, 12)          # EventWait presses for the player at stage 14
    for m in (0, 1):
        ok('picked ' + NAMES[m], 3 in {x['mood'] for x in s[m][1] if x['stage'] == 7}, sorted({(x['stage'], x['mood']) for x in s[m][1]}))
        up = [x for x in s[m][0] if x['stage'] == 14]
        ok('event die ' + NAMES[m], not up or up[-1]['topic'] == 1, len(up))
    s = await watch(lambda: all(read(w, x)['mood'] == 5 for w in machines for x in (mover, other)), 4)
    for m in (0, 1):
        ok('dizzy ' + NAMES[m], s[m][0][-1]['mood'] == 5 and s[m][1][-1]['mood'] == 5, (s[m][0][-1]['mood'], s[m][1][-1]['mood']))
    await both('dizzy')

    # nobody feeds the client's copies any more (as after travel): ordinary balls again
    w = machines[1]
    left = [gp(life(w, x), 'Piece') for x in (mover, other)]
    for x in (mover, other):
        life(w, x).call_method('Begin', (None, None))         # a brain without a player feeds nothing
    await asyncio.sleep(.6)
    ok('let go', all(not gp(c, 'bBrdOn') and (gp(c, 'Ball').get_world_location() - c.get_actor_location()).length() < .1 for c in left), [gp(c, 'bBrdOn') for c in left])
finally:
    for k, v in dims.items():
        settings.set_editor_property(k, v)
    if worlds():
        stop_pie()
json.dumps(dict(bad=bad, **log), default=str)
