# Verify the board reward card and the same minigame in a non-board showdown.
MODE = 1  # 0 race, 1 jars, -1 non-board showdown
assert not worlds() and u.EditorLevelLibrary.get_editor_world().get_name()=='Lobby'
assert await start_pie(3)
await asyncio.sleep(.8)
gi=u.GameplayStatics.get_game_instance(srv())
gi.call_method('BeginMatch',(4 if MODE >= 0 else 1,6))
if MODE >= 0:
    gi.call_method('StartBoard',('/Game/BallMania/Board/Maps/Board_MagmaFoundry',))
    gi.call_method('SetBoardMode',(MODE,3))
u.SystemLibrary.execute_console_command(srv(),'servertravel /Game/BallMania/Maps/Sumo/Sumo')
for _ in range(300):
    await asyncio.sleep(.1)
    if len(worlds())==3 and all('Sumo' in w.get_name() for w in worlds()):break
await asyncio.sleep(3)
if gsv('Phase')==0:
    gm().call_method('StartMatch')
    gm().call_method('StartRound')
await asyncio.sleep(2)
if gsv('Phase')==1:
    gm().call_method('FinishMinigame')
await asyncio.sleep(2.5)
client=next(w for w in worlds() if w!=srv())
tag='board_reward%d'%MODE if MODE >= 0 else 'showdown_check'
await shot(client,tag,1280)
result=[gsv('MatchType'),gsv('Phase'),[gp(p,'CookiesWon') for p in gsv('player_array')]]
assert gsv('Phase')==2 and gsv('MatchType')==(4 if MODE >= 0 else 1),result
if MODE >= 0:
    hud=gp(u.GameplayStatics.get_player_controller(client,0),'HUD')
    rows=gp(hud,'ResultRows')
    result.append(rows.get_children_count())
    # Keep the three live rows. SortScores hides unused rows 4..12 every frame,
    # so park spacers in those slots and append the other nine fixtures after them.
    spare=[rows.get_child_at(i) for i in range(4,13)]
    for row in spare:
        rows.remove_child(row)
    for i in range(9):
        rows.add_child(u.new_object(u.Spacer,outer=hud))
    for i,row in enumerate(spare,4):
        rows.add_child(row)
        row.call_method('Fill',(i,'WWWWWWWW',u.LinearColor(.4,.8,.3,1.),'Infected at 55 s',1,11,True))
        row.call_method('BoardReward',(i,12,max(1,11-i),False))
        row.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
    hud.force_layout_prepass()
    result.append(str(gp(hud,'ResultPanel').get_desired_size()))
    await asyncio.sleep(.25)
    await shot(client,'board_twelve_rows',1280)
stop_pie()
result
