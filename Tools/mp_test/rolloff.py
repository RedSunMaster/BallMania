"""Networked & split-screen test driver for the shared results dice roll-off.

Run via Tools/mp_test/run.py (with editor open and idle):
    python Tools/mp_test/run.py Tools/mp_test/rolloff.py

Set SUITE to 'core', 'modes', 'fairness', 'split', 'regression', 'extra', or 'all'.
Results are written to Saved/rolloff/results_<SUITE>.json after every case.
Safety:
  - Refuses to start if PIE is already running or if there are unsaved dirty map packages.
  - Captures owned game instances and stops ONLY its own PIE session.
  - Restores PIE settings and NetEmulation.PktLag 0 in finally.
  - Checks newest Saved/Logs/BallMania*.log for zero Blueprint Runtime Errors added.
"""
import asyncio
import base64
import glob
import math
import os
import time
import unreal as u

import json
SUITE = "core"  # 'core', 'modes', 'fairness', 'split', 'regression', 'extra', or 'all'

OUT_DIR = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "rolloff/"
os.makedirs(OUT_DIR, exist_ok=True)

# Results are written after every case, so a failure part way keeps what already ran.
REPORT = {}


def _flush():
    open(OUT_DIR + f"results_{SUITE}.json", "w", encoding="utf-8").write(json.dumps(REPORT, indent=1, default=str))


class _Rec(list):
    def __init__(self, suite):
        super().__init__()
        REPORT[suite] = self

    def append(self, item):
        super().append(item)
        _flush()


def _newest_log():
    files = glob.glob(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "Logs/BallMania*.log")
    return max(files, key=os.path.getmtime) if files else None


def _bp_errors_since(log_path, offset):
    if not log_path or not os.path.exists(log_path):
        return []
    with open(log_path, "rb") as f:
        f.seek(offset)
        text = f.read().decode("utf-8", errors="replace")
    return [ln.strip() for ln in text.splitlines() if "Blueprint Runtime Error" in ln]


def _check_clean_editor():
    assert not worlds(), "Another PIE session is already running; refusing to touch it"
    dirty = u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    assert not dirty, f"Unsaved map packages present: {dirty}"


async def _shot_out(w, name, res=1280):
    r = await call_tool("SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport",
                        world={"refPath": w.get_path_name()}, maxResolution=res)
    path = OUT_DIR + name + ".png"
    open(path, "wb").write(base64.b64decode(r["image"]["data"]))
    return path


def _ps_list(w=None):
    return list(gp(gs(w), "player_array") or [])


def _rolloff_comp():
    comp = gp(gm(), "RollOff")
    return comp if comp and comp != "ERR" else None


def _score_comp():
    for c in gm().get_components_by_class(u.ActorComponent):
        if "BP_MGModule_Score" in c.get_class().get_name():
            return c
    return None


async def _open_and_start(map_path, players, lag_ms=0):
    _check_clean_editor()
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    orig = {k: gp(settings, k) for k in (
        "play_number_of_clients", "play_net_mode", "run_under_one_process",
        "new_window_width", "new_window_height", "client_window_width", "client_window_height"
    )}
    settings.set_editor_property("client_window_width", 1280)
    settings.set_editor_property("client_window_height", 718)
    L.load_level(map_path)
    await asyncio.sleep(0.4)
    assert await start_pie(players), f"PIE failed to start {players} players on {map_path}"
    owned_gis = {u.GameplayStatics.get_game_instance(w) for w in worlds()}
    if lag_ms > 0:
        set_lag(lag_ms, False)
    return orig, owned_gis


async def _stop_owned(orig, owned_gis):
    live_gis = {u.GameplayStatics.get_game_instance(w) for w in worlds()}
    if worlds() and live_gis.issubset(owned_gis):
        stop_pie(orig.get("play_number_of_clients", 2))
        for _ in range(120):
            await asyncio.sleep(0.1)
            if not worlds():
                break
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    for k, v in orig.items():
        settings.set_editor_property(k, v)


async def _enter_play():
    g, s = gm(), gs()
    if gp(s, "Phase") == 0:
        g.call_method("StartMatch")
        await asyncio.sleep(0.25)
    if gp(s, "Phase") == 0:
        g.call_method("StartRound")
    for _ in range(60):
        if gp(gs(), "Phase") == 1:
            return
        await asyncio.sleep(0.1)
    raise AssertionError(f"Failed to enter Phase 1 (Phase={gp(gs(), 'Phase')})")


def _throw_all():
    """Stand-in for every waiting tied player pressing {jump} (D15): the server-side ThrowFor."""
    comp = _rolloff_comp()
    n = 0
    if comp is not None and gp(gs(), "RollOffState") == 2:
        for p in _ps_list():
            if gp(p, "bRollWaiting"):
                comp.call_method("ThrowFor", (p,))
                n += 1
    return n


async def _wait_settled(timeout=40.0, auto_throw=True):
    t0 = time.monotonic()
    seen_states = []
    while time.monotonic() - t0 < timeout:
        st = gp(gs(), "RollOffState")
        if not seen_states or seen_states[-1] != st:
            seen_states.append(st)
        if auto_throw and st == 2:
            _throw_all()
        if gp(gs(), "Phase") == 2 and st in (0, 5):
            if len(list(gp(gs(), "FinalOrder") or [])) > 0 or len(_ps_list()) == 0:
                await asyncio.sleep(0.55)  # allow full replication at 150 ms one-way lag
                return seen_states
        await asyncio.sleep(0.05)
    raise AssertionError(f"Roll-off did not settle within {timeout}s; states={seen_states}")


