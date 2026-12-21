# Exercise all landed rotations on both machines, including the three silver values.
await start_board_pie(2)
try:
    gm().set_editor_property('RollWait',45.)
    await roll_for_order()
    await asyncio.sleep(.6)
    gm().call_method('DoRoll')
    await asyncio.sleep(2.35)
    machines=[srv(),next(w for w in worlds() if w!=srv())]
    dice=[gp(gs(w),'Die') for w in machines]
    for d,w in zip(dice,machines):
        assert gp(d,'Flight')==1.
        d.set_actor_tick_enabled(False)
        u.GameplayStatics.set_global_time_dilation(w,.01)
    for variant in ('normal','silver'):
        for face in range(1,7 if variant=='normal' else 4):
            for side,d,w in zip(('host','client'),dice,machines):
                if variant=='silver':
                    gp(d,'Mesh').set_static_mesh(gp(d,'Silver'))
                d.call_method('Turn',(False,face,0.))
                await asyncio.sleep(.09)
                await shot(w,'face_%s_%s_%d'%(side,variant,face),960)
finally:
    stop_pie()
'OK'
