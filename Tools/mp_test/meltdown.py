"""Meltdown PIE regression, via Saved/md/live.py test MODE SEATS LAG [CASE].
LAG is one way. Passive, lazy and paired runs play the full clock.
Use Saved/md/verdicts.py TAG for combined acceptance. scenario-ok is mechanics only. Matrix starts, shorter
fixtures, travel handlers and dev clock skips are forced and marked in the trace.
No more than four windows. Larger counts include local synthetic seats.
"""
import asyncio,importlib.util
import base64
import math,json,statistics,uuid
from pathlib import Path
import time
import unreal as u

G, V = u.GameplayStatics, u.Vector
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
folder = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"md"
folder.mkdir(exist_ok=True)
logs=folder.parent/"Logs"
count = globals().get("MD_COUNT", 2)
windows = min(4,count)
lag = globals().get("MD_LAG", 150)
mode = globals().get("MD_MODE", "round")
if mode in ("split","order") or count>4: windows=max(2,math.ceil(count/4))
target = "/Game/BallMania/Minigames/Meltdown/Meltdown"
trace = []

case=globals().get("MD_CASE",0)
tag=globals().get("MD_TAG",time.strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:8])
folder=folder/"runs"/tag/(mode+str(count)+"-"+str(lag)+"-"+str(case))
folder.mkdir(parents=True,exist_ok=False)
chases=("mirror","sharedview","currentview","fixed")
passive=("round","art","capture51","stall51")
(folder/'revision').write_text('2')
def wants_capture(label):
    if mode=='capture51': return label in ('expanded','wide')
    return mode in ('art','order','split','crowd','dev','lobby','showdown','board','falls')
trace.append(("run",str(folder)))


def prop(o, name):
    return o.get_editor_property(name)


session=None
def worlds():
    active=list(u.EditorLevelLibrary.get_pie_worlds(False))
    if session:
        source,instances,original_world,token=session
        assert original_world.get_path_name()==source and token==str(folder)
        assert all(G.get_game_instance(w) in instances for w in active), 'PIE ownership changed'
    return active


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
                if a.is_in_viewport() and a.get_name().startswith(("WBP_ScoreHUD_","WBP_MinigameHUD_","WBP_MD_HUD_"))]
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
            trace.append(('HUD diagnostics',w.get_name(),seat,prop(state(w),'ScoreUnit'),prop(state(w),'bRankByPlace'),prop(board,'NextBoard'),board.get_render_opacity(),prop(prop(player,'MeltPanel'),'NextList'),str(board.get_visibility()),text,prop(prop(player,"HUD"),"InfoPanel").get_render_opacity(),prop(board,"PopText").get_render_opacity(),prop(player,"ScreenReady"),prop(state(w),'Phase')))
            if not text and prop(board,'NextBoard')==0 and w==host():
                trace.append(('UNMEASURED embedded host widget has not ticked',seat))
                continue
            assert len(text.splitlines())==expected and text.count("(you)")==1,text
            assert prop(prop(player,"HUD"),"InfoPanel").get_render_opacity()==0,("info",w.get_name(),seat,prop(player,"ScreenReady"))
            assert prop(board,"PopText").get_render_opacity()==0,("pop",w.get_name(),seat)
            if seats>1:
                panel=prop(player,"MeltPanel")
                lines=prop(panel,"LeftLines")+"\n"+prop(panel,"RightLines")
                labels=[l for l in lines.splitlines() if l]
                assert lines.count("YOU")==1 and len(labels)==expected,lines
                ranks=[13 if l.startswith('WAIT') else int(l.split('.')[0]) for l in labels]
                assert all(0<r<=13 for r in ranks) and ranks==sorted(ranks)
                assert "YOU" in str(prop(panel,"LocalText").get_text())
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
    if not wants_capture(name):return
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
                before=prop(menu,"Sel")
                await key(w,"Down")
                await asyncio.sleep(.1)
                if prop(menu,"Sel")==before:
                    raise AssertionError(('Dev menu did not advance on Down',before,value,rows))
            raise AssertionError("Dev menu cursor")
        assert prop(G.get_game_instance(w),"bDevMenu")
        await key(w,"Enter")
        await asyncio.sleep(.2)
        if prop(menu,'Page')==0:
            assert prop(menu,'Sel')==0
            trace.append('FORCED Play a Game handler after Enter left menu on first page')
            menu.call_method('Run',(1,))
        assert prop(menu,'Page')==1
        await choose("Labels","MELTDOWN")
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
    await wait(lambda:len(worlds())==count and all(x.get_name().endswith("Meltdown") and local(x)
               and G.get_game_state(x) for x in worlds()),35,"travel")
    await asyncio.sleep(.8)
    trace.append((mode,[x.get_name() for x in worlds()]))


def state(w):
    return G.get_game_state(w)


def log_file():
    return max(logs.glob("BallMania*.log"),key=lambda p:p.stat().st_mtime_ns)



def actors(w,cls):
    return G.get_all_actors_of_class(w,u.load_class(None,target.rsplit('/',1)[0]+'/BP_MD_'+cls+'.BP_MD_'+cls+'_C'))


def flow(w):
    current,=actors(w,'Swirl')
    return current


async def overview(w,label):
    if not wants_capture(label):return
    cam=dict(location=dict(x=-7110,y=-2730,z=7610),rotation=dict(pitch=-35.3,yaw=21,roll=0),fOV=73)
    result=await call_tool("SceneCaptureToolset.SceneCaptureToolset.Capture",world={"refPath":w.get_path_name()},
                           camera=cam,mode="Lit",options=dict(width=1600,height=900,screenPercentage=1))
    (folder/(label+'.png')).write_bytes(base64.b64decode(result["image"]["data"]))


def diagnostics(offset,label):
    with log_file().open("rb") as f:
        f.seek(offset)
        rows=f.read()
    stats=dict(corrections=rows.count(b"Server: Error for"),ignored=rows.count(b"is set to ignore error checks"),
               stalls=rows.count(b"is stuck and failed to move"))
    trace.append((label,stats))
    return stats


async def results(server,expected=None):
    await wait(lambda:all(state(w) and prop(state(w),"Phase")==2 for w in worlds()),6,'results')
    await wait(lambda:all(roster(w)==roster(server) for w in worlds()),4,'replicated scores and rank')
    rows=roster(server)
    assert len(rows)==count and (expected is None or scores(server)==expected),(rows,expected)
    for total,place,label in rows.values():
        assert place==1+sum(other[0]>total for other in rows.values()),rows
        assert label==str(total)+' points' and total>=0,(label,total)
    trace.append(('results by world',{w.get_path_name():roster(w) for w in worlds()}))
    def final(w):
        return [(prop(p,'BallIndex'),prop(p,'ResolvedRank'),prop(p,'RollFace'),prop(p,'CookiesWon'))
                for p in prop(state(w),'FinalOrder') if p]
    if len(set(v[1] for v in rows.values()))<count:
        await wait(lambda:all(0<prop(state(w),'RollOffState')<=5 for w in worlds()),4,'roll-off')
        if mode in ('order','board','split'):
            await wait(lambda:all(prop(state(w),'RollOffState') in (2,3,4,5) for w in worlds()),5,'dice')
            await asyncio.sleep(.45)
            await shot(next(w for w in worlds() if w!=server),'dice')
    await wait(lambda:len(final(server))==count and all(final(w)==final(server) and prop(state(w),'WinnerName')==prop(state(server),'WinnerName') for w in worlds()),24,'shared order')
    resolved=final(server)
    trace.append(('id resolved face cookies',{w.get_path_name():final(w) for w in worlds()},prop(state(server),'WinnerName')))
    assert prop(state(server),'WinnerName') and [p[1] for p in resolved]==list(range(1,count+1))
    assert [rows[p[0]][1] for p in resolved]==sorted(v[1] for v in rows.values())
    return [p[0] for p in resolved]