def _assert_all_worlds_agree():
    ref = None
    for w in worlds():
        s = gs(w)
        order = [gp(p, "BallIndex") for p in (gp(s, "FinalOrder") or [])]
        rows = sorted(
            (gp(p, "BallIndex"), gp(p, "Placement"), gp(p, "ResolvedRank"), gp(p, "RollFace"), gp(p, "CookiesWon"))
            for p in _ps_list(w)
        )
        snap = (gp(s, "RollOffState"), gp(s, "RollOffRound"), gp(s, "bRollOffDraw"), order, rows)
        if ref is None:
            ref = snap
        else:
            assert snap == ref, f"Replication mismatch on {w.get_name()}: {snap} != {ref}"
    return ref


def _set_scores_by_order(scores):
    sc = _score_comp()
    assert sc is not None, "No BP_MGModule_Score on this game mode"
    pcs = list(u.GameplayStatics.get_all_actors_of_class(srv(), u.PlayerController))
    for i, val in enumerate(scores):
        if i < len(pcs) and val != 0:
            sc.call_method("AddScore", (pcs[i], int(val)))


async def _run_score_tie_case(name, scores, forced_rolls=None, lag_ms=0, shot_tag=None, expect_rolloff=True, check_new_round=False):
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", len(scores), lag_ms=lag_ms)
    try:
        await _enter_play()
        _set_scores_by_order(scores)
        await asyncio.sleep(0.15)
        t_finish = time.monotonic()
        gm().call_method("FinishMinigame")
        if forced_rolls:
            comp = _rolloff_comp()
            assert comp is not None
            for face in forced_rolls:
                comp.call_method("DevPushRoll", (int(face),))
        if shot_tag and expect_rolloff:
            for _ in range(100):
                if gp(gs(), "RollOffState") == 2:
                    await asyncio.sleep(0.55)
                    client = next((w for w in worlds() if w != srv()), srv())
                    await _shot_out(client, shot_tag + "_rolling")
                    break
                await asyncio.sleep(0.05)
        states = await _wait_settled()
        snap = _assert_all_worlds_agree()
        if shot_tag:
            await asyncio.sleep(1.25)  # let cookie count-up finish for clean settled shot
            client = next((w for w in worlds() if w != srv()), srv())
            await _shot_out(client, shot_tag + "_settled")
        if expect_rolloff:
            assert 5 in states and snap[0] == 5, (name, states, snap)
        else:
            assert snap[0] == 0 and states == [0], (name, states, snap)
        elapsed_to_new_round = None
        if check_new_round:
            for _ in range(300):
                if gp(gs(), "Phase") == 0:
                    elapsed_to_new_round = round(time.monotonic() - t_finish, 2)
                    break
                await asyncio.sleep(0.1)
            assert elapsed_to_new_round is not None, "Did not transition to NewRound"
            assert gp(gs(), "RollOffState") == 0 and len(list(gp(gs(), "FinalOrder") or [])) == 0
        return dict(case=name, lag=lag_ms, states=states, snap=snap, new_round_s=elapsed_to_new_round)
    finally:
        await _stop_owned(orig, owned)


