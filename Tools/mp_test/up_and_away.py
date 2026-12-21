"""Guarded Unreal Python regression. Prepend UA_MODE, UA_COUNT, UA_CASE and UA_LAG.
Run on UpAndAway except for menu modes on Lobby. Lag is one-way on every machine.
Forced placements and method calls are fixtures. Only the approach windows drive
owner input. Save observations even when assertions fail. No retry or retuning.
"""
import asyncio
import base64
import re,math,json,statistics,uuid
from pathlib import Path
import time
import unreal as u

import sys
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/"Tools"))
import up_and_away_build as arena
G, V = u.GameplayStatics, u.Vector
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
folder = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"ua"
folder.mkdir(exist_ok=True)
logs=folder.parent/"Logs"
count = globals().get("UA_COUNT", 3)
windows = min(4,count)
lag = globals().get("UA_LAG", 150)
mode = globals().get("UA_MODE", "round")
if count>4: windows=max(3,math.ceil(count/4))
if mode in ("split","habits"):windows=3
if mode=="shrink" and count==3:windows=2
if mode in ("board","showdown","places") and globals().get("UA_CASE")==5:windows=3
target = "/Game/BallMania/Minigames/UpAndAway/UpAndAway"
trace = []

case=globals().get("UA_CASE",0)
tag=globals().get("UA_TAG",time.strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:8])
folder=folder/"runs"/tag/(mode+str(count)+"-"+str(lag)+"-"+str(case))
folder.mkdir(parents=True,exist_ok=False)
chases=("mirror","sharedview","fixed","ghost","solo")
trace.append(("run",str(folder)))


def prop(o, name):
    return o.get_editor_property(name)


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def host():
    return next(w for w in worlds() if G.get_game_mode(w))


def local(w):
    return G.get_player_pawn(w, 0)


def pc(w):
    return G.get_player_controller(w, 0)


def pid(ball):
    return prop(prop(ball, "player_state"), "BallIndex")


def replica(w, player):
    return next(b for b in G.get_all_actors_of_class(w, u.Character)
                if prop(b, "player_state") and pid(b)==player)


def roster(w):
    return {prop(p,"BallIndex"):(prop(p,"Points"),prop(p,"Placement"),str(prop(p,"ResultText")))
            for p in prop(G.get_game_state(w),"player_array")}


async def wait(test, timeout, what):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        if test():
            return
        await asyncio.sleep(.035)
    raise AssertionError((what, trace))


async def key(w, name, duration=.09):
    await call_tool("InputToolset.InputToolset.ApplyInput", request={
        "entries":[{"key":{"keyName":name},"value":{"x":1,"y":0,"z":0}}],
        "durationSeconds":duration,"world":{"refPath":w.get_path_name()}})


async def shot(w, name):
    result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport",
                           world={"refPath":w.get_path_name()},maxResolution=1600)
    (folder/(name+str(count)+".png")).write_bytes(base64.b64decode(result["image"]["data"]))


def command(cmd):
    for w in worlds():
        u.SystemLibrary.execute_console_command(w,cmd)


async def travel():
    trace.append(("forced menu handlers and waits",mode))
    w=host()
    controller=pc(w)
    if mode=='playlist':
        controller.call_method('ToggleHostMenu')
        menu=prop(controller,'HostMenu')
        menu.call_method('ChooseMode',(1,))
        menu.call_method('EnterRules')
        menu.call_method('OpenShelf')
        gi=G.get_game_instance(w)
        pool=[prop(game,'MapPath') for game in prop(gi,'All') if game not in prop(gi,'Excluded')
              and prop(game,'MinPlayers')<=count<=prop(game,'MaxPlayers')]
        assert len(pool)>1 and target in pool
        controller.call_method('ToggleHostMenu')
        G.get_game_mode(w).call_method('StartMatch')
        await wait(lambda:len(worlds())==windows and all(not x.get_name().endswith('Lobby') and local(x) and state(x)
                    for x in worlds()),45,'natural playlist selection')
        picked=prop(prop(gi,'Current'),'MapPath')
        assert picked in pool and all(x.get_name().endswith(picked.rsplit('/',1)[-1]) for x in worlds())
        trace.append(('normal eligible playlist, first draw only',pool,picked))
        return
    if mode=="dev":
        await key(w,"F6")
        await asyncio.sleep(.25)
        menu=prop(controller,"DevMenu")
        async def choose(field, value):
            rows=list(prop(menu,field))
            assert value in rows, rows
            for _ in range(len(rows)):
                if prop(menu,"Sel")==rows.index(value):
                    return
                await key(w,"Down")
                await asyncio.sleep(.1)
            raise AssertionError("Dev menu cursor")
        assert prop(G.get_game_instance(w),"bDevMenu")
        await key(w,"Enter")
        await asyncio.sleep(.2)
        if prop(menu,'Page')==0:
            assert prop(menu,'Sel')==0
            trace.append('Enter did not open the submenu, forced Play a Game handler')
            menu.call_method('Run',(1,))
        assert prop(menu,'Page')==1
        await choose("Labels","UP AND AWAY")
        await shot(w,"dev")
        menu.call_method("Run",(1,))
    elif mode=="lobby" or (mode=="filter" and case!=2):
        controller.call_method("ToggleHostMenu")
        menu=prop(controller,"HostMenu")
        menu.call_method("ChooseMode",(0,))
        menu.call_method("EnterRules")
        menu.call_method("OpenShelf")
        await asyncio.sleep(.3)
        games=list(prop(menu,"FilteredGames"))
        if count==2 and all(prop(g,"MapPath")!=target for g in games):
            trace.append("2 players - catalogue excluded")
            return
        idx=next(i for i,g in enumerate(games) if prop(g,"MapPath")==target)
        for _ in range(idx//2):
            menu.call_method("CyclePage",(1,))
        await asyncio.sleep(.6)
        slot=3*(idx%2)
        menu.call_method("ShowPreview",(slot,))
        if mode=='filter' and case==3:
            leaving=next(x for x in worlds() if x!=w)
            u.SystemLibrary.execute_console_command(leaving,'disconnect',pc(leaving))
            await wait(lambda:len(roster(w))==2,8,'preview disconnect')
            trace.append(('network leave with preview open',len(roster(w))))
        menu.call_method("PickGame",(slot,))
        await asyncio.sleep(.3)
        chosen=prop(G.get_game_instance(w),"Chosen")
        if mode=='filter' and case==3:
            trace.append(('catalogue pick blocked',not chosen or prop(chosen,'MapPath')!=target))
            assert not chosen or prop(chosen,'MapPath')!=target
            return
        if mode=='filter' and case==1:
            if not chosen or prop(chosen,'MapPath')!=target:
                trace.append('shared direct branch unavailable after eligible shelf check')
                return
            gi=G.get_game_instance(w)
            gi.call_method('BeginMatch',(3,3))
            gi.call_method('PickGame')
            result=prop(gi,'Current')
            trace.append(('forced direct picker',prop(gi,'Expected'),prop(result,'MapPath') if result else None))
            assert not result or prop(result,'MinPlayers')<=2<=prop(result,'MaxPlayers')
            return
        if count==2:
            trace.append(("catalogue pick blocked",not chosen or prop(chosen,"MapPath")!=target))
            if not chosen or prop(chosen,"MapPath")!=target:return
            failures.append("Shared single-game selector accepted an ineligible pick")
        assert prop(chosen,"MapPath")==target
        await shot(w,"catalogue")
        controller.call_method("ToggleHostMenu")
        G.get_game_mode(w).call_method("StartMatch")
    elif mode in ("showdown","board") or (mode=="filter" and case==2):
        controller.call_method("ToggleHostMenu")
        menu=prop(controller,"HostMenu")
        menu.call_method("ChooseMode",(3 if mode=="board" else 1,))
        menu.call_method("EnterRules")
        menu.call_method("OpenShelf")
        games=list(prop(menu,"FilteredGames"))
        gi=G.get_game_instance(w)
        for i,game in enumerate(games):
            if i and i%2==0:
                menu.call_method("CyclePage",(1,))
            if prop(game,"MapPath")!=target:
                menu.call_method("PickGame",(3*(i%2),))
        pool=[prop(g,"MapPath") for g in prop(gi,"All") if g not in prop(gi,"Excluded")]
        assert pool==[target],pool
        controller.call_method("ToggleHostMenu")
        G.get_game_mode(w).call_method("StartMatch")
        if mode=='filter':
            await wait(lambda:len(worlds())==windows and all(x.get_name().endswith("UpAndAway") and local(x)
                       and G.get_game_state(x) for x in worlds()),35,"fallback travel")
            trace.append(('forced playlist with only ineligible game',prop(gi,'Expected'),pool))
            failures.append("Shared playlist accepted a two-player party for a three-player game")
            return
        if mode=="board":
            await wait(lambda:len(worlds())==windows and all("Board_" in x.get_name() and G.get_game_state(x) for x in worlds()),45,"board")
            await asyncio.sleep(2)
            gm=G.get_game_mode(host())
            gs=G.get_game_state(host())
            await wait(lambda:prop(gs,"Stage") in (1,13),30,"opening")
            if prop(gs,"Stage")==13:
                for i,p in enumerate(list(prop(gs,"Order"))):
                    gm.call_method("DevOpening",(p,6-i))
                await wait(lambda:prop(gs,"Stage")==1,30,"opening complete")
            gm.call_method("ClearTurnTimers")
            gm.call_method("EndBoardRound")
    await wait(lambda:len(worlds())==windows and all(x.get_name().endswith("UpAndAway") and local(x)
               and G.get_game_state(x) for x in worlds()),35,"travel")
    await asyncio.sleep(.8)
    trace.append((mode,[x.get_name() for x in worlds()]))


def state(w):
    return G.get_game_state(w)


def log_file():
    return max(logs.glob("BallMania*.log"),key=lambda p:p.stat().st_mtime_ns)


cart_class=u.load_class(None,"/Game/BallMania/Minigames/UpAndAway/BP_UA_Basket.BP_UA_Basket_C")

def carts(w):
    actors=G.get_all_actors_of_class(w,cart_class)
    assert len(actors)==4,(w,len(actors))
    return {prop(a,"SlotId"):a for a in actors}

def sitters(w,i):
    return sorted(prop(s,"BallIndex") for s in prop(carts(w)[i],"Sitters") if s)

def layout(n):
    return {3:[1,0,0,1],4:[1,1,0,1],5:[1,1,0,1],6:[2,1,0,1],7:[2,1,1,1],8:[2,1,1,1],
            9:[2,2,1,1],10:[2,2,2,1],11:[2,2,2,1],12:[3,2,2,1]}[n]

def planned(n):
    seats=layout(n)
    for w in worlds():
        for i,p in carts(w).items():
            if prop(p,"Seats")!=seats[i-1]:return False
            if seats[i-1] and prop(p,"Place")!=1+sum(seats[i:]):return False
        if prop(state(w),"PlayersAtStart")!=n:return False
    return True

def now():
    return G.get_time_seconds(host())-prop(state(host()),"Epoch")

def vector(a):
    return tuple(a.get_actor_location().to_tuple())

def force(index,point,drop=True):
    auth=replica(host(),index)
    owner=next(replica(w,index) for w in worlds() if replica(w,index).is_locally_controlled())
    u.log("UA_SETTLE|%s|%f"%(auth.get_name(),G.get_time_seconds(host())))
    if drop:
        for cart in carts(host()).values():
            x,y,z=prop(cart,'Home').to_tuple()
            if prop(cart,'CanBoard') and math.dist(point[:2],(x,y))<=10+20*prop(cart,'Seats') and z<=point[2]<=z+390:
                point=(*point[:2],z+425)
                trace.append(('forced above cylinder, gravity entry',index,point))
                break
    for b in {owner,auth}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(*point),False,True)
    auth.call_method("ResetTrail")
    trace.append(("forced position",round(now(),3),index,point))

