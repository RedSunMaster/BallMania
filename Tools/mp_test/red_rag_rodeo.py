"""Run via mp_test/run.py from a stopped editor. Start on Rodeo except for the two Lobby travel cases.

RRR_MODE round is the full timed rule run. launch and capture advance the clock after gore.
active drives all windows. four and pack add local seats for four or eight balls.
rules forces contacts, immunity, a crash, a drop and a rematch. piece changes speed and boost.
roster and threshold use three windows with extra local controllers. leave removes a local holder.
still, wander, boost, fence and bale are weak clients against the pursuing host. Use two windows.
showdown and board require the temporarily enabled definition and two windows on Lobby.
RRR_LAG is one way. Keep captures apart from correction counts.
"""
import math
import time
from pathlib import Path

RRR_COUNT=globals().get('RRR_COUNT',3)
RRR_LAG=globals().get('RRR_LAG',150)
SHOTS=u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'new_games/red-rag-rodeo/'
log=Path(SHOTS).parents[1]/'Logs/BallMania.log'


def index(b):
    return gp(gp(b,'player_state'),'BallIndex')


def copy_of(w,b):
    return next(x for x in chars(w,'BP_RRR_Ball') if index(x)==index(b))


def place(w,x,y,yaw):
    for b in {mypawn(w),copy_of(srv(),mypawn(w))}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x,y,2027),False,True)
    gm().call_method("DevRules",(6,copy_of(srv(),mypawn(w)),0.))
    u.GameplayStatics.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-18,yaw=yaw))


async def until(condition,limit=5):
    end=time.monotonic()+limit
    while not condition():
        if time.monotonic()>end: raise AssertionError(condition)
        await asyncio.sleep(.025)


async def refused(w):
    b=mypawn(w)
    await until(lambda:all(gp(copy_of(t,b),'RagIndex')==0 and gp(copy_of(t,b),'BoostMode')==1 for t in worlds()))
    control=copy_of(srv(),b).get_controller()
    last=gp(control,'LastBoostTime')
    assert last!='ERR'
    await key(w,['LeftShift'])
    await asyncio.sleep(.55)
    assert gp(control,'LastBoostTime')==last


def standings(w):
    return sorted((gp(p,'BallIndex'),gp(p,'Points'),gp(p,'Placement'),str(gp(p,'ResultText'))) for p in gp(gs(w),'player_array'))


def corrections(offset):
    with log.open('rb') as f:
        f.seek(offset)
        return f.read().count(b'Server: Error for')


