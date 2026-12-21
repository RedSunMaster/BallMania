"""Rock Paper Stampede. Open the saved map, stop PIE and run
python Tools/board/mcp.py py Tools/mp_test/rock_paper_stampede.py
Set MODE and PLAYERS below. The default runs two-player forced contacts.
round supports 2/6/7 (four windows max, extra local players). countdown uses
2 or 7. rejoin uses 2 or 10. trust uses 2. contest, double, expiry, rewind,
fixed, straight, shared and chase use 3. Run the last four with ROTATION 0..2 and
MIRROR False and True at each LAG 0/50/150. Only chase at 150 ms determines
acceptance. No machine may win more than three of six and the host mean must
be within 25% of the pooled client mean. Fixed injects known crossing paths.
Straight, shared and chase use movement input. Start board or showdown on Lobby,
all others on RockPaperStampede.
The join modes use real local players, with a network disconnect/reconnect as well.
Count "Server: Error for" in the editor log between RPS_CHECK_BEGIN and
RPS_CHECK_END for the conversion window, separate from thaw and the squeeze.
"""
import asyncio
import base64
import json
import os
from pathlib import Path
import re
import time
import unreal as u

PLAYERS = 2
LAG = 150
MODE = "round"
ROTATION = 0
MIRROR = False
VIEW_DELAY = .175
WINDOWS = min(4, PLAYERS)
PALETTE = ((1,.5,.1), (.25,.55,1), (.6,.3,.9))
G = u.GameplayStatics
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "rps/"
NAMES = ("Rock", "Paper", "Scissors")
V = u.Vector


def get(obj, name):
    return obj.get_editor_property(name)


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def balls(w):
    return [b for b in G.get_all_actors_of_class(w, u.Character) if "RPS_Ball" in b.get_class().get_name()]


def state(w):
    return G.get_game_state(w)


def pawn(w):
    return G.get_player_pawn(w, 0)


def local(w):
    return G.get_player_controller(w, 0)


def players(w):
    return sorted([b for b in balls(w) if get(b, "player_state")],
                  key=lambda b: get(get(b, "player_state"), "BallIndex"))


def scores(w):
    return sorted(tuple(get(ps, k) for k in ("BallIndex", "Points", "Placement", "ResultText"))
                  for ps in get(state(w), "player_array"))


def place(ball, pos):
    ball.set_actor_location(pos, False, True)


def snapshot(w):
    result = []
    for b in balls(w):
        k = get(b, "Kind")
        ps = get(b, "player_state")
        cap, icon = [get(b, n).static_mesh.get_name() for n in ("TypeCap", "TypeIcon")]
        assert cap == "SM_Stampede_Cap"+NAMES[k] and icon == "SM_Stampede_Icon"+NAMES[k], (k, cap, icon)
        colour = get(b, "TypeMat").get_vector_parameter_value("Color")
        assert max(abs(c-v) for c,v in zip((colour.r,colour.g,colour.b),PALETTE[k]))<.002, (k,colour)
        assert get(b,"Ball").get_material(0) == get(b,"TypeMat")
        assert get(b,"TypeMat").get_texture_parameter_value("Pattern").get_name()=="T_RPS_Stripe"
        result.append((get(ps, "BallIndex") if ps else -1-get(b,"SpawnSlot"), k, get(b,"SpawnSlot"), round(get(b, "ShieldUntil"), 2),
                       get(b, "CatchSerial"), round(get(b,"Protection"),2), cap, tuple(round(c, 2) for c in (colour.r, colour.g, colour.b))))
    return sorted(result), scores(w), list(get(state(w), "TypeCounts"))


async def wait_for(predicate, why, timeout=15):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        if predicate():
            return
        await asyncio.sleep(.08)
    raise AssertionError(why)


async def shot(w, name):
    r = await call_tool("SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport",
                        world={"refPath": w.get_path_name()}, maxResolution=1600)
    with open(OUT+name+".png", "wb") as f:
        f.write(base64.b64decode(r["image"]["data"]))


def console(w, cmd):
    u.SystemLibrary.execute_console_command(w, cmd)


async def movement_verbosity(w):
    # A category is process-wide in single-process PIE. Never guess its previous level.
    log=max((Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"Logs").glob("BallMania*.log"),key=lambda p:p.stat().st_mtime)
    offset=log.stat().st_size
    console(w,"Log list LogNetPlayerMovement")
    for _ in range(30):
        await asyncio.sleep(.1)
        with log.open("rb") as f:
            f.seek(offset)
            data=f.read().decode(errors="replace")
        found=re.search(r"LogNetPlayerMovement\s{2,}(\w+)",data)
        if found:
            return found[1]
    raise RuntimeError("Cannot determine LogNetPlayerMovement verbosity")


def index(b):
    return get(get(b,"player_state"),"BallIndex")


def server_clock(w):
    return state(w).get_server_world_time_seconds()


def ruler_positions(limit, final=False):
    # During travel, compare like instants as well as screen positions. Allow
    # up to 250 ms of clock skew plus a sampled tick. Endpoints must coincide.
    rows=[]
    for w in worlds():
        y=sorted(a.get_actor_location().y for a in G.get_all_actors_with_tag(w,"Ruler"))
        assert len(y)==2 and abs(sum(y))<=1 and 0<y[1]<limit, y
        t=(server_clock(w)-get(state(w),"SqueezeStart"))/10
        expected=limit*(1-.6*max(0,min(t,1)))
        assert abs(y[1]-expected)<18,(y,t,expected)
        if final:
            assert abs(y[1]-limit*.4)<1, y
        rows.append(round(y[1],2))
    assert max(rows)-min(rows)<(1 if final else limit*.06*.25+10),rows
    return rows