def fixture(gm,ids):
    balls=[replica(host(),i) for i in ids[:2]]
    for pair in (balls,balls[::-1]):
        for a,b in [(40.,60.),(60.,40.)]:
            gm.call_method("DevPair",(*pair,a,b))
            assert prop(gm,"First")==pair[int(b<a)]
    wins=[0,0]
    for j in range(200):
        gm.call_method("DevPair",(*(balls if j%2 else balls[::-1]),50.,50.))
        wins[balls.index(prop(gm,"First"))]+=1
    for b in balls:b.call_method("ResetTrail")
    trace.append(("forced entry and draw",ids[:2],wins))
    assert min(wins)>=80,wins

def check_hud(n):
    owners=[]
    for w in worlds():
        all_widgets=u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
        for j in range(G.get_num_local_player_controllers(w)):
            player=G.get_player_controller(w,j)
            panels=[o for o in all_widgets if o.get_name().startswith('WBP_UA_HUD') and o.get_owning_player()==player and o.is_in_viewport()]
            assert len(panels)==1,(player,panels)
            for cls in ('WBP_MinigameHUD','WBP_ScoreHUD'):
                visible=[o for o in all_widgets if o.get_name().startswith(cls) and o.get_owning_player()==player and o.is_in_viewport()]
                assert len(visible)==1,(player,cls,visible)
            owners.append(pid(player.get_controlled_pawn()))
    assert len(set(owners))==n,owners
    trace.append(("hud owners",owners))

def counts(start):
    with log_file().open("rb") as fp:
        fp.seek(start)
        data=fp.read()
    return {"errors":data.count(b"Server: Error for"),"ignored":data.count(b"is set to ignore error checks"),
            "stuck":data.count(b"is stuck and failed to move")}

async def monitor(name,duration,index,slot=1):
    start=log_file().stat().st_size
    began=now()
    machines=[host()]+[w for w in worlds() if w!=host()]
    baskets=[carts(w)[slot] for w in machines]
    balls=[replica(w,index) for w in machines]
    samples=[]
    while now()<began+duration:
        draws=[prop(a,"DrawClock") for a in baskets]
        fronts=[prop(a,"CanBoard") for a in baskets]
        xyz=[vector(b) for b in balls]
        poses=[vector(a) for a in baskets]
        samples.append((now(),prop(G.get_game_mode(host()),"Cut"),draws,fronts,xyz,poses))
        await asyncio.sleep(.012)
    (folder/(name+".json")).write_text(json.dumps(samples))
    info=counts(start)
    offsets=[[round((row[2][j]-row[1])*1000,2) for row in samples] for j in range(windows)]
    gaps=[max(math.dist(row[4][0],row[4][j]) for row in samples) for j in range(windows)]
    trace.append((name,info,"host-first median draw minus judged ms",list(map(statistics.median,offsets)),"max peer gap cm",gaps))
    if info["ignored"]:failures.append((name,info))
    return samples

async def lift_check(rider):
    t=prop(carts(host())[1],"LiftAt")
    await wait(lambda:now()>t-.7,24,"approach lift")
    rows=await monitor("lift",2.0,rider)
    onset=[]
    for j in range(windows):
        assert all(b[2][j]>=a[2][j] and not (not a[3][j] and b[3][j]) for a,b in zip(rows,rows[1:]))
        times=[x[2][j] for x in rows if not x[3][j]]
        assert times and 0<=times[0]-t<.15,times[:2]
        onset.append(times[0])
        for row in rows:
            f=max(0,min(1,(row[2][j]-t)/3))
            assert abs(row[5][j][2]-(2000+800*f*f*(3-2*f)))<3,row
        assert math.dist(rows[-1][4][j],rows[-1][5][j])<31
    trace.append(("lift clocks",onset))
    assert max(onset)-min(onset)<.15
    assert all(abs(row[2][0]-row[1])<.095 for row in rows)
    assert all(prop(replica(w,rider),"bInFlight") and prop(replica(w,rider),"bHasSandbag") for w in worlds())
    if mode=="capture":await shot(next(w for w in worlds() if pid(local(w))==rider),"lift")

def drive(w,direction,*,jump=False,brake_at=0.,edge=(0.,0.)):
    # Owner tick submits one normalised vector. Python never pumps input in a polling loop.
    pawn=local(w)
    length=math.hypot(*direction)
    assert length>0
    pawn.call_method('DevInput',(V(*(a/length for a in direction),0),jump,brake_at,*edge))
    return pawn


