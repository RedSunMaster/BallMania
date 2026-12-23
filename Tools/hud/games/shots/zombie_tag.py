# Hook for hud_shots.py ZombieTag --players 4 --at 1.2: the AI zombies are taken away so nobody is bitten by chance, then a
# bite on another player, the horde meter, the client's own bite. The final bite is left to the test's end.
def clear():
    for a in u.GameplayStatics.get_all_actors_of_class(S, type(pcs()[0].get_controlled_pawn())):
        if gp(a, 'bBot'): a.destroy_actor()
async def hook():
    r = {}; G = gm(); clear(); balls = [p.get_controlled_pawn() for p in pcs()]
    r['before'] = state(); r['horde'] = [gp(gs(C), 'HordeFrom'), gp(gs(C), 'HordeAt'), gs(C).get_server_world_time_seconds()]
    G.call_method('Infect', (balls[2],)); await asyncio.sleep(.5); r['other'] = state(); await snap('3_other_bitten')
    u.SystemLibrary.execute_console_command(S, 'slomo 4'); r['wait'] = await until(lambda: gs(C).get_server_world_time_seconds() > gp(gs(C), 'HordeAt') - 4, 15)
    u.SystemLibrary.execute_console_command(S, 'slomo 1'); await asyncio.sleep(.3); await snap('4_horde_soon'); r['soon'] = state()
    r['multiply'] = await until(lambda: 'MULTIPLY' in str(state()), 6); await asyncio.sleep(.3); await snap('5_multiply'); clear()
    G.call_method('Infect', (balls[1],)); await asyncio.sleep(.5); r['me'] = state(); await snap('6_bitten')
    await asyncio.sleep(2.6); r['zombie'] = state(); await snap('7_zombie'); r['host'] = state(S); await snap('7_host', S)
    G.call_method('Infect', (balls[3],)); await asyncio.sleep(.8); r['end'] = state(); await snap('8_survives')
    return r