async def test_core():
    res = _Rec("core")
    # 1. Two-way tie for 1st (host+c1 tied, c2 3rd) at 0 ms and 150 ms, plus swapped (c1+c2 tied, host 3rd)
    for lag in (0, 150):
        r = await _run_score_tie_case("two_way_first", [10, 10, 7], lag_ms=lag,
                                      shot_tag="tie_two_way" if lag == 0 else None)
        rows = r["snap"][4]
        assert sorted(x[1] for x in rows) == [1, 1, 3], f"Shared Placement mutated: {rows}"
        assert sorted(x[2] for x in rows) == [1, 2, 3], f"ResolvedRank invalid: {rows}"
        assert sorted(x[4] for x in rows) == [5, 7, 10], f"CookiesWon invalid: {rows}"
        third = [x for x in rows if x[1] == 3][0]
        assert third[3] == 0 and third[2] == 3, f"3rd place rolled or moved: {third}"
        res.append(r)

    # Swapped: remote clients tied for 1st, host is 3rd (at 150 ms lag)
    r = await _run_score_tie_case("two_way_remotes_tied", [7, 10, 10], lag_ms=150)
    rows = r["snap"][4]
    assert sorted(x[1] for x in rows) == [1, 1, 3] and sorted(x[2] for x in rows) == [1, 2, 3], rows
    res.append(r)

    # 2. Three-way tie with partial re-roll (6, 4, 4 -> then 5, 2)
    r = await _run_score_tie_case("three_way_partial", [10, 10, 10], forced_rolls=[6, 4, 4, 5, 2],
                                  lag_ms=150, shot_tag="tie_three_way")
    assert r["snap"][1] == 2, f"Expected 2 roll rounds: {r}"
    # Verify the player who rolled 6 stayed 1st (even though another rolled 5 in round 2)
    r6 = [x for x in r["snap"][4] if x[3] == 6][0]
    assert r6[2] == 1, f"Round 1 sole high roller lost 1st: {r['snap'][4]}"
    res.append(r)

    # 3. Tie for 2nd only (20, 10, 10)
    r = await _run_score_tie_case("tie_second_only", [20, 10, 10], lag_ms=0)
    first = [x for x in r["snap"][4] if x[1] == 1][0]
    assert first[2] == 1 and first[3] == 0, f"Sole 1st place rolled or lost 1st: {first}"
    res.append(r)

    # 4. Two tied groups at once (10, 10, 5, 5): lower group rolls 6,5 vs upper 1,2 -> NEVER swap
    r = await _run_score_tie_case("two_groups", [10, 10, 5, 5], forced_rolls=[1, 2, 6, 5], lag_ms=0)
    for row in r["snap"][4]:
        if row[1] == 1:
            assert row[2] in (1, 2), f"Upper group escaped 1..2: {row}"
        else:
            assert row[2] in (3, 4), f"Lower group escaped 3..4: {row}"
    res.append(r)

    # 5. All tied on zero (0, 0, 0) + verify free-play NewRound resets roll-off cleanly
    r = await _run_score_tie_case("all_zero", [0, 0, 0], lag_ms=0, check_new_round=True)
    assert sorted(x[2] for x in r["snap"][4]) == [1, 2, 3], r
    res.append(r)

    # 6. No tie (20, 10, 5) + verify timing (~10 s unchanged)
    r = await _run_score_tie_case("no_tie", [20, 10, 5], lag_ms=0, expect_rolloff=False, check_new_round=True)
    assert all(x[3] == 0 for x in r["snap"][4]), r
    assert 9.0 <= r["new_round_s"] <= 12.0, f"No-tie timing shifted: {r['new_round_s']}"
    res.append(r)

    # 7. Forced re-roll (4, 4 -> 6, 2)
    r = await _run_score_tie_case("forced_reroll", [10, 10], forced_rolls=[4, 4, 6, 2], lag_ms=150)
    assert r["snap"][1] == 2 and not r["snap"][2], r
    res.append(r)

    # 8. Long tie (3, 3 three times): no cap and no draw since D15, a 4th round decides
    r = await _run_score_tie_case("long_tie", [10, 10], forced_rolls=[3, 3, 3, 3, 3, 3], lag_ms=150)
    assert r["snap"][1] >= 4 and not r["snap"][2], r
    res.append(r)

    # 9. Solo game (1 player)
    r = await _run_score_tie_case("solo", [10], lag_ms=0, expect_rolloff=False)
    assert len(r["snap"][3]) == 1, r
    res.append(r)

    # 10. Leaver mid roll-off (3 players: 10, 10, 5; disconnect tied client during roll)
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", 3, lag_ms=0)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10, 5])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        comp = _rolloff_comp()
        for f in (4, 4, 4, 4):
            comp.call_method("DevPushRoll", (f,))
        await asyncio.sleep(1.3)
        client1 = [w for w in worlds() if w != srv()][0]
        leaver_ball = gp(gp(u.GameplayStatics.get_player_controller(client1, 0), "player_state"), "BallIndex")
        u.SystemLibrary.execute_console_command(client1, "disconnect")
        states = await _wait_settled()
        order = [gp(p, "BallIndex") for p in (gp(gs(), "FinalOrder") or [])]
        assert leaver_ball not in order and len(order) == 2, (leaver_ball, order, states)
        res.append(dict(case="leaver_mid_rolloff", leaver=leaver_ball, order=order, states=states))
    finally:
        await _stop_owned(orig, owned)

    # 11. Late joiner on results screen (Phase == 2 during active roll-off)
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", 2, lag_ms=0)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        await asyncio.sleep(0.5)  # during State 1 announce
        u.GameplayStatics.create_player(srv(), -1, True)
        await asyncio.sleep(0.3)
        states = await _wait_settled()
        snap = _assert_all_worlds_agree()
        late = [x for x in snap[4] if x[1] == 0]
        assert len(late) == 1, f"Expected 1 late joiner with Placement 0: {snap[4]}"
        assert late[0][2] == 0 and late[0][3] == 0 and late[0][4] == 0, f"Late joiner ranked/rolled/paid: {late[0]}"
        assert late[0][0] not in snap[3] and len(snap[3]) == 2, f"Late joiner in FinalOrder: {snap}"
        res.append(dict(case="late_joiner", late=late[0], final_order=snap[3]))
    finally:
        await _stop_owned(orig, owned)

    return res


