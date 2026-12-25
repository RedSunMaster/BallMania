# Head and hat movement (docs/customise.md, "The head follows the camera"): python Tools/mp_test/run.py Tools/mp_test/head_moves.py
# Play the Lobby first with a host and a client. The client nods, flicks, stands still and spins; both machines are read.
# Changes looks for this session only (Server_SetLook), never the settings file. About 25 s.
import json, math, time
h = srv(); c = next(w for w in worlds() if w != h)
pc = lambda w: u.GameplayStatics.get_player_controller(w, 0)
for w, l in ((h, (4, 12, 12, 29, 3, 0, 0)), (c, (1, 6, 1, 16, 5, 9, 0))): pc(w).call_method('Server_SetLook', l)       # UFO; SOMBRERO, GOOFBALL, HEART SHADES
await asyncio.sleep(1.0)
me = mypawn(c); my_id = gp(gp(me, 'player_state'), 'BallIndex')
far = next(b for b in chars(h, 'BP_') if gp(b, 'player_state') and gp(gp(b, 'player_state'), 'BallIndex') == my_id)      # the client's ball as the host sees it
norm = lambda a: (a + 180) % 360 - 180
look = lambda y, p: pc(c).set_control_rotation(u.Rotator(0, p, y))
R = pc(c).get_control_rotation(); Y, P = R.yaw, norm(R.pitch)
OUT, bad = {}, []
def ok(n, v, x): OUT[n] = x; (v or bad.append(n))
def read(b): return [round(norm(gp(b, k)), 1) for k in ('HeadYawNow', 'HatYawNow', 'HeadPitchNow')]
look(Y + 20, P); await asyncio.sleep(.3); look(Y, P); await asyncio.sleep(.6); a = read(me), read(far)      # the turn ends its look back at you, which starts after 3 s of standing still
look(Y, P + 25); await asyncio.sleep(.5); b = read(me), read(far)
ok('nod up', b[0][2] - a[0][2] > 15 and b[1][2] - a[1][2] > 15, (a, b)); await shot(h, 'head_nod', 1500)
look(Y, P); await asyncio.sleep(.5)
look(Y + 100, P); t, s = time.time(), []
while time.time() - t < 1.6:
    await asyncio.sleep(.05); s.append((read(me), read(far)))
late = [round(max(abs(norm(v[i][0] - v[i][1])) for v in s)) for i in (0, 1)]; over = [round(max(norm(v[i][1] - Y - 100) for v in s)) for i in (0, 1)]
ok('hat runs late, then past', min(late) > 25 and min(over) > 3, (late, over, s[::4]))
await asyncio.sleep(3.6)
cam = u.GameplayStatics.get_player_camera_manager(c, 0).get_camera_location() - me.get_actor_location(); want = math.degrees(math.atan2(cam.y, cam.x))
v = read(me), read(far); ok('looks back at you', gp(me, 'StillFor') > 3 and abs(norm(v[0][0] - want)) < 15, (v, round(want), gp(me, 'StillFor'), gp(far, 'StillFor')))
ok('others see it turn round', abs(norm(v[1][0] - Y - 100)) > 120, v[1]); await shot(c, 'head_back', 1500)
t, y = time.time(), Y + 100; dizzy = [0, 0]
while time.time() - t < 2.6:
    y += 11; look(norm(y), P); await asyncio.sleep(.012)
    for i, q in enumerate((me, far)): dizzy[i] = max(dizzy[i], gp(gp(q, 'Wear'), 'CellShown') if gp(gp(q, 'Wear'), 'Mood') == 5 else 0)
ok('dizzy on both', dizzy == [5, 5], (dizzy, round((y - Y - 100) / 360, 1))); await shot(c, 'head_dizzy', 1500)
await asyncio.sleep(2.2)
# a fixed camera: the host takes and passes on how far the mouse turned the head (sent by hand here: no mouse is moved)
me.call_method('Server_Head', (80, 0)); await asyncio.sleep(.6); v = norm(gp(far, 'HatYaw') - gp(me, 'AimYaw')); me.call_method('Server_Head', (0, 0)); await asyncio.sleep(.6)
ok('fixed camera head', abs(v - 80) < 3 and abs(norm(gp(far, 'HatYaw') - gp(me, 'AimYaw'))) < 3, round(v))
# side by side they look at each other: the other ball is put down beside the client's
other = next(b for b in chars(h, 'BP_') if b != far and gp(b, 'player_state')); L = far.get_actor_location(); f = u.MathLibrary.get_right_vector(u.Rotator(0, 0, gp(far, 'AimYaw')))
other.set_actor_location(u.Vector(L.x + f.x * 130, L.y + f.y * 130, L.z + 5), False, True); look(norm(gp(me, 'AimYaw') + 3), P); await asyncio.sleep(1.6)
v = [gp(b, 'Watched') for b in (far, other)]; ok('side-eye', v == [other, far] and abs(gp(far, 'WatchTurn')) > 60, (str(v[0])[-60:], gp(far, 'WatchTurn'), read(far))); await shot(h, 'head_side', 1500)
json.dumps(dict(bad=bad, **OUT), default=str)
