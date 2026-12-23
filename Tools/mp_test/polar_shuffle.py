"""Run await scenario(client, mode) inside a running PolarShuffle PIE round.
Use a fresh round per fixture. Positions and constant wind are forced, movement uses IA_Move.
scenario() uses existing PIE. run() owns its own PIE session. Run once with no lag and again with 150 ms each way.
"""
import asyncio
import base64
import json
import re
import math
from pathlib import Path
import time
import unreal as u

G=u.GameplayStatics

def prop(obj,key):
    return obj.get_editor_property(key)

def pid(b):
    return prop(prop(b,'player_state'),'BallIndex')

def replica(w,i):
    return next(b for b in G.get_all_actors_of_class(w,u.Character)
                if prop(b,'player_state') and pid(b)==i)

def score(w,i):
    return next(prop(p,'Points') for p in prop(G.get_game_state(w),'player_array') if prop(p,'BallIndex')==i)

async def wait(predicate,seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if predicate(): return
        await asyncio.sleep(.016)
    raise AssertionError(predicate)

async def drive(w,seconds):
    await call_tool('InputToolset.InputToolset.ApplyInput',request={
        'entries':[{'key':{'keyName':'W'},'value':{'x':1,'y':0,'z':0}}],
        'durationSeconds':seconds,'world':{'refPath':w.get_path_name()}})

def speed(b):
    v=b.get_velocity()
    return math.hypot(v.x,v.y)

async def scenario(client,mode='stop',evidence=None):
    worlds=list(u.EditorLevelLibrary.get_pie_worlds(False))
    host=next(w for w in worlds if G.get_game_mode(w))
    assert 2<=len(worlds)<=4 and client in worlds and host!=client
    assert all('PolarShuffle' in w.get_path_name() and prop(G.get_game_state(w),'Phase')==1 for w in worlds)
    assert mode in ('stop','wind','sea','takeout','struck','snow','break','idle','safe','five','wander','steer','reset','cutoff','short','zero','glance','lip','over')
    gs=G.get_game_state(host)
    start=prop(gs,'Epoch')
    def elapsed(): return G.get_time_seconds(host)-start
    if mode in ('break','cutoff','short'):
        at={'break':43.8,'cutoff':73.6,'short':47}[mode]
        await wait(lambda:elapsed()>=at,90)
    else: assert elapsed()<7,'start at release'
    if mode=='wind': gs.call_method('DevWind')
    def arrange(w,x,y):
        b=G.get_player_pawn(w,0)
        for a in {b,replica(host,pid(b))}:
            a.character_movement.stop_movement_immediately()
            a.set_actor_location(u.Vector(x,y,2027),False,True)
        G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
        return pid(b)
    attacker=host if mode=='struck' else client
    victim=client if attacker==host else host
    pair=mode in ('takeout','struck','snow','glance')
    others=[G.get_player_pawn(w,0).get_actor_location().y for w in worlds if w!=attacker and (not pair or w!=victim)]
    lane=max(range(-1300,1301,260),key=lambda y:min([abs(y-other) for other in others] or [1000]))
    i=arrange(attacker,{'break':3400,'cutoff':2200,'short':2850,'zero':480,'reset':2200,'lip':3615,'over':3640}.get(mode,1000 if pair and mode!='snow' else -1800),lane)
    if pair: j=arrange(victim,-1000 if mode=='snow' else 2100,lane+(39 if mode=='glance' else 0))
    initial=score(host,i)
    await asyncio.sleep(.45)
    path=max((Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Logs').glob('BallMania*.log'),key=lambda p:p.stat().st_mtime)
    offset=path.stat().st_size
    b=G.get_player_pawn(attacker,0)
    h=replica(host,i)
    report={'mode':mode,'forced':'start positions + wind','initial':initial}
    try:
        if mode in ('break','sea','over'):
            if mode=='sea': await drive(attacker,3.6)
            await wait(lambda:G.get_player_pawn(attacker,0)!=b,11)
            assert score(host,i)==initial
        elif mode=='cutoff':
            await finish()
            assert score(host,i)==initial
        elif mode in ('short','zero','reset','lip'):
            await wait(lambda:prop(b,'StillFrac')>.25,1.6)
            if mode=='reset':
                for body in {h,b}: body.launch_character(u.Vector(160,0,0),True,True)
                await wait(lambda:prop(h,'StillFrac')==0,1)
                assert score(host,i)==initial
            await wait(lambda:G.get_player_pawn(attacker,0)!=b,5)
            pay={'short':5,'reset':2,'zero':0,'lip':5}[mode]
            await wait(lambda:all(score(w,i)==initial+pay for w in worlds),2)
        elif mode in ('idle','wander'):
            if mode=='wander':
                for _ in range(5):
                    await drive(client,.38)
                    await asyncio.sleep(1.8)
            else: await asyncio.sleep(10)
            assert score(host,i)==initial
        elif pair:
            if mode!='snow':
                # Forced fixture. Sliding client is already past the line and cannot steer.
                for a in {b,h}: a.launch_character(u.Vector(950,0,0),True,True)
            else: await drive(attacker,2.3)
            await wait(lambda:speed(replica(host,j))>200,3)
            if mode=='glance':
                assert score(host,i)==initial and prop(h,'HitCount')==0
            elif mode!='snow':
                await wait(lambda:all(score(w,i)==initial+2 for w in worlds),1)
                assert speed(h)<100
        else:
            target={'wind':900,'safe':600,'five':976}.get(mode,800)
            await drive(attacker,math.sqrt((target**2+280*1800)/216000))
            await wait(lambda:b.get_actor_location().x>=0,6)
            report['entry']=speed(b)
            if mode=='steer':
                await call_tool('InputToolset.InputToolset.ApplyInput',request={
                    'entries':[{'key':{'keyName':'D'},'value':{'x':1,'y':0,'z':0}}],
                    'durationSeconds':1.5,'world':{'refPath':client.get_path_name()}})
            await wait(lambda:max(speed(h),speed(b))<5,10)
            a,c=h.get_actor_location(),b.get_actor_location()
            delta=math.hypot(a.x-c.x,a.y-c.y)
            report.update(host=a.x,owner=c.x,delta=delta,curve=c.y-lane)
            assert delta<=100,'kill criterion'
            assert delta<=30
            if mode=='stop': assert abs(c.x-2286)<100
            if mode=='steer': assert abs(c.y-lane)<10
            if mode=='wind': assert 10<c.y-lane<400
            await wait(lambda:min(prop(o,'StillFrac') for o in (h,b))>.6,2)
            pay={'safe':1,'wind':3,'five':5}.get(mode,2)
            await wait(lambda:all(score(w,i)==initial+pay for w in worlds),3)
            await wait(lambda:G.get_player_pawn(attacker,0)!=b,2)
            assert abs(G.get_player_pawn(attacker,0).get_actor_location().x+1800)<100
    finally:
        await asyncio.sleep(.4)
        with path.open('rb') as f:
            f.seek(offset)
            report['corrections']=f.read().count(b'Server: Error for')
        print(report)
        if evidence: (evidence/'fixture.json').write_text(__import__('json').dumps(report,indent=2))
    assert report['corrections']<=(2 if mode=='break' else 0)
    return report

async def finish():
    worlds=list(u.EditorLevelLibrary.get_pie_worlds(False))
    await wait(lambda:all(prop(G.get_game_state(w),'Phase')==2 for w in worlds),80)
    await asyncio.sleep(.8)
    def results(w):
        return sorted((prop(p,'BallIndex'),prop(p,'Points'),prop(p,'Placement'),str(prop(p,'ResultText')))
                      for p in prop(G.get_game_state(w),'player_array'))
    assert all(results(w)==results(worlds[0]) for w in worlds)
    return results(worlds[0])

async def capture(w,folder,label):
    result=await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
        world={'refPath':w.get_path_name()},maxResolution=1600)
    (folder/(label+'.png')).write_bytes(base64.b64decode(result['image']['data']))

def scenery(w):
    """What is shown of the dressed map (tag PShE_Env), and how each flag blows."""
    out=[]
    for a in G.get_all_actors_with_tag(w,'PShE_Env'):
        p,r=a.get_actor_location(),a.get_actor_rotation()
        out.append((a.get_name(),bool(prop(a,'hidden')),a.static_mesh_component.is_visible(),round(p.x),round(p.y),r.pitch<-40,r.yaw>0 if a.actor_has_tag('PSh_Flag') else round(r.yaw)))   # the flutter itself is a few degrees out
    assert len(out)>150
    return sorted(out)

def hunt_aim(w,b,t):
    """Aim a normal roll at a rival seen on this player's own screen. None when no rival can be reached in time.
    Same sums a player does by eye: where will it stop, will it still be there when I arrive."""
    gs=G.get_game_state(w)
    edge=3600 if t<42 else 3200
    p=b.get_actor_location()
    drift=.5*prop(gs,'WindNow')*prop(gs,'WindGain')*400
    best=None
    for q in stones(w):
        c=prop(q,'Home')
        if prop(q,'OwnerIndex')==pid(b) or (t+4.2>=45 and c.x>3200): continue
        go=math.sqrt(450**2+280*(c.x-65))
        if go>1130: continue
        ice=(go-450)/140
        x,y=c.x,c.y
        if not best or x>best[0]: best=(x,y-drift*ice*ice,go)
    for q in G.get_all_actors_of_class(w,u.Character):
        if q==b or not prop(q,'player_state'): continue
        c,v=q.get_actor_location(),q.get_velocity()
        s=math.hypot(v.x,v.y)
        if c.x<0 or c.z<2000: continue
        x,y=c.x+v.x*s/280,c.y+v.y*s/280+drift*(max(0,s-200)/140)**2
        if not 750<x<edge: continue
        go=min(1130,math.sqrt(450**2+280*(x-50)))
        hit=math.sqrt(max(0,go*go-280*(x-50)))
        if hit<330: continue
        ice=(go-hit)/140
        hold=math.sqrt((go*go+280*1800)/216000)   # full stick, let go early, cross the line at 'go'
        arrive=hold+(400*hold-go)/140+ice
        gone=s/140+2-(2*prop(q,'StillFrac'))
        if not max(0,s-190)/140<arrive<gone: continue
        if not best or x>best[0]: best=(x,y-drift*ice*ice,go)
    if not best: return None
    x,y,go=best
    return go,math.degrees(math.atan2(y-p.y,x-p.x))

async def full_round(worlds,host,client,mode,folder):
    """Play the complete clock. Never bypass movement with positions or direct stick calls."""
    gs=G.get_game_state(host)
    start=prop(gs,'Epoch')
    ids={w:pid(G.get_player_pawn(w,0)) for w in worlds}
    last={}
    goes={w:0 for w in worlds}
    hunts={w:0 for w in worlds}
    waiting={}
    seen=set()
    wind=[0.]
    tasks=[]
    def seconds(): return G.get_time_seconds(host)-start
    end=time.monotonic()+145
    seat=None
    if mode=='hold': tasks.append(asyncio.create_task(drive(client,75)))
    agree=[0.]
    differ=None
    look=lambda w:sorted((prop(a,'OwnerIndex'),prop(a,'Home').x,prop(a,'Home').y) for a in stones(w))
    while prop(gs,'Phase')==1:
        assert time.monotonic()<end
        t=seconds()
        same=all(look(w)==look(host) for w in worlds)   # a stone may reach a client one trip late, no more
        if same: differ=None
        else:
            differ=differ or time.monotonic()
            agree.append(time.monotonic()-differ)
        for w in worlds:
            state=G.get_game_state(w)
            if abs(t-round(t))>.42:
                assert abs(prop(gs,'TimeLeft')-prop(state,'TimeLeft'))<=1
            if w==client and mode in ('idle','hold','wander','hide'): continue
            b=G.get_player_pawn(w,0)
            if not b or b==last.get(w) or b.get_actor_location().x>-1600: continue
            if not b.character_movement.is_moving_on_ground(): continue
            found=None
            if mode in ('hunt','rehunt'):
                waiting.setdefault(b,t)
                found=hunt_aim(w,b,t)
                if not found and goes[w]%3!=0 and t-waiting[b]<2.5: continue
            last[w]=b
            goes[w]+=1
            G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19,yaw=found[1] if found else 0))
            hunts[w]+=bool(found)
            target=(900,973,800)[goes[w]%3] if t<45 else (840,910,730)[goes[w]%3]
            if w==client and mode=='safe': target=600 if t<45 else 540
            if found: target=found[0]
            tasks.append(asyncio.create_task(drive(w,math.sqrt((target**2+280*1800)/216000))))
        if mode=='wander' and ('w',int(t)) not in seen:
            seen.add(('w',int(t)))
            G.get_player_controller(client,0).set_control_rotation(u.Rotator(yaw=(int(t)*137)%360))
            tasks.append(asyncio.create_task(drive(client,.72)))
        if mode=='hide' and 'hide' not in seen:
            seen.add('hide')
            G.get_player_controller(client,0).set_control_rotation(u.Rotator(yaw=180))
            tasks.append(asyncio.create_task(drive(client,2)))
        if mode=='churn' and t>8 and 'joined' not in seen:
            seen.add('joined')
            seat=G.create_player(host,-1,True)
            assert seat
        if seat and t>20:
            G.remove_player(seat,True)
            seat=None
            seen.add('left')
        for at in (3,12.8,16,27.8,31,42.8,46,57.8,61,72):
            if t<at or at in seen: continue
            seen.add(at)
            for w in worlds:
                state=G.get_game_state(w)
                assert prop(state,'SheetStage')==(2 if at>45 else 1 if at>42 else 0)
                assert abs(prop(state,'WindNow')-prop(gs,'WindNow'))<.001
                assert prop(G.get_player_controller(w,0),'bIntense')==(at>60)
                floes=G.get_all_actors_with_tag(w,'PSh_Base')
                assert sum(a.get_actor_enable_collision() for a in floes)==int(at<45)
                flags=G.get_all_actors_with_tag(w,'PSh_Flag')
                assert len(flags)==36     # 12 tall, 24 low (12 for each width)
                odd=[(x,y) for x,y in zip(scenery(w),scenery(host)) if x!=y]; assert not odd,(at,len(odd),odd[:3])
                if at in (12.8,27.8,42.8,57.8):
                    assert prop(state,'WindNext')!=prop(state,'WindNow')
                    nxt=prop(state,'WindNext')
                    assert all(abs(nxt)<.01 or f.get_actor_rotation().yaw*nxt>0 for f in flags)
            if at in (16,31,46,61):
                wind.append(prop(gs,'WindNow'))
                assert wind[-1]!=wind[-2]
            if mode=='capture' and at in (3,42.8,46):
                for w,name in ((host,'host'),(client,'client')): await capture(w,folder,name+str(at))
        await asyncio.sleep(.05)
    await asyncio.gather(*tasks)
    result=await finish()
    look=lambda w:sorted((prop(a,'OwnerIndex'),prop(a,'Home').x,prop(a,'Home').y) for a in stones(w))
    final=[look(w) for w in worlds]
    assert all(x==final[0] for x in final),final
    assert agree and max(agree)<=1.2,('stones differed for',agree)
    assert len(wind)==5 and 75<=seconds()<79
    assert all(not prop(G.get_player_controller(w,0),'bIntense') for w in worlds)
    if mode in ('idle','hold','hide'): assert score(host,ids[client])==0
    if mode in ('safe','wander','idle','hold','hide'): assert score(host,ids[host])>score(host,ids[client])
    if mode=='churn': assert 'left' in seen and len(result)==len(worlds)
    if mode=='capture':
        await asyncio.sleep(3)
        await capture(client,folder,'results')
    return dict(results=result,wind=wind,goes=[goes[w] for w in worlds],hunts=[hunts[w] for w in worlds],stones=len(final[0]),longestStoneLag=round(max(agree),2))