def clock_row(w,actor):
    gs=state(w)
    t=prop(actor,'ShownTime')
    stage=min(3,int(t/15))
    sign=-1 if t>=30 else 1
    # Tuning is read from the game state (21 Dec 2026 pass: lip 0.60, rim 0.16, step 0.05, no widening).
    grow=prop(gs,'GrowTime')
    wide=t>=grow
    step=prop(gs,'StepAmount')
    assert prop(gs,'HeatStage')==stage and prop(gs,'SwirlSign')==sign
    assert abs(prop(gs,'PullLipNow')-(prop(gs,'BaseLip')+step*stage))<.001
    assert abs(prop(gs,'PullRimNow')-(prop(gs,'BaseRim')+step*stage))<.001
    assert prop(gs,'Wide')==wide==prop(actor,'LipWide').is_visible()
    assert prop(gs,'LipRadiusNow')==(prop(gs,'WideRadius') if wide else prop(gs,'NarrowRadius'))
    arm=prop(actor,'Flow')
    assert abs(arm.get_world_scale().y-sign)<.01
    angle=24*t+5*sum(max(0,t-i) for i in (15,30,45))
    expected=angle if sign>0 else 1590-angle
    assert abs((arm.get_world_rotation().yaw-expected+180)%360-180)<.1
    assert prop(actor,'Clanked')==prop(gs,'Warning')==(28<=t<30)
    assert prop(gs,'Expanding')==(grow-2<=t<grow)
    # The rendered phase can be monotone while the clock estimate backs up.
    return [prop(gs,'Epoch')+t,t,stage,sign,wide,prop(actor,'DrawClock')]


def payment_evidence(server,machines,ids,n,stamp):
    evidence=[]
    for ident,w in zip(ids,machines):
        try: a=replica(server,ident)
        except StopIteration:continue
        live=local(w)
        evidence.append(dict(player=ident,server=a.get_name(),owner=owner_point(live) if live else None,
            life=prop(a,'LifeFrom'),until=prop(a,'LifeUntil'),sunk=prop(a,'bSinking'),eligible=prop(a,'PaidAt')==stamp,
            point=prop(a,'PayPoint').to_tuple(),band=prop(a,'Band'),amount=prop(a,'LastPay')))
        row=evidence[-1]
        if row['eligible']:
            assert row['life']<=stamp<row['until'],row
            g=state(server)
            assert row['amount']==(prop(g,'RimRate'),prop(g,'MidRate'),prop(g,'LipRate'))[row['band']],row
            x,y,z=row['point']
            assert not (z<=1500 or (z<=1900 and math.hypot(x,y)<300)),row
            g=state(server)
            if prop(g,'NarrowRadius')+5<math.hypot(x,y)<prop(g,'WideRadius')-20 and prop(g,'GrowTime')<100:
                assert row['amount']==(prop(g,'MidRate') if n<=prop(g,'GrowTime') else prop(g,'LipRate')),row
    return [n,stamp,evidence]


async def whole_round(server,client):
    # A passive round exercises actual motion through the shaft with no teleport or fall call.
    gm=G.get_game_mode(server)
    machines=[server]+[w for w in worlds() if w!=server]
    ids=[pid(local(w)) for w in machines]
    rigs=[flow(w) for w in machines]
    current=ids[1]
    old=[replica(w,current) for w in machines]
    changed=[{} for w in machines]
    cues={15:'HOTTER!',30:'REVERSE!',45:'HOTTER!'}    # no lip-grows call since the 21 Dec 2026 pass
    stages=[{} for w in machines]
    arc_errors=[[] for w in machines]
    samples=[]
    payments=[]
    start=log_file().stat().st_size
    await overview(client,'opening')
    await shot(client,'follow')
    check_huds(count)
    before=None
    aligned=[]
    owner_path=[]
    seen=prop(gm,'PaymentNo')
    positions=[]
    mid=False
    capture=False
    until=time.monotonic()+200
    while prop(state(server),'Phase')==1:
        assert time.monotonic()<until
        now=G.get_time_seconds(server)
        judge=prop(gm,'JudgeTime')
        rows=[clock_row(w,rig) for w,rig in zip(machines,rigs)]
        if not capture and rows[0][1]>5:
            capture=True
            await shot(client,'play')
        samples.append((now,judge,rows))
        if 'sink' not in changed[0] and 'sink' not in changed[1]:
            owner_path.append((now,owner_point(old[1])))
            sample=prop(old[0],'Latest')
            earlier=next((p for p in reversed(owner_path) if p[0]<=sample),None)
            later=next((p for p in owner_path if p[0]>=sample),None)
            if earlier and later and earlier[1][2]>2015 and later[1][2]>2015 and prop(old[0],'SampleOK'):
                alpha=(sample-earlier[0])/max(1e-6,later[0]-earlier[0])
                point=[(1-alpha)*x+alpha*y for x,y in zip(earlier[1],later[1])]
                aligned.append(math.dist(point,prop(old[0],'CheckedPoint').to_tuple()))
        n=prop(gm,'PaymentNo')
        if n!=seen:
            assert n==seen+1
            seen=n
            stamp=prop(gm,'PaidStamp')
            payments.append([n,stamp,[round((r[0]-stamp)*1000,3) for r in rows]])
            assert abs(prop(gm,'PaidHeat')-(n-.05))<.002
            positions.append(payment_evidence(server,machines,ids,n,stamp))
        for j,(w,row) in enumerate(zip(machines,rows)):
            for t in (15,28,30,45,48,50):
                if row[1]>=t: stages[j].setdefault(t,now)
                if t in cues and t+.7<row[1]<t+1.3:
                    assert str(prop(state(w),'Callout'))==cues[t]
            if 46<row[1]<58: assert prop(pc(w),'bIntense')
            if row[1]<44: assert not prop(pc(w),'bIntense')
            if 'returned' in changed[j]: continue
            balls=[a for a in actors(w,'Ball') if prop(a,'player_state') and pid(a)==current]
            if not balls: continue
            b,=balls
            if b!=old[j]:
                assert 'sink' in changed[j]
                changed[j]['returned']=(now,xy(b))
                assert abs(math.hypot(*xy(b)[:2])-1700)<90 and not prop(b,'bSinking'),xy(b)
                continue
            if prop(b,'bSinking') and prop(b,'EmberActor'):
                e=prop(b,'EmberActor')
                # Invert the measured horizontal leg, then compare the draw time to
                # the authoritative flight clock. The ember itself awards no points.
                origin=prop(e,'StartPos')
                end=prop(e,'EndPos')
                p=e.get_actor_location()
                dx,dy=end.x-origin.x,end.y-origin.y
                frac=((p.x-origin.x)*dx+(p.y-origin.y)*dy)/max(1.,dx*dx+dy*dy)
                if .05<frac<.95:
                    error=(prop(e,'StartTime')+frac*prop(e,'FlightTime')-now)*1000
                    arc_errors[j].append(error)
                    assert abs(p.z-(origin.z+(end.z-origin.z)*frac+4200*frac*(1-frac)))<1.
                assert prop(e,'BallIndex')==current
                assert abs(prop(e,'FlightTime')-3)<.001
                if 'sink' not in changed[j]:
                    changed[j]['sink']=(now,xy(b),tuple(prop(e,'EndPos').to_tuple()))
                    if j==0:
                        assert before is not None and prop(b,'LostPoints')==5
                        assert scores(w)[current]==before-5
                if now-changed[j]['sink'][0]>.65:
                    assert scores(w)[current]==before-5
                    changed[j]['seen']=True
                    if j==1 and 'view' not in changed[j]:
                        assert prop(pc(w),'ViewMode')==7
                        changed[j]['view']=True
                        await shot(w,'ember')
            elif j==0 and 'sink' not in changed[j]:
                before=scores(w)[current]
        if not mid and rows[0][1]>51:
            mid=True
            wall=time.monotonic()
            if mode=='stall51':
                # Explicitly requested synchronous fault, in this owned PIE only.
                worlds()
                size=u.SystemLibrary.get_console_variable_int_value("CauseHitchesHitchMS")
                assert u.SystemLibrary.get_console_variable_int_value("CauseHitches")==0
                try:
                    u.SystemLibrary.execute_console_command(server,"CauseHitchesHitchMS 360")
                    u.SystemLibrary.execute_console_command(server,"CauseHitches 1")
                    previous=time.monotonic()
                    while previous-wall<2.5:
                        await asyncio.sleep(.005)
                        if time.monotonic()-previous>.29:break
                        previous=time.monotonic()
                    assert time.monotonic()-previous>.29
                finally:
                    u.SystemLibrary.execute_console_command(server,"CauseHitches 0")
                    u.SystemLibrary.execute_console_command(server,"CauseHitchesHitchMS %d"%size)
            else:
                await overview(client,'expanded')
                await shot(client,'wide')
            trace.append(('51 s intervention',mode,time.monotonic()-wall,now))
        await asyncio.sleep(.01)
    await results(server)
    await asyncio.sleep(1.5)
    await shot(client,'results')
    (folder/'clock.json').write_text(json.dumps(dict(ids=ids,frames=samples,pay=payments,stages=stages,falls=changed,arc=arc_errors,positions=positions)))
    trace.append(('ember max absolute flight error ms',[max(map(abs,e)) for e in arc_errors]))
    trace.append(('first remote sink by machine',changed))
    assert prop(gm,'PaymentNo')==60 and seen>=59
    assert all('seen' in row and abs(row['returned'][0]-row['sink'][0]-3)<.45 for row in changed),changed
    assert all(len(st)==6 for st in stages)
    spread=[max(m[t] for m in stages)-min(m[t] for m in stages) for t in stages[0]]
    errs=[max(abs(p[2][j]) for p in payments) for j in range(len(machines))]
    trace.append(('warning, reverse and stage spread s',spread,'max draw minus judge ms by machine',errs))
    # Raw cross-world comparisons include sampling skew. Always retain exact residuals.
    diag=diagnostics(start,'unforced drift and sinks')
    assert aligned
    trace.append(('time-aligned client drift cm median, peak',statistics.median(aligned),max(aligned)))
    # Timing and correction counts have independent verdicts, including the last payment in the raw log.
    if mode=='capture51': assert sorted(p.name for p in folder.glob('*.png'))==['expanded.png','wide2.png']
    if mode in ('round','stall51'): assert not list(folder.glob('*.png'))

