# Deterministic land/pass and graph tests. Use real server, client, input and replication.
import sys
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir())+"Tools")
import importlib, magma_loop_layout as layout
importlib.reload(layout)
result = []
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(settings,k) for k in ('new_window_width','new_window_height','client_window_width','client_window_height')}
for k in dims:
    settings.set_editor_property(k,1280 if k.endswith('width') else 718)
await start_board_pie(2,1,2,12)
try:
    g=gm()
    g.set_editor_property('bMinigames',False)
    g.set_editor_property('RollWait',65.)
    await roll_for_order()
    SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'JarReview/'

    h=srv()
    c=next(w for w in worlds() if w!=h)
    players={gp(p,'BallIndex'):p for p in gsv('Order')}
    spaces={gp(a,'Index'):a for a in u.GameplayStatics.get_all_actors_of_class(h,u.Actor) if 'BoardSpace' in a.get_class().get_name()}
    def idx(p): return gp(gp(p,'Space'),'Index')
    def owner(w): return players[gp(gp(u.GameplayStatics.get_player_controller(w,0),'player_state'),'BallIndex')]
    def call(name,*args): return g.call_method(name,args)
    async def wait(f,n=240):
        for _ in range(n):
            if f(): return
            await asyncio.sleep(.05)
        raise AssertionError((result,gsv('Stage'),gsv('MovesLeft'),[idx(p) for p in players.values()]))
    async def turn(p):
        for _ in range(2):
            await wait(lambda:gsv('Stage')==1)
            call('ClearTurnTimers')
            if gsv('TurnPlayer')==p: return
            call('EndTurn')
        raise AssertionError('turn')
    async def distances():
        j=gp(gsv('JarSpace'),'Index')
        want=[row[j] for row in layout.DIST]
        assert list(gsv('Distances'))==want,(list(gsv('Distances')),want)
        await wait(lambda:list(gp(gs(c),'Distances'))==want)
        assert all(gp(p,'ToJar')==want[idx(p)] for p in players.values())
        return j
    async def take_fork(w,way):
        # the fork arrows: the highlight starts on the way to the jar; Q swaps it, {jump} goes (real input)
        await wait(lambda:gp(gs(w),'ForkPick')>=0)
        if gp(gs(w),'ForkPick')!=way:
            await key(w,['Q'])
            await wait(lambda:gsv('ForkPick')==way)
        await key(w,['SpaceBar'])
    def move(p,i,n):
        call('ClearTurnTimers')
        call('DevPlace',p,spaces[i])
        call('Forward','',n,'')
        call('BeginMove')
    assert len(spaces)==90 and gsv('Mode')==1 and all(gp(p,'MatchPoints')==5 for p in players.values())
    initial=await distances()
    assert 6<=layout.DIST[0][initial]<=13     # two players: 7 to 12 is ideal, one either side is allowed
    result.append(('initial',initial))
    for w,tag in [(h,'host'),(c,'client')]:
        if w==c: set_lag(75,False)
        p=owner(w)
        await turn(p)
        for n,action in [(1,'open'),(2,'skip'),(2,'auto'),(1,'short')]:
            call('DevPurse',p,8 if action=='short' else 15,0)
            call('DevJar',spaces[4])
            g.set_editor_property('JarWait',1.5 if action=='auto' else 8.)
            move(p,0,n)
            await wait(lambda:gsv('Stage')==9)
            await asyncio.sleep(.38)
            await shot(w,'crater_'+tag+'_'+action,1280)
            if action=='short':
                hud=gp(u.GameplayStatics.get_player_controller(w,0),'BoardHUD')
                assert 'NEED 7 MORE' in str(gp(hud,'PriceText').get_text()).upper()
                await shot(c if w==h else h,'crater_watching_'+tag,1280)
                await key(w,['SpaceBar'])
                await asyncio.sleep(.2)
                assert gsv('Stage')==9
            if action=='open': await key(w,['SpaceBar'])
            if action=='skip':
                await key(w,['Gamepad_DPad_Right'])
                await asyncio.sleep(.2)
                await key(w,['Gamepad_FaceButton_Bottom'])
            await wait(lambda:gsv('Stage')!=9)
            if action=='short':
                assert gp(p,'MatchPoints')==8 and gp(p,'Jars')==0
            bought=action in ('open','auto')
            if bought:
                assert gsv('CookieUntil')>0 and gp(p,'Jars')==0
                await asyncio.sleep(.45)
                assert gp(p,'Jars')==0 and gp(p,'MatchPoints')==15
                for peer in (h,c):
                    assert gp(gp(gs(peer),'Jar'),'InFlight'),(tag,action,peer.get_name())
                if action=='open':
                    await asyncio.sleep(.82)
                    for frame in range(4):
                        await shot(w,'flight_%s_%s'%(tag,frame),1280)
                        await asyncio.sleep(.41)
                await wait(lambda:gsv('CookieUntil')==0)
                await wait(lambda:gp(gp(gs(c),'TurnPlayer'),'Jars')==1)
                # The replicated PS can arrive before this frame's local jar tick.
                await wait(lambda:not gp(gp(gs(c),'Jar'),'InFlight'),4)
                row=gp(gp(u.GameplayStatics.get_player_controller(c,0),'BoardHUD'),'JarRows').get_child_at(list(gsv('Order')).index(p))
                await wait(lambda:str(gp(row,'Total').get_text())=='1',4)
            else:
                assert gsv('CookieUntil')==0
            assert gp(p,'Jars')==int(bought),(action,gp(p,'Jars'))
            if bought:
                assert gp(p,'MatchPoints')==0
                await wait(lambda:gsv('JarSpace')!=spaces[4])
                j=await distances()
                assert layout.SPACES[j]['zone']!='ASH SHORE'
                await asyncio.sleep(1.5)
                await shot(w,'crater_reveal_'+tag,1280)
            await wait(lambda:gsv('Stage')==5)
            assert idx(p)==(4 if n==1 else 5)
            result.append((tag,action,idx(p)))
        call('DevJar',spaces[22])
        move(p,40,2)
        await wait(lambda:gsv('Stage')==4)
        assert gsv('MovesLeft')==1
        await asyncio.sleep(.45)
        assert str(gp(gsv('ForkSpace'),'NextLabel'))=='ASH SHORE'
        await shot(w,'crater_fork_'+tag,1280)
        # the way to the jar is highlighted first, for everyone
        assert gsv('ForkPick') in (0,1)
        await take_fork(w,1 if w==c else 0)
        await wait(lambda:gsv('Stage')!=4)
        await wait(lambda:idx(p)!=1)
        assert idx(p)==(56 if w==c else 2)
        result.append((tag,'fork',idx(p)))
        call('ClearTurnTimers')
        call('EndTurn')
    p=owner(h)
    await turn(p)
    call('DevJar',spaces[22])
    move(p,45,2)
    await wait(lambda:gsv('Stage')==4)
    await asyncio.sleep(.7)
    await shot(h,'crater_fork_longest',1280)
    # the HUD keeps only {jump} GO; the highlight starts on the shorter way (LAVA BRIDGE 16 against CINDER COVE 19)
    line=gp(gp(u.GameplayStatics.get_player_controller(h,0),'BoardHUD'),'Line')
    fork=gsv('ForkSpace')
    best=0 if str(gp(fork,'NextLabel'))=='LAVA BRIDGE' else 1
    assert line=='{jump} GO' and gsv('ForkPick')==best,(line,gsv('ForkPick'),str(gp(fork,'NextLabel')))
    await wait(lambda:gp(gs(c),'ForkPick')==best)
    result.append(('longest',line,best))
    await take_fork(h,0)
    await wait(lambda:idx(p)==47)
    for i in (16,66,48,36,32,68,74):
        move(p,i,1)
        await wait(lambda:gsv('EdgeType')>0)
        await asyncio.sleep(gp(g,'HopDur')*.5)
        await shot(h,'crater_edge_'+str(i),1280)
        await wait(lambda:idx(p)==layout.SPACES[i]['next'])
        result.append(('edge',i,idx(p)))
        call('ClearTurnTimers')
        if i in (32,68,74):
            call('BackMove',p,1)
            call('ClearTurnTimers')
            call('BackStep')
            await asyncio.sleep(.25)
            assert idx(p)==layout.SPACES[i]['next'] and gsv('EdgeType')==0
    move(p,64,1)
    await wait(lambda:idx(p)==1)
    call('ClearTurnTimers')
    call('BackMove',p,1)
    call('ClearTurnTimers')
    call('BackStep')
    await wait(lambda:idx(p)==64)
    result.append(('trail',idx(p)))
    call('DevPurse',p,15,1)
    call('DevJar',spaces[4])
    move(p,0,1)
    await wait(lambda:gsv('Stage')==9)
    call('AutoJar')
    await wait(lambda:gsv('Phase')==2)
    await asyncio.sleep(2)
    await shot(c,'crater_first_two',1280)
    result.append(('win',gp(p,'Jars'),gp(p,'Placement')))
finally:
    set_lag(0,False)
    stop_pie()
    for k,v in dims.items(): settings.set_editor_property(k,v)
result
