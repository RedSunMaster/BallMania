"""Cookie-jar economy model for The Crater: the tuning record for the shard numbers (docs/board-loop.md, Economy).

    python Tools/board_economy_sim.py [games per cell] [config ...]      (default 2000, every config)
    python Tools/board_economy_sim.py rounds [config]                     first to 3 jars: finish rate by round count
    python Tools/board_economy_sim.py sweep [games]                       round prices against the other levers

Reads the live layout (Tools/magma_loop_layout.py): spaces, forks, slides and the jar placement rule.
Model: greedy shortest-path forks, buy whenever affordable on passing or landing (the server stops at the jar on both),
d6 plus the gold d6 / silver d3 from the last minigame, landing effects as in BP_Board_GM (blue, red, chance, swap,
eruption, +3, +8, -8), no chaining. Minigame places come from skill-weighted Plackett-Luce draws so "plays well" can be
measured: player 0 is the strong player (weight 2.2, wins about 69% of two-player minigames), the rest weight 1. The
last round has no minigame. One jar at a time.

Columns:
  finish     share of games that reach the jar target inside the rounds (first-to-N formats)
  end        mean round the game ended
  short      share of jar arrivals where the arriving player could not pay
  strong 1st mean round of the strong player's first jar (games where they got one)
  gap        strong player's rounds between purchases
  others     jars per game for an average non-strong player
  win        strong player's win rate
  left       mean shards left at the end, all players
  game%      share of all shards earned that came from minigames (the rest: blue, chance)
"""
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magma_loop_layout import SPACES, DIST, exits, place_jar  # noqa: E402


def table_old(n):
    return [(10, 7, 5, 4, 3, 2, 1, 1, 1, 1, 1, 1)[k] for k in range(n)]


def table_curve(top, n, last=0):
    """top for first, `last` for last, falling off by field position: round(last + (top - last) * f^1.25)."""
    if n == 1:
        return [3]
    return [round(last + (top - last) * ((n - 1 - k) / (n - 1)) ** 1.25) for k in range(n)]


def table_base(n):
    # Approved baseline (21 December 2026): 8 for first down to 0 for last; two players 7 and 1, not 8 and 0.
    return [7, 1] if n == 2 else table_curve(8, n)