def owner_point(body):
    p=body.get_actor_location()
    return [float(p.x),float(p.y),float(p.z)]


def steer(body,delta):
    length=math.hypot(*delta)
    vec=V(delta[0],delta[1],0)/max(length,1)
    body.add_movement_input(vec,min(length/120,1.0))


async def mirror(server,client):
    """Cross the index, spawn side and which driver leads. No chasing in the fixed control."""
    gm=G.get_game_mode(server)
    machines=[server,client]
    ids=[pid(local(w)) for w in machines]
    assert ids==[case%2,1-case%2]
    signs=[-1 if (case>>1)&1 else 1,1 if (case>>1)&1 else -1]
    assert all(local(w).get_actor_location().x*sign>1450 for w,sign in zip(machines,signs))
    log=log_file()
    start=log.stat().st_size
    u.SystemLibrary.execute_console_command(server,"Log LogNetPlayerMovement VeryVerbose")
    epoch=prop(state(server),'Epoch')
    lives=[None,None]
    history=[]
    telemetry=[]
    positions=[]
    rigs=[flow(w) for w in machines]
    frames=[]
    pays=[]
    frames_by_pawn={}
    bounce=[set(),set()]
    gaps=[[],[]]
    seen=prop(gm,'PaymentNo')
    deadline=time.monotonic()+180
    while prop(state(server),'Phase')==1:
        assert time.monotonic()<deadline
        now=G.get_time_seconds(server)
        t=now-epoch
        if frames and now==frames[-1][0]:
            await asyncio.sleep(0)
            continue
        bodies=[local(w) for w in machines]
        if any(not body or not prop(body,'player_state') for body in bodies):
            await asyncio.sleep(0)
            continue
        centres=[owner_point(body) for body in bodies]
        clocks=[prop(state(w),'Epoch')+prop(r,'ShownTime') for w,r in zip(machines,rigs)]
        serial=[b.get_name() for b in bodies]
        if serial!=lives:
            for j in range(2):
                if serial[j]!=lives[j]:
                    trace.append(('new owner life',j,now,serial[j],centres[j],math.atan2(centres[j][1],centres[j][0])))
            lives=serial
            history.clear()
        history.append((now,centres))
        if len(history)>90: history.pop(0)
        # Keep the delayed-self treatment. Both comparisons reset at possession.
        if mode in ('sharedview','currentview'):
            goal=now-(lag/1000+.065)
            view_time,delayed=next((v for v in reversed(history) if v[0]<=goal),history[0])
            observed=[list(delayed),list(delayed)]
            for j in range(2):
                if mode=='currentview':observed[j][j]=centres[j]
                assert observed[j][1-j]==delayed[1-j] and view_time>=history[0][0]
        else:
            observed=[]
            for w in machines:
                seen_here=[]
                for key in ids:
                    try: seen_here.append(owner_point(replica(w,key)))
                    except StopIteration: seen_here.append(None)
                observed.append(seen_here)
            view_time=None
        actions=[]
        raw=[]
        for j,(w,b) in enumerate(zip(machines,bodies)):
            # Third bit swaps the attack role. Fixed-path inputs ignore all target observations.
            role=j^((case>>2)&1)
            if mode=='fixed':
                if t<2.1: delta=(-signs[j]*120.,0.)
                else:
                    theta=1.55*(t-2.1)
                    delta=(-signs[j]*95*math.cos(theta),signs[j]*95*math.sin(theta))
            else:
                me=observed[j][j]
                other=observed[j][1-j]
                if me is None or other is None: delta=(0.,0.)
                else:
                    theta=(view_time if view_time is not None else clocks[j])-epoch
                    d=math.hypot(*other[:2])
                    angle=theta*.83+role*.18
                    if 280<d<510 and (int(theta/3)%2)==role:
                        aim=other[:2]
                    else: aim=(405*math.cos(angle),405*math.sin(angle))
                    delta=(aim[0]-me[0],aim[1]-me[1])
            if not prop(b,'bSinking') and t>=0 and not prop(pc(w),'HeldBoost'):steer(b,delta)
            actions.append(delta)
            try: a=replica(server,ids[j])
            except StopIteration:
                raw.append(None)
                continue
            frames_by_pawn[a.get_name()]=j
            stamp=prop(a,'LastBounceTime')
            if stamp>epoch: bounce[j].add(round(stamp,4))
            assert prop(a,'LchLegacy')==0
            assert not prop(a.character_movement,"server_accept_client_authoritative_position")
            pos=owner_point(a)
            if not prop(a,'bSinking') and not prop(b,'bSinking'):
                gaps[j].append(math.dist(pos,centres[j]))
            vel=b.get_velocity()
            x,y=centres[j][:2]
            radius=math.hypot(x,y)
            telemetry.append([now,j,b.get_name(),a.get_name(),radius,-(vel.x*x+vel.y*y)/max(1,radius),
                              not prop(pc(w),'HeldBoost'),prop(a,'LastBounceTime'),prop(a,'LastLaunch'),
                              prop(a,'LifeFrom'),prop(a,'CrossedAt'),prop(a,'Credited'),prop(a,'Refused'),
                              str(b.character_movement.movement_mode),str(a.character_movement.movement_mode),
                              math.hypot(*pos[:2])-radius,speed(b),speed(a)])
            raw.append([a.get_name(),pos,prop(a,'Latest'),prop(a,'MoveAge'),prop(a,'Refused'),prop(a,'LastLaunch')])
        if mode=='fixed': assert all(abs(actions[0][i]+actions[1][i])<.01 for i in (0,1))
        if mode in ('sharedview','currentview'):
            assert all(observed[j][j]==(centres if mode=='currentview' else delayed)[j] for j in range(2))
        frames.append((now,centres,observed,actions,clocks,view_time,raw))
        cycle=prop(gm,'PaymentNo')
        if cycle>seen:
            assert cycle==seen+1
            seen=cycle
            pays.append([cycle,prop(gm,'PaidStamp'),clocks,scores(server)])
            positions.append(payment_evidence(server,machines,ids,cycle,prop(gm,'PaidStamp')))
        await asyncio.sleep(.012)
    await results(server)
    diag=diagnostics(start,'matrix movement')
    result=[scores(server)[i] for i in ids]
    with log.open('rb') as f:
        f.seek(start)
        lines=f.read().decode('utf8',errors='ignore').splitlines()
    events=[r.split('FUN|',1)[1].split('|') for r in lines if 'FUN|' in r]
    hits={kind:[sum(1 for row in events if len(row)>=4 and row[1]==kind and row[2]==str(i)) for i in ids]
          for kind in ('hit','bumped','sink','bump')}
    record=dict(mode=mode,lag=lag,case=case,ids=ids,starts=signs,score=result,
                payments=prop(gm,'PaymentNo'),bounces=[len(s) for s in bounce],events=hits,
                gap_median=[statistics.median(g) for g in gaps],peak_gap=[max(g) for g in gaps],
                pawns=frames_by_pawn,**diag)
    (folder/'frames.json').write_text(json.dumps(dict(frames=frames,payments=pays,lives=telemetry,positions=positions)))
    (folder/'matrix.json').write_text(json.dumps(record))
    trace.append(('host then client',record))
    assert record['payments']==60 and seen>=59
    assert hits['hit']==hits['bumped'][::-1],hits