async def forced_rules(server,client):
    """Direct calls and placements isolate rules. These do not count as natural play."""
    mode=gm()
    a=copy_of(server,mypawn(client))
    b=mypawn(server)
    r,other=gsv('Rags')
    u0,u1=gsv('Bulls')
    now=lambda:gs().get_server_world_time_seconds()
    def invoke(name,*args):return mode.call_method(name,args)
    invoke('DevRules',0,a,now()+100.)
    place(client,-80,0,0)
    await until(lambda:gp(a,'RagIndex')==0)
    await refused(client)
    start=gp(gp(a,'player_state'),'Points')
    await asyncio.sleep(1.2)
    assert gp(gp(a,'player_state'),'Points')>start and gp(r,'Wanted')>=3
    fast=gp(mode,'HolderSpeedScale')
    assert abs(gp(a,'SpeedScale')-fast)<.001
    assert abs(mypawn(client).character_movement.max_walk_speed-600*fast)<1
    # Synthetic one-frame chase with reversed roster. Earliest contact must win.
    module=gp(mode,'Steal')
    def offer(candidate,t):
        invoke('DevRules',1,candidate,now()+.35)
        module.call_method('Consider',(candidate,a,t,400.,V(100,0,0)))
    if RRR_COUNT>=3:
        c=next(x for x in chars(server,'BP_RRR_Ball') if x not in (a,b))
        t=now()
        for order in ((b,c),(c,b)):
            module.call_method('ResetChoice',(t,))
            for candidate in order: offer(candidate,t-(.03 if candidate==c else .01))
            assert gp(module,'Winner')==c
        for x in (b,c):invoke('DevRules',1,x,0.)
    invoke('DevRules',2,a,now()+3)
    module.call_method('ResetChoice',(now(),))
    offer(b,now())
    assert gp(module,'Ties')==0
    invoke('DevRules',1,b,0.)
    invoke('DevRules',2,a,0.)
    # Straight charge from the south west through the small south-west bale.
    invoke('DevRules',3,a,0.)

    invoke('LockBull',u0)
    assert gp(u0,'Crash') and gp(u0,'Destination').x < -645
    invoke('RestBull',u0,6,now()+1.5)
    await until(lambda:all(gp(gp(gs(w),'Bulls')[0],'Phase')==6 for w in worlds()))
    invoke('DevRules',0,a,now()+100.)
    invoke('DevRules',4,a,0.)
    start=gp(gp(a,'player_state'),'Points')
    await asyncio.sleep(.12)  # Snapshot the live beneficiary before the forced hit.
    start=gp(gp(a,'player_state'),'Points')
    invoke('Gore',b,u0)
    assert gp(gp(a,'player_state'),'Points')==start+gp(mode,'LurePay')
    invoke('Gore',a,u0)
    assert gp(a,'RagIndex')==-1 and gp(r,'Holder') is None and gp(a,'GoredUntil')>now()
    await until(lambda:gp(mypawn(client),'BoostMode')==1 and gp(mypawn(client),'RagIndex')==-1)
    await key(client,['LeftShift','W','SpaceBar'],.25)
    assert gp(a,'RagIndex')==-1
    await until(lambda:gp(a,'GoredUntil')==0,4)
    invoke('DropRag',r,V(1390,0,2027))
    assert abs(gp(r,'GroundSpot').x-1100)<1
    place(client,1100,0,0)
    await until(lambda:gp(a,'RagIndex')==0)
    # Force a two-prize fixture and a clock cut while leaving scoring on.
    await asyncio.sleep(1.35)  # Give the first holder a real WANTED lead before the forced merge.
    invoke('DevRules',5,b,0.)




    assert gp(a,'RagIndex')==0 and gp(b,'RagIndex')==1
    while gsv('TimeLeft')>10:gp(mode,'Timer').call_method('ClockStep')
    await until(lambda:all(gp(gs(w),'bLastRag')==True for w in worlds()))
    assert gp(other,'bRetired') and gp(b,'RagIndex')==-1 and gp(a,'RagIndex')==0
    assert all(gp(x,'Rag')==r for x in (u0,u1))
    if RRR_COUNT==2:await shot(client,'forced-merge-'+str(RRR_LAG))
    await until(lambda:gsv('Phase')==2,14)
    mode.call_method('NewRound')
    mode.call_method('DevRelease')
    await until(lambda:gsv('Phase')==1,35)
    assert len(gsv('Bulls'))==len(gsv('Rags'))==2 and not gsv('bLastRag')
    assert all(gp(x,'RagIndex')==-1 for x in chars(server,'BP_RRR_Ball'))
    return 'forced rules and rematch passed'


async def roster_test(server):
    G=u.GameplayStatics
    await until(lambda:len(standings(server))==12,12)
    assert gp(gm(),'RagCount')==2 and gp(gm(),'RingRadius')==1800
    actors=chars(server,'BP_RRR_Ball')
    assert len(actors)==12 and len(set(index(x) for x in actors))==12
    for i,r in enumerate(gsv('Rags')):
        gm().call_method('SetHolder',(r,actors[i]))
        assert gp(actors[i],'RagIndex')==i
    await asyncio.sleep(.6)
    for w in worlds():
        assert len(standings(w))==12
        assert len(gp(gs(w),'Rags'))==2
    assert len(gsv('Bulls'))==2
    return '12 seats, two rags'


async def threshold_test(server,extra):
    assert gp(gm(),'RagCount')==2
    u.GameplayStatics.remove_player(extra,True)
    await until(lambda:len(standings(server))==6)
    assert gp(gm(),'RagCount')==2
    gm().call_method('FinishMinigame')
    await asyncio.sleep(.7)
    gm().call_method('NewRound')
    gm().call_method('DevRelease')
    await until(lambda:gsv('Phase')==0,10)
    await asyncio.sleep(.8)
    spots=[x.get_actor_location() for x in chars(server,'BP_RRR_Ball')]
    assert len(spots)==6 and all(abs(math.hypot(x.x,x.y)-1200)<5 for x in spots),str(spots)
    assert len({(round(x.x),round(x.y)) for x in spots})==6
    await until(lambda:gsv('Phase')==1,30)
    assert gp(gm(),'RagCount')==1 and gp(gm(),'RingRadius')==1400
    return 'seven seats, two rags, then six distinct spawns and one rag'


