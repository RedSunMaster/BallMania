"""How many frames a changed face stays mixed with the old one, in the game window (docs/customise.md, "Crisp face changes").

    python Tools/mp_test/face_change.py before        # with the old M_BallFace
    python Tools/mp_test/face_change.py after         # with the new one; prints both side by side
    python Tools/mp_test/face_change.py after r.TSR.Resurrection=0     # tries a console value too, put back afterwards

From a terminal, not with run.py. Have the Lobby open and nothing playing. A host and one client, about two minutes, up to ten with the editor in the background.
The ball stands until it looks back into its own camera, then the world is slowed 10,000 times (not paused: a paused view keeps its old
history) so that head, blinking and water stand still while every frame is still drawn. The mood is switched and 46 frames in a row are saved
as the window drew them, 6 before the switch and 40 after. Scene captures would not do: they don't use the window's anti-aliasing.
  game      as shipped: the project's anti-aliasing at the resolution the engine picks for this window
  near      the same, zoomed in about twice
  full      the same, drawn at 100% resolution
  aa_off    no anti-aliasing: the check of the test itself. It must say 0 mixed frames
  stage     the customise menu's ball
Slow frames would hide the fault: below 60 a second TSR weakens the flicker heuristic that keeps old pictures, and saving a picture per frame (or
an editor in the background) is slow. The test turns that adjustment off, so TSR treats every frame as it does in a game at 60 or more.
`mixed` is also given in two parts. new_ink: pixels the new face draws on. uncovered: pixels where the old face was and the ball shows again
(4 to 45% of a change). There the ball's own material is drawn, so Has Pixel Animation on the face cannot help them.
Only the square round the face is judged: grass, water and leaves elsewhere in the picture also shimmer. Its frames are kept in <label>_*.npz.
Results: Saved/MpTest/face_change/<label>.json, a strip per change (<label>_*.png: old face, then every frame from the switch), pictures of both
windows with the new face on, the lobby's portraits and the menu. It changes no asset, and puts the settings file and console values back.
"""
import json, os, shutil, sys
ROOT = 'G:/Documents/Projects/BallMania/'
OUT = ROOT + 'Saved/MpTest/face_change/'
SAV = ROOT + 'Saved/SaveGames/Settings.sav'
PRE, TOTAL, TAIL = 6, 46, 12

