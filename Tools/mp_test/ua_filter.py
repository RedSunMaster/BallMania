# Up and Away player-count filter (21 December 2026). Run from the Lobby with PIE stopped:
#   python Tools/mp_test/run.py Tools/mp_test/ua_filter.py
# Draws 40 playlist picks with 2 and with 3 expected players, and checks the lobby's chosen
# game is swapped for one that fits when it needs more players than are present.
import json
PLAYERS = 2
assert await start_pie(PLAYERS)
await asyncio.sleep(1.0)
gi = u.GameplayStatics.get_game_instance(srv())
ua = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_UpAndAway')


async def setp(o, name, val):
    try:
        o.set_editor_property(name, val)
        return 'py'
    except Exception:

        v = val if isinstance(val, (int, float, str)) else {'refPath': val.get_path_name()}
        r = await call_tool('EditorToolset.ObjectToolset.SetProperties', instance={'refPath': o.get_path_name()},
                            values=json.dumps({name: v}))
        return 'tool %s' % r


out = {}
try:
    n = len(worlds())
    gi.call_method('BeginMatch', (1, 99))
    gi.call_method('ReportResults')   # sets Expected to the live player count
    out['expected'] = gp(gi, 'Expected')
    picks = []
    for i in range(40):
        gi.call_method('PickFromPlaylist')
        picks.append(gp(gi, 'Current').get_name())
    out['picks'] = {k: picks.count(k) for k in set(picks)}
    # the lobby's chosen game: pick Up and Away through the host menu's own PickGame
    pc = u.GameplayStatics.get_player_controller(srv(), 0)
    gi.call_method('BeginMatch', (3, 1))
    gi.call_method('ReportResults')
    pc.call_method('ToggleHostMenu')
    await asyncio.sleep(0.5)
    menus = [o for o in u.ObjectIterator(u.UserWidget) if o.get_class().get_name().startswith('WBP_HostMenu') and o.get_world() == srv()]
    got = False
    for page in range(8):
        for slot in range(6):
            menus[0].call_method('PickGame', (slot,))
            if gp(gi, 'Chosen') == ua:
                got = True
                break
        if got:
            break
        menus[0].call_method('CyclePage', (1,))
    out['chosen'] = gp(gi, 'Chosen').get_name()
    gi.call_method('PickGame')
    out['current_after_pickgame'] = gp(gi, 'Current').get_name()
    pc.call_method('ToggleHostMenu')
finally:
    stop_pie(1)
out
