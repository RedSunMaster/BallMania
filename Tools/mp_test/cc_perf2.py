# Cookie Crumble: frame cost of a worst-case break, with a breakdown of where the time goes (follow-up pass,
# 21 December 2026). Same scenario as cc_perf.py (host + one client in one process, 50 ms lag, SuddenDeath plus
# 20 tiles of the top layer at once), plus:
#   - per-frame GameThread / RenderThread / GPU times (whole process: both PIE worlds and the editor),
#   - a few stat frame trees in idle and in stress, flattened to exclusive time per scope name, so the cost that
#     belongs to the crumble (Niagara, Blueprint ticks of BP_BreakawayFloor, physics, material updates, net)
#     can be told apart from the fixed cost of two PIE viewports and the editor,
#   - the same breakdown with the client window's world only ("client-attributable").
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/cc_perf2.py
# LABEL names the run; results go to Saved/Followup/CookieCrumble/perf_<LABEL>.json
LABEL = 'step5_6_dorm_overlap'
IDLE = 3.0
STRESS = 5.0
TREES = 10
LAG = 50
import json, time

EW = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
u.SystemLibrary.execute_console_command(EW, 'set EditorPerformanceSettings bThrottleCPUWhenNotForeground False')
OUTDIR = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'Followup/CookieCrumble/'
os.makedirs(OUTDIR, exist_ok=True)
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


def flatten(nodes, acc, path=''):
    for n in nodes:
        nm = n['Name']
        acc[nm] = acc.get(nm, 0.0) + n.get('ExclusiveMs', 0.0)
        if n.get('Children'):
            flatten(n['Children'], acc, path + '/' + nm)


def incl(nodes, acc, keys):
    for n in nodes:
        for k in keys:
            if k.lower() in n['Name'].lower():
                acc[k] = acc.get(k, 0.0) + n.get('InclusiveMs', 0.0)
        if n.get('Children'):
            incl(n['Children'], acc, keys)


KEYS = ['Niagara', 'BreakawayFloor', 'Physics', 'Chaos', 'NetBroadcastTick', 'NetTickTime', 'TickActors', 'World Tick',
        'STAT_TickTime', 'Slate', 'TotalSceneRenderingTime', 'InitViews', 'Shadow', 'BlueprintTime', 'Particle',
        'UpdatePrimitiveTransform', 'MaterialParameter', 'Overlap', 'SpawnActor', 'DestroyActor', 'Audio']


CATS = {'world_tick': ['STAT_WorldTickTime'], 'slate_editor': ['STAT_SlateTickTime', 'STAT_FindPathToWidget'],
        'floor_bp': ['BreakawayFloor'], 'material_writes': ['SetScalarParameterValueOnMaterials', 'SetCustomPrimitiveData'],
        'niagara': ['Niagara'], 'end_physics': ['STAT_TG_EndPhysics'], 'tick_prephysics': ['STAT_TG_PrePhysics'], 'net': ['STAT_NetBroadcastTickTime', 'STAT_NetWorldTickTime'],
        'scene_render': ['SceneRenderBuilder_Render'], 'prim_update_rt': ['STAT_UpdateScenePrimitiveRenderThreadTime'],
        'shadows': ['Shadow'], 'spawn_destroy': ['SpawnActor', 'DestroyActor', 'SpawnSystem']}


def topmost(nodes, keys):
    s = 0.0
    for n in nodes:
        if any(k.lower() in n['Name'].lower() for k in keys):
            s += n.get('InclusiveMs', 0.0)
        elif n.get('Children'):
            s += topmost(n['Children'], keys)
    return s


async def trees(n, gap=0.15, tag=''):
    ex, cats = {}, {}
    gt_roots, raw = [], []
    for i in range(n):
        r = await call_tool('PerfToolset.StatsToolset.GetFrameTree', minInclusiveMs=0.02, maxDepth=40, pathFilter='')
        r = r['returnValue'] if isinstance(r, dict) and 'returnValue' in r else r
        main = [x for x in r if x['Name'] in ('GameThread', 'RenderThread')]
        raw.append(main)
        flatten(main, ex)
        for c, keys in CATS.items():
            cats.setdefault(c, []).append(round(topmost(main, keys), 3))
        gt_roots.append({x['Name']: round(x['InclusiveMs'], 2) for x in main})
        await asyncio.sleep(gap)
    json.dump(raw, open(OUTDIR + 'trees_%s_%s.json' % (LABEL, tag), 'w'))
    top = sorted(ex.items(), key=lambda kv: -kv[1])[:30]
    return dict(roots=gt_roots, top_exclusive=[(k, round(v / n, 3)) for k, v in top],
                cats={c: dict(mean=round(sum(v) / len(v), 3), max=round(max(v), 3)) for c, v in cats.items()})