SCENE = r'''
import json, time
OUT, LABEL, PRE, TOTAL = %(out)r, %(label)r, %(pre)d, %(total)d
S_, G_ = u.SystemLibrary, u.GameplayStatics
rec, bad = dict(seq=[]), []
EXTRA = %(extra)r
CV = ('r.AntiAliasingMethod', 'r.ScreenPercentage', 'r.TSR.ShadingRejection.Flickering.AdjustToFrameRate') + tuple(EXTRA)
was = {k: S_.get_console_variable_float_value(k) for k in CV}
pc = lambda w: G_.get_player_controller(w, 0)
def con(w, s): S_.execute_console_command(w, s, pc(w))
async def drawn(n):
    end = S_.get_frame_count() + n
    while S_.get_frame_count() < end: await asyncio.sleep(0)
async def freeze(w, wear):
    for _ in range(40):
        if gp(wear, 'CellShown') == 0: break
        await asyncio.sleep(.1)
    G_.set_global_time_dilation(w, .0001)
def looks_away(w, wear):
    f = gp(wear, 'Face'); c = pc(w).player_camera_manager.get_camera_location() - f.get_world_location()
    d = c.normal().dot(f.get_forward_vector()); return round(u.MathLibrary.deg_acos(d))
def spot(w, wear):                                             # where the face is in the window: centre and radius in pixels. Water, leaves and grass outside it also move a little
    o, _, r = S_.get_component_bounds(gp(wear, 'Face')); c = pc(w).player_camera_manager
    a, b = (pc(w).project_world_location_to_screen(p, False) for p in (o, o + c.get_actor_right_vector()*r))
    return [round(a.x), round(a.y), round(((b.x - a.x)**2 + (b.y - a.y)**2)**.5)]
async def sequence(w, tag, wear, mood):
    st = dict(n=0, frames=[], err='')
    def tick(dt):
        if st['n'] >= TOTAL or st['err']: return
        try:
            if st['n'] == PRE: wear.call_method('SetMood', (mood, 1e6) if mood else (5, 0.0))      # a mood that is over already: neutral again
            con(w, 'shot filename=%%s%%s_%%s_%%02d.png -nosuffix' %% (OUT, LABEL, tag, st['n']))
            st['frames'].append(S_.get_frame_count()); st['n'] += 1
        except Exception as e: st['err'] = repr(e)[:300]
    h = u.register_slate_post_tick_callback(tick); t = time.monotonic()
    try:
        while st['n'] < TOTAL and not st['err'] and time.monotonic() - t < 60: await asyncio.sleep(.05)
    finally: u.unregister_slate_post_tick_callback(h)
    await drawn(8)
    f = st['frames']; gaps = [b - a for a, b in zip(f, f[1:])]
    if st['err'] or st['n'] < TOTAL or set(gaps) != {1}: bad.append((tag, 'frames missed', st['err'], st['n'], gaps))
    if gp(wear, 'CellShown') != mood: bad.append((tag, 'cell', gp(wear, 'CellShown'), 'wanted', mood))
    rec['seq'].append(dict(tag=tag, spot=spot(w, wear), seconds=round(time.monotonic() - t, 1)))
async def bare(w, tag, wear):                                  # the ball without its face: tells the judge which pixels a change uncovers
    f = gp(wear, 'Face'); f.set_hidden_in_game(True, False); await drawn(60)
    con(w, 'shot filename=%%s%%s_%%s_bare.png -nosuffix' %% (OUT, LABEL, tag)); await drawn(8)
    f.set_hidden_in_game(False, False); await drawn(4)
async def go():
    m = u.load_asset('/Game/BallMania/Art/Stylised/M_BallFace'); rec['has_pixel_animation'] = m.get_editor_property('has_pixel_animation')
    assert await start_pie(2, 40), 'play did not start'
    await asyncio.sleep(1.5)
    h = srv(); c = next(w for w in worlds() if w != h)
    pc(h).call_method('Server_SetLook', (1, 3, 1, 0, 5, 0, 0)); pc(c).call_method('Server_SetLook', (3, 1, 1, 0, 1, 0, 0))      # no hat; GOOFBALL and CHIPPER
    await asyncio.sleep(5.5)                                   # stand still: after 3 s a ball looks back into its own player's camera
    rec['cvars'] = {k: S_.get_console_variable_float_value(k) for k in CV + ('r.DefaultFeature.MotionBlur', 'r.MotionBlur.Amount', 'r.TSR.ShadingRejection.Flickering')}
    rec['volumes'] = [(v.get_name(), gp(v, 'enabled'), gp(v, 'unbound'), *(gp(v, 'settings').get_editor_property(k) for k in ('override_motion_blur_amount', 'motion_blur_amount'))) for v in G_.get_all_actors_of_class(h, u.PostProcessVolume)]
    await shot(h, 'face_change/%%s_lobby' %% LABEL, 1600)       # the ready cards: the studio's portraits
    wh, wc = gp(mypawn(h), 'Wear'), gp(mypawn(c), 'Wear')
    await freeze(h, wh); await drawn(3)
    rec['away'] = (looks_away(h, wh), looks_away(c, wc))
    if rec['away'][0] > 40: bad.append(('the host face looks away', rec['away']))
    con(h, CV[2] + ' 0')
    for k, v in EXTRA.items(): con(h, k + ' ' + v)
    rec['extra'] = {k: S_.get_console_variable_float_value(k) for k in EXTRA}
    for i in range(12): con(h, 'shot filename=%%s%%s_warm.png -nosuffix' %% (OUT, LABEL)); await drawn(2)      # the very first pictures of a run came out different all over
    for tag, aa, sp, fov, moods in (('game', None, 0, 0, (3, 0, 1, 0)), ('near', None, 0, 45, (3, 0)), ('full', None, 100, 0, (3, 0)), ('aa_off', 0, 0, 0, (3, 0))):
        con(h, 'r.AntiAliasingMethod %%d' %% (was['r.AntiAliasingMethod'] if aa is None else aa)); con(h, 'r.ScreenPercentage %%d' %% sp); con(h, 'fov %%d' %% fov)
        await drawn(90)
        for i, mood in enumerate(moods): await sequence(h, '%%s%%d_to%%d' %% (tag, i, mood), wh, mood)
        await bare(h, tag, wh)
    con(h, 'fov 0')
    for k in CV[:2]: con(h, '%%s %%g' %% (k, was[k]))
    for w, wear in ((h, wh), (c, wc)): wear.call_method('SetMood', (3, 1e6))
    await drawn(40)
    for w, n in ((h, 'host'), (c, 'client')): await shot(w, 'face_change/%%s_%%s' %% (LABEL, n), 1600)
    for wear in (wh, wc): wear.call_method('SetMood', (5, 0.0))
    G_.set_global_time_dilation(h, 1.0); await asyncio.sleep(.5)
    pc(h).call_method('OpenCustomise'); await asyncio.sleep(4.0)
    stage = gp(gp(pc(h), 'Stage'), 'Wear')
    await freeze(h, stage); await drawn(60)
    await shot(h, 'face_change/%%s_menu' %% LABEL, 1600)
    for i, mood in enumerate((3, 0)): await sequence(h, 'stage%%d_to%%d' %% (i, mood), stage, mood)
    await bare(h, 'stage', stage)
if worlds(): bad.append('somebody is playing: nothing done')
else:
    try: await go()
    except Exception as e: bad.append(repr(e)[:600])
    finally:
        W_ = worlds()                                           # the menu is left open on purpose: closing it saves the look
        if W_:
            for k in CV: con(W_[0], '%%s %%g' %% (k, was[k]))
            try: G_.set_global_time_dilation(srv(), 1.0)
            except Exception: pass
            stop_pie()
            for _ in range(60):
                if not worlds(): break
                await asyncio.sleep(.5)
'FACE ' + json.dumps(dict(bad=bad, **rec), default=str)
'''


