"""One guarded PIE case, run using the editor's async Python tool on Lobby.
Prepend SPLIT = dict(side="host", route="single", games=["Sumo"]).
side: host, client, none (network control), offline (game's own GM only).
route: lobby, rejoin, single, playlist, board, playground (offline).
The script never changes maps in the editor, saves assets or patches CDOs.
"""
import asyncio
import base64
import json
from pathlib import Path
import re
import time
import traceback
import uuid
import unreal as u

LOBBY = "/Game/BallMania/Lobby/Lobby"
BOARD = "Board_MagmaFoundry"
BAD = re.compile(r"PIE: Error:|Blueprint Runtime Error|Accessed None|Failed to find LocalPlayer|"
                 r"BadChildConnectionIndex|NetworkFailure|Ensure condition failed|"
                 r"CreateWidget cannot|Failed to Create Player|LogNet(?:PackageMap)?: Error:", re.I)


def roster_ready(samples, counts):
    """Check every replicated roster, including the owner of each local seat."""
    if len(samples) != len(counts):
        return False
    all_ids = [ball for local, _ in samples for ball in local]
    return (all(len(local) == n for (local, _), n in zip(samples, counts))
            and len(set(all_ids)) == sum(counts)
            and all(i is not None and i >= 0 for i in all_ids)
            and all(len(players) == len(all_ids) and set(players) == set(all_ids)
                    for _, players in samples))


def prop(obj, field):
    return obj.get_editor_property(field)


def name(obj):
    return obj.get_name() if obj else None


