"""Two-player High and Dry regression. Run through Tools/board/mcp.py py with the map open.
Positions the host deliberately to test scoring. The other player stays on the sand.
"""
import asyncio
import time
import unreal as u

G = u.GameplayStatics
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def prop(obj, key):
    return obj.get_editor_property(key)


async def run():
    assert not worlds() and editor.get_editor_world().get_name() == "HighAndDry"
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    overrides = dict(play_number_of_clients=2, play_net_mode=u.PlayNetMode.PIE_LISTEN_SERVER,
                     run_under_one_process=True)
    original = {k: prop(settings, k) for k in overrides}
    try:
        for k, v in overrides.items():
            settings.set_editor_property(k, v)
        L.editor_request_begin_play()
        for _ in range(100):
            await asyncio.sleep(.2)
            if len(worlds()) == 2 and all(G.get_player_pawn(w, 0) for w in worlds()):
                break
        host = next(w for w in worlds() if G.get_game_mode(w))
        client = next(w for w in worlds() if w != host)
        gm, gs = G.get_game_mode(host), G.get_game_state(host)
        gm.call_method("StartMatch")
        await asyncio.sleep(.5)
        gm.call_method("StartRound")
        await asyncio.sleep(.8)
        ball = G.get_player_pawn(host, 0)
        player = prop(ball, "player_state")
        star, = [a for a in G.get_all_actors_with_tag(host, "Star") if prop(a, "Live")]
        ball.set_actor_location(star.get_actor_location(), False, True)
        await asyncio.sleep(.4)
        assert prop(ball, "HasStar")
        site, = [a for a in G.get_all_actors_with_tag(host, "Site") if prop(a, "Chosen")]
        ball.set_actor_location(site.get_actor_location()+u.Vector(0, 0, 180), False, True)
        await asyncio.sleep(.5)
        assert prop(ball, "PerchValue") == 1
        for w in worlds():
            u.SystemLibrary.execute_console_command(w, "NetEmulation.PktLag 150")
        seats, sweeps = {}, set()
        deadline = time.monotonic()+85
        while time.monotonic() < deadline and prop(gs, "Phase") == 1:
            wave = prop(gs, "WaveIndex")
            seats[wave] = prop(gs, "Seats")
            if prop(G.get_player_pawn(host, 1), "Swept"):
                sweeps.add(wave)
            if wave == 2:
                assert prop(player, "Points") == 2
            if wave == 4 and ball.get_actor_location().z < 2400:
                ball.set_actor_location(u.Vector(600, 0, 2480), False, True)
            await asyncio.sleep(.15)
        await asyncio.sleep(.7)
        assert seats == {1: 1, 2: 1, 3: 1, 4: 3}, seats
        assert sweeps == {1, 2, 3, 4}, sweeps
        assert prop(player, "Points") == 7 and prop(player, "Placement") == 1
        assert all(prop(G.get_game_state(w), "Phase") == 2 for w in [host, client])
        return "Four waves, four sweeps, doubled post and tower, both machines in results"
    finally:
        L.editor_request_end_play()
        await asyncio.sleep(.6)
        for k, v in original.items():
            settings.set_editor_property(k, v)


await run()
