# Helpers put in front of every scenario by run.py. Runs inside the editor.
import unreal as u, asyncio, base64, os

L = u.get_editor_subsystem(u.LevelEditorSubsystem)
V = u.Vector
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'MpTest/'
PIE_NOTES = []          # what start_pie had to put right; a test may print it


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def srv():
    return next(w for w in worlds() if u.GameplayStatics.get_game_mode(w))


def gm():
    return u.GameplayStatics.get_game_mode(srv())


def gs(w=None):
    return u.GameplayStatics.get_game_state(w or srv())


def gp(o, n):
    try:
        return o.get_editor_property(n)
    except Exception:
        return 'ERR'


def gsv(n):
    return gp(gs(), n)


def mypawn(w):
    c = u.GameplayStatics.get_player_controller(w, 0)
    return c.get_controlled_pawn() if c else None


def chars(w, cls='PvB_Character'):
    # get_all_actors_of_class with a loaded Blueprint class finds nothing in PIE: filter by name
    return [c for c in u.GameplayStatics.get_all_actors_of_class(w, u.Character) if cls in c.get_class().get_name()]


def pname(p):
    ps = gp(p, 'player_state')
    return ps.get_player_name() if ps and ps != 'ERR' else 'AI'


def find(w, name):
    return next((p for p in chars(w) if pname(p) == name), None)


def r1(v):
    return (round(v.x), round(v.y), round(v.z))


def pts(w=None):
    return [(p.get_player_name()[-4:], gp(p, 'Points')) for p in gs(w).get_editor_property('player_array')]


def ctrl_down():
    return u.InputLibrary.modifier_keys_state_is_control_down(u.InputLibrary.get_modifier_keys_state())


def host_is_spectator():
    """Play started with Ctrl held (or as Simulate) gives the host the engine's plain PlayerController and no ball
    (PlayLevel.cpp, "If control is pressed"). Only the server's world is asked: a joining client has a plain stand-in for a moment."""
    for w in worlds():
        mode = u.GameplayStatics.get_game_mode(w)
        pc = u.GameplayStatics.get_player_controller(w, 0) if mode else None
        if pc and pc.get_class().get_name() == 'PlayerController':
            wanted = gp(mode, 'player_controller_class')
            return wanted != 'ERR' and wanted is not None and wanted.get_name() != 'PlayerController'
    return False


def who_has_no_ball():
    """One line a machine for a failed assert: its map, its controller and whether it has a ball."""
    out = []
    for w in worlds():
        pc = u.GameplayStatics.get_player_controller(w, 0)
        out.append('%s %s: %s, %s' % ('host' if u.GameplayStatics.get_game_mode(w) else 'client', w.get_name(),
                                      pc.get_class().get_name() if pc else 'no controller', 'ball' if pc and pc.get_controlled_pawn() else 'NO BALL'))
    return '\n'.join(out) or 'nothing is playing'


async def _end_play():
    L.editor_request_end_play()
    for _ in range(100):
        await asyncio.sleep(0.1)
        if not worlds():
            break
    await asyncio.sleep(1)


async def start_pie(players=3, timeout=20):
    """Start Play In Editor as a listen server with this many windows, and wait for every pawn. False: somebody still has none
    (who_has_no_ball() says who). A host that starts as a spectator is noticed at once and play is started once more."""
    st = u.get_default_object(u.LevelEditorPlaySettings)
    st.set_editor_property('play_number_of_clients', players)
    st.set_editor_property('play_net_mode', u.PlayNetMode.PIE_LISTEN_SERVER)
    st.set_editor_property('run_under_one_process', True)
    for again in (False, True):
        if not worlds():
            for _ in range(50):
                if not ctrl_down():
                    break
                await asyncio.sleep(0.1)
            if ctrl_down():
                raise RuntimeError('Ctrl is held down: play would start the host as a spectator, without a ball. Let go and run again.')
            L.editor_request_begin_play()
        spectator = False
        for _ in range(timeout * 2):
            await asyncio.sleep(0.5)
            if host_is_spectator():
                spectator = True
                break
            if len(worlds()) >= players and all(mypawn(w) for w in worlds()):
                return True
        if not spectator:
            return False
        await _end_play()
        if again:
            raise RuntimeError('The host started as a spectator twice (plain PlayerController). The editor thinks Ctrl is held: click in it and tap Ctrl.')
        PIE_NOTES.append('The host started as a spectator (plain PlayerController, no ball): play was ended and started again.')
        u.log_warning(PIE_NOTES[-1])


def stop_pie(players_after=2):
    for w in worlds():
        u.SystemLibrary.execute_console_command(w, 'NetEmulation.PktLag 0')
    L.editor_request_end_play()
    u.get_default_object(u.LevelEditorPlaySettings).set_editor_property('play_number_of_clients', players_after)


async def key(w, names, dur=0.1):
    """Hold keys on one machine's own player (client windows included)."""
    ents = [{'key': {'keyName': n}, 'value': {'x': 1, 'y': 0, 'z': 0}} for n in names]
    try:
        return await call_tool('InputToolset.InputToolset.ApplyInput', request={
            'entries': ents, 'durationSeconds': dur, 'world': {'refPath': w.get_path_name()}})
    except Exception as e:
        return 'KEYERR ' + str(e)[:200]


def kick(w, names, dur):
    return asyncio.ensure_future(key(w, names, dur))


