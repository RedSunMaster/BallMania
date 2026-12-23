"""Lightning Rod rework check (22 December 2026): strike timing, bolt cap, impact, lifts.

Run with the editor open, not playing (LightningRod map is loaded by the script):
    python Tools/board/mcp.py py Tools/mp_test/lightning_rework.py
Set N below (windows = players; 1 host + N-1 clients, one process).

Per strike it records, on every machine: the server time the bolt fired against
GS.StrikeAt, the bar (GS.LocalCharge) on the last frame before, the number of
targets against max(1, N // 2), and whether pops appeared. The host ball parks
in lift shaft 0 and rides it; its height above the lift top is logged on the
host and on a client. Lift heights are compared between machines each frame.
"""
import asyncio
import glob
import math
import os
import time
import unreal as u

N = 2
SECONDS = 72.0
LAG = 0  # ms, via NetEmulation.PktLag on every world
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
MAP = "/Game/BallMania/Minigames/LightningRod/LightningRod"


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def gp(o, n, d=None):
    try:
        return o.get_editor_property(n)
    except Exception:
        return d


def mypawn(w):
    c = u.GameplayStatics.get_player_controller(w, 0)
    return c.get_controlled_pawn() if c else None


def actors(w, name):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if name in a.get_class().get_name()]


def pops(w):
    out = []
    for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
        n = x.get_class().get_name()
        if "Pop" in n:
            out.append(n)
    return out


def ride_summary(rows):
    """Rows (t, lift top, ball z on owner, ball z elsewhere). Riding = ball centre 10-45 above the top."""
    on = [r for r in rows if r[3] is not None and 10 <= r[2] - r[1] <= 45]
    if not on:
        return None
    gap = [r[2] - r[1] for r in on]
    other = [abs(r[2] - r[3]) for r in on]
    tops = [r[1] for r in on]
    return dict(samples=len(on), top_min=min(tops), top_max=max(tops), gap_min=round(min(gap), 1),
                gap_max=round(max(gap), 1), owner_vs_other_max=round(max(other), 1),
                owner_vs_other_mean=round(sum(other) / len(other), 1))


