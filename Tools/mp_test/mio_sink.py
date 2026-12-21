# Mole in One sink payoff (21 December 2026): burst, points pop, camera punch, ripe ring, hard-hat steal moment.
# Run with the editor on any map and PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/mio_sink.py
# Host plus one client at LAG ms one way. Checks every pop's text against the points the host paid, on both
# machines; counts sink bursts; measures the camera punch on the sinker and the other machine; times 12 bursts.
# Captures go to Saved/MpTest/ and are copied to Saved/Followup/mole_sink/.
LAG = 0
import json, shutil, math

MAP = '/Game/BallMania/Minigames/MoleInOne/MoleInOne'
if 'MoleInOne' not in u.EditorLevelLibrary.get_editor_world().get_name():
    L.load_level(MAP)
    await asyncio.sleep(2.0)
assert await start_pie(2)
out = {'lag': LAG}
FLOOR = 2027.0
POP = u.load_object(None, '/Game/BallMania/Minigames/MoleInOne/WBP_MO_SinkPop.WBP_MO_SinkPop_C')
FOLLOW = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'Followup/mole_sink/'
os.makedirs(FOLLOW, exist_ok=True)
caps = []


def balls(w):
    return chars(w, 'MO_Ball')


def moles(w):
    return sorted([a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == 'BP_MO_Mole_C'],
                  key=lambda m: gp(m, 'SlotId'))


def cli():
    return next(w for w in worlds() if w != srv())


def twin(w, b):
    n = pname(b)
    return next((x for x in balls(w) if pname(x) == n), None)


def points():
    return {pname(b)[-4:]: gp(gp(b, 'player_state'), 'Points') for b in balls(srv())}


def now():
    return u.GameplayStatics.get_time_seconds(srv())


def place(b, pos, yaw=None):
    for w in worlds():
        x = twin(w, b)
        if x is None:
            continue
        x.character_movement.stop_movement_immediately()
        x.set_actor_location(pos, False, True)
    if yaw is not None:
        for w in worlds():
            if pname(mypawn(w)) == pname(b):
                pc = u.GameplayStatics.get_player_controller(w, 0)
                pc.set_control_rotation(u.Rotator(0, gp(pc, 'startPitch'), yaw))


def pops(w):
    return [p for p in u.ObjectIterator(POP) if p.get_world() == w]


def pop_info(p):
    t = gp(p, 'PopText')
    pill = gp(p, 'PopPill')
    col = gp(pill, 'Colour') if pill and pill != 'ERR' else None
    return dict(text=str(t.get_text()) if t and t != 'ERR' else '?', col=[round(col.r, 2), round(col.g, 2), round(col.b, 2)] if col else None, size=round(gp(p, 'Size'), 2), life=round(gp(p, 'Life'), 2),
                travel=round(gp(p, 'Travel'), 2))


def bursts(w):
    n = 0
    for c in u.ObjectIterator(u.NiagaraComponent):
        if c.get_world() == w and c.get_asset() and c.get_asset().get_name() == 'NS_MO_SinkBurst' and c.is_active():
            n += 1
    return n


def errors_since(n0):
    t = open(LOG, encoding='utf-8', errors='ignore').read()[n0:]
    return t.count('Blueprint Runtime Error'), [l for l in t.splitlines() if 'Blueprint Runtime Error' in l][:3]


async def snap(name):
    for wi, w in enumerate(worlds()):
        side = 'host' if w == srv() else 'client'
        f = 'mole_sink_lag%d_%s_%s' % (LAG, name, side)
        try:
            p = await shot(w, f, 1600)
            shutil.copy(p, FOLLOW + f + '.png')
            caps.append(FOLLOW + f + '.png')
        except Exception as e:
            caps.append('SHOTERR %s %s' % (f, str(e)[:120]))


async def cams(secs):
    """Camera location and rotation spread on each machine over secs (max distance from the first sample)."""
    first, spread = {}, {}
    t = 0.0
    while t < secs:
        for w in worlds():
            side = 'host' if w == srv() else 'client'
            cm = u.GameplayStatics.get_player_controller(w, 0).player_camera_manager
            l, r = cm.get_camera_location(), cm.get_camera_rotation()
            if side not in first:
                first[side] = (l, r)
                spread[side] = [0.0, 0.0, 0]
            l0, r0 = first[side]
            spread[side][0] = max(spread[side][0], (l - l0).length())
            spread[side][1] = max(spread[side][1], abs(r.pitch - r0.pitch), abs(r.roll - r0.roll))
        await asyncio.sleep(0.016)
        t += 0.016
    return {k: (round(v[0], 1), round(v[1], 2)) for k, v in spread.items()}


async def open_cup(fresh_secs):
    """Wait for a cup that is up, unclaimed and opened less than fresh_secs ago."""
    for _ in range(600):
        for m in moles(srv()):
            if gp(m, 'Stage') == 2 and len(gp(m, 'Claimed')) == 0 and now() - gp(m, 'Opened') < fresh_secs:
                return m
        await asyncio.sleep(0.05)
    return None


