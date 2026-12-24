# Mole in One hand-playtest fixes (21 December 2026): two cups, ripening, hard hat steal, long shot, sink juice.
# Run with the editor on any map and PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/mio_fixes.py
# Host plus one client at LAG ms one way. Captures go to Saved/MpTest/mio_*.png.
LAG = 150
import json

MAP = '/Game/BallMania/Minigames/MoleInOne/MoleInOne'
if 'MoleInOne' not in u.EditorLevelLibrary.get_editor_world().get_name():
    L.load_level(MAP)
    await asyncio.sleep(2.0)
assert await start_pie(2)
out = {'lag': LAG}
FLOOR = 2027.0


def balls(w):
    return chars(w, 'MO_Ball')


def moles(w):
    return sorted([a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == 'BP_MO_Mole_C'],
                  key=lambda m: gp(m, 'SlotId'))


def cli():
    return next(w for w in worlds() if w != srv())


def own(w):
    return mypawn(w)


def twin(w, b):
    """The copy of ball b in world w."""
    n = pname(b)
    return next((x for x in balls(w) if pname(x) == n), None)


def points():
    return {pname(b)[-4:]: gp(gp(b, 'player_state'), 'Points') for b in balls(srv())}


def place(b, pos, yaw=None):
    for w in worlds():
        x = twin(w, b)
        if x is None:
            continue
        x.character_movement.stop_movement_immediately()
        x.set_actor_location(pos, False, True)
    if yaw is not None:
        for w in worlds():
            if pname(own(w)) == pname(b):
                pc = u.GameplayStatics.get_player_controller(w, 0)
                pc.set_control_rotation(u.Rotator(0, gp(pc, 'startPitch'), yaw))


