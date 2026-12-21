"""Fixed-input tests for the shared bump referee, launch hand-off and boost rules.

Takeover rewrite, 21 December 2026. Phase B only (editor free, no other play session).
Runs inside the editor's Python, e.g.

    python Tools/mp_test/run.py Tools/mp_test/collision_referee.py      (helpers.py is prepended; harmless)

with these globals set at the top of a copy, or injected before the text:

    COLLISION_PHASE  = "before" | "after"       # before = graphs as they are today
    COLLISION_SUITE  = "two" | "three" | "boost"
    COLLISION_LAGS   = [0, 50, 150]             # NetEmulation.PktLag on every window: ONE-WAY ms
    COLLISION_MAP    = "/Game/BallMania/Maps/Playground"     (Sumo for the boost suite)
    COLLISION_TRIALS = 4                        # per case and lag (three-ball cases use 6)
    COLLISION_PARK   = (0, 700)                 # where the idle host waits in remote-only cases

Every input is fixed: each ball is pushed along a set direction from a set start, on the machine
that owns it, every frame, from one clock. Nothing steers from what it sees, because chasing
drivers in this project steered by stale views of their own position and invented biases.

Writes Saved/collision/runs/<phase>/<suite>.json and returns its path.

Per trial it records: the first bump after the inputs start (named initiator and victim, contact
time, imbalance, every candidate the referee weighed, hook lists), both launches, and, between a
log marker at the hit and one 600 ms later, every '*** Server: Error for' line per ball (count
and peak, in cm) plus frames where the host ignored a ball's movement checks. Before the fix
there is no referee: the named victim is reconstructed from the host's samples one frame before
the bump with the old formula, and marked as reconstructed.
"""
import asyncio
import json
import math
import os
import time
import uuid
import traceback
import unreal as u

PHASE = globals().get("COLLISION_PHASE", "after")
SUITE = globals().get("COLLISION_SUITE", "two")
LAGS = list(globals().get("COLLISION_LAGS", [0, 50, 150]))
TEST_MAP = globals().get("COLLISION_MAP", "/Game/BallMania/Maps/Playground")   # flat floor to ~1500 cm
HOOK = bool(globals().get("COLLISION_HOOK", False))     # turn the game's contact hook on (minigame maps only)
TRIALS = int(globals().get("COLLISION_TRIALS", 4))
WINDOW = float(globals().get("COLLISION_WINDOW", 0.6))  # seconds watched after each hit (brief: 600 ms)
PARK = tuple(globals().get("COLLISION_PARK", (-900, -900)))   # where an idle host waits; must be on the floor
OUT = "G:/Documents/Projects/BallMania/Saved/collision/runs/%s/" % PHASE
if globals().get("COLLISION_OUTNAME"):
    OUT = OUT[:-1] + "_" + COLLISION_OUTNAME + "/"
LOGDIR = "G:/Documents/Projects/BallMania/Saved/Logs/"

GS_ = u.GameplayStatics
LVL = u.get_editor_subsystem(u.LevelEditorSubsystem)
ED = u.get_editor_subsystem(u.UnrealEditorSubsystem)
V = u.Vector
TOKEN = uuid.uuid4().hex[:8]


# ------------------------------------------------------------------ small helpers

def _pie():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


def _gp(o, n, d=None):
    try:
        return o.get_editor_property(n)
    except Exception:
        return d


def _pid(pawn):
    ps = _gp(pawn, "player_state")
    if not ps:
        return None
    for f in ("get_player_id",):
        if hasattr(ps, f):
            return getattr(ps, f)()
    return _gp(ps, "player_id")


def _v(v):
    return None if v is None else [round(float(v.x), 1), round(float(v.y), 1), round(float(v.z), 1)]


def _log_path():
    logs = [LOGDIR + f for f in os.listdir(LOGDIR) if f.startswith("BallMania") and f.endswith(".log")]
    return max(logs, key=os.path.getmtime)


def _mark(text):
    u.log("COLLMARK|%s|%s" % (TOKEN, text))


def _slice(start, end):
    """Log lines between two of this run's markers."""
    lines, on = [], False
    with open(_log_path(), encoding="utf-8", errors="replace") as f:
        for line in f:
            if "COLLMARK|%s|%s" % (TOKEN, start) in line:
                on = True
                continue
            if on and "COLLMARK|%s|%s" % (TOKEN, end) in line:
                break
            if on:
                lines.append(line.rstrip())
    return lines