async def run():
    if worlds():
        L.editor_request_end_play()
        for _ in range(30):
            await asyncio.sleep(0.2)
            if not worlds():
                break
    L.load_level(MAP)
    await asyncio.sleep(0.5)
    logs = glob.glob("G:/Documents/Projects/BallMania/Saved/Logs/BallMania*.log")
    log_path = max(logs, key=os.path.getmtime)
    start_size = os.path.getsize(log_path)

    st = u.get_default_object(u.LevelEditorPlaySettings)
    old_n = st.get_editor_property("play_number_of_clients")
    st.set_editor_property("play_number_of_clients", N)
    st.set_editor_property("play_net_mode", u.PlayNetMode.PIE_LISTEN_SERVER)
    st.set_editor_property("run_under_one_process", True)
    L.editor_request_begin_play()
    for _ in range(80):
        await asyncio.sleep(0.5)
        ws = worlds()
        if len(ws) >= N and all(mypawn(w) for w in ws):
            break
    ws = worlds()
    srv = next(w for w in ws if u.GameplayStatics.get_game_mode(w))
    cli = [w for w in ws if w != srv]
    gm = u.GameplayStatics.get_game_mode(srv)
    gs = u.GameplayStatics.get_game_state(srv)
    for w in ws:
        u.SystemLibrary.execute_console_command(w, "p.NetShowCorrections 1")
        if LAG:
            u.SystemLibrary.execute_console_command(w, "NetEmulation.PktLag %d" % LAG)
    if gp(gs, "LobbyOpen"):
        gm.call_method("StartMatch")
    await asyncio.sleep(0.5)
    if gp(gs, "Phase") != 1:
        gm.call_method("StartRound")
    await asyncio.sleep(0.3)

    wname = {srv.get_path_name(): "host"}
    for i, w in enumerate(cli):
        wname[w.get_path_name()] = "c%d" % (i + 1)
    cap = max(1, N // 2)
    strikes = {}          # seq -> dict
    last_charge = {}      # world -> (now, LocalCharge, StrikeSeq)
    fired_seen = {}       # (world, bolt name) -> True
    lift_gap = []         # max |host z - client z| per lift sample
    ride = []             # (t, host_now, lift top z, ball z on host, ball z on c1)
    shaft = None
    lifts_srv = sorted(actors(srv, "BP_MovingPlatform"), key=lambda a: a.get_name())
    shaft2 = None
    ride2 = []            # client 1 rides lift 1: (t, lift top on c1, ball z on c1, same ball on host)
    if lifts_srv:
        shaft = lifts_srv[0].get_actor_location()
        shaft2 = lifts_srv[-1].get_actor_location()
    max_z = {}
    t0 = time.monotonic()
    t = 0.0
    while t < SECONDS:
        t = time.monotonic() - t0
        if gp(gs, "Phase") not in (1,):
            if t > 5:
                break
        seq = gp(gs, "StrikeSeq", 0)
        if seq and seq not in strikes:
            balls = list(gp(gs, "StrikeBalls", []) or [])
            pool = [p for p in actors(srv, "BP_LR_Ball") if gp(p, "player_state")]
            strikes[seq] = dict(t=round(t, 1), tl=gp(gs, "TimeLeft"), n=len(balls), pool=len(pool), cap=cap,
                                at=round(gp(gs, "StrikeAt", 0), 3), fired={}, bar={}, pops={}, stun=False)
        for w in ws:
            g = u.GameplayStatics.get_game_state(w)
            if not g:
                continue
            now = g.get_server_world_time_seconds()
            lc = gp(g, "LocalCharge", -1)
            sq = gp(g, "StrikeSeq", 0)
            k = wname[w.get_path_name()]
            for b in actors(w, "BP_LR_Bolt"):
                key = (k, b.get_name())
                if gp(b, "bFired") and key not in fired_seen:
                    fired_seen[key] = True
                    s = strikes.get(sq)
                    if s is not None:
                        s["fired"].setdefault(k, []).append(round(now - gp(b, "StrikeAt", 0), 3))
                        pc = last_charge.get(k)
                        s["bar"][k] = round(pc[1], 3) if pc else None
            last_charge[k] = (now, lc, sq)
            s = strikes.get(sq)
            if s is not None and now > s["at"] and now < s["at"] + 1.0:
                pp = pops(w)
                if pp:
                    s["pops"][k] = max(s["pops"].get(k, 0), len(pp))
        s = strikes.get(seq)
        if s is not None and not s["stun"]:
            nows = gs.get_server_world_time_seconds()
            for p in actors(srv, "BP_LR_Ball"):
                if gp(p, "StunUntil", 0) > nows:
                    s["stun"] = True
                    s["stun_at"] = round(nows - s["at"], 3)
        # lifts in sync between host and each client
        lc_ = {wname[w.get_path_name()]: sorted(actors(w, "BP_MovingPlatform"), key=lambda a: a.get_name()) for w in ws}
        for k, ls in lc_.items():
            if k == "host":
                continue
            for a, b in zip(lc_["host"], ls):
                za = gp(a, "Platform").get_world_location().z
                zb = gp(b, "Platform").get_world_location().z
                lift_gap.append(abs(za - zb))
        # host rides lift 0; everyone else heads for the dome or wanders
        for idx, w in enumerate(ws):
            p = mypawn(w)
            if not p:
                continue
            loc = p.get_actor_location()
            k = wname[w.get_path_name()]
            max_z[k] = max(max_z.get(k, -1e9), round(loc.z))
            if w == srv and shaft is not None:
                tx, ty = shaft.x, shaft.y
            elif cli and w == cli[0] and shaft2 is not None:
                tx, ty = shaft2.x, shaft2.y
            elif idx % 2:
                a = t * 0.5 + idx
                tx, ty = math.cos(a) * 200, math.sin(a) * 200
            else:
                a = t * 0.3 + idx
                tx, ty = math.cos(a) * 2200, math.sin(a) * 2200
            vx, vy = tx - loc.x, ty - loc.y
            d = math.hypot(vx, vy)
            if d > 60:
                p.add_movement_input(u.Vector(vx / d, vy / d, 0.0), 1.0, False)
        if lifts_srv and int(t * 10) % 2 == 0:
            top = gp(lifts_srv[0], "Platform").get_world_location().z
            hp = mypawn(srv)
            cz = None
            for p in actors(cli[0], "BP_LR_Ball"):
                if hp and gp(p, "player_state") and gp(hp, "player_state") and \
                        gp(p, "player_state").get_player_name() == gp(hp, "player_state").get_player_name():
                    cz = round(p.get_actor_location().z)
            if hp:
                hl = hp.get_actor_location()
                if math.hypot(hl.x - shaft.x, hl.y - shaft.y) < 200:
                    ride.append((round(t, 2), round(top), round(hl.z), cz))
        if lifts_srv and cli:
            cp = mypawn(cli[0])
            cl = sorted(actors(cli[0], "BP_MovingPlatform"), key=lambda a: a.get_name())
            if cp and cl:
                q = cp.get_actor_location()
                if math.hypot(q.x - shaft2.x, q.y - shaft2.y) < 200:
                    hz = None
                    for p in actors(srv, "BP_LR_Ball"):
                        if gp(p, "player_state") and gp(cp, "player_state") and \
                                gp(p, "player_state").get_player_name() == gp(cp, "player_state").get_player_name():
                            hz = round(p.get_actor_location().z)
                    ride2.append((round(t, 2), round(gp(cl[-1], "Platform").get_world_location().z), round(q.z, 1), hz))
        await asyncio.sleep(0)

    # pose snapshot for captures is taken by the caller; stop now
    L.editor_request_end_play()
    for _ in range(40):
        await asyncio.sleep(0.2)
        if not worlds():
            break
    st.set_editor_property("play_number_of_clients", old_n)
    with open(log_path, encoding="utf-8", errors="replace") as f:
        f.seek(start_size)
        added = f.read()
    lines = added.splitlines()
    rt = [l.strip()[:300] for l in lines if "Blueprint Runtime Error" in l or "Accessed None" in l]
    corr = [l.strip()[:260] for l in lines if "Server: Error for" in l or "ClientAdjust" in l]
    fun = [l.strip()[-160:] for l in lines if "FUN|" in l and ("STRIKE" in l.upper() or "BOLT" in l.upper())]
    # ride summary: gap between ball centre and lift top while in the shaft
    gaps = [r[2] - r[1] for r in ride]
    return dict(
        N=N, lag=LAG, seconds=round(t, 1), cap=cap,
        strikes=[dict(seq=k, **v) for k, v in sorted(strikes.items())],
        over_cap=[k for k, v in strikes.items() if v["n"] > cap or v["n"] >= max(2, v["pool"])],
        lift_gap_max=round(max(lift_gap), 1) if lift_gap else None,
        lift_gap_mean=round(sum(lift_gap) / len(lift_gap), 2) if lift_gap else None,
        ride_samples=len(ride), ride_gap_min=min(gaps) if gaps else None, ride_gap_max=max(gaps) if gaps else None,
        ride_summary=ride_summary(ride), max_z=max_z,
        ride2_samples=len(ride2), ride2_summary=ride_summary(ride2),
        runtime_errors=rt[:15], runtime_error_count=len(rt), corrections=len(corr), corr_sample=corr[:5],
        fun=fun[:10],
    )

await run()
