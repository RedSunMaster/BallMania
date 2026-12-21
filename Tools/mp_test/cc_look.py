# Cookie Crumble: does a crumbling tile still look and behave the same? (follow-up perf pass, 21 December 2026)
# Host + one client, 50 ms lag. Starts one tile per layer crumbling on the host, then
#   - captures each from a fixed camera in the CLIENT world at stage 1 (0.2 s), stage 2 (0.75 s), falling (1.15 s, 1.45 s),
#   - logs, per tile, when host and client each see health 1, health 0, Falling, and the actor gone,
#   - stands the client's ball on a fresh tile and checks the ball falls through on both machines,
#   - reads new Blueprint Runtime Errors from the log.
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/cc_look.py
TAG = 'step6'
LAG = 50
import json, time, glob

OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'Followup/CookieCrumble/'
os.makedirs(OUT, exist_ok=True)
LOG = sorted(glob.glob(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania*.log'), key=os.path.getmtime)[-1]
logpos = os.path.getsize(LOG)
res = {'tag': TAG}


def floors(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BreakawayFloor' in a.get_class().get_name()]


def match(w, loc):
    fs = floors(w)
    if not fs:
        return None
    f = min(fs, key=lambda a: (a.get_actor_location() - loc).length())
    return f if (f.get_actor_location() - loc).length() < 5 else None


async def cam(w, loc, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': w.get_path_name()},
                        camera={'location': {'x': loc.x + 330, 'y': loc.y - 260, 'z': loc.z + 300},
                                'rotation': {'pitch': -38.0, 'yaw': 142.0, 'roll': 0.0}, 'fOV': 70.0},
                        options={'width': 960, 'height': 540}, mode='Lit')
    d = r['image']['data']
    p = OUT + 'look_%s_%s.png' % (TAG, name)
    open(p, 'wb').write(base64.b64decode(d))
    return p


try:
    assert await start_pie(2)
    await asyncio.sleep(1.0)
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Maps/CookieCumble/CookieCrumble')
    for i in range(400):
        await asyncio.sleep(0.1)
        if len(worlds()) == 2 and all('CookieCrumble' in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()):
            break
    await asyncio.sleep(2.0)
    gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    for _ in range(200):
        if gsv('Phase') == 1:
            break
        await asyncio.sleep(0.05)
    await asyncio.sleep(1.0)
    set_lag(LAG, False)
    await asyncio.sleep(0.5)
    hw, cw = srv(), worlds()[1]
    hf = floors(hw)
    zs = sorted({round(f.get_actor_location().z) for f in hf})
    pawns = [mypawn(w).get_actor_location() for w in worlds()]
    picks = []
    for z in zs:
        layer = [f for f in hf if round(f.get_actor_location().z) == z and not gp(f, 'Crumbling')]
        layer.sort(key=lambda f: -min((f.get_actor_location() - p).length() for p in pawns))
        picks.append(layer[0])
    locs = [f.get_actor_location() for f in picks]
    cfs = [match(cw, l) for l in locs]
    tl = {i: {} for i in range(len(picks))}
    t0 = time.time()
    for f in picks:
        f.call_method('StartCrumbling')
    shots_due = [(0.2, 'stage1'), (0.75, 'stage2'), (1.15, 'falling'), (1.45, 'falling_late')]
    while time.time() - t0 < 2.6:
        t = time.time() - t0
        for i in range(len(picks)):
            for side, a in (('h', picks[i]), ('c', cfs[i])):
                ok = a is not None and u.SystemLibrary.is_valid(a)
                hp = gp(a, 'currentFloorHealth') if ok else None
                fa = gp(a, 'Falling') if ok else None
                for key_, cond in (('hp1', hp == 1.0), ('hp0', hp == 0.0), ('fall', fa is True), ('gone', not ok)):
                    if cond and (side + key_) not in tl[i]:
                        tl[i][side + key_] = round(t, 3)
        if shots_due and t >= shots_due[0][0]:
            at, nm = shots_due.pop(0)
            for i in (len(picks) - 1, 1):
                res.setdefault('shots', []).append(await cam(cw, locs[i], '%s_layer%d' % (nm, i)))
        await asyncio.sleep(0.0)
    res['timeline'] = tl
    res['layers'] = zs
    # the client's ball on a fresh tile: it must fall through on both machines once the tile goes
    cp = mypawn(cw)
    hpawn = next(p for p in u.GameplayStatics.get_all_actors_of_class(hw, u.Character) if pname(p) == pname(cp))
    for p in (hpawn, cp):
        p.get_movement_component().stop_movement_immediately()
    await asyncio.sleep(0.6)
    bl = hpawn.get_actor_location()
    under = [f for f in floors(hw) if f.get_actor_location().z < bl.z and not gp(f, 'Crumbling')]
    tz = max(f.get_actor_location().z for f in under)
    near = [f for f in under if abs(f.get_actor_location().z - tz) < 5 and ((f.get_actor_location().x - bl.x) ** 2 + (f.get_actor_location().y - bl.y) ** 2) ** 0.5 < 260]
    tile = near[0]
    z0 = [hpawn.get_actor_location().z, cp.get_actor_location().z]
    t1 = time.time()
    for f in near:
        f.call_method('StartCrumbling')
    res['ball_tiles'] = len(near)
    res['ball_tile_xy_dist'] = [round(((f.get_actor_location().x - bl.x) ** 2 + (f.get_actor_location().y - bl.y) ** 2) ** 0.5) for f in near]
    drop = {}
    while time.time() - t1 < 3.0:
        t = time.time() - t1
        if 'h' not in drop and hpawn.get_actor_location().z < tz - 150:
            drop['h'] = round(t, 2)
        if 'c' not in drop and cp.get_actor_location().z < tz - 150:
            drop['c'] = round(t, 2)
        await asyncio.sleep(0.02)
    res['ball_drop'] = dict(start_z=[round(z) for z in z0], tile_z=round(tz), fell_below_tile_at=drop,
                            dist_to_tile=round((tile.get_actor_location() - hpawn.get_actor_location()).length()) if u.SystemLibrary.is_valid(tile) else 'gone')
finally:
    stop_pie(2)
with open(LOG, 'rb') as fh:
    fh.seek(logpos)
    added = fh.read().decode('utf-8', 'ignore')
res['runtime_errors'] = [l.strip()[:300] for l in added.splitlines() if 'Blueprint Runtime Error' in l][:10]
res['runtime_error_count'] = sum(1 for l in added.splitlines() if 'Blueprint Runtime Error' in l)
json.dump(res, open(OUT + 'look_%s.json' % TAG, 'w'), indent=1)
res
