"""Seeded Foundry races. Independent random finishes. Optional first argument is the probability of choosing the bridge."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import magma_layout as layout

spaces = layout.spaces()
main = [s for s in spaces if s["route"] == "main"]
goal = len(main)
fork = next(s["index"] for s in main if s["kind"] == "Fork")
x, y = layout.SHORT[-1][:2]
join = min(range(fork + 1, goal), key=lambda i: math.hypot(main[i]["x"] - x, main[i]["y"] - y))
shortcut = list(range(goal + 1, len(spaces) + 1))
kind = [s["kind"] for s in main] + ["Goal"] + [s["kind"] for s in spaces[goal:]]
forward = list(range(1, goal + 1)) + [goal] + shortcut[1:] + [join]
forward[fork] = shortcut[0]
back = [0] + list(range(goal)) + [fork] + shortcut[:-1]
distance = [0] * len(kind)
for i in range(goal - 1, fork, -1):
    distance[i] = 1 + distance[forward[i]]
for i in reversed(shortcut):
    distance[i] = 1 + distance[forward[i]]
for i in range(fork, -1, -1):
    distance[i] = 1 + distance[forward[i]]


def move(i, steps, rng, bridge):
    route = forward if steps > 0 else back
    for _ in range(abs(steps)):
        i = fork + 1 if steps > 0 and i == fork and (bridge == 0 or (bridge < 1 and rng.random() >= bridge)) else route[i]
    return i


def race(n, rng, bridge=1.0):
    pos = [0] * n
    order = list(range(n))
    for turn in range(1, 13):
        rng.shuffle(order)
        for place, p in enumerate(order):
            bonus = rng.randint(1, (6, 3)[place]) if turn > 1 and place < 2 else 0
            pos[p] = move(pos[p], rng.randint(1, 6) + bonus, rng, bridge)
            k = kind[pos[p]]
            steps = {"G": 8, "C": -8, "Y": 3, "R": -3}.get(k, 0)
            if k in ("E", "W", "X"):
                ranks = sorted(order, key=lambda a: distance[pos[a]])
                if k == "E":
                    good = rng.random() < .35 + .4 * ranks.index(p) / (n - 1)
                    steps = rng.randint(2, 5) * (1 if good else -1)
                else:
                    victim = rng.choices(ranks, [0 if a == p else (n-i)**2 for i, a in enumerate(ranks)])[0]
                    if k == "W":
                        pos[p], pos[victim] = pos[victim], pos[p]
                    else:
                        pos[victim] = move(pos[victim], -rng.randint(3, 5), rng, bridge)
            pos[p] = move(pos[p], steps, rng, bridge)
            if pos[p] == goal:
                return turn
    return 13


if __name__ == "__main__":
    print("main, bridge, fork, join", goal, distance[0], fork, join)
    bridge = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    for n in range(3, 9):
        rng = random.Random(20261220 + n)
        finishes = [race(n, rng, bridge) for _ in range(20000)]
        print(n, *[round(100*sum(t <= limit for t in finishes)/len(finishes), 2) for limit in (6, 9, 12)])
