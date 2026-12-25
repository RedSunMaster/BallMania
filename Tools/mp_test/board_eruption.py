# The race's eruption number die: the turn player presses for it and it flies over them, not over the target (25 December
# 2026; it hung over the target before). The target stands far away, to expose a wrong anchor. EventWait presses.
await start_board_pie(2)
try:
    set_lag(150,False)
    await roll_for_order()
    cl=next(w for w in worlds() if w!=srv())
    victim=next(p for p in gsv('Order') if p!=gsv('TurnPlayer'))
    remote=next(s for s in gp(gm(),'SpaceList') if gp(s,'ToGoal')==14)
    gm().call_method('DevPlace',(victim,remote))
    await asyncio.sleep(.7)
    gm().call_method('StartPick',(8,))
    for _ in range(300):
        if gp(gs(cl),'Stage')==8 and gp(gs(cl),'Dice')>0:break
        await asyncio.sleep(.05)
    result=[]
    for tag,w in [('host',srv()),('client',cl)]:
        state=gs(w)
        die=gp(state,'Die')
        distance=die.get_actor_location().distance(gp(gp(state,'TurnPlayer'),'DrawPos'))
        result.append((tag,gp(state,'Dice'),distance,gp(die,'Flight')))
        assert gp(state,'Stage')==8 and 170<distance<390 and gp(die,'Flight')==1,result
        await shot(w,'eruption_check_'+tag,960)
finally:
    stop_pie()
result