async def shot(w, name, res=960):
    """Save what that machine's player sees to Saved/MpTest/<name>.png."""
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
                        world={'refPath': w.get_path_name()}, maxResolution=res)
    os.makedirs(SHOTS, exist_ok=True)
    open(SHOTS + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return SHOTS + name + '.png'


def set_lag(ms, show_corrections=True):
    for w in worlds():
        u.SystemLibrary.execute_console_command(w, 'NetEmulation.PktLag %d' % ms)
        u.SystemLibrary.execute_console_command(w, 'p.NetShowCorrections %d' % int(show_corrections))


# ---- Pins vs Balls ----

async def next_live(maxs=60):
    """Wait for the next Pins vs Balls run to go live. With HOLD THE START saved on, StartMatch
    (closes the ready check) then StartRound releases a held round; StartRound alone leaves the
    "Press R when you're ready" strip on screen. Runs keep going between scripts, so wait and
    act in the same script."""
    rid = gp(gs(), 'RunId')
    for i in range(int(maxs * 10)):
        if gsv('Phase') == 0 and i % 50 == 5:
            gm().call_method('StartMatch')
            gm().call_method('StartRound')
        if gsv('RunState') in (1, 2) and gp(gs(), 'RunId') != rid:
            while gsv('RunState') == 1:
                await asyncio.sleep(0.05)
            return True
        await asyncio.sleep(0.1)
    return False


def sides():
    """(worlds, player names, indices of balls, indices of pins) for the current run."""
    ws = worlds()
    names = [pname(mypawn(w)) for w in ws]
    kinds = {pname(p): gp(p, 'Kind') for p in chars(srv())}
    return ws, names, [i for i, n in enumerate(names) if kinds[n] == 0], [i for i, n in enumerate(names) if kinds[n] == 1]


async def steer(wb, target, secs):
    """Steer the ball on machine wb at the named pin with A/D taps, like a player would."""
    me = pname(mypawn(wb))
    for _ in range(int(secs * 10)):
        b, p = find(srv(), me), find(srv(), target)
        if not b or not p or gp(p, 'bDown') or gsv('RunState') != 2:
            break
        dy = p.get_actor_location().y - b.get_actor_location().y
        k = 'D' if dy > 25 else ('A' if dy < -25 else None)
        if k:
            await key(wb, [k], 0.1)
        else:
            await asyncio.sleep(0.1)


class Rec:
    """Records every callout (with how many were sent since the last frame read) and positions."""
    def __init__(s):
        s.calls, s.tl, s.cid = [], [], gp(gs(), 'CalloutId')

    def tick(s, t):
        c = gp(gs(), 'CalloutId')
        if c != s.cid:
            s.calls.append((round(t, 1), c - s.cid, gp(gs(), 'Callout')))
            s.cid = c
        s.tl.append((round(t, 1), gsv('RunState'), [(pname(p)[-4:], gp(p, 'Kind'), gp(p, 'bDown'), r1(p.get_actor_location())) for p in chars(srv())]))


async def watch(rec, secs):
    t = 0.0
    while t < secs:
        rec.tick(t)
        await asyncio.sleep(0.1)
        t += 0.1
        if gsv('RunState') == 3 and t > 0.5:
            rec.tick(t)
            break


def cams():
    """Each machine's own player: name, Kind, camera yaw (a pin should face 180, down the lane)."""
    out = []
    for w in worlds():
        c = u.GameplayStatics.get_player_controller(w, 0)
        p = c.get_controlled_pawn()
        out.append((pname(p)[-4:], gp(p, 'Kind'), round(c.get_control_rotation().yaw)))
    return out


def trust_clients():
    """What ClientAuthorativePosition in DefaultGame.ini does, per pawn, for an editor that started
    before that setting was there: the server takes each client's position as it comes."""
    for p in u.GameplayStatics.get_all_actors_of_class(srv(), u.Character):
        p.character_movement.set_editor_property('server_accept_client_authoritative_position', True)

async def start_board_pie(players, mode=0, jars=3, rounds=None, event_wait=.6):
    """Configure GI before staging. Travel in PIE to leave a dirty editor Lobby untouched.
    event_wait: a chance, swap or eruption die waits for the turn player's press (stage 14) with no time limit, so the
    game presses after this many seconds; 0 leaves it to the test. Back from a minigame it is 0 again: set it, or RollWait."""
    assert not worlds(), 'Another PIE session is running'
    if u.EditorLevelLibrary.get_editor_world().get_name() != 'Lobby':
        assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
        assert not worlds()
        L.load_level('/Game/BallMania/Lobby/Lobby')
    assert u.EditorLevelLibrary.get_editor_world().get_name() == 'Lobby' and not worlds()
    assert await start_pie(players)
    await asyncio.sleep(.6)
    gi = u.GameplayStatics.get_game_instance(srv())
    if rounds is not None:
        gi.call_method('BeginMatch', (4, rounds))
    gi.call_method('SetBoardMode', (mode, jars))
    board = 'Board_MagmaLoop' if mode else 'Board_MagmaFoundry'
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Board/Maps/'+board)
    for _ in range(500):
        await asyncio.sleep(.03)
        if len(worlds()) == players and all(board in w.get_name() for w in worlds()):
            if rounds is not None:
                gm().set_editor_property('MaxRounds', rounds)
            gm().set_editor_property('EventWait', event_wait)
            return
    raise AssertionError('Board travel timed out')

async def roll_for_order():
    """Drive the real opening flow with distinct values for short board scenarios."""
    readied = False
    for _ in range(800):
        # the ready screen has no time limit since the flow pass: end the fly-through and ready everyone once
        if gsv('Stage') == 12 and not readied and gsv('IntroEnd') > 0:
            gm().call_method('DevReadyAll')
            readied = True
        if gsv('Stage') == 13:
            for i, player in enumerate(gsv('Order')):
                if not gp(player,'OpeningFace'):
                    gm().call_method('DevOpening',(player,6-i%6))
        if gsv('Stage') == 1:
            return
        await asyncio.sleep(.05)
    raise AssertionError(('No first turn',gsv('Stage')))