def check_layout(host, people, bodies):
    large=people>=7
    expected=get(G.get_game_mode(host),"MinPerType")+int(bodies>6)
    assert get(G.get_game_mode(host),"Minimum")==expected
    for w in worlds():
        gs=state(w)
        assert len(scores(w))==people and len(balls(w))==bodies<=12
        assert get(gs,"WideDesk")==large and get(gs,"PlayersAtStart")==people
        assert len(set(get(b,"SpawnSlot") for b in balls(w)))==bodies
        assert len(set(index(b) for b in players(w)))==people
        assert sum(get(gs,"TypeCounts"))==bodies
        for tag,active in [("Extension",large),("NoExtension",not large)]:
            walls=G.get_all_actors_with_tag(w,tag+"Wall")
            assert len(walls)==4 and all(a.get_actor_enable_collision()==active for a in walls)
            dressing=G.get_all_actors_with_tag(w,tag)
            assert dressing and all(a.get_actor_enable_collision()==active for a in dressing)
        for b in balls(w):
            slot=get(b,"SpawnSlot")
            assert get(b,"Kind")==slot%3 and get(b,"Frozen")
            marker,=G.get_all_actors_with_tag(w,("Wide" if large else "Small")+str(slot))
            assert (b.get_actor_location()-marker.get_actor_location()+V(0,0,65)).length()<5,(w.get_name(),slot,b.get_actor_location(),marker.get_actor_location(),get(b,"bBot"))
            if w==host:
                assert (get(b,"Prev")-b.get_actor_location()).length()<5
                if not get(b,"bBot"):
                    assert get(b,"LogIndex")==index(b)


def check_views(expected):
    for w in worlds():
        widgets = [a for a in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False)
                   if a.is_in_viewport() and a.get_name().startswith(
                       ("WBP_ScoreHUD_", "WBP_MinigameHUD_", "WBP_RPS_HUD_"))]
        for i in range(G.get_num_local_player_controllers(w)):
            owner = G.get_player_controller(w, i)
            owned = [a for a in widgets if a.get_owning_player() == owner]
            assert len(owned) == 3, (i, [a.get_name() for a in owned])
            card, = [a for a in owned if a.get_name().startswith("WBP_ScoreHUD_")]
            lines = get(card, "Lines")
            assert len(lines.splitlines()) == expected and lines.count("(you)") == 1, lines
            assert get(card, "BoardCard").get_render_opacity() == 1
            assert get(get(owner, "HUD"), "InfoPanel").get_render_opacity() == 0


async def countdown(host, gm):
    assert PLAYERS in (2,7)
    if PLAYERS==2:
        G.create_player(host,-1,True)
        target=3
    else:
        extra=next(G.get_player_controller(w,1) for w in worlds() if G.get_player_controller(w,1)
                   and G.get_num_local_player_controllers(w)>1)
        G.remove_player(extra,True)
        target=6
    await wait_for(lambda:all(len(players(w))==target and len(balls(w))==6 for w in worlds()),"roster refresh")
    await asyncio.sleep(.6)
    assert get(state(host),"Phase")==0
    check_layout(host,target,6)
    assert all(snapshot(w)==snapshot(host) for w in worlds())
    gm.call_method("StartRound")
    await asyncio.sleep(.65)
    assert all(get(state(w),"Phase")==1 and not get(state(w),"WideDesk") for w in worlds())
    check_views(target)
    await shot(host,"countdown"+str(PLAYERS))
    return str(("countdown",PLAYERS,target,list(get(state(host),"TypeCounts"))))


async def rejoin(host,client,gm):
    assert PLAYERS in (2,10)
    gm.call_method("StartRound")
    await asyncio.sleep(.4)
    n=len(balls(host))
    async def admit(before,slots):
        await wait_for(lambda:len(players(host))==len(before)+1,"new pawn",30)
        new,=[b for b in players(host) if b not in before]
        assert get(new,"LogIndex")==index(new) and get(new,"SpawnSlot") in slots
        assert not get(new,"Frozen") and get(new,"ShieldUntil")>G.get_time_seconds(host)
        assert (new.get_actor_location()-get(new,"Prev")).length()<110
        assert get(new,"CatchSerial")==0 and get(get(new,"player_state"),"Points")==0
        await wait_for(lambda:len(worlds())==WINDOWS and all(
            state(w) and "RockPaperStampede" in w.get_name() and len(balls(w))<=12 and
            len(scores(w))==len(before)+1 and len(players(w))==len(before)+1 and
            sum(get(b,"SpawnSlot")==get(new,"SpawnSlot") for b in balls(w))==1
            for w in worlds()),"join on every peer")
        await asyncio.sleep(.6)
        check_views(len(before)+1)
        return (index(new),get(new,"SpawnSlot"),len(balls(host)))
    before=players(host)
    slots={get(b,"SpawnSlot") for b in balls(host) if get(b,"bBot")}
    G.create_player(host,-1,True)
    first=await admit(before,slots)
    assert len(balls(host))==n
    # Disconnect a window with exactly one local player. Reconnect it over the PIE loopback.
    client=next(w for w in worlds() if w!=host and G.get_num_local_player_controllers(w)==1)
    others=[w.get_path_name() for w in worlds() if w!=client]
    console(client,"disconnect")
    await wait_for(lambda:len(players(host))==PLAYERS,"leave")
    await asyncio.sleep(.5)
    before=players(host)
    slots={get(b,"SpawnSlot") for b in balls(host) if get(b,"bBot")}
    idle=next(w for w in worlds() if w.get_path_name() not in others)
    console(idle,"open 127.0.0.1:17777")
    again=await admit(before,slots)
    assert get(gm,"Minimum")==get(gm,"MinPerType")+int(len(balls(host))>6)
    return str(("mid-round join, rejoin",first,again))