async def approach(pair,gm):
    # Independent bits: index, start, submission order, machine pair, solo owner.
    sides=[(-1 if (case//2+j)%2 else 1) for j in range(2)]
    ids=[pid(local(w)) for w in pair]
    who=[int(bool(case&16))] if mode=='solo' else [0,1]
    for j in who:force(ids[j],(1990,sides[j]*440,2027))
    if mode=='ghost':
        for w in worlds():
            for i in ids:
                replica(w,i).capsule_component.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_IGNORE)
    await asyncio.sleep(.8)
    pawns=[local(w) for w in pair]
    auth=[replica(host(),i) for i in ids]
    for j in who:assert math.dist(vector(pawns[j]),(1990,440*sides[j],2027))<6
    start=log_file().stat().st_size
    begin=now()
    order=list(reversed(who)) if case&4 else who
    times=[prop(carts(w)[1],'DrawClock') for w in pair]
    view=[vector(carts(w)[1]) for w in pair]
    if mode=='sharedview':
        k=times.index(min(times))
        times,view=[times[k]]*2,[view[k]]*2
    before=[prop(b,'LastBounceTime') for b in auth]
    for j in order:
        xy=vector(pawns[j])
        direction=(0,-sides[j]) if mode not in ('mirror','sharedview') else (view[j][0]-xy[0],view[j][1]-xy[1])
        drive(pair[j],direction,jump=True,brake_at=.68)
    rows=[]
    last=-1
    machines=[host()]+[w for w in worlds() if w!=host()]
    close=prop(carts(host())[1],'LiftAt')
    while now()<close+.85:
        frame=G.get_time_seconds(host())
        if frame!=last:
            last=frame
            rows.append(dict(t=now()-begin,at=prop(gm,'Cut'),owner=list(map(vector,pawns)),server=list(map(vector,auth)),
                    seats=[sitters(w,1) for w in machines],guard=[prop(b,'GuardEnd') for b in auth],
                    bounced=[prop(b,'LastBounceTime') for b in auth],input=[prop(b,'DevFrames') for b in pawns],
                    tick=[prop(b,'DevTicks') for b in pawns],moves=[prop(b,'MoveSeq') for b in auth]))
        await asyncio.sleep(.006)
    (folder/'approach.json').write_text(json.dumps(rows))
    finals=[[i for i in ids if prop(replica(w,i),'bInFlight')] for w in machines]
    claims=[x['seats'][0][0] for x in rows if x['seats'][0]]
    exits=[(a['t'],a['seats'][0]) for a,b in zip(rows,rows[1:]) if a['seats'][0] and a['seats'][0]!=b['seats'][0]]
    with log_file().open('rb') as f:
        f.seek(start)
        lines=f.read().decode(errors='replace').splitlines()
    events=[l for l in lines if any('|'+kind+'|' in l for kind in ('arrival','seat','exit','draw','bumped','throw','missing'))]
    hits=[int(l.split('|bumped|')[1].split('|')[0]) for l in events if '|bumped|' in l]
    first=next((int(l.split('|seat|')[1].split('|')[0]) for l in events if '|seat|' in l),claims[0] if claims else None)
    crosses=[prop(b,'DevCrossAt') for b in pawns]
    result=dict(case=case,lag=lag,mode=mode,ids=ids,sides=sides,machines=[w.get_path_name() for w in machines],
            racers=[machines.index(w) for w in pair],who=who,view=times,order=order,owner_cross=crosses,
            first=first,exits=exits,final=finals,events=events,before=before,after=rows[-1]['bounced'],
            guarded=[sum(bool(x['seats'][0]==[i] and x['guard'][j]>x['at']+prop(state(host()),'Epoch')) for x in rows) for j,i in enumerate(ids)],
            bumped=[hits.count(i) for i in ids],**counts(start))
    result['setup']=all(0<rows[-1]['input'][j]<rows[-1]['tick'][j] and rows[-1]['moves'][j]>0 for j in who)
    result['gameplay']=bool(first in ids and len(finals[0])==1 and any(result['guarded']) and
        all(x==finals[0] for x in finals+rows[-1]['seats']) and all(len(s)<=1 for row in rows for s in row['seats']))
    result['movement']=not (result['errors'] or result['ignored'] or result['stuck'])
    (folder/"mirror.json").write_text(json.dumps(result))
    trace.append(result)
    if not result['setup']:setup_failures.append("owner input or accepted moves missing")
    assert result['gameplay'],result
    if mode=='ghost':assert before==result['after'],result
    if mode=='solo':assert finals[0]==[ids[who[0]]]
    if mode=='sharedview':assert times[0]==times[1] and view[0]==view[1]


async def ramp_check(index):
    pawn=local(host())
    for i,(r,run,angles,_,_) in enumerate(arena.TIERS):
        for angle in angles:
            x,y=arena.xy(1,angle)
            force(index,((r+run+45)*x,(r+run+45)*y,2027+300*i))
            start=now()
            drive(host(),(-x,-y))
            await wait(lambda:pawn.get_actor_location().z>=2324+300*i,2.5,'crest')
            pawn.call_method('DevHold',(True,True))
            await asyncio.sleep(.28)
            assert pawn.character_movement.is_moving_on_ground()
            assert pawn.get_actor_location().z>=2322+300*i
            drive(host(),(-y,x),brake_at=.2)
            await asyncio.sleep(.4)
            pawn.call_method('DevHold',(False,True))
            trace.append(('ramp, brake, turn',i,angle,vector(pawn),now()-start))
            assert pawn.get_actor_location().z>=2322+300*i
    force(index,(*arena.xy(1850,100),2027))
    drive(host(),arena.xy(-1,100),jump=True)
    peak=0
    start=now()
    while now()-start<1.6:
        peak=max(peak,pawn.get_actor_location().z)
        await asyncio.sleep(.005)
    pawn.call_method('DevHold',(False,True))
    assert 2250<peak<2320,peak
    trace.append(('flat cliff jump',peak))


async def skip_check(ids):
    # One column of the matrix per PIE world. Case identifies tier, contact and reversed machine roles.
    tier=case&3
    assert tier<3
    reversed_roles=bool(case&4)
    a,b=([w for w in worlds() if w!=host()][0],host()) if reversed_roles else (host(),next(w for w in worlds() if w!=host()))
    runner,partner=pid(local(a)),pid(local(b))
    r,run,angles,_,support=arena.TIERS[tier]
    z=2027+tier*300
    trials=[]
    angle=(100,85,42)[tier]
    x,y=arena.xy(1,angle)
    def point(d,tan=0,h=0):return ((r+d)*x-tan*y,(r+d)*y+tan*x,z+h)
    cases=[(side,delay) for side in ('front','rear','side') for delay in (-.08,0.,.08)]
    cases+=[(side,0) for side in ('ram','stack','edge','crest','diagonal')]
    for side,delay in cases:
        contact=side in ('front','rear','side','ram','stack')
        if side in ('crest','diagonal'):
            # Launch on a real ramp. A legal arrival on its own deck isn't a shortcut.
            x1,y1=arena.xy(1,angles[0])
            d=60 if side=='crest' else 170
            force(runner,((r+d)*x1,(r+d)*y1,z+300*(1-d/run)+6))
            direction=(-x1,-y1) if side=='crest' else (-x1-y1*.8,-y1+x1*.8)
        else:
            force(runner,point(32 if side=='edge' else 160,0,52 if side=='stack' else 0))
            direction=(-x,-y)
        start2={'front':point(55),'rear':point(285),'side':point(160,126),'ram':point(305),'stack':point(160)}
        force(partner,start2.get(side,point(340,155)))
        await asyncio.sleep(.45)
        stamps=[prop(replica(host(),i),'LastBounceTime') for i in (runner,partner)]
        boosted=b if side=='ram' else a
        last=prop(replica(host(),pid(local(boosted))).get_controller(),'LastBoostTime')
        target=tier+1 if side in ('crest','diagonal') else tier
        edge=(arena.TIERS[target][0],2322+target*300) if target<3 else (0,0)
        owner=drive(a,direction,edge=edge)
        if side in ('rear','ram'):owner.call_method('DevHold',(True,True))
        server=replica(host(),runner)
        if contact:
            drive(b,(x,y) if side=='front' else (y,-x) if side=='side' else (-x,-y))
        t0=now()
        rows=[]
        jump_at=hit=None
        pressed=None
        lastframe=-1
        while now()-t0<1.8:
            t=now()-t0
            if G.get_time_seconds(host())==lastframe:
                await asyncio.sleep(.004)
                continue
            lastframe=G.get_time_seconds(host())
            bounced=[prop(replica(host(),i),'LastBounceTime') for i in (runner,partner)]
            if hit is None and bounced!=stamps:hit=t
            if jump_at is None and (not contact or side in ('stack','ram') or
                    (delay<0 and t>=.04) or (hit is not None and t>=hit+delay)):
                owner.call_method('DevHold',(True,False))
                owner.jump()
                jump_at=t
            if side in ('ram','crest') and not pressed:
                pc(boosted).set_control_rotation(u.Rotator(yaw=angle+180 if side=='ram' else angles[0]+180))
                pressed=asyncio.create_task(key(boosted,'LeftShift'))
            pos=vector(server)
            grounded=server.character_movement.is_moving_on_ground()
            rows.append((t,pos,grounded,bounced,bool(edge[0] and grounded and math.hypot(*pos[:2])<=edge[0]+24 and pos[2]>=edge[1])))
            await asyncio.sleep(.004)
        if pressed:await pressed
        for w in (a,b):local(w).call_method('DevHold',(False,True))
        used=prop(replica(host(),pid(local(boosted))).get_controller(),'LastBoostTime')>last
        landed=prop(owner,'DevEdge') or any(row[-1] for row in rows)
        setup=(not contact or (hit is not None and jump_at is not None)) and (not pressed or used)
        if side in ('front','rear','side') and setup:
            setup=(jump_at<hit if delay<0 else jump_at==hit if delay==0 else jump_at>hit)
        row=dict(side=side,tier=tier,reverse=reversed_roles,delay=delay,hit=hit,jump=jump_at,boost=used,
                 landed=landed,setup=setup,samples=rows)
        trials.append(row)
        (folder/'skip.json').write_text(json.dumps(trials))
        if not setup:setup_failures.append((tier,side,delay,'missed input/contact'))
        if landed:failures.append((tier,side,delay,'grounded shortcut'))
        trace.append({k:v for k,v in row.items() if k!='samples'})


async def camp(ids):
    # Forced staging, then normal owner movement across the opening.
    w=host() if not case&8 else next(w for w in worlds() if w!=host())
    ball=pid(local(w))
    variant=case%8
    await wait(lambda:now()>24.9,30,'landing lead')
    force(ball,((0,114,116,116,116,116,146,146)[variant],0,2927),drop=False)
    await wait(lambda:now()>25.98,3,'edge')
    if variant>=3:
        drive(w,(-1,0),jump=variant in (5,7))
        if variant in (4,6):await key(w,'LeftShift')
    await wait(lambda:prop(G.get_game_mode(host()),'Cut')>=26.3,3,'admission')
    b=replica(host(),ball)
    assert prop(b,'LastSeat')<0 or prop(b,'LastSeat')>=26.25
    if variant<2:assert prop(b,'ThrowAt')>0
    await asyncio.sleep(.65)
    assert all(sitters(x,4)==sitters(host(),4) for x in worlds())


async def departures(ids):
    # True network departure from a client world, independent of local-player removal.
    remote=next(w for w in worlds() if w!=host())
    index=pid(local(remote))
    slot=4 if case==2 else 1
    if slot==4:await wait(lambda:now()>26.6,33,'gold open')
    force(index,(0,0,2927) if slot==4 else (1990,0,2027))
    await wait(lambda:all(sitters(w,slot)==[index] for w in worlds()),3,'occupant')
    if case==1:await wait(lambda:prop(replica(host(),index),'bInFlight'),20,'airborne')
    survivors=[w for w in worlds() if w!=remote]
    u.SystemLibrary.execute_console_command(remote,'disconnect',pc(remote))
    await wait(lambda:all(index not in roster(w) and index not in sitters(w,slot) for w in survivors),8,'network leave')
    assert all(len(roster(w))==count-1 and prop(carts(w)[slot],'Seats')==layout(count)[slot-1] for w in survivors)
    trace.append(('remote left',index,slot,case))


async def join_edge(gm):
    when=(37.9,38.1,39.6)[case]
    await wait(lambda:now()>=when,43,'late join boundary')
    joiner=G.create_player(host(),-1,True)
    await wait(lambda:joiner.get_controlled_pawn() and prop(joiner.get_controlled_pawn(),'player_state'),3,'join possessed')
    i=pid(joiner.get_controlled_pawn())
    trace.append(('forced join',when,now(),i,prop(gm,'Ending')))
    await wait(lambda:all(prop(state(w),'Phase')==2 and i in roster(w) for w in worlds()),5,'late result')
    for w in worlds():
        assert (roster(w)[i][1]==0)==(case>0)
        if case>0:assert prop(replica(w,i),'Frozen')
    await wait(lambda:prop(state(host()),'Phase')==0,35,'next lobby')
    gm.call_method('DevRelease')
    await wait(lambda:all(prop(state(w),'Phase')==1 and not prop(replica(w,i),'Frozen') for w in worlds()),30,'next GO')


async def bag_edges(gm,ids):
    force(ids[0],(1990,0,2027))
    await wait(lambda:prop(local(host()),'bInFlight'),21,'first lift')
    when=(36.7,36.9,37.9)[case]
    await wait(lambda:now()>=when,27,'release')
    pawn=local(host())
    released=now()
    gm.call_method('DropSandbag',(pawn,V(0,0,2000)))
    assert prop(pawn,'bHasSandbag')==(case!=0)
    trace.append(('forced server release',released,prop(pawn,'bHasSandbag')))
    if not case:
        cls=u.load_class(None,'/Game/BallMania/Minigames/UpAndAway/BP_UA_Sandbag.BP_UA_Sandbag_C')
        bag,=G.get_all_actors_of_class(host(),cls)
        assert prop(bag,'LandAt')<=prop(state(host()),'Epoch')+38
        assert math.dist(prop(bag,'StartPos').to_tuple()[:2],prop(bag,'EndPos').to_tuple()[:2])<=1201
        await wait(lambda:prop(bag,'Landed'),2,'effective impact')


def movement_report(data):
    """Retain each warning and tie it to the last known move on that pawn."""
    rows=[]
    latest={}
    launch={}
    settling={}
    names=set()
    for line in data.decode(errors='replace').splitlines():
        m=re.search(r'BP_UA_Ball_C_\d+',line)
        if not m:continue
        pawn=m.group()
        if 'UA_SETTLE|' in line:
            settling[pawn]=float(line.split('UA_SETTLE|')[1].split('|')[1])+.65
        if 'UA_LAUNCH|' in line:
            launch[pawn]=latest.get(pawn,0)
            rows.append(dict(pawn=pawn,phase='launch',line=line))
        if 'UA_MOVE|' in line:
            fields=line.split('UA_MOVE|',1)[1].split('|')
            latest[pawn]=float(fields[3])
            names.add(pawn)
        muted='is set to ignore error checks' in line
        if not (muted or 'Server: Error for' in line or 'is stuck and failed to move' in line):continue
        stamp=latest.get(pawn)
        since=(stamp or 0)-launch.get(pawn,-100)
        phase=('disabled' if muted else 'launch' if since<=.14 else 'recovery' if since<=1.35
               else 'settling' if pawn in settling and (stamp or 0)<=settling[pawn]
               else 'pre-move' if stamp is None else 'active')
        rows.append(dict(pawn=pawn,phase=phase,at=stamp,line=line,warning=True))
    (folder/'movement.json').write_text(json.dumps(rows,indent=1))
    return dict(pawns=sorted(names),ignored=data.count(b'is set to ignore error checks'),
            corrections=data.count(b'Server: Error for'),stuck=data.count(b'is stuck and failed to move'),
            unchecked=data.count(b"|unchecked|"),
            active_faults=sum(1 for r in rows if r.get('warning') and r['phase'] not in ('settling','pre-move')),
            settlement=sum(1 for r in rows if r['phase'] in ('settling','pre-move')))


async def order_check(gm,ids):
    # Synthetic segments. Paired fixtures are followed by live movement in other modes.
    fixture(gm,ids)
    b=replica(host(),ids[0])
    for phase in range(0,50,5):
        for p,q,hit in [((-45,0,100),(45,0,100),True),((-45,0,415),(45,0,415),False),
                        ((0,0,410),(0,0,380),True),((-45,0,-100),(45,0,5),False),
                        ((45,0,420),(15,0,370),True),((-45,30,100),(45,30,100),False)]:
            t=prop(state(host()),'Epoch')+phase/1000.
            b.call_method('DevSweep',(V(*p),V(*q),t))
            assert prop(b,'HasCross')==hit,(phase,p,q)
            if hit:assert t<=prop(b,'Arrival')<=prop(b,'LeaveAt')<=t+.05001
    b.call_method('ResetTrail')
    trace.append('Forced 60 chord checks including complete transits, misses and vertical entry')


async def tie_return(ids):
    # Force staging, not placements or awards. Cases 2 all empty, 3 empty gold,
    # 4 half-full B1, 5 a boarded local leaver, 6 the four-player gap regression.
    server=host()
    gm=G.get_game_mode(server)
    ids=ids.copy()
    if case==5:
        extra=G.get_player_controller(server,1)
        departed=pid(extra.get_controlled_pawn())
        force(departed,(1990,0,2027))
        await wait(lambda:all(sitters(w,1)==[departed] for w in worlds()),3,'seated leaver')
        G.remove_player(extra,True)
        ids.remove(departed)
        await wait(lambda:all(departed not in roster(w) and not sitters(w,1) for w in worlds()),6,'leaver removed')
        trace.append(('forced local leave',departed,ids))
    expected={i:1 for i in ids}
    if case!=2:
        if case==6:
            assert len(ids)==4
            force(ids[2],(1990,0,2027))
            await wait(lambda:all(sitters(w,1)==[ids[2]] for w in worlds()),3,'hill history')
            force(ids[2],(*arena.xy(1800,55),2027))
            await wait(lambda:all(not sitters(w,1) for w in worlds()),3,'vacated')
        force(ids[1],(1990,0,2027))
        await wait(lambda:all(prop(replica(w,ids[1]),'bInFlight') for w in worlds()),20,'actual B1 rider')
        assert all(sitters(w,1)==[ids[1]] for w in worlds())
        if case==4:assert prop(carts(server)[1],'Seats')==2
        expected={i:(1 if i==ids[1] else 2 if case!=6 or i==ids[2] else 3) for i in ids}
    snapshots=[]
    await wait(lambda:all(prop(state(w),'Phase')==2 for w in worlds()),45,'natural result')
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        marks=[prop(state(w),'RollOffState') for w in worlds()]
        snapshots.append(marks)
        if all(m==5 for m in marks):break
        await asyncio.sleep(.04)
    await asyncio.sleep(.45)
    orders=[]
    for w in worlds():
        order=list(prop(state(w),'FinalOrder'))
        stats=[(prop(p,'BallIndex'),prop(p,'Placement'),prop(p,'ResolvedRank'),prop(p,'RoundWins'),
                prop(p,'CookiesWon'),prop(p,'MatchPoints')) for p in order]
        trace.append(('final rows',w.get_path_name(),stats))
        assert len(order)==len(ids) and {r[0]:r[1] for r in stats}==expected
        assert [r[2] for r in stats]==list(range(1,len(ids)+1))
        assert [r[3] for r in stats]==[1]+[0]*(len(ids)-1)
        assert prop(state(w),'WinnerBall')==replica(w,stats[0][0])
        if mode!='board':
            assert [r[4] for r in stats]==[10,7,5,4,3,2][:len(ids)]
            assert [r[5] for r in stats]==[10,7,5,4,3,2][:len(ids)]
        orders.append([r[0] for r in stats])
    assert all(o==orders[0] for o in orders) and all(any(row[j] in (1,2,3) for row in snapshots) for j in range(windows))
    trace.append(('resolved orders',orders))
    await shot(server,'settled')
    # The host can be embedded in the editor viewport. Keep a client HUD
    # capture once the counters have had another second to animate.
    await asyncio.sleep(1.05)
    if all(w.get_name().endswith('UpAndAway') for w in worlds()):
        await shot(next(w for w in worlds() if w!=server),'settled-client')
    if mode=='board':
        await wait(lambda:len(worlds())==windows and all('Board_' in x.get_name() and state(x) for x in worlds()),45,'board return')
        await asyncio.sleep(2)
        actual=[[prop(p,'BallIndex') for p in prop(state(w),'Order')] for w in worlds()]
        trace.append(('board order',actual))
        assert all(o==orders[0] for o in actual)
        await board_rolls(orders[0])



async def flight(ids):
    """Full flight including the second, drifting segment. Forced boarding only."""
    rider=ids[1]
    force(rider,(1990,0,2027))
    await wait(lambda:all(sitters(w,1)==[rider] for w in worlds()),3,'flight setup')
    wlist=[host()]+[w for w in worlds() if w!=host()]
    carts1=[carts(w)[1] for w in wlist]
    balls=[replica(w,rider) for w in wlist]
    t=prop(carts1[0],'LiftAt')
    await wait(lambda:now()>t-.65,19,'flight start')
    rows=[]
    while now()<t+15.85:
        cut=prop(G.get_game_mode(host()),'Cut')
        rows.append([cut,[(prop(a,'DrawClock'),prop(a,'CanBoard'),vector(a),vector(b),prop(b,'bInFlight'),prop(b,'RideSeat'))
                          for a,b in zip(carts1,balls)]])
        await asyncio.sleep(.01)
    (folder/'flight.json').write_text(json.dumps(rows))
    for j,w in enumerate(wlist):
        closed=False
        prior=-1
        onset=None
        errors=[]
        offsets=[]
        for cut,row in rows:
            clock,open_,centre,pos,flying,seat=row[j]
            assert clock>=prior and not (closed and open_)
            prior=clock
            if not open_ and onset is None:onset=clock
            closed=not open_
            if clock>t+.55:
                assert flying
                rad=0 if prop(carts1[j],'Seats')==1 else 32
                expected=(centre[0]+rad*math.cos(math.radians(120*seat)),centre[1]+rad*math.sin(math.radians(120*seat)),centre[2]+27)
                errors.append(math.dist(expected,pos))
            offsets.append(1000*(clock-cut))
        trace.append(('flight',w.get_name(),onset,max(errors),min(offsets),statistics.median(offsets),max(offsets)))
        assert prior>=t+15 and onset is not None and abs(onset-t)<.15 and max(errors)<3


async def board_rolls(order):
    # Exercise real board roll logic. Short-circuit the movement after the roll is visible.
    for i,expected in enumerate(order):
        await wait(lambda:all(prop(state(w),'Stage')==1 and prop(state(w),'TurnPlayer') for w in worlds()),12,'next roller')
        for w in worlds():
            assert prop(prop(state(w),'TurnPlayer'),'BallIndex')==expected
            assert prop(state(w),'BonusSides')==([6,3][i] if i<2 else 0)
        gm=G.get_game_mode(host())
        gm.call_method('RequestRoll',(prop(state(host()),'TurnPlayer'),))
        await wait(lambda:all(prop(state(w),'Stage')==11 for w in worlds()),3,'roll broadcast')
        values=[(prop(state(w),'Dice'),prop(state(w),'BonusFace')) for w in worlds()]
        assert all(x==values[0] for x in values)
        assert 1<=values[0][0]<=6 and (1<=values[0][1]<=[6,3][i] if i<2 else values[0][1]==0)
        trace.append(('forced RequestRoll, travel skipped',expected,values))
        if i+1<len(order):
            gm.call_method('ClearTurnTimers')
            gm.call_method('EndTurn')


def check_fences(big):
    for w in worlds():
        for tag,num,enabled in [('NoExtensionWall',36,not big),('ExtensionWall',42,big)]:
            walls=G.get_all_actors_with_tag(w,tag)
            assert len(walls)==num
            for wall in walls:
                c=wall.static_mesh_component
                blocks=wall.get_actor_enable_collision() and c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION
                assert bool(blocks)==enabled,(w.get_name(),tag,wall.get_name(),blocks,enabled)
                if enabled:assert c.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)==u.CollisionResponseType.ECR_BLOCK
                assert c.get_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA)==u.CollisionResponseType.ECR_IGNORE