async def test_modes():
    res = _Rec("modes")
    # A. Showdown Count (MatchType 1, Target 2) + Showdown First-To (MatchType 2, Target 10)
    for mtype, target, label in [(1, 2, "showdown_count"), (2, 10, "showdown_first_to")]:
        orig, owned = await _open_and_start("/Game/BallMania/Lobby/Lobby", 3, lag_ms=150)
        try:
            gi = u.GameplayStatics.get_game_instance(srv())
            gi.call_method("BeginMatch", (mtype, target))
            u.SystemLibrary.execute_console_command(srv(), "servertravel /Game/BallMania/Minigames/HighAndDry/HighAndDry")
            for _ in range(300):
                await asyncio.sleep(0.1)
                if len(worlds()) == 3 and all("HighAndDry" in w.get_name() for w in worlds()):
                    break
            await asyncio.sleep(0.6)
            await _enter_play()
            _set_scores_by_order([10, 10, 7])
            await asyncio.sleep(0.15)
            gm().call_method("FinishMinigame")
            states = await _wait_settled()
            snap = _assert_all_worlds_agree()
            mp = sorted(gp(p, "MatchPoints") for p in _ps_list())
            assert mp == [5, 7, 10], f"{label} MatchPoints mismatch: {mp}"
            if mtype == 2:
                assert gp(gs(), "MatchOver") is True, "First-to-10 winner did not trigger MatchOver"
            else:
                assert gp(gs(), "MatchOver") is False, "2-game showdown ended on game 1"
            res.append(dict(case=label, match_points=mp, match_over=gp(gs(), "MatchOver"), order=snap[3]))
        finally:
            await _stop_owned(orig, owned)

    # B. Board Race (mode 0) and Cookie Grab (mode 1) at 0 ms and 150 ms lag
    for mode, lag in [(0, 0), (1, 150)]:
        _check_clean_editor()
        settings = u.get_default_object(u.LevelEditorPlaySettings)
        orig = {k: gp(settings, k) for k in ("play_number_of_clients", "play_net_mode", "run_under_one_process",
                                             "client_window_width", "client_window_height")}
        settings.set_editor_property("client_window_width", 1280)
        settings.set_editor_property("client_window_height", 718)
        await start_board_pie(3, mode=mode, jars=3, rounds=3)
        owned_gis = {u.GameplayStatics.get_game_instance(w) for w in worlds()}
        try:
            if lag > 0:
                set_lag(lag, False)
            g = gm()
            g.set_editor_property("RollWait", 2.0)
            await roll_for_order()
            g.call_method("ClearTurnTimers")
            g.call_method("EndBoardRound")
            # Wait for minigame map
            mg_map = None
            for _ in range(300):
                await asyncio.sleep(0.2)
                try:
                    m = srv().get_name()
                except StopIteration:
                    continue
                if m != "Transition" and "Board_" not in m and all(m in w.get_name() for w in worlds()):
                    mg_map = m
                    break
            assert mg_map, "Failed to travel to board minigame"
            await asyncio.sleep(0.8)
            await _enter_play()
            # All 3 players tied (0 score / all survived) -> FinishMinigame
            gm().call_method("FinishMinigame")
            states = await _wait_settled()
            snap = _assert_all_worlds_agree()
            final_order = snap[3]
            gi = u.GameplayStatics.get_game_instance(srv())
            assert list(gp(gi, "BoardOrder")) == final_order, (list(gp(gi, "BoardOrder")), final_order)
            await asyncio.sleep(0.8)
            client = next(w for w in worlds() if w != srv())
            await _shot_out(client, f"board_mg_result_mode{mode}")
            # Wait to travel back to board
            board_name = "Board_MagmaLoop" if mode else "Board_MagmaFoundry"
            for _ in range(300):
                await asyncio.sleep(0.2)
                try:
                    if len(worlds()) == 3 and all(board_name in w.get_name() for w in worlds()):
                        break
                except Exception:
                    continue
            assert all(board_name in w.get_name() for w in worlds()), "Failed returning to board"
            for _ in range(160):
                if gp(gs(), "Stage") == 1 and gp(gs(), "BoardRound") == 2:
                    break
                await asyncio.sleep(0.1)
            await asyncio.sleep(0.5)
            board_order = [gp(p, "BallIndex") for p in gp(gs(), "Order")]
            bonuses = [gp(p, "Bonus") for p in gp(gs(), "Order")]
            shards = [gp(p, "MatchPoints") for p in gp(gs(), "Order")]
            assert board_order == final_order, (board_order, final_order)
            assert bonuses == [6, 3, 0], (bonuses, board_order)
            if mode == 0:
                assert shards == [0, 0, 0], f"Board race paid shards: {shards}"
            else:
                # 5 starting + the board payout for three players (10, 5, 2 since 24 December 2026; BP_MatchRules.BoardShards) = (15, 10, 7)
                assert shards == [15, 10, 7], f"Board jars shards wrong: {shards}"
            client = next(w for w in worlds() if w != srv())
            await _shot_out(client, "board_jars_bonus" if mode else "board_race_bonus")
            res.append(dict(case=f"board_mode_{mode}_lag{lag}", mg=mg_map, final_order=final_order,
                            bonuses=bonuses, shards=shards))
        finally:
            await _stop_owned(orig, owned_gis)
    return res


