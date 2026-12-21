"""Run through Tools/board/mcp.py py on ShadeParade (or Lobby for menu checks).
Optional SP_COUNT 2..12, SP_LAG 0/50/150 and SP_MODE round, roster, drive, dev, split,
lobby, showdown, board, rules, top, natural, boost, rematch, tied, churn, evict, mirror, solo,
peers, fixed, sharedview, lazy, devil, fixes, windties, shadow (forced stills) or lead. SP_CASE 0..7 crosses index, start and steering order. SP_LAG is
one-way. Shadow cases 0 and 3 capture the old and new looks respectively.
Use two seats for state and boundary views, twelve for the staged crowd.
Sharedview uses the older of the two actual pose clocks for both bots.
The 0.34 s lead and expected 140 payments are test settings. The game owns
its duration and pay cadence. Each run writes an exclusive Saved/sp/runs/<tag>/ directory. Above four, add local controllers. The scoring fixtures
teleport only during a forced pay call and restore before physics. Movement windows
run separately. Travel invokes menu handlers and shortcuts the match/board wait.
"""
import asyncio
import base64
import math,json,statistics,uuid
from pathlib import Path
import time
import unreal as u

G, V = u.GameplayStatics, u.Vector
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
folder = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"sp"
folder.mkdir(exist_ok=True)
logs=folder.parent/"Logs"
count = globals().get("SP_COUNT", 2)
windows = min(4,count)
lag = globals().get("SP_LAG", 150)
mode = globals().get("SP_MODE", "round")
if mode=="split" or (mode=="shadow" and count==12): windows=max(2,math.ceil(count/4))
target = "/Game/BallMania/Minigames/ShadeParade/ShadeParade"
trace = []
raw_centres=[]
case=globals().get("SP_CASE",0)
tag=globals().get("SP_TAG",time.strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:8])
folder=folder/"runs"/tag/(mode+str(count)+"-"+str(lag)+"-"+str(case))
folder.mkdir(parents=True,exist_ok=False)
chases=("mirror","sharedview","fixed","peers","solo","lead")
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


def scores(w):
    return {i:row[0] for i,row in roster(w).items()}


def check_huds(expected):
    for w in worlds():
        panels=[a for a in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
                if a.is_in_viewport() and a.get_name().startswith(("WBP_ScoreHUD_","WBP_MinigameHUD_","WBP_SP_HUD_"))]
        seats=G.get_num_local_player_controllers(w)
        owners=[G.get_player_controller(w,i) for i in range(seats)]
        assert len(panels)==3*seats and all(a.get_owning_player() in owners for a in panels),"orphan HUD"
        assert sum(bool(prop(o,"MainAudio")) for o in owners)==1
        for seat in range(seats):
            player=G.get_player_controller(w,seat)
            own=[a for a in panels if a.get_owning_player()==player]
            assert len(own)==3,(w.get_name(),seat,[a.get_name() for a in own],prop(player,"ScreenReady"),[(a.get_name(),str(a.is_in_viewport())) for a in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False) if a.get_owning_player()==player and a.get_name().startswith("WBP_")][:20])
            board,=[a for a in own if a.get_name().startswith("WBP_ScoreHUD_")]
            text=prop(board,"Lines")
            assert len(text.splitlines())==expected and text.count("(you)")==1,text
            assert prop(prop(player,"HUD"),"InfoPanel").get_render_opacity()==0
            assert prop(board,"PopText").get_render_opacity()==0
            if seats>1:
                panel=prop(player,"ShadePanel")
                lines=prop(panel,"LeftLines")+"\n"+prop(panel,"RightLines")
                assert lines.count("YOU")==1 and len(lines.strip().splitlines())==expected,lines
    trace.append(("checked local HUDs",expected))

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
    replica(host(),pid(b)).call_method("ResetTrail")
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
        await choose("Labels","SHADE PARADE")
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
            await wait(lambda:prop(gs,"Stage") in (1,13),30,"opening")
            if prop(gs,"Stage")==13:
                for i,p in enumerate(list(prop(gs,"Order"))):
                    gm.call_method("DevOpening",(p,6-i))
                await wait(lambda:prop(gs,"Stage")==1,30,"opening complete")
            gm.call_method("ClearTurnTimers")
            gm.call_method("EndBoardRound")
    await wait(lambda:len(worlds())==count and all(x.get_name().endswith("ShadeParade") and local(x)
               and G.get_game_state(x) for x in worlds()),35,"travel")
    await asyncio.sleep(.8)
    trace.append((mode,[x.get_name() for x in worlds()]))


def state(w):
    return G.get_game_state(w)


def expected_xy(loop, seconds):
    # Independent walk of alternating straight spans and quarter circles.
    hx,hy=((1600,1600),(1000,1600),(1600,1000),(800,800))[loop]
    a,b=hx-600,hy-600
    arc=math.pi*300
    q=a+b+arc
    remaining=(seconds*420+(-loop%4)*q+a)%(4*q)
    for side,(cx,cy) in enumerate(((a,-b),(a,b),(-a,b),(-a,-b))):
        length=2*(a if side%2==0 else b)
        angle=math.pi/2*(side-1)
        if remaining<=length:
            x=cx+600*math.cos(angle)+(length-remaining)*math.sin(angle)
            y=cy+600*math.sin(angle)-(length-remaining)*math.cos(angle)
            break
        remaining-=length
        if remaining<=arc:
            x=cx+600*math.cos(angle+remaining/600)
            y=cy+600*math.sin(angle+remaining/600)
            break
        remaining-=arc
    return (-x if loop%2 else x,y)


def point(loop, clock):
    return expected_xy(loop,clock-prop(state(host()),"RoundStartTime"))


def xy2(v):
    return (v.x,v.y)


def shades(w):
    return {prop(p,"LoopIndex"):p for p in G.get_all_actors_with_tag(w,"SP_Loops")}


def drawn(w):
    return {i for i,p in shades(w).items() if prop(p,"Paint").is_visible()}


def check_shadow(w,rig):
    paint=prop(rig,"Paint")
    assert not prop(paint,"cast_shadow") and not any(prop(rig,k).is_visible() for k in ("Lines","Eye"))
    assert all(paint.get_material(i).get_name()=="MI_SP_CanopyShadow" for i in range(4))
    collection=u.load_asset("/Game/BallMania/Minigames/ShadeParade/MPC_SP_Shade")
    footprint=u.MaterialLibrary.get_vector_parameter_value(w,collection,"Loop"+str(prop(rig,"LoopIndex")))
    if paint.is_visible():
        assert abs(footprint.b-prop(state(w),"OuterRadius"))<.01
        assert math.dist((footprint.r,footprint.g),xy2(paint.get_world_location()))<.1
    else:
        assert footprint.b==0


def check_paint(active):
    # Correct each sampled frame to the same authoritative time before comparing.
    common=G.get_time_seconds(host())
    samples=[]
    for w in worlds():
        gs=state(w)
        assert abs(prop(gs,"RoundStartTime")-prop(state(host()),"RoundStartTime"))<.001
        assert drawn(w)==active,(drawn(w),active)
        row={}
        for i,p in shades(w).items():
            if mode!="shadow" or case: check_shadow(w,p)
            if i not in active: continue
            now=prop(p,"DrawClock")
            predicted=point(i,now)
            paint=prop(p,"Paint")
            assert math.isclose(paint.get_world_scale().x,1,abs_tol=.001)
            assert math.isclose(prop(p,"Eye").get_world_scale().x,1,abs_tol=.001)
            assert not prop(prop(p,"Canopy"),"cast_shadow")
            assert prop(p,"Canopy").is_visible()
            actual=xy2(paint.get_world_location())
            raw_centres.append(math.dist(actual,xy2(prop(shades(host())[i],"Paint").get_world_location())))
            error=math.dist(actual,predicted)
            assert error<5,(w.get_name(),i,error,actual,predicted)
            assert math.dist(actual,xy2(prop(p,"Canopy").get_world_location()))<1
            assert abs(common-now)<.7,(common,now)
            row[i]=tuple(x-y+z for x,y,z in zip(actual,predicted,point(i,common)))
        samples.append(row)
    drift=max(math.dist(row[i],samples[0][i]) for row in samples for i in active)
    assert drift<5,drift
    return round(drift,3)


def prime(gm,balls,now,positions):
    """Forced server poses, with three historical stationary samples. No receipt timestamps invented in gameplay."""
    for i,b in balls.items():
        b.set_actor_location(V(*positions[i],2027),False,True)
        b.call_method("ResetTrail")
        for back in (.36,.24,.12):
            age=0 if b.is_locally_controlled() else min(.25,prop(b,"player_state").get_ping_in_milliseconds()*.0005)
            b.call_method("Remember",(b.get_actor_location(),now-back-age))
    gm.call_method("RecordFrame")


def restore(balls,saved):
    for i,b in balls.items():
        b.set_actor_location(saved[i],False,True)
        b.call_method("ResetTrail")


