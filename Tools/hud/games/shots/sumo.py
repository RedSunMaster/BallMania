# Hook for hud_shots.py Sumo --players 4 --at 1.2: heat, smash, ring warning, a knockout by the client, then the client's own
async def see(word, secs=5):
    ok = await until(lambda: word in str([state()['AlertText'], state()['feed']]), secs); await asyncio.sleep(.2); s = state(); return [ok, s['AlertText'], s['StatusText'], s['feed'], s['PlaceText']]
def slomo(n): u.SystemLibrary.execute_console_command(S, 'slomo %s' % n)
async def hook():
    r = {}; G = gm(); balls = [p.get_controlled_pawn() for p in pcs()]
    for i in range(3): balls[1].call_method('ModifyLaunch', (balls[0], V(300, 0, 0)))
    balls[2].call_method('ModifyLaunch', (balls[1], V(300, 0, 0)))
    balls[1].call_method('TellSmash', (balls[0],)); r['smash'] = await see('SMASH'); await snap('3_smash')
    G.call_method('EliminatePlayer', (pcs()[2],)); r['ko'] = await see('YOU KNOCKED OUT'); await snap('4_you_knocked_out')
    slomo(8); r['warn'] = await until(lambda: 'RING' in state()['AlertText'], 25); slomo(1); await asyncio.sleep(.2); r['ring'] = state(); await snap('5_ring_warning')
    r['cleared'] = await until(lambda: state()['AlertText'] == '', 6); await asyncio.sleep(.3); await snap('6_ring_dropped'); r['next'] = state()
    if gp(gs(S), 'Phase') == 1:
        balls[1].call_method('ModifyLaunch', (balls[0], V(1, 0, 0))); G.call_method('EliminatePlayer', (pcs()[1],))
        r['me_out'] = await see('KNOCKED OUT BY', 5); await snap('7_knocked_out'); await asyncio.sleep(2); await snap('8_spectate'); r['spec'] = state()
    return r