async def sink(tag, who, value=None, fresh=2.0, long=False, shots=None):
    """who 'host' or 'client' sinks into a fresh cup; value set with SetCupValue first if given."""
    sw = srv() if who == 'host' else cli()
    b = twin(srv(), mypawn(sw))
    for _ in range(80):
        if b and not gp(b, 'SunkIn'):
            break
        await asyncio.sleep(0.1)
        b = twin(srv(), mypawn(sw))
    if b is None:
        return dict(tag=tag, fail='no sinker ball', mine=pname(mypawn(sw)), on_host=[pname(x) for x in balls(srv())])
    m = await open_cup(fresh)
    if m is None:
        return dict(tag=tag, fail='no fresh cup')
    if value is not None:
        gm().call_method('SetCupValue', (m, value))
        await asyncio.sleep(0.1)
    c = m.get_actor_location()
    if shots:
        # the other ball watches from 650 cm, between the cup and the middle of the lawn, facing the cup
        ow = cli() if who == 'host' else srv()
        ob = twin(srv(), mypawn(ow))
        d = V(-c.x, -c.y, 0)
        d = d * (1.0 / max(d.length(), 1.0))
        wp = V(c.x + 650 * d.x, c.y + 650 * d.y, FLOOR)
        yaw = math.degrees(math.atan2(c.y - wp.y, c.x - wp.x))
        for _ in range(10):
            place(ob, wp, yaw)
            await asyncio.sleep(0.07)
    seen = {w: set(pops(w)) for w in worlds()}
    p0 = points()
    nextpay = gp(m, 'NextPay')
    if long:
        b.set_editor_property('PuttFrom', V(c.x + 1500, c.y, FLOOR))
        b.set_editor_property('PuttAt', now())
    sunk = False
    for _ in range(30):
        place(b, V(c.x, c.y, FLOOR))
        await asyncio.sleep(0.05)
        if gp(b, 'SunkIn'):
            sunk = True
            break
    cam = await cams(0.4)
    burst = {('host' if w == srv() else 'client'): bursts(w) for w in worlds()}
    if shots:
        await snap(shots)
    await asyncio.sleep(0.05)
    shown = {('host' if w == srv() else 'client'): [pop_info(p) for p in pops(w) if p not in seen[w]] for w in worlds()}
    p1 = points()
    k = pname(b)[-4:]
    if k not in p1 or k not in p0:
        return dict(tag=tag, fail='sinker lost', k=k, p0=p0, p1=p1, sunk=sunk, pops=shown)
    paid = gp(b, 'LastPay')
    r = dict(tag=tag, sinker=who, set=value, nextpay=nextpay, sunk=sunk, paid=paid, delta=p1[k] - p0[k],
             long=[gp(twin(w, b), 'bLongShot') for w in worlds()], place=gp(b, 'SinkPlace'),
             lastpop=[gp(twin(w, b), 'LastPopText') for w in worlds()], pops=shown, bursts=burst, cam=cam,
             golden=gp(m, 'bGolden'))
    bonus = 2 if r['long'][0] else 0
    want = ['+%d' % (paid - bonus)] + (['+%d LONG SHOT!' % bonus] if bonus else [])
    r['ok'] = sunk and paid == r['delta'] and all(sorted(x['text'] for x in v) == sorted(want) for v in shown.values())
    return r


def park():
    hb, cb = mypawn(srv()), twin(srv(), mypawn(cli()))
    place(hb, PH)
    place(cb, PC)


