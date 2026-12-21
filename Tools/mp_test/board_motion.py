# Run from Lobby without changing the editor map.
import time
MODE = 0
MEASURE_SPEED = False  # True for continuous 8-space motion telemetry instead of screenshots
assert not worlds() and u.EditorLevelLibrary.get_editor_world().get_name() == 'Lobby'
async def enter_board(players, mode):
    assert not worlds() and u.EditorLevelLibrary.get_editor_world().get_name() == 'Lobby'
    assert await start_pie(players)
    await asyncio.sleep(.7)
    pc = u.GameplayStatics.get_player_controller(srv(), 0)
    pc.call_method('ToggleHostMenu')
    await asyncio.sleep(.35)
    gp(pc, 'HostMenu').call_method('ChooseMode', (3 + mode,))
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')
    for i in range(200):
        await asyncio.sleep(.05)
        if len(worlds()) == players and all(('Board_MagmaLoop' if mode else 'Board_MagmaFoundry') in w.get_name() for w in worlds()):
            return
    raise AssertionError('board travel failed')

try:
    await enter_board(4, MODE)
    start = time.monotonic()
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 35.0)
    cl = next(w for w in worlds() if w != srv())
    await asyncio.sleep(1)
    await shot(cl, 'establish')
    await asyncio.sleep(2.5)
    await shot(cl, 'opening')
    await roll_for_order()
    assert gsv('Stage') == 1
    await asyncio.sleep(.35)
    tp = gsv('TurnPlayer')
    for i,w in enumerate(worlds()):
        pc = u.GameplayStatics.get_player_controller(w,0)
        mine = gp(gp(pc,'player_state'),'BallIndex') == gp(tp,'BallIndex')
        await shot(w, 'turn_'+('mine' if mine else 'watch'+str(i)))
        await shot(w, 'turn_view'+str(i))
    await asyncio.sleep(1)
    await shot(cl,'prompt')
    # Drive the same lag control as F6, including propagation through GS.DevLag.
    host = u.GameplayStatics.get_player_controller(srv(), 0)
    await key(srv(), ['F6'])
    await asyncio.sleep(.25)
    menu = gp(host, 'DevMenu')
    for _ in range(30):
        if gp(menu,'Ids')[gp(menu,'Sel')] == 'lag':
            break
        await key(srv(), ['Down'], .05)
        await asyncio.sleep(.06)
    assert gp(menu,'Ids')[gp(menu,'Sel')] == 'lag'
    for _ in range(3):
        if gsv('DevLag') == 150:
            break
        menu.call_method('Run',(1,))
        await asyncio.sleep(.14)
    await key(srv(), ['F6'])
    await asyncio.sleep(.35)
    assert gp(gs(cl),'DevLag') == 150
    if MEASURE_SPEED:
        # Continuous forward run across gaps of different lengths, no blocking screenshot calls.
        g.call_method('Forward', ('TEST', 8, ''))
        g.call_method('BeginMove')
        cp = next(p for p in gp(gs(cl),'player_array') if gp(p,'BallIndex') == gp(tp,'BallIndex'))
        ball = gp(cp,'Piece')
        log = []
        t0 = u.GameplayStatics.get_time_seconds(cl)
        for i in range(500):
            t = u.GameplayStatics.get_time_seconds(cl)-t0
            log.append((round(t,4),gsv('Stage'),gsv('MovesLeft'),r1(ball.get_actor_location()),round(gp(g,'HopDur'),3),round(gp(ball,'Ball').get_world_rotation().pitch,2),r1(gp(tp,'Track'))))
            if t > 5.5:break
            await asyncio.sleep(.016)
    else:
        g.call_method('DoRoll')
        await asyncio.sleep(.36)
        await shot(cl,'windup')
        await asyncio.sleep(.58)
        assert gsv('Stage') == 11 and gsv('MovesLeft') == 0 and 1 <= gsv('Dice') <= 6
        await shot(cl,'air')
        await asyncio.sleep(.58)
        await shot(cl,'rebound')
        await asyncio.sleep(1.04)
        await shot(cl,'landed')
        d = gsv('Dice')
        sp = gp(tp,'Space')
        for _ in range(d):
            sp = gp(sp,'Next')
        others = [p for p in gsv('player_array') if p != tp]
        g.call_method('DevPlace',(others[0],sp))
        if d > 1:
            g.call_method('DevPlace',(others[1],gp(sp,'Prev')))
        cp = next(p for p in gp(gs(cl),'player_array') if gp(p,'BallIndex') == gp(tp,'BallIndex'))
        ball = gp(cp,'Piece')
        log = []
        t0 = time.monotonic()
        for i in range(44):
            t = time.monotonic()-t0
            log.append((round(t,3),gsv('Stage'),gsv('MovesLeft'),r1(ball.get_actor_location()),str(gp(ball,'Ball').get_world_rotation())))
            await shot(cl,'roll%02d'%i)
            if i == 7:
                await shot(srv(),'mid_host')
            await asyncio.sleep(max(.001,.1*(i+1)-(time.monotonic()-t0)))
        await shot(srv(),'arrival_host')
        await shot(cl,'arrival_client')
finally:
    stop_pie()
log
