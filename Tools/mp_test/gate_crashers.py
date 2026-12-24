"""Forced first gate on three real PIE worlds. Editor async Python, map already open.
Run via Tools/mp_test/run.py with helpers. GC_MODE matrix from GateCrashers, board or showdown from Lobby.
Set GC_LAG to 0 or 150 and GC_TRIALS to 10 for the window sample.
24 December 2026: the end is random from gate two on, so bots only act on a gate once their own screen shows it.
GC_MODE 'sides' counts the random ends. In a 'round', GC_BETTORS (how many players bet on an end and wait there; the rest
wait in the middle and react), GC_EAGER (all bet) and GC_SEED change the bots. Every round also checks, on every machine,
that nothing shows a gate early, that no place goes before the gate moves, and where crashed balls come back.
Every machine is timed against the HOST's clock, never its own: a client's own copy runs one trip late, which hid that its
gates came late. It also checks the drawn gate against the host's, that no gate skips, and the camera after a return.
GC_SPIKE=True adds 250 ms to every trip for 1.2 s during gates three and six.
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
        before=replica(host,ids[order[0]]).get_name()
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
        await until(lambda:returned(host,ids[order[0]],before),6)
        assert abs(replica(host,ids[order[0]]).get_actor_location().x)<750,'came back away from the middle'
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


def returned(w,player,old):
    """A new, judged-again ball after a crash. Host only: ImpactGate isn't sent to clients."""
    b=replica(w,player)
    return b and b.get_name()!=old and b.get_controller() and prop(b.get_controller(),'ImpactGate')==0


def clock(w):
    return state(w).get_server_world_time_seconds()


def shown(w,f):
    """Whether this machine's screen shows the current gate yet. Later ones are sent early and kept hidden."""
    return prop(state(w),'Showing') and prop(f,'GateNow')>=prop(f,'ShowAt')


def turn(a):
    return (a+180)%360-180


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


def bets(k):
    """Whether the k-th player in the list bets on an end and waits there. The rest wait in the middle and react."""
    return bool(globals().get('GC_EAGER')) or k<globals().get('GC_BETTORS',0)


async def watch(ws,out):
    """What every machine shows and when, when places go, and where crashed balls come back. Reads only."""
    host=ws[0]
    huds={}
    arrived={}
    drawn=set()
    away={}
    last={}
    looks={}
    while True:
        t=clock(host)  # the one clock everything is timed by. The worlds share a process, so this is the same instant for all
        for w in list(ws):
            f=prop(state(w),'ActiveFrame')
            if not f or prop(state(w),'Phase')!=1:
                continue
            n,at=prop(f,'GateIndex'),prop(f,'ShowAt')
            who='host' if w==host else 'client'+str(ws.index(w))
            hidden=prop(f,'hidden')
            x=prop(f,'PlaneX')
            pc=G.get_player_controller(w,0)
            if n>1:
                if (who,n) not in arrived:
                    arrived[who,n]=t-at
                    out['arrived'].append([who,n,round(t-at,3)])
                if not huds.get(who):
                    huds[who]=next((h for h in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
                                    if 'WBP_GC_HUD' in h.get_class().get_name()),None)
                for what,on in (('gate',not hidden),('arrow',huds[who] and prop(huds[who],'NextOn')),('fanfare',prop(pc,'SeenGate')==n),
                                ('meter',n<9 and prop(pc,'GateNo')==n)):
                    if on and (who,n,what) not in drawn and t-at<3:
                        drawn.add((who,n,what))
                        out['drawn'].append([who,n,what,round(t-at,3)])
                if prop(pc,'GateNo')>=n and t<at-.08:
                    out['early'].append(['gate number',who,n,round(t-at,3)])
            # the gate: never skips, and stands where the host judges it
            now=G.get_time_seconds(w)
            if not hidden and at+1.8<t<at+6.9:
                was=last.get(who)
                if was and was[0]==n and now>was[1]:
                    out['skip'][who]=max(out['skip'].get(who,0),round(abs(abs(x-was[2])-727.27*(now-was[1])),1))
                if w!=host and prop(prop(state(host),'ActiveFrame'),'GateIndex')==n:
                    out['apart'][who]=max(out['apart'].get(who,0),round(abs(x-prop(prop(state(host),'ActiveFrame'),'PlaneX')),1))
            if who not in last or last[who][:2]!=(n,now): last[who]=(n,now,x)
            # the camera: a new ball keeps the look it had before the crash, unless a gate shows and is still to come. Test balls never turn it
            b=pc.get_controlled_pawn() if pc else None
            if b:
                yaw=pc.get_control_rotation().yaw
                known=not hidden and distance(w,b)>-60
                look=looks.get(who)
                if not look:
                    looks[who]=dict(ball=b.get_name(),yaw=yaw)
                elif look['ball']!=b.get_name():
                    looks[who]=dict(ball=b.get_name(),yaw=look['yaw'],wait=now+.2,known=known,gate=n)
                elif 'wait' in look:
                    if now>=look['wait']:
                        if known==look['known'] and n==look['gate']:
                            at_=b.get_actor_location()
                            want=math.degrees(math.atan2(-at_.y,-2000*prop(f,'Dir')-at_.x)) if known else look['yaw']
                            out['camera'].append([who,n,'faces the gate' if known else 'as before the crash',round(turn(yaw-want),1)])
                        looks[who]=dict(ball=b.get_name(),yaw=yaw)
                else:
                    look['yaw']=yaw
            if w==host and t<at+prop(f,'ShowLead')-.02 and any(prop(f,'Held')):
                out['early'].append(['place taken',n,round(t-at,3)])
        f=prop(state(host),'ActiveFrame')
        t=clock(host)
        for pc in G.get_all_actors_of_class(host,u.PlayerController):
            if not prop(pc,'player_state'): continue
            me,gate,b=prop(prop(pc,'player_state'),'player_id'),prop(pc,'ImpactGate'),pc.get_controlled_pawn()
            if gate and me not in away:
                away[me]=(t,gate,b.get_name() if b else '')
            elif not gate and me in away and b and b.get_name()!=away[me][2]:
                t0,gate,_=away.pop(me)
                x=b.get_actor_location().x
                gap=distance(host,b)
                n=prop(f,'GateIndex')
                since=t-prop(f,'ShowAt') if n>gate else None
                out['returns'].append(dict(player=me,gate=gate,back_during=n,after=round(t-t0,2),x=round(x),gap=round(gap),
                                           since_shown=None if since is None else round(since,2)))
        await asyncio.sleep(.001)


