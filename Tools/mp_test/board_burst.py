# Slow game time for synchronous viewport reads. Log actual game seconds per sample.
import json, math
await start_board_pie(2)
try:
    cl=next(w for w in worlds() if w!=srv())
    machines=[srv(),cl]
    set_lag(150,False)
    gm().set_editor_property('RollWait',45.)
    for _ in range(600):
        if gsv('Stage')==13:
            for i,p in enumerate(gsv('Order')):
                gm().call_method('DevOpening',(p,i+1))
        if gsv('Stage')==1: break
        await asyncio.sleep(.05)
    assert gsv('Stage')==1
    await asyncio.sleep(1)
    dice=[gp(gs(w),'Die') for w in machines]
    for w in machines:
        u.GameplayStatics.set_global_time_dilation(w,.12)
    async def capture(label):
        for i,w in enumerate(machines):
            await shot(w,'burst_%s_%s'%(['host','client'][i],label),640)
    await capture('float')
    gm().call_method('DoRoll')
    samples=[[],[]]
    last=-1
    for frame in range(1000):
        t=gp(gs(),'ThrowAlpha')*2.1
        if t-last>=.026 or last<0:
            last=t
            for i,w in enumerate(machines):
                d=dice[i]
                q=d.get_actor_rotation().quaternion()
                a=[q.x,q.y,q.z,q.w]
                prev=samples[i][-1][2] if samples[i] else a
                angle=math.degrees(2*math.acos(min(1,abs(sum(x*y for x,y in zip(prev,a))))))
                samples[i].append([gp(gs(w),'ThrowAlpha')*2.1,gp(d,'Flight'),a,round(angle,3),gp(gs(w),'Stage'),gp(gs(w),'Dice')])
            if t>1.1 or t<.5 or frame%5==0:
                await capture('%03d'%len(samples[0]))
        if all(gp(d,'Flight')>=1 for d in dice) and gsv('Stage')==2: break
        await asyncio.sleep(.012)
    await capture('land')
    open(SHOTS+'burst.json','w').write(json.dumps(samples))
    assert all(gp(d,'Flight')==1 for d in dice)
finally:
    stop_pie()
[(len(s),s[-1]) for s in samples]
