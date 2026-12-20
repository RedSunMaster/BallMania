"""Full 60-second 3-player Lightning Rod networked playtest (listen server + 2 clients).

Run via Tools/board/mcp.py:
    python Tools/board/mcp.py py Tools/mp_test/lightning_round.py
"""
import asyncio
import glob
import math
import os
import time
import unreal as u

L = u.get_editor_subsystem(u.LevelEditorSubsystem)
MAP = "/Game/BallMania/Minigames/LightningRod/LightningRod"
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "MpTest/"
os.makedirs(SHOTS, exist_ok=True)


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def gp(o, n, default=None):
    try:
        return o.get_editor_property(n)
    except Exception:
        return default


def mypawn(w):
    c = u.GameplayStatics.get_player_controller(w, 0)
    return c.get_controlled_pawn() if c else None


async def run_full_game():
    # Stop any leftover PIE
    if worlds():
        L.editor_request_end_play()
        for _ in range(30):
            await asyncio.sleep(0.2)
            if not worlds():
                break

    # Load LightningRod map
    L.load_level(MAP)
    await asyncio.sleep(0.5)

    # Record log offset before PIE
    log_files = glob.glob("G:/Documents/Projects/BallMania/Saved/Logs/BallMania*.log")
    log_path = max(log_files, key=os.path.getmtime)
    start_size = os.path.getsize(log_path)

    # Configure 3-player listen server PIE
    st = u.get_default_object(u.LevelEditorPlaySettings)
    st.set_editor_property("play_number_of_clients", 3)
    st.set_editor_property("play_net_mode", u.PlayNetMode.PIE_LISTEN_SERVER)
    st.set_editor_property("run_under_one_process", True)
    L.editor_request_begin_play()

    for _ in range(60):
        await asyncio.sleep(0.5)
        ws = worlds()
        if len(ws) >= 3 and all(mypawn(w) for w in ws):
            break
    ws = worlds()
    if len(ws) < 3:
        raise RuntimeError(f"Expected 3 PIE worlds, got {len(ws)}")

    srv = next(w for w in ws if u.GameplayStatics.get_game_mode(w))
    clients = [w for w in ws if w != srv]
    gm = u.GameplayStatics.get_game_mode(srv)
    gs = u.GameplayStatics.get_game_state(srv)

    # Start match & skip ready/countdown so we test the full 60 s play phase cleanly
    if gp(gs, "LobbyOpen"):
        gm.call_method("StartMatch")
    await asyncio.sleep(0.5)
    if gp(gs, "Phase") != 1:
        gm.call_method("StartRound")
    await asyncio.sleep(0.5)

    # Enable DevAuto on GS so clients & host can also drive, PLUS we actively steer all 3 toward the ramps/dome/sparks!
    # Ramp angles at 0, 90, 180, 270 deg (low end radius 2100, high end 1300)
    ramp_dirs = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
    events_seen = {
        "max_bolts_seen": 0,
        "saw_more_bolts": False,
        "saw_final_strike": False,
        "saw_finale_cam": False,
        "max_sparks_seen": 0,
        "client_sync_checks": [],
        "phase2_reached": False,
    }

    t0 = time.monotonic()
    last_check_t = -10.0
    max_z = [0.0, 0.0, 0.0]

    while True:
        t = time.monotonic() - t0
        if t >= 75.0:
            break
        phase = gp(gs, "Phase", 0)
        tl = gp(gs, "TimeLeft", 60)
        bc = gp(gs, "BoltCount", 1)
        callout = str(gp(gs, "Callout", ""))
        b_fin = bool(gp(gs, "bFinale", False))

        if bc > events_seen["max_bolts_seen"]:
            events_seen["max_bolts_seen"] = bc
        if "MORE BOLTS" in callout:
            events_seen["saw_more_bolts"] = True
        if "FINAL STRIKE" in callout:
            events_seen["saw_final_strike"] = True
        if b_fin:
            events_seen["saw_finale_cam"] = True

        sparks_srv = [a for a in u.GameplayStatics.get_all_actors_of_class(srv, u.Actor)
                      if "BP_LR_Spark" in a.get_class().get_name()]
        if len(sparks_srv) > events_seen["max_sparks_seen"]:
            events_seen["max_sparks_seen"] = len(sparks_srv)

        if phase == 2:
            events_seen["phase2_reached"] = True
            await asyncio.sleep(1.0)
            break

        # Steer all 3 players actively EVERY FRAME!
        rods = list(gp(gs, "Rods", []) or [])
        s_phase = gp(gs, "StormPhase", 0)
        charge = gp(gs, "StormCharge", 0.0)

        for idx, w in enumerate(ws):
            p = mypawn(w)
            if not p:
                continue
            loc = p.get_actor_location()
            if loc.z > max_z[idx]:
                max_z[idx] = round(loc.z, 1)
            ps = gp(p, "player_state")
            is_rod = (ps in rods) if ps else False
            r_xy = math.hypot(loc.x, loc.y)

            tx, ty = 0.0, 0.0
            sparks_w = [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor)
                        if "BP_LR_Spark" in a.get_class().get_name()]
            nearest_sp = None
            nearest_d = 850.0
            for sp in sparks_w:
                sl = sp.get_actor_location()
                d = math.hypot(sl.x - loc.x, sl.y - loc.y)
                if d < nearest_d and abs(sl.z - loc.z) < 260.0:
                    nearest_d = d
                    nearest_sp = sl

            if nearest_sp is not None and loc.z < 2520.0:
                tx, ty = nearest_sp.x, nearest_sp.y
            elif is_rod and s_phase in (1, 2) and charge > 0.80 and idx == 1:
                # Smart dodger: duck off the dome just before strike!
                ang = math.atan2(loc.y, loc.x) if r_xy > 10 else idx * 2.1
                tx, ty = math.cos(ang) * 1100.0, math.sin(ang) * 1100.0
            elif loc.z < 2295.0 and r_xy > 1280.0:
                # Pick nearest of the 4 ramps (along +X, +Y, -X, -Y from r=2100 inward to r=1300)
                best_dx, best_dy = 1.0, 0.0
                best_dot = -1e9
                for dx, dy in ramp_dirs:
                    dot = loc.x * dx + loc.y * dy
                    if dot > best_dot:
                        best_dot = dot
                        best_dx, best_dy = dx, dy
                # Lateral offset from that ramp's centreline
                lat = abs(-loc.x * best_dy + loc.y * best_dx)
                if lat < 160.0 and best_dot > 1200.0:
                    # Aligned on the ramp corridor: drive straight up toward the centre!
                    tx, ty = 0.0, 0.0
                else:
                    # Line up outside the low end of that ramp first
                    tx, ty = best_dx * 2220.0, best_dy * 2220.0
            else:
                # Jostle near dome top with slight per-player orbit offset
                ang = t * 0.7 + idx * 2.09
                rad = 120.0 if idx != 2 else 300.0
                tx, ty = math.cos(ang) * rad, math.sin(ang) * rad

            vx, vy = tx - loc.x, ty - loc.y
            norm = math.hypot(vx, vy) or 1.0
            p.add_movement_input(u.Vector(vx / norm, vy / norm, 0.0), 1.0, False)

        # Periodic host vs client sync check every 15 s
        if t - last_check_t >= 15.0:
            last_check_t = t
            gs_c0 = u.GameplayStatics.get_game_state(clients[0])
            srv_pts = sorted([gp(ps, "Points", 0) for ps in gp(gs, "player_array", [])])
            cli_pts = sorted([gp(ps, "Points", 0) for ps in gp(gs_c0, "player_array", [])])
            events_seen["client_sync_checks"].append(dict(
                t=round(t, 1),
                tl=tl,
                srv_pts=srv_pts,
                cli_pts=cli_pts,
                srv_bc=gp(gs, "BoltCount", 0),
                cli_bc=gp(gs_c0, "BoltCount", 0),
                srv_rods=len(gp(gs, "Rods", []) or []),
                cli_rods=len(gp(gs_c0, "Rods", []) or []),
            ))

        await asyncio.sleep(0)

    events_seen["max_z"] = max_z

    # Read final placements & results from host and client 0
    gs_c0 = u.GameplayStatics.get_game_state(clients[0])
    final_srv = [
        dict(
            ball=gp(ps, "BallIndex"),
            pts=gp(ps, "Points"),
            place=gp(ps, "Placement"),
            text=str(gp(ps, "ResultText")),
        )
        for ps in gp(gs, "player_array", [])
    ]
    final_cli = [
        dict(
            ball=gp(ps, "BallIndex"),
            pts=gp(ps, "Points"),
            place=gp(ps, "Placement"),
            text=str(gp(ps, "ResultText")),
        )
        for ps in gp(gs_c0, "player_array", [])
    ]
    winner = str(gp(gs, "WinnerName", ""))

    # Stop PIE and restore default client count
    L.editor_request_end_play()
    st.set_editor_property("play_number_of_clients", 2)
    for _ in range(30):
        await asyncio.sleep(0.2)
        if not worlds():
            break

    # Check log for runtime errors and server movement errors
    with open(log_path, encoding="utf-8", errors="replace") as f:
        f.seek(start_size)
        added = f.read()

    rt_errors = [l.strip() for l in added.splitlines() if "Blueprint Runtime Error" in l or "Accessed None" in l]
    net_errors = [l.strip() for l in added.splitlines() if "Server: Error for" in l]
    fun_lines = [l.strip() for l in added.splitlines() if "FUN|" in l]

    return dict(
        duration_s=round(t, 1),
        events=events_seen,
        winner=winner,
        final_srv=final_srv,
        final_cli=final_cli,
        runtime_errors=rt_errors[:20],
        net_error_count=len(net_errors),
        fun_line_count=len(fun_lines),
    )


await run_full_game()
