"""Pictures of the results screen (docs/minigame-framework.md, "Results card") from a client window at 1920 x 1080, into
Saved/ResultCards/ue/. Editor open with its MCP server, nothing playing, UE_MCP_URL set. From a terminal:

    python Tools/mp_test/results_card.py Sumo --mode one                   # finish a round, title and card
    python Tools/mp_test/results_card.py Sumo --mode showdown --scores 3,5 # host 3 points, client 5 (games with a score)
    python Tools/mp_test/results_card.py Sumo --mode final                 # First to Cookies that ends with this game
    python Tools/mp_test/results_card.py Sumo --mode showdown --tie 5,2    # equal results, and these dice
    python Tools/mp_test/results_card.py Sumo --mode dev                   # made-up players: 2 to 12 rows, long names, all modes
    --first A,B  a score game is played first with these points, then the next game that comes
    --team A,B  points for ORANGE and BLUE (Shunt)
    --metres "9,3/6,6"  with --team: the metres of ORANGE's and BLUE's players, in player_array order (sides are dealt by lot, so the longer list goes to the
                bigger team; prints 'sides'; 9,3,3/9 makes one side of three by force), and then every rule about the winning team is checked on the host and all clients, and that the game goes on
    --idle 3    with --metres: players (0 is the host) who did nothing all round and stand in no list; 0,1 for several
    --bots 0/9  with --metres: metres without a player for ORANGE's and BLUE's total
    --lean 300  with --metres: the wagon stands this far to BLUE's end (minus: ORANGE's) when the round ends
    --leave     with --tie and 3 players or more: somebody who has to roll leaves before throwing (not the host or the window in the pictures)
                `Shunt --mode jarboard` plays the board's first minigame with every other game left out of the draw, for this match only
    --out N     player N (0 is the host) goes out, for a game that is won by staying in
    --fly gold  Up and Away with --players 3, played to its end (40 s): the host rides the gold balloon (low: a first one; top: gold, and the client is on the
                hilltop at the end)
    --face      no pictures: how far the winner's face is turned from each machine's camera, for eight seconds
                On the board also what each piece looks at (BP_BoardLife's Topic numbers), and --alone puts the winner on a space of their own
    --at A,B    seconds after the results began to capture (0.6,1.2,2.6,4.5)
    --host      capture the host's window as well
    --winner K  the end of a board match: player K wins (cookiegrab: the most cookies; race: nearest the temple, so alone unless --space is given too, and
                then the first in the turn order wins whoever K is)
    --space I   and before that every piece goes to space I of the board. Prints 'pose': the pieces' places before and after, and on each machine how far
                every other piece is from the line between the camera and the winner
Prints the files, what each machine's card says and every new Blueprint error. The board: `Board --mode board` and `jarboard` (the first minigame of a race or
a Cookie Grab match, whichever comes), `Board --mode cookiegrab` and `Board --mode race` (the end of a match of one round).
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('game')
    p.add_argument('--mode', default='one')
    p.add_argument('--players', type=int, default=2)
    p.add_argument('--scores', default='')
    p.add_argument('--first', default='')
    p.add_argument('--team', default='')
    p.add_argument('--tie', default='')
    p.add_argument('--metres', default='')
    p.add_argument('--idle', default='')
    p.add_argument('--bots', default='')
    p.add_argument('--lean', type=float, default=0.0)
    p.add_argument('--leave', action='store_true')
    p.add_argument('--out', type=int, default=-1)
    p.add_argument('--at', default='0.6,1.2,2.6,4.5')
    p.add_argument('--host', action='store_true')
    p.add_argument('--tag', default='')
    p.add_argument('--dev', default='')
    p.add_argument('--face', action='store_true')
    p.add_argument('--fly', default='', choices=['', 'low', 'gold', 'top'])
    p.add_argument('--winner', type=int, default=-1)
    p.add_argument('--space', type=int, default=-1)
    p.add_argument('--alone', action='store_true')
    a = p.parse_args()
    if not os.environ.get('UE_MCP_URL'):
        sys.exit('Set UE_MCP_URL first: which editor is not guessed.')
    sys.path.insert(0, HERE)
    import run
    nums = lambda t, f: [f(x) for x in t.split(',') if x]
    src = 'GAME, MODE, N, SCORES, FIRST, TEAM, TIE, OUTP, AT, HOST, TAG, DEV, FLY, FACE, WINNER, SPACE, METRES, IDLE, BOTS, LEAN, LEAVE, ALONE = %r\n' % ((a.game, a.mode, a.players, nums(a.scores, int), nums(a.first, int), nums(a.team, int), nums(a.tie, int), a.out, nums(a.at, float), a.host,
                                                                      a.tag or a.game.lower() + '_' + a.mode, a.dev, a.fly, a.face, a.winner, a.space,
                                                                      [nums(x, int) for x in a.metres.split('/')] if a.metres else [], nums(a.idle, int), [int(x) for x in a.bots.split('/')] if a.bots else [0, 0], a.lean, a.leave, a.alone),)
    tmp = os.path.join(os.environ.get('TEMP', HERE), 'results_card_%d.py' % os.getpid())
    with open(tmp, 'w') as f:
        f.write((src + open(os.path.join(HERE, 'results_card_scene.py'), encoding='utf-8').read()).encode('ascii', 'backslashreplace').decode())
    try:
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            run.main(tmp)
        try:
            for k, v in json.loads(json.loads(text.getvalue())).items():
                print(k + ':', json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v)
        except (ValueError, TypeError, AttributeError):
            print(text.getvalue())
    finally:
        os.remove(tmp)


if __name__ == '__main__':
    main()