async def run(case, tool):
    G = u.GameplayStatics
    level = u.get_editor_subsystem(u.LevelEditorSubsystem)
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    side, route = case["side"], case["route"]
    assert side in ("offline", "none", "client", "host")
    assert route in ("lobby", "rejoin", "single", "playlist", "board", "playground")
    assert route != "playground" or side == "offline"
    forced = side in ("client", "host")
    assert route != "rejoin" or forced
    windows = 1 if side == "offline" else 2
    target = int(side == "client")
    counts = [1] * windows
    if side == "offline":
        counts[0] = case.get("expected", 1)
    games = case.get("games", ["Sumo", "MoleInOne"] if route == "playlist" else ["Sumo"])
    assert len(set(games)) == len(games) and len(games) == (2 if route == "playlist" else 1)

    token = uuid.uuid4().hex
    saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    out = saved / "splitscreen" / "runs" / (time.strftime("%Y%m%d-%H%M%S-") + token[:8])
    out.mkdir(parents=True)
    start = time.monotonic()
    failures = []

    def record(event, **fields):
        with (out / "trace.jsonl").open("a", encoding="utf8") as f:
            f.write(json.dumps(dict(t=round(time.monotonic()-start, 3), event=event, **fields),
                               default=str) + "\n")

    def check(ok, message):
        if not ok:
            failures.append(message)
            record("failure", message=message)

    def worlds():
        return list(u.EditorLevelLibrary.get_pie_worlds(False))

    def idle():
        return not level.is_in_play_in_editor() and not worlds()

    assert idle(), "PIE already active"
    original_world = editor.get_editor_world()
    origin = original_world.get_path_name()
    assert origin.split(".")[0] == LOBBY, origin
    # The Slate New Editor Window command reads the defaults. Ordinary cases
    # use a transient copy so the owner's play settings stay unchanged.
    launch_ref = case.get("play_menu_ref")
    settings = u.get_default_object(u.LevelEditorPlaySettings) if launch_ref else level.get_play_settings()
    opts = dict(play_number_of_clients=windows, run_under_one_process=True,
                play_net_mode=u.PlayNetMode.PIE_STANDALONE if windows == 1
                else u.PlayNetMode.PIE_LISTEN_SERVER)
    before = {k: prop(settings, k) for k in opts}
    mark = out / "owner"
    instances = []
    last_maps = None
    paths = {p: p.stat().st_size for p in (saved / "Logs").glob("BallMania*.log")
             if "backup" not in p.name}

    def bound():
        ws = worlds()
        return (mark.exists() and mark.read_text() == token and level.is_in_play_in_editor()
                and original_world.get_path_name() == origin and len(instances) == len(ws) == windows
                and all(sum(G.get_game_instance(w) == gi for w in ws) == 1 for gi in instances))

    def current():
        nonlocal last_maps
        if not bound():
            raise RuntimeError("PIE ownership or world count changed")
        ws = worlds()
        ws = [next(w for w in ws if G.get_game_instance(w) == gi) for gi in instances]
        maps = [w.get_path_name() for w in ws]
        if maps != last_maps:
            record("maps", paths=maps)
            last_maps = maps
        return ws

    def here():
        ws = current()
        assert all("Transition" not in name(w) and name(w) ==
                   name(ws[0]) for w in ws), last_maps
        return ws

    def pcs(w):
        return [G.get_player_controller(w, i) for i in range(G.get_num_local_player_controllers(w))]

    def call(obj, event, *args):
        ws = here()
        assert obj and obj.get_world() in ws, (event, name(obj))
        record("fixture", obj=name(obj), method=event, args=args)
        obj.call_method(event, args)

    async def wait(test, label, timeout=20):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if test():
                return
            await asyncio.sleep(.05)
        raise TimeoutError(label)

    def ball(p):
        return prop(p, "BallIndex") if p else None

    def sample(w):
        return ([ball(prop(c, "player_state")) for c in pcs(w)],
                [ball(p) for p in prop(G.get_game_state(w), "player_array") if p])

    def arrived(choices):
        ws = current()
        if any(name(w).endswith("MainMenu") for w in ws) and instances and last_maps and "Lobby" not in choices:
            raise RuntimeError("Travel failed, client returned to MainMenu")
        if not any(all(name(w).endswith(m) for w in ws) for m in choices):
            return False
        if not all(G.get_game_state(w) and all(c and c.get_world() == w and
                   (name(c).startswith("BP_Lobby_PC_C") == name(w).endswith("Lobby")) and
                   (name(c).startswith("BP_Board_PC_C") == ("Board_" in name(w))) and
                   prop(c, "player_state") for c in pcs(w)) for w in ws):
            return False
        return roster_ready([sample(w) for w in ws], counts)

    def seat_ids():
        return [[(G.get_player_controller_id(c), ball(prop(c, "player_state"))) for c in pcs(w)]
                for w in here()]

    def phase(n):
        return all(G.get_game_state(w) and prop(G.get_game_state(w), "Phase") == n for w in here())

    def geometry(widget=None, owner=None):
        try:
            geo = (widget.get_cached_geometry() if widget else
                   u.WidgetLayoutLibrary.get_player_screen_widget_geometry(owner))
            lib = u.SlateLibrary
            size = lib.get_local_size(geo)
            points = [lib.local_to_absolute(geo, v) for v in (u.Vector2D(0, 0), size)]
            return [round(value, 1) for point in points for value in (point.x, point.y)]
        except Exception as exc:
            return {"unavailable": str(exc)}

    async def capture(label, paused=()):
        await asyncio.sleep(.17)
        ws = here()
        for i, w in enumerate(ws):
            controllers = pcs(w)
            state = G.get_game_state(w)
            local, roster = sample(w)
            tags = ("WBP_Ready", "WBP_ScoreHUD", "WBP_Briefing")
            tags += ("WBP_Lobby",) if name(w).endswith("Lobby") else ("WBP_MinigameHUD",)
            if "Board_" in name(w):
                tags += ("WBP_BoardHUD",)
            widgets = []
            panes = [geometry(owner=c) for c in controllers]
            for a in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
                if not a.is_in_viewport():
                    continue
                owner = a.get_owning_player()
                idx = controllers.index(owner) if owner in controllers else -1
                kind = a.get_class().get_name().removesuffix("_C")
                focus = [j for j, c in enumerate(controllers)
                         if a.has_user_focus(c) or a.has_user_focused_descendants(c)]
                rect = geometry(a)
                widgets.append(dict(kind=kind, seat=idx, name=name(a), bounds=rect,
                                    focus=focus, visible=str(a.get_visibility())))
                if kind in ("WBP_Pause", "WBP_HostMenu", "WBP_Customise"):
                    try:
                        widgets[-1]["navigation"] = prop(a, "FocusIdx")
                    except Exception:
                        pass
                    if case.get("inspect"):
                        def tree(node, depth):
                            items = node.get_all_children() if isinstance(node, u.PanelWidget) else []
                            return (name(node), str(node.get_desired_size()), [
                                tree(child, depth-1) for child in items] if depth else [])
                        root = prop(a, {"WBP_Pause": "ResumeButton", "WBP_HostMenu": "WaitLine",
                                        "WBP_Customise": "Done"}[kind])
                        while root.get_parent():
                            root = root.get_parent()
                        widgets[-1]["tree"] = tree(root, 3)
                if (len(controllers) > 1 and idx >= 0 and
                        kind in (*tags, "WBP_Pause", "WBP_HostMenu", "WBP_Customise") and
                        isinstance(rect, list) and isinstance(panes[idx], list) and rect[2] > rect[0]):
                    x, y, right, bottom = panes[idx]
                    check(rect[0] >= x-2 and rect[1] >= y-2 and rect[2] <= right+2 and
                          rect[3] <= bottom+2, f"{label} {i}/{idx} {kind} {rect} outside {panes[idx]}")
                if kind in ("WBP_Pause", "WBP_HostMenu", "WBP_Customise"):
                    check(focus == [idx], f"{label} {i}/{idx} {kind} focused by {focus}")
                check(idx >= 0, f"{label} window {i} orphan {kind}")
            for j in range(len(controllers)):
                for kind in (*tags, "WBP_Pause"):
                    n = sum(a["seat"] == j and a["kind"] == kind for a in widgets)
                    expected = int(kind != "WBP_Pause" or (i, j) in paused)
                    check(n == expected, f"{label} {i}/{j} {kind} x{n} expected {expected}")
            studios = [a for a in G.get_all_actors_of_class(w, u.Actor)
                       if name(a).startswith("BP_BallStudio_C")]
            if label.endswith("-settled"):
                for studio in studios:
                    photos = prop(studio, "Portraits")
                    check(all(0 <= k < len(photos) and photos[k] for k in roster),
                          f"{label} missing portrait in {i}")
                check(len(studios) == 1, f"{label} {len(studios)} portrait studios in {i}")
            record(label, world=w.get_path_name(), gi=name(instances[i]), local=local, roster=roster,
                   phase=prop(state, "Phase"), seats=seat_ids()[i], controllers=[name(c) for c in controllers],
                   panes=panes, widgets=widgets, portraits=[[name(p) for p in prop(a, "Portraits")] for a in studios],
                   looks={ball(p): [prop(p, field) for field in ("LookSecondary", "LookPattern",
                          "LookHat", "RoundWins")] for p in prop(state, "player_array") if p},
                   players=[(ball(p), prop(p, "MatchPoints"), prop(p, "bReady")) for p in
                            prop(state, "player_array") if p])
            if case.get("screens", True):
                assert here()[i] == w
                result = await tool("SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport",
                                    world={"refPath": w.get_path_name()}, maxResolution=1920)
                (out / f"{label}-{i}.png").write_bytes(base64.b64decode(result["image"]["data"]))

    async def pause(label):
        for j in range(counts[target]):
            c = pcs(here()[target])[j]
            call(c, "TogglePause")
            await capture(f"{label}-pause{j}", [(target, j)])
            if case.get("slate") and label == "lobby":
                here()
                result = await tool("WidgetExecutor.WidgetExecutorSubsystem.PressKey",
                                    request={"key": "Gamepad_DPad_Down"})
                record("synthetic Slate key, user not assumed", opened_by=j, response=result)
                await capture(f"{label}-down{j}", [(target, j)])
            call(c, "TogglePause")
            await asyncio.sleep(.15)
        if counts[target] == 2 and label == "lobby":
            for first, second in ((0, 1), (1, 0)):
                pair = pcs(here()[target])
                call(pair[first], "TogglePause")
                await asyncio.sleep(.2)
                call(pair[second], "TogglePause")
                await capture(f"both-{first}", [(target, first), (target, second)])
                call(pair[first], "TogglePause")
                await capture(f"remaining-{second}", [(target, second)])
                call(pair[second], "TogglePause")
                await asyncio.sleep(.2)

    def readiness(w):
        return {ball(p): prop(p, "bReady") for p in prop(G.get_game_state(w), "player_array") if p}

    async def toggle_ready(seat):
        owner = pcs(here()[target])[seat]
        expected = readiness(here()[0])
        key = ball(prop(owner, "player_state"))
        expected[key] = not expected[key]
        call(owner, "ServerToggleReady")
        await wait(lambda: all(readiness(w) == expected for w in here()), "ready replication")
        record("ready replicated", seat=seat, roster=expected)

    async def join(label, destination="Lobby"):
        w = here()[target]
        assert name(w).endswith(destination) and len(pcs(w)) == 1
        try:
            result = G.create_player(w, case.get("controller", -1), True)
            record("forced CreatePlayer", window=target, immediate=name(result))
        except RuntimeError as exc:
            # A Blueprint exception can reach Python even though the seat spawned.
            check(False, f"CreatePlayer raised {exc}")
        counts[target] = 2
        await wait(lambda: arrived([destination]), label)
        await capture(label)
        await asyncio.sleep(.25)

    async def resolve(label):
        # ApplyInput targets the world's first player. Use the guest's real
        # controller RPC for other seats. Never submit directly to the GM.
        end = time.monotonic() + 55
        seen = set()
        while time.monotonic() < end:
            await asyncio.sleep(.1)
            ws = here()
            gs = G.get_game_state(ws[0])
            state = prop(gs, "RollOffState")
            if state in (0, 5) and prop(gs, "FinalOrder"):
                await capture(label + "-settled")
                return
            if state != 2:
                continue
            pending = {ball(p) for p in prop(gs, "player_array") if prop(p, "bRollWaiting")}
            if not pending or not all(prop(G.get_game_state(w), "RollOffState") == 2 and
                    {ball(p) for p in prop(G.get_game_state(w), "player_array")
                     if prop(p, "bRollWaiting")} == pending for w in ws):
                continue
            await asyncio.sleep(.12)
            waiters = []
            for i, w in enumerate(here()):
                for j, c in enumerate(pcs(w)):
                    seat = ball(prop(c, "player_state"))
                    hud = prop(c, "HUD")
                    prompt = prop(hud, "RollPrompt") if hud else None
                    panel = prop(hud, "ResultPanel") if hud else None
                    shown = all(widget and widget.get_render_opacity() > .01 and
                                widget.get_visibility() not in (
                                    u.SlateVisibility.COLLAPSED, u.SlateVisibility.HIDDEN)
                                for widget in (hud, panel, prompt))
                    record("roll prompt", window=i, seat=j, ball=seat, shown=shown,
                           opacity=panel.get_render_opacity() if panel else None, pending=sorted(pending))
                    check(shown == (seat in pending), f"{label} roll prompt {i}/{j}")
                    if seat in pending:
                        waiters.append((j, i, seat, c))
            if not seen:
                await capture(label + "-waiting")
            j, i, seat, c = sorted(waiters)[0]
            seen.add(seat)
            if j == 0:
                record("SpaceBar", window=i, ball=seat)
                await tool("InputToolset.InputToolset.ApplyInput", request=dict(
                    entries=[dict(key=dict(keyName="SpaceBar"),value=dict(x=1,y=0,z=0))],
                    durationSeconds=.09, world=dict(refPath=here()[i].get_path_name())))
            else:
                call(c, "Server_RollOffThrow")
            await wait(lambda: not any(ball(p) == seat and prop(p, "bRollWaiting")
                       for p in prop(gs, "player_array")), "own throw registered", 3)
            check({ball(p) for p in prop(gs, "player_array") if prop(p, "bRollWaiting")}
                  == pending - {seat}, f"{label} another player's die changed")
            if case.get("screens", True) and len(seen) == 1:
                await capture(label + "-first-throw")
        raise TimeoutError("roll-off did not settle")

    async def exercise():
        record("game defaults", localPlayers=prop(G.get_game_mode(here()[0]), "localPlayers"))
        await wait(lambda: arrived(["Lobby"]), "initial lobby")
        if case.get("session_probe"):
            methods = ("is_steam", "host_lobby", "join_lobby", "invite_friends",
                       "leave_lobby", "get_join_code", "get_status")
            for i, gi in enumerate(instances):
                subsystem = next(s for s in u.ObjectIterator(u.BallSessionSubsystem)
                                 if s.get_outer() == gi)
                available = [m for m in methods if callable(getattr(subsystem, m, None))]
                record("session", window=i, api=available, steam=subsystem.is_steam(),
                       code_empty=not subsystem.get_join_code(), status=subsystem.get_status())
                check(len(available) == len(methods) and not subsystem.is_steam(),
                      f"session API or no-Steam check failed on {i}")
        await capture("start")
        if route == "playground":
            G.open_level(here()[0], "/Game/BallMania/Maps/Playground/Playground")
            await wait(lambda: name(current()[0]).endswith("Playground") and
                       G.get_game_mode(current()[0]) and G.get_player_pawn(current()[0], 0),
                       "Playground base game mode", 40)
            world = here()[0]
            gm = G.get_game_mode(world)
            record("playground", mode=name(gm), pc=name(pcs(world)[0]),
                   pawn=name(G.get_player_pawn(world, 0)))
            check(name(gm).startswith("BP_Base_GM_C"), "unexpected Playground game mode")
            return
        if case.get("dev"):
            for key in ("F6", "Down", "Up", "Enter", "F6"):
                w = here()[0]
                await tool("InputToolset.InputToolset.ApplyInput", request=dict(
                    entries=[dict(key=dict(keyName=key), value=dict(x=1,y=0,z=0))],
                    durationSeconds=.09,world=dict(refPath=w.get_path_name())))
                await asyncio.sleep(.25)
                dev = prop(pcs(here()[0])[0], "DevMenu")
                record("dev", key=key, on=prop(instances[0], "bDevMenu"),
                       page=prop(dev, "Page"), selection=prop(dev, "Sel"),
                       card=str(prop(dev, "Card").get_visibility()), bounds=geometry(dev))
                if key == "Down":
                    await capture("dev")
            return
        if forced and not case.get("late"):
            primary = pcs(here()[target])[0]
            if case.get("ready", False):
                await toggle_ready(0)
            await join("join")
            if route in ("lobby", "rejoin") or case.get("probe_ready"):
                await toggle_ready(1)
                await capture("guest-ready")
                await toggle_ready(1)
            await wait(lambda: all(G.get_player_pawn(w, j) for w in here()
                                   for j in range(len(pcs(w)))), "lobby possession")
            stable = seat_ids()
            await asyncio.sleep(case.get("dwell", 1.5))
            assert arrived(["Lobby"]) and seat_ids() == stable, "roster changed before travel"
            if route == "rejoin":
                w = here()[target]
                guest = pcs(w)[1]
                assert guest != primary and name(w).endswith("Lobby")
                record("forced RemovePlayer", pc=name(guest))
                G.remove_player(guest, True)
                counts[target] = 1
                await asyncio.sleep(.5)
                await capture("removing")
                await wait(lambda: arrived(["Lobby"]), "guest removed from all rosters")
                await capture("leave")
                await join("rejoin")
        baseline = seat_ids()
        record("baseline", ids=baseline)
        if route in ("lobby", "rejoin"):
            await pause("lobby")
            if case.get("menus"):
                if target == 0:
                    host = pcs(here()[0])[0]
                    call(host, "ToggleHostMenu")
                    await capture("host-setup")
                    call(host, "ToggleHostMenu")
                guest = pcs(here()[target])[-1]
                call(guest, "OpenCustomise")
                await asyncio.sleep(.65)
                await capture("dressing")
                # Stop here to avoid saving any look to disk via CloseCustomise.
            return

        host = here()[0]
        controller = pcs(host)[0]
        call(controller, "ToggleHostMenu")
        menu = prop(controller, "HostMenu")
        call(menu, "ChooseMode", {"single": 0, "playlist": 1, "board": 3}[route])
        call(menu, "EnterRules")
        await capture("setup")
        call(menu, "OpenShelf")
        await asyncio.sleep(.3)
        options = list(prop(menu, "FilteredGames"))
        key = lambda game: str(prop(game, "MapPath")).split("/")[-1]
        assert set(games).issubset({key(g) for g in options}), games
        gi = instances[0]
        for j, game in enumerate(options):
            if j and j % 2 == 0 and len(options) > 6:
                call(menu, "CyclePage", 1)
            want = key(game) in games
            if (route == "single" and want) or (route != "single" and
                    want == (game in prop(gi, "Excluded"))):
                call(menu, "PickGame", 3*(j % 2) if len(options) > 6 else j)
                if route == "single":
                    break
        if route == "single":
            assert key(prop(gi, "Chosen")) == games[0]
        else:
            assert {key(g) for g in prop(gi, "All") if g not in prop(gi, "Excluded")} == set(games)
        call(controller, "ToggleHostMenu")
        call(G.get_game_mode(host), "StartMatch")

        async def arrival(maps, label):
            await wait(lambda: arrived(maps), label, 45)
            check(seat_ids() == baseline, f"{label} seats changed {seat_ids()} from {baseline}")
            await capture(label)

        if route == "board":
            await arrival([BOARD], "board")
            gm = G.get_game_mode(here()[0])
            gs = G.get_game_state(here()[0])
            # since 21 Dec 2026 a new board plays its fly-through, then waits at stage 12 for everyone to be ready
            await wait(lambda: prop(gs, "Stage") in (1, 12, 13) and prop(gs, "IntroEnd") > 0, "board opening", 35)
            if prop(gs, "Stage") == 12:
                await asyncio.sleep(2.0)
                seats = []
                for w in here():
                    for pc in pcs(w):
                        if "Board_PC" in pc.get_class().get_name():
                            seats.append((name(w), prop(pc, "bInIntro"), round(prop(pc, "ViewClock"), 2),
                                          round(G.get_game_state(w).get_server_world_time_seconds(), 2)))
                check(len(seats) == sum(len(pcs(w)) for w in here()) and all(x[1] for x in seats), f"intro seats {seats}")
                record("intro seats", seats=seats)
                await capture("board-intro")
                call(gm, "DevReadyAll")
                await wait(lambda: prop(gs, "Stage") in (1, 13), "board ready", 20)
            await pause("board")
            if prop(gs, "Stage") == 13:
                for j, player in enumerate(prop(gs, "Order")):
                    call(gm, "DevOpening", player, 6-j)
                await wait(lambda: prop(gs, "Stage") == 1, "first turn", 30)
            call(gm, "ClearTurnTimers")
            call(gm, "EndBoardRound")

        remaining = list(games)
        while remaining:
            prefix = str(len(games) - len(remaining) + 1)
            await arrival(remaining, prefix + "-briefing")
            check(phase(0), prefix + " missed briefing")
            if case.get("release",True) and phase(0):
                call(G.get_game_mode(here()[0]), "StartMatch")
                await asyncio.sleep(.3)
                if phase(0):
                    call(G.get_game_mode(here()[0]), "StartRound")
            game = next(m for m in remaining if name(here()[0]).endswith(m))
            remaining.remove(game)
            if case.get("late"):
                assert route == "single" and forced
                await join("late", game)
                baseline = seat_ids()
            await wait(lambda: phase(1), "live play", 40)
            await capture(prefix + "-live")
            await pause(prefix)
            if phase(1):
                call(G.get_game_mode(here()[0]), "FinishMinigame")
            await wait(lambda: phase(2), "results")
            await capture(prefix + "-results")
            await resolve(prefix)
            if case.get("late"):
                # Isolate guest presentation from the return-travel defect.
                return
        if route == "board":
            await arrival([BOARD], "return-board")
            await wait(lambda: all(prop(G.get_game_state(w), "BoardRound") >= 2
                                   for w in here()), "board round restored")
            for w in here():
                order = [ball(p) for p in prop(G.get_game_state(w), "Order")]
                check(sorted(order) == sorted(sample(w)[1]), f"board order {order}")
        elif route == "single":
            await arrival(["Lobby"], "return-lobby")
            if forced and case.get("return_ready"):
                await toggle_ready(1)
                await toggle_ready(1)

    def started():
        ws = worlds()
        if len(ws) != windows or not all(w.get_path_name().startswith(LOBBY.rsplit("/", 1)[0] +
                "/UEDPIE_") and name(w).endswith("Lobby") and G.get_game_instance(w) for w in ws):
            return False
        servers = [w for w in ws if G.get_game_mode(w)]
        if len(servers) != 1 or not level.is_in_play_in_editor():
            return False
        ws = servers + [w for w in ws if w != servers[0]]
        if len({G.get_game_instance(w).get_path_name() for w in ws}) != windows:
            return False
        instances.extend(G.get_game_instance(w) for w in ws)
        record("bound", instances=[i.get_path_name() for i in instances])
        return True

    requested = False
    record("preflight", token=token, case=case, map=origin)
    try:
        for k, v in opts.items():
            settings.set_editor_property(k, v)
        assert idle() and editor.get_editor_world() == original_world
        mark.write_text(token)
        if launch_ref:
            record("PIE menu command", result=await tool(
                "SlateInspectorToolset.SlateInspectorToolset.Click", ref=launch_ref))
        else:
            level.editor_request_begin_play_with_settings(settings)
        requested = True
        await wait(started, "binding requested Lobby instances")
        await exercise()
    except Exception:
        check(False, traceback.format_exc())
        raise
    finally:
        try:
            if requested and not idle():
                if bound():
                    record("stop", maps=[w.get_path_name() for w in current()])
                    level.editor_request_end_play()
                    await wait(idle, "PIE stop")
                else:
                    check(False, "Cannot prove ownership of all current worlds. No stop requested.")
            elif requested:
                check(False, "PIE ended before cleanup")
        finally:
            for k, v in before.items():
                if prop(settings, k) == opts[k]:
                    settings.set_editor_property(k, v)
            errors = []
            for log, pos in paths.items():
                if log.exists() and log.stat().st_size > pos:
                    with log.open("rb") as f:
                        f.seek(pos)
                        data = f.read()
                    (out / log.name).write_bytes(data)
                    lines = data.decode(errors="replace").splitlines()
                    errors.extend(line for line in lines if BAD.search(line))
                    bindings = re.findall(r"Binding player controller (\S+) to child connection (\S+)",
                                          "\n".join(lines))
                    record("child bindings", log=log.name, bindings=bindings)
                    if log.name == "BallMania.log" and case.get("check_bindings"):
                        if side == "client" and route in ("single", "playlist", "board"):
                            expected = 4 if route == "board" else 3
                            check(len(bindings) == expected and len({c for _, c in bindings}) == 1,
                                  f"expected {expected} bindings on the same child, got {bindings}")
                        elif side != "client":
                            check(not bindings, f"unexpected child connection {bindings}")
            check(not errors, f"{len(errors)} error lines in editor logs")
            check(any(out.glob("*.log")), "No editor log captured")
            (out / "result.json").write_text(json.dumps(dict(case=case, failures=failures,
                errors=errors, idle=idle(), visual_review_required=True), indent=2), encoding="utf8")
    return str(out)


if "SPLIT" in globals():
    await run(SPLIT, call_tool)


