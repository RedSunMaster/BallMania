# Hook for hud_shots.py CookieCrumble --players 2: sudden death by hand (idle balls fall in before 40 s), then a real end
async def hook():
    r = {}; gm().call_method('SuddenDeath', ()); r['sudden'] = await until(lambda: 'SUDDEN' in state()['AlertText'], 4); await asyncio.sleep(.2); await snap('6_sudden_death')
    await asyncio.sleep(1); out(1); r['end'] = await until(lambda: gp(gs(C), 'Phase') == 2, 12); await asyncio.sleep(1.5); await snap('7_results')
    return r