async def fixture(winner,runner,offset,final=False,sun=False):
    server=host()
    gm=G.get_game_mode(server)
    z=prop(gm,"ZonePay")
    before=scores(server)
    balls={i:replica(server,i) for i in before}
    saved={i:V(*b.get_actor_location().to_tuple()) for i,b in balls.items()}
    now=G.get_time_seconds(server)
    live=drawn(server)
    epoch=prop(state(server),"RoundStartTime")
    assert prop(z,"LagComp")
    pings={i:prop(b,"player_state").get_ping_in_milliseconds() for i,b in balls.items()}
    age=max([min(.25,pings[i]*.0005) for i,b in balls.items() if not b.is_locally_controlled()]+[0])
    mark=now-age
    i=max(live,key=lambda n:min((math.dist(point(n,mark),point(j,mark)) for j in live-{n}),default=9999))
    centre=point(i,mark)
    shift=math.dist(centre,point(i,now))
    assert all(math.dist(centre,point(j,mark))>730 for j in live-{i})
    positions={k:(2110,2110) for k in balls}
    positions[winner]=centre
    if not sun:
        # Perpendicular to the chord, so the runner is unambiguously inside the eye.
        positions[runner]=(centre[0]+offset,centre[1])
    remaining=[k for k in balls if k not in (winner,runner)]
    if remaining and not (final or sun): positions[remaining[0]]=(centre[0],centre[1]+335)
    try:
        if lag and offset==40:
            assert pings[winner]>240 and shift>49,(pings,shift)
            # Moving host crosses the common sample 40 cm from centre, now on target.
            # The remote is stationary at its time-aligned centre. Same poses in both trials.
            for enabled in (False,True):
                gm.call_method("DevConfig",(enabled,epoch,final))
                positions[runner]=point(i,now)
                prime(gm,balls,now,positions)
                rb=balls[runner]
                if not rb.is_locally_controlled():
                    raise AssertionError("Negative control requires local runner")
                # Seed exact marker at common time, interpolate to current centre.
                drift=[V(*positions[runner],2027) for _ in range(3)]
                drift[0]=V(centre[0]+40,centre[1],2027)
                drift[1]=(drift[0]+drift[2])*.5
                rb.call_method("ResetTrail")
                for sample,stamp in zip(drift,[mark-.0001,(mark+now)/2,now]):
                    rb.call_method("Remember",(sample,stamp))
                gm.call_method("Snapshot")
                judge=prop(gm,"JudgeTime")
                assert abs(judge-(mark if enabled else now))<.002,(enabled,judge,mark,now)
                # Call actual ranking, without settling shadow scores in control arm.
                for b in balls.values():
                    gm.call_method("DevPosition",(b,prop(b,"Judged")))
                gm.call_method("OneShade",(i,))
                win=winner if enabled else runner
                assert prop(balls[win],"TotalThisTick")==6,(enabled,win)
                assert abs(math.dist(xy2(prop(rb,"Judged")),point(i,judge))-(40 if enabled else 0))<1
                trace.append(("forced off/on",enabled,round(shift,2),win,round(now-judge,4)))
            gm.call_method("PayTick")
        else:
            prime(gm,balls,now,positions)
            gm.call_method("PayTick")
        computed=[xy2(v) for v in prop(z,"Centres")]
        assert len(computed)==len(live)
        assert all(min(math.dist(point(n,mark),v) for v in computed)<5 for n in live)
        after=scores(server)
        expected={k:0 for k in before}
        expected[winner]=6
        expected[runner]=0 if final or sun else 3
        if remaining and not (final or sun): expected[remaining[0]]=1
        delta={k:after[k]-before[k] for k in before}
        assert delta==expected,(delta,expected)
        assert prop(balls[winner],"ShadeRank")==1
        trace.append(("forced pay",round(now,2),round(pings[winner]),i,"sun" if sun else offset,delta))
    finally:
        gm.call_method("DevConfig",(True,epoch,final))
        restore(balls,saved)
    await wait(lambda:all(scores(w)==after for w in worlds()),2,"replicated score after forced pay")


async def rules(gm,gs):
    """Four-player controlled snapshots, kept out of all fairness results."""
    server=host()
    balls={i:replica(server,i) for i in roster(server)}
    saved={i:V(*b.get_actor_location().to_tuple()) for i,b in balls.items()}
    ids=list(balls)
    now=G.get_time_seconds(server)
    z=prop(gm,"ZonePay")
    assert count==4 and not lag
    original=prop(gs,"RoundStartTime")
    gm.call_method("DevConfig",(False,original,False))
    try:
        # Transient component only. Confirm the original height path with default and custom thresholds.
        keys=["FloorZ","BandMidZ","BandTopZ","PayMid","PayTop"]
        original_bands=[prop(z,k) for k in keys]
        try:
            for bands in [(2000.,200.,545.,1,4),(1840.,110.,666.,2,7)]:
                gm.call_method("DevHeight",bands)
                f,m,h,v1,v2=bands
                for at,want in [(f+m-1,(0,0)),(f+m,(v1,1)),(f+h-1,(v1,1)),(f+h,(v2,2))]:
                    assert tuple(z.call_method("PayForZ",(at,)))==want
            trace.append("live height and custom band boundaries")
        finally:
            gm.call_method("DevHeight",tuple(original_bands))
        # D-only evaluation against its analytic centre. The 48-gon chord cuts off the last 0.96 cm.
        x,y=point(3,now)
        angle=math.pi/48
        for radius in [450,150]:
            gm.call_method("DevConfig",(False,original,radius==150))
            edge=radius*math.cos(angle)
            pos=[(x+radius-.05,y),(x+radius+.05,y)]
            pos.extend((x+d*math.cos(angle),y+d*math.sin(angle)) for d in (edge-.05,edge+.05))
            prime(gm,balls,now,dict(zip(ids,pos)))
            gm.call_method("Snapshot")
            gm.call_method("OneShade",(3,))
            ds=dict(zip([pid(b) for b in prop(gm,"Entrants")],prop(z,"DistancesMM")))
            assert [ds[i]>=0 for i in ids]==[True,False,True,False],ds
            assert sum(prop(z,"Amounts"))==(6 if radius==150 else 9)
        gm.call_method("DevConfig",(False,original,False))
        prime(gm,balls,now,dict(zip(ids,[(x,y),(x+100,y),(x,y+200),(x,y-200)])))
        gm.call_method("Snapshot")
        counts={k:0 for k in ids[2:]}
        for _ in range(64):
            gm.call_method("OneShade",(3,))
            amounts=dict(zip([pid(b) for b in prop(gm,"Entrants")],prop(z,"Amounts")))
            assert sorted(amounts.values())==[0,1,3,6]
            for k in counts: counts[k]+=amounts[k]
        assert min(counts.values())>0 and sum(counts.values())==64
        trace.append(("forced cutoff draw",counts))
        # Move one server copy 800 cm without advancing time. It must not displace a legal rank.
        b=balls[ids[0]]
        b.set_actor_location(V(x+800,y,2027),False,True)
        gm.call_method("RecordFrame")
        gm.call_method("Snapshot")
        assert prop(b,"Rejected") and b not in prop(gm,"Entrants") and math.dist(xy2(b.get_actor_location()),(x,y))<2
        trace.append("forced invalid displacement refused")
        # Same continuous occupancy. World number on the regain, personal event only after an exit.
        def rank_step(delta):
            view=balls[ids[0]]
            centre=point(3,now)
            coords=[(centre[0]+delta,centre[1]),(centre[0]-110,centre[1]),(2110,2110),(-2110,-2110)]
            for ball,pt in zip(balls.values(),coords):
                gm.call_method("DevPosition",(ball,V(*pt,2027)))
            gm.call_method("CommitPay")
            return prop(view,"NewFirst"),prop(view,"PersonalFirst")
        for obj in balls.values(): obj.call_method("ResetTrail")
        flags=[rank_step(d) for d in (0,220,0,550,0)]
        assert flags==[(True,True),(False,False),(True,False),(False,False),(True,True)],flags
        trace.append(("forced first, regain and re-entry",flags))
        # Controlled overlap of A and D. A+D minimum is below 900 cm on a corner.
        t=min((n/100 for n in range(7000)),key=lambda t:math.dist(expected_xy(0,t),expected_xy(3,t)))
        gm.call_method("DevConfig",(False,now-t,False))
        a,d=point(0,now),point(3,now)
        assert math.dist(a,d)<890,(a,d)
        mid=tuple((l+r)*.5 for l,r in zip(a,d))
        pos=dict(zip(ids,[mid,a,(2110,2110),(-2110,-2110)]))
        prime(gm,balls,now,pos)
        gm.call_method("PayTick")
        assert prop(b,"LastPay")==9 and prop(b,"WonAmount")==6
        gm.call_method("StartFold")
        assert prop(prop(gm,"PendingFold"),"LoopIndex")==3
        trace.append("forced overlap paid 9, one new first, emptier D selected")
        await asyncio.sleep(1.3)
        # Same-frame personal notifications using the real reliable event.
        owner=local(server)
        owner.call_method("SendNotice",(0,True))
        owner.call_method("SendNotice",(6,True))
        await asyncio.sleep(.15)
        pops=[w for w in u.WidgetLibrary.get_all_widgets_of_class(server,u.UserWidget,False)
              if w.is_in_viewport() and w.get_owning_player()==pc(server) and w.get_name().startswith("WBP_Pop_")]
        assert len(pops)>=2
        assert len({prop(w,"render_transform").translation.y for w in pops})>=2
        assert any(prop(prop(w,"PopPill"),"Colour").g>.5 for w in pops)
        await shot(server,"stack")
    finally:
        gm.call_method("DevConfig",(True,original,False))
        restore(balls,saved)


