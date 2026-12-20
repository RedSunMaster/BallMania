"""Summarise Ball Mania fun-log lines (FUN|<sec>|<event>|<player>|<value>) from Saved/Logs/BallMania*.log.

Usage:
    python Tools/fun_report.py                  # newest BallMania*.log
    python Tools/fun_report.py path/to/log.log  # specific log file
"""
import glob
import os
import re
import sys
from collections import Counter, defaultdict

LINE_RE = re.compile(r"FUN\|([0-9.]+)\|([^|\r\n]+)\|([^|\r\n]*)\|([^\r\n]*)")


def newest_log():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Saved", "Logs"))
    paths = glob.glob(os.path.join(root, "BallMania*.log"))
    if not paths:
        raise SystemExit("No BallMania*.log found in " + root)
    return max(paths, key=os.path.getmtime)


def parse_rounds(path):
    rounds = []
    cur = []
    last_t = -1.0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = LINE_RE.search(line)
            if not m:
                continue
            t = float(m.group(1))
            ev = m.group(2).strip()
            player = m.group(3).strip()
            val = m.group(4).strip()
            if cur and (ev == "start" or t + 1.0 < last_t):
                rounds.append(cur)
                cur = []
            cur.append((t, ev, player, val))
            last_t = t
    if cur:
        rounds.append(cur)
    return rounds


def _f(val, default=0.0):
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def report_round(idx, events):
    t_end = max(e[0] for e in events)
    mins = max(t_end / 60.0, 1e-6)
    t75 = t_end * 0.75

    scores = defaultdict(float)
    scores_75 = defaultdict(float)
    last_score_t = defaultdict(float)
    max_gap = defaultdict(float)
    out_start = {}
    max_setback = 0.0
    leader = None
    lead_changes = 0
    ev_counts = Counter()

    # Lightning Rod specific
    band_secs = Counter()
    strikes_by = Counter()
    last_struck = None
    sparks_total = 0
    sparks_other = 0

    for t, ev, player, val in events:
        ev_counts[ev] += 1
        if ev == "score":
            pts = _f(val)
            scores[player] += pts
            if t <= t75:
                scores_75[player] += pts
            if pts > 0:
                gap = t - last_score_t[player]
                if gap > max_gap[player]:
                    max_gap[player] = gap
                last_score_t[player] = t
        elif ev == "lead":
            if leader is not None and player != leader:
                lead_changes += 1
            leader = player
        elif ev == "out":
            out_start[player] = t
        elif ev == "back":
            if player in out_start:
                max_setback = max(max_setback, t - out_start.pop(player))
        elif ev == "band":
            band_secs[int(round(_f(val)))] += 1
        elif ev == "strike":
            strikes_by[player] += 1
            last_struck = player
            scores[player] = max(0.0, scores[player] - _f(val))
            if t <= t75:
                scores_75[player] = max(0.0, scores_75[player] - _f(val))
        elif ev == "spark":
            sparks_total += 1
            if player != last_struck:
                sparks_other += 1
            pts = _f(val)
            scores[player] += pts
            if t <= t75:
                scores_75[player] += pts
            if pts > 0:
                gap = t - last_score_t[player]
                if gap > max_gap[player]:
                    max_gap[player] = gap
                last_score_t[player] = t

    for p in scores:
        gap = t_end - last_score_t[p]
        if gap > max_gap[p]:
            max_gap[p] = gap

    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    ranked_75 = sorted(scores_75.items(), key=lambda kv: -kv[1])
    w_final = ranked[0][0] if ranked else None
    w_75 = ranked_75[0][0] if ranked_75 else None
    spread = (ranked[0][1] - ranked[-1][1]) if len(ranked) >= 2 else 0.0

    print(f"=== Round {idx + 1} ({t_end:.1f}s, {len(events)} events) ===")
    if ranked:
        score_str = ", ".join(f"P{p}={s:.0f}" for p, s in ranked)
        print(f"  Scores: {score_str} (spread {spread:.0f})")
        print(f"  Leader at 75% (P{w_75}) still won: {'YES' if (w_75 is not None and w_75 == w_final) else 'NO'}")
    print(f"  Leader changes: {lead_changes}")
    if max_gap:
        gap_str = ", ".join(f"P{p}={g:.1f}s" for p, g in sorted(max_gap.items()))
        print(f"  Longest scoring gap: {gap_str}")
    print(f"  Longest setback: {max_setback:.1f}s")
    print(f"  Hits/min: {ev_counts['hit'] / mins:.1f}")
    other_ev = {k: v / mins for k, v in ev_counts.items() if k not in ("start", "score", "lead", "hit")}
    if other_ev:
        print("  Events/min: " + ", ".join(f"{k}={v:.1f}" for k, v in sorted(other_ev.items())))

    if band_secs:
        terrace = band_secs[1]
        dome = band_secs[2]
        ratio = (terrace / dome) if dome else float("inf")
        print(f"  [LightningRod] Band secs: base={band_secs[0]}, terrace={terrace}, dome={dome} (hover ratio={ratio:.2f})")
    if strikes_by:
        total_s = sum(strikes_by.values())
        top_p, top_n = strikes_by.most_common(1)[0]
        print(f"  [LightningRod] Strikes: {dict(strikes_by)} (max share P{top_p}={top_n}/{total_s} = {100*top_n/total_s:.0f}%)")
    if sparks_total:
        print(f"  [LightningRod] Sparks picked up by non-struck: {sparks_other}/{sparks_total} ({100*sparks_other/sparks_total:.0f}%)")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else newest_log()
    print("Log:", path)
    rounds = parse_rounds(path)
    if not rounds:
        print("No FUN| lines found.")
        return
    for i, evs in enumerate(rounds):
        report_round(i, evs)


if __name__ == "__main__":
    main()