async def piece_test(server,client):
    b=copy_of(server,mypawn(client))
    controller=b.get_controller()
    await asyncio.sleep(.6)
    mark=log.stat().st_size
    for scale in (.5,1.5,1.):
        b.call_method('SetSpeedScale',(scale,))
        await key(client,['W'],.5)
        await until(lambda:all(abs(x.character_movement.max_walk_speed-600*scale)<1 for x in (b,mypawn(client))))
    scale_errors=corrections(mark)
    b.call_method('SetBoostMode',(2,'TEST'))
    await until(lambda:gp(mypawn(client),'BoostMode')==2)
    last=gp(controller,'LastBoostTime')
    until_hit=gp(b,'BoostHitUntil')
    await key(client,['LeftShift'])
    await until(lambda:gp(controller,'LastBoostTime')>last)
    spent=gp(controller,'LastBoostTime')
    await key(client,['LeftShift'])
    await asyncio.sleep(.45)
    assert gp(controller,'LastBoostTime')==spent and gp(b,'BoostHitUntil')==until_hit
    b.call_method('SetBoostMode',(0,''))
    return 'client scale and replacement cooldown',scale_errors


async def travel_to_ring(mode):
    """Lobby menu selection. Force board opening rolls and end the board round early."""
    assert RRR_COUNT==2
    G=u.GameplayStatics
    w=srv()
    pc=G.get_player_controller(w,0)
    pc.call_method('ToggleHostMenu')
    menu=gp(pc,'HostMenu')
    menu.call_method('ChooseMode',(1 if mode=='showdown' else 3,))
    menu.call_method('EnterRules')
    menu.call_method('OpenShelf')
    target='/Game/BallMania/Minigames/RedRagRodeo/RedRagRodeo'
    gi=G.get_game_instance(w)
    for i,game in enumerate(list(gp(menu,'FilteredGames'))):
        if i and not i%2:menu.call_method('CyclePage',(1,))
        if gp(game,'MapPath')!=target:menu.call_method('PickGame',(3*(i%2),))
    assert [gp(x,'MapPath') for x in gp(gi,'All') if x not in gp(gi,'Excluded')]==[target]
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')
    if mode=='board':
        await until(lambda:len(worlds())==2 and all('Board_' in x.get_name() and gs(x) for x in worlds()),45)
        await roll_for_order()
        gm().call_method('ClearTurnTimers')
        gm().call_method('EndBoardRound')
    await until(lambda:len(worlds())==2 and all(x.get_name().endswith('RedRagRodeo') and mypawn(x) for x in worlds()),50)
    await asyncio.sleep(.8)


async def travel_back(mode,server,client):
    gp(gm(),'Score').call_method('AddScore',(mypawn(server).get_controller(),10))
    ids=[index(mypawn(w)) for w in (server,client)]
    gm().call_method('FinishMinigame')
    await asyncio.sleep(.8)
    assert standings(server)==standings(client)
    if mode=='showdown':
        assert [gp(gp(mypawn(w),'player_state'),'MatchPoints') for w in (server,client)]==[10,7]
    else:
        await until(lambda:len(worlds())==2 and all('Board_' in x.get_name() and gs(x) for x in worlds()),45)
        await asyncio.sleep(3)
        assert all(gp(gs(w),'BoardRound')==2 and [gp(p,'BallIndex') for p in gp(gs(w),'Order')]==ids for w in worlds())
    return mode+' forced result passed'


async def leave_test(server):
    G=u.GameplayStatics
    extra=G.create_player(server,-1,True)
    await until(lambda:len(standings(server))==RRR_COUNT+1)
    ball=extra.get_controlled_pawn()
    r=gsv('Rags')[0]
    gm().call_method('SetHolder',(r,ball))
    p=ball.get_actor_location()
    G.remove_player(extra,True)
    await until(lambda:len(standings(server))==RRR_COUNT and gp(r,'Holder') is None)
    spot=gp(r,'GroundSpot')
    assert math.hypot(p.x-spot.x,p.y-spot.y)<150,(str(p),str(spot))
    return 'forced local holder exit'