async def group_impact(gm,ids):
    """Forced impacts in reverse spawn order, two adjacent ledges and a snapshot victim."""
    target=ids[0]
    upper=bool(case&2)
    victim=(1650,0,2327) if upper else (1750,0,2027)
    # Use a clear part of the cliff, away from all ramps and stair meshes.
    victim=(*arena.xy(victim[0],100),victim[2])
    force(target,victim)
    await asyncio.sleep(.85)
    b=replica(host(),target)
    old=prop(b,'Serial')
    stamp=G.get_time_seconds(host())+1.2
    cls=u.load_class(None,'/Game/BallMania/Minigames/UpAndAway/BP_UA_Sandbag.BP_UA_Sandbag_C')
    points=[(*arena.xy(1750 if upper else 1650,100),2000 if upper else 2300)]
    if not case&4:points.extend([(victim[0]+d,victim[1],victim[2]-27) for d in (-30,30)])
    bags=[]
    for n,pt in enumerate(points[::-1] if case&1 else points):
        gm.call_method('DevBag',(V(*pt),stamp+(.08*n if case&8 else 0),replica(host(),ids[1+n%2])))
    bags=G.get_all_actors_of_class(host(),cls)
    assert len(bags)==len(points)
    await wait(lambda:all(prop(a,'Landed') for a in bags),3,'impacts')
    launches=prop(b,'Serial')-old
    trace.append(('forced impacts',case,points,launches))
    if case&4:assert launches==0
    elif not case&8:assert launches==1