LOG = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
log0 = len(open(LOG, encoding='utf-8', errors='ignore').read())
try:
    for _ in range(200):
        await asyncio.sleep(0.1)
        if len(worlds()) == 2 and all(mypawn(w) for w in worlds()) and gm().get_class().get_name() == 'BP_MG_MoleInOne_GM_C':
            break
    set_lag(LAG)
    await asyncio.sleep(1.0)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.0)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    for _ in range(200):
        if gsv('Phase') == 1 and all(len(moles(w)) == 2 for w in worlds()):
            break
        await asyncio.sleep(0.05)
    for _ in range(100):
        if all(len(balls(w)) == 2 and all(pname(b) != 'AI' for b in balls(w)) for w in worlds()):
            break
        await asyncio.sleep(0.05)
    cups = [m.get_actor_location() for m in moles(srv())]
    spots = [V(x, y, FLOOR) for x in (-900, -450, 0, 450, 900, 1350) for y in (-700, -350, 0, 350, 700)]
    spots = sorted(spots, key=lambda q: -min(((q.x - c.x) ** 2 + (q.y - c.y) ** 2) ** 0.5 for c in cups))
    PH, PC = spots[0], next(q for q in spots[1:] if ((q.x - spots[0].x) ** 2 + (q.y - spots[0].y) ** 2) ** 0.5 > 300)
    park()
    # ripening seen on the cup ring: scale and colour of the ring on the client while a cup ripens
    m = await open_cup(1.0)
    ring = []
    if m:
        cm = next(x for x in moles(cli()) if gp(x, 'SlotId') == gp(m, 'SlotId'))
        rc = next(c for c in cm.get_components_by_class(u.StaticMeshComponent) if c.get_name() == 'RipeRing')
        for i in range(7):
            ring.append(dict(t=round(now() - gp(m, 'Opened'), 1), pay=gp(cm, 'NextPay'), visible=rc.is_visible(),
                             scale=round(rc.get_editor_property("relative_scale3d").x, 2)))
            if i == 4:
                await snap('ripe_ring')
            park()
            await asyncio.sleep(1.6)
    out['ring'] = ring
    cases = []
    cases.append(await sink('fresh3', 'host', None, 1.5, shots='sink3'))
    park()
    cases.append(await sink('mid5', 'client', 5, 4.0))
    park()
    cases.append(await sink('ripe8', 'host', 8, 30, shots='sink8'))
    park()
    cases.append(await sink('ripe8c', 'client', 8, 30, shots='sink8_by_client'))
    park()
    cases.append(await sink('long', 'host', None, 30, long=True, shots='long'))
    park()
    out['cases'] = cases
    # hard-hat steal: whoever lacks the hat putts into the holder from 320 cm
    await asyncio.sleep(2.5)
    hb, cb = mypawn(srv()), twin(srv(), mypawn(cli()))
    holder = hb if gp(hb, 'bHat') else cb
    thief = cb if holder == hb else hb
    tw = srv() if thief == hb else cli()
    for _ in range(50):
        if gp(u.GameplayStatics.get_player_controller(tw, 0), 'bCanBoost'):
            break
        await asyncio.sleep(0.1)
    place(holder, PH)
    place(thief, V(PH.x - 320, PH.y, FLOOR), 0)
    await asyncio.sleep(0.8)
    seen = {w: set(pops(w)) for w in worlds()}
    p2 = points()
    await key(tw, ['LeftShift'], 0.09)
    stolen = False
    for _ in range(30):
        await asyncio.sleep(0.05)
        if points() != p2:
            stolen = True
            break
    await asyncio.sleep(0.25 + LAG / 500.0)
    def hh(w):
        x = twin(w, holder)
        c = next((c for c in x.get_components_by_class(u.StaticMeshComponent) if c.get_name() == 'HardHat'), None)
        return dict(knock_age=round(u.GameplayStatics.get_time_seconds(w) - gp(x, 'HatKnockAt'), 2),
                    hardhat=r1(c.get_editor_property("relative_location")) if c else None, visible=c.is_visible() if c else None)
    hat = {('host' if w == srv() else 'client'): hh(w) for w in worlds()}
    await snap('steal')
    shown = {('host' if w == srv() else 'client'): [pop_info(p) for p in pops(w) if p not in seen[w]] for w in worlds()}
    p3 = points()
    th, hk = pname(thief)[-4:], pname(holder)[-4:]
    st = dict(thief=('host' if thief == hb else 'client'), stolen=stolen, hat=hat, before=p2, after=p3, pops=shown,
              thief_gain=p3[th] - p2[th], holder_loss=p2[hk] - p3[hk], hat_now={pname(b)[-4:]: gp(b, 'bHat') for b in balls(srv())},
              lastpop=dict(thief=[gp(twin(w, thief), 'LastPopText') for w in worlds()], holder=[gp(twin(w, holder), 'LastPopText') for w in worlds()]))
    n = st['thief_gain']
    st['ok'] = stolen and n == st['holder_loss'] and n > 0 and all(sorted(x['text'] for x in v) == sorted(['+%d STEAL!' % n, '-%d' % n]) for v in shown.values())
    out['steal'] = st
    # 12 bursts at 8 points within about a second, called on the host (multicast to both)
    park()
    await asyncio.sleep(1.5)

    async def frames(secs, fire=None):
        ds, t, i, seq = [], 0.0, 0, []
        while t < secs:
            if fire and i < 12 and t >= i * 0.08:
                b = balls(srv())[i % 2]
                b.call_method('SinkFX', (8, 0, 1 + i % 4, V(PH.x + 200 * (i % 4), PH.y + 300 * (i // 4), FLOOR)))
                i += 1
            ds.append(u.GameplayStatics.get_world_delta_seconds(srv()))
            seq.append((round(t, 2), round(1000 * ds[-1], 1), i))
            await asyncio.sleep(0.0)
            t += ds[-1]
        slow = sorted(seq, key=lambda x: -x[1])[:4]
        ds.sort()
        return dict(frames=len(ds), mean_ms=round(1000 * sum(ds) / len(ds), 2), p95_ms=round(1000 * ds[int(len(ds) * 0.95)], 2), max_ms=round(1000 * ds[-1], 2), slowest=slow)
    idle = await frames(1.5)
    seen = {w: set(pops(w)) for w in worlds()}
    busy = await frames(1.5, fire=True)
    npops = [len([p for p in pops(w) if p not in seen[w]]) for w in worlds()]
    await asyncio.sleep(2.5)
    busy2 = await frames(1.5, fire=True)
    out['perf'] = dict(idle=idle, burst12=busy, burst12_again=busy2, pops=npops)
    await snap('burst12')
    out['errors'] = errors_since(log0)
    out['caps'] = caps
finally:
    stop_pie()
json.dumps(out)