async def lazy_round(mode,server,client):
    # Client follows one deliberately weak policy. Host pursues the rag.
    G=u.GameplayStatics
    lazy,active=(server,client) if globals().get("RRR_REVERSE",False) else (client,server)
    challenger=G.get_player_controller(lazy,0)
    driver=G.get_player_controller(active,0)
    if mode in ('fence','bale'):
        gm().call_method('SetHolder',(gsv('Rags')[0],copy_of(server,mypawn(lazy))))
        place(lazy,1280 if mode=='fence' else 775,0 if mode=='fence' else 566,90)
    t0=time.monotonic()
    lost=False
    while gsv('Phase')==1:
        t=time.monotonic()-t0
        r=gsv('Rags')[0]
        h=gp(r,'Holder')
        dest=h.get_actor_location() if h else gp(r,'GroundSpot')
        pos=copy_of(server,mypawn(active)).get_actor_location()
        if mode=='bale' and h and h!=copy_of(server,mypawn(active)):
            # Cut across the inside of the orbit, ahead of its current tangent.
            theta=math.atan2(dest.y-566,dest.x-566)+.65
            dest=V(566+184*math.cos(theta),566+184*math.sin(theta),2027)
        yaw=math.degrees(math.atan2(dest.y-pos.y,dest.x-pos.x))
        driver.set_control_rotation(u.Rotator(pitch=-18,yaw=yaw if h!=copy_of(server,mypawn(active)) else t*80))
        kick(active,['W','LeftShift'] if h and h!=copy_of(server,mypawn(active)) and math.hypot(dest.x-pos.x,dest.y-pos.y)<400 else ['W'],.18)
        if mode=='boost': kick(lazy,['LeftShift'],.18)
        if mode in ('wander','fence','bale'):
            q=mypawn(lazy).get_actor_location()
            x,y,rad=(566,566,240) if mode=='bale' else (0,0,1280)
            offset=math.degrees(math.atan2(q.y-y,q.x-x))
            turn=offset+90+max(-50,min(50,(math.hypot(q.x-x,q.y-y)-rad)*.4))
            challenger.set_control_rotation(u.Rotator(pitch=-18,yaw=t*63 if mode=='wander' else turn))
            kick(lazy,['W'],.18)
        if gp(copy_of(server,mypawn(lazy)),'RagIndex')<0:lost=True
        await asyncio.sleep(.21)
    rows=standings(server)
    mine=next(x for x in rows if x[0]==index(mypawn(lazy)))
    if mode=='still':assert mine[1]==0 and mine[2]>1,rows
    if mode in ('wander','boost'):assert mine[2]>1,rows
    if mode in ('fence','bale'):assert lost,rows
    return mode,rows


