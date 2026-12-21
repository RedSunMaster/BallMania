PLAYERS = 3
MODE = 0
async def wait_for(cond,seconds=25):
    for _ in range(seconds*20):
        if cond(): return
        await asyncio.sleep(.05)
    raise AssertionError((gsv('Stage'),trace))

trace=[]
await start_board_pie(PLAYERS,MODE)
try:
    client=next(w for w in worlds() if w!=srv())
    set_lag(150,False)
    await wait_for(lambda:gsv('Stage')==13)
    players=list(gsv('Order'))
    await asyncio.sleep(.9)
    pc=u.GameplayStatics.get_player_controller(client,0)
    leaver=gp(gp(pc,'player_state'),'BallIndex')
    u.SystemLibrary.execute_console_command(client,'disconnect')
    await wait_for(lambda:len(gsv('Order'))==2)
    for i,p in enumerate(gsv('Order')):
        gm().call_method('DevOpening',(p,1+i))
    await wait_for(lambda:gsv('Stage')==1)
    trace.append([gp(p,'BallIndex') for p in gsv('Order')])
    assert leaver not in trace[0] and len(trace[0])==2
finally:
    stop_pie()
trace