async def run(mode='round',count=3,lag=0,warm=False,scalar=None,loss=0):
    """Own one PIE session. Extra bodies are synthetic local seats. No other session is stopped."""
    assert 2<=count<=12 and lag in (0,50,150)
    windows=min(count,4)
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    level=u.get_editor_subsystem(u.LevelEditorSubsystem)
    active=lambda:list(u.EditorLevelLibrary.get_pie_worlds(False))
    original=editor.get_editor_world()
    travel=mode in ('board','showdown')
    origin='/Game/BallMania/Lobby/Lobby.Lobby' if travel else '/Game/BallMania/Minigames/PolarShuffle/PolarShuffle.PolarShuffle'
    assert not active() and original.get_path_name()==origin
    if travel: assert count==2
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=windows,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,run_under_one_process=True,
              client_window_width=620 if windows==4 else 1024,client_window_height=350 if windows==4 else 576)
    previous={k:prop(settings,k) for k in opts}
    saved=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    folder=saved/'new_games/polar-shuffle'/('%s-%d-%d-%d'%(mode,count,lag,time.time_ns()))
    folder.mkdir(parents=True)
    log=max((saved/'Logs').glob('BallMania*.log'),key=lambda p:p.stat().st_mtime)
    offset=log.stat().st_size
    instances=[]
    results=[]
    measured=offset
    try:
        for k,v in opts.items(): settings.set_editor_property(k,v)
        assert not active() and editor.get_editor_world()==original
        level.editor_request_begin_play()
        await wait(lambda:len(active())==windows and all(origin.split('.')[-1] in w.get_path_name() and G.get_game_instance(w) for w in active()),45)
        worlds=active()
        instances=[G.get_game_instance(w) for w in worlds]
        await wait(lambda:all(G.get_game_state(w) and G.get_player_pawn(w,0) for w in worlds),25)
        if travel:
            await enter_game(mode,active)
            worlds=active()
        host=next(w for w in worlds if G.get_game_mode(w))
        client=next(w for w in worlds if w!=host)
        gm=G.get_game_mode(host)
        assert gm.get_class().get_name()=='BP_MG_PolarShuffle_GM_C'
        for i in range(count-windows):
            G.create_player(worlds[i%windows],-1,True)
            await asyncio.sleep(.12)
        for w in worlds: u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag %d'%lag); u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLoss %d'%loss)
        u.SystemLibrary.execute_console_command(host,'Log LogNetPlayerMovement VeryVerbose')
        u.SystemLibrary.execute_console_command(host,'p.NetShowCorrections 1')
        assert len(worlds)==windows
        gs=G.get_game_state(host)
        await wait(lambda:len(prop(gs,'player_array'))==count,10)
        await asyncio.sleep(.6)

        if prop(gs,'LobbyOpen'): gm.call_method('StartMatch')
        for index in range(2 if mode in ('rematch','rehunt') else 1):
            await asyncio.sleep(.7)
            if mode in ('rematch','rehunt'):
                gm.call_method('DevRelease')
            elif prop(gs,'Phase')==0: gm.call_method('StartRound')
            await wait(lambda:all(prop(G.get_game_state(w),'Phase')==1 and G.get_player_pawn(w,0) and prop(G.get_player_pawn(w,0),'player_state') for w in worlds),50)
            if lag: await wait(lambda:prop(replica(host,pid(G.get_player_pawn(client,0))),'player_state').get_ping_in_milliseconds()>=lag*1.4,6)
            assert len(G.get_all_actors_with_tag(host,'PSh_Start'))==12
            assert len(G.get_all_actors_of_class(host,u.Character))==count
            if warm:
                for w in worlds: G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
                await asyncio.gather(*(drive(w,.35) for w in worlds))
                await asyncio.sleep(2.5)
                print('WARM corrections',log.read_bytes()[offset:].count(b'Server: Error for'))
                measured=log.stat().st_size
            if scalar is not None: u.SystemLibrary.execute_console_command(host,'p.NetServerMaxMoveDeltaTimeScalar %s'%scalar)
            if mode.startswith('quit_'):
                # host leaves with stones up and balls rolling: mid-round, in the last second, or on the results
                for n,w in enumerate(worlds): gm.call_method('LeaveStone',(replica(host,pid(G.get_player_pawn(w,0))),1500.+500*n,0.))
                job=asyncio.gather(*(drive(w,2) for w in worlds))
                await wait(lambda:G.get_time_seconds(host)-prop(gs,'Epoch')>={'quit_mid':4,'quit_end':74.2,'quit_done':8}[mode],80)
                if mode=='quit_done': gm.call_method('FinishMinigame'); await asyncio.sleep(2)
                await job
                u.SystemLibrary.execute_console_command(host,'servertravel /Game/BallMania/Lobby/Lobby')
                await wait(lambda:len(active())==windows and all(a.get_name()=='Lobby' and G.get_player_pawn(a,0) for a in active()),45)
                await asyncio.sleep(3)
                results.append('left to lobby')
                continue
            out_folder[0]=folder
            if mode.startswith('stone_'): results.append(await stone_run(worlds,host,mode))
            elif mode in ('hitch','rolls','baseline','leave','dice','threshold','walls','seam','deadline'):
                results.append(await boundary_run(worlds,host,mode))
            elif mode=='wide':
                await asyncio.sleep(2.4)
                locs=[(b.get_actor_location().x,b.get_actor_location().y,b.get_actor_location().z) for b in G.get_all_actors_of_class(host,u.Character)]
                results.append(locs)
                assert len(locs)==count and all(abs(x+1800)<2 and z>2000 for x,y,z in locs),locs
                assert max(y for x,y,z in locs)>1900
            elif mode=='matrix':
                # Force only fixture starts and short rounds. Actual input, scoring and restart.
                guests=[w for w in worlds if w!=host]
                assert len(guests)==3
                roster=lambda:list(prop(gs,'player_array'))
                assert len(roster())==count
                if count==12:
                    ys=[b.get_actor_location().y for b in G.get_all_actors_of_class(host,u.Character)]
                    assert max(ys)-min(ys)>3500,ys
                players=[host,*guests]
                ids=[pid(G.get_player_pawn(w,0)) for w in players]
                for w in players: G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-20))
                await asyncio.gather(drive(host,2.45),drive(guests[0],10),drive(guests[1],2.0))
                await asyncio.sleep(12)
                totals=[score(host,i) for i in ids]
                print('forced short active/hold/safe/idle',totals)
                results.append(totals)
                if count<12:
                    seat=G.create_player(host,-1,True)
                    await wait(lambda:len(roster())==count+1,5)
                    G.remove_player(seat,True)
                    await wait(lambda:len(roster())==count,5)
                gm.call_method('FinishMinigame')
                await wait(lambda:prop(gs,'Phase')==2,6)
                await asyncio.sleep(2)
                gm.call_method('NewRound')
                await asyncio.sleep(1)
                if prop(gs,'Phase')==0: gm.call_method('StartRound')
                await wait(lambda:all(prop(G.get_game_state(w),'Phase')==1 for w in worlds),8)
                assert all(prop(p,'Points')==0 for p in roster()) and prop(gs,'SheetStage')==0
                G.get_player_controller(guests[1],0).set_control_rotation(u.Rotator(yaw=180))
                await asyncio.gather(drive(host,2.32),drive(guests[1],3))
                for angle in (0,135,270,45,180,315):
                    G.get_player_controller(guests[0],0).set_control_rotation(u.Rotator(yaw=angle))
                    await drive(guests[0],.64)
                    await asyncio.sleep(1)
                await asyncio.sleep(6)
                second=[score(host,i) for i in ids]
                print('forced short active/wander/hide/idle',second)
                results.append(second)
                gm.call_method('FinishMinigame')
                await wait(lambda:prop(gs,'Phase')==2,6)
                assert totals[0]>totals[2] and totals[1]==totals[3]==0 and second[0]>second[1] and second[2]==second[3]==0
            elif travel:
                G.get_player_controller(client,0).set_control_rotation(u.Rotator(pitch=-19))
                await drive(client,2.30)
                await wait(lambda:score(host,pid(G.get_player_pawn(client,0)))>0,15)
                gm.call_method('FinishMinigame')
                results.append(await finish())
                if mode=='showdown':
                    assert prop(prop(G.get_player_pawn(client,0),'player_state'),'MatchPoints')==10
                else:
                    await wait(lambda:len(active())==2 and all('Board_' in w.get_name() and G.get_game_state(w) for w in active()),50)
                    await asyncio.sleep(3)
                    orders=[(prop(G.get_game_state(w),'BoardRound'),[prop(p,'BallIndex') for p in prop(G.get_game_state(w),'Order')]) for w in active()]
                    assert orders[0]==orders[1] and orders[0][0]==2
                    results.append(orders)
            elif mode in ('round','capture','hunt','rehunt','rematch','churn','idle','hide','hold','wander','safe'):
                await width_check(worlds,host,count)
                results.append(await full_round(worlds,host,client,mode,folder))
            else: results.append(await scenario(client,mode,folder))
            if mode in ('rematch','rehunt') and index==0:
                if len({row[2] for row in results[-1]['results']})<count:
                    results.append(await roll_to_end(worlds))
                await wait(lambda:prop(gs,'Phase')==0,45)
        (folder/'results.json').write_text(json.dumps(results,indent=2))
    finally:
        if instances and active() and all(G.get_game_instance(w) in instances for w in active()):
            for w in active():
                u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag 0'); u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLoss 0')
                u.SystemLibrary.execute_console_command(w,'Log LogNetPlayerMovement default')
                u.SystemLibrary.execute_console_command(w,'p.NetServerMaxMoveDeltaTimeScalar 1.75')
                u.SystemLibrary.execute_console_command(w,'p.NetShowCorrections 0')
            level.editor_request_end_play()
            await wait(lambda:not active(),15)
        if not active():
            for k,v in previous.items(): settings.set_editor_property(k,v)
        with log.open('rb') as stream:
            stream.seek(offset)
            data=stream.read()
        (folder/'pie.log').write_bytes(data)
        report=movements(data)
        if mode=='seam':
            sea=[line for line in data.splitlines() if b'|sea|' in line and b'FUN|' in line]
            report['seaEvents']=len(sea)
        report['afterWarm']=movements(data[max(0,measured-offset):])['counts']
        report['stoneTakeouts']=sum(b'FUN|' in l and b'|stone|' in l for l in data.splitlines())
        report['takeouts']=sum(b'FUN|' in l and b'|takeout|' in l for l in data.splitlines())
        report.update(mode=mode,warm=warm,scalar=scalar,lag=lag,count=count,measured=mode!='capture',results=results)
        (folder/'movement.json').write_text(json.dumps(report,indent=2))
        print(folder,'corrections incl. forced fixtures',data.count(b'Server: Error for'))
    assert b'Blueprint Runtime Error' not in data and b'PIE: Error:' not in data
    if mode=='seam': assert report['seaEvents']==2
    return results

