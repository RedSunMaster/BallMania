# hud_shots.py hook for High and Dry, Rock Paper Stampede, Mole in One, Shade Parade, Meltdown and Up and Away: makes every
# meter, alert, status and feed line happen, and captures each on a remote client. `log` is a timeline of what that client's
# frame showed, so a line too quick to capture is still on record.
#   python Tools/mp_test/hud_shots.py Meltdown --at 2 --results --hook Tools/hud/games/party_shots.py   (Up and Away: --players 3)
log = {'timeline': []}


def mine(w):                                                    # the host's copy of the ball on machine w
    i = gp(gp(mypawn(w), 'player_state'), 'BallIndex')
    return next(p.get_owner().get_controlled_pawn() for p in gs(S).get_editor_property('player_array') if gp(p, 'BallIndex') == i)


def put(b, pos, both=True):                                     # on the server and on the owner's own machine
    i = gp(gp(b, 'player_state'), 'BallIndex') if gp(b, 'player_state') else None
    for x in [b] + [mypawn(w) for w in worlds() if both and i is not None and gp(gp(mypawn(w), 'player_state'), 'BallIndex') == i]:
        x.character_movement.stop_movement_immediately()
        x.set_actor_location(pos, False, True)


def now():
    return u.GameplayStatics.get_time_seconds(S)


def skip_to(left):                                              # the real clock, stepped on quickly
    for _ in range(max(0, gsv('TimeLeft') - left)):
        gp(gm(), 'Timer').call_method('ClockStep')


def shows(w=None):
    s = state(w) or {}
    m = gp(frame(w), 'MeterPill')
    tag = ''
    try:
        tag = [str(gp(gp(frame(w), 'Meter'), k).get_text()) for k in ('TagText', 'Tag') if hasattr(gp(gp(frame(w), 'Meter'), k), 'get_text')]
    except Exception:
        pass
    return (s.get('AlertText') if 'AlertText' in s else '', s.get('StatusText') if s.get('ZoneStatus') else '', bool(s.get('MeterPill')), bool(s.get('BoostGroup')),
            tuple(s.get('feed', [])), s.get('RoleTitle') if s.get('ZoneRole') else '', tag)


async def watch():
    t0, last = time.monotonic(), None
    while worlds():
        try:
            s = shows()
            if s != last:
                last = s
                log['timeline'].append((round(time.monotonic() - t0, 1),) + s)
        except Exception as e:
            pass
        await asyncio.sleep(0.1)


async def when(name, fn, secs, settle=0.3, w=None):
    ok = await until(fn, secs)
    await asyncio.sleep(settle)
    await snap(name, w)
    log[name] = ok
    return ok


def alert(text, w=None):
    f = frame(w)
    return text in str(gp(f, 'AlertText').get_text()) and (state(w) or {}).get('AlertText')


def fed(text, w=None):
    return any(text in x for x in gp(frame(w), 'FText'))


def status(text, w=None):
    return text in str(gp(frame(w), 'StatusText').get_text())


async def hook():
    task = asyncio.ensure_future(watch())
    try:
        await globals()['run_' + GAME]()
    finally:
        task.cancel()
    return log


async def run_HighAndDry():
    me, g = mine(C), gs(S)
    star = [a for a in u.GameplayStatics.get_all_actors_with_tag(S, 'Star') if gp(a, 'Live')][0]
    put(me, star.get_actor_location(), False)
    await when('star', lambda: gp(mypawn(C), 'HasStar'), 3)
    put(me, V(0, 900, 2060), False)
    await when('warn_held', lambda: alert('GET UP HIGH'), 16)
    site = [a for a in u.GameplayStatics.get_all_actors_with_tag(S, 'Site') if gp(a, 'Chosen')][0]
    put(me, site.get_actor_location() + V(0, 0, 180), False)
    await when('feed_swept', lambda: fed('SWEPT'), 8)
    await when('starfish_banked', lambda: alert('STARFISH'), 6)
    put(me, V(0, 900, 2060), False)
    await when('me_swept', lambda: alert('SWEPT'), 22)
    await when('tower_held', lambda: alert('TO THE TOWER'), 32)