async def aim_check(ids):
    w=next(w for w in worlds() if w!=host())
    rider=pid(local(w))
    force(rider,(1990,0,2027))
    await wait(lambda:prop(pc(w),'Aiming'),22,'remote aiming')
    await asyncio.sleep(.5)
    await key(w,'A',.55)
    offset=prop(pc(w),'OffsetXY').to_tuple()
    assert 300<math.hypot(*offset[:2])<770
    await shot(w,'aim-off-centre')
    before=prop(pc(w),'AimPoint').to_tuple()
    await key(w,'LeftShift')
    cls=u.load_class(None,'/Game/BallMania/Minigames/UpAndAway/BP_UA_Sandbag.BP_UA_Sandbag_C')
    await wait(lambda:all(G.get_all_actors_of_class(q,cls) for q in worlds()),1.5,'bag replication')
    for q in worlds():
        bag,=G.get_all_actors_of_class(q,cls)
        assert math.dist(before,prop(bag,'EndPos').to_tuple())<6
    trace.append(('noncentral bag',before,offset))



async def play():
    server=host()
    remotes=[w for w in worlds() if w!=server]
    client,other=remotes[0],remotes[-1]
    gm,gs=G.get_game_mode(server),state(server)
    assert gm.get_class().get_name()=="BP_MG_UpAndAway_GM_C"
    command("NetEmulation.PktLag %d"%lag)
    command("p.NetShowCorrections 1")
    gm.call_method("DevRelease")
    if prop(gs,"LobbyOpen"):gm.call_method("StartMatch")
    trace.append(("forced start release",mode,count,lag))
    await wait(lambda:planned(count),6,"seat plan")
    assert prop(gs,'DevAuto')==0,"Stand Still required"
    async def add_local(w):
        slot=G.get_num_local_player_controllers(w)
        added=G.create_player(w,-1,True)
        # Networked split controllers arrive asynchronously. The immediate
        # return value can be null even though the server added the player.
        await wait(lambda:G.get_num_local_player_controllers(w)>slot and G.get_player_pawn(w,slot),5,'new local possession')
        actual=G.get_player_controller(w,slot)
        assert actual and (not added or actual==added)
        trace.append(('local player controller resolved',w.get_name(),slot,bool(added),actual.get_name()))
        return actual
    if mode=='shrink':
        extra=G.get_player_controller(server,1)
        assert count in (3,7) and extra
        await wait(lambda:prop(gs,'Countdown')==1,25,'last countdown tick')
        G.remove_player(extra,True)
        await wait(lambda:all(prop(state(w),'LiveCount')==count-1 for w in worlds()),4,'live shrink')
        if count==3:
            assert all(prop(state(w),'Phase')==0 and prop(state(w),'LobbyOpen') for w in worlds())
        else:assert planned(count-1)
        G.create_player(server,-1,True)
        await wait(lambda:planned(count),5,'restored party')
        gm.call_method("StartMatch")
    if mode=="roster" and case!=2:
        extra=await add_local(client if case else server)
        await wait(lambda:planned(count+1),4,"countdown growth")
        # The extension consumes its replicated flag on a 250 ms timer.
        await asyncio.sleep(.4)
        check_fences(count+1>=9)
        spots=[vector(replica(server,i)) for i in roster(server)]
        assert len(set(spots))==count+1 and all(abs(math.hypot(x,y)-(2000 if count>=8 else 1800))<4 for x,y,z in spots)
        trace.append(('countdown before removal',[len(roster(w)) for w in worlds()]))
        G.remove_player(extra,True)
        await asyncio.sleep(.45)
        trace.append(('countdown after removal',[len(roster(w)) for w in worlds()]))
        await wait(lambda:planned(count),4,"countdown shrink")
        assert prop(gs,"Phase")==0
    pair=[server,client] if not (case&8) else [client,other]
    if mode in chases:
        assert count==3 and prop(gs,'Phase')==0
        machines=pair+[w for w in worlds() if w not in pair]
        auth=[replica(server,pid(local(w))) for w in machines]
        for j,b in enumerate(auth):gm.call_method("DevIndex",(b,((j+case)%2 if j<2 else 2)))
        await wait(lambda:all(pid(local(w))==((j+case)%2 if j<2 else 2) for j,w in enumerate(machines)),3,"mirrored identities")
    if mode=='brief':
        await wait(lambda:prop(gs,'Countdown')>0,14,'countdown')
        await shot(client,'intro')
    await wait(lambda:all(prop(state(w),"Phase")==1 and prop(state(w),"Epoch")>0 for w in worlds()),40,"natural countdown")
    await asyncio.sleep(.55)
    check_hud(count)
    assert planned(count)
    if mode=='shrink':
        assert len(roster(server))==count
        return
    ids=[pid(local(w)) for w in (server,client,other)]
    ids.extend(sorted(set(roster(server))-set(ids)))
    h,c,d=ids[:3]
    trace.append(("machines host/client/other then extra",ids,layout(count)))
    if mode in chases:return await approach(pair,gm)
    if mode=="brief":
        await shot(client,'playing')
        return
    if mode=='capture':
        await asyncio.sleep(2.1)
        force(c,(1990,0,2027))
        await wait(lambda:all(sitters(w,1)==[c] for w in worlds()),3,'seat for photos')
        # Capturing a viewport can block a movement frame for over 200 ms.
        # Keep the seated still and the measured flight in separate sessions.
        if case==0:
            await asyncio.sleep(.68)
            await shot(client,'seated')
        else:
            await lift_check(c)
        return
    if mode=="feedback":
        await asyncio.sleep(2)
        ball=replica(server,c)
        for tone,words in enumerate(("SEATED!","THROWN OUT!","AWAY! 2ND")):
            ball.call_method("Tell",(words,tone))
        ball.call_method("Notice",(prop(ball,"Serial"),"DUPLICATE",2))
        await asyncio.sleep(.38)
        trace.append("forced three notices and one repeated serial")
        for w in (server,client,other):
            pops=[o for o in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
                  if o.is_in_viewport() and o.get_owning_player()==pc(w) and o.get_name().startswith("WBP_Pop_")]
            colors=[prop(prop(o,"PopPill"),"Colour") for o in pops]
            pos=[prop(o,"render_transform").translation.y for o in pops]
            trace.append((pid(local(w)),pos,[(v.r,v.g,v.b) for v in colors]))
            if w==client:
                await shot(w,"events")
                assert len(pops)==3 and len(set(pos))==3
                assert sorted(round(v.g,2) for v in colors)==[.03,.58,1.]
            else: assert not pops
        return
    if mode=="input":
        for w in (server,client):
            b=local(w)
            before=vector(b)
            await key(w,"W",.6)
            after=vector(b)
            controller=replica(server,pid(b)).get_controller()
            stamp=prop(controller,'LastBoostTime')
            await key(w,"LeftShift",.2)
            await asyncio.sleep(.25)
            trace.append(("W, Shift",pid(b),math.dist(before,after),stamp,prop(controller,'LastBoostTime'),prop(pc(w),'bCanBoost'),prop(pc(w),'bCustomMove')))
        assert all(r[2]>20 and r[4]>r[3] for r in trace if r[0]=="W, Shift")
        return
    if mode=="skip":return await skip_check(ids)
    if mode=="ramps":return await ramp_check(h)
    if mode=="roster":
        extra=await add_local(client if case else server)
        await wait(lambda:all(len(roster(w))==count+1 for w in worlds()),5,"mid-round join")
        await asyncio.sleep(.5)
        check_hud(count+1)
        check_fences(count>=9)
        ball=extra.get_controlled_pawn()
        assert not prop(ball,"Frozen") and prop(ball,"SeatedIn")==0 and planned(count)
        assert abs(math.hypot(*vector(ball)[:2])-(2000 if count>=9 else 1800))<5
        trace.append(('mid-round entrant',pid(ball),vector(ball),[len(roster(w)) for w in worlds()]))
        G.remove_player(extra,True)
        await wait(lambda:all(len(roster(w))==count for w in worlds()),4,"departure")
        assert planned(count)
        check_fences(count>=9)
        check_hud(count)
        return
    if mode=="order":return await order_check(gm,ids)
    if mode=="flight":return await flight(ids)
    if mode=="aim":return await aim_check(ids)
    if mode=="impact":return await group_impact(gm,ids)
    if mode=="camp":return await camp(ids)
    if mode=="depart":return await departures(ids)
    if mode=="join_edge":return await join_edge(gm)
    if mode=="deadline":return await bag_edges(gm,ids)
    if mode in ('showdown','board','places') and case>=2:return await tie_return(ids)
    if mode=="habits":
        assert len(ids)==4 and windows==3
        idle=ids[-1]
        booster=replica(server,c).get_controller()
        stamp=prop(booster,"LastBoostTime")
        force(d,(1990,0,2027))
        await wait(lambda:all(sitters(w,1)==[d] for w in worlds()),2,"stationary B1")
        boost=asyncio.create_task(key(client,"LeftShift",36))
        peak=0
        for _ in range(2):
            await key(other,"SpaceBar",.15)
            began=now()
            while now()-began<1.6:
                peak=max(peak,vector(local(other))[2])
                assert all(sitters(w,1)==[d] for w in worlds())
                await asyncio.sleep(.045)
        assert peak>2200,peak
        force(h,(1990,0,2215))
        await wait(lambda:all(sitters(w,1)==[h] and prop(replica(w,d),"SeatedIn")==0 for w in worlds()),2,"steal after jumping")
        await wait(lambda:all(prop(state(w),"Phase")==2 for w in worlds()),44,"empty summit")
        await boost
        await asyncio.sleep(.7)
        trace.append(("forced basket jumps then challenge, idle and held boost",peak,stamp,prop(booster,"LastBoostTime"),roster(server)))
        assert prop(booster,"LastBoostTime")>stamp
        assert all(roster(w)==roster(server) for w in worlds())
        assert roster(server)[idle][2]=="Never seated" and roster(server)[idle][1]==max(row[1] for row in roster(server).values())
        assert all(1<=row[1]<=count for row in roster(server).values())
        return
    if mode=="lazy":
        # No forced score or placement. Case 0 idle, 1 jump, 2 boost, 3 wander.
        pawn=local(client)
        controller=replica(server,c).get_controller()
        before=prop(controller,"LastBoostTime")
        press=asyncio.create_task(key(client,("SpaceBar" if case==1 else "LeftShift"),37)) if case in (1,2) else None
        peak=0
        while prop(gs,"Phase")==1:
            if case==3:pawn.add_movement_input(V(math.sin(now()),math.cos(now()),0),1.,True)
            peak=max(peak,pawn.get_actor_location().z)
            await asyncio.sleep(.02)
        if press:await press
        await asyncio.sleep(.65)
        if case==1:assert peak>2160
        if case==2:assert prop(controller,"LastBoostTime")>before
        assert all(roster(w)==roster(server) and all(1<=r[1]<=count for r in roster(w).values()) for w in worlds())
        trace.append(("lazy",case,peak,roster(server)))
        return
    if mode in ("lobby","dev"):trace.append("continue from menu through natural results")
    if mode=='rematch':
        old=prop(gs,"Epoch")
        gm.call_method('FinishMinigame')
        await wait(lambda:prop(gs,'Phase')==0,25,'free play reset')
        gm.call_method('DevRelease')
        await wait(lambda:all(prop(state(w),'Phase')==1 and prop(state(w),"Epoch")>old for w in worlds()),35,'second start')
        assert planned(count)
        for w in worlds():
            assert len(carts(w))==4 and not any(sitters(w,i) for i in range(1,5))
            assert len(G.get_all_actors_of_class(w,u.Character))==count
        check_hud(count)
        trace.append('forced finish, automatic NewRound, clean second start')
        return
    if mode=="split":
        await asyncio.sleep(2.)
        split=next(w for w in worlds() if G.get_num_local_player_controllers(w)==2)
        await shot(split,"split")
        assert G.get_num_local_player_controllers(split)==2
    if count>3:
        cap=layout(count)[0]
        if count==12:
            for j,i in enumerate(ids):
                a=2*math.pi*j/12
                force(i,(1990+145*math.cos(a),145*math.sin(a),2027))
            await asyncio.sleep(2.4)
            await shot(client,"crowd")
            cam=dict(location=dict(x=2650.,y=-520.,z=2490.),rotation=dict(pitch=-27.,yaw=142.,roll=0.),fOV=63.)
            result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":client.get_path_name()},
                                   camera=cam,mode="Lit",options=dict(width=1280,height=720,screenPercentage=1))
            (folder/"crowd-wide.png").write_bytes(base64.b64decode(result["image"]["data"]))
            await asyncio.sleep(.85)  # Let the normal move stream resume after the capture hitch.
        winners=ids[:cap]
        for j,index in enumerate(winners):
            a=2*math.pi*j/cap
            r=0 if cap==1 else 33
            force(index,(1990+r*math.cos(a),r*math.sin(a),2027))
        await wait(lambda:all(sitters(w,1)==sorted(winners) for w in worlds()),1,"full basket")
        # Entry starts high above the basket. Wait until the previous entrants
        # are below the rim so the next fixture does not spawn inside them.
        await wait(lambda:all(vector(replica(server,i))[2]<2110 for i in winners),1.15,'sitters below rim')
        assert all(prop(replica(server,i),'GuardEnd')>G.get_time_seconds(server) for i in winners)
        force(ids[cap],(1990,0,2215))
        await wait(lambda:prop(replica(server,ids[cap]),"RetryAt")>0,1.2,"refused extra")
        assert all(sitters(w,1)==sorted(winners) for w in worlds())
        await wait(lambda:all(all(prop(replica(w,i),"bInFlight") for i in winners) for w in worlds()),17,"tied riders")
        if mode=='field':
            await wait(lambda:now()>=26.75,22,'gold opens after full lower lift')
            force(ids[-1],(0,0,2927))
            await wait(lambda:all(sitters(w,4)==[ids[-1]] for w in worlds()),3,'field gold rider')
            await wait(lambda:all(prop(state(w),'Phase')==2 for w in worlds()),16,'field natural result')
            await asyncio.sleep(.85)
            for w in worlds():
                ranks=roster(w)
                assert ranks==roster(server)
                assert ranks[ids[-1]][1]==1 and all(1<=row[1]<=count for row in ranks.values())
                assert len({ranks[i][1] for i in winners})==1
                assert all(ranks[i][1]>ranks[winners[0]][1] for i in ids[cap:-1])
            trace.append(('natural multi-seat and summit result',roster(server)))
            return
        gm.call_method("FinishMinigame")
        await asyncio.sleep(.9)
        assert all(roster(w)==roster(server) for w in worlds())
        assert all(1<=r[1]<=count for r in roster(server).values())
        assert len({roster(server)[i][1] for i in winners})==1
        assert all(roster(server)[i][1]>roster(server)[winners[0]][1] for i in ids[cap:])
        assert len({roster(server)[i][1] for i in ids[cap:]})==1
        assert all(roster(w)[winners[0]][1]==1 for w in worlds())
        trace.append(("forced finish, shared places",roster(server)))
        await asyncio.sleep(2.5)
        await shot(client,'ties')
        return
    if mode=="transport" or (case==1 and mode in ("board","showdown")):
        trace.append("isolated transport control, forced remote seat without an eviction")
        force(c,(1990,0,2027))
        await wait(lambda:all(sitters(w,1)==[c] for w in worlds()),2,"remote seated")
    else:
        force(h,(1990,0,2027))
        await wait(lambda:all(sitters(w,1)==[h] for w in worlds()),2,"host seat")
        await asyncio.sleep(1.7)
        await asyncio.sleep(.35)
        force(c,(1990,0,2200))
        rows=await monitor("eviction",1.05,h)
        trace.append(("after throw",[(i,vector(replica(server,i)),prop(replica(server,i),"SeatedIn"),prop(replica(server,i),"Refused")) for i in ids]))
        assert all(sitters(w,1)==[c] for w in worlds())
        force(d,(1990,0,2215))
        await wait(lambda:prop(replica(server,d),"RetryAt")>0,1.3,"guard")
        tossed=replica(server,h)
        await wait(lambda:prop(tossed,'TouchedDown'),1.6,'grounded outside rim without watchdog')
        assert prop(tossed,'ClearedAt')>prop(tossed,'ThrowAt') and not prop(tossed,'NeedsClear')
        assert all(max(math.dist(row[4][j][:2],(1990,0)) for row in rows)>80 for j in range(windows))
        assert all(math.dist(vector(replica(w,h))[:2],(1990,0))>80 for w in worlds())

        await asyncio.sleep(.7)
        assert all(sitters(w,1)==[c] and prop(replica(w,d),"SeatedIn")==0 for w in worlds())
    await lift_check(c)
    force(h,(1990,0,2027))
    await asyncio.sleep(.5)
    assert prop(pc(client),"Aiming")
    await key(client,"LeftShift")
    await wait(lambda:not prop(replica(server,c),"bHasSandbag"),1.5,"remote bag spent")
    rows=await monitor("sandbag",2.45,h)
    assert all(max(row[4][j][2] for row in rows)>2070 for j in range(windows))
    await wait(lambda:all(prop(state(w),"bSummitDown") and prop(pc(w),"bIntense") for w in worlds()),13,"landing")
    await asyncio.sleep(.6)
    force(h,(0,0,2927))
    await wait(lambda:all(sitters(w,4)==[h] for w in worlds()),3,"summit seat")
    await wait(lambda:all(prop(state(w),"bFinale") for w in worlds()),15,"gold lift")
    await asyncio.sleep(.95)
    await shot(other,"finale")
    await wait(lambda:all(prop(state(w),"Phase")==2 for w in worlds()),5,"results")
    await asyncio.sleep(.8)
    results=[roster(w) for w in worlds()]
    trace.append(("placements by machine",results))
    assert all(r==results[0] and [r[i][1] for i in ids]==[1,2,3] for r in results)
    assert all(not prop(pc(w),"bIntense") for w in worlds())
    await asyncio.sleep(2.5)
    await shot(client,"results")
    if mode=="repeat":
        old=prop(gs,"Epoch")
        await wait(lambda:prop(gs,'Phase')==0,25,'free play reset')
        gm.call_method('DevRelease')
        await wait(lambda:all(prop(state(w),'Phase')==1 and prop(state(w),"Epoch")>old for w in worlds()),35,'second start')
        await asyncio.sleep(.6)
        assert planned(count)
        check_hud(count)
        for w in worlds():
            assert not any(sitters(w,i) for i in range(1,5))
            assert len(G.get_all_actors_of_class(w,u.Character))==count
            assert all(not prop(replica(w,i),'bInFlight') and replica(w,i).character_movement.is_component_tick_enabled() for i in ids)
        trace.append("natural results after carried rider, automatic second start and movement restored")
        force(c,(1990,0,2027))
        await wait(lambda:all(prop(replica(w,c),"bInFlight") for w in worlds()),20,"second lift")
        await wait(lambda:now()>26.75,16,"second summit")
        force(d,(0,0,2927))
        await wait(lambda:all(sitters(w,4)==[d] for w in worlds()),3,"second gold rider")
        await wait(lambda:all(prop(state(w),'Phase')==2 for w in worlds()),17,"second natural finish")
        await asyncio.sleep(.8)
        second=[roster(w) for w in worlds()]
        trace.append(("reversed second results",second))
        assert all([r[i][1] for i in ids]==[3,2,1] for r in second)
    if mode=="showdown":
        assert [prop(prop(replica(server,i),"player_state"),"MatchPoints") for i in ids]==[10,7,5]
    if mode=="board":
        await wait(lambda:len(worlds())==3 and all("Board_" in x.get_name() and state(x) for x in worlds()),45,"back to board")
        await asyncio.sleep(3)
        orders=[(prop(state(w),"BoardRound"),[prop(p,"BallIndex") for p in prop(state(w),"Order")]) for w in worlds()]
        trace.append(("turn order",orders))
        assert orders==[(2,ids)]*3,orders
        await board_rolls(ids)