def errors_since(n0):
    t = open(LOG, encoding='utf-8', errors='ignore').read()[n0:]
    return t.count('Blueprint Runtime Error'), [l for l in t.splitlines() if 'Blueprint Runtime Error' in l][:3]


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
        if gsv('Phase') == 1 and all(len(moles(w)) == 2 and all(gp(m, 'Stage') == 2 for m in moles(w)) for w in worlds()):
            break
        await asyncio.sleep(0.05)
    for _ in range(100):
        if all(len(balls(w)) == 2 and all(pname(b) != 'AI' for b in balls(w)) for w in worlds()):
            break
        await asyncio.sleep(0.05)
    out['moles'] = [len(moles(w)) for w in worlds()]
    out['stages'] = [[gp(m, 'Stage') for m in moles(w)] for w in worlds()]
    hb, cb = own(srv()), twin(srv(), own(cli()))
    # park both balls on the lawn well away from both cups (the pond respawns a ball as a new pawn)
    cups = [m.get_actor_location() for m in moles(srv())]
    spots = [V(x, y, FLOOR) for x in (-900, -450, 0, 450, 900, 1350) for y in (-700, -350, 0, 350, 700)]
    spots = sorted(spots, key=lambda q: -min(((q.x - c.x) ** 2 + (q.y - c.y) ** 2) ** 0.5 for c in cups))
    PH, PC = spots[0], next(q for q in spots[1:] if ((q.x - spots[0].x) ** 2 + (q.y - spots[0].y) ** 2) ** 0.5 > 300)
    out['park'] = [r1(PH), r1(PC), [r1(c) for c in cups]]
    place(hb, PH)
    place(cb, PC)
    t0 = u.GameplayStatics.get_time_seconds(srv())
    seen = {}
    for _ in range(130):
        if u.GameplayStatics.get_time_seconds(srv()) - t0 > 12.8:   # by the clock: an untouched cup moves at 15 s, and a slow computer used to miss it
            break
        for wi, w in enumerate(worlds()):
            for m in moles(w):
                k = (wi, gp(m, 'SlotId'))
                v = gp(m, 'NextPay')
                if not seen.get(k) or seen[k][-1][1] != v:
                    seen.setdefault(k, []).append((round(u.GameplayStatics.get_time_seconds(srv()) - t0, 2), v))
        place(hb, PH)
        place(cb, PC)
        await asyncio.sleep(0.1)
    out['ripen'] = {'%s slot %s' % ('host' if k[0] == 0 else 'client', k[1]): v for k, v in seen.items()}
    await shot(cli(), 'mio_ripe_client', 1600)
    # sink at the current value: host first, then client, into slot 0
    m = moles(srv())[0]
    value = gp(m, 'NextPay')
    rewards = list(gp(m, 'Rewards'))
    c = m.get_actor_location()
    p0 = points()
    for _ in range(20):
        place(hb, V(c.x, c.y, FLOOR))
        await asyncio.sleep(0.05)
        if gp(hb, 'SunkIn'):
            break
    await asyncio.sleep(0.35)
    await shot(cli(), 'mio_sink_client', 1600)
    for _ in range(30):
        place(cb, V(c.x, c.y, FLOOR))
        await asyncio.sleep(0.05)
        if gp(cb, 'SunkIn'):
            break
    await asyncio.sleep(0.4)
    p1 = points()
    out['sink'] = dict(value=value, rewards=rewards, before=p0, after=p1,
                       host_paid=gp(hb, 'LastPay'), client_paid=gp(cb, 'LastPay'),
                       host_place=gp(hb, 'SinkPlace'), client_place=gp(cb, 'SinkPlace'))
    await asyncio.sleep(2.5)    # both spat out
    out['hat_after_sinks'] = {('host' if wi == 0 else 'client'): {pname(b)[-4:]: gp(b, 'bHat') for b in balls(w)} for wi, w in enumerate(worlds())}
    out['hat_serial'] = [gp(gs(w), 'HatSerial') for w in worlds()] + [gp(u.GameplayStatics.get_player_controller(w, 0), 'ShownHat') for w in worlds()]
    await shot(cli(), 'mio_hat_client', 1600)
    # hat steal: the client putts into the host's ball from 320 cm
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
    p2 = points()
    await key(tw, ['LeftShift'], 0.09)
    await asyncio.sleep(0.15)
    tz = []
    for _ in range(12):
        tz.append(round(thief.get_velocity().z))
        await asyncio.sleep(0.05)
    await asyncio.sleep(0.6)
    p3 = points()
    out['steal'] = dict(holder=pname(holder)[-4:], thief=pname(thief)[-4:], before=p2, after=p3,
                        thief_serial=[gp(twin(w, thief), 'StealSerial') if twin(w, thief) else None for w in worlds()],
                        holder_serial=[gp(twin(w, holder), 'StealSerial') if twin(w, holder) else None for w in worlds()],
                        thief_vz=tz, hat_now={pname(b)[-4:]: gp(b, 'bHat') for b in balls(srv())})
    await shot(cli(), 'mio_steal_client', 1600)
    # second ram inside the 2 s guard: the other ball putts straight back
    hw = srv() if holder == hb else cli()
    new_holder = holder if gp(holder, 'bHat') else thief
    rammer = thief if new_holder == holder else holder
    rw = srv() if rammer == hb else cli()
    place(new_holder, PH)
    place(rammer, V(PH.x - 320, PH.y, FLOOR), 0)
    await asyncio.sleep(0.2)
    p4 = points()
    await key(rw, ['LeftShift'], 0.09)
    await asyncio.sleep(0.9)
    out['guard'] = dict(rammer=pname(rammer)[-4:], before=p4, after=points())
    # crawl bump (no putt) after the guard ends
    await asyncio.sleep(2.2)
    holder2 = hb if gp(hb, 'bHat') else cb
    other = cb if holder2 == hb else hb
    ow = srv() if other == hb else cli()
    place(holder2, PH)
    place(other, V(PH.x - 130, PH.y, FLOOR), 0)
    await asyncio.sleep(0.3)
    p5 = points()
    await key(ow, ['W'], 1.2)
    await asyncio.sleep(0.4)
    out['crawl'] = dict(crawler=pname(other)[-4:], before=p5, after=points(), dist=round((holder2.get_actor_location() - other.get_actor_location()).length()))
    # long shot: the host's last putt began 1500 cm from slot 1's cup
    m1 = moles(srv())[1]
    c1 = m1.get_actor_location()
    v1 = gp(m1, 'NextPay')
    p6 = points()
    hb.set_editor_property('PuttFrom', V(c1.x + 1500, c1.y, FLOOR))
    hb.set_editor_property('PuttAt', u.GameplayStatics.get_time_seconds(srv()))
    for _ in range(20):
        place(hb, V(c1.x, c1.y, FLOOR))
        await asyncio.sleep(0.05)
        if gp(hb, 'SunkIn'):
            break
    await asyncio.sleep(0.4)
    out['long'] = dict(value=v1, before=p6, after=points(), paid=gp(hb, 'LastPay'), long=[gp(twin(w, hb), 'bLongShot') if twin(w, hb) else None for w in worlds()])
    await shot(cli(), 'mio_long_client', 1600)
    out['same_pawns'] = [hb == own(srv()), cb == twin(srv(), own(cli()))]
    out['errors'] = errors_since(log0)
    out['fun'] = None
finally:
    stop_pie()
json.dumps(out)
