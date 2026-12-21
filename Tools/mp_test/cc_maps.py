# Other maps that use BP_BreakawayFloor (follow-up perf pass, 21 December 2026): Playground (spawners) and
# KitReview (a race crumble stone, which grows the piece back). Host + client, 50 ms lag: on each map start up to
# three pieces crumbling on the host and log when host and client see health 1, 0, Falling and the actor gone;
# on KitReview also wait for the stone's piece to grow back on both. Captures from the client world.
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/cc_maps.py
import json, time, glob

OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'Followup/CookieCrumble/'
LOG = sorted(glob.glob(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania*.log'), key=os.path.getmtime)
LOG = [l for l in LOG if 'PIEGame' not in l][-1]
logpos = os.path.getsize(LOG)
res = {}


def floors(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BreakawayFloor' in a.get_class().get_name()]


def match(w, loc):
    fs = [f for f in floors(w) if (f.get_actor_location() - loc).length() < 5]
    return fs[0] if fs else None


async def run_map(path, name):
    r = {}
    u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + path)
    for i in range(300):
        await asyncio.sleep(0.1)
        if len(worlds()) == 2 and all(name in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()):
            break
    await asyncio.sleep(2.0)
    set_lag(50, False)
    hw, cw = srv(), worlds()[1]
    hf = floors(hw)
    r['floors'] = [len(hf), len(floors(cw))]
    if not hf:
        return r
    picks = hf[:3]
    locs = [f.get_actor_location() for f in picks]
    cfs = [match(cw, l) for l in locs]
    tl = {i: {} for i in range(len(picks))}
    t0 = time.time()
    for f in picks:
        f.call_method('StartCrumbling')
    shot_done = False
    while time.time() - t0 < 3.2:
        t = time.time() - t0
        for i in range(len(picks)):
            for side, a in (('h', picks[i]), ('c', cfs[i])):
                ok = a is not None and u.SystemLibrary.is_valid(a)
                hp = gp(a, 'currentFloorHealth') if ok else None
                fa = gp(a, 'Falling') if ok else None
                for k, cond in (('hp1', hp == 1.0), ('hp0', hp == 0.0), ('fall', fa is True), ('gone', not ok)):
                    if cond and (side + k) not in tl[i]:
                        tl[i][side + k] = round(t, 2)
        if not shot_done and t > 1.25:
            shot_done = True
            l = locs[0]
            c = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': cw.get_path_name()},
                                camera={'location': {'x': l.x + 330, 'y': l.y - 260, 'z': l.z + 300},
                                        'rotation': {'pitch': -38.0, 'yaw': 142.0, 'roll': 0.0}, 'fOV': 70.0},
                                options={'width': 960, 'height': 540}, mode='Lit')
            p = OUT + 'maps_%s_falling.png' % name
            open(p, 'wb').write(base64.b64decode(c['image']['data']))
            r['shot'] = p
        await asyncio.sleep(0.0)
    r['timeline'] = tl
    if name == 'KitReview':
        for _ in range(80):
            await asyncio.sleep(0.1)
            if all(match(w, locs[0]) for w in (hw, cw)):
                break
        r['regrown_host_client'] = [bool(match(w, locs[0])) for w in (hw, cw)]
    set_lag(0, False)
    return r


try:
    assert await start_pie(2)
    await asyncio.sleep(1.0)
    res['Playground'] = await run_map('/Game/BallMania/Maps/Playground/Playground', 'Playground')
    res['KitReview'] = await run_map('/Game/BallMania/Art/Stylised/Kit/KitReview', 'KitReview')
finally:
    stop_pie(2)
with open(LOG, 'rb') as fh:
    fh.seek(logpos)
    added = fh.read().decode('utf-8', 'ignore')
res['runtime_errors'] = [l.strip()[:300] for l in added.splitlines() if 'Blueprint Runtime Error' in l][:6]
res['runtime_error_count'] = sum(1 for l in added.splitlines() if 'Blueprint Runtime Error' in l)
json.dump(res, open(OUT + 'maps_check.json', 'w'), indent=1)
res