async def enter_game(mode,active):
    """Forced menu handlers and board turn skip. Uses the actual travel path."""
    target='/Game/BallMania/Minigames/PolarShuffle/PolarShuffle'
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
        await wait(lambda:len(active())==2 and all('Board_' in a.get_name() and G.get_game_state(a) for a in active()),45)
        await asyncio.sleep(2)
        gm,gs=G.get_game_mode(server()),G.get_game_state(server())
        await wait(lambda:prop(gs,'Stage') in (1,13) or (prop(gs,'Stage')==12 and prop(gs,'IntroEnd')>0),30)
        if prop(gs,'Stage')==12: gm.call_method('DevReadyAll')
        await wait(lambda:prop(gs,'Stage') in (1,13),30)
        if prop(gs,'Stage')==13:
            for i,p in enumerate(list(prop(gs,'Order'))): gm.call_method('DevOpening',(p,6-i))
            await wait(lambda:prop(gs,'Stage')==1,30)
        gm.call_method('ClearTurnTimers')
        gm.call_method('EndBoardRound')
    await wait(lambda:len(active())==2 and all(a.get_name().endswith('PolarShuffle') and G.get_player_pawn(a,0) and G.get_game_state(a) for a in active()),45)
    await asyncio.sleep(.8)















def movements(data):
    """Count each logged correction once. Keep raw move lengths for hitch analysis."""
    rows=[]
    counts=dict.fromkeys(('placed','spawn','snow','crossing','ice','break','falls'),0)
    stalls=[]
    longest={'ClientMove':0.,'ServerMove':0.}
    ignored=0
    for n,line in enumerate(data.decode(errors='replace').splitlines(),1):
        if 'ignore error checks' in line: ignored+=1
        if 'DeltaTime ' in line:
            match=re.search(r'(ClientMove|ServerMove) Time .*?DeltaTime ([\d.]+)',line)
            if match:
                dt=float(match[2])
                longest[match[1]]=max(longest[match[1]],dt)
                if dt>=.12499: stalls.append((n,match[1],line.split('Move Time ')[1].split()[0],dt))
        if 'Server: Error for BP_PSh_Ball' not in line: continue
        match=re.search(r'Error for (\S+) at Time=([\d.]+) is ([\d.]+).*?ClientLoc\(X=([-\d.]+).*? Z=([-\d.]+)\) ServerLoc\(X=([-\d.]+).*? Z=([-\d.]+)\)',line)
        if not match: raise ValueError(line)
        stamp,error,x,z,sx,sz=map(float,match.groups()[1:])
        if max(z,sz)>2500 or error>800: kind='placed'   # moved by the round (finish, respawn), not rolling
        elif abs(x+1800)<2 and abs(sx+1800)<2: kind='spawn'
        elif min(x,sx)>=3200 and max(z,sz)>=2020 and min(z,sz)<2020: kind='break'
        elif min(z,sz)<2020: kind='falls'
        elif min(x,sx)<0<=max(x,sx): kind='crossing'
        elif x<0: kind='snow'
        else: kind='ice'
        counts[kind]+=1
        rows.append(dict(line=n,ball=match[1],time=stamp,cm=error,vertical=abs(z-sz),category=kind))
    incidents=[]
    recent={}
    for r in rows:
        if r['category']=='placed': continue
        if r['ball'] not in recent or r['time']-recent[r['ball']]>.5 or r['time']<recent[r['ball']]: incidents.append(r)
        recent[r['ball']]=r['time']
    return dict(counts=counts,incidents=incidents,peak=max((r['cm'] for r in rows if r['category']!='placed'),default=0),ignored=ignored,maxDelta=longest,longMoves=stalls,rows=rows)

