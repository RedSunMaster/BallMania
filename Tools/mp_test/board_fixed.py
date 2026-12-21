# Sample every available PIE tick, gating on each machine's replicated stage.
MODE=0
await start_board_pie(2,MODE)
trace=[]
try:
    g=gm()
    g.set_editor_property('bMinigames',False)
    g.set_editor_property('RollWait',45.)
    g.set_editor_property('ForkWait',.4)
    g.set_editor_property('JarWait',.4)
    set_lag(150,False)
    machines=[srv(),next(w for w in worlds() if w!=srv())]
    for kind in (3,2,9,10):
        for _ in range(900):
            if gsv('Stage')==13:
                for i,p in enumerate(gsv('Order')):
                    g.call_method('DevOpening',(p,6-i))
            if gsv('Stage')==1: break
            await asyncio.sleep(.035)
        assert gsv('Stage')==1
        sp=next(s for s in gp(g,'SpaceList') if gp(s,'Kind')==kind and gp(s,'Index')>4)
        p=gsv('TurnPlayer')
        g.call_method('DevPlace',(p,sp))
        await asyncio.sleep(.75)
        dice=[[a for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor) if 'BoardDie' in a.get_class().get_name()] for w in machines]
        g.call_method('Land')
        stages=[[],[]]
        counts=[0,0]
        for _ in range(1800):
            for i,w in enumerate(machines):
                stage=gp(gs(w),'Stage')
                if stage in (0,1):continue
                if not stages[i] or stages[i][-1]!=stage:
                    stages[i].append(stage)
                    continue # stage replicated since last visual tick
                if not counts[i]:
                    await asyncio.sleep(.05)
                counts[i]+=1
                assert stage not in (2,7,8,11), (kind,stages)
                assert not any(gp(a,'Shown') or gp(a,'Mesh').is_visible() or gp(a,'PlayerDie').is_visible() for a in dice[i]),(kind,i,stages,[(gp(a,'Shown'),gp(a,'Mesh').is_visible(),gp(a,'PlayerDie').is_visible()) for a in dice[i]])
            if all(counts) and all(gp(gs(w),'Stage') in (0,1) for w in machines):break
            await asyncio.sleep(.001)
        assert min(counts)>5,(kind,counts)
        expected={3:3,2:0 if MODE else -3,9:8,10:-8}[kind]
        assert gp(gp(p,'Space'),'Index')-gp(sp,'Index')==expected,(kind,stages)
        trace.append((kind,stages,counts,gp(sp,'Index'),gp(gp(p,'Space'),'Index')))
finally:
    stop_pie()
trace
