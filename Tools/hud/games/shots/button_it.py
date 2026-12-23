# Hook for hud_shots.py ButtonIt: every line and gauge once, seen on the first client
def yarns(w): return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BI_Yarn' in a.get_class().get_name()]
def now(): return gs(S).get_server_world_time_seconds()
async def hook():
    r = {}
    me = pcs()[1]; ball = me.get_controlled_pawn(); host = pcs()[0].get_controlled_pawn()
    y = yarns(S)[0]
    # host owns the yarn, the client takes it: YOUR YARN here, GLOW STOLEN! there
    d = y.get_actor_location() - host.get_actor_location(); d.z = 0.0
    y.call_method('QueueContact', (host, now(), 700.0, d.normal())); await asyncio.sleep(.3)      # stamps the time the next two calls use
    for b, push in ((host, 300.0), (ball, 640.0)):
        y.call_method('OnPuckHit', (b, push, 900.0))
    await asyncio.sleep(.45)
    await snap('3_your_yarn'); r['yarn'] = state(); await snap('3_host_stolen', S); r['stolen_host'] = state(S)
    gm().call_method('AwardButton', (me.get_editor_property('player_state'), False)); await asyncio.sleep(.5)
    await snap('4_button'); r['button'] = state()
    ball.call_method('Flatten', (1.6, 0.5)); me.call_method('NotifyBall', ('FLATTENED BY ' + str(gs(S).call_method('BallName', (0,))), u.LinearColor(.95, .19, .45, 1), 0))
    await until(lambda: 'BACK' in state()['StatusText'], 2); await asyncio.sleep(.4)
    await snap('5_flat'); r['flat'] = state()
    await asyncio.sleep(2.0)
    # behind a yarn: the frame's YOU
    cam = u.GameplayStatics.get_player_camera_manager(C, 0).get_camera_rotation().yaw
    p = y.get_actor_location()
    a = math.radians(cam)
    ball.set_actor_location(V(p.x + 230 * math.cos(a), p.y + 230 * math.sin(a), ball.get_actor_location().z), False, True)
    r['obscured'] = await until(lambda: gp(mypawn(C), 'Obscured') is True, 2); await asyncio.sleep(.15)
    await snap('6_hidden'); r['hidden'] = state()
    # the last seconds before the golden yarn, then the drop
    g = gs(S); u.SystemLibrary.execute_console_command(S, 'slomo 6')
    await until(lambda: now() > gp(g, 'GoldenAt') - 3.6, 25); u.SystemLibrary.execute_console_command(S, 'slomo 1')
    await asyncio.sleep(1.2); await snap('7_golden_soon'); r['soon'] = state()
    await until(lambda: gp(g, 'GoldLive') is True, 6); await asyncio.sleep(.6)
    await snap('8_golden'); r['golden'] = state()
    await asyncio.sleep(1.2); gm().call_method('AwardButton', (me.get_editor_property('player_state'), True)); await asyncio.sleep(.5)
    await snap('8_gold_button'); r['gold_button'] = state()
    return r