def judge(frames, bare=None, start=None):
    """frames: TOTAL pictures (height, width, 3), the old face first. How long the new picture holds something of the old one.
    mixed    frames, from the first that shows the new face, in which over 2% of the changed pixels are still a quarter old face or more
    unsettled   the same, until the whole changed area is as close to the finished picture as that picture's own flicker (at least 2.5 of 255)
    old      how much of the old face each of the first frames holds, 1 to 0
    new_ink, uncovered   mixed again, over the pixels the new face draws on and over those where the ball shows again (needs bare, the ball with no face)
    start    the frame in which the change really came, from the control. Without it, the first frame that is no longer nearly all old face
    flicker  the finished picture's own unrest, 0 to 255: the fix must not raise it"""
    import numpy as np
    f = np.stack([x.astype(np.float32) for x in frames])
    a, b = f[:PRE - 1].mean(0), f[-TAIL:].mean(0)
    d = a - b; mask = np.abs(d).max(-1) > 24
    if mask.sum() < 40: return dict(error='no change in the picture: wrong window, or the face can\'t be seen', pixels=int(mask.sum()))
    d, q = d[mask], (d[mask]**2).sum(-1)
    share = np.stack([((x[mask] - b[mask])*d).sum(-1)/q for x in f])          # each changed pixel: 1 old, 0 new
    off = np.array([np.sqrt(((x[mask] - b[mask])**2).mean()) for x in f])
    old, some = share.mean(1), (share > .25).mean(1)
    first = start if start is not None else next((i for i in range(PRE - 1, len(f)) if old[i] < .9), None)
    if first is None: return dict(error='the change never came', pixels=int(mask.sum()))
    flicker = float(off[-TAIL:].mean()); near = max(2.5, 1.5*flicker)
    last = lambda bad: max([i + 1 for i in range(first, len(f)) if bad[i]], default=first) - first
    parts = {}
    if bare is not None:
        gone = np.abs(b - bare.astype(np.float32)).max(-1)[mask] <= 16
        for k, m in (('new_ink', ~gone), ('uncovered', gone)): parts[k] = last((share[:, m] > .25).mean(1) > .02) if m.sum() >= 20 else None
    y, x = np.where(mask)
    return dict(mixed=last(some > .02), **parts, unsettled=last(off > near), old=[round(float(v), 3) for v in old[first:first + 12]], some=[round(float(v), 3) for v in some[first:first + 12]],
                off=[round(float(v), 1) for v in off[first:first + 12]], flicker=round(flicker, 2), pixels=int(mask.sum()), first=first, box=[int(v) for v in (x.min(), y.min(), x.max() + 1, y.max() + 1)])