async def contacts(host,gm):
    # Forced segment endpoints, including the previous sample. No direct call to Catch.
    assert PLAYERS==3
    h=pawn(host)
    a,b,c=[x for x in balls(host) if get(x,"bBot")]
    rest=[x for x in players(host) if x!=h]
    # Two of each kind, with the contestants and prey all under server control.
    plan=[(h,0),(a,2),(b,3 if MODE=="contest" else 5),(c,5 if MODE=="contest" else 3)]
    for ball,slot in plan+list(zip(rest,(1,4))):
        gm.call_method("PlaceMarble",(ball,slot))
    gm.call_method("Recount")
    await asyncio.sleep(.55)
    gm.call_method("StartRound")
    now=G.get_time_seconds(host)
    end=now-.055 if MODE=="expiry" else now
    def segment(ball,x0,x1):
        place(ball,V(x1,-340,2028))
        gm.call_method("RecordPosition",(ball,V(x0,-340,2028),end-.05))
        ball.call_method("ClearTrail")
        ball.call_method("Remember",(V(x0,-340,2028),end-.05))
        ball.call_method("Remember",(V(x1,-340,2028),end))
    if MODE=="contest":
        # The second hunter enters at 20% of the sweep, the first at 80%.
        segment(h,390,440)
        segment(a,500,500)
        segment(b,573,558)
    elif MODE=="double":
        segment(h,500,500)
        segment(a,405,440)
        segment(b,605,560)
    else:
        # Protected for 80% of this sweep. The only overlap ends at 20%.
        segment(h,500,500)
        gm.call_method("ChangeType",(a,2,-.065,""))
        segment(a,560,610)
    # Two separate scripted intervals in a single frame need distinct cutoffs.
    gm.call_method("JudgeWindow")
    if MODE=="expiry":
        assert get(h,"CatchSerial")==0 and get(a,"Kind")==2
        end=now
        segment(h,500,500)
        segment(a,610,560)
        gm.call_method("JudgeWindow")
        assert get(h,"CatchSerial")==1 and get(a,"Kind")==0
    elif MODE=="contest":
        assert get(h,"CatchSerial")==0 and get(b,"CatchSerial")==1 and get(a,"Kind")==0
    else:
        assert get(h,"CatchSerial")==2 and get(get(h,"player_state"),"Points")==5
        assert get(h,"Kind")==2 and get(a,"Kind")==get(b,"Kind")==0
        assert abs(get(h,"ShieldUntil")-now-1.5)<.01
        assert abs(get(a,"ShieldUntil")-now-3)<.01
    await asyncio.sleep(.55)
    winner=b if MODE=="contest" else h
    expected=(2,5) if MODE=="double" else (1,2)
    for w in worlds():
        copy,=[x for x in balls(w) if get(x,"SpawnSlot")==get(winner,"SpawnSlot")]
        assert (get(copy,"CatchSeen"),get(copy,"DisplayAward"))==expected
    await shot(host,MODE)
    return str((MODE,expected,scores(host)))


async def rewind(host,gm):
    """Synthetic accepted paths. No direct call to Catch or score changes."""
    h=pawn(host)
    a,b,c=[x for x in balls(host) if get(x,"bBot")]
    rest=[x for x in players(host) if x!=h]
    for ball,slot in [(h,0),(a,2),(b,3),(c,5),*zip(rest,(1,4))]:
        gm.call_method("PlaceMarble",(ball,slot))
    gm.call_method("Recount")
    gm.call_method("StartRound")
    now=G.get_time_seconds(host)
    def trail(ball,ys,xs,ages):
        ball.call_method("ClearTrail")
        for x,age in zip(xs,ages):
            ball.call_method("Remember",(V(x,ys,2028),now-age))
    def probe(expected):
        gm.call_method("TryCatch",(h,a))
        assert len(get(gm,"Lottery"))==expected
        assert get(h,"CatchSerial")==0 and get(get(h,"player_state"),"Points")==0
    # Impossible historical chord straight through the active +X stack.
    # Bypass displacement validation to test the second, geometric safeguard.
    old=get(gm,"BlockedHits")
    trail(h,0,[600,1140],[.20,.15])
    trail(a,0,[1170,1170],[.20,0])
    probe(0)
    assert get(gm,"BlockedHits")==old+1
    # Older than 250 ms, even though both paths would overlap.
    trail(h,-340,[440,450],[.34,.29])
    trail(a,-340,[500,500],[.34,0])
    probe(0)
    # A previous type's sample must vanish, including a flip back to the same type.
    gm.call_method("ChangeType",(a,1,3.0,""))
    assert len(get(a,"TrailTimes"))==0
    gm.call_method("ChangeType",(a,2,3.0,""))
    def crossing():
        trail(h,-340,[410,450],[.20,.15])
        trail(a,-340,[500,500,590],[.20,.15,0])
    crossing()
    probe(0)
    # Its protection has expired now, but was still active at the historical hit.
    gm.call_method("ChangeType",(a,2,-.08,""))
    crossing()
    probe(0)
    # Same paths without a shield. The older endpoint is 150 ms old.
    # A 70 cm separation occurs halfway through, 175 ms ago. At present it is 140.
    gm.call_method("ChangeType",(a,2,-.21,""))
    crossing()
    probe(1)
    assert abs(list(get(gm,"HitTimes"))[0]-175000)<50
    gm.call_method("ResolveHits")
    assert get(h,"CatchSerial")==1 and get(a,"Kind")==0
    assert get(gm,"RewindMs")==175 and get(get(h,"player_state"),"Points")==2
    await asyncio.sleep(.6)
    assert all(scores(w)==scores(host) for w in worlds())
    return str(("blocked stack, stale, changed type, active and expired shield, valid",175))


def check_cameras():
    for w in worlds():
        wide=get(state(w),"WideDesk")
        width,depth=(2000,1400) if wide else (1300,900)
        for i in range(G.get_num_local_player_controllers(w)):
            eye=G.get_player_camera_manager(w,i).get_camera_location()
            b=G.get_player_pawn(w,i)
            assert b.capsule_component.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)==u.CollisionResponseType.ECR_IGNORE
            assert abs(eye.x)<width and abs(eye.y)<depth,(w.get_name(),i,eye)
            u.log("RPS_CAMERA "+str((w.get_name(),i,eye)))

