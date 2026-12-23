"""Forced first gate on three real PIE worlds. Editor async Python, map already open.
Run via Tools/mp_test/run.py with helpers. GC_MODE matrix from GateCrashers, board or showdown from Lobby.
Set GC_LAG to 0 or 150 and GC_TRIALS to 10 for the window sample.
"""
import asyncio
import time
from pathlib import Path
import unreal as u

G = u.GameplayStatics
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
log = Path(u.Paths.project_log_dir()) / 'BallMania.log'


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def prop(obj, name):
    return obj.get_editor_property(name)


async def until(fn, timeout=12):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        if fn():
            return
        await asyncio.sleep(.025)
    raise AssertionError('Timed out waiting for '+str(fn))


def scores(w):
    return {prop(p,'player_id'):prop(p,'Points') for p in prop(G.get_game_state(w),'player_array')}


async def trial(lag):
    assert not worlds() and editor.get_editor_world().get_name()=='GateCrashers'
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=3,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True)
    old={k:prop(settings,k) for k in opts}
    try:
        for k,v in opts.items():
            settings.set_editor_property(k,v)
        levels.editor_request_begin_play()
        await until(lambda:len(worlds())==3 and all(G.get_player_pawn(w,0) for w in worlds()))
        host=next(w for w in worlds() if G.get_game_mode(w))
        ws=[host]+[w for w in worlds() if w!=host]
        gm=G.get_game_mode(host)
        gm.call_method('TestPattern',(0,))
        for w in ws:
            u.SystemLibrary.execute_console_command(w,'p.NetShowCorrections 1')
        gm.call_method('StartMatch')
        await asyncio.sleep(.6)
        if prop(state(host),'Phase')==0:
            gm.call_method('StartRound')
        await asyncio.sleep(.55)
        balls=[G.get_player_pawn(w,0) for w in ws]
        ids=[pid(b) for b in balls]
        assert len(set(ids))==3
        order=[1,0,2] if globals().get('GC_SWAP',False) else [0,1,2]
        for j,(x,y) in enumerate([(0,-200),(550,-200),(0,200)]):
            i=order[j]
            await settle(ws,ws[i],ids[i],x,y)
        for w in ws:
            u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag '+str(lag))
        await asyncio.sleep(.7)
        frame=prop(gm,'Frame')
        assert list(prop(frame,'Left'))==[1,1]
        await until(lambda:prop(frame,'PlaneX')<=1200)
        offset=log.stat().st_size
        await until(lambda:prop(frame,'Held')[0]==1,1)
        assert prop(frame,'Left')[0]==0 and not prop(frame,'Closed')[0]
        owner=G.get_player_controller(ws[2],0)
        await until(lambda:distance(ws[2],balls[2])<310 and prop(owner,'Reserved')==2,2)
        gap=distance(ws[2],balls[2])
        assert gap>110,('CLAIM too late',gap)
        print('owner window',gap,balls[2].get_name(),balls[2].get_actor_location())
        balls[2].jump()
        await asyncio.sleep(.18)
        balls[2].stop_jumping()
        await until(lambda:prop(frame,'PlaneX')<-330)
        await asyncio.sleep(.32)
        for w in ws:
            copy_frame=prop(state(w),'ActiveFrame')
            assert not copy_frame.get_actor_enable_collision()
            assert prop(copy_frame,'Left')[0]==0 and prop(copy_frame,'Closed')[0]
            assert scores(w)==scores(host),[scores(x) for x in ws]
        points=scores(host)
        assert points[ids[order[0]]]==0 and points[ids[order[1]]]==1,points
        await until(lambda:replica(host,ids[order[0]]) and replica(host,ids[order[0]]).get_actor_location().x<-600,6)
        await asyncio.sleep(.4)
        with log.open('rb') as f:
            f.seek(offset)
            errors=f.read().count(b'Server: Error for')
        assert errors==0,errors
        return points[ids[2]]
    finally:
        levels.editor_request_end_play()
        await asyncio.sleep(.8)
        for k,v in old.items():
            settings.set_editor_property(k,v)


