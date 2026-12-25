"""Run with python Tools/board/mcp.py py Tools/mp_test/mole_in_one.py on MoleInOne.
Optional injected MIO_COUNT (6 or 9 for head-count passes), MIO_LAG and MIO_MODE
("round", "dev", "lobby", "showdown", "board", "feel", "contact", "contest", "mirror", "chase", "roster", "rematch", "rejoin", "bank", "overview", "chain", "tuning"). Start travel checks in Lobby.
The long putt uses the owner's mapped boost input. Mirror swaps actual indices via
MIO_HOST_INDEX=0 or 5 and uses owner input only after setup. Contest injects synthetic histories.
"""
import asyncio
import base64
import math
import json
from pathlib import Path
import time
import unreal as u

G, V = u.GameplayStatics, u.Vector
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
folder = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"mio"
folder.mkdir(exist_ok=True)
count = globals().get("MIO_COUNT", 2)
windows = min(4,count)
lag = globals().get("MIO_LAG", 150)
mode = globals().get("MIO_MODE", "round")
windows=globals().get("MIO_WINDOWS",2 if mode=="rejoin" else windows)
assert 2<=count<=12 and 2<=windows<=min(4,count) and count<=4*windows
assert mode!="rejoin" or count==3
travel_mode=mode in ("lobby","board","showdown","dev")
if travel_mode:
    lag=0
folder=folder/(globals().get("MIO_RUN") or f"{mode}-{count}-{lag}-{time.time_ns()}")
folder.mkdir(exist_ok=False)
target = "/Game/BallMania/Minigames/MoleInOne/MoleInOne"
trace = []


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


def moles(w):
    return sorted([a for a in G.get_all_actors_of_class(w, u.Actor)
                   if a.get_class().get_name()=="BP_MO_Mole_C"], key=lambda a:prop(a,"SlotId"))


def roster(w):
    return {prop(p,"BallIndex"):(prop(p,"Points"),prop(p,"Placement"),str(prop(p,"ResultText")))
            for p in prop(G.get_game_state(w),"player_array")}


def scores(w):
    return {i:row[0] for i,row in roster(w).items()}


def xy(a):
    p=a.get_actor_location()
    return (round(p.x),round(p.y),round(p.z))


def speed(a):
    v=a.get_velocity()
    return round(math.hypot(v.x,v.y))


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


def place(w, pos, yaw):
    # Arrange on both machines. Do not attribute test teleports to gameplay corrections.
    b=local(w)
    for ball in {b, replica(host(),pid(b))}:
        ball.character_movement.stop_movement_immediately()
        ball.set_actor_location(pos,False,True)
    pc(w).set_control_rotation(u.Rotator(0,prop(pc(w),"startPitch"),yaw))


def command(cmd):
    for w in worlds():
        u.SystemLibrary.execute_console_command(w,cmd)


