"""Play-In-Editor verification & screenshot capture for Cookie Crumble breakaway floor rework.

Run inside the Unreal Editor (via execute_python) ONLY when the editor is yours and outside PIE:
    exec(open("G:/Documents/Projects/BallMania/Tools/mp_test/cookie_crumble_verify.py", encoding="utf-8").read())
    await capture_cookie_crumble("before")   # before rework
    await capture_cookie_crumble("after")    # after rework (also checks host/client sync + rotation lock + log errors)

Always remembers which level was open before running and restores it afterwards.
"""
import asyncio
import base64
import glob
import os
import unreal as u

SHOT_DIR = "G:/Documents/Projects/BallMania/Saved/MpTest/CookieCrumbleRework/"
COOKIE_MAP = "/Game/BallMania/Maps/CookieCumble/CookieCrumble"


def _newest_log():
    logs = sorted(glob.glob("G:/Documents/Projects/BallMania/Saved/Logs/BallMania*.log"), key=os.path.getmtime)
    return logs[-1] if logs else None


def _pie_worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def _srv():
    return next(w for w in _pie_worlds() if u.GameplayStatics.get_game_mode(w))


def _clients():
    return [w for w in _pie_worlds() if not u.GameplayStatics.get_game_mode(w)]


def _floors(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor)
            if "BP_BreakawayFloor" in a.get_class().get_name()]


async def _shot(w, name, res=1280):
    os.makedirs(SHOT_DIR, exist_ok=True)
    r = await call_tool("SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport",
                        world={"refPath": w.get_path_name()}, maxResolution=res)
    path = SHOT_DIR + name + ".png"
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["image"]["data"]))
    return path


async def _cam_shot(w, loc, rot, name, res=1280, fov=75.0):
    os.makedirs(SHOT_DIR, exist_ok=True)
    r = await call_tool(
        "SceneCaptureToolset.SceneCaptureToolset.Capture",
        world={"refPath": w.get_path_name()},
        camera={
            "location": {"x": loc[0], "y": loc[1], "z": loc[2]},
            "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
            "projectionMode": "Perspective",
            "fOV": fov,
        },
        mode="Lit",
        options={
            "width": res,
            "height": int(res * 9 / 16),
            "screenPercentage": 1.0,
            "visualizationSubMode": "",
        },
    )
    path = SHOT_DIR + name + ".png"
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["image"]["data"]))
    return path