async def run(lag,trials):
    results=[]
    for i in range(trials):
        globals()['GC_SWAP']=bool(i%2)
        try:
            results.append(await trial(lag))
        except AssertionError as exc:
            results.append(str(exc) or 'assertion failed')
        (OUT/f'windows_{lag}_{RUN}.json').write_text(json.dumps(results))
    print('FORCED Gate Crashers',lag,'ms, window passes',results.count(1),'/',trials)
    assert results.count(1)==trials,results


# Appended to Tools/mp_test/gate_crashers.py. All placements are forced.
import base64
import json
import math
import random
OUT=Path('G:/Documents/Projects/BallMania/Saved/new_games/gate-crashers')


async def capture(w,name):
    if len(worlds())!=2: return
    r=await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
                      world={'refPath':w.get_path_name()},maxResolution=1440)
    (OUT/(name+'.png')).write_bytes(base64.b64decode(r['image']['data']))


def pid(ball):
    return prop(prop(ball,'player_state'),'player_id')


def place(ws,player,x,y,z=2027):
    for w in ws:
        for b in G.get_all_actors_of_class(w,u.Character):
            if prop(b,'player_state') and pid(b)==player:
                b.set_actor_location(u.Vector(x,y,z),False,True)


def state(w):
    return G.get_game_state(w)


def check_replication(ws):
    host=ws[0]
    gs=state(host)
    frame=prop(gs,'ActiveFrame')
    for w in ws:
        copy_frame=prop(state(w),'ActiveFrame')
        assert copy_frame and not copy_frame.get_actor_enable_collision()
        assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
                   for c in copy_frame.get_components_by_class(u.PrimitiveComponent))
        assert len([a for a in G.get_all_actors_of_class(w,u.Actor)
                    if 'BP_GC_Frame' in a.get_class().get_name()])==1
        for key in ('GateIndex','Gold','NextFromCastle','Showing'):
            assert prop(state(w),key)==prop(gs,key),key
        for key in ('Left','Held','Closed','Codes'):
            assert list(prop(copy_frame,key))==list(prop(frame,key)),key
        assert scores(w)==scores(host)
        assert abs(prop(state(w),'TimeLeft')-prop(gs,'TimeLeft'))<=1


async def hug_edge(w,target):
    while True:
        b=G.get_player_pawn(w,0)
        if b and b.character_movement.is_moving_on_ground():
            dy=target-b.get_actor_location().y-.18*b.get_velocity().y
            if abs(dy)>4:
                b.add_movement_input(u.Vector(0,1 if dy>0 else -1,0),min(1,abs(dy)/70),False)
        await asyncio.sleep(.03)


async def lazy_input(w,kind):
    async def key(w,names,dur):
        entries=[{'key':{'keyName':n},'value':{'x':1,'y':0,'z':0}} for n in names]
        await call_tool('InputToolset.InputToolset.ApplyInput',request={'entries':entries,
                        'durationSeconds':dur,'world':{'refPath':w.get_path_name()}})
    if kind in ('jump','boost'):
        await key(w,['SpaceBar' if kind=='jump' else 'LeftShift'],66)
    elif kind=='wander':
        rng=random.Random(805)
        for _ in range(66):
            await key(w,[rng.choice(['W','A','S','D'])],1)
            await asyncio.sleep(1)


def owners(ws):
    # Only feed a controller on the machine that owns it, including extra seats.
    for w in ws:
        for seat in range(4):
            pc=G.get_player_controller(w,seat)
            if pc and pc.get_controlled_pawn() and pc.get_controlled_pawn().is_locally_controlled():
                yield w,pc


def replica(w,player):
    return next((b for b in G.get_all_actors_of_class(w,u.Character)
                 if prop(b,'player_state') and pid(b)==player),None)


