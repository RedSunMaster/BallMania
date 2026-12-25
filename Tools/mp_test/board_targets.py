PLAYERS=3
MODE=0
trace=[]
async def wait_until(test):
    for _ in range(800):
        if test(): return
        await asyncio.sleep(.04)
    raise AssertionError((trace,gsv('Stage')))
st=u.get_default_object(u.LevelEditorPlaySettings)
sizes={k:gp(st,k) for k in ('new_window_width','new_window_height','client_window_width','client_window_height')}
for k in sizes:
    st.set_editor_property(k, (800 if PLAYERS>5 else 1280) if k.endswith('width') else (450 if PLAYERS>5 else 720))
await start_board_pie(PLAYERS,MODE)
try:
    cl=next(w for w in worlds() if w!=srv())
    set_lag(150,False)
    g=gm()
    g.set_editor_property('RollWait',45.)
    g.set_editor_property('bMinigames',False)
    await wait_until(lambda:gsv('Stage')==13)
    for i,p in enumerate(gsv('Order')):
        g.call_method('DevOpening',(p,6-i%6))
    await wait_until(lambda:gsv('Stage')==1)
    await asyncio.sleep(.6)
    g.call_method('StartPick',(7,))
    await wait_until(lambda:gsv('Stage')==7)        # the die waits at stage 14 first; EventWait presses
    async def take(tag):
        for side,w in [('host',srv()),('client',cl)]:
            await shot(w,'pick%d_%s_%s'%(PLAYERS-1,tag,side),1280)
    await asyncio.sleep(.8)
    await take('air')
    faces=list(gsv('PickBalls'))
    trace.append((faces,list(gp(gs(cl),'PickBalls')),gsv('TargetFace')))
    assert len(set(faces))==min(PLAYERS-1,6) and faces==list(gp(gs(cl),'PickBalls')),trace
    await wait_until(lambda:all(gp(gs(w),'PickResult')>=0 for w in (srv(),cl)))
    await asyncio.sleep(.25)
    await take('land')
    for w in (srv(),cl):
        state=gs(w)
        assert faces[gp(state,'TargetFace')-1]==gp(state,'PickResult')==gp(gp(state,'FocusPS'),'BallIndex')
    await asyncio.sleep(.65)
    await take('banner')
finally:
    stop_pie()
    for k,v in sizes.items(): st.set_editor_property(k,v)
trace