async def test_fairness(trials=100, draw_trials=40):
    """Unbiasedness. Part A: host and one client tie (dice, then forced fallback draws).
    Part B: the host wins outright and two clients tie for 2nd, so a bias towards
    PlayerArray order or the lower BallIndex shows up apart from a host bias."""
    rec = REPORT.setdefault("fairness", {})

    def binom_p(wins, n):
        k = min(wins, n - wins)
        return min(1.0, 2.0 * sum(math.comb(n, j) for j in range(k + 1)) / (2 ** n)) if n else 1.0

    # Part A
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", 2, lag_ms=0)
    dice_host_wins, draw_host_wins = 0, 0
    try:
        for i in range(trials):
            await _enter_play()
            gm().call_method("FinishMinigame")
            await _wait_settled()
            order = [gp(p, "BallIndex") for p in (gp(gs(), "FinalOrder") or [])]
            host_ball = gp(gp(u.GameplayStatics.get_player_controller(srv(), 0), "player_state"), "BallIndex")
            dice_host_wins += int(bool(order) and order[0] == host_ball)
            rec.update(dice_trials=i + 1, dice_host_wins=dice_host_wins)
            _flush()
            gm().call_method("NewRound")
            await asyncio.sleep(0.25)
        for i in range(draw_trials):
            await _enter_play()
            gm().call_method("FinishMinigame")
            comp = _rolloff_comp()
            for _ in range(6):
                comp.call_method("DevPushRoll", (4,))
            await _wait_settled()
            assert gp(gs(), "bRollOffDraw") is False and gp(gs(), "RollOffRound") >= 4
            order = [gp(p, "BallIndex") for p in (gp(gs(), "FinalOrder") or [])]
            host_ball = gp(gp(u.GameplayStatics.get_player_controller(srv(), 0), "player_state"), "BallIndex")
            draw_host_wins += int(bool(order) and order[0] == host_ball)
            rec.update(draw_trials=i + 1, draw_host_wins=draw_host_wins)
            _flush()
            gm().call_method("NewRound")
            await asyncio.sleep(0.25)
    finally:
        await _stop_owned(orig, owned)

    # Part B: two remote clients tied for 2nd
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", 3, lag_ms=0)
    first_in_array, lower_ball, pair_trials = 0, 0, 0
    try:
        host_pc = u.GameplayStatics.get_player_controller(srv(), 0)
        for i in range(trials):
            await _enter_play()
            _score_comp().call_method("AddScore", (host_pc, 5))
            await asyncio.sleep(0.15)
            gm().call_method("FinishMinigame")
            await _wait_settled()
            arr = [p for p in _ps_list() if gp(p, "Placement") == 2]
            second = next((p for p in (gp(gs(), "FinalOrder") or []) if gp(p, "ResolvedRank") == 2), None)
            if len(arr) == 2 and second is not None:
                pair_trials += 1
                first_in_array += int(second == arr[0])
                lower_ball += int(gp(second, "BallIndex") == min(gp(p, "BallIndex") for p in arr))
            rec.update(pair_trials=pair_trials, pair_first_in_array_wins=first_in_array, pair_lower_ball_wins=lower_ball)
            _flush()
            gm().call_method("NewRound")
            await asyncio.sleep(0.25)
    finally:
        await _stop_owned(orig, owned)

    rec.update(case="fairness",
               p_dice=round(binom_p(dice_host_wins, trials), 4),
               p_draw=round(binom_p(draw_host_wins, draw_trials), 4),
               p_pair_array=round(binom_p(first_in_array, pair_trials), 4),
               p_pair_ball=round(binom_p(lower_ball, pair_trials), 4))
    _flush()
    for k in ("p_dice", "p_draw", "p_pair_array", "p_pair_ball"):
        assert rec[k] >= 0.01, f"Possible bias: {k}={rec[k]} ({rec})"
    return rec


