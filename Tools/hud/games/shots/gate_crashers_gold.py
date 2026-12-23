# Hook for hud_shots.py GateCrashers: gate meter, tag, arrow, pass and crash words, gold and last gate, on the first client
async def skip(gate):
    u.SystemLibrary.execute_console_command(S, 'slomo 5')
    ok = await until(lambda: gp(gs(S), 'GateIndex') >= gate, 25)
    u.SystemLibrary.execute_console_command(S, 'slomo 1')
    return ok
def put(y):
    """Stand the client's ball in the gate's way, on both machines"""
    f = gp(gs(S), 'ActiveFrame'); mine = mypawn(C); hs = pcs()[1].get_controlled_pawn()
    for b in (hs, mine):
        b.character_movement.stop_movement_immediately(); b.set_actor_location(V(gp(f, 'PlaneX') + gp(f, 'Dir') * 420, y, b.get_actor_location().z), False, True)
async def word(kind, name, r):
    """A real pass (the ball stands at an opening) or crash (it stands at the timber), read from the client"""
    f = gp(gs(S), 'ActiveFrame'); codes = list(gp(f, 'Codes')); ys = [abs(c) - 1000 for c in codes]; n = gp(pcs()[1], 'CueSerial')
    await until(lambda: mypawn(C) and pcs()[1].get_controlled_pawn() and mypawn(C).get_actor_location().z > 1950, 3)
    low = [abs(c) - 1000 for c in codes if c > 0] or ys
    put(low[0] if kind == 'pass' else max(-430, min(430, (min(ys) + max(ys)) / 2.0 if len(ys) > 1 and max(ys) - min(ys) > 320 else min(ys) - 260 if min(ys) > 0 else max(ys) + 260)))
    if kind == 'pass':      # the other ball waits at the other opening
        o = gp(gs(S), 'player_array')[0].get_pawn(); o.set_actor_location(V(o.get_actor_location().x, [y for y in ys if y != low[0]][-1], o.get_actor_location().z), False, True)
    r[name] = [codes, await until(lambda: gp(pcs()[1], 'CueSerial') != n, 6)]; await asyncio.sleep(.4)
    r[name] += [gp(pcs()[1], 'CueWord'), state()['AlertText'], state(S)['AlertText']]; await snap(name)
async def hook():
    r = {}; G = gm(); me = pcs()[1]; hostpc = pcs()[0]
    r['seven'] = await skip(7); await asyncio.sleep(.8)
    await word('pass', '8_gold_gate', r)
    return r