async def forced_bands(server,client):
    """Independent pay oracle, including points inside the circle but outside a polygon chord."""
    assert count==2
    gm,gs=G.get_game_mode(server),state(server)
    b=local(server)
    ident=pid(b)
    before=owner_point(b)
    accepted=prop(b,'CheckedPoint').to_tuple()
    trace.append('FORCED GM pay calls and reset history, server positions restored before simulation resumes')
    now=G.get_time_seconds(server)
    expected=scores(server)[ident]
    # No reset before the first jump. It must not be allowed to score.
    b.set_actor_location(V(0,0,1850),False,True)
    gm.call_method('SinkTick')
    assert prop(b,'Rejected') and not prop(b,'SampleOK') and not prop(b,'bSinking')
    assert math.dist(accepted,owner_point(b))<1,(accepted,owner_point(b))
    # Reconstruct chord midpoints directly from the Blender top-face vertices.
    source=logs.parents[1]/'Tools/meltdown_build.py'
    spec=importlib.util.spec_from_file_location('md_grid_oracle',source)
    meltdown_build=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(meltdown_build)
    rings,rows,radii=meltdown_build.foundry_grid()
    def probes(radius,inside,outside):
        vertices=next(rings[i] for i,r in enumerate(rows) if r['kind']=='crack' and abs(r['r'][0]*100-radius)<.001)
        midpoints=[((p[0]+q[0])*50,-(p[1]+q[1])*50) for p,q in zip(vertices,vertices[1:]+vertices[:1])]
        x,y=min(midpoints,key=lambda v:math.hypot(*v))
        d=math.hypot(x,y)
        return [(x*(1+off/d),y*(1+off/d),value) for off,value in ((-.2,inside),(.2,outside))]
    points=[(420,0,4),(640,0,2),(1220,0,1)]
    points+=probes(radii[0],4,2)+probes(radii[2],2,1)
    for n,checks in [(49,points+[(700,0,2)]),(50,[(700,0,2)]),(51,probes(radii[1],4,2)+[(700,0,4)])]:
        stamp=prop(gs,'Epoch')+n-.05
        for x,y,amount in checks:
            b.set_actor_location(V(x,y,2027),False,True)
            b.call_method('BeginLife',(stamp,))
            gm.call_method('JudgeAt',(stamp,))
            assert prop(b,'SampleOK') and b in prop(gm,'Entrants')
            gm.call_method('PayTick')
            expected+=amount
            assert prop(b,'LastPay')==amount and scores(server)[ident]==expected,(x,y,amount,scores(server))
            assert prop(gs,'Wide')==(n>50)
            trace.append(('forced pay timestamp and band',n,prop(gm,'PaidHeat'),x,y,amount))
    for r,z,expected_sunk in [(299.,1900.,True),(300.,1900.,False),(100.,1900.01,False),(350.,1500.,True)]:
        assert bool(gs.call_method('InDrain',(V(r,0,z),)))==expected_sunk
    b.set_actor_location(V(*before),False,True)
    b.call_method('ResetTrail')
    gm.call_method('FinishMinigame')
    await results(server)
    assert all(scores(w)[ident]==expected for w in worlds())
    trace.append(('validated chord neighbours and negative movement check',points))



async def forced_falls(server,client):
    gm=G.get_game_mode(server)
    machines=[server,client]
    assert count in (2,3)
    first,second=[pid(local(w)) for w in machines]
    bodies=[replica(server,i) for i in (first,second)]
    snapshots=[prop(pc(w),'ToastCount') for w in machines]
    # Same check with a genuine pair of below-depth samples. The setup is synthetic.
    trace.append('FORCED simultaneous shaft positions, reset validation baseline, mutual bump calls and equal score seed')
    for j,b in enumerate(bodies):
        gm.call_method('DevPoints',(prop(b,'player_state'),5))
        place(machines[j],V(30 if j else -30,0,1850),0)
        # A synthetic instant at depth has no preceding above-depth segment.
        b.call_method('BeginLife',(G.get_time_seconds(server)-.3,))
    for j,b in enumerate(bodies):
        gm.call_method('ChooseBumpContact',(bodies[1-j],[b],[G.get_time_seconds(server)],[V(620,0,0)],[V()],[620.],[1.],0))
    # Both trails span the common clock even when one move is much older.
    now=G.get_time_seconds(server)
    for b in bodies:
        for dt in (.3,.15,0.):
            b.call_method('Remember',(b.get_actor_location(),now-dt))
    if count==3 and case==1:
        trace.append("FORCED third trail through contact so all three include the bump")
        observer=next(b for b in actors(server,'Ball') if b not in bodies)
        observer.call_method('Remember',(observer.get_actor_location(),now))
    gm.call_method('SinkTick')
    assert all(prop(b,'bSinking') for b in bodies)
    trace.append(('judge and mutual bump time',prop(gm,'JudgeTime'),[prop(b,'LastBumpAt') for b in bodies]))
    if count==3 and case==0:
        # The uninvolved remote's last sample predates both synthetic contacts.
        # The seeded shaft samples put the fall BEFORE contact. Credit would be wrong.
        assert all(prop(b,'LastBumpAt')>prop(gm,'JudgeTime') for b in bodies)
        assert all(prop(b,'LostPoints')==5 and prop(b,'Credited')==-1 for b in bodies)
        await wait(lambda:all(all(scores(w)[i]==0 and prop(replica(w,i),'bSinking') for i in (first,second)) for w in worlds()),2,'no future credit')
        await asyncio.sleep(.3)
        assert all(prop(pc(w),'ToastCount')-snapshots[j]==1 for j,w in enumerate(machines))
        return
    for j,b in enumerate(bodies):
        assert prop(b,'LastBumpAt')<=prop(gm,'JudgeTime')
        assert prop(b,'LostPoints')==5 and prop(b,'Credited')==pid(bodies[1-j])
    await wait(lambda:all(all(scores(w)[i]==3 and prop(replica(w,i),'bSinking') for i in (first,second)) for w in worlds()),2,'double sink')
    await asyncio.sleep(.3)
    for j,w in enumerate(machines):
        assert prop(pc(w),'ToastCount')-snapshots[j]==2
        assert len(actors(w,'Ember'))==2
        assert len({tuple(prop(e,'EndPos').to_tuple()) for e in actors(w,'Ember')})==2
        toasts=[p for p in u.WidgetLibrary.get_all_widgets_of_class(w,u.UserWidget,False)
                if p.is_in_viewport() and p.get_name().startswith('WBP_Pop_') and p.get_owning_player()==pc(w)]
        assert len(toasts)==2
        labels={str(prop(p,'PopText').get_text()):prop(prop(p,'PopPill'),'Colour') for p in toasts}
        assert labels['SUNK! -5'].g<.12 and labels['+3 SENT DOWN'].g>.45
        assert len({prop(p,'render_transform').translation.y for p in toasts})==2
    await shot(client,'double')
    await wait(lambda:all(not actors(w,'Ember') for w in worlds()),5,'both returned')
    for w in worlds():
        assert all(not prop(replica(w,i),'bSinking') for i in (first,second))
    trace.append('FORCED end with equal points')
    for p in prop(state(server),'player_array'): gm.call_method('DevPoints',(p,8))
    gm.call_method('FinishMinigame')
    await results(server,{i:8 for i in roster(server)})
    await shot(client,'tie')