async def settle(ws,owner,player,x,y,deadline=2.3):
    """A fixture is valid only with matching grounded owner and server pawns."""
    end=time.monotonic()+deadline
    def pair():
        return [replica(w,player) for w in (ws[0],owner)]
    while time.monotonic()<end:
        bodies=pair()
        if (all(b and b.character_movement.is_moving_on_ground() for b in bodies) and
                prop(bodies[0].get_controller(),"ImpactGate")==0):
            break
        await asyncio.sleep(.035)
    else:
        raise AssertionError(('STAGING no grounded pawn',player))
    for w in ws:
        b=replica(w,player)
        if b:
            b.character_movement.stop_movement_immediately()
            b.set_actor_location(u.Vector(x,y,2027),False,True)
    await asyncio.sleep(.4)
    for b in pair():
        assert b and b.character_movement.is_moving_on_ground(),('STAGING changed pawn',player)
        pos=b.get_actor_location()
        assert math.hypot(pos.x-x,pos.y-y)<15 and b.get_velocity().length()<30,('STAGING drift',player,pos,b.get_velocity())


def distance(w,b):
    f=prop(state(w),'ActiveFrame')
    return (b.get_actor_location().x-prop(f,'PlaneX'))*prop(f,'Dir')


async def drive_players(ws,lazy,trace):
    targets={}
    jumped=set()
    rng=random.Random(805)
    last=0
    while True:
        for w,pc in owners(ws):
            b=pc.get_controlled_pawn()
            if not b or not prop(b,'player_state') or pid(b)==lazy:
                continue
            gs=state(w)
            f=prop(gs,'ActiveFrame')
            if not f or prop(gs,'Phase')!=1:
                continue
            codes=list(prop(f,'Codes'))
            seats=list(prop(f,'Left'))
            if not codes or len(codes)!=len(seats):
                continue
            n=prop(f,'GateIndex')
            d=prop(f,'Dir')
            gap=distance(w,b)
            pos=b.get_actor_location()
            v=b.get_velocity()
            k=(pid(b),n)
            held=prop(pc,'Reserved')
            if gap<=0 or not prop(gs,'Showing'):
                # GC_EAGER: roll to the end the next gate comes from, as a person would
                dx,dy=(globals().get('GC_WAIT',1300)*d-pos.x if globals().get('GC_EAGER') and n<9 else -pos.x),-pos.y
            else:
                i=targets.get(k)
                if 0<held<=len(codes):
                    i=held-1
                elif i is None or (seats[i]==0 and gap>560 and any(seats)):
                    choices=[j for j,s in enumerate(seats) if s>0] or list(range(len(codes)))
                    i=min(choices,key=lambda j:abs(abs(codes[j])-1000-pos.y)-80*seats[j]+rng.uniform(0,170))
                targets[k]=i
                dy=abs(codes[i])-1000-pos.y
                dx=-d*min(480,max(0,gap-780)) if abs(dy)<100 else 0
                eta=gap/max(150,727.27-v.x*d)
                if codes[i]<0 and .14<eta<.62 and abs(dy)<90 and k not in jumped and b.character_movement.is_moving_on_ground():
                    b.jump()
                    jumped.add(k)
                    trace.append(['jump',*k,gap,pos.y,pos.z])
                elif k in jumped and eta<.22:
                    b.stop_jumping()
            # Brake on velocity rather than zigzag across a narrow window.
            move=u.Vector(dx-v.x*.22,dy-v.y*.22,0)
            length=move.length()
            if length>5:
                b.add_movement_input(move/length,min(1,length/85),False)
            if time.monotonic()-last>.16:
                trace.append(['sample',*k,round(gap),round(pos.y),round(pos.z),held,prop(pc,'Cue'),prop(pc,'CueSerial')])
        if time.monotonic()-last>.16:
            last=time.monotonic()
        await asyncio.sleep(.001)