async def test_split_screen():
    res = _Rec("split")
    for seats in (4, 12):
        windows = 1 if seats == 4 else 4
        extra_per_win = (seats // windows) - 1
        orig, owned = await _open_and_start("/Game/BallMania/Minigames/HighAndDry/HighAndDry", windows, lag_ms=0)
        try:
            await _enter_play()
            for w in worlds():
                for _ in range(extra_per_win):
                    u.GameplayStatics.create_player(w, -1, True)
                    await asyncio.sleep(0.25)
            await asyncio.sleep(0.6)
            target_w = srv() if seats == 4 else next(w for w in worlds() if w != srv())
            # the HUD now moves itself to each player's own pane in split screen: check it mid-round too
            await _shot_out(target_w, f"split_{seats}_inround", res=1280)
            assert len(_ps_list()) == seats, f"Expected {seats} seats, got {len(_ps_list())}"
            gm().call_method("FinishMinigame")
            rolled = False
            for _ in range(100):
                if gp(gs(), "RollOffState") == 2:
                    rolled = True
                    await asyncio.sleep(0.55)
                    await _shot_out(target_w, f"split_{seats}_rolling", res=1280)
                    break
                await asyncio.sleep(0.05)
            states = await _wait_settled()
            snap = _assert_all_worlds_agree()
            assert rolled and snap[0] == 5, f"split_{seats}: no visible roll-off ({states})"
            assert sorted(x[2] for x in snap[4]) == list(range(1, seats + 1)), snap[4]
            await asyncio.sleep(1.25)
            await _shot_out(target_w, f"split_{seats}_settled", res=1280)
            res.append(dict(case=f"split_{seats}", players=len(_ps_list()), states=states,
                            rounds=snap[1], draw=snap[2], order=snap[3]))
        finally:
            await _stop_owned(orig, owned)
    return res


async def _open_seats(map_path, seats_per_window, lag_ms=0):
    """Open len(seats_per_window) PIE windows and add local split-screen seats to each."""
    orig, owned = await _open_and_start(map_path, len(seats_per_window), lag_ms=lag_ms)
    await _enter_play()
    ws = worlds()
    for w, n in zip(ws, seats_per_window):
        for _ in range(n - 1):
            u.GameplayStatics.create_player(w, -1, True)
            await asyncio.sleep(0.25)
    await asyncio.sleep(0.6)
    return orig, owned


def _snap_rows():
    return sorted((gp(p, "BallIndex"), gp(p, "Placement"), gp(p, "ResolvedRank"), gp(p, "RollFace"),
                   gp(p, "RollState"), gp(p, "CookiesWon")) for p in _ps_list())


async def _client_with_place(place):
    """A client world whose own (first) player has this Placement on the server."""
    for w in worlds():
        if w == srv():
            continue
        ball = gp(gp(u.GameplayStatics.get_player_controller(w, 0), "player_state"), "BallIndex")
        if any(gp(p, "BallIndex") == ball and gp(p, "Placement") == place for p in _ps_list()):
            return w, ball
    return None, None


async def test_extra():
    res = _Rec("extra")
    HD = "/Game/BallMania/Minigames/HighAndDry/HighAndDry"

    # 0. D15: nobody's die is thrown until that player presses {jump}. Host presses Space, the
    #    client presses Enter, through the engine's input on each window.
    orig, owned = await _open_and_start(HD, 2, lag_ms=0)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        for _ in range(100):
            if gp(gs(), "RollOffState") == 2:
                break
            await asyncio.sleep(0.05)
        await asyncio.sleep(3.0)
        host_ps = gp(u.GameplayStatics.get_player_controller(srv(), 0), "player_state")
        client = next(w for w in worlds() if w != srv())
        client_ball = gp(gp(u.GameplayStatics.get_player_controller(client, 0), "player_state"), "BallIndex")
        client_ps = next(p for p in _ps_list() if gp(p, "BallIndex") == client_ball)
        waited = (gp(gs(), "RollOffState"), gp(host_ps, "bRollWaiting"), gp(client_ps, "bRollWaiting"),
                  gp(host_ps, "RollFace"), gp(client_ps, "RollFace"))
        assert waited == (2, True, True, 0, 0), f"Rolled without a press: {waited}"
        await _shot_out(client, "press_waiting_client")
        await key(srv(), ["SpaceBar"], 0.12)
        await asyncio.sleep(0.6)
        after_host = (gp(host_ps, "bRollWaiting"), gp(host_ps, "RollFace"), gp(client_ps, "bRollWaiting"), gp(gs(), "RollOffState"))
        assert after_host[0] is False and after_host[1] > 0 and after_host[2] is True and after_host[3] == 2, after_host
        await asyncio.sleep(0.9)
        await _shot_out(client, "press_host_thrown_client")
        await key(client, ["Enter"], 0.12)
        states = await _wait_settled(auto_throw=False)
        snap = _assert_all_worlds_agree()
        assert snap[0] == 5 and sorted(x[2] for x in snap[4]) == [1, 2], snap
        res.append(dict(case="press_to_roll", waited=waited, after_host=after_host, states=states, rows=_snap_rows()))
    finally:
        await _stop_owned(orig, owned)

    # 1. Six-way tie for 1st in free play must roll visibly (the 09:58 MarkGroup readback would have shuffled it).
    orig, owned = await _open_seats(HD, [3, 3])
    try:
        gm().call_method("FinishMinigame")
        states = await _wait_settled()
        snap = _assert_all_worlds_agree()
        assert 2 in states and snap[0] == 5, ("six_way_first", states)
        assert sorted(x[2] for x in snap[4]) == [1, 2, 3, 4, 5, 6], snap[4]
        assert sorted(x[4] for x in snap[4]) == [2, 3, 4, 5, 7, 10], snap[4]
        res.append(dict(case="six_way_first", states=states, rounds=snap[1], draw=snap[2], rows=_snap_rows()))
    finally:
        await _stop_owned(orig, owned)

    # 2. Tie for 7th in free play (8 seats): settled silently, both still get 1 cookie, no dice.
    orig, owned = await _open_seats(HD, [4, 4])
    try:
        _set_scores_by_order([8, 7, 6, 5, 4, 3, 1, 1])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        states = await _wait_settled()
        _assert_all_worlds_agree()
        rows = _snap_rows()
        sevens = [r for r in rows if r[1] == 7]
        assert states == [0] and gp(gs(), "RollOffState") == 0, states
        assert len(sevens) == 2 and sorted(r[2] for r in sevens) == [7, 8], rows
        assert all(r[3] == 0 and r[4] == 0 and r[5] == 1 for r in sevens), rows
        res.append(dict(case="silent_seventh", states=states, rows=rows))
    finally:
        await _stop_owned(orig, owned)

    # 3. Tie starting at 6th that runs into 7th (7 seats): must roll visibly (6th pays 2, 7th pays 1).
    orig, owned = await _open_seats(HD, [4, 3])
    try:
        _set_scores_by_order([7, 6, 5, 4, 3, 1, 1])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        states = await _wait_settled()
        _assert_all_worlds_agree()
        rows = _snap_rows()
        sixes = [r for r in rows if r[1] == 6]
        assert 2 in states and len(sixes) == 2 and sorted(r[5] for r in sixes) == [1, 2], (states, rows)
        res.append(dict(case="tie_sixth_runs_past", states=states, rows=rows))
    finally:
        await _stop_owned(orig, owned)

    # 4. Leaver during the announce (state 1): the partner settles without a thrown die (no phantom "1").
    orig, owned = await _open_and_start(HD, 3, lag_ms=0)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10, 5])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        await asyncio.sleep(0.3)
        assert gp(gs(), "RollOffState") == 1
        w, ball = await _client_with_place(1)
        assert w is not None, "No tied client to disconnect"
        u.SystemLibrary.execute_console_command(w, "disconnect")
        states = await _wait_settled()
        rows = _snap_rows()
        order = [gp(p, "BallIndex") for p in (gp(gs(), "FinalOrder") or [])]
        partner = [r for r in rows if r[1] == 1]
        assert 2 not in states and ball not in order and len(order) == 2, (states, order)
        assert partner and partner[0][3] == 0 and partner[0][4] == 0, f"Phantom die: {partner}"
        res.append(dict(case="leaver_in_announce", leaver=ball, states=states, rows=rows))
    finally:
        await _stop_owned(orig, owned)

    # 5. Leaver while the tied players wait to throw (D15): the partner left alone throws nothing.
    orig, owned = await _open_and_start(HD, 3, lag_ms=150)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10, 5])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        for _ in range(300):
            if gp(gs(), "RollOffState") == 2:
                break
            await asyncio.sleep(0.05)
        assert gp(gs(), "RollOffState") == 2, "Never reached the throw stage"
        w, ball = await _client_with_place(1)
        assert w is not None
        u.SystemLibrary.execute_console_command(w, "disconnect")
        states = await _wait_settled(auto_throw=False)
        order = [gp(p, "BallIndex") for p in (gp(gs(), "FinalOrder") or [])]
        rows = _snap_rows()
        partner = [r for r in rows if r[1] == 1]
        assert ball not in order and len(order) == 2, (states, order)
        assert partner and partner[0][3] == 0 and partner[0][4] == 0, f"Partner shows a die: {partner}"
        res.append(dict(case="leaver_while_waiting", leaver=ball, states=states, order=order, rows=rows))
    finally:
        await _stop_owned(orig, owned)

    # 6. Zombie Tag ended with everyone alive: survivors tie, roll off, and the title stays the team line.
    #    Records behaviour for the owner; asserts only that it settles cleanly.
    orig, owned = await _open_and_start("/Game/BallMania/Minigames/ZombieTag/ZombieTag", 3, lag_ms=0)
    try:
        await _enter_play()
        gm().call_method("FinishMinigame")
        states = await _wait_settled()
        snap = _assert_all_worlds_agree()
        res.append(dict(case="zombie_all_survive", states=states, winner_name=gp(gs(), "WinnerName"),
                        winner_ball=str(gp(gs(), "WinnerBall")), round_wins=[gp(p, "RoundWins") for p in _ps_list()],
                        rows=_snap_rows()))
    finally:
        await _stop_owned(orig, owned)

    # 7. Sumo: everyone eliminated in the same tick (no pawns left for the winner).
    orig, owned = await _open_and_start("/Game/BallMania/Maps/Sumo/Sumo", 3, lag_ms=0)
    try:
        await _enter_play()
        for pc in list(u.GameplayStatics.get_all_actors_of_class(srv(), u.PlayerController)):
            gm().call_method("EliminatePlayer", (pc,))
        states = await _wait_settled()
        snap = _assert_all_worlds_agree()
        ranked = [r for r in snap[4] if r[1] > 0]
        assert len(snap[3]) == len(ranked), snap
        if snap[3]:
            assert gp(gs(), "WinnerName"), "Ranked players but no winner named"
        res.append(dict(case="sumo_all_out_same_tick", states=states, winner_name=gp(gs(), "WinnerName"),
                        winner_ball=str(gp(gs(), "WinnerBall")), rows=_snap_rows()))
    finally:
        await _stop_owned(orig, owned)

    # 8. Screenshots: waiting to throw, reveal, re-roll, a 4th round (no draw since D15), and an untied card.
    orig, owned = await _open_and_start(HD, 3, lag_ms=0)
    try:
        await _enter_play()
        _set_scores_by_order([10, 10, 5])
        await asyncio.sleep(0.15)
        gm().call_method("FinishMinigame")
        comp = _rolloff_comp()
        for f in (3, 3, 3, 3, 3, 3):
            comp.call_method("DevPushRoll", (f,))
        client = next(w for w in worlds() if w != srv())
        taken = set()
        for _ in range(800):
            st, rnd = gp(gs(), "RollOffState"), gp(gs(), "RollOffRound")
            tag = {(2, 1): "waiting", (3, 1): "reveal", (2, 2): "reroll", (3, 4): "round4"}.get((st, rnd))
            if tag and tag not in taken:
                await asyncio.sleep(0.6 if st == 2 else 0.3)
                await _shot_out(client, f"tie_{tag}")
                taken.add(tag)
            if st == 2:
                _throw_all()
            if st == 5:
                break
            await asyncio.sleep(0.05)
        await _wait_settled()
        await asyncio.sleep(1.25)
        await _shot_out(client, "tie_long_settled")
        res.append(dict(case="shots_wait_reveal_reroll_round4", taken=sorted(taken), rounds=gp(gs(), "RollOffRound")))
    finally:
        await _stop_owned(orig, owned)
    r = await _run_score_tie_case("no_tie_shot", [20, 10, 5], expect_rolloff=False, shot_tag="no_tie")
    res.append(r)

    # 9. Seed check: the 0 ms and 150 ms two-way runs threw identical dice (6 vs 3). Five fresh Play
    #    sessions with the same tie: if every first throw matches, the random sequence restarts per
    #    session and a standalone or packaged build must be checked for the same.
    firsts = []
    for i in range(5):
        orig, owned = await _open_and_start(HD, 2, lag_ms=0)
        try:
            await _enter_play()
            _set_scores_by_order([10, 10])
            await asyncio.sleep(0.15)
            gm().call_method("FinishMinigame")
            for _ in range(100):
                if gp(gs(), "RollOffState") >= 2:
                    break
                await asyncio.sleep(0.05)
            _throw_all()
            await asyncio.sleep(0.2)
            firsts.append(sorted((gp(p, "BallIndex"), gp(p, "RollFace")) for p in _ps_list()))
            await _wait_settled()
        finally:
            await _stop_owned(orig, owned)
    res.append(dict(case="seed_check", first_throws=firsts,
                    all_same=all(f == firsts[0] for f in firsts)))

    # 10. Stopping the Play session (D14). The 20 December log shows a Cookie Crumble session stopped
    #     mid-round reaching FinishMinigame during teardown, where AddComponentByClass refuses and
    #     BeginResolve read None. Stop our own session mid-round, during a roll-off and on the
    #     settled card, three times each, and scan the log lines that each stop added.
    CC = "/Game/BallMania/Maps/CookieCumble/CookieCrumble"
    stops = []
    for label, map_path, players, when in [
        ("mid_round_cc2", CC, 2, "round"),
        ("mid_round_cc3", CC, 3, "round"),
        ("mid_round_hd3", HD, 3, "round"),
        ("rolling_hd3", HD, 3, "rolling"),
        ("settled_hd3", HD, 3, "settled"),
    ]:
        for rep in range(3):
            lp = _newest_log()
            off = os.path.getsize(lp) if lp else 0
            orig, owned = await _open_and_start(map_path, players, lag_ms=0)
            try:
                await _enter_play()
                if when != "round":
                    _set_scores_by_order([10, 10, 5])
                    await asyncio.sleep(0.15)
                    gm().call_method("FinishMinigame")
                    target = 2 if when == "rolling" else 5
                    for _ in range(300):
                        if gp(gs(), "RollOffState") == target:
                            break
                        if target == 5:
                            _throw_all()
                        await asyncio.sleep(0.05)
                else:
                    await asyncio.sleep(1.5)
                state_at_stop = (gp(gs(), "Phase"), gp(gs(), "RollOffState"))
            finally:
                await _stop_owned(orig, owned)
            await asyncio.sleep(0.5)
            with open(lp, "rb") as f:
                f.seek(off)
                text = f.read().decode("utf-8", errors="replace")
            lines = text.splitlines()
            bad = [ln.strip() for ln in lines if "Blueprint Runtime Error" in ln or "Accessed None" in ln]
            # The engine still warns when a round ends during teardown (2-player Cookie Crumble):
            # the guarded FinishMinigame then skips the roll-off. Recorded, not a failure.
            warn = [ln.strip() for ln in lines if "AddComponentByClass failed" in ln]
            stops.append(dict(case=label, rep=rep, state_at_stop=state_at_stop, errors=bad[:6], warnings=len(warn)))
            REPORT.setdefault("stop_session", stops)
            _flush()
    res.append(dict(case="stop_session", runs=len(stops), with_errors=sum(1 for s in stops if s["errors"]),
                    with_teardown_warning=sum(1 for s in stops if s["warnings"])))
    assert not any(s["errors"] for s in stops), [s for s in stops if s["errors"]][:3]
    return res


