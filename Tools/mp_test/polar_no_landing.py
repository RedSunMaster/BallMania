"""Polar Shuffle: nothing on any screen says where a slide will end (24 December 2026).

    python Tools/mp_test/polar_no_landing.py --graph        only looks for leftovers in the widget's graph (editor open): nothing is played
    python Tools/mp_test/polar_no_landing.py                editor open on the PolarShuffle map, not playing: host and one client, about 40 s
    python Tools/mp_test/polar_no_landing.py --lag 150
    python Tools/mp_test/polar_no_landing.py --trip showdown   Lobby map open instead: a showdown (or `--trip board`), the same slides, results, the way out

It drives a run-up and a slide with the stick on both machines and, all the way, lists every widget on each screen and over each ball.
Allowed: the wind's arrow on the snow, and the ring only over a ball that has stopped. The wind is set by the game's own DevWind, so that
the arrow can be looked for. Captures: Saved/MpTest/PSh_nohint_*.png
Saved/playtest24/polar/rehearse.py plays every case against a stand-in for the editor."""
import argparse, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GONE = "Entry Edges TopSpeed BarWide BarHigh BarEms BarHighEms Gauge Track Base Needle NeedleRim Zone1 Zone2 Zone3 Zone5 ZoneSea Tick1 Tick2 Tick3 Tick5 TickSea Balance DrawZones".split()
TOOLS = r'''
import math, time, json
G = u.GameplayStatics


def hud(w): return next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_PSh_HUD_C'), None)
def has(o, n):
    try: o.get_editor_property(n); return True
    except Exception: return False
def speed(b): v = b.get_velocity(); return math.hypot(v.x, v.y)


def look(w, where):
    """One machine, one moment."""
    h = hud(w)
    if h:
        left = [n for n in GONE if has(h, n)]
        if left: bad.append('%s still has %s' % (where, left))
        row, x = gp(h, 'Row').is_visible(), mypawn(w).get_actor_location().x if mypawn(w) else 0
        if row and x > 60: bad.append('%s: the arrow is still up past the red line' % where)
        if x > 60: rec['past_line'] = rec.get('past_line', 0) + 1
        if row and gp(h, 'Row').get_children_count() != 1: bad.append('%s: more than the arrow in the row' % where)
    for b in chars(w, 'PSh_Ball'):
        ring = gp(b, 'Glass')
        if ring and ring.is_visible():
            still, hit = gp(b, 'StillFrac'), gp(b, 'HitPay')
            rec.setdefault('rings', []).append([where, round(speed(b)), round(still, 2), hit])
            if still <= 0 and hit <= 0: bad.append('%s: a ring over a ball that has not stopped' % where)
            if still > 0 and speed(b) > 60 + LAG: bad.append('%s: a ring over a ball that is still moving' % where)
    rec['samples'] = rec.get('samples', 0) + 1


async def arrows(host, client):
    """With wind about, both machines show the arrow, and only the arrow, on the run-up."""
    gs(host).call_method('DevWind')
    await asyncio.sleep(.5 + LAG / 500)
    rec['arrows'] = []
    for w, who in ((host, 'host'), (client, 'client')):
        h = hud(w)
        if not h: bad.append('%s has no wind arrow widget' % who); continue
        rec['arrows'].append([gp(h, 'Row').is_visible(), gp(h, 'Wind').is_visible(), round(gp(h, 'WindSeen'), 2)])
        if rec['arrows'][-1][:2] != [True, True]: bad.append('%s: no arrow on the run-up in wind: %s' % (who, rec['arrows'][-1]))
        look(w, who)
        await shot(w, 'PSh_nohint_%sarrow_on_%s' % (SHOTS_OF, who), 960)


async def slides(host, client):
    """The client's run-up and slide, then the host's, with both machines watched all the way."""
    start = {w: mypawn(w) for w in (host, client)}
    seen = dict.fromkeys((host, client), 0)
    for w, secs in ((client, 2.25), (host, 2.05)):
        G.get_player_controller(w, 0).set_control_rotation(u.Rotator(pitch=-19, yaw=0, roll=0))
        job = asyncio.ensure_future(key(w, ['W'], secs))
        name, shots, end = 'client' if w == client else 'host', set(), time.monotonic() + 14
        while time.monotonic() < end and mypawn(w) in (start[w], None):
            for v, who in ((host, 'host'), (client, 'client')): look(v, who)
            b = mypawn(w)
            if b:
                x = b.get_actor_location().x
                seen[w] = max(seen[w], x)
                for label, there in (('runup', -1300 < x < -300), ('slide', x > 500), ('stopped', gp(b, 'StillFrac') > .4)):
                    if there and label not in shots:
                        shots.add(label)
                        for v, who in ((host, 'host'), (client, 'client')): await shot(v, 'PSh_nohint_%s%s_%s_on_%s' % (SHOTS_OF, name, label, who), 960)
            await asyncio.sleep(.03)
        await job
        await asyncio.sleep(.5 + LAG / 500)
    rec['reached'] = [round(v) for v in seen.values()]
    scored = [sorted([gp(p, 'BallIndex'), gp(p, 'Points')] for p in gp(gs(w), 'player_array')) for w in (host, client)]
    rec['scored'] = scored[0]
    if min(seen.values()) < 700: bad.append('a slide never reached the bands: %s' % rec['reached'])
    if not any(p for _, p in scored[0]): bad.append('nobody scored')
    if scored[0] != scored[1]: bad.append('machines disagree on the scores: %s' % scored)
    if not rec.get('rings'): bad.append('the ring over a stopped ball never showed')
    if not rec.get('past_line'): bad.append('nobody was watched past the red line')
    rec['rings'] = rec.get('rings', [])[:12]
'''
SCENARIO = TOOLS + r'''
SHOTS_OF = ''
rec, bad = dict(lag=LAG), []


async def main():
    assert not worlds(), 'stop playing first'
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    keep = {k: gp(settings, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
    try:
        assert await start_pie(2, 35)
        host = srv()
        client = next(w for w in worlds() if w != host)
        set_lag(LAG, False)
        if gsv('LobbyOpen'): gm().call_method('StartMatch')
        for _ in range(80):
            if gsv('Phase') == 1: break
            await asyncio.sleep(.1)
        if gsv('Phase') != 1: gm().call_method('StartRound')
        await asyncio.sleep(.6)
        await arrows(host, client)
        await slides(host, client)
    except Exception as e: bad.append(repr(e)[:400])
    finally:
        if worlds(): stop_pie(keep['play_number_of_clients'])
        for _ in range(60):
            if not worlds(): break
            await asyncio.sleep(.2)
        for k, v in keep.items(): settings.set_editor_property(k, v)
    rec['bad'] = sorted(set(bad))
    open(OUT, 'w').write(json.dumps(rec))
    return rec
await main()
'''
TRIP = TOOLS + r'''
SHOTS_OF = TRIP + '_'
async def inside(host, client):
    await arrows(host, client)
    await slides(host, client)
'''


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--graph", action="store_true", help="only look for leftovers in the widget's graph and variables")
    p.add_argument("--lag", type=int, default=0)
    p.add_argument("--trip", choices=["showdown", "board"], help="from the lobby, through a match and out again")
    a = p.parse_args()
    if a.trip and (a.lag or a.graph): p.error("--trip goes alone")
    root = os.path.abspath(os.path.join(HERE, "..", "..")).replace("\\", "/")
    bad = []
    if a.graph:
        sys.path.insert(0, os.path.join(HERE, "..", "board"))
        import mcp
        path = "/Game/BallMania/Minigames/PolarShuffle/WBP_PSh_HUD"
        text = mcp.read(path)
        bad = ["the graph still names " + n for n in GONE if "self.%s`" % n in text or "`%s`" % n in text]
    elif a.trip:
        sys.path.insert(0, HERE)
        import game_trip
        bad = game_trip.go("PolarShuffle", a.trip, TRIP, "LAG, GONE = 0, %r\n" % GONE)
    else:
        sys.path.insert(0, HERE)
        import run
        out = root + "/Saved/MpTest/polar_no_landing_%d.json" % a.lag
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.exists(out): os.remove(out)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "case.py")
            open(f, "w", encoding="utf-8").write("LAG, OUT, GONE = %r, %r, %r\n" % (a.lag, out, GONE) + SCENARIO)
            run.main(f)
        bad = json.load(open(out)).get("bad", ["no record"]) if os.path.exists(out) else ["the scenario stopped before the end: see above"]
    print("FAILED: " + "; ".join(bad) if bad else "PASSED")
    sys.exit(bool(bad))


if __name__ == "__main__": main()