async def trust(host,client,gm):
    # Forced owner-position and overlapping launches. Never inject external traffic.
    gm.call_method("StartRound")
    remote=next(b for b in players(host) if b!=pawn(host))
    move=remote.character_movement
    first=get(remote,"TrustUntil")
    assert get(remote,"TrustActive")
    gm.call_method("Push",(remote,V(0,0,250)))
    assert get(remote,"TrustUntil")==first
    await asyncio.sleep(.49)
    assert not get(remote,"TrustActive")
    for key in ("ignore_client_movement_error_checks_and_correction",
                "server_accept_client_authoritative_position"):
        assert not get(move,key)
    await asyncio.sleep(.32)
    gm.call_method("Push",(remote,V(0,0,250)))
    assert get(remote,"TrustActive")
    prev=get(remote,"Prev")
    rejected=get(remote,"Rejected")
    total=scores(host)
    place(remote,prev+V(800,0,0))
    gm.call_method("CatchTick")
    assert get(remote,"Rejected")==rejected+1
    assert not get(remote,"TrustActive") and (remote.get_actor_location()-prev).length()<1
    assert scores(host)==total
    return str(("bounded launch, rejected jump",index(remote),get(remote,"StepError")))


def machines(host):
    return [host]+sorted([w for w in worlds() if w!=host],key=lambda w:w.get_path_name())


def bounce_times(actors):
    # OnBump excludes head-on contacts, but the shared pair launch stamps both pawns.
    return [get(b,"LastBounceTime") for b in actors]


def list_xyz(b):
    p=b.get_actor_location()
    return [round(p.x,2),round(p.y,2),round(p.z,2)]


def trial_name():
    prefix="mirror" if MODE=="chase" else MODE
    return "%s_%d_%d_%d"%(prefix,LAG,MIRROR,ROTATION)


async def fixed(host,gm):
    """Replay exact accepted paths. Only sample delivery time varies by machine.

    The two hunters close at 400 cm/s on a moving prey. All have identical
    Y velocity. A 12 cm lead is exactly 30 ms. Rotate both hunters and sides.
    There is no movement input, target selection or direct scoring call here.
    """
    ws=machines(host)
    roster={index(b):b for b in players(host)}
    bodies=[roster[index(pawn(w))] for w in ws]
    step=-1 if MIRROR else 1
    order=[(ROTATION+step*i)%3 for i in range(3)]
    early,late,third=[bodies[i] for i in order]
    bots=[x for x in balls(host) if get(x,"bBot")]
    # The synthetic case uses server AI prey so a host/AI pair would otherwise
    # reach a decision before an older client/AI entry arrived. The live lane
    # instead needs the third driver to hold still without bot steering.
    live=MODE=="straight"
    prey=third if live else bots[0]
    for b,slot in zip([early,late,third],(0,3,2 if live else 1)):
        gm.call_method("PlaceMarble",(b,slot))
    for b,slot in zip(bots,(1 if live else 2,4,5)):
        gm.call_method("PlaceMarble",(b,slot))
    gm.call_method("Recount")
    if MODE=="straight":
        return await straight(host,gm,ws,bodies,order)
    await asyncio.sleep(.7)
    gm.call_method("StartRound")
    now=G.get_time_seconds(host)
    lag=LAG/1000.
    first=now-lag-.045
    second=first+.030
    def point(b,t):
        side=-1 if MIRROR else 1
        x=500.
        if b==early:
            x+=side*(-70+400*(t-first))
        if b==late:
            x+=side*(70-400*(t-second))
        return V(x,-340+100*(t-first),2028)
    for b in (early,late,prey):
        b.call_method("ClearTrail")
        b.call_method("Remember",(point(b,now-.235),now-.235))
    cutoffs=[]
    # At nonzero lag a host hunter has already entered by the first decision.
    # Neither remote path has reached entry. No award is allowed yet.
    for tick in (now-.05,now):
        for b in (early,late,prey):
            t=tick-(lag if b!=prey and b!=bodies[0] else 0.)
            b.call_method("Remember",(point(b,t),t))
        gm.call_method("JudgeWindow")
        cutoffs.append(round((now-get(gm,"DecidedThrough"))*1000))
        if len(cutoffs)==1:
            assert all(get(b,"CatchSerial")==0 for b in bodies),cutoffs
    winner=[i for i,b in enumerate(bodies) if get(b,"CatchSerial")==1]
    data=dict(lag=LAG,expected=order[0],late=order[1],spare=order[2],winner=winner,
              expected_age_ms=LAG+45,age_ms=get(gm,"RewindMs"),cutoffs_ms=cutoffs,
              points=[get(get(b,"player_state"),"Points") for b in bodies])
    with open(OUT+trial_name()+".json","w") as f:
        json.dump(data,f)
    assert winner==[order[0]] and get(prey,"Kind")==0,data
    assert data["age_ms"]==LAG+45 and cutoffs==[LAG+50,LAG],data
    assert data["points"][order[0]]==2 and sum(data["points"])==2,data
    await asyncio.sleep(.55)
    assert all(scores(w)==scores(host) for w in ws)
    return str(data)


