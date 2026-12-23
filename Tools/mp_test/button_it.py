"""Run with Tools/mp_test/run.py in ButtonIt, PIE stopped.
Default is four active balls in three windows. Prefix CASE=(players, one_way_ms, mode)
for fair (physical without the run to the centre), aim, stand, wander, hold, hide, capture (2), join (4), threshold (5, 9 or 12),
physical (real chase and centred gold attempt), press, marker or tie (forced time cut).
Each case saves a separate JSON record in Saved/new_games/button-it.
"""
from collections import Counter
import math,time,json
from pathlib import Path
G=u.GameplayStatics
D=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'new_games/button-it'
D.mkdir(parents=True,exist_ok=True)
log=D.parents[1]/'Logs/BallMania.log'
def ys(w):return [a for a in G.get_all_actors_of_class(w,u.Actor) if 'BI_Yarn' in a.get_class().get_name()]
def stamp(w):return gs(w).get_server_world_time_seconds()
def scores(w):return sorted((gp(p,'BallIndex'),gp(p,'Points'),gp(p,'Placement')) for p in gp(gs(w),'player_array'))
def xy(a):p=a.get_actor_location();return complex(p.x,p.y)
def norm(p):return p/max(1,abs(p))
def go(o,n,*args):return o.call_method(n,args)
def drive(pc,b,yarns,mode,t):
    p=xy(b)
    y=min(yarns,key=lambda a:abs(xy(a)-p))
    v=gp(y,'SimVel')
    d=xy(y)-p
    others=[a for a in chars(b.get_world(),'BI_Ball') if a!=b]
    if not others:return
    target=min(others,key=lambda a:abs(xy(a)-xy(y)))
    aim=d+complex(v.x,v.y)*min(.38,abs(d)/1550)-norm(xy(target)-xy(y))*min(135,.16*abs(d))
    boost=abs(d)<560
    if mode=='stand':return
    if mode=='press':
        boost=False
        aim=d+norm(complex(v.x,v.y))*105
        if abs(d)<340:aim=0j
    if mode=='wander':aim=complex(math.sin(int(t)*7),math.cos(int(t)*11));boost=False
    if mode=='hold':aim=complex(math.cos(t*.37),math.sin(t*.37));boost=True
    if mode=='hide':aim=p;boost=False
    if mode=='aim' and gp(y,'GlowOwner')==gp(b,'player_state'):aim=xy(target)-p;boost=False
    if mode=='aim' and abs(d)<350 and abs(b.get_velocity().length())<200 and gp(y,'GlowOwner') and gp(pc,'BoostEndTime')>stamp(pc.get_world()):aim=-d
    q=norm(aim)
    b.add_movement_input(V(q.real,q.imag,0),1.,False)
    if boost:go(pc,'TryBoost')