async def after_return(ws,gm,ids,lag,trace):
    # No teleport after the gate-four miss. The same client must return and steer.
    w=ws[1]
    player=ids[1]
    f=prop(gm,'Frame')
    pc=G.get_player_controller(w,0)
    await until(lambda:prop(f,'GateIndex')==4,35)
    await asyncio.sleep(.15)
    await settle(ws,w,player,1120,0,4.45)
    old=G.get_player_pawn(w,0).get_name()
    before=scores(ws[0])[player]
    await until(lambda:prop(replica(ws[0],player).get_controller(),"ImpactGate")==4,7)
    await until(lambda:not replica(ws[0],player),4)
    await until(lambda:replica(w,player) and replica(w,player).get_name()!=old and
                replica(ws[0],player) and replica(w,player).character_movement.is_moving_on_ground(),5)
    ball=replica(w,player)
    trace.append(['replacement',old,ball.get_name(),str(ball.get_actor_location())])
    await until(lambda:prop(prop(state(w),'ActiveFrame'),'GateIndex')==5,7)
    await until(lambda:distance(w,ball)>850,1)
    jumped=False
    end=time.monotonic()+8
    while time.monotonic()<end and ball==replica(w,player):
        pos=ball.get_actor_location()
        gap=distance(w,ball)
        dy=200-pos.y-ball.get_velocity().y*.22
        if abs(dy)>4:
            ball.add_movement_input(u.Vector(0,1 if dy>0 else -1,0),min(1,abs(dy)/70),False)
        trace.append(['return approach',gap,pos.y,pos.z,prop(pc,'Reserved'),prop(pc,'Cue')])
        if not jumped and gap<315 and (prop(pc,'Reserved')==2 or gap<125):
            assert gap>110 and abs(pos.y-200)<=65,('APPROACH missed window',gap,pos.y)
            assert prop(pc,'Reserved')==2,('CLAIM absent before jump',gap)
            ball.jump()
            jumped=True
        if gap<100 and jumped:
            ball.stop_jumping()
        if gap<0:
            break
        await asyncio.sleep(.025)
    await asyncio.sleep(.7)
    assert jumped and scores(ws[0])[player]==before+1 and scores(w)[player]==before+1,trace[-8:]
    trace.append(['verified real return and gate five window',lag])