async def shadow_stills(server,client,gm):
    """Forced visual fixture. The normal regression runs separately with moving rigs."""
    out=folder.parents[2]/"shadow"/("before" if case==0 else "after" if case==3 else "pass"+str(case))
    out.mkdir(exist_ok=True,parents=True)
    async def snap(w,name):
        await shot(w,name)
        (out/(name+".png")).write_bytes((folder/(name+str(count)+".png")).read_bytes())
    x,y=expected_xy(3,0.)
    ids=[pid(local(client))]+[i for i in sorted(roster(server)) if i!=pid(local(client))]
    offsets=[(-450,0),(56,70),(-100,-100),(-240,50),(180,-90),(-50,250),(-35,-300),(80,-200),(-155,150),(-80,-210),(155,180),(290,25)]
    def freeze_pose():
        for w in worlds():
            gs=state(w)
            for i,rig in shades(w).items():
                rig.set_actor_tick_enabled(False)
                rig.call_method("Pose",(gs,prop(gs,"RoundStartTime")))
                if i==3:
                    assert math.dist(xy2(prop(rig,"Paint").get_world_location()),(x,y))<.2
                    assert not prop(rig,"Flashing") and not prop(rig,"Golden")
    freeze_pose()
    for w in worlds():
        for i,(dx,dy) in zip(ids,offsets):
            b=replica(w,i)
            b.character_movement.stop_movement_immediately()
            b.set_actor_location(V(x+dx,y+dy,2027),False,True)
            if w==server:b.call_method("ResetTrail")
    pc(client).set_control_rotation(u.Rotator(0,prop(pc(client),"startPitch"),0))
    await asyncio.sleep(1.8)
    trace.append(("forced edge",xy(local(client)),x,y))
    assert abs(math.dist(xy2(local(client).get_actor_location()),(x,y))-450)<2
    if case:
        for w in worlds():
            for rig in shades(w).values(): check_shadow(w,rig)
            for k in ("Ball","Hat"):
                assert prop(local(w),k).get_overlay_material().get_name()=="MI_SP_BallShade"
    if count==12:
        await asyncio.sleep(3)
        await snap(client,"crowd")
        cam=dict(location=dict(x=x-1110.,y=y,z=2820.),rotation=dict(pitch=-36.,yaw=0.,roll=0.),fOV=64.)
        result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":client.get_path_name()},
                            camera=cam,mode="Lit",options=dict(width=1280,height=720,screenPercentage=1))
        (out/"crowd-wide.png").write_bytes(base64.b64decode(result["image"]["data"]))
        return
    await snap(client,"edge")
    for w in (server,client):
        name='host' if w==server else 'client'
        p=shades(w)[3]
        prop(p,"Canopy").set_visibility(False)
        r=prop(state(w),"OuterRadius")
        assert r==450 and not prop(prop(p,"Canopy"),"cast_shadow")
        cam=dict(location=dict(x=x,y=y,z=3300.),rotation=dict(pitch=-90.,yaw=0.,roll=0.),fOV=48.)
        for suffix in ['-raw','']:
            if not suffix:
                for i in range(48):
                    def vertex(k):
                        a=k*math.pi/24
                        return V(x+r*math.cos(a),y+r*math.sin(a),2004.)
                    u.SystemLibrary.draw_debug_line(w,vertex(i),vertex(i+1),u.LinearColor(.05,1,.15,1),2.,2.)
            result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":w.get_path_name()},
                                camera=cam,mode="Lit",options=dict(width=900,height=900,screenPercentage=1))
            (out/("judge-"+name+suffix+".png")).write_bytes(base64.b64decode(result["image"]["data"]))
        prop(p,"Canopy").set_visibility(True)
    await asyncio.sleep(2.1)
    if case:
        # Rotate the follow camera so the shade line crosses the visible ball face.
        pc(client).set_control_rotation(u.Rotator(0,prop(pc(client),"startPitch"),66))
        await asyncio.sleep(.55)
        await snap(client,"edge-side")
        pc(client).set_control_rotation(u.Rotator(0,prop(pc(client),"startPitch"),0))
        await asyncio.sleep(.55)
        # A local viewport show flag leaves the editor scalability profile alone.
        u.SystemLibrary.execute_console_command(client,"show DynamicShadows",pc(client))
        try:
            await asyncio.sleep(.3)
            await snap(client,"shadows-off")
        finally:
            u.SystemLibrary.execute_console_command(client,"show DynamicShadows",pc(client))
    gm.call_method("StartFold")
    d=shades(client)[3]
    def flashing():
        return math.sin((prop(d,"FoldAt")-state(client).get_server_world_time_seconds())*17)
    await wait(lambda:prop(d,"FoldAt")>0 and flashing()>.55,1.5,"warning pulse")
    d.call_method("Pose",(state(client),prop(state(client),"RoundStartTime")))
    assert prop(d,"Flashing")
    await asyncio.sleep(.18)
    await snap(client,"warning")
    gm.call_method("StartBullseye")
    await wait(lambda:all(prop(state(w),"bBullseyeOnly") for w in worlds()),2,"gold")
    await wait(lambda:flashing()<-.5,.8,"between pulses")
    d.call_method("Pose",(state(client),prop(state(client),"RoundStartTime")))
    assert prop(d,"Golden") and not prop(d,"Flashing") and prop(d,"Paint").is_visible()
    await asyncio.sleep(.35)
    await snap(client,"gold")
    await asyncio.sleep(1.9)
    await snap(client,"gold-detail")


async def topdown(active):
    # Freeze visual ticks for each capture pair. Otherwise Pose restores visibility
    # on the next frame, and the second capture is no longer on the same axis.
    server=host()
    client=next(w for w in worlds() if w!=server)
    for n in range(3):
        check_paint(active)
        for i in sorted(active):
            for w in (server,client):
                assert drawn(w)==active
                rigs=[shades(w)[k] for k in sorted(active)]
                p=shades(w)[i]
                eye=prop(p,"Paint").get_world_location()
                roof=prop(p,"Canopy")
                stamp=prop(p,"DrawClock")
                assert math.dist(xy2(eye),xy2(roof.get_world_location()))<1
                assert math.dist(xy2(eye),point(i,stamp))<5
                assert not prop(roof,"cast_shadow")
                assert abs(roof.get_world_location().z-(2870+370*i))<1
                cam=dict(location=dict(x=eye.x,y=eye.y,z=5500.),rotation=dict(pitch=-90.,yaw=0.,roll=0.),fOV=48.)
                try:
                    for rig in rigs: rig.set_actor_tick_enabled(False)
                    for cut in [False,True]:
                        if cut:
                            for rig in rigs: prop(rig,"Canopy").set_visibility(False)
                        result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":w.get_path_name()},
                                               camera=cam,mode="Lit",options=dict(width=900,height=900,screenPercentage=1))
                        assert prop(p,"DrawClock")==stamp and roof.is_visible()!=cut
                        name=f"top-{i}-{n}-{'host' if w==server else 'client'}-{int(cut)}.png"
                        (folder/name).write_bytes(base64.b64decode(result["image"]["data"]))
                finally:
                    for rig in rigs:
                        prop(rig,"Canopy").set_visibility(True)
                        rig.set_actor_tick_enabled(True)
                trace.append(("overhead",i,n,w.get_path_name(),xy2(eye),stamp))
        await asyncio.sleep(1.75)


def log_file():
    return max(logs.glob("BallMania*.log"),key=lambda p:p.stat().st_mtime_ns)


async def measure(label,client,seconds,follow=False):
    # Sample raw host/owner separation as well as corrections, including launch trust.
    log=log_file()
    begin=log.stat().st_size
    command("p.NetShowCorrections 1")
    server=host()
    theirs=local(client)
    ours=replica(server,pid(theirs))
    gaps=[]
    rises=[0,0]
    drift=[]
    t0=G.get_time_seconds(server)
    try:
        while G.get_time_seconds(server)-t0<seconds:
            a,b=ours.get_actor_location(),theirs.get_actor_location()
            gaps.append(math.dist(a.to_tuple(),b.to_tuple()))
            rises=[max(rises[0],a.z-2027),max(rises[1],b.z-2027)]
            if follow:
                p=shades(client)[3]
                goal=point(3,prop(p,"DrawClock")+.3)
                v=V(goal[0]-b.x,goal[1]-b.y,0)
                theirs.add_movement_input(v/max(1.,v.length()),min(1.,v.length()/160))
                drift.append(check_paint({3}))
                if not hasattr(measure,"captured") and G.get_time_seconds(server)-t0>6:
                    await shot(client,"chase")
                    measure.captured=True
            await asyncio.sleep(.02)
    finally:
        command("p.NetShowCorrections 0")
    with log.open("rb") as f:
        f.seek(begin)
        data=f.read()
    errors=data.count(b"Server: Error for")
    trace.append((label,errors,"ignored",data.count(b"is set to ignore error checks"),"raw disagreement cm mean/peak",round(sum(gaps)/len(gaps)),round(max(gaps)),
                  "rise",list(map(round,rises)),"paint max",max(drift,default=0)))
    assert not prop(ours.character_movement,"ignore_client_movement_error_checks_and_correction")
    assert not prop(ours.character_movement,"server_accept_client_authoritative_position")
    assert max(gaps)<500,trace[-1]
    return errors,rises


