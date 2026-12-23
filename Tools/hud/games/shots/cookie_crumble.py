# Hook for hud_shots.py CookieCrumble --players 4 --at 1.2: another player out, sudden death, then the client out
async def hook():
    r = {}; out(2); r['other'] = await until(lambda: state()['PlaceText'] == '3 LEFT', 5); await asyncio.sleep(.3); await snap('3_other_out'); r['s'] = state()
    out(1); r['me'] = await until(lambda: 'OUT' in state()['AlertText'], 5); await asyncio.sleep(.2); await snap('4_out'); await asyncio.sleep(2.5); await snap('5_spectate'); r['spec'] = state()
    return r
