"""Red Rag Rodeo: boost steals and the bull's aim (playtest fix, 24 December 2026). Rodeo map open, PIE stopped, two windows.
Send with  bash Saved/playtest24/red-rag-rodeo/go.sh Tools/mp_test/red_rag_steal_bull.py "PART=1;ROLE='client';RRR_LAG=150"
PART 1  ROLE = the thief. Real boosts at a still or fleeing holder from many gaps. Every real touch up to 0.8 s after the boost steals, none after.
PART 2  ROLE = the holder. Real charges at 5, 8 and 11 m while the holder rolls straight on, dodges 0.3 s after the lane goes red, or stands still.
PART 3  ROLE = the thief. Immunity after a steal, no steal by rolling, warning for a thief who takes the rag late in the paw (given and really stolen), a boost pressed as the rag arrives.
Each part takes about a minute. 'failed' must be empty. LAG is one way. On the build before 24 December most of part 1 and 2 fails: that is the fault being fixed."""
exec(open('G:/Documents/Projects/BallMania/Saved/new_games/red-rag-rodeo/opus-review/base.py',encoding='utf8').read())
import traceback
PART=globals().get('PART',1);ROLE=globals().get('ROLE','client');LINE=-250.;out=[];rows=[];info={}
W0,SOFT=.8,.08                                    # the window, and how close to its edge a touch may be before it proves nothing
wait=lambda t:asyncio.sleep(t+RRR_LAG/250.)
hd=lambda i=0:gp(rags()[i],'Holder')
def check(t,ok,**k):out.append(dict(test=t,ok=bool(ok),**k))
def flat(a,b):return math.hypot(a.x-b.x,a.y-b.y)
async def ready(b):await until(lambda:now()-gp(b,'BoostHitUntil')+.45>2.75,8)
async def ungored(b):await until(lambda:gp(b,'GoredUntil')==0,8);await wait(.2)
def fair():                                       # nobody immune
    for q in chars(srv(),'BP_RRR_Ball'):gm().call_method('DevRules',(2,q,0.))
