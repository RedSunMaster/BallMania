# Hook for hud_shots.py HotCookie --players 3 --at 1.2: holder, washed up, full meter, another player blown up, being out.
# Waits for each line instead of a fixed time: several windows on one card can be slow. Fuse timer paused by handing over
async def see(word, secs=5):
    ok = await until(lambda: word in str([state()['AlertText'], state()['feed']]), secs); await asyncio.sleep(.2); return [ok, state()['AlertText'], state()['feed'], state()['PlaceText']]
async def hook():
    r = {}; G = gm(); balls = [p.get_controlled_pawn() for p in pcs()]
    r['me'] = str(gp(balls[1], 'ColorIndex')); G.call_method('SetHot', (balls[1],)); r['mine'] = await see('PASS THE BOMB'); await snap('4_you_have_it')
    G.call_method('SetHot', (balls[2],)); r['handed'] = await until(lambda: state()['AlertText'] == '', 4)
    G.call_method('PlayerFell', (balls[1],)); r['washed'] = await see('WASHED UP'); await snap('5_washed_up')
    G.call_method('PlayerFell', (balls[2],)); r['washed2'] = await see('WASHED UP'); await snap('5_other_washed')
    G.call_method('SetHot', (balls[1],)); await asyncio.sleep(.5)
    if gp(gs(S), 'Phase') == 1: G.call_method('Explode', ())
    r['out'] = await see('OUT', 6); await snap('8_out'); await asyncio.sleep(2.5); r['spectate'] = state(); await snap('9a_spectate')
    return r