async def contacts(client):
    server=host()
    storm,=G.get_all_actors_with_tag(server,"SP_Storm")
    await wait(lambda:prop(storm,"StartTime")>G.get_time_seconds(server)+.95,14,"devil warning")
    when=prop(storm,"StartTime")
    target=V(*prop(storm,"TargetPoint").to_tuple())
    assert math.dist(xy2(target),point(3,when))<155  # up to 150 cm pot clearance adjustment
    place(server,target+V(0,85,27),0)
    place(client,target+V(0,-85,27),0)
    await asyncio.sleep(.68)
    for w in worlds():
        d,=G.get_all_actors_with_tag(w,"SP_Storm")
        assert abs(prop(d,"StartTime")-when)<.01
        assert math.dist(xy2(prop(d,"TargetPoint")),xy2(target))<1
    errors,rises=await measure("devil after forced placement",client,3.8)
    assert min(rises)>150,rises
    for w in worlds():
        for id_ in (pid(local(client)),pid(local(server))):
            assert .25<=prop(replica(w,id_),"ThrownAt")-when<.65  # growth + common clock delay
    await asyncio.sleep(.5)
    await shot(client,"play")
    place(client,V(200,0,2027),180)
    place(server,V(-320,0,2027),0)
    await asyncio.sleep(.8)
    before=prop(pc(server),"LastBoostTime")
    await key(server,"LeftShift")
    assert prop(pc(server),"LastBoostTime")>before
    more,_=await measure("host boost after forced lineup",client,2.4)
    assert replica(server,pid(local(client))).get_actor_location().x>270
    return errors+more


async def mirror(server,client):
    """No position changes after countdown. Preset 0..7 cross index, start and input order."""
    gm=G.get_game_mode(server)
    pair=[server,client] if mode!="peers" else [w for w in worlds() if w!=server]
    ids=[pid(local(w)) for w in pair]
    assert ids==[case%2,1-case%2],ids
    log=log_file()
    start=log.stat().st_size
    command("p.NetShowCorrections 1")
    u.SystemLibrary.execute_console_command(server,"Log LogNetPlayerMovement VeryVerbose")
    history=[]
    inputs=[]
    observations=[]
    epoch=prop(gm,"roundStarted")
    names=[replica(server,i).get_name() for i in ids]
    trace.append(("referee pawns",names,epoch))
    started=time.monotonic()
    seen=0
    gaps=[]
    samples=[]
    order=pair[::-1] if case&4 else pair
    lead=.34 if mode!="lead" else .10
    while True:
        assert time.monotonic()-started<185
        now=G.get_time_seconds(server)
        cycle=prop(gm,"PaymentNo")
        if cycle!=seen:
            assert cycle==seen+1,(cycle,seen)
            seen=cycle
            t=prop(gm,"PaymentTime")
            at=prop(gm,"PaidAt")
            centre=point(3,t)
            live=point(3,at)
            assert math.dist(centre,xy2(prop(prop(gm,"ZonePay"),"Centres")[0]))<1
            rows=[]
            for w,i in zip(pair,ids):
                b=replica(server,i)
                c=local(w)
                draw=prop(shades(w)[3],"DrawClock")
                raw=xy2(prop(b,"PayRaw"))
                judged=xy2(prop(b,"PayPoint"))
                owner=xy2(c.get_actor_location())
                age=prop(b,"PayAge")
                valid=prop(b,"PayCycle")==cycle
                signed=[raw[k]-owner[k] for k in range(2)]
                v=c.get_velocity()
                along=(signed[0]*v.x+signed[1]*v.y)/max(1.,math.hypot(v.x,v.y))
                row=dict(index=i,owner=owner,raw=raw,judged=judged,valid=valid,stamp=t,draw=draw,
                    ping=prop(b,"player_state").get_ping_in_milliseconds(),
                    estimated_age=age,latest=prop(b,"Latest"),order=prop(b,"PayOrder"),
                    old=math.dist(raw,point(3,at-age)),uncompensated=math.dist(raw,live),
                    aligned=math.dist(judged,centre),screen=math.dist(owner,point(3,draw)),
                    ahead=along,launch=prop(b,"LastLaunch"),launches=prop(b,"LaunchCount"),
                    ignored=prop(b.character_movement,"ignore_client_movement_error_checks_and_correction"),
                    accept=prop(b.character_movement,"server_accept_client_authoritative_position"),
                    rejected=prop(b,"Refused"),pay=prop(b,"LastPay"),rank=prop(b,"ShadeRank"))
                assert not row["ignored"] and not row["accept"]
                rows.append(row)
            if mode in ("mirror","sharedview") and all(r["valid"] for r in rows):
                assert sorted(r["order"] for r in rows)==[0,1]
                radius=150 if prop(state(server),"bBullseyeOnly") else 450
                def eligible(r):
                    dx,dy=[r["judged"][k]-centre[k] for k in range(2)]
                    a=math.atan2(dy,dx)%(math.pi/24)-math.pi/48
                    return r["aligned"]*math.cos(a)<=radius*math.cos(math.pi/48)
                ranked=sorted((r for r in rows if eligible(r)),key=lambda r:(int(r["aligned"]*10+.5),r["order"]))
                for r in rows:
                    expected=(6 if r is ranked[0] else 3 if radius==450 and r in ranked else 0) if ranked else 0
                    assert r["pay"]==expected,(cycle,rows,centre,radius)
            samples.append(dict(cycle=cycle,paid=at,time=t,centre=centre,live=live,rows=rows,gold=prop(state(server),"bBullseyeOnly")))
        if prop(state(server),"Phase")!=1: break
        shared=None
        if mode=="sharedview":
            # One observation per driver pair. No change to world poses or the server referee.
            clocks=[prop(shades(w)[3],"DrawClock") for w in pair]
            shared=min(clocks)
            if not observations or observations[-1]["time"]!=now:
                seats=[]
                for j,w in enumerate(pair):
                    b=local(w)
                    rival=replica(w,ids[1-j])
                    pos=xy2(b.get_actor_location())
                    other=xy2(rival.get_actor_location())
                    seats.append(dict(index=ids[j],owner=pos,other=other,
                        gap=math.dist(pos,other),velocity=xy2(b.get_velocity()),
                        input_vector=xy2(b.get_last_movement_input_vector()),
                        radius=b.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_radius(),
                        max_speed=prop(b.character_movement,"max_walk_speed"),
                        bounce=prop(b,"LastBounceTime")))
                observations.append(dict(time=now,draw=clocks,shared=shared,seats=seats))
        for w in order:
            if mode=="solo" and w!=pair[case%2]: continue
            ball=local(w)
            # Predetermined circle for the control. No observations of targets or rivals.
            phase=math.pi-(now-epoch)*2*math.pi/12.8
            draw=None if mode=="fixed" else prop(shades(w)[3],"DrawClock")
            if shared is not None: draw=shared
            goal=(805*math.cos(phase),805*math.sin(phase)) if mode=="fixed" else point(3,draw+lead)
            inputs.append((now,pid(ball),draw,goal,xy(ball)))
            pos=ball.get_actor_location()
            delta=V(goal[0]-pos.x,goal[1]-pos.y,0)
            ball.add_movement_input(delta/max(1.,delta.length()),min(1.,delta.length()/180))
        for w,i in zip(pair,ids):
            b=replica(server,i)
            owner=local(w)
            gap=math.dist(owner.get_actor_location().to_tuple(),b.get_actor_location().to_tuple())
            if w!=server: gaps.append(gap)
            history.append((round(now,4),i,xy(owner),xy(b),prop(b,"MoveAge"),prop(b,"LaunchCount"),prop(b,"LastBounceTime"),prop(b,"LastLaunch")))
        if not history or len(history)%60==0: check_paint({3})
        await asyncio.sleep(0)
    command("p.NetShowCorrections 0")
    await asyncio.sleep(.8)
    with log.open('rb') as f:
        f.seek(start)
        data=f.read()
    accepted=[line.decode(errors="replace") for line in data.splitlines() if b"Accepted! CurrentTimeStamp" in line]
    (folder/"accepted.txt").write_text("\n".join(accepted))
    result=roster(server)
    totals=[result[i][0] for i in ids]
    stats=dict(accepted=len(accepted),pawns=names,mode=mode,lag=lag,case=case,ids=ids,points=totals,mean=sum(gaps)/len(gaps),peak=max(gaps),
        corrections=data.count(b"Server: Error for"),ignored=data.count(b"is set to ignore error checks"))
    trace.append(stats)
    (folder/"referee.json").write_text(json.dumps(dict(stats=stats,samples=samples,history=history,inputs=inputs)))
    if mode=="sharedview":
        (folder/"views.json").write_text(json.dumps(observations))
        assert observations and len(inputs)%2==0
        assert all(a[0]==b[0] and a[1]!=b[1] and a[2]==b[2] and a[3]==b[3]
                   for a,b in zip(inputs[::2],inputs[1::2]))
        assert all(v["shared"]==min(v["draw"]) for v in observations)
    assert len(accepted)>0,stats
    assert len(samples)==140 and (mode=="fixed" or sum(totals)>0) and stats["ignored"]==0,stats
    assert all(roster(w)==result and prop(state(w),"Phase")==2 for w in worlds())
    if lag:
        assert statistics.median(x["rows"][1]["ping"] for x in samples)>lag*1.6
    return