async def roll_to_end(worlds):
    def state(w): return G.get_game_state(w)
    def order(w): return [prop(p,'BallIndex') for p in prop(state(w),'FinalOrder')]
    end=time.monotonic()+55
    threw=False
    while time.monotonic()<end:
        if all(prop(state(w),'RollOffState') in (0,5) and order(w) for w in worlds):
            assert threw and all(order(w)==order(worlds[0]) for w in worlds)
            return order(worlds[0])
        for w in worlds:
            pc=G.get_player_controller(w,0)
            if prop(state(w),'RollOffState')==2 and prop(prop(pc,'player_state'),'bRollWaiting'):
                pc.call_method('Server_RollOffThrow')
                threw=True
        await asyncio.sleep(.25)
    raise AssertionError('roll-off did not resolve')

async def width_check(worlds,host,n):
    await asyncio.sleep(.65)
    for w in worlds:
        assert len(prop(G.get_game_state(w),'player_array'))==n
        for tag,enabled in [('Extension',n>=7),('NoExtension',n<7)]:
            parts=G.get_all_actors_with_tag(w,tag)
            assert parts and all(prop(a,'hidden')!=enabled for a in parts)
            assert all(a.get_actor_enable_collision()==enabled for a in parts)
        for tag,enabled in [('ExtensionWall',n>=7),('NoExtensionWall',n<7)]:
            walls=G.get_all_actors_with_tag(w,tag)
            assert len(walls)==2 and all(a.get_actor_enable_collision()==enabled for a in walls)
    starts=G.get_all_actors_with_tag(host,'PSh_Start')
    assert abs(max(abs(a.get_actor_location().y) for a in starts)-(1980 if n>=7 else 1430))<2
    bodies=G.get_all_actors_of_class(host,u.Character)
    assert len(bodies)==n and all(b.get_actor_location().z>2000 and abs(b.get_actor_location().y)<(2200 if n>=7 else 1600) for b in bodies)