async def round_check(ws,gm,count,lag,mode,serial):
    host=ws[0]
    if serial and prop(state(host),'Phase')==2:
        gm.call_method('NewRound')
        await asyncio.sleep(.6)
    forced=mode in ('rules','release','leave','return')
    gm.call_method('TestPattern',(0 if forced else -1,))
    gm.call_method('StartMatch')
    await asyncio.sleep(.5)
    if prop(state(host),'Phase')==0:
        gm.call_method('StartRound')
    await until(lambda:all(prop(state(w),'Phase')==1 for w in ws))
    await asyncio.sleep(.6)
    for w in ws:
        u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag '+str(lag))
        u.SystemLibrary.execute_console_command(w,'p.NetShowCorrections 1')
    ids=[pid(G.get_player_pawn(w,0)) for w in ws]
    assert len(scores(host))==count
    assert prop(gm,'playersAtStart')==count
    assert all(v==0 for v in scores(host).values())
    frame=prop(gm,'Frame')
    if mode=='rolling':
        start=G.get_time_seconds(host)
        offset=log.stat().st_size
        measured={}
        while G.get_time_seconds(host)-start<65:
            t=G.get_time_seconds(host)-start
            for w,controller in owners(ws):
                b=controller.get_controlled_pawn()
                x=b.get_actor_location().x
                row=measured.setdefault(pid(b),[x,x,x])
                row[1]=min(row[1],x)
                row[2]=max(row[2],x)
                aim=row[0]+650*math.sin(t*1.13)
                error=aim-x-.2*b.get_velocity().x
                b.add_movement_input(u.Vector(1 if error>0 else -1,0,0),min(1,abs(error)/125),False)
            await asyncio.sleep(.032)
        with log.open('rb') as stream:
            stream.seek(offset)
            raw=stream.read()
        (OUT/f'rolling_{lag}_{count}_{RUN}.log').write_bytes(raw)
        print('GC plain rolling',count,lag,measured,raw.count(b'Server: Error for'))
        assert len(measured)==count and all(a[2]-a[1]>500 for a in measured.values())
        assert b'|crash|' not in raw and b'|return|' not in raw
        return
    if mode=='baseline':
        # Same map and normal game, before the first crossing. Parallel rolls on separate lanes.
        start=G.get_time_seconds(host)
        offset=log.stat().st_size
        initial=[G.get_player_pawn(w,0).get_actor_location().x for w in ws]
        while G.get_time_seconds(host)-start<3.65:
            for w in ws:
                b=G.get_player_pawn(w,0)
                x=b.get_actor_location().x
                dx=-1 if G.get_time_seconds(host)-start<1.8 else 1
                b.add_movement_input(u.Vector(dx,0,0),.8,False)
            await asyncio.sleep(.02)
        with log.open('rb') as stream:
            stream.seek(offset)
            data=stream.read()
        assert b'|crash|' not in data and b'|return|' not in data
        result=[G.get_player_pawn(w,0).get_actor_location().x for w in ws]
        print('ROLL baseline',lag,initial,result,data.count(b'Server: Error for'))
        (OUT/f'baseline_{lag}_{count}_{RUN}.log').write_bytes(data)
        assert all(abs(x-y)>30 for x,y in zip(initial,result))
        return
    report=[]
    trace=[]
    success=False
    previous=scores(host)
    task=None
    if mode in ('jump','boost','wander'):
        task=asyncio.create_task(lazy_input(ws[1],mode))
    if mode=='edge':
        task=asyncio.create_task(hug_edge(ws[1],330 if count<7 else 530))
    lazy=mode in ('still','wander','jump','boost','edge')
    if lazy:
        trace.append(['lazy',mode,ids[1]])
    if mode=='still':
        await settle(ws,ws[1],ids[1],0,0)
    drivers=None if forced else asyncio.create_task(drive_players(ws,ids[1] if lazy else None,trace))
    offset=log.stat().st_size
    last=None
    try:
        if mode=='return':
            await after_return(ws,gm,ids,lag,trace)
            success=True
            return
        for n,fraction in enumerate((.75,.7,.62,.55,.5,.45,.4,.35,.3),1):
            await until(lambda:prop(frame,'GateIndex')==n)
            direction=-1 if n%2 else 1
            await asyncio.sleep(.41)
            assert prop(frame,'Dir')==direction and prop(frame,'Gold')==(n>=7)
            codes=list(prop(frame,'Codes'))
            assert len(codes)==(3 if count>=7 else 2)
            assert sum(prop(frame,'Left'))+sum(prop(frame,'Held'))==max(1,math.floor(count*fraction+.5))
            if not forced:
                assert prop(gm,'Pattern')!=last
            last=prop(gm,'Pattern')
            if forced:
                # Rotate client through roll, too-low window, high arch, miss, jump, fall, gold.
                y=[-200,200,-200,0,200,-200,-200,-200,-200][n-1]
                for j,player in enumerate(ids):
                    if j==1:
                        await settle(ws,ws[1],player,0,y)
                    elif replica(host,player):
                        place(ws,player,-direction*(180+j*145),315)
                if n==6:
                    place(ws,ids[1],0,850,1640)
                if mode=='release' and n==1:
                    place(ws,ids[0],-450,-200)
                if mode=='leave' and n==2:
                    await settle(ws,ws[-1],ids[-1],-900,-200)
                    await until(lambda:prop(frame,'Held')[0]==1,3)
                    trace.append(['disconnect holder',ids[-1]])
                    old=len(scores(host))
                    u.SystemLibrary.execute_console_command(ws[-1],'disconnect')
                    ws.pop()
                    ids.pop()
                    await until(lambda:len(scores(host))==old-1)
                    await until(lambda:prop(frame,'Held')[0]==0 and prop(frame,'Left')[0]==1,1)
                if n in (3,5):
                    b=G.get_player_pawn(ws[1],0)
                    # Aim for the apex over the low arch. At 300 cm a legal jump can still be below 235.
                    await until(lambda:distance(ws[1],b)<470 if n==3 else distance(ws[1],b)<300 and prop(G.get_player_controller(ws[1],0),'Reserved')>0,5)
                    assert distance(ws[1],b)>100,'STAGING claim too late'
                    G.get_player_pawn(ws[1],0).jump()
                    await asyncio.sleep(.2)
                    G.get_player_pawn(ws[1],0).stop_jumping()
                    await until(lambda:distance(ws[1],b)<=0,1)
                    trace.append(["contact",n,distance(ws[1],b),b.get_actor_location().z,prop(G.get_player_controller(ws[1],0),"Reserved")])
                if mode=='release' and n==1:
                    await until(lambda:prop(frame,'Held')[0]==1)
                    place(ws,ids[1],0,0)
                    await until(lambda:prop(frame,'Left')[0]==1,1)
            if mode=='captures' and n in (1,2,7,9):
                assert len(ws)==2
                await capture(ws[1],f'{RUN}_lead_gate{n}')
                await until(lambda:prop(frame,'PlaneX')*direction>=-1250)
                assert prop(state(host),'Showing')
                assert n<7 or prop(frame,'Gold')
                await capture(host,f'{RUN}_host_gate{n}')
                await capture(ws[1],f'{RUN}_client_gate{n}')
                await until(lambda:prop(frame,'PlaneX')*direction>=-500)
                await capture(ws[1],f'{RUN}_close_gate{n}')
            if drivers and drivers.done():
                drivers.result()
            await until(lambda:not prop(state(host),'Showing') or prop(frame,'GateIndex')>n)
            assert prop(frame,'GateIndex')==n,('missed end tick',n)
            await asyncio.sleep(.09)
            current=scores(host)
            pay=2 if n>=7 else 1
            assert all(current[i]-previous[i] in (0,pay) for i in current)
            assert sum(current[i]-previous[i] for i in current)<=pay*max(1,math.floor(count*fraction+.5))
            report.append(dict(gate=n,codes=codes,points=current,left=list(prop(frame,'Left')),gold=prop(frame,'Gold')))
            if forced:
                trace.append(['fixture',n,ids[1],prop(G.get_player_controller(ws[1],0),'Cue'),current[ids[1]]])
                passed=n in (1,5,7,8,9) and not (n==1 and mode=='release')
                assert current[ids[1]]-previous[ids[1]]==pay*passed,(n,current,previous)
            if mode=='edge':
                assert current[ids[1]]==0
            previous=current
        await until(lambda:all(prop(state(w),'Phase')==2 for w in ws),8)
        await asyncio.sleep(.5)
        check_replication(ws)
        def ranks(w):
            return {prop(p,'player_id'):prop(p,'Placement') for p in prop(state(w),'player_array')}
        assert all(ranks(w)==ranks(host) for w in ws)
        if mode in ('still','wander','jump','boost','edge'):
            assert previous[ids[0]]>previous[ids[1]],previous
        if mode=='captures':
            await asyncio.sleep(1.6)
            await capture(ws[1],f'{RUN}_results')
        if not forced:
            assert max(previous.values())>0,'No active scores'
            driven={row[1] for row in trace if row[0]=='sample'}
            assert len(driven)==count-int(lazy),(driven,count)
        with log.open('rb') as f:
            f.seek(offset)
            tail=f.read()
        assert b'Accessed None' not in tail
        errors=tail.count(b'Server: Error for')
        print(mode,'full-round corrections including staging',errors)
        print('All nine gates verified',count,lag,mode)
        if drivers and drivers.done(): drivers.result()
        if task and task.done(): task.result()
        success=True
    finally:
        prefix=OUT/f'{mode}_{lag}_{count}_{serial}_{RUN}'
        prefix.with_suffix('.json').write_text(json.dumps(dict(success=success,gates=report,trace=trace)))
        with log.open('rb') as stream:
            stream.seek(offset)
            prefix.with_suffix('.log').write_bytes(stream.read())
        if drivers:
            if drivers.done(): drivers.result()
            else: drivers.cancel()
        if task:
            if task.done():
                task.result()
            else:
                task.cancel()



