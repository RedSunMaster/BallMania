# Hook for hud_shots.py RedRagRodeo: rag, bull, toss, posters and news, seen on the first client
def now(): return gs(S).get_server_world_time_seconds()
async def hook():
    r = {}; G = gm()
    me = pcs()[1]; ball = me.get_controlled_pawn(); host = pcs()[0].get_controlled_pawn()
    rag = gp(gs(S), 'Rags')[0]
    G.call_method('SetHolder', (rag, ball)); G.call_method('NotifyBall', (ball, 'GOT THE RAG!', True)); G.call_method('DevRules', (2, ball, now() + 1.2))
    await asyncio.sleep(.5); await snap('3_got_rag'); r['got'] = state(); await snap('3_host_poster', S)
    await asyncio.sleep(1.2); r['wanted'] = state(); await snap('4_wanted')
    pc = u.GameplayStatics.get_player_controller(C, 0); face = pc.get_control_rotation().yaw
    r['arrow'] = await until(lambda: 'BULL' in state()['AlertText'], 14); pc.set_control_rotation(u.Rotator(pitch=-18, yaw=face + 100)); await asyncio.sleep(.12)
    r['side'] = state()['AlertText']; await snap('5_bull_side'); pc.set_control_rotation(u.Rotator(pitch=-18, yaw=face)); await asyncio.sleep(.1)
    for word, name in (('BULL', '5_bull'), ('DODGE', '6_dodge')):
        r[word] = await until(lambda: word in state()['AlertText'], 14)
        G.call_method('NotifyBall', (ball, 'BULL LURED!', True)); await asyncio.sleep(.12); await snap(name); r[name] = state()
    bull = gp(gs(S), 'Bulls')[0]; G.call_method('Gore', (ball, bull))
    r['tossed'] = await until(lambda: 'BACK' in state()['StatusText'], 4); await asyncio.sleep(.5)
    await snap('7_tossed'); r['toss'] = state()
    G.call_method('SetHolder', (rag, host)); await asyncio.sleep(2.2)
    d = host.get_actor_location() - ball.get_actor_location(); yaw = math.degrees(math.atan2(d.y, d.x))
    pc.set_control_rotation(u.Rotator(pitch=-18, yaw=yaw)); await asyncio.sleep(.4); await snap('8_poster_seen')
    pc.set_control_rotation(u.Rotator(pitch=-18, yaw=yaw + 150)); G.call_method('NotifyBall', (ball, 'STOLE IT!', True)); await asyncio.sleep(.4)
    await snap('8_poster_pinned'); r['pinned'] = state()
    await asyncio.sleep(1.6); G.call_method('MergeRags'); await asyncio.sleep(.5); await snap('9_merge'); r['merge'] = state()
    return r