def stones(w,standing=True):
    got=[a for a in G.get_all_actors_of_class(w,u.load_asset('/Game/BallMania/Minigames/PolarShuffle/BP_PSh_Stone').generated_class())]
    return [a for a in got if prop(a,'Stage')==0] if standing else got

out_folder=[None]
async def stone_run(worlds,host,mode):
    """Stones are placed by the host's own LeaveStone. Sliders make a normal run from the snow with IA_Move."""
    gm,gs=G.get_game_mode(host),G.get_game_state(host)
    guests=[w for w in worlds if w!=host]
    ids={w:pid(G.get_player_pawn(w,0)) for w in worlds}
    elapsed=lambda:G.get_time_seconds(host)-prop(gs,'Epoch')
    def leave(owner,x,y): gm.call_method('LeaveStone',(replica(host,ids[owner]),float(x),float(y)))
    def start(w): return G.get_player_pawn(w,0).get_actor_location()
    async def slide(w,x,hit=450):
        G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
        go=math.sqrt(hit**2+280*(x-65)); far=-start(w).x
        await drive(w,math.sqrt((go**2+280*far)/216000))
    c=guests[0]
    y=start(c).y
    was={w:score(host,ids[w]) for w in worlds}
    out={'mode':mode}
    if mode in ('stone_square','stone_host','stone_glance','stone_own','stone_late'):
        a=host if mode=='stone_host' else c
        owner=a if mode=='stone_own' else (c if a==host else host)
        y=start(a).y
        if mode=='stone_late': await wait(lambda:elapsed()>=70.2,75)
        leave(owner,2100,y+(55 if mode=='stone_glance' else 0))
        await wait(lambda:all(len(stones(w))==1 for w in worlds),2)
        homes=[prop(stones(w)[0],'Home') for w in worlds]
        assert all((h.x,h.y)==(homes[0].x,homes[0].y) for h in homes),'same place on every machine'
        b,h=G.get_player_pawn(a,0),replica(host,ids[a])
        mine=stones(a)[0]
        job=asyncio.create_task(slide(a,2100))
        if mode in ('stone_square','stone_host'):
            await wait(lambda:prop(mine,'ShowAt')>=0,9)
            seen=time.monotonic()
            await wait(lambda:score(a,ids[a])==was[a]+2,2)
            out['payDelay']=time.monotonic()-seen
            assert speed(b)<5,'slider stops in the stone\'s place'
            await asyncio.sleep(.5)
            p,q=b.get_actor_location(),h.get_actor_location()
            out['gap']=math.hypot(p.x-q.x,p.y-q.y)
            assert out['gap']<1 and abs(p.x-2035)<6,(p,q)
            await wait(lambda:all(score(w,ids[a])==was[a]+4 for w in worlds),4)   # its own band 2 as well
            await wait(lambda:all([prop(s,'OwnerIndex') for s in stones(w)]==[ids[a]] for w in worlds),2)
        else:
            await wait(lambda:b.get_actor_location().x>(2180 if mode!='stone_late' else 2000) or elapsed()>76,9)
            assert score(host,ids[a])==was[a] and prop(mine,'ShowAt')<0
            if mode!='stone_late': assert len(stones(host))==1
            if mode=='stone_own':
                await wait(lambda:score(host,ids[a])>was[a],8)
                await asyncio.sleep(.5)
                assert all(len(stones(w))==1 for w in worlds),'old one replaced'
                assert not any(b'|takeout|' in l for l in newlog()[-8:])
        await job
    elif mode=='stone_twin':
        # Two clients, one stone between their lanes, same key press.
        d=guests[1]
        for w,off in ((c,-32),(d,32)):
            for b in {G.get_player_pawn(w,0),replica(host,ids[w])}: b.set_actor_location(u.Vector(-1800,300+off,2027),False,True)
        await asyncio.sleep(.6)
        leave(host,2100,300)
        await wait(lambda:all(len(stones(w))==1 for w in worlds),2)
        await asyncio.gather(slide(c,2100),slide(d,2100))
        await asyncio.sleep(4)
        gains=[score(host,ids[w])-was[w] for w in (c,d)]
        out['gains']=gains
        assert sum(g>=2 for g in gains)>=1
        assert sum(b'|takeout|' in l for l in newlog())==1,'one stone pays once'
    elif mode=='stone_break':
        await wait(lambda:elapsed()>=43,50)
        leave(host,3400,900); leave(c,3000,-900)
        await wait(lambda:elapsed()>=45.4,4)
        for w in worlds:
            state=G.get_game_state(w)
            assert state.call_method('BandAt',(3000.,))==5
        await wait(lambda:all([prop(s,'OwnerIndex') for s in stones(w)]==[ids[c]] for w in worlds),3)
        assert [score(host,ids[w]) for w in worlds]==list(was.values()),'the break pays nobody'
    elif mode=='stone_look':
        # Pictures only: both players' stones as each machine draws them, then the hit frame by frame.
        folder=out_folder[0]
        await asyncio.sleep(1.5)
        leave(host,2100,y); leave(c,1950,y-170)
        await wait(lambda:all(len(stones(w))==2 for w in worlds),2)
        for w in worlds:
            for b in {G.get_player_pawn(w,0),replica(host,ids[w])}: b.set_actor_location(u.Vector(1500,y if w==c else y-330,2027),False,True)
            G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
        await asyncio.sleep(.8)
        for w,name in ((host,'host'),(c,'client')): await capture(w,folder,'stones_'+name)
        mine=next(s for s in stones(c) if prop(s,'OwnerIndex')==ids[host])
        for b in {G.get_player_pawn(c,0),replica(host,ids[c])}: b.launch_character(u.Vector(700,0,0),True,True)
        await wait(lambda:prop(mine,'ShowAt')>=0,4)
        for n in range(4):
            await capture(c,folder,'hit_client%d'%n)
            await capture(host,folder,'hit_host%d'%n)
            await asyncio.sleep(.12)
        await wait(lambda:score(c,ids[c])>=was[c]+2,2)
        G.get_player_controller(c,0).set_control_rotation(u.Rotator(pitch=-19))
        for b in {G.get_player_pawn(c,0),replica(host,ids[c])}: b.set_actor_location(u.Vector(3500,y,2027),False,True)
        await asyncio.sleep(.3)
        gone=G.get_player_pawn(c,0); old=ids[c]
        for b in {gone,replica(host,old)}: b.launch_character(u.Vector(700,0,0),True,True)
        await asyncio.sleep(.7)
        for n in range(8):
            await capture(c,folder,'sea_client%d'%n)
            await capture(host,folder,'sea_host%d'%n)
            await asyncio.sleep(.1)
    elif mode=='stone_splash':
        # One ball goes over the lip while the other player watches from the 5 band.
        folder=out_folder[0]
        await asyncio.sleep(1.5)
        for w,x,z in ((host,2900,y),(c,3500,y-150)):
            for b in {G.get_player_pawn(w,0),replica(host,ids[w])}: b.set_actor_location(u.Vector(x,z,2027),False,True)
            G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-15))
        await asyncio.sleep(.5)
        seen={w:set() for w in worlds}
        for b in {G.get_player_pawn(c,0),replica(host,ids[c])}: b.launch_character(u.Vector(600,0,0),True,True)
        end=time.monotonic()+3; n=0; shot=0
        while time.monotonic()<end:
            now=False
            for w in worlds:
                for a in G.get_all_actors_of_class(w,u.Actor):
                    if 'splash' in a.get_class().get_name().lower(): seen[w].add(a.get_name()); now=now or w==host
            if now and n<6 and time.monotonic()-shot>.09:
                await capture(host,folder,'splash%d'%n); n+=1; shot=time.monotonic()
            await asyncio.sleep(.02)
        out['splashes']=[sorted(v) for v in seen.values()]
    elif mode=='stone_crowd':
        for n,w in enumerate(worlds): leave(w,900+600*n,0); leave(w,900+600*n,300)
        await asyncio.sleep(1)
        assert all(len(stones(w))==len(worlds) for w in worlds),'one each'
        leave(host,1500,300)          # exactly on somebody's stone: moved clear
        await asyncio.sleep(.6)
        at=[prop(s,'Home') for s in stones(host)]
        assert min(math.hypot(p.x-q.x,p.y-q.y) for i,p in enumerate(at) for q in at[:i])>=80
        seat=G.create_player(host,-1,True)
        await asyncio.sleep(1)
        assert len(stones(host))==len(worlds)
        G.remove_player(seat,True)
        gone=guests[-1]
        u.SystemLibrary.execute_console_command(gone,'disconnect',G.get_player_controller(gone,0))
        await wait(lambda:len(stones(host))==len(worlds)-1,10)
        gm.call_method('FinishMinigame'); await asyncio.sleep(1)
        assert len(stones(host))==len(worlds)-1,'stones stay up for the results'
        gm.call_method('NewRound'); await asyncio.sleep(1)
        assert all(not stones(w,False) for w in worlds if w!=gone),'second round starts clean'
    print(out)
    return out