async def test_regression():
    games = [
        ("Sumo", "/Game/BallMania/Maps/Sumo/Sumo", "elim"),
        ("HighAndDry", "/Game/BallMania/Minigames/HighAndDry/HighAndDry", "score"),
        ("LightningRod", "/Game/BallMania/Minigames/LightningRod/LightningRod", "score"),
    ]
    res = _Rec("regression")
    for name, path, kind in games:
        orig, owned = await _open_and_start(path, 3, lag_ms=0)
        try:
            await _enter_play()
            if kind == "score":
                _set_scores_by_order([20, 10, 5])
                await asyncio.sleep(0.15)
                gm().call_method("FinishMinigame")
            else:
                pcs = list(u.GameplayStatics.get_all_actors_of_class(srv(), u.PlayerController))
                gm().call_method("EliminatePlayer", (pcs[2],))
                await asyncio.sleep(0.35)
                gm().call_method("EliminatePlayer", (pcs[1],))
            states = await _wait_settled()
            snap = _assert_all_worlds_agree()
            assert snap[0] == 0 and states == [0], f"Unexpected roll-off in untied {name}: {states}, {snap}"
            res.append(dict(case=f"regression_{name}", states=states, order=snap[3]))
        finally:
            await _stop_owned(orig, owned)
    return res


log_path = _newest_log()
log_offset = os.path.getsize(log_path) if log_path else 0
report = REPORT
if SUITE in ("all", "core"):
    report["core"] = await test_core()
if SUITE in ("all", "modes"):
    report["modes"] = await test_modes()
if SUITE in ("all", "fairness"):
    report["fairness"] = await test_fairness()
if SUITE in ("all", "split"):
    report["split"] = await test_split_screen()
if SUITE in ("all", "regression"):
    report["regression"] = await test_regression()
if SUITE in ("all", "extra"):
    report["extra"] = await test_extra()
bp_errors = _bp_errors_since(log_path, log_offset)
REPORT["bp_runtime_errors"] = bp_errors
_flush()
assert not bp_errors, f"Blueprint Runtime Errors logged: {bp_errors[:10]}"
report