async def movement(server,client):
    gm=G.get_game_mode(server)
    cid=pid(local(client))
    authority=replica(server,cid).get_controller()
    trace.append("FORCED rim placement for isolated owner movement, synthetic steering, real boost key")
    # Freeze time-consuming initial placement before measuring the movement windows.
    place(client,V(1400,0,2027),0)
    await asyncio.sleep(.9)
    checks=[]
    assert not prop(pc(client),'bCanJump')
    await key(client,'SpaceBar')
    assert abs(local(client).get_actor_location().z-2027)<6
    for label in ('drift','circle','boost'):
        start=log_file().stat().st_size
        when=G.get_time_seconds(server)
        gaps=[]
        switches=0
        age=0.
        last=local(client)
        if label=='circle':
            await wait(lambda:local(client) and not prop(local(client),'bSinking'),5,'live circle start')
            place(client,V(455,0,2027),0)
            await asyncio.sleep(.55)
            last=local(client)
            start=log_file().stat().st_size
            when=G.get_time_seconds(server)
        if label=='boost':
            trace.append('FORCED align outward, release stick and press boost')
            place(client,V(800,0,2027),0)
            await asyncio.sleep(.6)
            before=prop(authority,'LastBoostTime')
            start=log_file().stat().st_size
            await key(client,'LeftShift')
            await wait(lambda:prop(authority,'LastBoostTime')>before,1.5,'server accepted remote boost')
            sent=prop(pc(client),'AimSent')
            trace.append(('aim sent',sent.to_tuple(),'camera yaw',pc(client).get_control_rotation().yaw))
            assert sent.x>1450 and abs(sent.y)<10,sent.to_tuple()
        while age<(3 if label=='boost' else 10):
            age=G.get_time_seconds(server)-when
            b=local(client)
            if label=='circle':
                assert b and b==last and not prop(b,'bSinking') and prop(b,'player_state'),('interrupted circle',age)
            if b and prop(b,'player_state') and not prop(b,'bSinking'):
                pos=b.get_actor_location()
                if label=='circle':
                    r=math.hypot(pos.x,pos.y)
                    assert 300<r<540,('left requested flat lip',age,r)
                    angle=math.atan2(pos.y,pos.x)+.43
                    steer(b,(455*math.cos(angle)-pos.x,455*math.sin(angle)-pos.y))
                if last!=b:
                    switches+=1
                    last=b
                try: a=replica(server,cid)
                except StopIteration:
                    await asyncio.sleep(0)
                    continue
                if not prop(a,'bSinking'):
                    gaps.append(math.dist(owner_point(a),owner_point(b)))
                    assert prop(a,'LchLegacy')==0
            await asyncio.sleep(.014)
        assert gaps
        if label=='circle':
            assert not switches and local(client)==last
        trace.append((label,'peak and median gap cm',max(gaps),statistics.median(gaps),'replacements',switches))
        checks.append(diagnostics(start,label))
    trace.append(('movement windows',checks))


async def landing(server,client):
    assert count==4
    gm=G.get_game_mode(server)
    trace.append(('FORCED simultaneous flight, occupied endpoints and swapped seats',case))
    seats=[server]+[w for w in worlds() if w!=server]
    if case:seats.reverse()
    ids=[pid(local(w)) for w in seats]
    pair=[replica(server,i) for i in ids[:2]]
    for b in pair:gm.call_method('PlayerFell',(b,))
    await wait(lambda:all(prop(b,'bSinking') for b in pair),2,'paired departure')
    old=[tuple(prop(b,'Landing').to_tuple()) for b in pair]
    trace.append(('initial reservations',old))
    await wait(lambda:prop(pair[0],'BackAt')-G.get_time_seconds(server)<.46,4,'late blockers')
    for seat,spot in zip(seats[2:],old):place(seat,V(*spot),0)
    def reassigned():
        pts=[prop(b,'Landing').to_tuple() for b in pair]
        trace.append(('landing recheck',G.get_time_seconds(server),pts,[owner_point(replica(server,i)) for i in ids[2:]]))
        return all(math.dist(current,prior)>100 for current,prior in zip(pts,old))
    await wait(reassigned,.4,'new reservations')
    new=[prop(b,'Landing').to_tuple() for b in pair]
    assert math.dist(*new)>100
    for b,p in zip(pair,new):assert math.dist(prop(prop(b,'EmberActor'),'EndPos').to_tuple(),p)<1
    await wait(lambda:all(replica(server,i)!=b for b,i in zip(pair,ids)),1,'new lives')
    for i,p in zip(ids,new):
        b=replica(server,i)
        assert math.dist(owner_point(b),p)<60
        assert min(prop(b,'TrailTimes'))>=prop(b,'LifeFrom')
        b.call_method('ReadTrail',(prop(b,'LifeFrom')-.001,))
        assert not prop(b,'SampleOK')
    trace.append(('reassigned landing sites',ids,new))


async def aim(server,client):
    trace.append(('FORCED approach to collar with outward camera and raw directional key',case))
    place(client,V(436,0,2027),0)
    control=pc(client)
    await wait(lambda:math.hypot(*owner_point(local(client))[:2])<288,3,'on collar')
    if case:await key(client,'S',.07)
    else:assert G.get_time_seconds(client)-prop(control,'ActionAt')>.32
    before=prop(replica(server,pid(local(client))).get_controller(),'LastBoostTime')
    trace.append(('action and slope',prop(control,'Intent').to_tuple(),local(client).get_pending_movement_input_vector().to_tuple(),
                  owner_point(local(client)),prop(control,'ActionAt'),local(client).get_velocity().to_tuple()))
    await key(client,'LeftShift',.05)
    sent=prop(control,'AimSent')
    assert (sent.x<0 if case else sent.x>1450),sent.to_tuple()
    await wait(lambda:prop(replica(server,pid(local(client))).get_controller(),'LastBoostTime')>before,2,'boost accepted')


async def contact_history(server,client):
    assert count==3
    trace.append('FORCED approved callbacks and crossing timestamps. No physical arbitration.')
    victim=local(server)
    drivers=[replica(server,pid(local(w))) for w in worlds() if w!=server]
    a,b=[prop(x,'player_state') for x in drivers]
    controller=drivers[0].get_controller()
    t=G.get_time_seconds(server)-.1
    victim.call_method('BeginLife',(t-.2,))
    gm=G.get_game_mode(server)
    vs=[V(620,0,0),V(-620,0,0)]
    gm.call_method('ChooseBumpContact',(victim,drivers,[t,t],vs,[V(),V()],[620.,620.],[1.,1.],0))
    assert len(prop(victim,'ContactTimes'))==2
    victim.call_method('SelectContact',(t+.01,3.))
    assert prop(victim,'BumpChoices')==2
    for age,expected in [(2.999,controller),(3.,controller),(3.001,None)]:
        victim.call_method('BeginLife',(0.,))
        victim.call_method('AddContact',(a,8.-age))
        victim.call_method('SelectContact',(8.,3.))
        assert prop(victim,'LastBumper')==expected
    victim.call_method('BeginLife',(0.,))
    for player,t in ((a,2.9),(b,3.55)):victim.call_method('AddContact',(player,t))
    victim.call_method('SelectContact',(3.38,3.))
    assert prop(victim,'LastBumper')==controller
    victim.call_method('AddContact',(b,2.9))
    victim.call_method('AddContact',(a,2.9))
    choices=[]
    for i in range(32):
        victim.call_method('SelectContact',(3.38,3.))
        assert prop(victim,'BumpChoices')==2
        choices.append(pid(prop(victim,'LastBumper').get_controlled_pawn()))
    trace.append(('equal stamp draws, distinct attackers only',choices))
    assert set(choices)==set(map(pid,drivers))
    seat=G.create_player(server,-1,True)
    await wait(lambda:len(roster(server))==4 and seat.get_controlled_pawn(),4,'attacker joins')
    victim.call_method('BeginLife',(0.,))
    victim.call_method('AddContact',(a,2.9))
    victim.call_method('AddContact',(prop(seat,'player_state'),3.))
    G.remove_player(seat,True)
    await wait(lambda:len(roster(server))==3,4,'attacker leaves')
    victim.call_method('SelectContact',(3.38,3.))
    assert prop(victim,'LastBumper')==controller


async def cutoff(server,client):
    trace.append('FORCED final history brackets through the 60 s cutoff')
    gm=G.get_game_mode(server)
    end=prop(gm,'Finale')
    b=local(server)
    gm.call_method('DevPoints',(prop(b,'player_state'),10))
    b.set_actor_location(V(0,0,1920),False,True)
    b.call_method('BeginLife',(end-.2,))
    b.call_method('Remember',(V(0,0,1910),end-.1))
    b.call_method('Remember',(V(0,0,(1890,1900,1901)[case]),end))
    gm.call_method('JudgeAt',(end-.1,))
    assert prop(b,'SampleOK') and not prop(b,'bSinking')
    gm.call_method('JudgeAt',(end,))
    assert prop(b,'SampleOK') and prop(b,'bSinking')==(case!=2)
    if case!=2: assert abs(prop(b,'CrossedAt')-(end-(.05 if case==0 else 0)))<.002
    gm.call_method('FinishMinigame')
    await results(server)
    assert all(scores(w)[pid(b)]==(10 if case==2 else 5) for w in worlds())