async def run_RockPaperStampede():
    g, me = gm(), mine(C)
    bots = [b for b in chars(S, 'RPS_Ball') if gp(b, 'bBot')]

    async def catch(hunter, prey_at):
        for _ in range(12):
            hunter.character_movement.stop_movement_immediately()
            hunter.set_actor_location(prey_at.get_actor_location() + V(61, 0, 0), False, True)
            g.call_method('Seed', (hunter,))
            g.call_method('CatchTick')
            await asyncio.sleep(0.12)
            if gp(hunter, 'Kind') == gp(prey_at, 'Kind'):
                return True
    await until(lambda: gp(me, 'ShieldUntil') < now(), 6)
    k = gp(me, 'Kind')
    for b in bots:                                              # one prey, one hunter
        g.call_method('ChangeType', (b, (k + 2) % 3 if b == bots[0] else (k + 1) % 3, -0.3, ''))
    grab = asyncio.ensure_future(when('own_points', lambda: (state() or {}).get('ValueText'), 4, 0.1))
    log['i_catch'] = await catch(bots[0], me)
    await grab
    log['caught'] = await catch(bots[1], me)
    await when('caught_alert', lambda: alert('NOW'), 3, 0.15)
    skip_to(30)
    await when('rulers_bar', lambda: (state() or {}).get('MeterPill'), 12, 1.5)
    await when('rulers_held', lambda: alert('RULERS IN'), 12)
    await when('rulers_sliding', lambda: gp(gs(C), 'bSqueeze'), 6, 1.2)


async def run_MoleInOne():
    me, him, g = mine(C), mine(S), gm()

    def moles():
        return sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if a.get_class().get_name() == 'BP_MO_Mole_C'], key=lambda m: gp(m, 'SlotId'))

    async def sink(b, value):
        await until(lambda: any(gp(m, 'Stage') == 2 for m in moles()) and not gp(b, 'SunkIn'), 8)
        m = next(m for m in moles() if gp(m, 'Stage') == 2)
        g.call_method('SetCupValue', (m, value))
        c = m.get_actor_location()
        for _ in range(25):
            put(b, V(c.x, c.y, 2027))
            await asyncio.sleep(0.05)
            if gp(b, 'SunkIn'):
                return True
    log['sunk'] = await sink(me, 3)
    await when('got_hat', lambda: alert('GOT THE HAT'), 3, 0.2)
    await asyncio.sleep(1.6)
    for _ in range(4):                                          # the host sinks until the lead, and the hat, are theirs
        log['sunk2'] = await sink(him, 8)
        await asyncio.sleep(0.3)
        if alert('STOLEN') or pts(S)[0][1] > pts(S)[1][1] and pts(S)[0][1] > 3:
            break
    await when('hat_stolen', lambda: alert('STOLEN'), 3, 0.2)
    await when('hat_host', lambda: True, 1, 0, S)
    mypawn(C).get_controller().call_method('MolePop', ('TOO FAST!', u.LinearColor(1, .22, .02, 1)))
    await when('too_fast', lambda: alert('TOO FAST'), 3, 0.2)
    skip_to(31)
    await when('gold_bar', lambda: (state() or {}).get('MeterPill'), 12, 3)
    await when('gold_held', lambda: alert('GOLDEN'), 12)
    await when('gold_up', lambda: gp(gs(C), 'bGold'), 6, 1.0)


async def run_ShadeParade():
    me, him, g = mine(C), mine(S), gm()

    log['bullseye_after'] = (gp(gs(S), 'BullseyeAfter'), gp(gs(C), 'BullseyeAfter'))

    async def stay(until_fn, secs, who=me):                     # ride the middle shadow
        t, first = time.monotonic(), True
        while time.monotonic() - t < secs and not until_fn():
            c = gs(S).call_method('ShadeCentre', (3, now() - gp(gs(S), 'RoundStartTime')))
            if first:
                put(who, V(c.x, c.y, 2027))
                who.call_method('ResetTrail')
            own = next(mypawn(w) for w in worlds() if gp(gp(mypawn(w), 'player_state'), 'BallIndex') == gp(gp(who, 'player_state'), 'BallIndex'))
            own.set_actor_location(V(c.x, c.y, 2027), False, True)
            first = False
            await asyncio.sleep(0.012)
        return until_fn()
    log['crown_ok'] = await stay(lambda: alert('CROWN'), 12)
    await snap('crown')
    put(him, mypawn(C).get_actor_location() + V(250, 0, 0))
    him.call_method('SendNotice', (6, True))                    # what the host sends for a win
    await asyncio.sleep(0.25)
    await snap('rival_points')
    g.call_method('Toss', (me, V(1, 0, 0)))
    await when('dizzy', lambda: status('DIZZY'), 3, 0.25)
    await asyncio.sleep(3)
    g.call_method('Toss', (him, V(1, 0, 0)))
    await when('feed_dizzy', lambda: fed('DIZZY'), 3, 0.3)
    await when('host_dizzy', lambda: True, 1, 0, S)
    await when('bullseye_bar', lambda: (state() or {}).get('MeterPill'), 60, 3)
    await when('bullseye_held', lambda: alert('BULLSEYE'), 12)
    await when('bullseye_on', lambda: gp(gs(C), 'bBullseyeOnly'), 6, 0.6)