async def part1():
    a,b=copy_of(srv(),mypawn(TW)),copy_of(srv(),mypawn(VW));pc=a.get_controller();hits=[];seen=[];press=[]
    a.capsule_component.on_component_hit.add_callable(lambda c,o,oc,i,h:hits.append(now()) if o==b else None)
    if ROLE!='host':mypawn(TW).capsule_component.on_component_hit.add_callable(lambda c,o,oc,i,h:seen.append(now()) if o==copy_of(TW,b) else None)
    for mode,gap in [('still',g) for g in(300,480,600,680,780,1000)]+[('flee',g) for g in(170,220,260,290)]:
        drop();park();fair();gm().call_method('SetHolder',(rags()[0],b));x=-700 if mode=='still' else -450
        place(TW,x,LINE,0);place(VW,x+gap,LINE,0);await wait(.45);await ready(a);del hits[:];del seen[:]
        L0=gp(pc,'BoostEndTime');own=mypawn(TW)
        if mode=='flee':kick(VW,['W'],2.3);kick(TW,['W'],2.);await asyncio.sleep(.75)
        else:kick(TW,['W'],1.6);await asyncio.sleep(.05)
        kick(TW,['LeftShift'],.12);t=time.monotonic();LN=got=fast=None
        while time.monotonic()-t<1.5+RRR_LAG/200.:
            e=gp(pc,'BoostEndTime')
            if e>0 and abs(e-L0)>.01 and LN is None:LN=e-gp(pc,'BoostCarry')
            if fast is None and own.get_velocity().length()>900:fast=time.monotonic()-t
            if got is None and hd()==a:got=now()
            await asyncio.sleep(0)
        ow=gp(a,'BmpAge') if ROLE!='host' else 0.
        ages=sorted([h-LN for h in hits if LN]+[h+ow-LN for h in seen if LN]);first=ages[0] if ages else None
        rows.append(dict(mode=mode,gap=gap,touch=None if first is None else round(first,2),stole=got is not None,fast=fast and round(fast,2)))
        if fast:press.append(fast)
    ok=[r for r in rows if r['touch'] is not None and r['touch']<=W0-SOFT];late=[r for r in rows if r['touch'] is not None and r['touch']>=W0+SOFT]
    check('every touch inside the window steals',ok and all(r['stole'] for r in ok),n=len(ok));check('some of them come after the old 0.45 s',any(r['touch']>.5 for r in ok))
    check('no touch after the window steals',not any(r['stole'] for r in late),n=len(late));check('no steal without a touch',not any(r['stole'] and r['touch'] is None for r in rows))
    check('the boost answers at once',press and sorted(press)[len(press)//2]<.2,median=press and round(sorted(press)[len(press)//2],2))
async def part2():
    me=mypawn(TW);b=copy_of(srv(),me);bl=bulls()[0];gm().set_editor_property('PawSeconds',.8);bx,sy=-250.,150.
    drop();gm().call_method('SetHolder',(rags()[0],b));place(VW,-900,900,0)
    for how in('straight','dodge','stand'):
        for d in(500,800,1100):
            await ungored(b);sx=bx if how=='stand' else -700.
            if hd()!=b:drop();gm().call_method('SetHolder',(rags()[0],b))
            fair();putbull(bl,bx,sy-d,99.);place(TW,sx,sy,0);await wait(1.2)
            if how!='stand':kick(TW,['W'],3.)
            putbull(bl,bx,sy-d);away=None;red=None;hit=False;mine=lambda:gp(gs(TW),'Bulls')[0];t=time.monotonic();lock=None
            while time.monotonic()-t<3.6+RRR_LAG/250.:
                if gp(bl,'Phase')==3 and lock is None:lock=(gp(bl,'LockDuration'),flat(gp(bl,'From'),b.get_actor_location()),b.get_velocity().length(),gp(b,'BmpAge'))
                if red is None and gp(mine(),'Phase')==3:red=time.monotonic()
                if how=='dodge' and red and away is None and time.monotonic()-red>.3:
                    f,e,p,w=gp(mine(),'From'),gp(mine(),'Destination'),me.get_actor_location(),me.get_velocity();n=max(1.,math.hypot(e.x-f.x,e.y-f.y));dx,dy=(e.x-f.x)/n,(e.y-f.y)/n
                    lat=-(p.x-f.x)*dy+(p.y-f.y)*dx;s=lat if abs(lat)>25 else -w.x*dy+w.y*dx;s=1 if s>=0 else -1;away=math.degrees(math.atan2(s*dx,-s*dy));look(TW,away)
                if gp(b,'GoredUntil')>0:hit=True
                if lock and gp(bl,'Phase') in(5,6):break
                await asyncio.sleep(0)
            putbull(bl,bx,sy-d,99.)
            rows.append(dict(how=how,placed=d,hit=hit,at_lock=lock and [round(q,2) for q in lock]));await asyncio.sleep(max(0.,3.1-(time.monotonic()-t)) if how!='stand' else 0.)
    n=lambda h:sum(r['hit'] for r in rows if r['how']==h)
    check('standing still is always hit',n('stand')==3,hits=n('stand'));check('rolling straight on is hit at least twice in three',n('straight')>=2,hits=n('straight'));check('a dodge 0.3 s after red is never hit',n('dodge')==0,hits=n('dodge'))
    L=[r['at_lock'] for r in rows if r['at_lock']];check('every charge locked',len(L)==9,n=len(L))
    check('the red time is 0.4 s plus the holder\'s lag, 0.6 at most',all(abs(q[0]-.4-min(.2,q[3]))<.05 for q in L),seen=[(q[0],q[3]) for q in L][:3])
async def part3():
    a,b=copy_of(srv(),mypawn(TW)),copy_of(srv(),mypawn(VW));bl=bulls()[0]
    async def setup(gap=300):drop();fair();gm().call_method('SetHolder',(rags()[0],b));place(TW,-80,LINE,0);place(VW,-80+gap,LINE,0);await wait(.45)
    # no steal by rolling
    await setup();kick(TW,['W'],1.2);near=999.;t=time.monotonic()
    while time.monotonic()-t<1.4+RRR_LAG/250.:near=min(near,flat(a.get_actor_location(),b.get_actor_location()));await asyncio.sleep(0)
    check('rolling into the holder takes nothing',hd()==b and near<75,closest=round(near))
    # a real steal, then how long the thief is safe
    for n in range(3):
        await setup();await ready(a);kick(TW,['W'],.6);await asyncio.sleep(.1);kick(TW,['LeftShift'],.12);t=time.monotonic();at=None
        while time.monotonic()-t<1.3+RRR_LAG/200.:
            if hd()==a:at=now();safe=gp(a,'StealImmuneUntil');break
            await asyncio.sleep(0)
        if at:break
    check('a boost steals, and the thief is safe for 2.5 s',at and 2.25<=safe-at<=2.55,safe_for=at and round(safe-at,2),tries=n+1)
    # a rag taken late in the paw
    drop();fair();gm().call_method('SetHolder',(rags()[0],b));place(VW,300,150,0);place(TW,-300,150,0);await wait(1.2);putbull(bl,0,-900)
    await until(lambda:gp(bl,'Phase')==2,3);await asyncio.sleep(1.45);gm().call_method('SetHolder',(rags()[0],a));s=now();await until(lambda:gp(bl,'Phase')==3,4);l=now();park_=putbull(bl,0,-900,99.)
    check('a new holder gets 1.2 s before red',1.15<=l-s<=1.4,warned=round(l-s,2))
    # the same with a real steal: how long the thief itself sees orange. The host dates the steal at the touch, up to 0.2 s back
    for n in range(5):
        await ungored(a);await setup();await ready(a);putbull(bl,0,-900);await until(lambda:gp(bl,'Phase')==2,4);await asyncio.sleep(.95-RRR_LAG/400.);me=mypawn(TW);mb=gp(gs(TW),'Bulls')[0]
        kick(TW,['W'],.6);await asyncio.sleep(.05);kick(TW,['LeftShift'],.12);t=time.monotonic();got=seen=red=hostred=None;inpaw=False
        while time.monotonic()-t<3.2+RRR_LAG/200.:
            if got is None and hd()==a:got=now();inpaw=gp(bl,'Phase')==2;dated=gp(rags()[0],'HeldSince')
            if seen is None and gp(me,'RagIndex')==0:seen=time.monotonic()
            if got and hostred is None and gp(bl,'Phase')==3:hostred=now()
            if seen and red is None and gp(mb,'Phase')==3:red=time.monotonic()
            if red and hostred:break
            await asyncio.sleep(0)
        putbull(bl,0,-900,99.)
        if got and inpaw and red:break
    good=got and inpaw and red and hostred
    check('after a real steal the thief sees at least 0.95 s of orange',good and red-seen>=.95,own_screen=good and round(red-seen,2),host=good and round(hostred-got,2),dated_back=good and round(got-dated,2),tries=n+1)
    # boost pressed in the instant the rag arrives: the host refuses it. How far is the ball pulled?
    await ungored(a);drop();place(TW,-600,LINE,0);place(VW,900,900,0);await wait(.6);await ready(a);m=mypawn(TW);jump=0.;kick(TW,['W'],.8);await asyncio.sleep(.2);gm().call_method('SetHolder',(rags()[0],a));kick(TW,['LeftShift'],.12)
    p=m.get_actor_location();t=q=time.monotonic()
    while time.monotonic()-t<1.4:
        await asyncio.sleep(0);z=m.get_actor_location();k=time.monotonic();jump=max(jump,flat(z,p)-1300*(k-q));p,q=z,k
    info['refused boost: largest step of the own ball, cm']=round(max(0.,jump));check('the refused boost leaves the host rule alone',gp(a,'RagIndex')==0)
try:
    await begin();assert len(worlds())==2;park();s=srv();c=next(w for w in worlds() if w!=s);TW,VW=(s,c) if ROLE=='host' else (c,s)
    G0=gm();cc=copy_of(srv(),mypawn(c)).get_controller()
    live=dict(StealWindow=gp(G0,'StealWindow'),AimLead=gp(G0,'AimLead'),FreshWarning=gp(G0,'FreshWarning'),LagGrace=gp(G0,'LagGrace'),StealImmune=gp(gp(G0,'Steal'),'StealImmune'),Confirm=float(gp(cc,'bConfirmBoost')),HolderSpeedScale=gp(G0,'HolderSpeedScale'));info['live']=live
    check('the numbers in play',all(live[k]!='ERR' and abs(live[k]-x)<1e-3 for k,x in dict(StealWindow=.8,AimLead=.94,FreshWarning=1.2,LagGrace=.2,StealImmune=2.5,Confirm=0.,HolderSpeedScale=1.05).items()))
    place(TW,-900,-600,0);place(VW,-900,600,0);await wait(.4);mark=log.stat().st_size
    await [part1,part2,part3][PART-1]()
    info['correction lines']=corrections(mark)
except Exception:out.append(dict(test='script',ok=False,error=traceback.format_exc()[-700:]))
finally:
    if worlds():
        for w in worlds():u.SystemLibrary.execute_console_command(w,'p.NetShowCorrections 0')
        stop_pie(2)
{'build':globals().get('BUILD','as saved'),'part':PART,'role':ROLE,'lag':RRR_LAG,'failed':[o for o in out if not o['ok']],'out':out,'info':info,'rows':rows}
