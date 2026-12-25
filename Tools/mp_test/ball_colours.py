# Chosen ball colours against seats, on every machine: python Tools/mp_test/run.py Tools/mp_test/ball_colours.py
# Have the Lobby open and nothing playing. Three windows: each asks for a colour past the first twelve, one of them then asks for a taken one,
# and a fourth pick puts a player back on a first-twelve colour that is somebody else's seat number. Saves nothing: Server_SetLook is called as the
# menu's SendLook calls it, the settings file is not touched. Pictures: Saved/MpTest/colours_*.png
import json
BALL, LOOK = '/Game/BallMania/Core/Characters/BP_Character', u.get_default_object(u.load_object(None, '/Game/BallMania/Customise/BFL_Look.BFL_Look_C'))
D = u.load_asset('/Game/BallMania/Customise/DA_Looks')
COLS, NAMES = list(D.get_editor_property('Colours')), [str(n) for n in D.get_editor_property('ColourNames')]
near = lambda a, b: max(abs(a.r - b.r), abs(a.g - b.g), abs(a.b - b.b)) < .004
bad, rec = [], {}


def pc(w): return u.GameplayStatics.get_player_controller(w, 0)
def ps(w): return pc(w).get_editor_property('player_state')


def check(step, want):
    """want: player name -> colour. The same on every machine: the player state, the paint on the ball, the name; seats never move."""
    for w in worlds():
        for p in gs(w).get_editor_property('player_array'):
            n = p.get_player_name(); seat, main = gp(p, 'BallIndex'), gp(p, 'LookMain')
            rec.setdefault('seats', {}).setdefault(n, seat)
            if seat != rec['seats'][n]: bad.append((step, w.get_name(), n, 'seat moved', seat))
            if main != want[n]: bad.append((step, w.get_name(), n, 'LookMain', main, want[n]))
            got = str(gs(w).call_method('BallName', (seat,)))
            if got != NAMES[want[n]] and n[:14] not in got: bad.append((step, w.get_name(), 'name', got, NAMES[want[n]]))
            b = p.get_editor_property('pawn_private')
            if not b: bad.append((step, w.get_name(), n, 'no ball')); continue
            paint = gp(b, 'Ball').get_material(0).get_vector_parameter_value('Color')
            if not near(paint, COLS[want[n]]) or not near(list(gp(b, 'BallColours'))[max(gp(b, 'ColorIndex'), 0) % 12], COLS[want[n]]): bad.append((step, w.get_name(), n, 'paint', str(paint)))


async def go():
    assert not worlds(), 'stop playing first'
    assert await start_pie(3, 40), 'play did not start'
    await asyncio.sleep(2)
    W = worlds()
    rec['first'] = {p.get_player_name(): (gp(p, 'BallIndex'), gp(p, 'LookMain')) for p in gs().get_editor_property('player_array')}
    if len({m for _, m in rec['first'].values()}) != 3 or min(m for _, m in rec['first'].values()) < 0: bad.append(('start', rec['first']))
    want = {}
    ask = lambda w, c, trim=3: pc(w).call_method('Server_SetLook', (c, trim, 2, 5, 1, 0, 1))
    for w, c in zip(W, (16, 24, 13)): ask(w, c); want[ps(w).get_player_name()] = c
    await asyncio.sleep(1.5); check('picks', want)
    for i, w in enumerate(W): await shot(w, 'colours_lobby_%d' % i, 1600)
    ask(W[2], 16); await asyncio.sleep(1); check('taken', want)
    other = gp(ps(W[0]), 'BallIndex')                           # a colour with the number of somebody else's seat is free
    ask(W[2], other); want[ps(W[2]).get_player_name()] = other
    await asyncio.sleep(1); check('seat number', want)
    ask(W[1], 999); ask(W[1], -1); await asyncio.sleep(.6); check('nonsense', want)


try: await go()
except Exception as e: bad.append(repr(e)[:500])
finally:
    if worlds(): stop_pie()
json.dumps(dict(rec=rec, bad=bad), default=str)