async def full(mode,count,lag):
    assert not worlds() and editor.get_editor_world().get_name()=='GateCrashers'
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=min(4,count),play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True)
    old={k:prop(settings,k) for k in opts}
    cdo=u.get_default_object(u.load_asset('/Game/BallMania/Minigames/GateCrashers/BP_MG_GateCrashers_GM').generated_class())
    first=prop(cdo,'FirstGateAt')
    if mode=='rolling':
        assert not u.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    try:
        if mode=='rolling':
            cdo.set_editor_property('FirstGateAt',95.)
        for k,v in opts.items():
            settings.set_editor_property(k,v)
        levels.editor_request_begin_play()
        await until(lambda:len(worlds())==min(4,count) and all(G.get_player_pawn(w,0) for w in worlds()))
        host=next(w for w in worlds() if G.get_game_mode(w))
        ws=[host]+[w for w in worlds() if w!=host]
        # Extra engine local seats are bodies only. No split-screen UI assertions.
        for i in range(count-len(ws)):
            G.create_player(ws[i%len(ws)],-1,True)
            await asyncio.sleep(.15)
        await until(lambda:len(scores(host))==count)
        gm=G.get_game_mode(host)
        u.SystemLibrary.execute_console_command(host,'t.MaxFPS 30')
        for serial in range(2 if mode=='rematch' else 1):
            await round_check(ws,gm,count,lag,mode,serial)
    finally:
        if worlds(): u.SystemLibrary.execute_console_command(worlds()[0],'t.MaxFPS 0')
        levels.editor_request_end_play()
        await asyncio.sleep(.9)
        if mode=='rolling':
            cdo.set_editor_property('FirstGateAt',first)
            assert prop(cdo,'FirstGateAt')==first
            assert u.EditorAssetLibrary.save_asset('/Game/BallMania/Minigames/GateCrashers/BP_MG_GateCrashers_GM',False)
        for k,v in old.items():
            settings.set_editor_property(k,v)


