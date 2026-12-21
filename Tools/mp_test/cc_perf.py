# Cookie Crumble: frame cost of a worst-case break (21 December 2026 lag pass).
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/cc_perf.py
# Host plus one client, 50 ms lag. Samples the process frame (both PIE worlds share one process, so this is the
# whole cost of host + client) for IDLE s with the round running, then calls SuddenDeath and starts 20 tiles of one
# layer crumbling at once and samples STRESS s. Also counts live crumb systems (Niagara components) on the client.
# LABEL names the run in the output.
LABEL = 'step1_crumbs'
IDLE = 3.0
STRESS = 5.0
import json

EW = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
# the editor throttles to a few frames a second when it isn't the foreground window; switch that off for the run
u.SystemLibrary.execute_console_command(EW, 'set EditorPerformanceSettings bThrottleCPUWhenNotForeground False')
out = {'label': LABEL}


def floors(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BreakawayFloor' in a.get_class().get_name()]


def crumb_systems(w):
    n = 0
    for comp in u.ObjectIterator(u.NiagaraComponent):
        try:
            if comp.get_world() == w and comp.is_active():
                n += 1
        except Exception:
            pass
    return n


async def sample(secs, w=None, every=0.25):
    fr, gt, gpu, sysn = [], [], [], []
    t = 0.0
    nxt = 0.0
    while t < secs:
        r = await call_tool('PerfToolset.StatsToolset.GetFrameTimings')
        fr.append(r['frameMs'])
        gt.append(r['gameThreadMs'])
        gpu.append(r['gpuMs'])
        if w is not None and t >= nxt:
            sysn.append(crumb_systems(w))
            nxt += every
        await asyncio.sleep(0.0)
        t += r['frameMs'] / 1000.0
    def st(a):
        a = sorted(a)
        return dict(n=len(a), mean=round(sum(a) / len(a), 2), p95=round(a[int(len(a) * 0.95) - 1], 2), max=round(a[-1], 2))
    return dict(frame=st(fr), game=st(gt), gpu=st(gpu), over33=sum(1 for x in fr if x > 33.0),
                crumb_systems_max=max(sysn) if sysn else None)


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
    set_lag(50, False)
    cw = worlds()[1]
    out['floors'] = [len(floors(w)) for w in worlds()]
    out['idle'] = await sample(IDLE, cw)
    # worst case: sudden death plus 20 tiles of one layer at once
    hf = floors(srv())
    zs = sorted({round(f.get_actor_location().z) for f in hf})
    top = [f for f in hf if round(f.get_actor_location().z) == zs[-1]]
    pawns = [mypawn(w).get_actor_location() for w in worlds()]
    top.sort(key=lambda f: -min((f.get_actor_location() - p).length() for p in pawns))
    gm().call_method('SuddenDeath')
    for f in top[:20]:
        f.call_method('StartCrumbling')
    out['layers'] = zs
    out['stress'] = await sample(STRESS, cw, 0.25)
    out['client_falling_after'] = sum(1 for f in floors(cw) if gp(f, 'Falling'))
    out['phase_after'] = gsv('Phase')
    out['shot'] = await shot(cw, 'cc_perf_%s' % LABEL, 1280)
finally:
    u.SystemLibrary.execute_console_command(EW, 'set EditorPerformanceSettings bThrottleCPUWhenNotForeground True')
    stop_pie(2)
out