async def active_round(server,client):
    G=u.GameplayStatics
    start=time.monotonic()
    last={}
    counts={'take':0,'steal':0,'gore':0}
    gored={}
    motion={}
    while gsv('Phase')==1 and time.monotonic()-start<90:
        # Sample host transitions per pawn. More than one action can share a frame.
        for pawn in chars(server,'BP_RRR_Ball'):
            tag=pawn.get_name()
            pc=pawn.get_controller()
            if not pc:continue
            fields={'boost':gp(pc,'LastBoostTime'),'launch':gp(pawn,'LchNextId'),
                    'ack':gp(pawn,'LchAcks'),'cap':gp(pawn,'SpeedScale'),
                    'sent':gp(pawn,'MotionId'),'gore':gp(pawn,'GoredUntil'),
                    'rag':gp(pawn,'RagIndex'),'immune':gp(pawn,'StealImmuneUntil')}
            for action,value in fields.items():
                if motion.get((tag,action))!=value:
                    u.log('RRRTRACE|%s|%s|%s id=%s t=%.3f v=%s p=%s age=%s' %
                          (tag,action,value,index(pawn),gs(server).get_server_world_time_seconds(),
                           pawn.get_velocity(),pawn.get_actor_location(),gp(pawn,'BmpAge')))
                    motion[tag,action]=value
        seats=[(w,i) for w in worlds() for i in range(G.get_num_local_player_controllers(w))]
        for w,i in seats:
            b=G.get_player_pawn(w,i)
            if not b: continue
            at=b.get_actor_location()
            pid=index(b)
            h=gp(b,'RagIndex')
            if h>=0 and last.get(pid,-1)<0:
                counts['steal' if gp(b,'StealImmuneUntil')>gs(w).get_server_world_time_seconds() else 'take']+=1
            last[pid]=h
            gore=gp(b,'GoredUntil')
            if gore>gored.get(pid,0):counts['gore']+=1
            gored[pid]=gore
            if gore>gs(w).get_server_world_time_seconds():continue
            live=[r for r in gp(gs(w),'Rags') if r and not gp(r,'bRetired')]
            if not live:continue
            def dest(r):
                owner=gp(r,'Holder')
                return owner.get_actor_location() if owner else gp(r,'GroundSpot')
            def radius(p):return math.hypot(p.x-at.x,p.y-at.y)
            keys=['W']
            if h>=0:
                # Draw the bull across a diagonal bale and turn at lock.
                bull=next((x for x in gp(gs(w),'Bulls') if x and gp(gp(x,'Rag'),'Holder')==b),None)
                if not bull:continue
                pos=bull.get_actor_location()
                hay=[(x,y) for x in (-566,566) for y in (-566,566)]
                if len(seats)>=7:hay=[(1100*math.cos(math.radians(z)),1100*math.sin(math.radians(z))) for z in range(30,360,60)]
                x,y=min(hay,key=lambda q:math.hypot(q[0]-at.x,q[1]-at.y))
                pack=[other.get_actor_location() for other in chars(w,'BP_RRR_Ball') if other!=b]
                if pack and gp(bull,'Phase')==2:
                    x=sum(p.x for p in pack)/len(pack)
                    y=sum(p.y for p in pack)/len(pack)
                theta=math.atan2(y-pos.y,x-pos.x)
                yaw=math.degrees(math.atan2(y+230*math.sin(theta)-at.y,x+230*math.cos(theta)-at.x))
                if gp(bull,'Phase') in (3,4):yaw=math.degrees(theta)+90
                if math.hypot(at.x,at.y)>1150:yaw=math.degrees(math.atan2(-at.y,-at.x))
                if math.hypot(x-at.x,y-at.y)<170:keys.append('SpaceBar')
            else:
                prize=min(live,key=lambda r:radius(dest(r)))
                target=dest(prize)
                yaw=math.degrees(math.atan2(target.y-at.y,target.x-at.x))
                if gp(prize,'Holder') and radius(target)<425:keys.append('LeftShift')
            controller=G.get_player_controller(w,i)
            controller.set_control_rotation(u.Rotator(pitch=-20,yaw=yaw))
            if i==0:
                if 'LeftShift' in keys and gp(controller,'bCanBoost'):
                    u.log('RRRTRACE|%s|request|yaw=%.1f' % (copy_of(server,b).get_name(),yaw))
                kick(w,keys,.135)
            else:
                b.add_movement_input(V(math.cos(math.radians(yaw)),math.sin(math.radians(yaw)),0),1.,False)
                if 'LeftShift' in keys and gp(controller,'bCanBoost'):controller.call_method('TryBoost')
                if 'SpaceBar' in keys:b.jump()
        await asyncio.sleep(.15)
    await asyncio.sleep(.75)
    rows=standings(server)
    assert all(standings(w)==rows for w in worlds()),rows
    assert all(counts.values()),counts
    return counts,rows


