"""Seeded offline greedy play. Run python Tools/magma_loop_sim.py [games per cell] [cost start].

Route and branch statistics. The shard economy (start 5, jar 14 + 3 per jar owned, board payouts by place) is
modelled in Tools/board_economy_sim.py, the tuning record; this file keeps a flat price and its own payouts."""
import random
import sys
from collections import Counter
from statistics import mean
from magma_loop_layout import SPACES, DIST, exits, place_jar


COST, START = 15, 5


def game(n, target, rng, picks, gaps):
    pos, bank, jars = [0]*n, [START]*n, [0]*n
    trails = [[] for _ in pos]
    order = list(range(n))
    rng.shuffle(order)
    jar = place_jar(rng, pos)
    turn = last = 0
    for rnd in range(1, 201):
        for rank,i in enumerate(order):
            turn += 1
            moves = rng.randint(1,6)
            if rnd > 1 and rank < 2:
                moves += rng.randint(1,6 if rank == 0 else 3)
            effect = False
            while moves:
                s = SPACES[pos[i]]
                if moves < 0:
                    pos[i] = trails[i].pop() if trails[i] else s["prev"]
                    moves += 1
                    continue
                options = exits(s)
                if len(options) == 2:
                    best = min(DIST[v][jar] for v in options)
                    v = rng.choice([v for v in options if DIST[v][jar]==best])
                    picks[s["id"], int(v==s["alt_next"])] += 1
                else:
                    v = options[0]
                trails[i].append(pos[i])
                pos[i] = v
                moves -= 1
                if v == jar and bank[i]>=COST:
                    bank[i] -= COST
                    jars[i] += 1
                    if last:
                        gaps.append(turn-last)
                    last = turn
                    if jars[i] == target:
                        return rnd,sum(jars),max(jars)
                    jar = place_jar(rng,pos,jar)
                if moves or effect:
                    continue
                kind = SPACES[v]["kind"]
                effect = True
                moves = {"Y":3,"G":8,"C":-8}.get(kind,0)
                bank[i] = max(0,bank[i]+{"B":3,"R":-3}.get(kind,0))
                if kind in ("W","X","E"):
                    leaders = sorted(order,key=lambda j:(-jars[j],-bank[j]))
                    if kind=="E":
                        win = rng.random() < .35+.4*leaders.index(i)/(n-1)
                        bank[i] = max(0,bank[i]+rng.randint(2,6)*(1 if win else -1))
                    else:
                        j = rng.choices(leaders,[0 if j==i else (n-r)**2 for r,j in enumerate(leaders)])[0]
                        if kind=="X":
                            bank[j] = max(0,bank[j]-5)
                        else:
                            pos[i],pos[j] = pos[j],pos[i]
                            trails[i],trails[j] = [],[]
        if not target and rnd==12:
            return rnd,sum(jars),max(jars)
        rng.shuffle(order)
        for k,i in enumerate(order):
            bank[i] += ([7, 1] if n == 2 else [round(8 * ((n - 1 - j) / (n - 1)) ** 1.25) for j in range(n)])[k]
    raise RuntimeError("200-round cap")


def run(samples):
    all_picks = Counter()
    print("cost",COST,"start",START)
    print("players | rounds to 3 | turns/claim gap | total in 12 | winner in 12 | Alt %")
    for n in range(3,9):
        picks, gaps = Counter(), []
        rng = random.Random(710+n)
        race = [game(n,3,rng,picks,gaps) for _ in range(samples)]
        fixed = [game(n,0,rng,picks,[]) for _ in range(samples)]
        all_picks.update(picks)
        print(n,*(round(x,2) for x in (mean(r[0] for r in race),mean(gaps),mean(r[1] for r in fixed),
              mean(r[2] for r in fixed),100*sum(c for (_,a),c in picks.items() if a)/sum(picks.values()))))
    for s in SPACES:
        if s["labels"]:
            a,b = (all_picks[s["id"],k] for k in range(2))
            print(s["id"],s["labels"],round(100*b/(a+b),1),"% Alt",a+b,"choices")


if __name__ == "__main__":
    if len(sys.argv)>3:
        COST, START = map(int,sys.argv[2:4])
    run(int(sys.argv[1]) if len(sys.argv)>1 else 250)