async def suite():
    mode=globals().get('GC_MODE','forced')
    lag=globals().get('GC_LAG',0)
    if mode in ('board','showdown'):
        await travel(mode)
    elif mode=='forced':
        await run(lag,globals().get('GC_TRIALS',1))
    elif mode=='matrix':
        for ms in (0,50,150):
            for count in (2,4,12):
                await full('round',count,ms)
            await run(ms,10)
            await full('return',3,ms)
            await full('rules',3,ms)
        for case in ('release','leave','rematch','still','wander','jump','boost','edge'):
            await full(case,3,0)
    else:
        await full(mode,globals().get('GC_COUNT',3),lag)


async def travel(mode):
    """Use helpers.py via mp_test/run.py from a clean Lobby. Only the PIE playlist changes."""
    assert not worlds() and editor.get_editor_world().get_name()=='Lobby'
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    old={k:prop(settings,k) for k in ('play_number_of_clients','play_net_mode','run_under_one_process')}
    definition=u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_GateCrashers')
    assert definition
    try:
        if mode=='board':
            definition.set_editor_property('Enabled',True)
            assert await start_pie(2)
            await asyncio.sleep(1)
            await enter_game(mode,worlds)
        else:
            assert await start_pie(3)
            gi=G.get_game_instance(srv())
            gi.call_method('BeginMatch',(1,2))

            u.SystemLibrary.execute_console_command(srv(),'servertravel /Game/BallMania/Minigames/GateCrashers/GateCrashers')
        await until(lambda:len(worlds())==(2 if mode=='board' else 3) and all('GateCrashers' in w.get_name() for w in worlds()),65)
        await asyncio.sleep(.75)
        g=gm()
        g.call_method('StartMatch')
        await asyncio.sleep(.5)
        if prop(state(srv()),'Phase')==0:
            g.call_method('StartRound')
        await until(lambda:prop(state(srv()),'Phase')==1)
        # Test payout and return independently of the natural round scenarios.
        sc=next(c for c in g.get_components_by_class(u.ActorComponent) if 'BP_MGModule_Score' in c.get_class().get_name())
        for p,points in zip(G.get_all_actors_of_class(srv(),u.PlayerController),(7,4,2)):
            sc.call_method('AddScore',(p,points))
        g.call_method('FinishMinigame')
        await until(lambda:all(prop(state(w),'Phase')==2 for w in worlds()))
        await asyncio.sleep(.6)
        assert all(scores(w)==scores(srv()) for w in worlds())
        if mode=='board':
            await until(lambda:len(worlds())==2 and all('Board_' in w.get_name() for w in worlds()),90)
            await until(lambda:prop(state(srv()),'BoardRound')==2,45)
        else:
            assert sorted(prop(p,'MatchPoints') for p in prop(state(srv()),'player_array'))==[5,7,10]
            assert not prop(state(srv()),'MatchOver')
        print('FORCED route and score',mode,'passed')
    finally:
        if mode=='board':
            definition.set_editor_property('Enabled',False)
        levels.editor_request_end_play()
        await asyncio.sleep(.9)
        for k,v in old.items():
            settings.set_editor_property(k,v)