def _corrections(lines, names):
    out = {lbl: {"count": 0, "peak_cm": 0.0} for lbl in names.values()}
    other = 0
    for line in lines:
        if "Server: Error for" not in line:
            continue
        who = next((lbl for n, lbl in names.items() if n in line), None)
        try:
            cm = float(line.split(" is ")[1].split()[0])
        except Exception:
            cm = 0.0
        if who:
            out[who]["count"] += 1
            out[who]["peak_cm"] = round(max(out[who]["peak_cm"], cm), 1)
        else:
            other += 1
    out["unmatched"] = other
    return out


def _bumpref(lines, names):
    rows = []
    for line in lines:
        if "BUMPREF|" not in line:
            continue
        parts = line[line.index("BUMPREF|"):].split("|")
        rows.append([names.get(p, p) for p in parts[1:]])
    return rows


def _errors(lines):
    return [l[-240:] for l in lines if "Blueprint Runtime Error" in l or "Accessed None" in l][:10]


# ------------------------------------------------------------------ session

class Session:
    def __init__(self, players):
        self.players = players
        self.started = False

    async def __aenter__(self):
        assert not _pie(), "another play session is running: not touching it"
        self.owned = set()
        try:
            return await self._enter()
        except BaseException:
            if self.started and not self.owned:
                self.owned = {w.get_path_name() for w in _pie()}   # we started it a moment ago
            await self.__aexit__()
            raise

    async def _enter(self):
        self.prev_map = ED.get_editor_world().get_path_name().split(".")[0]
        if self.prev_map != TEST_MAP:
            dirty = [p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
            assert not dirty, "unsaved maps %s: not loading the test map" % dirty
            LVL.load_level(TEST_MAP)
            await asyncio.sleep(1.0)
        st = u.get_default_object(u.LevelEditorPlaySettings)
        self.prev = {k: _gp(st, k) for k in ("play_number_of_clients", "play_net_mode", "run_under_one_process")}
        st.set_editor_property("play_number_of_clients", self.players)
        st.set_editor_property("play_net_mode", u.PlayNetMode.PIE_LISTEN_SERVER)
        st.set_editor_property("run_under_one_process", True)
        LVL.editor_request_begin_play()
        self.started = True
        for _ in range(120):
            await asyncio.sleep(0.25)
            ws = _pie()
            if len(ws) >= self.players and all(GS_.get_player_pawn(w, 0) for w in ws):
                break
        self.worlds = _pie()
        self.owned = {w.get_path_name() for w in self.worlds}
        self.lag_ms = 0
        assert len(self.worlds) == self.players, "expected %d windows, got %d" % (self.players, len(self.worlds))
        self.srv = next(w for w in self.worlds if GS_.get_game_mode(w))
        for attempt in range(40):
            if self.match():
                break
            await asyncio.sleep(0.25)
        assert len(self.seats) == self.players, "could not match every window to its server ball"
        # test map clean-up, in the play session only (nothing is saved): wandering AI balls would join contacts
        self.cleared = 0
        for a in GS_.get_all_actors_of_class(self.srv, u.Character):
            if "WanderBall" in a.get_class().get_name():
                a.destroy_actor()
                self.cleared += 1
        self.gm = GS_.get_game_mode(self.srv)
        return self

    def match(self):
        self.seats = {}
        server_pawns = [p for p in GS_.get_all_actors_of_class(self.srv, u.Character)]
        for i, w in enumerate([self.srv] + [w for w in self.worlds if w != self.srv]):
            pc = GS_.get_player_controller(w, 0)
            own = pc.get_controlled_pawn() if pc else None
            pid = _pid(own) if own else None
            srvp = next((p for p in server_pawns if pid is not None and _pid(p) == pid), None)
            if srvp is None or srvp.get_controller() is None:
                return False
            lbl = "host" if i == 0 else "c%d" % i
            self.seats[lbl] = dict(world=w, pc=pc, own=own, srv=srvp, srv_pc=srvp.get_controller())
        self.names = {s["srv"].get_name(): lbl for lbl, s in self.seats.items()}
        return len(self.seats) == self.players

    async def start_round(self):
        gs = GS_.get_game_state(self.srv)
        if _gp(gs, "Phase") is None:
            return "no rounds on this map"
        for _ in range(40):
            if _gp(gs, "Phase") == 1 and not any(_gp(s["srv"], "Frozen") for s in self.seats.values()):
                return True
            if _gp(gs, "Phase") == 0:
                self.gm.call_method("StartMatch")
                self.gm.call_method("StartRound")
            await asyncio.sleep(0.25)
        return False

    def lag(self, ms):
        for w in self.worlds:
            u.SystemLibrary.execute_console_command(w, "NetEmulation.PktLag %d" % ms)
            u.SystemLibrary.execute_console_command(w, "p.NetShowCorrections 1")

    async def __aexit__(self, *exc):
        if self.started:
            now = {w.get_path_name() for w in _pie()}
            # a round end can travel our own session to another map (new world names); the editor is
            # ours for the whole run and no other session was running at the start, so same size = ours
            travelled = now and len(now) == len(self.owned) and all("UEDPIE_" in n for n in now)
            if now and (now <= self.owned or travelled):
                for w in _pie():
                    try:
                        u.SystemLibrary.execute_console_command(w, "NetEmulation.PktLag 0")
                    except Exception:
                        pass
                LVL.editor_request_end_play()
                for _ in range(40):
                    await asyncio.sleep(0.25)
                    if not _pie():
                        break
            st = u.get_default_object(u.LevelEditorPlaySettings)
            for k, v in self.prev.items():
                if v is not None:
                    st.set_editor_property(k, v)
        if not _pie() and getattr(self, "prev_map", TEST_MAP) != TEST_MAP:
            LVL.load_level(self.prev_map)
        return False


# ------------------------------------------------------------------ trial machinery

def _referee(sess):
    for a in GS_.get_all_actors_of_class(sess.srv, u.Actor):
        if "BP_BumpReferee" in a.get_class().get_name():
            return a
    return None


def _place(seat, xy, z):
    for p in (seat["srv"], seat["own"]):
        p.set_actor_location(V(xy[0], xy[1], z), False, True)
        cm = _gp(p, "character_movement")
        if cm:
            cm.stop_movement_immediately()


def _sample(sess):
    try:
        return _sample1(sess)
    except Exception:
        # a ball was destroyed (fell off and respawned): match the windows to their balls again
        sess.respawns = getattr(sess, "respawns", 0) + 1
        sess.match()
        return _sample1(sess)


def _sample1(sess):
    out = {}
    for lbl, s in sess.seats.items():
        p = s["srv"]
        cm = _gp(p, "character_movement")
        out[lbl] = dict(pos=p.get_actor_location(), lastvel=_gp(p, "LastVelocity"), bounce=_gp(p, "LastBounceTime", -1.0),
                        launch=_gp(p, "LaunchOut"), ignore=bool(_gp(cm, "ignore_client_movement_error_checks_and_correction", False)),
                        lch=(_gp(p, "LchAcks", 0), _gp(p, "LchTimeouts", 0), _gp(p, "LchLegacy", 0), _gp(p, "LchSnaps", 0), _gp(p, "LchSnapRefused", 0)))
    return out


def _legacy_victim(prev, a, b):
    """The old handler's roles, from the host's sample one frame before the bump (reconstruction)."""
    pa, pb = prev[a]["pos"], prev[b]["pos"]
    n = V(pa.x - pb.x, pa.y - pb.y, 0.0)
    ln = math.hypot(n.x, n.y) or 1.0
    n = V(n.x / ln, n.y / ln, 0.0)
    va, vb = prev[a]["lastvel"], prev[b]["lastvel"]
    app_a = max(-(va.x * n.x + va.y * n.y), 0.0)
    app_b = max(vb.x * n.x + vb.y * n.y, 0.0)
    imb = (app_a - app_b) / max(app_a + app_b, 1.0)
    return dict(imbalance=round(imb, 3), initiator=a if imb > 0.2 else (b if imb < -0.2 else None),
                victim=b if imb > 0.2 else (a if imb < -0.2 else None), reconstructed=True)


async def trial(sess, z, case, layout, drives, label, settle=None):
    """layout: {seat: (x, y)}; drives: [(seat, (dx, dy), delay_s)] in the order they are fed."""
    label = "L%d_%s" % (sess.lag_ms, label)      # log markers must be unique across lags
    ref = _referee(sess)
    # place, let moves still in flight land, and place again until every copy is where it should be:
    # a client's in-flight moves from before the placement can otherwise move its ball by tens of cm
    start_err = None
    for attempt in range(5):
        for lbl, xy in layout.items():
            _place(sess.seats[lbl], xy, z)
        await asyncio.sleep(settle or 0.6 + 2 * sess.lag_ms / 1000.0)
        start_err = {}
        for lbl, xy in layout.items():
            for side in ("srv", "own"):
                loc = sess.seats[lbl][side].get_actor_location()
                start_err["%s_%s" % (lbl, side)] = round(math.hypot(loc.x - xy[0], loc.y - xy[1]), 1)
        if max(start_err.values()) <= 3.0:
            break
    seq0 = _gp(ref, "BumpSeq", 0) if ref else 0
    s0 = _sample(sess)
    _mark("T%s" % label)
    t0, prev, hit = time.monotonic(), s0, None
    peak = {l: 0 for l in layout}
    while time.monotonic() - t0 < 1.6 and hit is None:
        dt = time.monotonic() - t0
        for lbl, d, delay in drives:
            if dt >= delay:
                sess.seats[lbl]["own"].add_movement_input(V(d[0], d[1], 0.0), 1.0, False)
        await asyncio.sleep(0)
        cur = _sample(sess)
        for l in layout:
            vv = sess.seats[l]["srv"].get_velocity()
            peak[l] = max(peak[l], round(math.hypot(vv.x, vv.y)))
        ref = ref or _referee(sess)
        bumped = (ref and _gp(ref, "BumpSeq", 0) > seq0) if PHASE.endswith("after") else \
            any(cur[l]["bounce"] > s0[l]["bounce"] for l in layout)
        if bumped:
            hit = dict(at=round(time.monotonic() - t0, 3), prev=prev, cur=cur)
        else:
            prev = cur
    _mark("H%s" % label)
    ignored = {l: 0 for l in sess.seats}
    end = time.monotonic() + WINDOW
    while time.monotonic() < end:
        await asyncio.sleep(0)
        for l, s in _sample(sess).items():
            ignored[l] += int(s["ignore"])
    _mark("E%s" % label)
    await asyncio.sleep(0.3)
    whole, after = _slice("T" + label, "E" + label), _slice("H" + label, "E" + label)
    end_s = _sample(sess)
    gs = GS_.get_game_state(sess.srv)
    rec = dict(case=case, label=label, layout=layout, drives=drives, hit=bool(hit), start_err_cm=start_err, window_s=WINDOW,
               diag=dict(start={l: _v(s0[l]["pos"]) for l in sess.seats}, end={l: _v(end_s[l]["pos"]) for l in sess.seats},
                         peak_speed=peak, phase=_gp(gs, "Phase"), frozen={l: _gp(s["srv"], "Frozen") for l, s in sess.seats.items()}),
               corrections_600ms=_corrections(after, sess.names), ignored_frames_600ms=ignored,
               runtime_errors=_errors(whole))
    if not hit:
        return rec
    bounced = [l for l in layout if hit["cur"][l]["bounce"] > s0[l]["bounce"]]
    rec["launches"] = {l: _v(hit["cur"][l]["launch"]) for l in bounced}
    if PHASE.endswith("after"):
        rows = _bumpref(whole, sess.names)
        commit = next((r for r in rows if r[0] == "COMMIT"), None)
        rec["candidates"] = [r for r in rows if r[0] == "CAND" and commit and r[1] == commit[1]]
        rec["hook"] = [r for r in rows if r[0] == "HOOK"]
        # the first COMMIT after the inputs began: [COMMIT, seq, now, A, B, contact time, imbalance,
        # closing, group size, launch A, launch B]; A and B are already seat labels
        rec["commit"] = commit
        ref = _referee(sess)
        if ref:
            # the last judged contact's samples (the commit's, when the group had one contact)
            rec["judged"] = {k: (_v(_gp(ref, k)) if k not in ("JT", "LastHold") else round(float(_gp(ref, k, 0.0)), 4))
                             for k in ("JPA", "JPB", "JVA", "JVB", "JN", "JT", "LastHold")}
        rec["held_frames"] = {l: _gp(s["srv"], "LchHeldFrames", 0) for l, s in sess.seats.items()}
        if commit:
            imb = float(commit[6])
            rec["initiator"] = commit[3] if imb > 0.2 else (commit[4] if imb < -0.2 else None)
            rec["victim"] = commit[4] if imb > 0.2 else (commit[3] if imb < -0.2 else None)
            rec["imbalance"] = round(imb, 3)
        lch = {l: [b - a for a, b in zip(s0[l]["lch"], _sample(sess)[l]["lch"])] for l in sess.seats}
        rec["handoff_acks_timeouts_legacy_snaps_refused"] = lch
    elif len(bounced) >= 2:
        rec.update(_legacy_victim(hit["prev"], bounced[0], bounced[1]))
        rec["legacy_samples"] = {l: dict(pos=_v(hit["prev"][l]["pos"]), lastvel=_v(hit["prev"][l]["lastvel"])) for l in bounced}
        # the outcome itself: the old formula knocks the victim 1.5x and the initiator 0.6x, so the
        # ball launched clearly harder is the one the host treated as the victim
        mags = {l: math.hypot(*rec["launches"][l][:2]) for l in bounced}
        a, b = bounced[0], bounced[1]
        hi, lo = (a, b) if mags[a] >= mags[b] else (b, a)
        rec["victim_by_launch"] = hi if mags[hi] > 1.15 * max(mags[lo], 1.0) else None
        rec["initiator_by_launch"] = lo if rec["victim_by_launch"] else None
    return rec


# ------------------------------------------------------------------ suites

def _dist(sess):
    """Start distance: radius-aware, so mirrored balls meet near the middle."""
    r = sess.seats["host"]["srv"].get_editor_property("capsule_component").get_scaled_capsule_radius()
    return r, 220.0 + 2 * r


async def suite_two(sess, z):
    r, d = _dist(sess)
    out = []
    for i in range(TRIALS):
        L, R = ("host", "c1") if i % 2 == 0 else ("c1", "host")
        out.append(await trial(sess, z, "head_on", {L: (-d, 0), R: (d, 0)}, [(L, (1, 0), 0), (R, (-1, 0), 0)], "ho%d" % i))
        att, vic = ("host", "c1") if i % 2 == 0 else ("c1", "host")
        out.append(await trial(sess, z, "swap", {att: (-d, 0), vic: (0, 0)}, [(att, (1, 0), 0)], "sw%d" % i))
        top, bot = ("host", "c1") if i % 2 == 0 else ("c1", "host")
        out.append(await trial(sess, z, "parallel", {top: (-300, r + 45), bot: (-300, -r - 45)},
                               [(top, (0.94, -0.34), 0), (bot, (0.94, 0.34), 0)], "pa%d" % i))
    return out


async def suite_three(sess, z):
    r, d = _dist(sess)
    seats = ["host", "c1", "c2"]
    out = []
    n = max(TRIALS, 6)
    hook = False
    if PHASE.endswith("after") and HOOK:
        try:
            sess.gm.set_editor_property("bUseBumpContactHook", True)
            hook = True
        except Exception:
            pass
    for i in range(n):
        vic = seats[i % 3]
        a1, a2 = [s for s in seats if s != vic][:: (1 if (i // 3) % 2 == 0 else -1)]
        # same moment: equal distance, equal start; feed order and sides swap every other set
        out.append(await trial(sess, z, "same_frame", {vic: (0, 0), a1: (-d, 0), a2: (d, 0)},
                               [(a2, (-1, 0), 0), (a1, (1, 0), 0)], "sf%d" % i))
        # one attacker 45 ms earlier; the late one is fed first
        out.append(await trial(sess, z, "earlier", {vic: (0, 0), a1: (-d, 0), a2: (d, 0)},
                               [(a2, (-1, 0), 0.045), (a1, (1, 0), 0)], "ea%d" % i))
        # head-on pair plus a side ram timed to arrive together: victim and third ball each travel
        # t to meet; the rammer starts t + 2r above where the victim will be
        travel = d - r
        meet_x = -d + travel
        out.append(await trial(sess, z, "head_on_third", {vic: (-d, 0), a2: (d, 0), a1: (meet_x, travel + 2 * r)},
                               [(a2, (-1, 0), 0), (vic, (1, 0), 0), (a1, (0, -1), 0)], "ht%d" % i))
    # remote against remote, host parked far away
    for i in range(TRIALS):
        L, R = ("c1", "c2") if i % 2 == 0 else ("c2", "c1")
        out.append(await trial(sess, z, "remote_head_on", {L: (-d, 0), R: (d, 0), "host": PARK},
                               [(L, (1, 0), 0), (R, (-1, 0), 0)], "rh%d" % i))
        out.append(await trial(sess, z, "remote_swap", {L: (-d, 0), R: (0, 0), "host": PARK},
                               [(L, (1, 0), 0)], "rs%d" % i))
    if hook:
        sess.gm.set_editor_property("bUseBumpContactHook", False)
    return out


async def suite_game(sess, z):
    """Regression smoke in a game's own map: bumps around the host's resting spot, mid-round."""
    r, d = _dist(sess)
    c = sess.centre
    out = []
    gs = GS_.get_game_state(sess.srv)
    if _gp(gs, "Phase") not in (None, 1):
        # a knock-out ended the last round: wait for the next one (or start it) before bumping again
        for _ in range(40):
            if _gp(gs, "Phase") == 0:
                break
            await asyncio.sleep(0.25)
        out.append(dict(case="restart", ok=await sess.start_round()))
        await asyncio.sleep(1.5)
    for i in range(2):
        L, R = ("host", "c1") if i % 2 == 0 else ("c1", "host")
        out.append(await trial(sess, z, "head_on", {L: (c[0] - d, c[1]), R: (c[0] + d, c[1])},
                               [(L, (1, 0), 0), (R, (-1, 0), 0)], "gho%d" % i))
    out.append(await trial(sess, z, "swap", {"c1": (c[0] - d, c[1]), "host": (c[0], c[1])}, [("c1", (1, 0), 0)], "gsw0"))
    return out


async def _boost_once(sess, seat, call, args, wait=0.5, z=None):
    s = sess.seats[seat]
    if z is not None:
        # fresh start each probe, well inside the Sumo ring (radius ~850): both boosts run along +x
        _place(sess.seats["c1"], (-500, 0), z)
        _place(sess.seats["host"], (-500, 400), z)
        await asyncio.sleep(0.4 + 2 * sess.lag_ms / 1000.0)
    t0 = _gp(s["srv_pc"], "LastBoostTime", -1.0)
    ref0 = _gp(s["srv_pc"], "BoostRefusals", 0)
    state = dict(pawn_ok=bool(s["srv_pc"].get_controlled_pawn()), frozen=_gp(s["srv"], "Frozen"),
                 srv_can_boost=_gp(s["srv_pc"], "bCanBoost"), since_last=None)
    try:
        state["since_last"] = round(GS_.get_time_seconds(sess.srv) - float(t0), 3)
    except Exception:
        pass
    s["pc"].call_method(call, args)
    peak = 0.0
    end = time.monotonic() + wait
    while time.monotonic() < end:
        await asyncio.sleep(0)
        vel = s["srv"].get_velocity()
        peak = max(peak, math.hypot(vel.x, vel.y))
    out = dict(call=call, accepted=_gp(s["srv_pc"], "LastBoostTime", -1.0) != t0, before=state,
               server_boost_speed=round(float(_gp(s["srv_pc"], "BoostSpeed", 0.0)), 1),
               server_max_walk=round(float(_gp(_gp(s["srv"], "character_movement"), "max_walk_speed", 0.0)), 1),
               server_peak_speed=round(peak, 1), refusals=_gp(s["srv_pc"], "BoostRefusals", 0) - ref0 if PHASE.endswith("after") else None,
               client_can_boost=bool(_gp(s["pc"], "bCanBoost", False)), client_ready_at=_gp(s["pc"], "BoostReadyAt"))
    if z is not None:
        _place(sess.seats["c1"], (-500, 0), z)
        _place(sess.seats["host"], (-500, 400), z)
    return out


async def suite_boost(sess, z, frozen_first, last):
    out = dict(frozen=frozen_first)
    pc = sess.seats["c1"]["srv_pc"]
    cooldown = float(_gp(pc, "BoostCooldown", 3.0))
    want = float(_gp(pc, "BoostFixedSpeed", 0.0)) or float(_gp(pc, "maxRollSpeed", 700.0)) * float(_gp(pc, "BoostPower", 3.0)) * 0.7
    out["settings"] = dict(cooldown=cooldown, expected_speed=round(want, 1), can_boost=_gp(pc, "bCanBoost"))
    mine = sess.seats["c1"]["own"]
    two = PHASE.endswith("after")
    await asyncio.sleep(cooldown + 0.3)
    out["normal_remote"] = await _boost_once(sess, "c1", "DoBoost", (V(want, 0, 0),), z=z)
    # 0.3 s before the cooldown ends: the old host allowed 0.5 s early
    await asyncio.sleep(max(cooldown - 0.3 - 0.5 - 0.4 - 2 * sess.lag_ms / 1000.0, 0.0))
    out["early_by_0_3s"] = await _boost_once(sess, "c1", "Server_Boost", (V(1, 0, 0), mine) if two else (V(want, 0, 0),), z=z)
    await asyncio.sleep(cooldown + 0.3)
    out["normal_host"] = await _boost_once(sess, "host", "DoBoost", (V(want, 0, 0),), z=z)
    if not last:
        return out
    # destructive or one-off cases, once, at the last lag
    await asyncio.sleep(cooldown + 0.3)
    if two:
        out["stale_none"] = await _boost_once(sess, "c1", "Server_Boost", (V(1, 0, 0), None), z=z)
        await asyncio.sleep(0.3)
        out["stale_other_ball"] = await _boost_once(sess, "c1", "Server_Boost", (V(1, 0, 0), sess.seats["host"]["own"]), z=z)
        await asyncio.sleep(0.3)
    out["overspeed"] = await _boost_once(sess, "c1", "Server_Boost", (V(9999, 0, 0), mine) if two else (V(9999, 0, 0),), z=z)
    return out


async def main():
    os.makedirs(OUT, exist_ok=True)
    result = dict(phase=PHASE, suite=SUITE, map=TEST_MAP, lags=LAGS, token=TOKEN, runs={}, hook=HOOK)
    players = 3 if SUITE == "three" else 2
    try:
        async with Session(players) as sess:
            frozen = None
            if SUITE == "boost":
                # before the round starts every ball is frozen: a press must be refused and cost nothing
                sess.lag_ms = 0
                frozen = await _boost_once(sess, "c1", "TryBoost" if PHASE.endswith("after") else "DoBoost",
                                           () if PHASE.endswith("after") else (V(1000, 0, 0),))
            started = await sess.start_round()
            result["round_started"] = started
            result["wander_balls_removed"] = sess.cleared
            # resting height: spawn points are in the air, so wait until the host's ball has landed
            z, last = None, None
            for _ in range(60):
                await asyncio.sleep(0.25)
                cur = sess.seats["host"]["srv"].get_actor_location().z
                if last is not None and abs(cur - last) < 0.5:
                    z = cur + 2.0
                    break
                last = cur
            result["floor_z"] = z
            assert z is not None, "host ball never came to rest"
            hl = sess.seats["host"]["srv"].get_actor_location()
            sess.centre = (hl.x, hl.y)
            result["centre"] = sess.centre
            _mark("GAMESTART")
            for ms in LAGS:
                sess.lag_ms = ms
                sess.lag(ms)
                await asyncio.sleep(2.5 if ms else 0.5)
                if SUITE == "two":
                    result["runs"][str(ms)] = await suite_two(sess, z)
                elif SUITE == "three":
                    result["runs"][str(ms)] = await suite_three(sess, z)
                elif SUITE == "game":
                    result["runs"][str(ms)] = await suite_game(sess, z)
                    gs = GS_.get_game_state(sess.srv)
                    result["phase_after"] = _gp(gs, "Phase")
                else:
                    result["runs"][str(ms)] = await suite_boost(sess, z, frozen, ms == LAGS[-1])
                json.dump(result, open(OUT + SUITE + ".json", "w"), indent=1, default=str)
            if SUITE == "game":
                _mark("GAMEEND")
                await asyncio.sleep(0.3)
                whole = _slice("GAMESTART", "GAMEEND")
                result["session_errors"] = _errors(whole)
                result["session_corrections"] = _corrections(whole, sess.names)
    except Exception as e:

        result["error"] = repr(e)[:500] + "\n" + traceback.format_exc()[-2500:]
    result["respawns"] = getattr(locals().get("sess"), "respawns", None)
    json.dump(result, open(OUT + SUITE + ".json", "w"), indent=1, default=str)
    return OUT + SUITE + ".json"


await main()
