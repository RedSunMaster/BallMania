# Hook for hud_shots.py Sumo --players 2: at normal speed, when the ring warning starts and ends on the client
async def hook():
    r = {'log': []}; t0 = time.monotonic(); last = None
    while time.monotonic() - t0 < 50 and len(r['log']) < 5:
        s = state(); k = (s['AlertText'], gp(gs(C), 'DropStage'))
        if k != last:
            last = k; r['log'].append([round(time.monotonic() - t0, 1), k, round(gp(gs(S), 'DropAt') - gs(S).get_server_world_time_seconds(), 1), round(gp(gs(C), 'DropAt') - gs(C).get_server_world_time_seconds(), 1)])
            if 'RING' in k[0]: await asyncio.sleep(.3); await snap('5_ring_warning')
            if k[1] == 2: await asyncio.sleep(.3); await snap('6_ring_dropped')
        await asyncio.sleep(.05)
    return r
