# Boost in the lobby (25 December 2026): python Tools/mp_test/run.py Tools/mp_test/lobby_boost.py, with Lobby open and not playing.
# Host and one client press Left Shift; the client again with a menu open, when nothing may happen. About 20 s.
import json
assert await start_pie(2, 30)
await asyncio.sleep(3)
out = {}
h = srv(); c = next(w for w in worlds() if w != h)
async def press(w, tag):
    p = mypawn(w); idp = gp(gp(p, 'player_state'), 'BallIndex')
    far = next(b for b in chars(h, 'BP_') if gp(b, 'player_state') and gp(gp(b, 'player_state'), 'BallIndex') == idp)
    kick(w, ['LeftShift'], .1); top = [0, 0]; fx = 0
    for _ in range(25):
        await asyncio.sleep(.04)
        for i, b in enumerate((p, far)): v = b.get_velocity(); top[i] = max(top[i], round((v.x ** 2 + v.y ** 2) ** .5))
        fx = max(fx, gp(p, 'BoostFX'))
    out[tag] = dict(own=top[0], on_host=top[1], fx=round(fx, 2)); return p
await press(h, 'host'); await press(c, 'client'); await shot(c, 'lobby_boost_client')
await asyncio.sleep(3.5)
pc = u.GameplayStatics.get_player_controller(c, 0)
await key(c, ['Escape'], .1); await asyncio.sleep(.6); out['pause_open'] = str(gp(pc, 'PauseOpen')); out['ready_again'] = str(gp(pc, 'bCanBoost'))
await press(c, 'client_menu_open')
stop_pie()
json.dumps(out)