async def capture_cookie_crumble(tag="after", players=2):
    assert not _pie_worlds(), "Stop PIE before running capture_cookie_crumble"
    les = u.get_editor_subsystem(u.LevelEditorSubsystem)
    orig_world = u.EditorLevelLibrary.get_editor_world()
    orig_map = orig_world.get_path_name().split(".")[0] if orig_world else None

    log_path = _newest_log()
    log_pos = os.path.getsize(log_path) if log_path else 0

    st = u.get_default_object(u.LevelEditorPlaySettings)
    orig_clients = st.get_editor_property("play_number_of_clients")
    orig_net = st.get_editor_property("play_net_mode")
    orig_cw = st.get_editor_property("client_window_width")
    orig_ch = st.get_editor_property("client_window_height")

    shots = {}
    sync_checks = []
    errors = []

    try:
        if orig_map != COOKIE_MAP:
            les.load_level(COOKIE_MAP)
            await asyncio.sleep(0.5)

        st.set_editor_property("play_number_of_clients", players)
        st.set_editor_property("play_net_mode", u.PlayNetMode.PIE_LISTEN_SERVER)
        st.set_editor_property("run_under_one_process", True)
        st.set_editor_property("client_window_width", 1280)
        st.set_editor_property("client_window_height", 718)

        les.editor_request_begin_play()
        for _ in range(40):
            await asyncio.sleep(0.5)
            ws = _pie_worlds()
            if len(ws) >= players and all(u.GameplayStatics.get_player_controller(w, 0) for w in ws):
                break
        ws = _pie_worlds()
        assert len(ws) >= players, f"PIE started only {len(ws)} worlds"

        srv = _srv()
        cli = _clients()[0] if _clients() else None
        gm = u.GameplayStatics.get_game_mode(srv)
        gs = u.GameplayStatics.get_game_state(srv)

        # Start match & round cleanly even if HOLD THE START is on
        for _ in range(30):
            phase = gs.get_editor_property("Phase")
            if phase == 1:
                break
            gm.call_method("StartMatch")
            gm.call_method("StartRound")
            await asyncio.sleep(0.25)

        # Wait for balls to land on top cookie
        await asyncio.sleep(0.95)
        shots["gameplay_initial_host"] = await _shot(srv, f"{tag}_gameplay_initial_host")
        if cli:
            shots["gameplay_initial_client"] = await _shot(cli, f"{tag}_gameplay_initial_client")

        # Find intact (not yet crumbling) shards right next to the host pawn on the top layer
        host_pawn = u.GameplayStatics.get_player_controller(srv, 0).get_controlled_pawn()
        p_loc = host_pawn.get_actor_location() if host_pawn else u.Vector(0, 0, 2500)

        srv_floors = _floors(srv)
        srv_floors.sort(key=lambda a: (a.get_actor_location() - p_loc).length())

        # Trigger 3 intact shards right around/ahead of the host ball so we cleanly see Stage 1 -> Stage 2 -> Falling
        top_near = [f for f in srv_floors if abs(f.get_actor_location().z - p_loc.z) < 250 and not f.get_editor_property("Crumbling")][:4]
        for f in top_near[:3]:
            f.call_method("StartCrumbling")

        # ~0.22s into Stage 1 (health == 1.0)
        await asyncio.sleep(0.22)
        shots["stage1_host"] = await _shot(srv, f"{tag}_stage1_host")
        if cli:
            shots["stage1_client"] = await _shot(cli, f"{tag}_stage1_client")

        # Check host/client replicated health match on triggered shards
        if cli:
            cli_floors = _floors(cli)
            for sf in top_near[:3]:
                if u.SystemLibrary.is_valid(sf):
                    sl = sf.get_actor_location()
                    match = min(cli_floors, key=lambda cf: (cf.get_actor_location() - sl).length())
                    dist = (match.get_actor_location() - sl).length()
                    sync_checks.append({
                        "stage": "stage1",
                        "dist": round(dist, 1),
                        "srv_hp": sf.get_editor_property("currentFloorHealth"),
                        "cli_hp": match.get_editor_property("currentFloorHealth"),
                        "srv_fall": sf.get_editor_property("Falling"),
                        "cli_fall": match.get_editor_property("Falling"),
                    })

        # ~0.72s total -> Stage 2 (health == 0.0: widened cracks + warning + tilted/sagged mid-warning!)
        await asyncio.sleep(0.50)
        shots["stage2_warning_host"] = await _shot(srv, f"{tag}_stage2_warning_host")
        if cli:
            shots["stage2_warning_client"] = await _shot(cli, f"{tag}_stage2_warning_client")

        if cli:
            cli_floors = _floors(cli)
            for sf in top_near[:3]:
                if u.SystemLibrary.is_valid(sf):
                    sl = sf.get_actor_location()
                    match = min(cli_floors, key=lambda cf: (cf.get_actor_location() - sl).length())
                    sync_checks.append({
                        "stage": "stage2",
                        "srv_hp": sf.get_editor_property("currentFloorHealth"),
                        "cli_hp": match.get_editor_property("currentFloorHealth"),
                        "srv_fall": sf.get_editor_property("Falling"),
                        "cli_fall": match.get_editor_property("Falling"),
                    })

        # ~1.22s total -> Falling & tumbling mid-air (cracks locked to rotating shard!)
        await asyncio.sleep(0.50)
        shots["falling_host"] = await _shot(srv, f"{tag}_falling_host")
        if cli:
            shots["falling_client"] = await _shot(cli, f"{tag}_falling_client")

        # Trigger one shard on EVERY flavour layer (0=Choc, 1=Pink, 2=Mint, 3=Double) and shoot close-up
        by_flavour = {}
        for f in _floors(srv):
            if not f.get_editor_property("Crumbling"):
                fl = f.get_editor_property("Flavour")
                by_flavour.setdefault(fl, []).append(f)
        picked = []
        for fl in sorted(by_flavour):
            cand = max(by_flavour[fl], key=lambda a: a.get_actor_location().x)
            cand.call_method("StartCrumbling")
            picked.append((fl, cand))
        await asyncio.sleep(0.72)
        for fl, cand in picked:
            if u.SystemLibrary.is_valid(cand):
                loc = cand.get_actor_location()
                shots[f"flavour_{fl}_stage2"] = await _cam_shot(
                    srv,
                    (loc.x + 280, loc.y - 220, loc.z + 260),
                    (-38.0, 142.0, 0.0),
                    f"{tag}_flavour_{fl}_stage2",
                )
        # Explicit rotation-lock check on flavour 1 (Pink Frosted) while falling/tilting
        pink_cand = next((c for fl, c in picked if fl == 1 and u.SystemLibrary.is_valid(c)), None)
        if pink_cand:
            await asyncio.sleep(0.45)  # now falling & tumbling!
            if u.SystemLibrary.is_valid(pink_cand):
                loc = pink_cand.get_actor_location()
                shots["flavour_1_tumbling"] = await _cam_shot(
                    srv,
                    (loc.x + 300, loc.y - 240, loc.z + 180),
                    (-35.0, 142.0, 0.0),
                    f"{tag}_flavour_1_tumbling",
                )

    finally:
        les.editor_request_end_play()
        for _ in range(20):
            await asyncio.sleep(0.25)
            if not _pie_worlds():
                break
        st.set_editor_property("play_number_of_clients", orig_clients)
        st.set_editor_property("play_net_mode", orig_net)
        st.set_editor_property("client_window_width", orig_cw)
        st.set_editor_property("client_window_height", orig_ch)
        if orig_map and orig_map != COOKIE_MAP:
            les.load_level(orig_map)

    if log_path and os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(log_pos)
            added = f.read()
        for line in added.splitlines():
            if "Blueprint Runtime Error" in line or "LogMaterial: Error" in line:
                errors.append(line.strip())

    return {
        "tag": tag,
        "orig_map": orig_map,
        "shots": shots,
        "sync_checks": sync_checks,
        "errors": errors,
    }
