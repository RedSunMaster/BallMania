# Four real PIE players. Drive normal roll, jar and fork choices on the server.
import json
import time
await start_board_pie(4,1,0,6)
log=[]
try:
    g=gm()
    g.set_editor_property("bMinigames",False)
    await roll_for_order()
    assert gsv("MaxRounds")==6 and gsv("JarTarget")==0
    players=list(gsv("Order"))
    assert len(players)==4
    u.GameplayStatics.set_global_time_dilation(srv(),2.5)
    old=None
    previous={}
    turns=0
    moved=0
    start=last_change=time.monotonic()
    while gsv("Phase")==1:
        stage=gsv('Stage')
        p=gsv('TurnPlayer')
        positions=[gp(gp(q,'Space'),'Index') for q in players]
        current=(gsv("BoardRound"),stage,gp(p,"BallIndex") if p else -1,gsv("MovesLeft"),positions)
        assert all(isinstance(i,int) and 0<=i<90 for i in positions),current
        if old!=current:
            last_change=time.monotonic()
            log.append(current)
            old=current
        for q,index in zip(players,positions):
            colour=gp(q,"BallIndex")
            if colour in previous and previous[colour]!=index:
                moved+=1
            previous[colour]=index
        assert time.monotonic()-last_change<18 and time.monotonic()-start<360,log[-8:]
        if stage==1:
            for q in players:
                delta=gp(q,'Track')-gp(q,"Space").get_actor_location()
                assert delta.length()<220 and 45<=delta.z<=85,(current,str(delta))
            turns+=1
            g.call_method("DoRoll")
        elif stage==4:
            f=gsv("ForkSpace")
            d=gsv("Distances")
            choice=int(d[gp(gp(f,'AltNext'),'Index')]<d[gp(gp(f,'Next'),'Index')])
            g.call_method("RequestFork",(p,choice))
        elif stage==9:
            g.call_method("AutoJar")
        await asyncio.sleep(.025)
    await asyncio.sleep(.8)
    assert gsv("Phase")==2 and gsv("BoardRound")==6 and turns==24,(turns,log[-6:])
    await shot(srv(),"crater_bots_finish",1280)
    result=(turns,moved,len(log),positions,[gp(p,"Jars") for p in players])
finally:
    os.makedirs(SHOTS,exist_ok=True)
    with open(SHOTS+"crater_bot_moves.json","w") as fp:
        json.dump(log,fp)
    stop_pie()
result