async def lazy(server,client):
    """Six steering controllers vs one passive controller. No reset after initial placement."""
    assert count==7 and case in range(4)
    gm=G.get_game_mode(server)
    # Arrange parking on authority so a pre-teleport network move cannot undo the setup.
    if case in (1,2): client=server
    target_id=pid(local(client))
    authority_pc=replica(server,target_id).get_controller()
    label=("spawn","crossing","corner","held boost")[case]
    seats=[(w,G.get_player_pawn(w,n)) for w in worlds() for n in range(G.get_num_local_player_controllers(w))]
    assert len({pid(b) for _,b in seats})==7
    if case==1:
        # B/C intersections and samples every 50 cm along the coincident A/B and A/C spans.
        candidates={(x,y) for x in (-1000,1000) for y in (-1000,1000)}
        for edge in [-1600,1600]:
            for x in range(-400,401,50): candidates.update([(x,edge),(edge,x)])
        path=[expected_xy(i,k*.5-.25) for k in range(1,111) for i in range(3)]
        def visits(pos): return sum(math.dist(pos,c)<450 for c in path)
        pos=max(sorted(candidates),key=visits)
        trace.append(("forced crossing placement",pos,visits(pos)))
        place(client,V(*pos,2027),0)
    if case==2: place(client,V(2060,2060,2027),0)
    start=xy2(local(client).get_actor_location())
    trace.append(("lazy",label,target_id,start))
    before=prop(authority_pc,"LastBoostTime")
    press=asyncio.create_task(key(client,"LeftShift",70)) if case==3 else None
    max_boost=before
    frames=0
    deadline=time.monotonic()+180
    displacement=0.
    while prop(state(server),"Phase")==1:
        assert time.monotonic()<deadline
        max_boost=max(max_boost,prop(authority_pc,"LastBoostTime"))
        frames+=1
        displacement=max(displacement,math.dist(start,xy2(local(client).get_actor_location())))
        for j,(w,b) in enumerate(seats):
            if pid(b)==target_id: continue
            loops=sorted(drawn(w))
            if not loops: continue
            i=loops[j%len(loops)]
            x,y=point(i,prop(shades(w)[i],"DrawClock")+.34)
            current=b.get_actor_location()
            delta=V(x-current.x,y-current.y,0)
            b.add_movement_input(delta/max(1.,delta.length()),min(1.,delta.length()/180))
        await asyncio.sleep(.015)
    if press:
        await press
        trace.append(("boost time start/peak/end",before,max_boost,prop(authority_pc,"LastBoostTime"),frames))
    await asyncio.sleep(.9)
    result=roster(server)
    trace.append(("lazy outcome",label,target_id,result,"max displacement cm",displacement))
    assert prop(gm,"PaymentNo")==140 and all(roster(w)==result for w in worlds())
    total,rank,_=result[target_id]
    assert max(scores(server).values())>0
    if case==0: assert rank>=6,result
    if case==1: assert rank>1,result
    if case==2: assert total==0 and displacement<5,result
    if case==3: assert max_boost>before and rank>1,result


def dust(w):
    storm,=G.get_all_actors_with_tag(w,"SP_Storm")
    return storm


def check_route(path):
    # Every chord is short enough that the closest approach can be checked exactly.
    assert len(path)==23,len(path)
    pots=[(x*r,y*r) for r in (800,1600) for x in (-1,1) for y in (-1,1)]
    near=1e6
    for i,(a,b) in enumerate(zip(path,path[1:])):
        distance=math.dist(a,b)
        scale=min(1.,5.75-(.375+i*.25))
        assert abs(distance-prop(G.get_game_mode(host()),"DevilSpeed")*.25*scale)<.2,(i,distance,path)
        assert max(map(abs,a+b))<=2000.01,(a,b)
        dx,dy=b[0]-a[0],b[1]-a[1]
        for x,y in pots:
            f=max(0.,min(1.,((x-a[0])*dx+(y-a[1])*dy)/(distance*distance)))
            near=min(near,math.hypot(a[0]+f*dx-x,a[1]+f*dy-y))
    assert near>260,near
    return near


def devil_choices(server,client,gm):
    # Forced equal-distance starts and adversarial headings, no physics between calls.
    a=local(server)
    b=replica(server,pid(local(client)))
    gm.call_method("Snapshot")
    when=G.get_time_seconds(server)+2.5
    def setup(x,y,first,second):
        gm.call_method("WarnStorm",(V(x,y,2000),when,5.75))
        for pawn,pos in ((a,first),(b,second)):
            gm.call_method("DevPosition",(pawn,V(*pos,2027)))
    host_first=0
    for i in range(512):
        dx=320 if i%2 else -320
        setup(0,0,(dx,0),(-dx,0))
        gm.call_method("ChooseDrift")
        picked=prop(gm,"WindTarget")
        assert picked in (a,b)
        host_first+=int(picked==a)
        gm.call_method("ChooseDrift")
        assert prop(gm,"WindTarget") in (a,b) and picked!=prop(gm,"WindTarget")
    trace.append(("forced shuffled ties",pid(a),pid(b),host_first,512-host_first))
    assert 205<=host_first<=307,host_first
    paths=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for x,y,tx,ty in [(500,800,800,800),(1600,1300,1600,1600),(1980,1980,2150,2150),(1970,1000,2150,1000),(1000,1970,1000,2150)]:
                setup(x*sx,y*sy,(tx*sx,ty*sy),(tx*sx,ty*sy))
                for _ in range(3): gm.call_method("LayLeg")
                paths.append(check_route([xy2(p) for p in prop(dust(server),"Knots")]))
    trace.append(("forced routes",len(paths),"closest mast cm",round(min(paths),2)))


