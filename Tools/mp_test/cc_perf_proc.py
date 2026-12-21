# Cookie Crumble: the client's own frame time in a separate process (follow-up perf pass, 21 December 2026).
# In one-process PIE every frame also pays for the editor's Slate UI and three scene renders (editor viewport,
# host, client), so that frame time says little about a player's machine. Here the client runs as its own
# "-game" process (PIE "run under one process" off) with the CSV profiler capturing its frames from launch;
# the host stays in the editor and forces the same worst case as cc_perf2.py (SuddenDeath plus 20 tiles of the top
# layer at once, 50 ms lag). The CSV is then read with PerfToolset.CsvProfilerToolset.
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/cc_perf_proc.py
LABEL = 'proc'
FRAMES = 6000
import json, time, glob

OUTDIR = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'Followup/CookieCrumble/'
# a -game process started by the editor writes its CSV under the user's engine Saved folder
CSVDIR = os.path.expandvars('%LOCALAPPDATA%').replace('\\', '/') + '/UnrealEngine/5.9/Saved/Profiling/CSV/'
os.makedirs(OUTDIR, exist_ok=True)
# Starting a client in its own process makes the editor save EVERY dirty package first (with no prompt when run
# by script) so the new process loads current content. On 21 December 2026 this silently saved another agent's
# unfinished BP_MD_Ember. Refuse to run while anything is dirty.
_dirty = [p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()] + \
         [p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
assert not _dirty, 'Dirty packages would be auto-saved by an out-of-process client: %s' % _dirty
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('run_under_one_process', 'additional_launch_parameters', 'play_number_of_clients')}
before = set(glob.glob(CSVDIR + '*.csv*'))
out = {'label': LABEL}
marks = {}
T0 = time.time()


def mark(n):
    marks[n] = round(time.time() - T0, 2)


def floors(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BreakawayFloor' in a.get_class().get_name()]


try:
    st.set_editor_property('run_under_one_process', False)
    st.set_editor_property('additional_launch_parameters', '-nosteam -csvCaptureFrames=%d -ExecCmds="t.MaxFPS 144"' % FRAMES)
    st.set_editor_property('play_number_of_clients', 2)
    st.set_editor_property('play_net_mode', u.PlayNetMode.PIE_LISTEN_SERVER)
    L.editor_request_begin_play()
    mark('begin_play')
    for _ in range(240):
        await asyncio.sleep(0.5)
        ws = worlds()
        if ws and gs(ws[0]) and len(gs(ws[0]).get_editor_property('player_array')) >= 2:
            break
    mark('client_joined')
    assert len(gs(worlds()[0]).get_editor_property('player_array')) >= 2, 'client process never joined'
    await asyncio.sleep(1.0)
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Maps/CookieCumble/CookieCrumble')
    mark('travel')
    for i in range(400):
        await asyncio.sleep(0.1)
        if 'CookieCrumble' in srv().get_name() and gs() and len(gs().get_editor_property('player_array')) >= 2 and len(chars(srv(), 'Character')) >= 2:
            break
    await asyncio.sleep(3.0)
    mark('arrived')
    gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    for _ in range(200):
        if gsv('Phase') == 1:
            break
        await asyncio.sleep(0.05)
    u.SystemLibrary.execute_console_command(srv(), 'NetEmulation.PktLag 50')
    await asyncio.sleep(1.0)
    mark('idle_start')
    await asyncio.sleep(3.0)
    hf = floors(srv())
    zs = sorted({round(f.get_actor_location().z) for f in hf})
    top = [f for f in hf if round(f.get_actor_location().z) == zs[-1]]
    pawns = [p.get_actor_location() for p in chars(srv(), 'Character')]
    top.sort(key=lambda f: -min((f.get_actor_location() - p).length() for p in pawns))
    mark('stress_start')
    gm().call_method('SuddenDeath')
    for f in top[:20]:
        f.call_method('StartCrumbling')
    await asyncio.sleep(5.0)
    mark('stress_end')
    out['floors_left'] = len(floors(srv()))
    # let the capture finish its frame budget so the file is written (t.MaxFPS 144 caps it at about 42 s)
    CLOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania_PIEGame1.log'
    for _ in range(240):
        try:
            if 'Capture Ended' in open(CLOG, encoding='utf-8', errors='ignore').read()[-20000:]:
                break
        except Exception:
            pass
        await asyncio.sleep(0.5)
    mark('csv_seen')
    await asyncio.sleep(2.0)
finally:
    for w in worlds():
        u.SystemLibrary.execute_console_command(w, 'NetEmulation.PktLag 0')
    L.editor_request_end_play()
    await asyncio.sleep(2.0)
    for k, v in keep.items():
        st.set_editor_property(k, v)
out['marks'] = marks
new = sorted(set(glob.glob(CSVDIR + '*.csv*')) - before, key=os.path.getmtime)
out['csv'] = new
json.dump(out, open(OUTDIR + 'proc_%s.json' % LABEL, 'w'), indent=1)
out