async def ride(server,client):
    trace.append('FORCED client fall. Real boost input at 0.1 s before replacement and immediately on release')
    gm=G.get_game_mode(server)
    body=local(client)
    auth=replica(server,pid(body))
    control=pc(client)
    authority=auth.get_controller()
    if case==2:
        await key(client,'LeftShift')
        await wait(lambda:prop(authority,'LastBoostTime')>0,1.5,'prior boost')
    initial=prop(control,'BoostReadyAt')
    before=prop(authority,'LastBoostTime')
    gm.call_method('PlayerFell',(auth,))
    await wait(lambda:prop(body,'bSinking') and prop(control,'HeldBoost'),2,'ride')
    assert not control.call_method('CanUseBoost',(body,)) and not authority.call_method('CanUseBoost',(auth,))
    if initial>G.get_time_seconds(client):assert prop(control,'BoostReadyAt')==initial
    await wait(lambda:G.get_time_seconds(server)>=prop(auth,'BackAt')-.10,4,'just before landing')
    deadline=prop(control,'BoostReadyAt')
    if case!=1:await key(client,'LeftShift',.04)
    assert prop(control,'BoostReadyAt')==deadline and prop(authority,'LastBoostTime')==before
    await wait(lambda:local(client) and local(client)!=body and not prop(control,'HeldBoost'),2,'new pawn released')
    if prop(control,'bCanBoost'):
        await key(client,'LeftShift')
        await wait(lambda:prop(authority,'LastBoostTime')>before,2,'first post-flight boost')
    else:assert prop(control,'BoostReadyAt')==initial and initial>G.get_time_seconds(client)


async def order(server,client):
    assert count==3 and G.get_num_local_player_controllers(client)==2
    trace.append('FORCED points and finish, real shared roll-off')
    gm,gs=G.get_game_mode(server),state(server)
    seats=[prop(replica(server,pid(G.get_player_pawn(client,j))),'player_state') for j in range(2)]
    seats.append(prop(local(server),'player_state'))
    for p,n in zip(seats,[12,12,9]):gm.call_method('DevPoints',(p,n))
    gm.call_method('FinishMinigame')
    await results(server)
    before=roster(server)
    assert [before[prop(p,'BallIndex')][1] for p in seats]==[1,1,3]
    def check_rows(expected):
        for seat,rank in enumerate(expected[:2]):
            panel=prop(G.get_player_controller(client,seat),'MeltPanel')
            labels=prop(panel,'LeftLines').splitlines()
            assert [int(l.split('.')[0]) for l in labels]==sorted(expected),labels
            assert [l.split('.')[0] for l in labels if 'YOU' in l]==[str(rank)],labels
    await asyncio.sleep(.3)
    indices=[prop(p,'BallIndex') for p in prop(gs,'FinalOrder')]
    assert all(1<=prop(p,'RollFace')<=6 for p in seats[:2])
    check_rows([indices.index(prop(p,'BallIndex'))+1 for p in seats])
    await shot(client,'ordered')
    assert all(roster(w)==before for w in worlds())
    trace.append(('shared places unchanged',before,'display order',indices))


async def winner(server,client):
    trace.append('FORCED result, cases host/remote/tie/remote in shaft')
    gm=G.get_game_mode(server)
    bodies=[local(server),replica(server,pid(local(client)))]
    if case==3:
        place(client,V(0,0,1840),0)
        gm.call_method('PlayerFell',(bodies[1],))
        await wait(lambda:prop(bodies[1],'bSinking'),2,'in flight')
    totals=[(12,9),(9,12),(12,12),(9,12)][case]
    for b,total in zip(bodies,totals):gm.call_method('DevPoints',(prop(b,'player_state'),total))
    old=[prop(prop(b,'player_state'),'RoundWins') for b in bodies]
    poses=[owner_point(b) for b in bodies]
    gm.call_method('FinishMinigame')
    for j,b in enumerate(bodies):
        assert math.dist(poses[j],owner_point(b))<1
        assert prop(prop(b,'player_state'),'RoundWins')==old[j]+int(totals[j]>totals[1-j])
    await results(server,{pid(b):n for b,n in zip(bodies,totals)})
    if case==2:assert sum(prop(prop(b,'player_state'),'RoundWins') for b in bodies)==sum(old)+1
    for w in worlds():
        target_ball=prop(state(w),'WinnerBall')
        if case==2:assert target_ball and pid(target_ball)==prop(prop(state(w),'FinalOrder')[0],'BallIndex')
        else:assert pid(target_ball)==pid(bodies[totals.index(max(totals))])


async def contact_probe(server,client):
    assert count==(3 if mode in ('duel','pincer') else 2)
    trace.append(('FORCED starts. Movement and shared collision only',mode,case))
    windows=[server]+[w for w in worlds() if w!=server]
    if case%2:windows.reverse()
    target=windows[0]
    attackers=windows[1:]
    ids=[pid(local(w)) for w in windows]
    actors_by_id={i:replica(server,i) for i in ids}
    place(target,V(1500 if mode=='pincer' else 820,0,2027),0)
    for j,w in enumerate(attackers):
        if mode=='pincer':start=V(1500,(-360 if j==0 else 360)*(-1 if case%2 else 1),2027)
        elif mode=='outward':start=V(460,0,2027)
        elif mode=='clear':start=V(1180,350,2027)
        else:start=V(1170+(70 if case>=2 and j else 0),(190 if j else -190)*(-1 if case%2 else 1),2027)
        place(w,start,180)
    old={i:prop(a,'LastBounceTime') for i,a in actors_by_id.items()}
    history=[]
    touched=set()
    begin=G.get_time_seconds(server)
    while G.get_time_seconds(server)-begin<1.6:
        t=G.get_time_seconds(server)-begin
        target_pos=owner_point(local(target))
        if mode=='pincer' and not touched:
            # Separate forced fixture. Cancel the measured current equally on all
            # three local owners. Use straight, opposing paths without chasing.
            for w in windows:
                local(w).add_movement_input(prop(pc(w),'PullVector'),-1.)
        for j,w in enumerate(attackers):
            pos=owner_point(local(w))
            delta=(target_pos[0]-pos[0],target_pos[1]-pos[1])
            if mode=='pincer':delta=(0.,(145 if j==0 else -145)*(-1 if case%2 else 1))
            if mode=='clear': delta=(-145.,0.)
            if case>=2 and j and t<.07:continue
            if ids[j+1] not in touched:steer(local(w),delta)
        frame=[]
        for i,a in actors_by_id.items():
            if prop(a,'LastBounceTime')>old[i]:touched.add(i)
            frame.append([i,owner_point(a),prop(a,'LastBounceTime'),prop(a,'LastLaunch'),prop(a,'LastBumpAt'),speed(a)])
        history.append([t,frame])
        await asyncio.sleep(.01)
    (folder/'contacts.json').write_text(json.dumps(history))
    victim=actors_by_id[ids[0]]
    pending={i:list(prop(a,'LchIds')) for i,a in actors_by_id.items()}
    trace.append(('queued at contact window end',pending))
    if any(pending.values()):
        await wait(lambda:all(not prop(a,'LchIds') for a in actors_by_id.values()),1.2,'launch ACK drain')
    evidence={}
    for w,i in zip(windows,ids):
        a=actors_by_id[i]
        remote=local(w)
        data={k:prop(a,k) for k in ('LchNextId','LchAcks','LchTimeouts','LchLegacy','LchHeldFrames','HookMax','LaunchCount','Refused')}
        data.update(ownerLaunches=prop(remote,'LaunchCount'),applied=prop(remote,'LchLastApplied'))
        evidence[i]=data
    trace.append(('launch reconciliation',evidence))
    for i,data in evidence.items():
        assert data['LchLegacy']==0 and data['LchTimeouts']==0,data
        assert data['ownerLaunches']==data['LaunchCount'],data
        if actors_by_id[i]!=local(server):
            assert data['LchNextId']==data['LchAcks']==data['applied']==data['LaunchCount'],data
    trace.append(('physical victim then attackers, touched, accepted stamps',ids,sorted(touched),list(prop(victim,'ContactTimes'))))
    if mode=='clear':
        assert not touched and not prop(victim,'ContactTimes')
        return
    assert ids[0] in touched and touched.intersection(ids[1:])
    assert len(prop(victim,'ContactTimes'))>0
    if mode=='outward':
        assert max(math.hypot(*sample[1][0][1][:2]) for sample in history)>830
    if mode in ('duel','pincer'):
        # Both attackers must have approached the victim, even if cooldown selected only one.
        minima=[min(math.dist(frame[0][1],frame[j][1]) for t,frame in history) for j in (1,2)]
        trace.append(('closest server approaches cm',minima))
        assert max(minima)<105,minima
        if prop(victim,'bSinking'):assert prop(victim,'Credited') in ids[1:]
        assert prop(victim,'HookMax')>=2,('only one contact reached hook',evidence)
        assert set(prop(p,'BallIndex') for p in prop(victim,'ContactStates') if p)==set(ids[1:])


