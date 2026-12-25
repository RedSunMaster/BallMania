"""Hey Presto without jumping, host and one client (about 40 s). HeyPresto map open, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/hey_presto_nojump.py
The jump key does nothing on either window, and with jumping switched on for a moment the same key press does lift the ball, so the test can see a jump.
The HUD offers no jump. The client rolls into the pit with ordinary movement input and is back without a jump. Nothing is saved. Pictures of the briefing and of play
from both windows: Saved/playtest25b/presto-crates/shots/."""
import time, json
G = u.GameplayStatics
SHOTS = 'G:/Documents/Projects/BallMania/Saved/playtest25b/presto-crates/shots/'
said, bad, mine = [], [], False
ST = u.get_default_object(u.LevelEditorPlaySettings)
KEEP = {k: gp(ST, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}


def check(ok, *what):
    (said if ok else bad).append([str(x)[:300] for x in what])
async def until(f, limit, what):
    end = time.monotonic() + limit
    while not f():
        assert time.monotonic() < end, 'waited too long: ' + what
        await asyncio.sleep(.01)
pc = lambda w: G.get_player_controller(w, 0)
number = lambda w: gp(gp(pc(w), 'player_state'), 'BallIndex')
def ball(w, no): return next((b for b in chars(w, 'BP_HP_Ball') if gp(b, 'ColorIndex') == no), None)
async def lift(w):
    """how far that window's ball rises on each machine in the 0.9 s after its jump key, in cm"""
    no = number(w); start = {x: ball(x, no).get_actor_location().z for x in worlds()}; most = {x: 0 for x in worlds()}
    press = kick(w, ['SpaceBar'], .1); end = time.monotonic() + .9
    while time.monotonic() < end or not press.done():
        for x in worlds():
            b = ball(x, no)
            if b: most[x] = max(most[x], b.get_actor_location().z - start[x])
        await asyncio.sleep(0)
    r = press.result()
    assert not str(r).startswith('KEYERR'), r
    return [round(most[x]) for x in worlds()]


try:
    if worlds(): raise RuntimeError('Play is already running: leave it alone')
    if u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() != 'HeyPresto': raise RuntimeError('Open the HeyPresto map first')
    mine = True
    assert await start_pie(2, 40), 'two windows did not start'
    host = srv(); client = next(w for w in worlds() if w != host); both = {'host': host, 'client': client}
    await asyncio.sleep(2.5)
    for k, w in both.items(): await shot(w, 'presto_briefing_' + k, 1600)
    if gsv('Phase') != 1: gm().call_method('StartMatch'); await asyncio.sleep(.6)
    if gsv('Phase') != 1: gm().call_method('StartRound')           # the dev menu's HOLD THE START may be on
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 40, 'the round starts')
    await asyncio.sleep(.8)                                        # the lights fly for 3.6 s or more in the first round
    for k, w in both.items():
        f = gp(pc(w), 'HudFrame'); seen = {n: str(gp(f, n)) for n in ('MoveLabel', 'JumpLabel', 'BoostLabel')}
        check(gp(pc(w), 'bCanJump') is False and seen['JumpLabel'] == '' and seen['MoveLabel'] and seen['BoostLabel'], k, 'HUD', seen)
        await shot(w, 'presto_play_' + k, 1600)
    for k, w in both.items():
        up = await lift(w); check(max(up) < 5, k, 'jump key, ball rises cm on host and client', up)
    for k, w in both.items():
        pc(w).set_editor_property('bCanJump', True)
        try: up = await lift(w)
        finally: pc(w).set_editor_property('bCanJump', False)
        check(min(up) > 60, k, 'the same key with jumping on for a moment, rises cm', up)
    # into the pit in front, and back again
    gone, end, no = False, time.monotonic() + 12, number(client)
    while not gone and gsv('Phase') == 1:
        assert time.monotonic() < end, 'the client never fell in'
        p = mypawn(client)
        if p: at = p.get_actor_location(); p.add_movement_input(V(max(-1, min(1, -at.x / 150)), -1, 0), 1, False)
        else: gone = True
        await asyncio.sleep(0)
    check(gone, 'the client rolled into the pit')
    t = time.monotonic(); await until(lambda: mypawn(client) and ball(host, no), 5, 'the ball to come back'); t = time.monotonic() - t; await asyncio.sleep(.5)
    z = [round(ball(w, no).get_actor_location().z) if ball(w, no) else None for w in worlds()]
    check(t < 3.5 and None not in z and min(z) > 1990, 'back after s, height on both machines (stage 2000)', round(t, 1), z)
except Exception as e:
    bad.append('stopped: ' + repr(e)[:600])
finally:
    if mine:
        stop_pie()
        for k, v in KEEP.items(): ST.set_editor_property(k, v)
json.dumps(dict(passed=not bad, failed=bad, seen=said))