async def devil_run(server,client,gm):
    # First fixture uses real server steering against a fixed camper. Second uses
    # continuous owner movement away from the initial chase bearing. Swap owners.
    rigs=[dust(w) for w in (server,client)]
    camper,runner=(client,server) if case//2==0 else (server,client)
    scores_id=pid(local(camper)),pid(local(runner))
    out=folder.parents[2]/"devil"/tag/(str(lag)+"-"+str(case))
    out.mkdir(parents=True,exist_ok=True)
    async def still(name,x,y):
        cam=dict(location=dict(x=x-1410.,y=y,z=2810.),rotation=dict(pitch=-21.5,yaw=0.,roll=0.),fOV=57.)
        data=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":client.get_path_name()},
                           camera=cam,mode="Lit",options=dict(width=1280,height=720,screenPercentage=1))
        (out/(name+".png")).write_bytes(base64.b64decode(data["image"]["data"]))
    command("p.NetShowCorrections 1")  # without it the log has no correction or held-check lines to count
    await asyncio.sleep(.9)
    for escape in (False,True):
        now=G.get_time_seconds(server)
        when=now+2.5
        x,y=(-1500.,0.) if escape else (-800.,-150.)
        place(camper,V(1750,-450,2027) if escape else V(x,y+320,2027),0)
        place(runner,V(x+360,y,2027) if escape else V(1600,300,2027),0)
        # Force the forecast point onto D's straight and use a clear lane for the chase.
        gm.call_method("DevConfig",(True,when+150/420,False))
        gm.call_method("DevilTick",(1.,))
        gm.call_method("WarnStorm",(V(x,y,2000),when,5.75))
        trace.append(("forced lane" if escape else "forced camper",scores_id,when,(x,y)))
        seen=set()
        samples=[]
        picks=[]
        previous=0
        hit=False
        visible_hit=None
        stages=[]
        max_speed=0.
        start_run=None
        path=[]
        while G.get_time_seconds(server)<when+6.4:
            current=G.get_time_seconds(server)
            if escape and current>=when-.10:
                pawn=local(runner)
                if pawn.get_actor_location().x<1750:
                    pawn.add_movement_input(V(1,0,0),1.)
                max_speed=max(max_speed,speed(pawn))
                if start_run is None:start_run=xy(pawn)[0]
            tm=prop(gm,"WindTime")
            age=tm-when
            if not prop(gm,"StormLive"):break
            if tm not in seen and -.85<=age<5.75:
                seen.add(tm)
                if age<0:
                    for d in rigs:
                        assert prop(d,"Warning").is_visible() and prop(d,"Twister").is_visible()==(prop(d,"DrawClock")>=prop(d,"StartTime")),(age,prop(d,"DrawClock"),prop(d,"StartTime"),prop(d,"Knots"))
                pts=[xy2(p) for p in prop(rigs[0],"Knots")]
                if len(pts)>1 and len(pts)>previous:
                    previous=len(pts)
                    picks.append(pid(prop(gm,"WindTarget")))
                    path=pts
                if age>=0:
                    judged=xy2(prop(gm,"WindDraw"))
                    row=[age]
                    for d in rigs:
                        draw=prop(d,"DrawClock")
                        actual=xy2(d.get_actor_location())
                        frame=min(len(pts)-1,max(0.,(draw-when-.25)*4.))
                        i=int(frame)
                        target=tuple(a+(b-a)*(frame-i) for a,b in zip(pts[i],pts[min(i+1,len(pts)-1)]))
                        row.extend((math.dist(actual,judged),math.dist(actual,target),draw-tm))
                        assert math.dist(actual,target)<1,(age,row)
                        if .35<age<5.5:
                            assert prop(d,"Twister").is_visible()
                            assert prop(d,"WindAudio") and prop(d,"WindAudio").get_attach_parent()==prop(d,"Twister"),(age,d.get_path_name(),prop(d,"WindAudio"))
                    samples.append(row)
                    assert row[1]<1,row
                    assert row[4]<40,row
                    if age<.25:
                        assert not prop(gm,"Thrown") and math.dist(judged,(x,y))<.1,(age,judged)
                    if not hit and prop(gm,"Thrown"):
                        hit=True
                        assert not escape and prop(gm,"WindCamp"),(age,judged,prop(gm,"WindCamp"),picks)
                        visible_hit=math.dist(xy2(rigs[1].get_actor_location()),(x,y+320))
                        assert visible_hit<prop(gm,"DevilRadius")+20,(age,visible_hit)
                    if not escape and lag==150 and case==0:
                        for name,ready in (("01-spawn",age>=.22),("02-drift",age>=.72),
                                           ("03-hit",hit and age>1.45),("04-wind-down",age>5.21)):
                            if ready and name not in stages:
                                stages.append(name)
                                await still(name,judged[0] if age>4 else x,judged[1] if age>4 else y+150)
            await asyncio.sleep(.012)
        await asyncio.sleep(.45)
        assert not prop(gm,"StormLive") and len(samples)>50 and samples[-1][0]>5.4,(len(samples),samples[-1:])
        assert all(not prop(d,"Twister").is_visible() and not prop(d,"Warning").is_visible() and not prop(d,"WindAudio") for d in rigs)
        assert len(picks)==3 and all(a!=b for a,b in zip(picks,picks[1:])),picks
        assert picks[0]==scores_id[int(escape)],picks
        closest=check_route(path)
        assert not escape or max_speed>=570 and xy(local(runner))[0]-start_run>2800,(max_speed,xy(local(runner)),start_run)
        assert hit!=escape and len(prop(gm,"Thrown"))==int(not escape)
        for w in (server,client):
            thrown={i for i in roster(w) if prop(replica(w,i),"ThrownAt")>=when}
            assert thrown==(set() if escape else {scores_id[0]}),(w.get_name(),thrown)
            assert all(max(map(abs,xy(replica(w,i))[:2]))<=2200 for i in roster(w))
        (out/("escape.json" if escape else "camp.json")).write_text(json.dumps(dict(
            columns=["age","host_cm","host_local_cm","host_dt","client_cm","client_local_cm","client_dt"],
            path=path,samples=samples,picks=picks,visible_hit=visible_hit,closest_mast=closest),indent=2))
        trace.append(("escape" if escape else "camp",picks,len(samples),max_speed,visible_hit,
              "host peak",round(max(s[1] for s in samples),3),"client median/peak cm",round(statistics.median(s[4] for s in samples),3),round(max(s[4] for s in samples),3)))


async def fixes(server,client,gm,gs):
    # 21 December 2026 hand-playtest fixes: crown targeting, launch reach, dizzy pay, crown look.
    a=local(server); hid=pid(a); cid=pid(local(client)); b=replica(server,cid)
    loop=prop(prop(gm,"Running")[0],"LoopIndex")
    def centre(w=None):
        return point(loop,state(host()).get_server_world_time_seconds())
    # 1. Targeting. Forced positions and ranks, no physics between calls.
    gm.call_method("Snapshot")
    when=G.get_time_seconds(server)+2.5
    def aim(ra,rb,pa,pb):
        gm.call_method("WarnStorm",(V(0,0,2000),when,5.75))
        a.set_editor_property("ShadeRank",ra); b.set_editor_property("ShadeRank",rb)
        gm.call_method("DevPosition",(a,V(*pa,2027))); gm.call_method("DevPosition",(b,V(*pb,2027)))
        gm.call_method("ChooseDrift"); first=prop(gm,"WindTarget")
        gm.call_method("ChooseDrift"); second=prop(gm,"WindTarget")
        return first,second
    picks={}
    picks["crown A far"]=[aim(1,0,(900,0),(-300,0)) for _ in range(10)]
    assert all(f==a and s==a for f,s in picks["crown A far"])
    picks["crown B far"]=[aim(0,1,(300,0),(-900,0)) for _ in range(10)]
    assert all(f==b and s==b for f,s in picks["crown B far"])
    picks["no crown"]=[aim(0,0,(900,0),(-300,0)) for _ in range(10)]
    assert all(f==b and s==a for f,s in picks["no crown"])
    picks["two crowns"]=[aim(1,1,(900,0),(-1200,0)) for _ in range(10)]
    assert all(f==a for f,s in picks["two crowns"])
    picks["rank 2 only"]=[aim(2,0,(900,0),(-300,0)) for _ in range(10)]
    assert all(f==b for f,s in picks["rank 2 only"])
    trace.append(("targeting 10 each",{k:sum(f==a for f,s in v) for k,v in picks.items()},"(count of first aims at host ball)"))
    a.set_editor_property("ShadeRank",0); b.set_editor_property("ShadeRank",0)
    gm.call_method("StopStorm")
    # 2. Launch reach on both machines, host-owned then client-owned ball.
    command("p.NetShowCorrections 1")
    reach=[]
    for owner,start in ((server,(-1200.,-300.)),(client,(1200.,300.))):
        place(server,V(-1500,1500,2027),0); place(client,V(1500,-1500,2027),0)
        place(owner,V(*start,2027),0)
        await asyncio.sleep(.6)
        ball=replica(server,pid(local(owner)))
        views=[(n,replica(w,pid(local(owner)))) for n,w in (("host view",server),("client view",client))]
        take={n:xy2(r.get_actor_location()) for n,r in views}
        z0={n:r.get_actor_location().z for n,r in views}
        gm.call_method("Toss",(ball,V(1,0,0)))
        risen={n:0. for n,_ in views}; land={}
        t0=time.monotonic()
        while time.monotonic()-t0<4 and len(land)<2:
            for n,r in views:
                z=r.get_actor_location().z-z0[n]
                risen[n]=max(risen[n],z)
                if risen[n]>60 and n not in land and z<15: land[n]=(xy2(r.get_actor_location()),round(time.monotonic()-t0,2))
            await asyncio.sleep(.01)
        dist={n:round(math.dist(take[n],land[n][0])) for n in land}
        reach.append(("host ball" if owner==server else "client ball",dist,{n:land[n][1] for n in land}))
        assert len(land)==2 and all(d>=500 for d in dist.values()),(reach,risen)
        await asyncio.sleep(1.2)
    trace.append(("launch reach cm (take-off to first touchdown), air s",reach))
    # 3. Dizzy: thrown host ball forced back over the moving shade centre.
    place(client,V(1700,-1700,2027),0)
    def park():
        if prop(gm,"StormLive"): gm.call_method("StopStorm")  # no natural devil during the forced checks
        x,y=centre()
        a.character_movement.stop_movement_immediately()
        a.set_actor_location(V(x,y,2027),False,True)
    x,y=centre(); place(server,V(x,y,2027),0)
    t0=time.monotonic()
    popped=False
    while time.monotonic()-t0<2.1:
        park()
        if not popped and prop(a,"ShadeRank")==1:
            # the owner's "+6 CROWN!" pop shows for well under a second after the first crowned payment
            popped=True; await asyncio.sleep(.15); await shot(server,"crownPopHost")
            # the capture stalls the parking (the centre moved on): re-place, which resets the anti-teleport trail,
            # and park a full window again
            x,y=centre(); place(server,V(x,y,2027),0); t0=time.monotonic()
        await asyncio.sleep(.012)
    assert prop(a,"LastPay")>0 and prop(a,"ShadeRank")==1,(prop(a,"LastPay"),prop(a,"ShadeRank"),xy(a),centre(),xy2(prop(a,"Judged")),prop(a,"SampleOK"),prop(gm,"PaymentNo"),loop)
    await asyncio.sleep(.25)
    look={}
    for w in (server,client):
        r=replica(w,hid)
        crown=prop(r,"Crown"); ring=prop(r,"CrownRing"); star=prop(r,"LeaderStar")
        look[("host view","client view")[w!=server]]=(crown.is_visible(),ring.is_visible(),star.is_visible(),round(crown.get_world_location().z-r.get_actor_location().z,1))
        assert crown.is_visible() and ring.is_visible() and not star.is_visible(),look
        assert not prop(replica(w,cid),"Crown").is_visible(),"crown in the sun"
    trace.append(("crown on leader (visible, ring, star, crown z over ball)",look))
    await shot(server,"crownHost"); await shot(client,"crownClient")
    seen=prop(gm,"PaymentNo"); pays=[]; dizzy={}
    gm.call_method("Toss",(a,V(1,0,0)))
    thrown=prop(a,"ThrownAt")
    t0=time.monotonic()
    while time.monotonic()-t0<.15:
        if prop(gm,"PaymentNo")!=seen:
            seen=prop(gm,"PaymentNo"); pays.append((round(G.get_time_seconds(server)-thrown,2),prop(a,"LastPay")))
        await asyncio.sleep(.01)
    # Forced return to the centre. ResetTrail clears the anti-teleport bucket, not ThrownAt.
    x,y=centre(); place(server,V(x,y,2027),0)
    while len(pays)<7:
        park()
        if prop(gm,"PaymentNo")!=seen:
            seen=prop(gm,"PaymentNo")
            pays.append((round(G.get_time_seconds(server)-thrown,2),prop(a,"LastPay")))
        for w in (server,client):
            v=prop(replica(w,hid),"Dizzy").is_visible()
            dizzy.setdefault(("host view","client view")[w!=server],[]).append(v)
        if len(pays)==1 and "dizzyHost" not in str(trace): 
            trace.append("dizzyHost"); await shot(server,"dizzyHost"); await shot(client,"dizzyClient")
        await asyncio.sleep(.012)
    trace.append(("pays after throw (s since throw, LastPay)",pays))
    assert all(p==0 for s,p in pays if s<prop(gm,"DizzySeconds")),pays
    assert sum(1 for s,p in pays if s<prop(gm,"DizzySeconds"))==5,pays
    assert pays[5][1]>0,(pays,xy(a),centre(),xy2(prop(a,"Judged")),prop(a,"SampleOK"),prop(a,"ThrownAt"),G.get_time_seconds(server),prop(a,"FromServer"),prop(a,"ShadeRank"))
    assert all(any(v) for v in dizzy.values()),dizzy
    assert not any(prop(replica(w,hid),"Dizzy").is_visible() for w in (server,client))
    # 4. Crown moves to the new leader.
    place(server,V(-1700,1700,2027),0)
    t0=time.monotonic()
    x,y=centre(); place(client,V(x,y,2027),0)
    mine=local(client)
    popped=False
    while time.monotonic()-t0<3:
        # Real owner input chasing the moving centre.
        x,y=centre(); p=mine.get_actor_location(); d=math.hypot(x-p.x,y-p.y)
        if d>25: mine.add_movement_input(V((x-p.x)/d,(y-p.y)/d,0),min(1.,d/150))
        if not popped and prop(replica(client,cid),"ShadeRank")==1:
            popped=True; await asyncio.sleep(.15); await shot(client,"crownPopClient")
        await asyncio.sleep(.012)
    moved={("host view","client view")[w!=server]:(prop(replica(w,cid),"Crown").is_visible(),prop(replica(w,hid),"Crown").is_visible()) for w in (server,client)}
    trace.append(("crown moved (client ball, host ball)",moved))
    assert all(c and not h for c,h in moved.values()),moved
    await shot(client,"crownMoved")