async def rodeo():
    assert not worlds() and 2<=RRR_COUNT<=3
    scenario=globals().get('RRR_MODE','round')
    trip=scenario in ('board','showdown')
    origin='/Game/BallMania/Lobby/Lobby' if trip else '/Game/BallMania/Minigames/RedRagRodeo/RedRagRodeo'
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]==origin
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    old={k:gp(settings,k) for k in ('play_number_of_clients','play_net_mode','run_under_one_process')}
    try:
        assert await start_pie(RRR_COUNT)
        if trip:await travel_to_ring(scenario)
        assert 'RedRagRodeo' in gm().get_class().get_name()
        server=srv()
        client=next(w for w in worlds() if w!=server)
        if scenario in ('pack','four'):
            total=8 if scenario=='pack' else 4
            peers=worlds()
            for j in range(total-RRR_COUNT):u.GameplayStatics.create_player(peers[j%RRR_COUNT],-1,True)
            await until(lambda:len(standings(server))==total,12)
        if scenario=='threshold':
            others=[x for x in worlds() if x!=server]
            for w in [others[0],others[1],others[0]]:u.GameplayStatics.create_player(w,-1,True)
            extra=u.GameplayStatics.create_player(server,-1,True)
            await until(lambda:len(standings(server))==7,12)
        if scenario=='roster':
            peers=worlds()
            assert RRR_COUNT==3
            for i in range(9):u.GameplayStatics.create_player(peers[i%3],-1,True)
            await until(lambda:len(standings(server))==12,12)
        set_lag(RRR_LAG,scenario!="capture")
        gm().call_method('DevRelease')
        if gsv('LobbyOpen'):gm().call_method('StartMatch')
        await until(lambda:gsv('Phase')==1,55)
        if trip:return await travel_back(scenario,server,client)
        if scenario in ('pack','active','four'):return await active_round(server,client)
        if scenario=='leave':return await leave_test(server)
        if scenario in ('still','wander','boost','fence','bale'):return await lazy_round(scenario,server,client)
        if scenario=='rules':return await forced_rules(server,client)
        if scenario=='threshold':return await threshold_test(server,extra)
        if scenario=='roster':return await roster_test(server)
        if scenario=='piece':return await piece_test(server,client)
        if scenario=='buzzer':
            # Forced unopposed holder. Leave the normal round clock running.
            a=copy_of(server,mypawn(client))
            mode=gm()
            mode.call_method('SetHolder',(gsv('Rags')[0],a))
            mode.call_method('DevRules',(0,a,gs().get_server_world_time_seconds()+100.))
            await until(lambda:gsv('bLastRag'),62)
            mode.call_method('DevRules',(0,a,gs().get_server_world_time_seconds()+100.))
            await until(lambda:gsv('Phase')==2,28)
            await asyncio.sleep(.65)
            rows=standings(server)
            assert gp(mode,'Paid')==75 and gp(gp(a,'player_state'),'Points')==75,rows
            assert all(standings(w)==rows for w in worlds())
            return rows
        place(server,-190,0,0)
        place(client,-550,0,0)
        await key(server,['W'],.34)
        await refused(server)
        if scenario=='capture':await shot(server,'host-'+str(RRR_LAG))
        place(client,-320,0,0)
        await asyncio.sleep(.5)
        cb=copy_of(server,mypawn(client))
        score=gp(gp(cb,'player_state'),'Points')
        wanted=gp(gsv('Rags')[0],'Wanted')
        mark=log.stat().st_size
        await key(client,['W','LeftShift'],.22)
        await until(lambda:gp(cb,'RagIndex')==0,2)
        assert gp(gp(cb,'player_state'),'Points')>=score+wanted
        assert gp(cb,'StealImmuneUntil')>gs().get_server_world_time_seconds()
        await refused(client)
        steal_errors=corrections(mark)
        if scenario=='capture':
            await shot(client,'client-'+str(RRR_LAG))
            await until(lambda:gp(gsv('Bulls')[0],'Phase')==2,10)
            u.GameplayStatics.get_player_controller(client,0).set_control_rotation(u.Rotator(pitch=-18,yaw=-90))
            await asyncio.sleep(.7)
            await shot(client,'paw-'+str(RRR_LAG))
        errors=[]
        clients_seen=set()
        await until(lambda:gp(gsv('Bulls')[0],'Phase')==3,13)
        mark=log.stat().st_size
        await until(lambda:gp(gsv('Bulls')[0],'Phase')==4)
        while gp(gsv('Bulls')[0],'Phase')==4:
            for w in worlds():
                bull=gp(gs(w),'Bulls')[0]
                if gp(bull,'Phase')!=4: continue
                clients_seen.add(w)
                a,b=gp(bull,'From'),gp(bull,'To')
                t=gs(w).get_server_world_time_seconds()-gp(bull,'PhaseStart')
                length=math.hypot(b.x-a.x,b.y-a.y)
                f=min(1,max(0,t*1500/max(length,.001)))
                p=bull.get_actor_location()
                errors.append(math.hypot(p.x-a.x-(b.x-a.x)*f,p.y-a.y-(b.y-a.y)*f))
            await asyncio.sleep(.015)
        await asyncio.sleep(.7)
        assert len(clients_seen)==RRR_COUNT and errors and max(errors)<=30,errors
        assert gp(cb,'RagIndex')==-1 and gp(cb,'GoredUntil')>0,(gp(cb,'RagIndex'),gp(cb,'GoredUntil'))
        gore_errors=corrections(mark)
        if scenario in ('capture','launch'):
            while gsv('TimeLeft')>10: gp(gm(),'Timer').call_method('ClockStep')
        await until(lambda:all(gp(gs(w),'bLastRag')==True for w in worlds()),65)
        await until(lambda:gsv('Phase')==2,24)
        await asyncio.sleep(.65)
        assert all(standings(w)==standings(server) for w in worlds())
        for _,points,place_no,label in standings(server):
            assert place_no==1+sum(v[1]>points for v in standings(server)) and label==str(points)+' points'
        if scenario=='capture':await asyncio.sleep(2.6)
        if scenario=='capture':await shot(client,'results-'+str(RRR_LAG))
        if scenario!='capture':assert steal_errors==gore_errors==0,(steal_errors,gore_errors)
        return standings(server),max(errors),steal_errors,gore_errors
    finally:
        if worlds(): stop_pie(old['play_number_of_clients'])
        for k,v in old.items(): settings.set_editor_property(k,v)


await rodeo()