async def straight(host,gm,ws,bodies,order):
    """Network control. Stage once, drive straight, never read prey to steer."""
    side=-1 if MIRROR else 1
    lanes={order[0]:(500-side*170,side),order[1]:(500+side*218,-side),order[2]:(500,0)}
    for i,b in enumerate(bodies):
        for copy in set([b,pawn(ws[i])]):
            place(copy,V(lanes[i][0],-340,2027.2))
            copy.character_movement.stop_movement_immediately()
    await asyncio.sleep(.8)
    gm.call_method("StartRound")
    for bot in [b for b in balls(host) if get(b,"bBot")]:
        gm.call_method("ChangeType",(bot,get(bot,"Kind"),4.,""))
    # Do not start until clients have thawed. Record any actual staging error.
    await asyncio.sleep(.48)
    start=G.get_time_seconds(host)
    owners=[pawn(w) for w in ws]
    bounces=[bounce_times(bodies)]
    path=[]
    crossings=[None]*3
    awarded=None
    u.log("RPS_CHECK_BEGIN "+trial_name())
    while G.get_time_seconds(host)-start<1.25:
        now=G.get_time_seconds(host)-start
        stamps=bounce_times(bodies)
        if stamps!=bounces[-1]:
            bounces.append(stamps)
        loc=[b.get_actor_location() for b in owners]
        # Interpolate the first crossing of the planned, stationary 70 cm line
        # independently of the prey's fling once the first catch has resolved.
        xs=[(500-p.x)*lanes[i][1]-70 for i,p in enumerate(loc)]
        if path:
            prev,_,dist=path[-1]
            for i in order[:2]:
                if crossings[i] is None and dist[i]>0>=xs[i]:
                    crossings[i]=prev+(now-prev)*dist[i]/(dist[i]-xs[i])
        path.append((now,[(p.x,p.y,p.z) for p in loc],xs))
        if awarded is None and any(get(b,"CatchSerial") for b in bodies):
            awarded=(now,[i for i,b in enumerate(bodies) if get(b,"CatchSerial")],get(gm,"RewindMs"))
        if now<.70:
            for i in order[:2]:
                owners[i].add_movement_input(V(lanes[i][1],0,0),1,True)
        await asyncio.sleep(0)
    u.log("RPS_CHECK_END "+trial_name())
    winner=awarded[1] if awarded else []
    data=dict(lag=LAG,order=order,crossing_seconds=crossings,winner=winner,
              award=awarded,actor_map={b.get_name():i for i,b in enumerate(bodies)},
              lanes=lanes,bounces=bounces,points=[get(get(b,"player_state"),"Points") for b in bodies])
    with open(OUT+trial_name()+".json","w") as f:
        json.dump(dict(data,path=path),f)
    # Keep every outcome, even a missed contact, for comparison with owner paths.
    return str(data)


def target_id(b):
    # For three starters, bot slots 3,4,5 have FUN log indices -2,-3,-4.
    return index(b) if get(b,"player_state") else 1-get(b,"SpawnSlot")


def observed_frame(host,owners):
    # Read each human's position on its owning machine and each AI on the
    # authority. All drivers then see the exact same past positions and roles.
    return {target_id(b):(get(b,"Kind"),get(b,"ShieldUntil"),
                          (owners[index(b)] if get(b,"player_state") else b).get_actor_location())
            for b in balls(host)}