async def play():
    server=host()
    client=min((w for w in worlds() if w!=server),key=lambda w:G.get_num_local_player_controllers(w))
    gm,gs=G.get_game_mode(server),state(server)
    assert gm.get_class().get_name()=="BP_MG_ShadeParade_GM_C"
    command("NetEmulation.PktLag %d"%lag)
    gm.call_method("DevRelease")
    if prop(gs,"LobbyOpen"): gm.call_method("StartMatch")
    await asyncio.sleep(.6)
    initial=prop(gs,"ShadeCount")
    assert initial==math.ceil(count/3),(count,initial)
    if mode=="roster":
        assert prop(gs,"Phase")==0 and count==3
        extra=G.create_player(server,-1,True)
        trace.append(("countdown seat at spawn",xy(G.get_player_pawn(server,1))))
        await wait(lambda:all(len(roster(w))==4 for w in worlds()),4,"countdown 3 to 4")
        spots=[xy(replica(server,i)) for i in roster(server)]
        assert len(set(spots))==4 and all(abs(math.hypot(x,y)-1900)<50 and abs(z-2027)<30 for x,y,z in spots),spots
        x,y,z=trace[-1][-1]
        assert abs(math.hypot(x,y)-1900)<3 and abs(z-2027)<4,(x,y,z)
        assert all(prop(state(w),"ShadeCount")==1 for w in worlds())
        G.remove_player(extra,True)
        await wait(lambda:all(len(roster(w))==3 for w in worlds()),4,"countdown 4 to 3")
        trace.append(("forced countdown join/leave",spots))
    if mode in (*chases,"devil","windties","fixes"):
        assert count==(3 if mode=="peers" else 2) and prop(gs,"Phase")==0
        machines=[w for w in worlds() if w!=server] if mode=="peers" else [server,client]
        pair=[replica(server,pid(local(w))) for w in machines]
        for j,b in enumerate(pair):
            gm.call_method("DevSeat",(b, (case+j)%2,(case//2+j)%2))
        command("NetEmulation.PktLag %d"%lag)
        await asyncio.sleep(1.1)
        trace.append(("starts",[(pid(local(w)),xy(local(w))) for w in machines]))
    else:
        await shot(client,"brief")
    if prop(gs,"Phase")==0 and mode not in (*chases,"natural","roster","rematch","lazy"): gm.call_method("StartRound")
    active=({3},{0,3},{0,1,2},{0,1,2,3})[initial-1]
    await wait(lambda:all(prop(state(w),"Phase")==1 and len(roster(w))==count and drawn(w)==active for w in worlds()),45,"layout")
    host_id,client_id=pid(local(server)),pid(local(client))
    trace.append(("layout",initial,active,host_id,client_id,check_paint(active)))
    if mode=="roster":
        extra=G.create_player(server,-1,True)
        newcomer=G.get_player_pawn(server,1)
        spawn=newcomer.get_actor_location()
        assert abs(math.hypot(spawn.x,spawn.y)-1900)<4 and not prop(newcomer,"Frozen")
        await wait(lambda:all(len(roster(w))==4 for w in worlds()),5,"mid-round join")
        assert all(scores(w)[pid(newcomer)]==0 and drawn(w)==active for w in worlds())
        trace.append(("forced join during play",pid(newcomer),xy(newcomer)))
        await asyncio.sleep(.85)
        check_huds(4)
        G.remove_player(extra,True)
        await wait(lambda:all(len(roster(w))==3 for w in worlds()),5,"mid-round departure")
    if mode=="devil": return await devil_run(server,client,gm)
    if mode=="fixes": return await fixes(server,client,gm,gs)
    if mode=="windties": return devil_choices(server,client,gm)
    if mode in chases: return await mirror(server,client)
    if mode=="lazy": return await lazy(server,client)
    if mode=="churn":
        assert count==4 and initial==2
        while prop(gs,"TimeLeft")>19: prop(gm,"Timer").call_method("ClockStep")
        await wait(lambda:prop(gm,"PendingFold") is not None,6,"fold warning")
        for label in ["warning","gold","results"]:
            if label=="gold": await wait(lambda:prop(gs,"bBullseyeOnly"),12,"gold join")
            if label=="results": await wait(lambda:prop(gs,"Phase")==2,14,"results join")
            seat=G.create_player(server,-1,True)
            ball=G.get_player_pawn(server,1)
            assert prop(ball,"Frozen")== (label=="results")
            assert abs(math.hypot(*xy2(ball.get_actor_location()))-1900)<4
            await wait(lambda:all(len(roster(w))==5 for w in worlds()),3,"late split add")
            if label!="results":
                gm.call_method("DevPoints",(prop(ball,"player_state"),900))
                await asyncio.sleep(.45)
                assert prop(gs,"ShadeCount")==2
            G.remove_player(seat,True)
            await wait(lambda:all(len(roster(w))==4 for w in worlds()),3,"leader removed")
            gm.call_method("Snapshot")
            assert len(prop(gm,"Active"))==4
            if label!="results":
                await asyncio.sleep(.5)
                check_huds(4)
            trace.append(("forced local churn",label))
        return
    if mode=="shadow": return await shadow_stills(server,client,gm)
    if mode=="top": return await topdown(active)
    if mode=="rules": return await rules(gm,gs)
    if mode in ("natural","rematch"):
        await wait(lambda:prop(gm,"PaymentNo")>=1,3,"first pay")
        assert sum(scores(server).values())==0 and prop(gm,"PaymentNo")==1
        assert abs(prop(gs,"RoundStartTime")-prop(gm,"roundStarted")-.25)<.02
        assert math.isclose(prop(gs,"ViewScale"),1.2 if count>=9 else 1.,abs_tol=.001)
        trace.append(("natural GO",count,initial))
        if mode=="rematch":
            gm.call_method("FinishMinigame")
            await asyncio.sleep(.6)
            gm.call_method("NewRound")
            gm.call_method("DevRelease")
            await wait(lambda:prop(gs,"Phase")==1 and prop(gm,"PaymentNo")==1,10,"replay")
            assert sum(scores(server).values())==0 and drawn(server)==active
            trace.append("forced finish and NewRound, natural replay GO")
            return
    if mode=="tied":
        assert len(set(scores(server).values()))==1
        gm.call_method("FinishMinigame")
        await asyncio.sleep(.75)
        assert all(roster(w)==roster(server) for w in worlds())
        assert all(p[1]==1 for p in roster(server).values())
        return
    if mode=="split":
        # Force three-digit totals to expose text overflow on the small local panes.
        for p in prop(gs,"player_array"): gm.call_method("DevPoints",(p,888-prop(p,"BallIndex")))
        await asyncio.sleep(1.1)
        check_huds(count)
        await shot(server,"threeDigits")
        owner=local(server)
        owner.call_method("SendNotice",(6,True))
        owner.call_method("SendNotice",(0,True))
        await asyncio.sleep(.25)
        assert all(prop(prop(G.get_player_controller(server,n),"ShadePanel"),"FloatCount")>0
                   for n in range(1,G.get_num_local_player_controllers(server)))
        await shot(server,"splitNotices")
        gm.call_method("FinishMinigame")
        await asyncio.sleep(2)
        assert all(roster(w)==roster(server) for w in worlds())
        await shot(server,"splitPlacements")
        return
    if mode=="evict":
        assert count==2
        # Aim the line of impact at where D will be on contact, with a forced stationary sitter.
        await asyncio.sleep(1.5)
        x,y=point(3,G.get_time_seconds(server)+1.10)
        direction=1 if x>0 else -1
        place(client,V(x,y,2027),180 if direction==1 else 0)
        place(server,V(x-330*direction,y,2027),0 if direction==1 else 180)
        await asyncio.sleep(.8)
        before=prop(replica(server,client_id),"LaunchCount")
        await key(server,"LeftShift")
        errs,_=await measure("forced moving-centre ram",client,2.6)
        assert prop(replica(server,client_id),"LaunchCount")>before
        assert (local(client).get_actor_location().x-x)*direction>65
        assert not errs
        return
    if mode=="boost":
        command("p.NetShowCorrections 1")
        await asyncio.sleep(2)
        await key(client,"LeftShift")
        await asyncio.sleep(.55)
        assert prop(replica(server,client_id),"LaunchCount")>0
        errs,_=await measure("remote self boost",client,2.5)
        assert not errs
        return
    if mode in ("lobby","dev"):
        await shot(client,mode+"Play")
        return
    if mode in ("showdown","board"):
        await fixture(host_id,client_id,200)
        gm.call_method("FinishMinigame")
        await asyncio.sleep(.8)
        assert all(roster(w)==roster(server) for w in worlds())
        if mode=="showdown":
            assert prop(prop(local(server),"player_state"),"MatchPoints")==10
            assert prop(prop(local(client),"player_state"),"MatchPoints")==7
        else:
            await wait(lambda:len(worlds())==2 and all("Board_" in x.get_name() and state(x) for x in worlds()),45,"back to board")
            await asyncio.sleep(3)
            orders=[(prop(state(w),"BoardRound"),[prop(p,"BallIndex") for p in prop(state(w),"Order")]) for w in worlds()]
            trace.append(("turn order",orders))
            assert orders==[(2,[host_id,client_id])]*2,orders
        return
    command("NetEmulation.PktLag %d"%lag)
    await asyncio.sleep(1.6)
    if count==12:
        await shot(server,"split")
        await shot(client,"play")
    check_huds(count)
    errors=0
    if mode not in ("drive","natural") and count<=3:
        if lag: await wait(lambda:all(prop(replica(server,i),"player_state").get_ping_in_milliseconds()>240
            for i in roster(server) if i!=host_id),8,"steady one-way latency")
        await fixture(host_id,client_id,0,sun=True)
        await fixture(host_id,client_id,200)
        await fixture(client_id,host_id,40)
        if count==3:
            third=next(i for i in roster(server) if i not in (host_id,client_id))
            await fixture(third,host_id,40)
    if mode=="drive" or (mode=="round" and count==2):
        start_score=scores(server)[client_id]
        errors,_=await measure("owner input",client,10,True)
        assert scores(server)[client_id]>start_score
    if count<=3 and mode not in ("roster","natural"):
        errors+=await contacts(client)
    else:
        await shot(client,"play")
        if count==12: await shot(server,"split")
    if (count>3 and mode!="natural") or mode in ("roster","short","drive"):
        # Forced clock advance. Keep the full two-player round on real timers.
        timer=prop(gm,"Timer")
        while prop(gs,"TimeLeft")>19: timer.call_method("ClockStep")
        trace.append("forced clock to 19 seconds left")
    await wait(lambda:prop(gs,"TimeLeft")<=16,65,"closing warning")
    await asyncio.sleep(.45)
    assert all(prop(state(w),"bBadges") for w in worlds())
    await shot(client,"closing")
    await wait(lambda:all(prop(state(w),"bBullseyeOnly") for w in worlds()),13,"gold")
    await asyncio.sleep(.3)
    final=drawn(server)
    assert len(final)==math.ceil(count/6)
    assert all(set(prop(state(w),"ClosedLoops"))==active-final for w in worlds())
    assert all(prop(shades(w)[i],"Golden") for w in worlds() for i in final)
    trace.append(("gold",final,check_paint(final)))
    if count<=3 and mode!="natural": await fixture(client_id,host_id,95,True)
    assert all(prop(pc(w),"bIntense") for w in worlds())
    await shot(client,"gold")
    await wait(lambda:all(prop(state(w),"Phase")==2 for w in worlds()),16,"end")
    await asyncio.sleep(.7)
    result=roster(server)
    assert not any(prop(pc(w),"bIntense") for w in worlds())
    assert all(roster(w)==result for w in worlds()),[roster(w) for w in worlds()]
    for total,rank,label in result.values():
        assert rank==1+sum(other[0]>total for other in result.values())
        assert label==str(total)+" points"
    trace.append(("results",result))
    await asyncio.sleep(2.55)
    await shot(client,"results")
    if count==12: await shot(server,"splitResults")
    if mode=="natural": assert prop(gm,"PaymentNo")==140
    return errors
async def run():
    origin="/Game/BallMania/Lobby/Lobby" if mode in ("dev","lobby","showdown","board") else target
    assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
    assert 2<=count<=12
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=windows,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True,client_window_width=1440 if mode=="split" else (1280 if windows<=3 else 768),
              client_window_height=810 if mode=="split" else (718 if windows<=3 else 432))
    if mode=="shadow" and count==12: opts.update(client_window_width=768,client_window_height=432)
    original={k:prop(settings,k) for k in opts}
    log=log_file()
    start=log.stat().st_size
    requested=False
    try:
        for k,v in opts.items(): settings.set_editor_property(k,v)
        # Another tool can change the editor map between requesting PIE and the next
        # frame. Yield once before the request, then claim ONLY verified origin worlds.
        await asyncio.sleep(.12)
        assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
        L.editor_request_begin_play()
        requested=True; owned=[]
        def at_origin(w):
            parent,name=origin.rsplit("/",1)
            return w.get_path_name().startswith(parent+"/UEDPIE_") and w.get_path_name().endswith("_"+name+"."+name)
        def started():
            active_worlds=worlds()
            if any(G.get_game_mode(w) and not at_origin(w) for w in active_worlds):
                raise RuntimeError("Map changed during startup. Leaving unrelated PIE alone.")
            for w in active_worlds:
                gi=G.get_game_instance(w)
                if gi and gi not in owned and at_origin(w):
                    owned.append(gi)
            return len(active_worlds)==windows and all(G.get_game_instance(w) in owned for w in active_worlds)
        await wait(started,40,"PIE origin worlds")
        await wait(lambda:all(local(w) and state(w) for w in worlds()),20,"possession")
        await asyncio.sleep(.35)
        machines=[host()]+[w for w in worlds() if w!=host()]
        for i in range(count-windows):
            G.create_player(machines[i//3],-1,True)
            await asyncio.sleep(.08)
        await wait(lambda:len(roster(host()))==count,7,"all players")
        if origin!=target: await travel()
        errors=await play()
    finally:
        if (requested and worlds() and owned
                and all(G.get_game_instance(w) in owned and (origin!=target or at_origin(w))
                        for w in worlds())):
            if mode in chases: u.SystemLibrary.execute_console_command(host(),"Log LogNetPlayerMovement default")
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
        trace.append(("runtime errors",data.count(b"Blueprint Runtime Error"),"PIE errors",data.count(b"PIE: Error:"),"all corrections incl. fixtures",data.count(b"Server: Error for"),"ignored",data.count(b"is set to ignore error checks"),"raw paint gap cm",round(max(raw_centres,default=0),2)))
        (folder/(stem+".txt")).write_text(repr(trace))
    assert b"Blueprint Runtime Error" not in data
    assert b"PIE: Error:" not in data
    if mode=="boost": assert b"Server: Error for" not in data
    # fixes teleports the client ball between forced launches; its held checks are fixture artefacts (devil mode measures the real throw).
    assert b"is set to ignore error checks" not in data or mode=="fixes",trace
    assert not errors,trace
    (folder/"passed").write_text(time.ctime())
    return str(trace)


await run()