def strip(frames, r, path):
    """old face, then the first nine frames of the change, then the finished face; enlarged without smoothing"""
    from PIL import Image
    x0, y0, x1, y1 = r['box']; m = max(8, (x1 - x0)//5); h, w = frames[0].shape[:2]
    x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), min(w, x1 + m), min(h, y1 + m)
    k = max(1, 220//(x1 - x0)); pick = [r['first'] - 1] + list(range(r['first'], min(r['first'] + 9, len(frames)))) + [len(frames) - 1]
    im = Image.new('RGB', (len(pick)*((x1 - x0)*k + 6), (y1 - y0)*k), 'white')
    for i, n in enumerate(pick): im.paste(Image.fromarray(frames[n][y0:y1, x0:x1]).resize(((x1 - x0)*k, (y1 - y0)*k), Image.NEAREST), (i*((x1 - x0)*k + 6), 0))
    im.save(path)


def main(label, *extra):
    import numpy as np
    from PIL import Image
    assert label in ('before', 'after'), 'say before or after'
    sys.path.insert(0, ROOT + 'Tools/board'); import mcp
    os.makedirs(OUT, exist_ok=True)
    for n in os.listdir(OUT):                                   # frames left by a run that stopped would be read as this one's
        if n.startswith(label + '_') and n.endswith('.png'): os.remove(OUT + n)
    keep = OUT + 'Settings_before.sav'
    if os.path.exists(SAV): shutil.copy2(SAV, keep)
    try:
        r = mcp.py(open(ROOT + 'Tools/mp_test/helpers.py', encoding='utf-8').read() + '\n' + SCENE % dict(out=OUT, label=label, pre=PRE, total=TOTAL, extra=dict(x.split('=') for x in extra)))
    finally:
        if os.path.exists(keep) and open(keep, 'rb').read() != open(SAV, 'rb').read(): shutil.copy2(keep, SAV); print('the settings file had changed: put back')
    r = r if isinstance(r, str) else json.dumps(r)
    if not r.startswith('FACE '): sys.exit('the editor said: ' + r[:3000])
    rec = json.loads(r[5:])
    rec['label'] = label
    if rec['has_pixel_animation'] != (label == 'after'): rec['bad'].append('Has Pixel Animation is %s on a run called %s' % (rec['has_pixel_animation'], label))
    start = None                                                # the control goes first: it shows in which frame a change really comes
    for s in sorted(rec['seq'], key=lambda s: not s['tag'].startswith('aa_off')):
        names = ['%s%s_%s_%02d.png' % (OUT, label, s['tag'], i) for i in range(TOTAL)]
        lost = [os.path.basename(n) for n in names if not os.path.exists(n)]
        if lost: s['error'] = 'pictures missing: %s' % lost[:5]; rec['bad'].append((s['tag'], s['error'])); continue
        frames = [np.asarray(Image.open(n).convert('RGB')) for n in names]
        s['window'] = frames[0].shape[1::-1]
        if len({f.shape for f in frames}) != 1: s['error'] = 'pictures of different sizes: two windows'
        else:
            b = '%s%s_%s_bare.png' % (OUT, label, s['tag'].rsplit('_to', 1)[0][:-1])
            b = np.asarray(Image.open(b).convert('RGB')) if os.path.exists(b) else None
            if b is None or b.shape != frames[0].shape: b = None; rec['bad'].append((s['tag'], 'no picture of the ball without its face'))
            x, y, k = s['spot']; k = int(k*1.15) + 4; x0, y0 = max(0, x - k), max(0, y - k)
            frames = [f[y0:y + k, x0:x + k] for f in frames]; b = b if b is None else b[y0:y + k, x0:x + k]
            np.savez_compressed('%s%s_%s.npz' % (OUT, label, s['tag']), frames=np.stack(frames), bare=b if b is not None else 0)
            s.update(judge(frames, b, start))
            if start is None and s['tag'].startswith('aa_off'): start = s.get('first')
        if 'error' in s: rec['bad'].append((s['tag'], s['error'])); continue
        strip(frames, s, '%s%s_%s.png' % (OUT, label, s['tag']))
        for n in names: os.remove(n)
        if s['tag'].startswith('aa_off') and s['mixed']: rec['bad'].append((s['tag'], 'the control is not crisp, so the numbers can\'t be trusted', s['mixed']))
    json.dump(rec, open(OUT + label + '.json', 'w'), indent=1)
    both = {k: json.load(open(OUT + k + '.json')) for k in ('before', 'after') if os.path.exists(OUT + k + '.json')}
    print('%-14s %-8s %6s %8s %9s %10s %8s %8s  %s' % ('change', 'run', 'mixed', 'new_ink', 'uncovered', 'unsettled', 'flicker', 'pixels', 'old face left in frames 1, 2, 3 ...'))
    for tag in [s['tag'] for s in rec['seq']]:
        for k, v in both.items():
            for s in v['seq']:
                if s['tag'] == tag: print('%-14s %-8s' % (tag, k), s.get('error') or '%6d %8s %9s %10d %8.2f %8d  %s' % (s['mixed'], s.get('new_ink'), s.get('uncovered'), s['unsettled'], s['flicker'], s['pixels'], s['old'][:8]))
    print(json.dumps({k: rec.get(k) for k in ('bad', 'cvars', 'volumes', 'away', 'has_pixel_animation')}, indent=1))
    sys.exit(1 if rec['bad'] else 0)


if __name__ == '__main__':
    main(*(sys.argv[1:] or ['']))