async def ram(server,client):
    trace.append('FORCED aligned start. Attacker rolls inward with ordinary movement to attempt a real bump.')
    gm=G.get_game_mode(server)
    if case==1: server_driver,target_driver=client,server
    else:server_driver,target_driver=server,client
    cid,hid=pid(local(target_driver)),pid(local(server_driver))
    trace.append(('attack and victim by machine',server_driver.get_name(),target_driver.get_name()))
    place(target_driver,V(600,0,2027),180)
    place(server_driver,V(940,0,2027),180)
    victim=replica(server,cid)
    old=prop(victim,'LastBounceTime')
    until=time.monotonic()+6
    while time.monotonic()<until and prop(victim,'LastBounceTime')==old:
        p=local(server_driver).get_actor_location()
        v=replica(server_driver,cid).get_actor_location()
        steer(local(server_driver),(v.x-p.x,v.y-p.y))
        await asyncio.sleep(.01)
    assert prop(victim,'LastBounceTime')>old
    assert len(prop(victim,'ContactTimes'))>0
    await wait(lambda:prop(victim,'bSinking'),3.2,'bumped victim sank')
    assert prop(victim,'Credited')==hid and prop(victim,'LostPoints')<=5
    trace.append(('actual ram initiator, victim',hid,cid))
    await wait(lambda:all(prop(replica(w,cid),'bSinking') for w in worlds()),1.4,'sink on peers')
    await wait(lambda:prop(pc(server_driver),'ToastCount')>=1,1.5,'attacker toast')
    await shot(server,'credit')
    gm.call_method('FinishMinigame')
    await results(server)


async def lazy(server,client):
    trace.append(('lazy strategy',('idle','wall','wander','held boost')[case]))
    assert count==3
    cid=pid(local(client))
    before=prop(replica(server,cid).get_controller(),'LastBoostTime')
    press=asyncio.create_task(key(client,'LeftShift',60)) if case==3 else None
    deadline=time.monotonic()+180
    while prop(state(server),'Phase')==1:
        assert time.monotonic()<deadline
        for w in worlds():
            b=local(w)
            if not b or prop(b,'bSinking'): continue
            p=b.get_actor_location()
            if w==client:
                if case==1: steer(b,(p.x,p.y))
                if case==2:
                    angle=math.floor(G.get_time_seconds(server)*.75)*2.34
                    steer(b,(150*math.cos(angle),150*math.sin(angle)))
            else:
                angle=math.atan2(p.y,p.x)+.21
                steer(b,(425*math.cos(angle)-p.x,425*math.sin(angle)-p.y))
        await asyncio.sleep(.015)
    if press: await press
    await results(server)
    if case==3: assert prop(replica(server,cid).get_controller(),'LastBoostTime')>before
    assert roster(server)[cid][1]==count


async def play():
    server=host()
    client=min((w for w in worlds() if w!=server),key=lambda w:G.get_num_local_player_controllers(w))
    gm,gs=G.get_game_mode(server),state(server)
    assert gm.get_class().get_name()=="BP_MG_Meltdown_GM_C"
    command("NetEmulation.PktLag %d"%lag)
    command("p.NetShowCorrections 1")
    u.SystemLibrary.execute_console_command(server,"Log LogNetPlayerMovement VeryVerbose")
    trace.append(('one way ms',lag,'forced dev release, close lobby if needed',mode))
    gm.call_method('DevRelease')
    if prop(gs,'LobbyOpen'): gm.call_method('StartMatch')
    await asyncio.sleep(.55)
    if mode=='roster':
        assert prop(gs,'Phase')==0
        seat=G.create_player(server,-1,True)
        await wait(lambda:all(len(roster(w))==count+1 for w in worlds()),5,'countdown join')
        places=[xy(replica(server,i)) for i in roster(server)]
        assert len(set(places))==count+1
        assert all(abs(math.hypot(x,y)-1700)<3 and abs(z-2027)<4 for x,y,z in places)
        G.remove_player(seat,True)
        await wait(lambda:all(len(roster(w))==count for w in worlds()),4,'countdown leave')
        trace.append(('FORCED local countdown churn',places))
    if mode in chases or (mode in ('round','capture51','stall51') and count==2):
        assert count==2 and prop(gs,'Phase')==0
        pair=[replica(server,pid(local(w))) for w in (server,client)]
        for j,b in enumerate(pair):
            gm.call_method('DevSeat',(b,(case+j)%2,((case>>1)+j)%2))
        trace.append(('FORCED matched opposite starts',case))
    else: await shot(client,'brief')
    if mode not in (*chases,*passive,'roster','lazy','rematch') and prop(gs,'Phase')==0:
        trace.append('FORCED StartRound')
        gm.call_method('StartRound')
    # A replacement can be possessed a net update before its PlayerState arrives.
    await wait(lambda:all(prop(state(w),'Phase')==1 and len(roster(w))==count and local(w)
                          and prop(local(w),'player_state') for w in worlds()),40,'go')
    trace.append(('local machine ids',[(w.get_path_name(),pid(local(w))) for w in worlds()]))
    if lag:
        remote=replica(server,pid(local(client)))
        await wait(lambda:prop(remote,'player_state').get_ping_in_milliseconds()>=lag*1.4,6,'actual one-way latency')
        trace.append(('measured remote RTT ms',prop(remote,'player_state').get_ping_in_milliseconds()))
    assert prop(gm,'GeometryOK') and prop(gm,'bUseBumpContactHook')
    assert prop(gs,'PlayersAtStart')==count
    await wait(lambda:all(prop(state(w),'ReadyAt')>0 and not prop(pc(w),'HeldBoost') for w in worlds()),3,'synchronised release')
    if mode in chases:return await mirror(server,client)
    if mode=='lazy': return await lazy(server,client)
    await asyncio.sleep(.5)
    assert all(math.isclose(prop(state(w),'ViewScale'),1.2 if count>=9 else 1.1,abs_tol=.001) for w in worlds())
    assert len(actors(server,'Ball'))==count and len(actors(server,'Swirl'))==1
    if mode=='order':await shot(client,'diagnostic')
    check_huds(count)
    if mode in passive: return await whole_round(server,client)
    if mode=='moves': return await movement(server,client)
    if mode=='ram': return await ram(server,client)
    if mode in ('duel','clear','outward','pincer'):return await contact_probe(server,client)
    if mode=='cutoff':return await cutoff(server,client)
    if mode=='history':return await contact_history(server,client)
    if mode=='ride':return await ride(server,client)
    if mode=='order':return await order(server,client)
    if mode=='winner':return await winner(server,client)
    if mode=='aim':return await aim(server,client)
    if mode=='landing':return await landing(server,client)
    if mode=='bands': return await forced_bands(server,client)
    if mode=='falls': return await forced_falls(server,client)
    if mode=='roster':
        assert count==3
        seat=G.create_player(server,-1,True)
        new=G.get_player_pawn(server,1)
        new_id=pid(new)
        assert not prop(new,'Frozen') and abs(math.hypot(*xy(new)[:2])-1700)<5
        assert scores(server)[new_id]==0 and not prop(new,'bSinking')
        await wait(lambda:all(len(roster(w))==4 for w in worlds()),5,'join')
        await asyncio.sleep(.6)
        check_huds(4)
        assert prop(gs,'PlayersAtStart')==count
        gm.call_method('PlayerFell',(new,))
        await wait(lambda:all(actors(w,'Ember') for w in worlds()),3,'ember')
        G.remove_player(seat,True)
        await wait(lambda:all(len(roster(w))==count and not actors(w,'Ember') for w in worlds()),4,'leave')
        await asyncio.sleep(.6)
        check_huds(count)
        trace.append(('FORCED join and disconnect during flight',new_id))
        return
    if mode in ('showdown','board','lobby','dev'):
        await shot(client,mode+'Play')
        hid,cid=[pid(local(w)) for w in (server,client)]
        trace.append('FORCED menu handlers, board opening/turn skip if applicable, board tie or client winner and finish')
        for i in (hid,cid):
            gm.call_method('DevPoints',(prop(replica(server,i),'player_state'),17 if i==cid or mode=='board' else 9))
        gm.call_method('FinishMinigame')
        ranked=await results(server,{hid:17 if mode=='board' else 9,cid:17})
        if mode=='showdown':
            assert prop(prop(local(server),'player_state'),'MatchPoints')==7
            assert prop(prop(local(client),'player_state'),'MatchPoints')==10
        if mode=='board':
            await asyncio.sleep(.35)
            await shot(client,'boardOrder')
            await wait(lambda:len(worlds())==2 and all('Board_' in w.get_name() and state(w) for w in worlds()),45,'return')
            await asyncio.sleep(3)
            orders=[(prop(state(w),'BoardRound'),[prop(p,'BallIndex') for p in prop(state(w),'Order')]) for w in worlds()]
            assert orders==[(2,ranked)]*2,orders
            trace.append(('turn order',orders))
            for slot,seat in enumerate(ranked):
                await wait(lambda:all(prop(state(w),'Stage')==1 and prop(state(w),'TurnPlayer') for w in worlds()),15,'next roller')
                turns=[(prop(prop(state(w),'TurnPlayer'),'BallIndex'),prop(state(w),'BonusSides')) for w in worlds()]
                assert turns==[(seat,6 if slot==0 else 0)]*2,turns
                board_mode=G.get_game_mode(host())
                board_mode.call_method('RequestRoll',(prop(state(host()),'TurnPlayer'),))
                await wait(lambda:all(prop(state(w),'Stage')==11 for w in worlds()),4,'board roll')
                dice=[(prop(state(w),'Dice'),prop(state(w),'BonusFace')) for w in worlds()]
                trace.append(('FORCED roll request and movement skip, real board die',turns,dice))
                assert dice[0]==dice[1] and 1<=dice[0][0]<=6
                assert (1<=dice[0][1]<=6 if slot==0 else dice[0][1]==0)
                if slot==0:
                    board_mode.call_method('ClearTurnTimers')
                    board_mode.call_method('EndTurn')
        if mode=='lobby':
            await wait(lambda:len(worlds())==2 and all(w.get_name().endswith('Lobby') for w in worlds()),45,'lobby return')
        return
    assert mode in ('rematch','split','crowd','short')
    trace.append('FORCED clock to 10 seconds')
    while prop(gs,'TimeLeft')>10: prop(gm,'Timer').call_method('ClockStep')
    await wait(lambda:all(prop(state(w),'Wide') and prop(pc(w),'bIntense') for w in worlds()),3,'skip to wide')
    await asyncio.sleep(2.2)
    await shot(client if mode=='split' else server,'split')
    await shot(client,'play')
    if count>=6:
        await overview(client,'crowd')
        await wait(lambda:prop(gm,'PaymentNo')>=4,6,'crowd payments')
        check_huds(count)
    prior=prop(gs,'RoundNumber')
    await wait(lambda:prop(gs,'Phase')==2,20,'round expiry')
    await results(server)
    await asyncio.sleep(1.5)
    await shot(client,'results')
    if mode in ('split','crowd'):
        for w in worlds():
            if G.get_num_local_player_controllers(w)<2:continue
            if w==server and not prop(prop(pc(w),'MeltPanel'),'NextList'):continue
            for j in range(G.get_num_local_player_controllers(w)):
                panel=prop(G.get_player_controller(w,j),'MeltPanel')
                labels=(prop(panel,'LeftLines')+'\n'+prop(panel,'RightLines')).splitlines()
                ranks=[int(l.split('.')[0]) for l in labels if l and not l.startswith('WAIT')]
                ordered=prop(state(w),'FinalOrder')
                expected=sorted(row[1] for row in roster(w).values() if row[1]>0)
                if ordered:
                    assert len(ordered)==len(expected)
                    expected=list(range(1,len(ordered)+1))
                assert ranks==expected
                assert sum('YOU' in l for l in labels)==1
    if mode=='rematch':
        await wait(lambda:prop(gs,'RoundNumber')>prior,22,'free play restart')
        gm.call_method('DevRelease')
        await wait(lambda:all(prop(state(w),'Phase')==1 for w in worlds()),22,'second go')
        assert all(len(actors(w,'Ball'))==count and not actors(w,'Ember') and len(actors(w,'Swirl'))==1 for w in worlds())
        assert all(not prop(state(w),'Wide') and not prop(pc(w),'bIntense') and sum(scores(w).values())==0 for w in worlds())
        await wait(lambda:all(list(scores(w).values())==[1]*count for w in worlds()),3,'one payment per seat')
        check_huds(count)
        trace.append('FORCED second clock to 10 seconds')
        while prop(gs,'TimeLeft')>10: prop(gm,'Timer').call_method('ClockStep')
        await wait(lambda:prop(gs,'Phase')==2,20,'second finish')
        await results(server)