def judge_watch(out,staged):
    assert not out['early'],out['early'][:6]
    # Seconds after the host's ShowAt, on the host's clock. A client frame at 30 a second is .033
    for what in ('gate','arrow','fanfare','meter'):
        rows={}
        for who,n,kind,at in out['drawn']:
            if kind==what: rows.setdefault(who,[]).append(at)
        print(what,'shown after the moment, seconds:',{k:(min(v),max(v)) for k,v in rows.items()})
    print('gate sent before it shows, least',-max([r[2] for r in out['arrived']],default=0),'s | drawn gate off the host gate, most, cm',out['apart'],
          '| skip in one frame, most, cm',out['skip'])
    # The fanfare and meter are refreshed ten times a second, so they may trail the gate by that and a frame or two.
    # The arrow also waits for a ball that is still away
    off=[r for r in out['drawn'] if r[3]<-.08 or r[2]!='arrow' and r[3]>(.12 if r[2]=='gate' else .2)]
    spike=globals().get('GC_SPIKE')
    assert not off or spike,off[:6]
    assert all(v<=(110 if spike else 60) for v in out['apart'].values()),out['apart']
    assert all(v<=15 for v in out['skip'].values()),out['skip']
    if staged: return
    wrong=[r for r in out['camera'] if abs(r[3])>15]
    print('camera after a return, degrees off:',{k:[r[3] for r in out['camera'] if r[2]==k] for k in ('as before the crash','faces the gate')})
    assert not wrong,wrong[:6]
    for r in out['returns']:
        moving=r['since_shown'] is not None and r['since_shown']>1.6
        assert r['after']<4.4,r
        assert r['gap']>1000 if moving else abs(r['x'])<760,r
        assert r['back_during']<=r['gate']+1,r
    waits=sorted(r['after'] for r in out['returns'])
    if waits:
        print('returns',len(waits),'| seconds from crash to back',waits[0],waits[len(waits)//2],waits[-1],
              '| after the next gate moved',sum((r['since_shown'] or 0)>1.6 for r in out['returns']))


def fairness(report,ids,home):
    """Places won at gates two to nine: by how the ball waited, by whether it crashed at the gate before, and by machine.
    Balls that bet are left out of host against client, which is about who sees the gate first."""
    rows={}
    for a,b in zip(report,report[1:]):
        for k,p in enumerate(ids):
            if p not in b['points'] or p not in a['points']: continue
            won=b['points'][p]>a['points'][p]
            for key in ('bets on an end' if bets(k) else 'reacts','after a pass' if a['won'][p] else 'after a crash'):
                rows.setdefault(key,[]).append(won)
            if not bets(k): rows.setdefault('on the host' if p in home else 'on a client',[]).append(won)
    print('gates two to nine:',{k:f'{sum(v)}/{len(v)}' for k,v in rows.items()})
    return {k:[sum(v),len(v)] for k,v in rows.items()}


async def drive_players(ws,lazy,trace,ids):
    targets={}
    jumped=set()
    ends={}
    react={}
    rng=random.Random(globals().get('GC_SEED',805))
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
            now=prop(f,'GateNow')  # what this ball's own screen goes by
            seen=shown(w,f)
            if seen and now<prop(f,'ShowAt')+react.setdefault(k,rng.uniform(.25,.5)):
                seen=False
            if gap<=0 or not seen:
                # Nobody knows the next end. Wait in the middle, or bet on one end and wait there
                dx,dy=-pos.x,-pos.y
                following=n+1 if now>=prop(f,'ShowAt') and gap<=0 else n
                if pid(b) in ids and bets(ids.index(pid(b))) and following<=9:
                    ends.setdefault((pid(b),1),1)  # gate one stands in the castle from the start
                    dx=globals().get('GC_WAIT',1500)*ends.setdefault((pid(b),following),rng.choice((-1,1)))-pos.x
            else:
                i=targets.get(k)
                if 0<held<=len(codes):
                    i=held-1
                elif i is None or (seats[i]==0 and gap>330 and any(seats)):
                    choices=[j for j,s in enumerate(seats) if s>0] or list(range(len(codes)))
                    i=min(choices,key=lambda j:abs(abs(codes[j])-1000-pos.y)-80*seats[j]+rng.uniform(0,170))
                targets[k]=i
                dy=abs(codes[i])-1000-pos.y
                # Places open when the gate moves, 510 cm out: line up just inside that
                dx=-d*min(480,max(0,gap-470)) if abs(dy)<160 or gap>1100 else 0
                eta=gap/max(150,727.27-v.x*d)
                moving=now>=prop(f,'ShowAt')+prop(f,'ShowLead')
                if moving and codes[i]<0 and .14<eta<.62 and abs(dy)<90 and k not in jumped and b.character_movement.is_moving_on_ground():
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
    # Late: the gate reaches this ball well along the bridge
    await settle(ws,w,player,1120*prop(f,'Dir'),0,4.45)
    old=G.get_player_pawn(w,0).get_name()
    host_old=replica(ws[0],player).get_name()
    before=scores(ws[0])[player]
    await until(lambda:prop(replica(ws[0],player).get_controller(),"ImpactGate")==4,7)
    crashed=clock(ws[0])
    await until(lambda:returned(ws[0],player,host_old),5)
    print('late crash: back after',round(clock(ws[0])-crashed,2),'s, next gate shown',round(clock(ws[0])-prop(f,'ShowAt'),2),
          's ago, gap',round(distance(ws[0],replica(ws[0],player))))
    assert prop(f,'GateIndex')==5 and distance(ws[0],replica(ws[0],player))>1050,'late return left no chance'
    # From here on only what this player's own machine shows: the host's copy lands a round trip later
    await until(lambda:replica(w,player) and replica(w,player).get_name()!=old and
                replica(w,player).is_locally_controlled() and replica(w,player).character_movement.is_moving_on_ground(),5)
    ball=replica(w,player)
    trace.append(['replacement',old,ball.get_name(),str(ball.get_actor_location())])
    await until(lambda:prop(prop(state(w),'ActiveFrame'),'GateIndex')==5,7)
    # Others may have come back in the same opening. Only this ball is under test, so send them behind it
    for other in ids:
        if other!=player: place(ws,other,900*prop(f,'Dir'),0)
    print('late crash: own ball rolls with the gate',round(distance(w,ball)),'cm off on its own screen')
    assert distance(w,ball)>600,'no room left to line up'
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
    everyone=sorted(scores(host))
    random.Random(globals().get('GC_SEED',805)).shuffle(everyone)  # so the host isn't always the one who bets
    drivers=None if forced else asyncio.create_task(drive_players(ws,ids[1] if lazy else None,trace,everyone))
    home={pid(pc.get_controlled_pawn()) for _,pc in owners([host])}
    seen=dict(early=[],arrived=[],drawn=[],returns=[],camera=[],skip={},apart={})
    watcher=None if mode in ('leave','captures') else asyncio.create_task(watch(ws,seen))
    offset=log.stat().st_size
    last=None
    sides=[]
    try:
        if mode=='return':
            await after_return(ws,gm,ids,lag,trace)
            success=True
            return
        for n,fraction in enumerate((.75,.7,.62,.55,.5,.45,.4,.35,.3),1):
            await until(lambda:prop(frame,'GateIndex')==n)
            # Gates after the first are sent RevealAhead early and stay hidden until ShowAt
            await until(lambda:clock(host)>=prop(frame,'ShowAt')+.41)
            direction=prop(frame,'Dir')
            sides.append(direction)
            assert direction in (-1,1) and (n>1 or direction==-1)
            assert len(sides)<5 or len(set(sides[-5:]))==2,('five from one end',sides)
            assert prop(frame,'Gold')==(n>=7)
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
                    await settle(ws,ws[-1],ids[-1],-900*direction,-200)
                    await until(lambda:prop(frame,'Held')[0]==1,5)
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
            if globals().get('GC_SPIKE') and n in (3,6):
                for w in ws: u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag '+str(lag+250))
                await asyncio.sleep(1.2)
                for w in ws: u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag '+str(lag))
            # The next gate can be sent in the same tick as this one ends when the slowest connection is near 150 ms. Scores are settled by then
            await until(lambda:not prop(state(host),'Showing') or prop(frame,'GateIndex')>n)
            assert prop(frame,'GateIndex') in (n,n+1),('missed a gate',n)
            left=list(prop(frame,'Left')) if prop(frame,'GateIndex')==n else None
            await asyncio.sleep(.09)
            current=scores(host)
            pay=2 if n>=7 else 1
            assert all(current[i]-previous[i] in (0,pay) for i in current)
            assert sum(current[i]-previous[i] for i in current)<=pay*max(1,math.floor(count*fraction+.5))
            if watcher and watcher.done(): watcher.result()
            report.append(dict(gate=n,side=direction,won={i:current[i]>previous.get(i,0) for i in current},codes=codes,points=current,left=left,gold=n>=7))
            if forced:
                trace.append(['fixture',n,ids[1],prop(G.get_player_controller(ws[1],0),'Cue'),current[ids[1]]])
                passed=n in (1,5,7,8,9) and not (n==1 and mode=='release')
                assert current[ids[1]]-previous[ids[1]]==pay*passed,(n,current,previous)
            if mode=='edge':
                assert current[ids[1]]==0
            previous=current
        await until(lambda:all(prop(state(w),'Phase')==2 for w in ws),8)
        await asyncio.sleep(.5)
        print('ends, -1 is the castle',sides)
        if watcher:
            if watcher.done(): watcher.result()
            judge_watch(seen,forced or lazy)
        fair=None if forced or lazy else fairness(report,everyone,home)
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
        prefix.with_suffix('.json').write_text(json.dumps(dict(success=success,gates=report,watch=seen,trace=trace)))
        with log.open('rb') as stream:
            stream.seek(offset)
            prefix.with_suffix('.log').write_bytes(stream.read())
        if drivers:
            if drivers.done(): drivers.result()
            else: drivers.cancel()
        if watcher and not watcher.done(): watcher.cancel()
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
        # A client's server clock is up to 80 ms out for the first seconds after joining. The briefing covers that in a real game
        for w in ws: u.SystemLibrary.execute_console_command(w,'NetEmulation.PktLag '+str(lag))
        await asyncio.sleep(8)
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


async def count_sides(draws=900):
    """The real PickSide, many times: even, never more than MaxSameSide in a row, gate one always the castle."""
    assert not worlds() and editor.get_editor_world().get_name()=='GateCrashers'
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    old={k:prop(settings,k) for k in ('play_number_of_clients',)}
    try:
        settings.set_editor_property('play_number_of_clients',1)
        levels.editor_request_begin_play()
        await until(lambda:worlds() and G.get_game_mode(worlds()[0]))
        g=G.get_game_mode(worlds()[0])
        most=prop(g,'MaxSameSide')
        got=[]
        for i in range(draws):
            g.call_method('PickSide',(1 if i%90==0 else 2,))
            if i%90==0:
                assert prop(g,'GateDir')==-1
                got.append([])
            got[-1].append(prop(g,'GateDir'))
        flat=[x for part in got for x in part[1:]]
        swaps=[a!=b for part in got for a,b in zip(part,part[1:])]
        longest=0
        for part in got:
            run_=0
            for a,b in zip([None]+part,part):
                run_=run_+1 if a==b else 1
                longest=max(longest,run_)
        print('ends over',len(flat),'gates: castle',round(flat.count(-1)/len(flat),3),'| other end than the last',
              round(sum(swaps)/len(swaps),3),'| longest run',longest,'of',most)
        assert .43<flat.count(-1)/len(flat)<.57 and .46<sum(swaps)/len(swaps)<.61 and longest==most
    finally:
        levels.editor_request_end_play()
        await asyncio.sleep(.8)
        for k,v in old.items():
            settings.set_editor_property(k,v)


async def suite():
    mode=globals().get('GC_MODE','forced')
    lag=globals().get('GC_LAG',0)
    if mode in ('board','showdown'):
        await travel(mode)
    elif mode=='sides':
        await count_sides()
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
    definition=u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_GateCrashers'); was_on=definition.get_editor_property('Enabled')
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
            definition.set_editor_property('Enabled',was_on)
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