async def run_Meltdown():
    me, him = mine(C), mine(S)
    await when('hotter_bar', lambda: (state() or {}).get('MeterPill'), 5)
    put(him, V(1500, 0, 2100))
    put(me, V(60, 0, 1950))
    await when('sunk', lambda: status('SUNK'), 4, 0.35)
    await until(lambda: not status('SUNK'), 6)
    put(me, V(0, 1500, 2100))
    put(him, V(60, 0, 1950))
    await when('feed_sunk', lambda: fed('SUNK'), 5, 0.3)
    await when('host_sunk', lambda: True, 1, 0, S)
    mypawn(C).get_controller().call_method('Pop', ('SENT ONE DOWN!', u.LinearColor(1, .6, .02, 1)))
    await when('sent_down', lambda: alert('SENT ONE'), 3, 0.2)
    await when('reverse_bar', lambda: now() - gp(gs(S), 'Epoch') > 22, 30)
    await when('reverse_held', lambda: alert('REVERSING'), 14)
    await when('reversed', lambda: now() - gp(gs(S), 'Epoch') > 31.5, 8)
    skip_to(8)
    await when('last_bar', lambda: True, 1, 1)


async def run_UpAndAway():
    me, him, third = mine(C), mine(S), mine(OTHERS[0])
    clock = lambda: now() - gp(gs(S), 'Epoch')
    log['clock0'] = clock()
    carts = sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'UA_Basket' in a.get_class().get_name() and gp(a, 'Seats')], key=lambda a: gp(a, 'LiftAt'))
    log['carts'] = [(r1(gp(a, 'Home')), gp(a, 'Seats'), gp(a, 'LiftAt'), gp(a, 'CanBoard')) for a in carts]
    h = gp(carts[0], 'Home')
    gm().call_method('Throw', (him, h, 450.0, 600.0, 0))
    await when('retry_host', lambda: status('CLEAR THE', S), 3, 0.1, S)
    gm().call_method('Throw', (third, h, 450.0, 600.0, 0))
    await when('retry', lambda: status('CLEAR THE', OTHERS[0]), 3, 0.1, OTHERS[0])
    await until(lambda: clock() > gp(carts[0], 'LiftAt') - 6, 20)
    log['seat_tries'] = 0
    said = asyncio.ensure_future(until(lambda: alert('SEATED'), 25))
    while clock() < gp(carts[0], 'LiftAt') + 1 and not gp(me, 'bInFlight'):   # no captures here: a held-up frame costs the seat
        if not gp(me, 'SeatedIn') and not gp(me, 'NeedsClear'):
            put(me, V(h.x, h.y, h.z + 425))
            me.call_method('ResetTrail')
            log['seat_tries'] += 1
            await until(lambda: gp(me, 'SeatedIn') > 0, 1.6)
            if log['seat_tries'] > 1 and gp(me, 'SeatedIn'):       # three windows are too slow to keep the seat: lift now
                gm().call_method('Lift', (carts[0],))
                log['lift'] = 'forced'
            if log['seat_tries'] == 1:
                await when('seated_shot', lambda: alert('SEATED'), 1, 0.1)
        await asyncio.sleep(0.05)
    log['said_seated'] = said.done() and said.result()
    await when('away_card', lambda: gp(mypawn(C), 'bInFlight'), 8, 0.6)
    await when('away_seen_by_other', lambda: fed('AWAY', OTHERS[0]), 3, 0, OTHERS[0])
    await when('aiming', lambda: clock() > gp(carts[0], 'LiftAt') + 3.6, 6, 0)
    mypawn(C).get_controller().call_method('Server_DropSandbag', (gp(mypawn(C).get_controller(), 'AimPoint'),))
    await when('bag_gone', lambda: not gp(mypawn(C), 'bHasSandbag'), 3, 0.5)
    await when('last_balloon', lambda: alert('LAST BALLOON', OTHERS[0]), 12, 0.2, OTHERS[0])
    await when('leaving_last', lambda: alert('LAST SEAT', OTHERS[0]), 14, 0.2, OTHERS[0])