def newlog():
    log=max((Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Logs').glob('BallMania*.log'),key=lambda p:p.stat().st_mtime)
    lines=log.read_bytes().splitlines()
    first=max(i for i,l in enumerate(lines) if b'LogNetPlayerMovement VeryVerbose' in l or b'PIE: ' in l and b'Play in editor' in l) if any(b'Play in editor' in l for l in lines) else 0
    return [l for l in lines[first:] if b'FUN|' in l]

async def boundary_run(worlds,host,mode):
    gm=G.get_game_mode(host)
    gs=G.get_game_state(host)
    guests=[w for w in worlds if w!=host]
    if mode=='deadline':
        assert len(guests)==3
        ids=[pid(G.get_player_pawn(w,0)) for w in guests]
        for j,w in enumerate(guests):
            for b in {G.get_player_pawn(w,0),replica(host,ids[j])}:
                b.character_movement.stop_movement_immediately()
                b.set_actor_location(u.Vector(2100,(j-1)*600,2027),False,True)
        await asyncio.sleep(.7)
        gm.call_method('DevDeadline',tuple(replica(host,i) for i in ids))
        await wait(lambda:all(prop(G.get_game_state(w),'Phase')==2 for w in worlds),5)
        await asyncio.sleep(.5)
        assert all([score(w,i) for i in ids]==[2,0,0] for w in worlds)
        return 'forced ring deadlines 74.99, 75, 75.01 and late take-out'
    if mode=='leave':
        departing=guests[-1]
        await drive(departing,1.2)
        u.SystemLibrary.execute_console_command(departing,'disconnect',G.get_player_controller(departing,0))
        await wait(lambda:len(prop(gs,'player_array'))==len(worlds)-1,10)
        await wait(lambda:len(G.get_all_actors_of_class(host,u.Character))==len(worlds)-1,5)
        return 'remote disconnected'
    if mode=='dice':
        gm.call_method('FinishMinigame')
        return await roll_to_end(worlds)
    if mode=='threshold':
        await width_check(worlds,host,6)
        seat=G.create_player(host,-1,True)
        await wait(lambda:len(prop(gs,'player_array'))==7,6)
        for n in (7,6):
            if n==6:
                G.remove_player(seat,True)
                await wait(lambda:len(prop(gs,'player_array'))==6,6)
            gm.call_method('FinishMinigame')
            await asyncio.sleep(.7)
            gm.call_method('NewRound')
            await asyncio.sleep(.8)
            gm.call_method('StartRound')
            await width_check(worlds,host,n)
        return '6 to 7 to 6'
    if mode=='walls':
        left,right=guests[:2]
        for w,sign in [(left,-1),(right,1)]:
            b=G.get_player_pawn(w,0)
            for a in {b,replica(host,pid(b))}:
                a.character_movement.stop_movement_immediately()
                a.set_actor_location(u.Vector(-900,sign*700,2027),False,True)
            G.get_player_controller(w,0).set_control_rotation(u.Rotator(yaw=90*sign))
        await asyncio.sleep(.6)
        await asyncio.gather(drive(left,6),drive(right,6))
        for w,sign in [(left,-1),(right,1)]:
            b=G.get_player_pawn(w,0)
            for a in (b,replica(host,pid(b))):
                p=a.get_actor_location()
                assert 1560<sign*p.y<1600 and p.z>2000,p
        return 'both banks'
    if mode=='hitch':
        # Same length of frozen frame every time, half way through a plain roll on snow.
        for w in worlds: G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
        jobs=[asyncio.create_task(drive(w,1.6)) for w in worlds]
        await asyncio.sleep(1)
        stop=time.monotonic()+.19
        while time.monotonic()<stop: pass
        await asyncio.gather(*jobs)
        await asyncio.sleep(3)
        return 'one forced 0.19 s frame'
    if mode=='rolls':
        # 12 s of plain driving back and forth on snow, for packet loss
        for i in range(6):
            for w in worlds: G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19,yaw=180*(i%2)))
            await asyncio.gather(*(drive(w,1.1) for w in worlds))
            await asyncio.sleep(.8)
        return 'rolls'
    if mode=='baseline':
        # Plain snow rolls with all the same controllers, no captures or position overrides.
        for w in worlds: G.get_player_controller(w,0).set_control_rotation(u.Rotator(pitch=-19))
        await asyncio.gather(*(drive(w,1.25) for w in worlds))
        await asyncio.sleep(5)
        assert all(-1800<G.get_player_pawn(w,0).get_actor_location().x<0 for w in worlds)
        return 'snow only'
    if mode=='seam':
        await wait(lambda:G.get_time_seconds(host)-prop(gs,'Epoch')>=43.65,60)
        old=[]
        for w,x,y in zip(guests,(3245,3440),(-600,600)):
            b=G.get_player_pawn(w,0)
            old.append((w,b,pid(b)))
            for body in {b,replica(host,pid(b))}:
                body.character_movement.stop_movement_immediately()
                body.set_actor_location(u.Vector(x,y,2027),False,True)
        await wait(lambda:all(G.get_player_pawn(w,0) and G.get_player_pawn(w,0)!=b for w,b,i in old),6)
        await asyncio.sleep(.6)
        assert all(score(host,i)==0 and G.get_player_pawn(w,0).get_actor_location().x<0 for w,b,i in old)
        return 'two forced break falls'
    raise ValueError(mode)
