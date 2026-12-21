"""Measure from pressing roll to the next prompt with a controlled four-space move."""
MODE = 0
await start_board_pie(2,MODE)
log=[]
try:
    g=gm()
    g.set_editor_property('RollWait',40.)
    g.set_editor_property('bMinigames',False)
    sp=u.GameplayStatics.get_all_actors_of_class(srv(),u.load_class(None,'/Game/BallMania/Board/Core/BP_BoardSpace.BP_BoardSpace_C'))
    def clock():
        return u.GameplayStatics.get_time_seconds(srv())
    async def wait(stage):
        start=clock()
        while gsv('Stage')!=stage:
            assert clock()-start<35,(stage,log)
            await asyncio.sleep(.02)
    await roll_for_order()
    for k in (1,3,2):
        await wait(1)
        p=gsv('TurnPlayer')
        # The baseline uses four ordinary links. Both effect runs include the wide gap at 6.
        target=next(a for a in sp if gp(a,'Kind')==k and 'Main' in a.get_actor_label() and gp(a,'Index')=={1:12,3:5,2:9}[k])
        src=target
        for _ in range(4):
            src=gp(src,'Prev')
        g.call_method('DevPlace',(p,src))
        await asyncio.sleep(.8)
        for _ in range(60):
            start=clock()
            g.call_method('RequestRoll',(p,))
            await wait(11)
            assert gsv('MovesLeft')==0
            await wait(2)
            if gsv('Dice')==4:
                break
            g.call_method('ClearTurnTimers')
            g.call_method('TryTurn')
        else:
            raise AssertionError('No four rolled')
        await wait(3)
        stages=[]
        while gsv('Stage')!=1:
            assert clock()-start<30,stages
            state=(gsv('Stage'),gsv('MovesLeft'))
            if not stages or stages[-1][:2]!=state:
                stages.append((*state,round(clock()-start,2)))
            await asyncio.sleep(.02)
        log.append((k,round(clock()-start,2),stages))
finally:
    stop_pie()
log