async def travel():
    w=host()
    controller=pc(w)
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
        await choose("Labels","MOLE IN ONE")
        await shot(w,"dev")
        menu.call_method("Run",(1,))
    elif mode=="lobby":
        controller.call_method("ToggleHostMenu")
        menu=prop(controller,"HostMenu")
        menu.call_method("ChooseMode",(0,))
        menu.call_method("EnterRules")
        menu.call_method("OpenShelf")
        await asyncio.sleep(.3)
        games=list(prop(menu,"FilteredGames"))
        idx=next(i for i,g in enumerate(games) if prop(g,"MapPath")==target)
        for _ in range(idx//2):
            menu.call_method("CyclePage",(1,))
        await asyncio.sleep(.6)
        slot=3*(idx%2)
        menu.call_method("ShowPreview",(slot,))
        menu.call_method("PickGame",(slot,))
        await asyncio.sleep(.3)
        assert prop(prop(G.get_game_instance(w),"Chosen"),"MapPath")==target
        await shot(w,"catalogue")
        controller.call_method("ToggleHostMenu")
        G.get_game_mode(w).call_method("StartMatch")
    elif mode in ("showdown","board"):
        controller.call_method("ToggleHostMenu")
        menu=prop(controller,"HostMenu")
        menu.call_method("ChooseMode",(1 if mode=="showdown" else 3,))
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
        if mode=="board":
            await wait(lambda:len(worlds())==2 and all("Board_" in x.get_name() and G.get_game_state(x) for x in worlds()),45,"board")
            await asyncio.sleep(2)
            gm=G.get_game_mode(host())
            gs=G.get_game_state(host())
            # since 21 December 2026 a new board waits at stage 12 for every player to be ready, with no time limit
            await wait(lambda:prop(gs,"Stage") in (1,13) or (prop(gs,"Stage")==12 and gm.call_method("DevReadyAll") and False),60,"opening")
            if prop(gs,"Stage")==13:
                for i,p in enumerate(list(prop(gs,"Order"))):
                    gm.call_method("DevOpening",(p,6-i))
                await wait(lambda:prop(gs,"Stage")==1,30,"opening complete")
            gm.call_method("ClearTurnTimers")
            gm.call_method("EndBoardRound")
    await wait(lambda:len(worlds())==count and all(x.get_name().endswith("MoleInOne") and local(x)
               and G.get_game_state(x) for x in worlds()),35,"travel")
    await asyncio.sleep(.8)
    trace.append((mode,[x.get_name() for x in worlds()]))


# Every trace uses the server's elapsed game time. "delayed" is an estimate
# using configured one-way lag, not a captured CharacterMovement packet timestamp.
probe=None
samples={}
issues=[]


async def sample_motion(label,w):
    server=host()
    b=local(w)
    a=replica(server,pid(b))
    history=samples[label]
    j=0
    while True:
        now=G.get_time_seconds(server)
        blocked=prop(a.character_movement,"ignore_client_movement_error_checks_and_correction")
        owner=b.get_actor_location().to_tuple()
        auth=a.get_actor_location().to_tuple()
        stamp=now-lag/1000
        while j+1<len(history) and history[j+1]["t"]<=stamp:
            j+=1
        delayed=None
        if history and history[j]["t"]<=stamp:
            delayed=round(math.dist(auth,history[j]["owner"]),2)
        history.append(dict(t=now,owner=owner,server=auth,ownerSpeed=speed(b),serverSpeed=speed(a),
                            gap=round(math.dist(owner,auth),2),delayed=delayed,ignored=blocked,
                            deadline=prop(a,"TrustUntil"),frozen=prop(a,"Frozen"),
                            sunk=bool(prop(a,"SunkIn")),ownerSunk=bool(prop(b,"SunkIn"))))
        await asyncio.sleep(0)


async def begin_probe(label,w):
    global probe
    assert probe is None
    samples[label]=[]
    command("p.NetShowCorrections 1")
    u.log("MIO probe begin "+label)
    probe=(label,asyncio.ensure_future(sample_motion(label,w)))
    await asyncio.sleep(0)


async def end_probe(seconds=1.25):
    global probe
    label,task=probe
    history=samples[label]
    start=G.get_time_seconds(host())
    while G.get_time_seconds(host())-start<seconds:
        await asyncio.sleep(.02)
    # Do not stop sampling until checking has been on again for at least one second.
    while history and history[-1]["t"]-history[-1]["deadline"]<1 and history[-1]["t"]-start<seconds+2:
        await asyncio.sleep(.02)
    task.cancel()
    probe=None
    try:
        await task
    except asyncio.CancelledError:
        pass
    u.log("MIO probe end "+label)
    command("p.NetShowCorrections 0")
    assert history
    spans=[]
    for rec in history:
        if rec["ignored"]:
            if not spans or spans[-1][1]<rec["t"]-.18 or spans[-1][2]!=rec["deadline"]:
                spans.append([rec["t"],rec["t"],rec["deadline"]])
            spans[-1][1]=rec["t"]
        if rec["ignored"] and rec["sunk"]:
            issues.append(label+" unchecked while sunk")
    if any(end-start>.6 for start,end,_ in spans):
        issues.append(label+" overlong trust")
    for first,second in zip(spans,spans[1:]):
        if second[2]!=first[2] and second[0]-first[2]<.45:
            issues.append(label+" extended trust")
    last=history[-1]
    if last["ignored"] or last["t"]-last["deadline"]<1:
        issues.append(label+" missing checked tail")
    if last["gap"]>60 and max(last["ownerSpeed"],last["serverSpeed"])<30:
        issues.append(label+" stationary positions still disagree")
    report=dict(label=label,trust=spans,ignored=sum(r["ignored"] for r in history),
                peak=max(r["gap"] for r in history),end=last["gap"],
                delayedPeak=max(r["delayed"] or 0 for r in history),
                delayedEnd=last["delayed"],samples=len(history))
    trace.append(("motion",report))
    return history


def owner_hud(w, controller=None):
    controller=controller or pc(w)
    owned=[a for a in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
           if a.is_in_viewport() and a.get_name().startswith("WBP_MO_HUD_") and a.get_owning_player()==controller]
    assert len(owned)==1,owned
    return owned[0]


def verify_count(total):
    expected=min(3,max(2,math.ceil(total/4)))  # at least two cups since 21 December 2026
    return all(len(roster(w))==total and [prop(m,"SlotId") for m in moles(w)]==list(range(expected))
               and len({tuple(prop(m,"ToPos").to_tuple()) for m in moles(w)})==expected
               for w in worlds())


async def resize(server,gm):
    assert count in (4,9)
    await wait(lambda:verify_count(count),3,"initial deal")
    if count==4:
        G.create_player(server,-1,True)
        total=5
    else:
        G.remove_player(G.get_player_controller(server,1),True)
        total=8
    await wait(lambda:verify_count(total),4,"countdown replan")
    assert prop(G.get_game_state(server),"Phase")==0
    trace.append(("countdown change",count,total))
    return total


async def rematch(gm,server,client,cup):
    old=set(moles(server))
    place(client,cup+V(0,0,27),0)
    # cups ripen since 21 December 2026, so compare with what the ball was paid
    await wait(lambda:scores(server)[pid(local(client))]==prop(replica(server,pid(local(client))),"LastPay")>=3,3,"first round")
    gm.call_method("FinishMinigame")
    await wait(lambda:all(prop(G.get_game_state(w),"Phase")==2 for w in worlds()),3,"first results")
    trace.append(("first",roster(server)))
    gm.call_method("NewRound")
    await asyncio.sleep(.55)
    assert old.isdisjoint(moles(server))
    # Exercise the same second planning call made by StartMatch on a reopened lobby.
    gm.call_method("OnPlayersKnown")
    await wait(lambda:verify_count(count) and all(sum(scores(w).values())==0 for w in worlds()),4,"fresh deal")
    await asyncio.sleep(1)
    assert all(len(prop(m,"Claimed"))==0 for m in moles(server))
    gm.call_method("StartRound")
    await wait(lambda:all(prop(G.get_game_state(w),"Phase")==1 for w in worlds()),3,"second round")
    assert verify_count(count)
    place(server,prop(moles(server)[0],"ToPos")+V(0,0,27),0)
    await wait(lambda:all(scores(w)[pid(local(server))]==prop(local(server),"LastPay")>=3 for w in worlds()),3,"second sink")
    gm.call_method("FinishMinigame")
    await asyncio.sleep(1)
    assert all(roster(w)==roster(server) for w in worlds())
    trace.append(("second",roster(server)))


async def assign_indices(server,client):
    # The seats are swapped on the server before GO: choosing a colour no longer moves the seat (docs/customise.md).
    # The two machines keep their real controllers, player states and network authority.
    requested=globals().get("MIO_HOST_INDEX",5)
    assert requested in (0,5)
    ids=(requested,5-requested)
    auth=(local(server),replica(server,pid(local(client))))
    def colour(b,i):
        ps=prop(b,"player_state")
        ps.set_editor_property("BallIndex",i); b.set_editor_property("ColorIndex",i)
        ps.force_net_update(); b.force_net_update()
        assert pid(b)==i,(i,pid(b))
    staging=next(i for i in range(12) if i not in (*ids,*(pid(b) for b in auth)))
    colour(auth[0],staging)
    colour(auth[1],ids[1])
    colour(auth[0],ids[0])
    await wait(lambda:tuple(pid(local(w)) for w in (server,client))==ids and
               all(set(roster(w))==set(ids) for w in worlds()),3,"server-selected indices")
    trace.append(("assigned host/client",ids))


def mirror_frame(server,gm,cup,owners,auth,views):
    def read(b):
        p=b.get_actor_location()
        return dict(xyz=p.to_tuple(),radius=math.hypot(p.x-cup.x,p.y-cup.y),speed=b.get_velocity().length(),
                    frozen=prop(b,"Frozen"),sunk=bool(prop(b,"SunkIn")))
    raw=[read(b) for b in auth]
    for row,b in zip(raw,auth):
        for k in ("Latest","MoveAge","PrevAt","SampleSpeed","Arrival","DrawSize","AwardClock","SinkAt","TrustUntil"):
            row[k]=prop(b,k)
        row["SamplePoint"]=prop(b,"SamplePoint").to_tuple()
        # Observe records the pre-award server position even on the frame LockPocket snaps it.
        row["ObservedPoint"]=prop(b,"ObservedPoint").to_tuple()
        row["unchecked"]=prop(b.character_movement,"ignore_client_movement_error_checks_and_correction")
    common=prop(gm,"CommonTime")
    return dict(t=G.get_time_seconds(server),common=common,
                target=views[0].call_method("CupPos",(common,)).to_tuple(),
                views=[dict(stamp=prop(m,"ViewStamp"),pos=m.get_actor_location().to_tuple()) for m in views],
                owner=[read(b) for b in owners],server=raw)


async def mirrored(gm,server,client,mol,cup):
    # First input caller, positive/negative tee and real BallIndex are crossed independently.
    # Counterbalance the order in the second block. Only owner movement input during each race.
    assert count==2
    pair=(server,client)
    owners=[local(w) for w in pair]
    ids=[pid(b) for b in owners]
    assert ids==[globals().get("MIO_HOST_INDEX",5),5-globals().get("MIO_HOST_INDEX",5)]
    auth=[replica(server,k) for k in ids]
    views=[moles(w)[0] for w in pair]
    layout=((0,1),(1,-1),(1,1),(0,-1))
    trials=layout+layout[::-1]
    trace.append(("protocol","history-v1",ids))
    for i,(first,side) in enumerate(trials):
        if i:
            await wait(lambda:all(not prop(replica(w,k),"SunkIn") for w in pair for k in ids),3,"ejections")
            await asyncio.sleep(.7)
            gm.call_method("CloseLog",(mol,"fixture"))
            gm.call_method("Surface",(mol,))
        assert prop(mol,"ToPos")==cup and not prop(mol,"Golden") and prop(mol,"Stage")==2
        for w,d in zip(pair,(side,-side)):
            place(w,cup+V(d*245,0,27),180 if d==1 else 0)
        await asyncio.sleep(1.05)
        label="mirror"+str(i)
        firstframe=mirror_frame(server,gm,cup,owners,auth,views)
        for source in ("owner","server"):
            for row,d in zip(firstframe[source],(side,-side)):
                x,y,z=row["xyz"]
                assert abs(x-cup.x-d*245)<1 and abs(y-cup.y)<1 and abs(z-cup.z-27)<2,row
                assert row["speed"]<2 and not row["sunk"] and not row["frozen"],row
        assert all(prop(G.get_game_state(w),"Phase")==1 for w in pair)
        assert not list(prop(mol,"Claimed")) and prop(mol,"NextPay")==5
        before=scores(server)
        command("p.NetShowCorrections 1")
        u.log("MIO probe begin "+label)
        start=firstframe["t"]
        data=dict(cup=cup.to_tuple(),first=first,hostSide=side,indices=ids,frames=[firstframe])
        samples[label]=data
        while True:
            frame=data["frames"][-1]
            if frame["t"]-start>=2.6 or min(scores(server)[k]-before[k] for k in ids)>0:
                break
            for j in (first,1-first):
                if not frame["owner"][j]["sunk"]:
                    owners[j].add_movement_input(V(-side if j==0 else side,0,0),1.)
            # One identical input per actual simulation frame, regardless of asyncio polling frequency.
            while G.get_time_seconds(server)==frame["t"]:
                await asyncio.sleep(0)
            data["frames"].append(mirror_frame(server,gm,cup,owners,auth,views))
        u.log("MIO probe end "+label)
        command("p.NetShowCorrections 0")
        gained=[scores(server)[k]-before[k] for k in ids]
        data["points"]=gained
        data["arrival"]=[prop(b,"Arrival")-start for b in auth]
        data["paid"]=[prop(b,"SinkAt")-start for b in auth]
        data["draw"]=[prop(b,"DrawSize") for b in auth]
        trace.append(("mirror",i,first,side,ids,gained,data["arrival"],data["paid"],data["draw"]))
        await wait(lambda:scores(server)==scores(client),2,"mirror points")
        assert sorted(gained)==[4,5] and all(v>0 for v in data["arrival"]),trace
        assert not any(r["unchecked"] for f in data["frames"] for r in f["server"]),label
    trace.append(("totals host client",[scores(server)[k] for k in ids]))


async def chase_gold(gm,server,client,mol):
    # Two real owners chase their displayed moving target. No server target data in steering.
    assert count==2
    pair=(server,client)
    owners=[local(w) for w in pair]
    ids=[pid(b) for b in owners]
    auth=[replica(server,k) for k in ids]
    views=[moles(w)[0] for w in pair]
    gm.call_method("StartGold")
    await wait(lambda:all(prop(m,"Stage")==2 and prop(m,"Golden") for m in views),17,"moving target")
    cup=V(*prop(mol,"ToPos").to_tuple())
    along=prop(mol,"WanderEnd")-cup
    assert along.length()>100
    normal=V(-along.y,along.x,0)/along.length()
    layout=((0,1),(1,-1),(1,1),(0,-1))
    trace.append(("protocol","gold-chase-v1",ids,cup.to_tuple(),along.to_tuple()))
    for i,(first,side) in enumerate(layout+layout[::-1]):
        if i:
            await wait(lambda:all(not prop(replica(w,k),"SunkIn") for w in pair for k in ids),4,"release")
            await asyncio.sleep(.7)
        # Restart the identical path between races. The two tees are opposite each
        # other on the normal at its start, so all positions on the path are equidistant.
        gm.call_method("CloseLog",(mol,"fixture"))
        gm.call_method("Surface",(mol,))
        assert prop(mol,"ToPos")==cup and prop(mol,"Golden")
        tees=[cup+normal*(d*245.)+V(0,0,27) for d in (side,-side)]
        for w,tee in zip(pair,tees):
            place(w,tee,math.degrees(math.atan2(cup.y-tee.y,cup.x-tee.x)))
        await asyncio.sleep(1.05)
        frame=mirror_frame(server,gm,cup,owners,auth,views)
        for source in ("owner","server"):
            for row,tee in zip(frame[source],tees):
                assert math.dist(row["xyz"],tee.to_tuple())<2 and row["speed"]<2,row
                assert not row["sunk"] and not row["frozen"],row
        assert prop(mol,"NextPay")==10 and not list(prop(mol,"Claimed"))
        assert all(prop(m,"Stage")==2 and prop(m,"Golden") for m in views)
        before=scores(server)
        label="chase"+str(i)
        start=frame["t"]
        data=dict(cup=cup.to_tuple(),normal=normal.to_tuple(),first=first,hostSide=side,
                  indices=ids,frames=[frame])
        samples[label]=data
        command("p.NetShowCorrections 1")
        u.log("MIO probe begin "+label)
        while frame["t"]-start<3.6 and min(scores(server)[k]-before[k] for k in ids)==0:
            for j in (first,1-first):
                owner=frame["owner"][j]
                if not owner["sunk"]:
                    x,y,_=owner["xyz"]
                    tx,ty,_=frame["views"][j]["pos"]
                    distance=math.hypot(tx-x,ty-y)
                    if distance>0.01:
                        owners[j].add_movement_input(V((tx-x)/distance,(ty-y)/distance,0),1.)
            while G.get_time_seconds(server)==frame["t"]:
                await asyncio.sleep(0)
            frame=mirror_frame(server,gm,cup,owners,auth,views)
            data["frames"].append(frame)
        u.log("MIO probe end "+label)
        command("p.NetShowCorrections 0")
        gained=[scores(server)[k]-before[k] for k in ids]
        data["points"]=gained
        for key,field in (("arrival","Arrival"),("paid","SinkAt"),("draw","DrawSize")):
            data[key]=[(prop(b,field)-(0 if key=="draw" else start)) if g else None
                       for b,g in zip(auth,gained)]
        trace.append(("chase",i,first,side,ids,gained,data["arrival"],data["paid"],data["draw"]))
        await wait(lambda:scores(server)==scores(client),2,"gold points")
        assert sorted(gained) in ([8,10],[0,10],[0,0]),trace
    trace.append(("totals host client",[scores(server)[k] for k in ids]))


async def contest(gm,server,client,mol,cup):
    # Deterministic history injection only in this separate referee control. The mirror mode
    # never writes movement, positions, history, eligibility or pay between start and awards.
    host_id,client_id=pid(local(server)),pid(local(client))
    balls=(local(server),replica(server,client_id))
    for case,previous in enumerate(((68.,61.),(61.,68.),(64.,64.),(64.,64.))):
        if case:
            await wait(lambda:all(not prop(local(w),"SunkIn") for w in (server,client)),3,"both released")
            await asyncio.sleep(.65)
            gm.call_method("CloseLog",(mol,"forced"))
            gm.call_method("Surface",(mol,))
        before=scores(server)
        for w,sign,prior in ((server,1,previous[0]),(client,-1,previous[1])):
            place(w,cup+V(sign*prior,0,27),0)
        await asyncio.sleep(.85)
        assert scores(server)==before
        u.SystemLibrary.pause_timer(gm,"SinkTick")
        try:
            now=G.get_time_seconds(server)
            skew=.175 if case==3 else 0.
            end=now-skew
            begin=end-.10
            for b,sign,prior in zip(balls,(1,-1),previous):
                b.call_method("ClearTrail")
                b.call_method("Remember",(cup+V(sign*prior,0,27),120.,begin))
                # Common endpoint is interpolated halfway between the host's two surrounding samples.
                if skew and b==balls[0]:
                    b.call_method("Remember",(cup+V(58,0,27),120.,end-.05))
                    b.call_method("Remember",(cup+V(46,0,27),120.,end+.05))
                    b.call_method("Remember",(cup+V(31,0,27),120.,now))
                else:
                    b.call_method("Remember",(cup+V(sign*52,0,27),120.,end))
            for w,sign in ((server,1),(client,-1)):
                place(w,cup+V(sign*52,0,27),0)
            gm.call_method("Adjudicate",(begin,))
            assert scores(server)==before
            if case==3:
                # At this endpoint both crossings are 6.67 ms old. Neither should be paid yet.
                gm.call_method("Adjudicate",(begin+.04,))
                assert scores(server)==before
            gm.call_method("Adjudicate",(min(prop(b,"Latest") for b in balls),))
        finally:
            u.SystemLibrary.un_pause_timer(gm,"SinkTick")
        after=scores(server)
        gain=[after[i]-before[i] for i in (host_id,client_id)]
        arrivals=[prop(b,"Arrival") for b in balls]
        draws=[prop(b,"DrawSize") for b in balls]
        trace.append(("forced sweep",previous,gain,arrivals,draws,skew))
        assert sorted(gain)==[4,5],trace
        if case>=2:
            assert abs(arrivals[0]-arrivals[1])<.0001 and draws==[2,2],trace
        else:
            assert gain[case]==4 and arrivals[case]>arrivals[1-case] and draws==[1,1],trace
        await wait(lambda:all(scores(w)==after for w in worlds()),1.3,"both awards")
        await asyncio.sleep(.15)
        for w in (server,client):
            hud=owner_hud(w)
            assert 0 in prop(hud,"DoneSlots") and 0 not in prop(hud,"EdgeSlots")
        await shot(client,"done"+str(case))


async def bank(server,client):
    place(server,V(1400,730,2027),0)
    place(client,V(-770,-620,2027),-90)
    await asyncio.sleep(1.3)
    b=local(client)
    auth=replica(server,pid(b))
    await begin_probe("bed",client)
    await key(client,"LeftShift")
    await wait(lambda:b.get_velocity().y < -900,1,"outward putt")
    await wait(lambda:prop(auth,"BankCount")>0 and auth.get_velocity().y>300,2,"server bank")
    await wait(lambda:prop(b,"BankCount")==1 and b.get_velocity().y>300,2,"owner bank")
    trace.append(("bank",xy(auth),xy(b),speed(b),prop(auth,"BankCount")))
    await shot(client,"bank")
    await end_probe(2.6)


async def rejoin(server,gm,cup,mol):
    # A server-local second seat is destroyed, then added again. If the offline
    # provider allocates a new engine ID, explicitly replay the old offline ID.
    assert G.get_num_local_player_controllers(server)>=2
    extra=G.get_player_controller(server,1)
    b=G.get_player_pawn(server,1)
    b.set_actor_location(cup+V(0,0,27),False,True)
    await wait(lambda:prop(b,"SunkIn"),3,"paid before leave")
    old=prop(b,"ClaimId")
    serial=prop(mol,"OpenId")
    old_id=prop(prop(b,"player_state"),"player_id")
    G.remove_player(extra,True)
    await wait(lambda:len(roster(server))==count-1,1.2,"seat left")
    G.create_player(server,-1,True)
    await wait(lambda:G.get_player_pawn(server,1) and len(roster(server))==count,1.5,"seat back")
    new=G.get_player_pawn(server,1)
    ps=prop(new,"player_state")
    if old<0 and prop(ps,"player_id")!=old_id:
        trace.append(("forced offline identity",old_id))
        ps.set_editor_property("player_id",old_id)
        gm.call_method("RegisterBall",(new,))
    await wait(lambda:prop(new,"ClaimId")!=0,1,"identity registered")
    trace.append(("rejoin",old,prop(new,"ClaimId"),prop(ps,"Points")))
    assert prop(new,"ClaimId")==old and prop(ps,"Points")==5
    new.set_actor_location(cup+V(0,0,27),False,True)
    await asyncio.sleep(.6)
    assert prop(mol,"OpenId")==serial and prop(mol,"NextPay")==4
    assert not prop(new,"SunkIn") and prop(ps,"Points")==5
    assert 0 in prop(owner_hud(server,G.get_player_controller(server,1)),"DoneSlots")


async def overview(server,client,mol):
    # Forced follow position and camera arrangement. Keep the real game actors and take the owner's view too.
    place(client,prop(mol,"ToPos")+V(0,355,27),-90)
    # place() uses the controller default pitch.
    await asyncio.sleep(2.6)
    await shot(client,"follow")
    cam=prop(pc(client),"Cam")
    cam.set_actor_location_and_rotation(V(0,-3220,3450),u.Rotator(0,-19,90),False,True)
    cam.get_component_by_class(u.CameraComponent).set_field_of_view(86.)
    pc(client).set_view_target_with_blend(cam,0.)
    await asyncio.sleep(.35)
    await shot(client,"overview")
    p=prop(mol,"ToPos")
    cam.set_actor_location_and_rotation(p+V(88,352,156),u.Rotator(0,-13,-104),False,True)
    cam.get_component_by_class(u.CameraComponent).set_field_of_view(67.)
    await asyncio.sleep(.25)
    await shot(client,"close")
    pc(client).set_view_target_with_blend(local(client),0.)


async def measure(w, origin, sign):
    # Straight and reversing tests end at rest or at crawl speed. Side input is sampled for 0.45 seconds.
    for held in ("none","forward","reverse","side"):
        await wait(lambda:prop(pc(w),"bCanBoost"),5,"cooldown")
        place(w,origin,0 if sign>0 else 180)
        await asyncio.sleep(1)
        command("p.NetShowCorrections 1")
        u.log("MIO coast begin "+held)
        await key(w,"LeftShift")
        b=local(w)
        t=G.get_time_seconds(w)
        peak=speed(b)
        while G.get_time_seconds(w)-t<5.5:
            v=b.get_velocity()
            peak=max(peak,speed(b))
            if held=="side" and G.get_time_seconds(w)-t>=.45:
                break
            if held!="side" and v.x*sign <= {"none":5,"forward":265,"reverse":0}[held]:
                break
            if held!="none":
                b.add_movement_input({"forward":V(sign,0,0),"reverse":V(-sign,0,0),"side":V(0,1,0)}[held],1.)
            await asyncio.sleep(0)
        delta=b.get_actor_location()-origin
        trace.append((pid(b),held,peak,round(delta.x*sign),round(delta.y),xy(b),speed(b)))
        u.log("MIO coast end "+held)
        command("p.NetShowCorrections 0")
        assert peak>1100,trace


async def play():
    server=host()
    client=next(w for w in worlds() if w!=server)
    gm,gs=G.get_game_mode(server),G.get_game_state(server)
    assert gm.get_class().get_name()=="BP_MG_MoleInOne_GM_C"
    if not travel_mode:
        command("NetEmulation.PktLag %d"%lag)
    if prop(gs,"LobbyOpen"):
        gm.call_method("StartMatch")
    if mode=="tuning":
        for field in ("CupPay","GoldPay"):
            prop(gm,field).clear()
            assert not list(prop(gm,field)),field
        gm.call_method("OnPlayersKnown")
    await asyncio.sleep(1.15)
    if mode in ("mirror","chase"):
        await assign_indices(server,client)
    total=await resize(server,gm) if mode=="roster" else count
    if prop(gs,"Phase")==0:
        if mode not in ("feel","contact"):
            await shot(client,"brief")
        gm.call_method("StartRound")
    await wait(lambda:all(prop(G.get_game_state(w),"Phase")==1 and len(roster(w))==total
               and len(moles(w))==min(3,max(2,math.ceil(total/4))) and all(prop(m,"Stage")==2 for m in moles(w))
               for w in worlds()),10,"start and mole count")
    copies={w:moles(w) for w in worlds()}
    mol=copies[server][0]
    cup=V(*prop(mol,"ToPos").to_tuple())
    sign=1 if cup.x>0 else -1
    yaw=0 if sign==1 else 180
    host_id,client_id=pid(local(server)),pid(local(client))
    for w in worlds():
        b=local(w)
        move=b.character_movement
        assert prop(move,"use_separate_braking_friction") and prop(move,"braking_friction")==0
        assert prop(move,"max_walk_speed")==260 and prop(move,"braking_deceleration_walking")==350
        assert [prop(m,"ToPos") for m in copies[w]]==[prop(m,"ToPos") for m in copies[server]]
    trace.append(("start",count,len(copies[server]),cup.to_tuple(),host_id,client_id))
    assert verify_count(total)
    assert prop(gm,"playersAtStart")==total
    for w in worlds():
        for i in range(G.get_num_local_player_controllers(w)):
            owner_hud(w,G.get_player_controller(w,i))
    if mode=="roster":
        assert prop(gm,"GoldCount")==1
        gm.call_method("StartGold")
        await wait(lambda:all(sum(prop(m,"Stage")==2 and prop(m,"Golden") for m in moles(w))==1
                              for w in worlds()),15,"resized gold")
        trace.append(("final count",total,len(moles(server)),1))
        return
    if mode=="rematch":
        return await rematch(gm,server,client,cup)
    if mode=="chase":
        return await chase_gold(gm,server,client,mol)
    if mode=="mirror":
        return await mirrored(gm,server,client,mol,cup)
    if mode=="contest":
        return await contest(gm,server,client,mol,cup)
    if mode=="tuning":
        assert list(prop(gm,"CupPay"))==[5] and list(prop(gm,"GoldPay"))==[10]
        assert prop(gm,"GoldCount")==1
        await asyncio.sleep(2.4)  # Let the shared GO animation leave before the stacked-pop capture.
        place(client,cup+V(0,0,27),yaw)
        await wait(lambda:scores(server)[client_id]==prop(replica(server,client_id),"LastPay")>=3 and prop(mol,"Stage")==6,3,"single reward")
        trace.append(("empty schedules",list(prop(gm,"CupPay")),list(prop(gm,"GoldPay")),prop(mol,"Stage")))
        await wait(lambda:prop(local(client),"SunkIn"),1,"local award")
        await asyncio.sleep(.1)
        pc(client).call_method("MolePop",("TOO FAST!",u.LinearColor(1,.2,.02,1)))
        await asyncio.sleep(.45)
        await shot(client,"stack")
        await wait(lambda:not prop(local(client),"SunkIn"),3,"spit before dive")
        gm.call_method("StartGold")
        await wait(lambda:all(sum(prop(m,"Stage")==2 and prop(m,"Golden") and prop(m,"NextPay")==10
                            for m in moles(w))==1 for w in worlds()),15,"gold fallback")
        trace.append(("gold",len(moles(server)),[prop(pc(w),"bIntense") for w in worlds()]))
        gm.call_method("FinishMinigame")
        await asyncio.sleep(1.2)
        trace.append(("results music",[prop(pc(w),"bIntense") for w in worlds()]))
        assert all(trace[-2][2]) and not any(trace[-1][1]),trace
        return
    if mode=="rejoin":
        return await rejoin(server,gm,cup,mol)
    if mode=="bank":
        return await bank(server,client)
    if mode=="overview":
        return await overview(server,client,mol)
    if mode=="chain":
        await begin_probe("chain",client)
        b=replica(server,client_id)
        for i in range(8):
            b.call_method("LaunchCharacter_Multicast",(b,V(95*(-1)**i,0,80)))
            await asyncio.sleep(.22)
        history=await end_probe(1.7)
        assert any(r["ignored"] for r in history) and any(not r["ignored"] for r in history)
        return
    if mode in ("lobby","dev"):
        await shot(client,mode+"Play")
        return
    if mode in ("showdown","board"):
        place(client,cup+V(0,0,27),yaw)
        await wait(lambda:scores(server)[client_id]==prop(replica(server,client_id),"LastPay")>=3,3,"client wins")
        gm.call_method("FinishMinigame")
        await asyncio.sleep(.8)
        trace.append((mode,roster(server),[prop(p,"MatchPoints") for p in prop(gs,"player_array")]))
        assert all(roster(w)==roster(server) for w in worlds())
        if mode=="showdown":
            for w in worlds():
                match={prop(p,"BallIndex"):prop(p,"MatchPoints") for p in prop(G.get_game_state(w),"player_array")}
                assert match=={client_id:10,host_id:7},match
        else:
            await wait(lambda:len(worlds())==2 and all("Board_" in x.get_name() and G.get_game_state(x) for x in worlds()),45,"back to board")
            await asyncio.sleep(3)
            orders=[(prop(G.get_game_state(w),"BoardRound"),[prop(p,"BallIndex") for p in prop(G.get_game_state(w),"Order")]) for w in worlds()]
            trace.append(("turn order",orders))
            assert orders==[(2,[client_id,host_id])]*2,orders
        return
    if mode=="contact":
        place(client,cup+V(-sign*200,0,27),yaw)
        place(server,cup+V(-sign*1250,0,27),yaw)
        await asyncio.sleep(1.2)
        await begin_probe("crawl",client)
        ball=local(client)
        peak=0
        deadline=time.monotonic()+3
        while scores(server)[client_id]==0 and time.monotonic()<deadline:
            ball.add_movement_input(V(sign,0,0),1.)
            peak=max(peak,speed(ball))
            await asyncio.sleep(0)
        await wait(lambda:all(scores(w)[client_id]==prop(replica(server,client_id),"LastPay")>=3 and prop(replica(w,client_id),"SunkIn")
                              for w in worlds()),1.2,"crawl sink")
        assert 200<=peak<=261,peak
        await wait(lambda:speed(ball)>480 and ball.get_velocity().z>0,3,"crawl spit")
        trace.append(("crawl",peak,scores(server),"spit",speed(ball)))
        await asyncio.sleep(.45)
        await end_probe()
        # Same clear lane, aim at a stopped client far from the cup.
        origin=V(0,-850,2027)
        place(client,origin,yaw)
        place(server,origin+V(-sign*460,0,0),yaw)
        await asyncio.sleep(1.35)
        await begin_probe("contact",client)
        await key(server,"LeftShift")
        await wait(lambda:speed(ball)>260,2,"host hit client")
        trace.append(("bump",speed(ball),xy(ball)))
        await asyncio.sleep(.65)
        trace.append(("after",xy(ball),xy(replica(server,client_id))))
        await end_probe()
        assert (ball.get_actor_location()-origin).length()>90,trace
        return
    if mode=="feel":
        for w in (server,client):
            await measure(w,V(-1570, -738,2027),1)
            place(w,V(0,1300,2027),0)
        return
    place(server,cup+V(-sign*525,0,27),yaw)
    place(client,cup+V(-sign*2650,0,27),yaw)
    await asyncio.sleep(1.65)
    await shot(client,"approach")
    await shot(server,"hud")
    trace.append(("guide",[(prop(local(w),"PuttGuide").is_visible(),str(prop(local(w),"PuttGuide").get_world_location())) for w in worlds()]))
    await key(server,"LeftShift")
    await wait(lambda:prop(local(server),"SkipCount")>0,2,"full speed skip")
    assert scores(server)[host_id]==0
    trace.append(("skip",xy(local(server)),speed(local(server))))
    await asyncio.sleep(.18)
    await shot(server,"skip")
    place(server,cup+V(0,230,27),yaw)
    await asyncio.sleep(.65)
    await begin_probe("real client putt",client)
    cb=local(client)
    server_ball=replica(server,client_id)
    before=prop(server_ball.get_controller(),"LastBoostTime")
    await key(client,"LeftShift")
    peak=speed(cb)
    near={}
    start=time.monotonic()
    while time.monotonic()-start<7 and scores(server)[client_id]==0:
        peak=max(peak,speed(cb))
        for keyname,ball in [("owner",cb),("server",server_ball)]:
            dist=(ball.get_actor_location()-cup).length()
            if dist<110:
                near.setdefault(keyname,(round(dist),speed(ball)))
        await asyncio.sleep(0)
    trace.append(("putt",peak,xy(cb),xy(server_ball),near,scores(server)))
    assert set(near)=={"owner","server"},near
    if abs(near["owner"][1]-near["server"][1])>30:
        issues.append("near-cup speeds differ by over 30 cm/s")
    assert peak>1100 and prop(server_ball.get_controller(),"LastBoostTime")>before,trace
    assert scores(server)[client_id]==prop(replica(server,client_id),"LastPay")>=3 and prop(server_ball,"SkipCount")==0,trace
    await wait(lambda:all(scores(w)[client_id]==prop(replica(server,client_id),"LastPay")>=3 and prop(replica(w,client_id),"SunkIn") for w in worlds()),
               1.3,"replicated sink")
    await asyncio.sleep(.18)
    hud=owner_hud(client)
    assert 0 in prop(hud,"DoneSlots") and 0 not in prop(hud,"EdgeSlots")
    await shot(client,"sink")
    await wait(lambda:speed(cb)>480 and cb.get_velocity().z>0,3,"client spit")
    trace.append(("spit",xy(cb),speed(cb)))
    await end_probe()
    place(server,cup+V(0,0,27),yaw)
    await wait(lambda:all(scores(w)[host_id]==4 and scores(w)[client_id]==prop(replica(server,client_id),"LastPay")>=3 and
               prop(copies[w][0],"NextPay")==3 for w in worlds()),1.5,"second place on every machine")
    trace.append(("paid",scores(server)))
    await wait(lambda:all(prop(copies[w][0],"Stage")==5 for w in worlds()),6,"ridge")
    await asyncio.sleep(.35)
    assert all(prop(copies[w][0],"ToPos")==prop(mol,"ToPos") and
               abs(prop(copies[w][0],"StageTime")-prop(mol,"StageTime"))<.02 for w in worlds())
    check_time=G.get_time_seconds(server)
    aligned=[copies[w][0].call_method("CupPos",(check_time,)) for w in worlds()]
    assert all((p-aligned[0]).length()<3 for p in aligned),aligned
    trace.append(("ridge",[xy(copies[w][0]) for w in worlds()],check_time,[p.to_tuple() for p in aligned]))
    await shot(server,"ridge")
    await shot(client,"clientRidge")
    await wait(lambda:all(prop(copies[w][0],"Stage")==2 for w in worlds()),10,"new cup")
    await shot(client,"closed")
    trace.append(("hop",cup.to_tuple(),prop(mol,"ToPos").to_tuple()))
    assert 1200<=(prop(mol,"ToPos")-cup).length()<=2400,trace
    settled=scores(server)
    entrant=next((w for w in worlds() if w not in (server,client)),server)
    place(entrant,cup+V(0,0,27),yaw)
    await asyncio.sleep(.75)
    assert not prop(local(entrant),"SunkIn") and all(scores(w)==settled for w in worlds())
    trace.append(("old cup closed",settled))
    old=local(server)
    place(server,V(-1430,1155,2040),yaw)
    await wait(lambda:local(server) and local(server)!=old,5,"pond respawn")
    trace.append(("respawn",xy(local(server))))
    # Keep the two test balls clear of the next random surface and wandering paths.
    place(client,V(-1550,-1240,2027),0)
    place(server,V(1630,-1240,2027),180)
    if entrant!=server:
        place(entrant,V(1010,1230,2027),0)
    if globals().get("MIO_SHORT",False):
        # Invoke the same Timer module operation as a shortened last stretch.
        timer=prop(gm,"Timer")
        for _ in range(max(0,prop(gs,"TimeLeft")-20)):
            timer.call_method("ClockStep")
    await wait(lambda:all(prop(G.get_game_state(w),"Gold") for w in worlds()),65,"gold change")
    expected=2 if count>=9 else 1
    await wait(lambda:all(sum(prop(m,"Stage")==2 and prop(m,"Golden") for m in copies[w])==expected
               for w in worlds()),14,"gold count")
    start=mol.get_actor_location()
    await asyncio.sleep(.45)
    assert (mol.get_actor_location()-start).length()>15
    assert prop(mol,"NextPay")==10
    winner=client if globals().get("MIO_CLIENT_WINS",lag>0) else server
    winning_id=pid(local(winner))
    assert scores(server)==settled,trace
    expected_score=settled[winning_id]+10
    place(winner,mol.get_actor_location()+V(0,0,27),yaw)
    await wait(lambda:all(scores(w)[winning_id]==expected_score for w in worlds()),2,"double pay")
    pocket=mol.get_actor_location()
    await asyncio.sleep(.55)
    assert (mol.get_actor_location()-pocket).length()<3
    for w in worlds():
        b=replica(w,winning_id)
        assert prop(b,"SunkIn") and prop(b,"Frozen")
        assert (b.get_actor_location()-pocket).length()<90
    assert not prop(replica(server,winning_id).character_movement,"ignore_client_movement_error_checks_and_correction")
    trace.append(("held",winning_id,pocket.to_tuple()))
    trace.append(("gold",expected,scores(server)))
    await shot(client,"gold")
    await wait(lambda:not prop(local(winner),"SunkIn") and speed(local(winner))>480,3,"gold spit")
    await asyncio.sleep(1.4)
    place(winner,V(-1550 if winner==client else 1630,-1240,2027),0)
    await wait(lambda:all(prop(G.get_game_state(w),"Phase")==2 for w in worlds()),29,"results")
    await asyncio.sleep(.75)
    result=roster(server)
    trace.append(("results",result))
    assert all(roster(w)==result for w in worlds()),[roster(w) for w in worlds()]
    expected_final=dict(settled)
    expected_final[winning_id]=expected_score
    assert scores(server)==expected_final and result[winning_id][1]==1,result
    for total,rank,label in result.values():
        assert rank==1+sum(other[0]>total for other in result.values()),result
        assert label==str(total)+" points",result
    await shot(client,"winner")
    await asyncio.sleep(2.6)
    await shot(client,"results")


async def run():
    assert not worlds()
    origin="Lobby" if mode in ("dev","lobby","showdown","board") else "MoleInOne"
    assert editor.get_editor_world().get_name()==origin
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=windows,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True,client_window_width=1280 if windows<=3 else 768,client_window_height=718 if windows<=3 else 430)
    original={k:prop(settings,k) for k in opts}
    status="FAILED"
    started=False
    trace.append(("settings",mode,count,windows,lag,globals().get("MIO_SHORT",False)))
    try:
        for k,v in opts.items():
            settings.set_editor_property(k,v)
        assert not worlds() and editor.get_editor_world().get_name()==origin
        L.editor_request_begin_play()
        started=True
        await wait(lambda:len(worlds())==windows and all(local(w) and G.get_game_state(w) for w in worlds()),40,"PIE")
        await asyncio.sleep(.5)
        if count>windows:
            seats=[host()]+[w for w in worlds() if w!=host()]
            for i in range(count-windows):
                G.create_player(seats[i%windows],-1,True)
                await asyncio.sleep(.15)
            await wait(lambda:len(roster(host()))==count,6,"extra local players")
            await asyncio.sleep(.7)
        if origin=="Lobby":
            await travel()
        await play()
        assert not issues,issues
        status="GAMEPLAY PASS"
        return str((folder.name,trace))
    except Exception as exc:
        trace.append(("exception",repr(exc)))
        raise
    finally:
        if probe:
            probe[1].cancel()
        if started and worlds():
            command("NetEmulation.PktLag 0")
            command("p.NetShowCorrections 0")
            L.editor_request_end_play()
            await asyncio.sleep(.8)
        for k,v in original.items():
            settings.set_editor_property(k,v)
        (folder/"trace.txt").write_text(repr((status,trace,issues)))
        (folder/"samples.json").write_text(json.dumps(samples))


await run()