async def gpu(tag):
    try:
        r = await call_tool('PerfToolset.GpuProfilerToolset.TriggerGPUProfile', minInclusiveMs=0.1)
        r = r['returnValue'] if isinstance(r, dict) and 'returnValue' in r else r
        json.dump(r, open(OUTDIR + 'gpu_%s_%s.json' % (LABEL, tag), 'w'))
        def walk(ns, d=0, acc=None):
            acc = [] if acc is None else acc
            for x in ns:
                if d <= 3:
                    acc.append(('  ' * d + x['Name'][:60], round(x['InclusiveMs'], 2)))
                walk(x.get('Children', []), d + 1, acc)
            return acc
        return walk(r)[:40]
    except Exception as e:
        return 'GPUERR ' + str(e)[:200]


async def sample(secs, w=None, every=0.25):
    fr, gt, rt, gpu, sysn = [], [], [], [], []
    t = 0.0
    nxt = 0.0
    while t < secs:
        r = await call_tool('PerfToolset.StatsToolset.GetFrameTimings')
        fr.append(r['frameMs'])
        gt.append(r['gameThreadMs'])
        rt.append(r['renderThreadMs'])
        gpu.append(r['gpuMs'])
        if w is not None and t >= nxt:
            sysn.append(crumb_systems(w))
            nxt += every
        await asyncio.sleep(0.0)
        t += r['frameMs'] / 1000.0
    def st(a):
        a = sorted(a)
        return dict(n=len(a), mean=round(sum(a) / len(a), 2), p95=round(a[int(len(a) * 0.95) - 1], 2), max=round(a[-1], 2))
    return dict(frame=st(fr), game=st(gt), render=st(rt), gpu=st(gpu), over33=sum(1 for x in fr if x > 33.0),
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
    set_lag(LAG, False)
    cw = worlds()[1]
    out['floors'] = [len(floors(w)) for w in worlds()]
    out['idle'] = await sample(IDLE, cw)
    out['idle_tree'] = await trees(TREES, 0.15, 'idle')
    out['idle_gpu'] = await gpu('idle')
    hf = floors(srv())
    zs = sorted({round(f.get_actor_location().z) for f in hf})
    top = [f for f in hf if round(f.get_actor_location().z) == zs[-1]]
    pawns = [mypawn(w).get_actor_location() for w in worlds()]
    top.sort(key=lambda f: -min((f.get_actor_location() - p).length() for p in pawns))
    gm().call_method('SuddenDeath')
    for f in top[:20]:
        f.call_method('StartCrumbling')
    out['layers'] = zs
    t0 = time.time()
    out['stress'] = await sample(STRESS * 0.6, cw, 0.25)
    out['stress_tree'] = await trees(TREES, 0.1, 'stress')
    out['stress_gpu'] = await gpu('stress')
    out['stress_tail'] = await sample(max(0.5, STRESS - (time.time() - t0)), cw, 0.25)
    out['client_falling_after'] = sum(1 for f in floors(cw) if gp(f, 'Falling'))
    out['client_floors_after'] = len(floors(cw))
    out['host_floors_after'] = len(floors(srv()))
    out['phase_after'] = gsv('Phase')
    out['shot'] = await shot(cw, 'cc_perf2_%s' % LABEL, 1280)
finally:
    u.SystemLibrary.execute_console_command(EW, 'set EditorPerformanceSettings bThrottleCPUWhenNotForeground True')
    stop_pie(2)
json.dump(out, open(OUTDIR + 'perf_%s.json' % LABEL, 'w'), indent=1)
{'label': LABEL, 'idle': out.get('idle'), 'stress': out.get('stress'), 'idle_cats': out.get('idle_tree', {}).get('cats'), 'stress_cats': out.get('stress_tree', {}).get('cats'), 'after': [out.get(k) for k in ('client_falling_after', 'client_floors_after', 'host_floors_after', 'phase_after')]}