async def run_case(n,lag,mode):
    assert not worlds()
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='ButtonIt'
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    restore={k:gp(settings,k) for k in ('play_number_of_clients','play_net_mode','run_under_one_process')}
    name=f'{mode}-{n}-{lag}-{time.time_ns()}'
    data={'id':name,'trace':[],'failures':[]}
    try:
        windows=min(n,3)
        assert await start_pie(windows,35)
        host=srv()
        peers=[host]+[w for w in worlds() if w!=host]
        extra=[G.create_player(peers[i%windows],-1,True) for i in range(n-windows)]
        for _ in range(100):
            if len(scores(host))==n:break
            await asyncio.sleep(.1)
        assert len(scores(host))==n,scores(host)
        set_lag(lag,mode not in ('capture','press','marker'))
        assert 'ButtonIt' in gm().get_class().get_name()
        if gsv('LobbyOpen'):go(gm(),'StartMatch')
        for _ in range(65):
            if gsv('Phase')==1:break
            await asyncio.sleep(.1)
        if gsv('Phase')!=1:go(gm(),'StartRound')
        await asyncio.sleep(.5)
        assert len(ys(host))==math.ceil(n/4)
        starts=[r1(b.get_actor_location()) for b in chars(host,'BI_Ball')]
        data['starts']=starts
        if mode=='join':
            assert n==4
            joining=G.create_player(host,-1,True)
            await asyncio.sleep(1.2)
            assert len(scores(host))==5 and len(ys(host))==1
            late=joining.get_controlled_pawn()
            assert late and gp(gp(late,'player_state'),'Points')==0 and not gp(late,'Frozen')
            data['late']=[len(scores(host)),len(ys(host)),r1(late.get_actor_location())]
            end=stamp(host)+20
            while stamp(host)<end:
                if any(gp(y,'GlowOwner')==gp(late,'player_state') for y in ys(host)):break
                drive(joining,late,ys(host),'aim',stamp(host))
                await asyncio.sleep(.02)
            assert any(gp(y,'GlowOwner')==gp(late,'player_state') for y in ys(host))
            G.remove_player(joining,True)
            await asyncio.sleep(1)
            data['exit']=[len(scores(host)),len(ys(host)),all(not gp(y,'GlowOwner') for y in ys(host))]
            assert data['exit']==[4,1,True],data['exit']
            return [data['late'],data['exit']]
        if mode=='threshold':
            assert len(starts)==n and gp(gm(),'LargeCourt')==(n>=9)
            if n==12:
                assert len(set(starts))==12
                return [n,len(ys(host)),len(set(starts))]
            G.remove_player(extra[0],True)
            await asyncio.sleep(2)
            data['left']=len(scores(host))
            go(gm(),'NewRound')
            await asyncio.sleep(2)
            if gsv('Phase')==0:go(gm(),'StartRound')
            await asyncio.sleep(1)
            data['second']=[len(scores(host)),len(ys(host)),gp(gm(),'LargeCourt'),len(chars(host,'BI_Ball'))]
            assert data['second']==[n-1,math.ceil((n-1)/4),False,n-1],data
            return data['second']
        seats=[G.get_player_controller(w,i) for w in peers for i in range(G.get_num_local_player_controllers(w))]
        data['driver']=[gp(gp(pc,'player_state'),'BallIndex') for pc in seats]
        data['machine']=[i for i,w in enumerate(peers) for _ in range(G.get_num_local_player_controllers(w))]
        data['confirm']=gp(seats[0],'bConfirmBoost')
        data['pass']=[gp(gm(),'RamMinSpeed'),gp(gm(),'FlatImmune')]
        data['actors']={a.get_name():gp(gp(a,'player_state'),'BallIndex') for a in chars(host,'BI_Ball')}
        start=gsv('GoldenAt')-55
        offset=log.stat().st_size
        last=-1
        seen=set()
        marks={}
        while gsv('Phase')==1 and stamp(host)-start<76:
            t=stamp(host)-start
            if mode=='tie' and t>1:
                assert all(v==0 for _,v,_ in scores(host))
                go(gm(),'FinishMinigame') # forced time only
                await asyncio.sleep(.5)
                for _ in range(500):
                    if all(gp(gs(w),'RollOffState')==5 for w in peers):break
                    for pc in seats:
                        if gp(gp(pc,'player_state'),'bRollWaiting'):go(pc,'Server_RollOffThrow')
                    await asyncio.sleep(.1)
                assert all(gp(gs(w),'RollOffState')==5 for w in peers)
                await asyncio.sleep(.2)
                data['tie']=[sorted((gp(ps,'BallIndex'),gp(ps,'ResolvedRank'),gp(ps,'RollFace'),gp(ps,'CookiesWon')) for ps in gp(gs(w),'player_array')) for w in peers]
                assert all(x==data['tie'][0] for x in data['tie'])
                assert sorted(r[1] for r in data['tie'][0])==list(range(1,n+1))
                return data['tie']
            if mode in ('physical','fair'):
                data.setdefault('transitions',[]).append([round(t,3),[[a.get_name(),gp(a,'LchNextId'),gp(a,'LchAcks'),gp(a,'LchTimeouts'),gp(a,'MotionFlat'),gp(a,'FlatRequested'),gp(a.get_controller(),'LastBoostTime')] for a in chars(host,'BI_Ball')]])
                data.setdefault('contacts',[]).append([stamp(host),[[a.get_name(),r1(a.get_actor_location()),r1(a.get_velocity()),gp(a,'FlatShown'),gp(a,'FlatImmuneUntil')] for a in chars(host,'BI_Ball')],[[y.get_name(),r1(y.get_actor_location()),r1(gp(y,'SimVel')),gp(y,'HitSeq'),gp(y,'Charge'),gp(y,'ChargedAt'),gp(y,'bGolden'),gp(gp(y,'GlowOwner'),'BallIndex') if gp(y,'GlowOwner') else -1,gp(y,'JudgeTime')] for y in ys(host)]])
            # boost and launch markers for attribute.py
            for q in chars(host,'BI_Ball'):
                qc=q.get_controller()
                for k,v in (('boost',gp(qc,'LastBoostTime') if qc else 0),('launch',gp(q,'LchNextId')),('ack',gp(q,'LchAcks')),('sent',gp(q,'MotionId'))):
                    if marks.get((q.get_name(),k))!=v:
                        marks[q.get_name(),k]=v; u.log('RRRTRACE|%s|%s|%s'%(q.get_name(),k,v))
            for j,pc in enumerate(seats):
                b=pc.get_controlled_pawn()
                if not b or mode=='tie':continue
                if mode=='physical' and j==len(seats)-1 and 48<t<55.2:
                    if abs(xy(b))>28:
                        q=norm(-xy(b)); b.add_movement_input(V(q.real,q.imag,0),1.,False)
                    continue
                if ys(pc.get_world()):drive(pc,b,ys(pc.get_world()),mode if j==len(seats)-1 and mode not in ('physical','fair') else 'aim',t)
            if t-last>.25:
                last=t
                data['trace'].append(dict(label='sample',elapsed=round(t,3),scores=[scores(w) for w in peers],wire=[[(gp(y,'HitSeq'),gp(gp(y,'GlowOwner'),'BallIndex') if gp(y,'GlowOwner') else -1,gp(y,'bGolden')) for y in ys(w)] for w in peers],times=[gp(gs(w),'TimeLeft') for w in peers],radii=[round(abs(xy(y))) for y in ys(host)],motion=[[round(stamp(w),3),[r1(y.get_actor_location()) for y in ys(w)]] for w in peers]))
            if mode=='press':
                for w in peers:
                    if gp(mypawn(w),'FlatShown'):
                        await asyncio.sleep(.35)
                        await shot(w,'BI_press2',1100)
                        return 'pressed'
                if t>60:return 'no press'
            if mode=='marker':
                for w in peers:
                    if t>3 and gp(mypawn(w),'Obscured') and any(abs(xy(y)-xy(mypawn(w)))<210 for y in ys(w)):
                        await asyncio.sleep(.05)
                        if not gp(mypawn(w),'Obscured'):continue
                        await shot(w,'BI_marker',960)
                        return 'obscured'
                if t>35:return 'unobstructed'
            if mode=='capture':
                for w in peers:
                    if 'fade' not in seen and gp(mypawn(w),'Obscured'):
                        seen.add('fade')
                        await shot(w,'BI_fade2',1100)
                    if 'press' not in seen and gp(mypawn(w),'FlatShown'):
                        seen.add('press')
                        await shot(w,'BI_press2',1100)
                for label,at in [('play',4),('warning',53.6),('gold',56)]:
                    if t>at and label not in seen:
                        seen.add(label)
                        await shot(peers[1],'BI_'+label,960)
                        if label!='warning':await shot(host,'BI_host_'+label,960)
                        data.setdefault('arms',[]).append([[a.get_editor_property('target_arm_length') for a in mypawn(w).get_components_by_class(u.SpringArmComponent)] for w in peers])
                if int(t)%6==0 and t>6 and int(t) not in seen:
                    seen.add(int(t))
                    for w,who in zip(peers,('host','client')): await shot(w,f'BI_view_{who}_{int(t):02}',640)
            await asyncio.sleep(.02)
        if mode=='capture':
            ended=time.monotonic()
            for at in (1.,1.3,2.,5.):
                await asyncio.sleep(max(0,at-(time.monotonic()-ended)))
                for w,who in zip(peers,('host','client')): await shot(w,f'BI_results_{who}_{at}',960)
        else: await asyncio.sleep(1)
        data['results']=[scores(w) for w in peers]
        data['phase']=[gp(gs(w),'Phase') for w in peers]
        with log.open('rb') as f:
            f.seek(offset)
            lines=f.read().decode('utf8','replace').splitlines()
        data['fun']=[l.split('FUN|',1)[1] for l in lines if 'FUN|' in l]
        data['errors']=[l for l in lines if 'Accessed None' in l or 'Blueprint Runtime Error' in l][:5]
        data['movement']=[l for l in lines if 'Server: Error for' in l or 'FUN|' in l]

        data['counts']=dict(Counter(s.split('|')[1] for s in data['fun']))
        data['corrections']=sum('Server: Error for' in l for l in lines)
        assert not data['errors'],data['errors']
        assert data['counts'].get('golden')==1
        assert max(max(r['times'])-min(r['times']) for r in data['trace'])<=2
        assert all(any(any(gold for _,_,gold in r['wire'][j]) for r in data['trace']) for j in range(len(peers)))
        assert all(scores(w)==scores(host) and gp(gs(w),'Phase')==2 for w in peers)
        if mode=='physical':
            assert all(data['counts'].get(k,0)>0 for k in ('hit','flat','steal','score','golden'))
            assert any(e.split('|')[1]=='hit' and int(e.split('|')[2])==data['driver'][-1] for e in data['fun'])
        return [name,scores(host),data['counts'],data['corrections'],data['errors'][:1]]
    finally:
        (D/(name+'.json')).write_text(json.dumps(data))
        if worlds():stop_pie(restore['play_number_of_clients'])
        for _ in range(60):
            if not worlds():break
            await asyncio.sleep(.2)
        for k,v in restore.items():settings.set_editor_property(k,v)
await run_case(*globals().get('CASE',(4,150,'physical')))
