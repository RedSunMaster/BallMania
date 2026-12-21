PLAYERS = 2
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
    async def both(tag):
        for side,w in [('host',srv()),('client',client)]:
            await shot(w,'opening%d_%s_%s'%(PLAYERS,tag,side),960)
    await both('float')
    for i,p in enumerate(players):
        gm().call_method('DevOpening',(p,max(1,5-max(0,i-1))))
    await asyncio.sleep(2.1)
    await both('land')
    trace.append([(gp(p,'OpeningFace'),gp(p,'OpeningClock'),gp(p,'OpeningKey')) for p in players])
    await wait_for(lambda:gsv('TieRound')==1,5)
    await asyncio.sleep(.55)
    await both('tie')
    assert [gp(p,'OpeningFace')==0 for p in players]==[i<2 for i in range(PLAYERS)]
    gm().call_method('DevOpening',(players[1],6))
    gm().call_method('DevOpening',(players[0],1))
    await wait_for(lambda:gsv('Stage')==1)
    assert list(gsv('Order'))==[players[1],players[0]]+players[2:]
    await asyncio.sleep(.75)
    await both('turn')
    trace.append(gsv('MaxRounds'))
finally:
    stop_pie()
trace