CONFIGS = {
    # Live values before this change.
    "OLD": dict(start=15, price=15, step=0, blue=3, red=3, chance=(2, 6), erupt=5, table=table_old),
    # Richard's approved baseline: start 5, jar 13 + 4 per jar owned, chance 2-5, board payout by place.
    "BASE": dict(start=5, price=13, step=4, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    # Tightening candidates within the same levers (start, price, step, chance, payout). See docs/board-loop.md.
    "S3": dict(start=3, price=13, step=4, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    "P15": dict(start=5, price=15, step=4, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    "S0P14s3": dict(start=0, price=14, step=3, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    # First choice (21 December 2026), dropped: Richard wants a round price a player can read at a glance.
    "P14s3": dict(start=5, price=14, step=3, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    # Round-price candidates from `sweep` (prices 10/15/20 flat or rising by 5; start 0/5/10; payout top 6/8/10;
    # chance 1-4/2-5/3-6). Kept: the ones short at the jar 30-52% for 2-4 players with the strong player buying
    # about every 2-3 rounds.
    "F15s0t10": dict(start=0, price=15, step=0, blue=3, red=3, chance=(2, 5), erupt=5, table=lambda n: [7, 1] if n == 2 else table_curve(10, n)),
    "R10by5": dict(start=0, price=10, step=5, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
    "F20s10t10": dict(start=10, price=20, step=0, blue=3, red=3, chance=(3, 6), erupt=5, table=lambda n: [7, 1] if n == 2 else table_curve(10, n)),
    # Chosen (21 December 2026): a flat 15 with the approved baseline's other levers (start 5, chance 2-5, board
    # payout 8 down to 0, two players 7 and 1). Short at the jar 36-41% for 2-4 players, the strong player's jars
    # 2.6-2.8 rounds apart. A flat price met the goal, so no rising price is needed. First to 3 in the cookie jar
    # board's default 12 rounds reaches 3 jars in 95% / 86% / 68% of 2 / 3 / 4 player games (`rounds`).
    "FINAL": dict(start=5, price=15, step=0, blue=3, red=3, chance=(2, 5), erupt=5, table=table_base),
}


def placement(rng, players, weight):
    pool, out = list(players), []
    while pool:
        w = [weight[i] for i in pool]
        pick = rng.choices(pool, w)[0]
        pool.remove(pick)
        out.append(pick)
    return out


def game(cfg, n, rounds, target, rng, st):
    weight = [2.2] + [1.0] * (n - 1)
    pos, bank, jars = [0] * n, [cfg["start"]] * n, [0] * n
    trails = [[] for _ in range(n)]
    order = list(range(n))
    rng.shuffle(order)
    bonus = [0] * n
    live = [place_jar(rng, pos)]
    last_buy, first = 0, None

    def price(i):
        return cfg["price"] + cfg["step"] * jars[i]

    def finish(rnd, finished):
        st["end"].append(rnd)
        st["finished"].append(finished)
        st["left"].extend(bank)
        st["others"].extend(jars[1:])
        st["first"].append(first)
        st["win"].append(max(range(n), key=lambda j: (jars[j], bank[j])) == 0)

    for rnd in range(1, rounds + 1):
        for i in order:
            moves = rng.randint(1, 6) + (rng.randint(1, bonus[i]) if bonus[i] else 0)
            bonus[i] = 0
            effect = False
            while moves:
                s = SPACES[pos[i]]
                if moves < 0:
                    pos[i] = trails[i].pop() if trails[i] else s["prev"]
                    moves += 1
                    continue
                options = exits(s)
                if len(options) == 2:
                    best = min(DIST[v][live[0]] for v in options)
                    v = rng.choice([v for v in options if DIST[v][live[0]] == best])
                else:
                    v = options[0]
                trails[i].append(pos[i])
                pos[i] = v
                moves -= 1
                if v == live[0]:
                    st["reach"] += 1
                    if bank[i] >= price(i):
                        bank[i] -= price(i)
                        jars[i] += 1
                        st["buys"] += 1
                        if i == 0:
                            st["gaps"].append(rnd - last_buy) if first is not None else None
                            last_buy = rnd
                            first = rnd if first is None else first
                        if target and jars[i] >= target:
                            finish(rnd, True)
                            return
                        live[0] = place_jar(rng, pos, v)
                    else:
                        st["short"] += 1
                if moves or effect:
                    continue
                kind = SPACES[v]["kind"]
                effect = True
                moves = {"Y": 3, "G": 8, "C": -8}.get(kind, 0)
                if kind == "B":
                    bank[i] += cfg["blue"]
                    st["src_board"] += cfg["blue"]
                elif kind == "R":
                    bank[i] = max(0, bank[i] - cfg["red"])
                if kind in ("W", "X", "E") and n > 1:
                    leaders = sorted(order, key=lambda j: (-jars[j], -bank[j]))
                    if kind == "E":
                        win = rng.random() < .35 + .4 * leaders.index(i) / (n - 1)
                        amt = rng.randint(*cfg["chance"])
                        if win:
                            bank[i] += amt
                            st["src_board"] += amt
                        else:
                            bank[i] = max(0, bank[i] - amt)
                    else:
                        j = rng.choices(leaders, [0 if j == i else (n - r) ** 2 for r, j in enumerate(leaders)])[0]
                        if kind == "X":
                            bank[j] = max(0, bank[j] - cfg["erupt"])
                        else:
                            pos[i], pos[j] = pos[j], pos[i]
                            trails[i], trails[j] = [], []
        if rnd == rounds:
            break
        order = placement(rng, range(n), weight)
        pay = cfg["table"](n)
        for k, i in enumerate(order):
            bank[i] += pay[k]
            st["src_game"] += pay[k]
        bonus = [0] * n
        if n > 1:
            bonus[order[0]] = 6
        if n > 2:
            bonus[order[1]] = 3
    finish(rounds, False)


FORMATS = [(6, 2), (9, 3), (12, 3)]


def run(games, names):
    print("config | n | rounds/target | finish | end | short | strong 1st | gap | others | win | left | game%")
    for name in names:
        cfg = CONFIGS[name]
        for n in (2, 3, 4):
            for rounds, target in FORMATS:
                rng = random.Random(1000 * n + rounds)
                st = defaultdict(int)
                for key in ("end", "finished", "left", "others", "first", "win", "gaps"):
                    st[key] = []
                for _ in range(games):
                    game(cfg, n, rounds, target, rng, st)
                firsts = [f for f in st["first"] if f is not None]
                earned = st["src_game"] + st["src_board"]
                print(f"{name:6} | {n} | {rounds:2}/{target} | {100 * mean(st['finished']):3.0f}% | {mean(st['end']):5.2f} | "
                      f"{100 * st['short'] / max(st['reach'], 1):3.0f}% | {mean(firsts) if firsts else float('nan'):4.2f} | "
                      f"{mean(st['gaps']) if st['gaps'] else float('nan'):4.2f} | {mean(st['others']):4.2f} | "
                      f"{100 * mean(st['win']):3.0f}% | {mean(st['left']):5.1f} | {100 * st['src_game'] / max(earned, 1):3.0f}%")
    for n in range(1, 13):
        print("board payout", n, table_base(n), "old", table_old(n))


def cell(cfg, n, rounds, target, games, seed):
    rng = random.Random(seed)
    st = defaultdict(int)
    for key in ("end", "finished", "left", "others", "first", "win", "gaps"):
        st[key] = []
    for _ in range(games):
        game(cfg, n, rounds, target, rng, st)
    firsts = [f for f in st["first"] if f is not None]
    return dict(finish=mean(st["finished"]), short=st["short"] / max(st["reach"], 1),
                first=mean(firsts) if firsts else 99.0, gap=mean(st["gaps"]) if st["gaps"] else 99.0)


def rounds_report(name, games=1000):
    """First to 3 jars: how often a game of R rounds ends on the third jar rather than on the round limit."""
    cfg = CONFIGS[name]
    print("first to 3, %s: share of games that reach 3 jars within R rounds" % name)
    print("players | " + " | ".join("R%d" % r for r in range(8, 17)))
    for n in (2, 3, 4):
        row = [cell(cfg, n, r, 3, games, 97 * n + r)["finish"] for r in range(8, 17)]
        print(f"{n}       | " + " | ".join(f"{100 * x:3.0f}%" for x in row))


def sweep(games=300):
    tables = {top: (lambda t: lambda n: [7, 1] if n == 2 else table_curve(t, n))(top) for top in (6, 8, 10)}
    prices = {"15": (15, 0), "20": (20, 0), "10": (10, 0), "10/15/20": (10, 5), "15/20/25": (15, 5)}
    print("price | start | top | chance | short 2/3/4p | finish 9/3 | strong gap | strong 1st")
    for pname, (price, step) in prices.items():
        for start in (0, 5, 10):
            for top, table in tables.items():
                for chance in ((1, 4), (2, 5), (3, 6)):
                    cfg = dict(start=start, price=price, step=step, blue=3, red=3, chance=chance, erupt=5, table=table)
                    r = [cell(cfg, n, 9, 3, games, 7 * n) for n in (2, 3, 4)]
                    if all(.30 <= x["short"] <= .52 for x in r) and all(x["gap"] <= 3.3 for x in r):
                        print(pname, start, top, chance, [round(100 * x["short"]) for x in r],
                              [round(100 * x["finish"]) for x in r], [round(x["gap"], 1) for x in r],
                              [round(x["first"], 1) for x in r])


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "rounds":
        rounds_report(args[1] if len(args) > 1 else "FINAL")
        sys.exit()
    if args and args[0] == "sweep":
        sweep(int(args[1]) if len(args) > 1 else 300)
        sys.exit()
    count = int(args.pop(0)) if args and args[0].isdigit() else 2000
    run(count, args or list(CONFIGS))