async def enter_game(mode,active):
    """Forced menu handlers and board turn skip. Uses the actual travel path."""
    target='/Game/BallMania/Minigames/GateCrashers/GateCrashers'
    server=lambda:next(w for w in active() if G.get_game_mode(w))
    w=server()
    controller=G.get_player_controller(w,0)
    controller.call_method('ToggleHostMenu')
    menu=prop(controller,'HostMenu')
    menu.call_method('ChooseMode',(1 if mode=='showdown' else 3,))
    menu.call_method('EnterRules')
    menu.call_method('OpenShelf')
    games=list(prop(menu,'FilteredGames'))
    gi=G.get_game_instance(w)
    for i,game in enumerate(games):
        if i and i%2==0: menu.call_method('CyclePage',(1,))
        if prop(game,'MapPath')!=target: menu.call_method('PickGame',(3*(i%2),))
    assert [prop(g,'MapPath') for g in prop(gi,'All') if g not in prop(gi,'Excluded')]==[target]
    controller.call_method('ToggleHostMenu')
    G.get_game_mode(w).call_method('StartMatch')
    if mode=='board':
        await until(lambda:len(active())==2 and all('Board_' in a.get_name() and G.get_game_state(a) for a in active()),45)
        await asyncio.sleep(2)
        gm,gs=G.get_game_mode(server()),G.get_game_state(server())
        await until(lambda:prop(gs,'Stage') in (1,13) or (prop(gs,'Stage')==12 and prop(gs,'IntroEnd')>0),30)
        if prop(gs,'Stage')==12: gm.call_method('DevReadyAll')
        await until(lambda:prop(gs,'Stage') in (1,13),30)
        if prop(gs,'Stage')==13:
            for i,p in enumerate(list(prop(gs,'Order'))): gm.call_method('DevOpening',(p,6-i))
            await until(lambda:prop(gs,'Stage')==1,30)
        gm.call_method('ClearTurnTimers')
        gm.call_method('EndBoardRound')
    await until(lambda:len(active())==2 and all(a.get_name().endswith('GateCrashers') and G.get_player_pawn(a,0) and G.get_game_state(a) for a in active()),45)
    await asyncio.sleep(.8)
RUN=time.time_ns()
await suite()

