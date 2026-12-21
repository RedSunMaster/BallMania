# Rock Paper Stampede pass-through cue (21 December 2026): a ball you can't affect fades to half on your screen
# while you pass through it, and a shielded ball sits at 0.7. Local cosmetic only.
# Run with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/rps_ghost.py   (opens the map itself)
LAG = 150
import json

MAP = '/Game/BallMania/Minigames/RockPaperStampede/RockPaperStampede'
if 'RockPaperStampede' not in u.EditorLevelLibrary.get_editor_world().get_name():
    L.load_level(MAP)
    await asyncio.sleep(2.0)
assert await start_pie(2)
out = {'lag': LAG}


def players(w):
    return [b for b in chars(w, 'RPS_Ball') if pname(b) != 'AI']


def cli():
    return next(w for w in worlds() if w != srv())


def twin(w, b):
    return next((x for x in chars(w, 'RPS_Ball') if pname(x) == pname(b)), None)


def put(b, pos):
    for w in worlds():
        x = twin(w, b)
        if x:
            x.character_movement.stop_movement_immediately()
            x.set_actor_location(pos, False, True)


def fades():
    """Each machine's FadeNow for the host's ball and the client's ball."""
    return {('host' if w == srv() else 'client'): {('host_ball' if pname(b) == pname(hb) else 'client_ball'): round(gp(b, 'FadeNow'), 2)
                                                    for b in players(w)} for w in worlds()}


LOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
log0 = len(open(LOG, encoding='utf-8', errors='ignore').read())
try:
    for _ in range(200):
        await asyncio.sleep(0.1)
        if len(worlds()) == 2 and all(mypawn(w) for w in worlds()):
            break
    set_lag(LAG)
    await asyncio.sleep(1.0)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.0)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    for _ in range(300):
        if gsv('Phase') == 1 and all(len(players(w)) == 2 for w in worlds()):
            break
        await asyncio.sleep(0.05)
    await asyncio.sleep(3.5)    # first-flip shields wear off
    hb = mypawn(srv())
    cb = twin(srv(), mypawn(cli()))
    # bots out of the way
    for i, b in enumerate([b for b in chars(srv(), 'RPS_Ball') if pname(b) == 'AI']):
        b.set_actor_location(V(-1500 + 120 * i, -700, gp(hb, 'root_component').get_world_location().z), False, True)
    z = hb.get_actor_location().z
    out['kinds_start'] = [gp(hb, 'Kind'), gp(cb, 'Kind')]
    # 1. same type, no shield, overlapping: each machine fades the other ball to 0.5, own ball stays 1
    gm().call_method('ChangeType', (cb, gp(hb, 'Kind'), -1.0, ''))
    await asyncio.sleep(0.8)
    out['far_same'] = fades()
    trace = []
    put(cb, V(300, 0, z))
    await asyncio.sleep(0.8)
    for i in range(24):
        # only the host's own ball is moved (the host owns it); the client's ball stays where its owner left it
        c = cb.get_actor_location()
        hb.character_movement.stop_movement_immediately()
        hb.set_actor_location(V(c.x - 30, c.y, c.z), False, True)
        await asyncio.sleep(0.05)
        if i % 4 == 3:
            trace.append((fades(), [r1(twin(w, cb).get_actor_location()) for w in worlds()], [r1(twin(w, hb).get_actor_location()) for w in worlds()]))
    out['overlap_trace'] = trace
    out['overlap_same'] = fades()
    out['overlap_dist'] = [round((twin(w, hb).get_actor_location() - twin(w, cb).get_actor_location()).length()) for w in worlds()]
    out['shot_same_client'] = await shot(cli(), 'rps_ghost_same_client', 1600)
    out['shot_same_host'] = await shot(srv(), 'rps_ghost_same_host', 1600)
    # 2. apart again: back to solid
    put(cb, V(600, 0, z))
    await asyncio.sleep(0.6)
    out['apart'] = fades()
    # 3. a shielded ball of another type sits at 0.7 everywhere
    gm().call_method('ChangeType', (cb, (gp(hb, 'Kind') + 1) % 3, 3.0, ''))
    await asyncio.sleep(0.8)
    out['shielded_apart'] = fades()
    out['shot_shield_host'] = await shot(srv(), 'rps_ghost_shield_host', 1600)
    out['kinds_end'] = [gp(hb, 'Kind'), gp(cb, 'Kind')]
    t = open(LOG, encoding='utf-8', errors='ignore').read()[log0:]
    out['errors'] = t.count('Blueprint Runtime Error')
finally:
    stop_pie()
json.dumps(out)