async def run():
    global session
    origin="/Game/BallMania/Lobby/Lobby" if mode in ("dev","lobby","showdown","board") else target
    assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
    assert 2<=count<=12
    settings=u.get_default_object(u.LevelEditorPlaySettings)
    opts=dict(play_number_of_clients=windows,play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
              run_under_one_process=True,client_window_width=1440 if mode=="split" else (1280 if windows<=3 else 768),
              client_window_height=810 if mode=="split" else (718 if windows<=3 else 432))
    if count>7: opts.update(client_window_width=768,client_window_height=432)
    original={k:prop(settings,k) for k in opts}
    log=log_file()
    start=log.stat().st_size
    requested=False
    try:
        for k,v in opts.items(): settings.set_editor_property(k,v)
        assert not worlds() and editor.get_editor_world().get_path_name().split('.')[0]==origin
        original_world=editor.get_editor_world()
        source=original_world.get_path_name()
        assert 2<=windows<=4
        owned=[]
        L.editor_request_begin_play()
        requested=True
        trace.append(('requested PIE',source,windows))
        def started():
            for w in worlds():
                gi=G.get_game_instance(w)
                if gi and gi not in owned and w.get_path_name().split('/UEDPIE_')[0]==origin.rsplit('/',1)[0] and w.get_name()==origin.split('/')[-1]:
                    owned.append(gi)
            return len(worlds())==windows and len(owned)==windows and all(G.get_game_instance(w) in owned for w in worlds())
        await wait(started,40,"PIE")
        session=(source,tuple(owned),original_world,str(folder))
        trace.append(('owned',[(w.get_path_name(),G.get_game_instance(w).get_path_name()) for w in worlds()]))
        assert len(owned)==windows and all(G.get_game_instance(w) in owned for w in worlds())
        await wait(lambda:all(w.get_name().endswith(origin.split("/")[-1]) for w in worlds()),20,"client maps")
        await wait(lambda:all(local(w) and state(w) for w in worlds()),20,"possession")
        await asyncio.sleep(.35)
        machines=[host()]+[w for w in worlds() if w!=host()]
        if mode in ('order','split'):machines.reverse()
        for i in range(count-windows):
            G.create_player(machines[i//3],-1,True)
            await asyncio.sleep(.08)
        await wait(lambda:len(roster(host()))==count,7,"all players")
        if origin!=target:
            trace.append("FORCED travel via menu and match handlers")
            await travel()
        errors=await play()
    finally:
        active=list(u.EditorLevelLibrary.get_pie_worlds(False))
        if (requested and session and u.SystemLibrary.is_valid(original_world)
                and original_world.get_path_name()==source and session[3]==str(folder)
                and active and all(G.get_game_instance(w) in session[1] for w in active)):
            if any(G.get_game_mode(w) for w in active):
                u.SystemLibrary.execute_console_command(host(),"Log LogNetPlayerMovement default")
                command("NetEmulation.PktLag 0")
                command("p.NetShowCorrections 0")
            if worlds():
                L.editor_request_end_play()
                trace.append(('ended owned PIE',source))
                await asyncio.sleep(.85)
        if not u.EditorLevelLibrary.get_pie_worlds(False):
            for k,v in original.items(): settings.set_editor_property(k,v)
        with log.open("rb") as f:
            f.seek(start)
            data=f.read()
        stem=mode+str(count)+"-"+str(lag)+"-"+str(case)
        (folder/(stem+".log")).write_bytes(data)
        trace.append(("runtime errors",data.count(b"Blueprint Runtime Error"),"PIE errors",data.count(b"PIE: Error:"),"all corrections incl. fixtures",data.count(b"Server: Error for"),"ignored",data.count(b"is set to ignore error checks")))
        (folder/(stem+".txt")).write_text(repr(trace))
    assert b"Blueprint Runtime Error" not in data
    assert b"PIE: Error:" not in data
    assert not errors,trace
    (folder/"scenario-ok").write_text(time.ctime())
    return str(trace)


await run()

