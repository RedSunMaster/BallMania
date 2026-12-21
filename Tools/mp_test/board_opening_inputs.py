# Check independent client and host input, followed by a timeout on the third player.
await start_board_pie(3)
try:
    set_lag(150,False)
    host=srv()
    client=next(w for w in worlds() if w!=host)
    def player(w):
        owner=gp(u.GameplayStatics.get_player_controller(w,0),'player_state')
        return next(p for p in gsv('Order') if gp(p,'BallIndex')==gp(owner,'BallIndex'))
    async def wait_for(fn):
        for _ in range(400):
            if fn():return
            await asyncio.sleep(.05)
        raise AssertionError((gsv('Stage'),[gp(p,'OpeningFace') for p in gsv('Order')]))
    await wait_for(lambda:gp(gs(client),'Stage')==13)
    await asyncio.sleep(.35)
    await key(client,['SpaceBar'])
    await wait_for(lambda:gp(player(client),'OpeningFace')>0)
    assert gp(player(host),'OpeningFace')==0
    await key(host,['Enter'])
    await wait_for(lambda:gp(player(host),'OpeningFace')>0)
    assert sum(gp(p,'OpeningFace')>0 for p in gsv('Order'))==2
    await shot(client,'independent_client',960)
    await wait_for(lambda:all(gp(p,'OpeningFace')>0 for p in gsv('Order')))
    faces=[gp(p,'OpeningFace') for p in gsv('Order')]
finally:
    stop_pie()
faces