async def chase(host,gm):
    # Three rounds per orientation form a Latin square: each peer plays each role,
    # each peer gets each ID, and each ID gets each role. Reverse the cyclic order too.
    assert PLAYERS==3 and ROTATION in (0,1,2)
    ws=machines(host)
    keys=sorted(index(b) for b in players(host))
    ids=[index(pawn(w)) for w in ws]
    roster={index(b):b for b in players(host)}
    direction=-1 if MIRROR else 1
    starts=[]
    for i,old in enumerate(ids):
        key=keys[(direction*i+ROTATION)%3]
        slot=(direction*i+2*ROTATION)%3
        gm.call_method("DevSeat",(roster[old],key,slot))
        starts.append((i,key,slot))
    gm.call_method("Recount")
    await asyncio.sleep(.8)
    for w,(_,key,slot) in zip(ws,starts):
        assert index(pawn(w))==key and get(pawn(w),"Kind")==slot
    assert all(snapshot(w)==snapshot(host) for w in ws)
    tag=trial_name()
    gm.call_method("StartRound")
    gs=state(host)
    start=time.monotonic()
    samples=[]
    observed={}
    aligned=[]
    frames=[]
    decisions=[]
    trail_samples=[]
    owners={index(pawn(w)):pawn(w) for w in ws}
    server_balls={index(b):b for b in players(host)}
    assert all(target_id(b)==get(b,"LogIndex") for b in balls(host))
    actor_map={server_balls[k].get_name():machine for machine,k,_ in starts}
    ordered=[server_balls[k] for _,k,_ in starts]+[b for b in balls(host) if get(b,"bBot")]
    bounces=[bounce_times(ordered)]
    actual=[]
    for w in ws:
        assert all(b.capsule_component.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)==u.CollisionResponseType.ECR_IGNORE for b in balls(w))
    last=-1
    seen=set()
    u.log("RPS_CHASE_BEGIN "+tag)
    while get(gs,"Phase")==1 and time.monotonic()-start<140:
        now=G.get_time_seconds(host)
        copies={index(b):b for b in players(host)}
        frame=None
        if MODE=="shared":
            frames.append((now,observed_frame(host,owners)))
            while len(frames)>1 and frames[1][0]<=now-VIEW_DELAY:
                frames.pop(0)
            if frames[0][0]<=now-VIEW_DELAY:
                frame=frames[0]
        for machine,w in enumerate(ws):
            me=pawn(w)
            key=index(me)
            origin=me.get_actor_location()
            kind=get(me,"Kind")
            view=None
            if MODE=="shared":
                targets=[]
                if frame:
                    view,snapshot_at=frame
                    kind=snapshot_at[key][0]
                    targets=[(k,pos) for k,(role,until,pos) in snapshot_at.items()
                             if role==(kind+2)%3 and until<=view]
            else:
                # Keep the original scored driver, including enumeration order,
                # own local pose, shield check and nearest 3D distance.
                targets=[(target_id(b),b.get_actor_location()) for b in balls(w)
                         if get(b,"Kind")==(kind+2)%3 and get(b,"ShieldUntil")<=server_clock(w)]
            target=None
            chosen=None
            if targets:
                target,pos=min(targets,key=lambda pair:(pair[1]-origin).length())
                chosen=(round(pos.x,2),round(pos.y,2),round(pos.z,2))
                delta=pos-origin
                delta.z=0
                if delta.length()>1:
                    me.add_movement_input(delta/delta.length(),1,True)
            decisions.append((round(now,6),machine,key,kind,target,chosen,
                              (round(origin.x,2),round(origin.y,2),round(origin.z,2)),
                              round(view,6) if view is not None else None))
            if now-last>=.05:
                b=copies[key]
                trail_samples.append((round(now,6),machine,get(b,"Latest"),get(b,"SampleOK"),
                                      get(gm,"DecidedThrough"),get(gm,"Closing")))
            if w!=host and now-last>=.05:
                b=copies[index(me)]
                trust=get(b,"TrustActive")
                move=b.character_movement
                assert get(move,"server_accept_client_authoritative_position")==trust
                if trust:
                    assert get(b,"TrustUntil")-now<=.81
                # Simultaneous observations include transport delay. This is distinct
                # from replay error logged by CharacterMovement and the GM's residual.
                gap=(b.get_actor_location()-me.get_actor_location()).length()
                samples.append((round(now,3),index(me),trust,round(gap,2),round(get(b,"StepError"),2)))
                # Align actual owner observations to the timestamp used by the referee.
                # Preserve the raw peer gap above, including transport time.
                track=observed.setdefault(index(me),[])
                track.append((now,me.get_actor_location()))
                del track[:-12]
                stamp=get(b,"Latest")
                pts=get(b,"TrailPoints")
                if len(pts) and stamp>=0:
                    for (t0,x0),(t1,x1) in zip(track,track[1:]):
                        if t0<=stamp<=t1 and t1>t0:
                            x=x0+(x1-x0)*((stamp-t0)/(t1-t0))
                            aligned.append((round(now,3),index(me),round(get(b,"MoveAge")*1000,2),
                                            round((pts[len(pts)-1]-x).length(),2),trust))
                            break
        if now-last>=.05:
            stamps=bounce_times(ordered)
            if stamps!=bounces[-1]:
                bounces.append(stamps)
            actual.append([now,[(target_id(b),get(b,"Kind"),list_xyz(b),get(b,"Latest")) for b in ordered]])
            u.log("RPS_CLOCK %.6f %.6f"%(now,get(gm,"DecidedThrough")))
            last=now
        left=get(gs,"TimeLeft")
        if left in (60,18) and left not in seen:
            seen.add(left)
            await shot(ws[1],tag+"_"+str(left))
        await asyncio.sleep(0)
    u.log("RPS_CHASE_END "+tag)
    assert get(gm,"FinalPass") and get(gm,"Closing")
    assert abs(get(gm,"CloseAt")-get(gm,"DecidedThrough"))<.002
    await asyncio.sleep(.85)
    assert all(get(state(w),"Phase")==2 and scores(w)==scores(host) for w in ws)
    assert aligned, "no clock-aligned owner samples"
    ages=sorted(r[2] for r in aligned)
    assert 0<=ages[0]<=ages[-1]<=200.01
    if LAG==150:
        assert ages[len(ages)//2]>75, "check ping estimation before interpreting fairness"
    residuals=sorted(r[3] for r in aligned)
    data=dict(median_age_ms=ages[len(ages)//2],median_aligned_cm=residuals[len(residuals)//2],
              peak_aligned_cm=residuals[-1],starts=starts,scores=scores(host),lag=LAG,mirror=MIRROR,rotation=ROTATION,
              rejected=sum(get(b,"Rejected") for b in players(host)),
              peak_peer_cm=max(r[3] for r in samples),
              peak_trusted_cm=max([r[3] for r in samples if r[2]] or [0]),
              peak_step_cm=max(r[4] for r in samples))
    with open(OUT+tag+".json","w") as f:
        json.dump(dict(data,samples=samples,aligned=aligned,decisions=decisions,
                       trail_samples=trail_samples,actor_map=actor_map,mode=MODE,
                       bounces=bounces,actual=actual),f)
    await asyncio.sleep(3)
    await shot(ws[1],tag+"_results")
    await wait_for(lambda:all(get(state(w),"Phase")==0 and len(balls(w))==6
                             and all(p[1]==0 for p in scores(w)) for w in ws),"reset",20)
    return str(data)


async def match(mode):
    # Lobby playlist, board opening and finish are accelerated. Scoring uses a real catch.
    def server():return next(w for w in worlds() if G.get_game_mode(w))
    def level(name):return len(worlds())==2 and all(name in w.get_name() and state(w) for w in worlds())
    pc=local(server())
    await asyncio.sleep(.7)
    gi=G.get_game_instance(server())
    pc.call_method('ToggleHostMenu')
    menu=get(pc,'HostMenu')
    menu.call_method('ChooseMode',(mode,))
    menu.call_method('EnterRules')
    menu.call_method('OpenShelf')
    games=[a.get_name() for a in get(menu,'FilteredGames')]
    for i,game in enumerate(games):
        if i and i%2==0:menu.call_method('CyclePage',(1,))
        if game!='DA_MG_RockPaperStampede':
            menu.call_method('PickGame',(3*(i%2),))
    pool=[a.get_name() for a in get(gi,'All') if a not in get(gi,'Excluded')]
    assert pool==['DA_MG_RockPaperStampede'],pool
    pc.call_method('ToggleHostMenu')
    G.get_game_mode(server()).call_method('StartMatch')
    if mode==3:
        await wait_for(lambda:level('Board_'),'board load',40)
        await asyncio.sleep(2)
        s=state(server())
        gm=G.get_game_mode(server())
        await wait_for(lambda:get(s,'Stage') in (13,1),'opening',30)
        if get(s,'Stage')==13:
            for i,ps in enumerate(get(s,'Order')):gm.call_method('DevOpening',(ps,6-i))
            await wait_for(lambda:get(s,'Stage')==1,'opening done',30)
        gm.call_method('ClearTurnTimers')
        gm.call_method('EndBoardRound')
    await wait_for(lambda:level('RockPaperStampede') and all(pawn(w) for w in worlds()),'to stampede',45)
    await asyncio.sleep(1)
    g=G.get_game_mode(server())
    g.call_method('StartMatch')
    await asyncio.sleep(1)
    if get(state(server()),'Phase')==0:g.call_method('StartRound')
    await asyncio.sleep(.7)
    rock=players(server())[0]
    bot=next(b for b in balls(server()) if get(b,'bBot'))
    bot.set_actor_location(rock.get_actor_location()+V(61,0,0),False,True)
    g.call_method("Seed",(bot,))
    await wait_for(lambda:get(get(rock,"player_state"),"Points")==2,"forced match catch",2)
    g.call_method('FinishMinigame')
    await asyncio.sleep(1.4)
    log=[(w.get_name(),get(state(w),'MatchType'),scores(w),[get(p,'MatchPoints') for p in get(state(w),'player_array')]) for w in worlds()]
    result=scores(server())
    assert [p[1] for p in result]==[2,0] and [p[2] for p in result]==[1,2],result
    order=[p[0] for p in result]
    for w in worlds():
        assert scores(w)==result
        assert get(state(w),"MatchType")== (4 if mode==3 else 1)
        if mode==1:
            points={get(p,"BallIndex"):get(p,"MatchPoints") for p in get(state(w),"player_array")}
            assert points==dict(zip(order,(10,7))),points
    await shot(next(w for w in worlds() if w!=server()),'match'+str(mode))
    if mode==3:
        await wait_for(lambda:level('Board_'),'to board',40)
        await asyncio.sleep(3)
        log.append([(get(state(w),'BoardRound'),[get(p,'BallIndex') for p in get(state(w),'Order')]) for w in worlds()])
        assert all(n==2 and indices==order for n,indices in log[-1]),log
    return str(log)


async def run():

    assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()==("Lobby" if MODE in ("showdown","board") else "RockPaperStampede")
    os.makedirs(OUT, exist_ok=True)
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    overrides = dict(play_number_of_clients=WINDOWS, play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
                     run_under_one_process=True, client_window_width=1280 if PLAYERS<=3 else 864,
                     client_window_height=718 if PLAYERS<=3 else 484)
    old = {k:get(settings, k) for k in overrides}
    report = []
    old_lag = u.SystemLibrary.get_console_variable_int_value("NetEmulation.PktLag")
    old_debug = u.SystemLibrary.get_console_variable_int_value("p.NetShowCorrections")
    old_verbosity = None
    try:
        for k,v in overrides.items():
            settings.set_editor_property(k, v)
        L.editor_request_begin_play()
        await wait_for(lambda: len(worlds())==WINDOWS and all(pawn(w) for w in worlds()), "PIE clients", 45)
        host = next(w for w in worlds() if G.get_game_mode(w))
        client = next(w for w in worlds() if w!=host)
        if MODE in ("board", "showdown"):
            return await match(3 if MODE=="board" else 1)
        gm, gs = G.get_game_mode(host), state(host)
        for w in worlds():
            console(w, "NetEmulation.PktLag %d"%LAG)
            console(w, "p.NetShowCorrections 1")
        seats=[host]+[w for w in worlds() if w!=host]
        # Leave one single-seat window available for a real disconnect and reconnect.
        if MODE=="rejoin":
            seats=seats[:-1]
        for i in range(PLAYERS-WINDOWS):
            G.create_player(seats[i%len(seats)],-1,True)
            await asyncio.sleep(.18)
        await wait_for(lambda:len(get(gs,"player_array"))==PLAYERS,"local players")
        await wait_for(lambda: len(players(host))==PLAYERS, "player states")
        if MODE in ("chase","shared","straight"):
            old_verbosity=await movement_verbosity(host)
            console(host,"Log LogNetPlayerMovement VeryVerbose")
        gm.call_method("StartMatch")
        n = 4 if PLAYERS==2 else max(6, 3*((PLAYERS+2)//3))
        await wait_for(lambda: all(len(balls(w))==n and len(players(w))==PLAYERS for w in worlds()), "AI fill")
        await asyncio.sleep(.75)
        assert get(gs,"Phase")==0
        check_layout(host, PLAYERS, n)
        if MODE=="countdown":
            return await countdown(host, gm)
        initial = snapshot(host)
        assert all(snapshot(w)==initial for w in worlds()), initial
        assert [get(b,"Kind") for b in players(host)]==[i%3 for i in range(PLAYERS)]
        for w in worlds():
            assert get(state(w),"WideDesk") == (PLAYERS>=7)
            assert NAMES[get(pawn(w),"Kind")].upper() in str(get(local(w),"HowCardTitle"))
            for tag in ("ExtensionWall", "NoExtensionWall"):
                walls = G.get_all_actors_with_tag(w, tag)
                assert len(walls)==4 and all(a.get_actor_enable_collision()==((PLAYERS>=7)==(tag=="ExtensionWall")) for a in walls)
        report.append(("deal", list(get(gs,"TypeCounts")), len(worlds()), LAG))
        if MODE=="rewind":
            return await rewind(host,gm)
        if MODE in ("fixed","straight"):
            return await fixed(host,gm)
        if MODE in ("chase","shared"):
            return await chase(host,gm)
        if MODE in ("contest","expiry","double"):
            return await contacts(host,gm)
        if MODE=="rejoin":
            return await rejoin(host,client,gm)
        if MODE=="trust":
            return await trust(host,client,gm)
        assert MODE=="round"
        if PLAYERS==2:
            await shot(client,"briefing")
        gm.call_method("StartRound")
        await asyncio.sleep(.8)
        assert get(gs,"Phase")==1 and get(gs,"TimeLeft") in (74,75)
        if PLAYERS==2:
            rock,paper = players(host)
            scissors,other = [b for b in balls(host) if get(b,"bBot")]
            assert get(scissors,"Kind")==get(other,"Kind")==2
            u.log("RPS_CHECK_BEGIN")
            # BallIndex can put the client first. Never teleport the remote pawn on the server.
            place(scissors,rock.get_actor_location()+V(61,0,0))
            gm.call_method("Seed",(scissors,))
            queued = len(get(gm,"Lottery"))
            gm.call_method("TryCatch",(scissors,rock))
            assert len(get(gm,"Lottery")) == queued
            assert get(rock,"Kind")==0 and get(scissors,"CatchSerial")==0
            gm.call_method("CatchTick")
            await wait_for(lambda:get(scissors,"Kind")==0, "rock must beat scissors",2)
            assert get(scissors,"ShieldUntil")>G.get_time_seconds(host)
            assert get(rock,"Streak")==1
            assert abs(get(scissors,"ShieldUntil")-G.get_time_seconds(host)-3)<.1
            await asyncio.sleep(.56)
            assert snapshot(client)==snapshot(host), (snapshot(host), snapshot(client))
            assert scores(client)[0][1]==2 and scores(client)[1][1]==0
            report.append(("rock conversion","host" if pawn(host)==rock else "client",scores(client)))
            remote = rock if pawn(host)==paper else paper
            place(pawn(host),remote.get_actor_location()+V(61,0,0))
            gm.call_method("Seed",(pawn(host),))
            gm.call_method("CatchTick")
            await wait_for(lambda:get(rock,"Kind")==1,"paper must beat rock",2)
            assert get(rock,"Streak")==0
            await asyncio.sleep(.57)
            assert snapshot(host)==snapshot(client), (snapshot(host),snapshot(client))
            assert [r[1] for r in scores(client)]==[2,2]
            report.append(("paper conversion","host" if pawn(host)==paper else "client",scores(client)))
            # The remaining scissors is the last one. Its catch by the converted AI must swap.
            # Keep the AI apart from the humans until the conversion shield expires.
            end = time.monotonic()+6
            while get(scissors,"ShieldUntil")>G.get_time_seconds(host):
                assert time.monotonic()<end, "shield expiry"
                place(scissors,V(-510,160,2028))
                place(other,V(-820,440,2028))
                await asyncio.sleep(.08)
            place(scissors,other.get_actor_location()+V(61,0,0))
            gm.call_method("Seed",(scissors,))
            gm.call_method("CatchTick")
            await wait_for(lambda:get(scissors,"Kind")==2 and get(other,"Kind")==0,"swap",2)
            await asyncio.sleep(.58)
            assert snapshot(host)==snapshot(client), (snapshot(host),snapshot(client))
            assert get(scissors,"ShieldUntil")>G.get_time_seconds(host)
            report.append(("swap",list(get(gs,"TypeCounts"))))
            u.log("RPS_CHECK_END")
        await asyncio.sleep(2)
        await shot(client,"live%d"%PLAYERS)
        await shot(host,"host%d"%PLAYERS)
        check_views(PLAYERS)
        check_cameras()
        # Advance the real Timer module. Its remaining ten seconds run at normal speed.
        timer = get(gm,"Timer")
        for _ in range(max(0,get(gs,"TimeLeft")-10)):
            timer.call_method("ClockStep")
        await wait_for(lambda:all(get(state(w),"bSqueeze") for w in worlds()),"squeeze")
        await asyncio.sleep(2.5)
        if PLAYERS==2:
            # Stage outside the moving line after it has passed. An earlier setup
            # allowed a bot bump to clear the lane before the line reached it.
            probe=pawn(host)
            probe.character_movement.stop_movement_immediately()
            place(probe,V(0,840,2028))
            gm.call_method("Seed",(probe,))
            previous=get(probe,"NextPush")
            await wait_for(lambda:get(probe,"NextPush")>previous,"ruler launch",1)
        await asyncio.sleep(.9)
        limit = 1400 if PLAYERS>=7 else 900
        yy = ruler_positions(limit)
        assert all(get(local(w),"bIntense") for w in worlds())
        if PLAYERS==2:
            assert get(pawn(host),"NextPush")>0 and pawn(host).get_actor_location().y<800
        report.append(("squeeze", yy))
        await shot(client,"squeeze%d"%PLAYERS)
        await wait_for(lambda: all(get(state(w),"Phase")==2 for w in worlds()),"results",20)
        await wait_for(lambda: all(server_clock(w)-get(state(w),"SqueezeStart")>10.3 for w in worlds()),"ruler endpoints",4)
        report.append(("final inset", ruler_positions(limit, final=True)))
        assert all(not get(local(w),"bIntense") for w in worlds())
        result = scores(host)
        assert all(scores(w)==result for w in worlds()), [scores(w) for w in worlds()]
        for _,pts,rank,label in result:
            assert rank==1+sum(row[1]>pts for row in result) and str(label)==f"{pts} points",result
        # Allow the winner camera to give way to the results card.
        await asyncio.sleep(2.6)
        await shot(client,"results%d"%PLAYERS)
        return str(report+[("results",result)])
    finally:
        if old_verbosity and worlds():
            console(worlds()[0],"Log LogNetPlayerMovement "+old_verbosity)
        for w in worlds():
            console(w,"NetEmulation.PktLag %d"%old_lag)
            console(w,"p.NetShowCorrections %d"%old_debug)
        L.editor_request_end_play()
        await asyncio.sleep(.8)
        for k,v in old.items():
            settings.set_editor_property(k,v)


await run()