failures=[]
setup_failures=[]

async def run():
    origin="/Game/BallMania/Lobby/Lobby" if mode in ("dev","lobby","showdown","board","filter","playlist") else target
    assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    trace.append(('dirty content at start',[p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()]))
    assert (mode=="filter" and count==(3 if case==3 else 2)) or (mode!="filter" and 3<=count<=12)
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=windows,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True,client_window_width=1440 if mode=="split" else (1280 if windows<=3 else 768),
              client_window_height=810 if mode=="split" else (718 if windows<=3 else 432))
    if count>4: opts.update(client_window_width=960,client_window_height=540)
    original={k:prop(settings,k) for k in opts}
    log=log_file()
    start=log.stat().st_size
    requested=False
    completed=False
    try:
        for k,v in opts.items(): settings.set_editor_property(k,v)
        assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
        L.editor_request_begin_play()
        requested=True; owned=[]
        def started():
            for w in worlds():
                gi=G.get_game_instance(w)
                if gi and gi not in owned and w.get_name().endswith(origin.split("/")[-1]):
                    owned.append(gi)
            return len(worlds())==windows and all(G.get_game_instance(w) in owned for w in worlds())
        await wait(started,40,"PIE")
        owned=[G.get_game_instance(w) for w in worlds()]
        await wait(lambda:all(w.get_name().endswith(origin.split("/")[-1]) for w in worlds()),20,"client maps")
        await wait(lambda:all(local(w) and state(w) for w in worlds()),20,"possession")
        await asyncio.sleep(.35)
        machines=[host()]+[w for w in worlds() if w!=host()]
        # Lobby's forced host-local creation accesses HUD before player attachment.
        # Remote split controllers lost their LocalPlayer on seamless travel.
        # Keep both failures in the ledger. This separate fixture introduces
        # host-local entrants during the UA countdown and tests the return leg.
        late_local=mode in ('board','showdown') and count>windows
        for i in range(0 if late_local else count-windows):
            j=i%windows if mode in ("roster","shrink") else i//3
            if mode=="split":j=1
            G.create_player(machines[j],-1,True)
            await asyncio.sleep(.08)
        await wait(lambda:len(roster(host()))==(windows if late_local else count),7,"all players")
        if origin!=target: await travel()
        if late_local:
            trace.append(('forced host-local entrants after travel',count-windows))
            for i in range(count-windows):
                G.create_player(host(),-1,True)
                await asyncio.sleep(.08)
            await wait(lambda:len(roster(host()))==count,7,'countdown entrants')
        if mode=="filter":
            if host().get_name().endswith("UpAndAway"):
                gm=G.get_game_mode(host())
                gm.call_method("DevRelease")
                gm.call_method("StartMatch")
                gm.call_method("StartRound")
                await asyncio.sleep(2)
                assert all(prop(state(w),"Phase")==0 and prop(state(w),"LobbyOpen") for w in worlds())
                assert all(prop(state(w),"LiveCount")==2 for w in worlds())
                trace.append("forced two-player start refused on game map")
                await wait(lambda:len(worlds())==2 and all(w.get_name().endswith('Lobby') for w in worlds()),30,'back to selection')
        elif mode=="playlist" and not host().get_name().endswith('UpAndAway'):
            trace.append("Another game drawn. No Up and Away result claimed.")
        else:await play()
        completed=True
    except Exception as exc:
        trace.append(("exception",repr(exc)))
        raise
    finally:
        if requested and worlds() and owned and all(G.get_game_instance(w) in owned for w in worlds()):
            command("NetEmulation.PktLag 0")
            command("p.NetShowCorrections 0")
            L.editor_request_end_play()
            await asyncio.sleep(.85)
        for k,v in original.items(): settings.set_editor_property(k,v)
        with log.open("rb") as f:
            f.seek(start)
            data=f.read()
        stem=mode+str(count)+"-"+str(lag)+"-"+str(case)
        (folder/(stem+".log")).write_bytes(data)
        trace.append(("runtime errors",data.count(b"Blueprint Runtime Error"),"PIE errors",data.count(b"PIE: Error:"),"all corrections incl. fixtures",data.count(b"Server: Error for"),"ignored",data.count(b"is set to ignore error checks")))
        stats=movement_report(data)
        movement=not (stats['unchecked'] or stats['active_faults'] or stats['ignored'] or stats['stuck'])
        if mode not in ('filter','playlist') and not stats['pawns']:movement=False
        verdict=dict(gameplay=completed and not failures and b"Blueprint Runtime Error" not in data and b"PIE: Error:" not in data,
                     setup=completed and not setup_failures,movement=movement,diagnostics=stats,
                     setup_failures=setup_failures,failures=failures)
        (folder/'verdict.json').write_text(json.dumps(verdict,indent=2,default=str))
        (folder/(stem+".txt")).write_text(repr(trace))
    assert verdict['movement'] and verdict['setup'],verdict
    assert b"Blueprint Runtime Error" not in data
    assert b"PIE: Error:" not in data
    assert not failures,failures
    (folder/"passed").write_text(time.ctime())
    return str(trace)


await run()

