"""Pictures and checks of the lobby's party card (docs/lobby.md, "Party card") from windows at 1920 x 1080, into Saved/LobbyUI/ue/.
Editor open with its MCP server, nothing playing, UE_MCP_URL set. From a terminal:

    python Tools/mp_test/lobby_card.py live            # host and one client: ready, countdown, pads, hold to start, menus, too few players
    python Tools/mp_test/lobby_card.py dev             # made-up players on a client's real card: 1 to 12 rows, long names, code, no Steam, every mode
    python Tools/mp_test/lobby_card.py full --players 5  # that many real players
    python Tools/mp_test/lobby_card.py trip            # lobby, minigame, results, lobby
    python Tools/mp_test/lobby_card.py start --mode 1  # does this mode still start (0 one game .. 4 Cookie Grab)
Prints what each machine's card says and every new Blueprint error. Play settings are put back at the end.
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=('live', 'dev', 'full', 'trip', 'start'))
    p.add_argument('--players', type=int, default=2)
    p.add_argument('--mode', type=int, default=1)
    p.add_argument('--only', default='', help='live and dev: only the parts with these names, comma between')
    a = p.parse_args()
    if not os.environ.get('UE_MCP_URL'):
        sys.exit('Set UE_MCP_URL first: which editor is not guessed.')
    sys.path.insert(0, HERE)
    import run
    src = 'WHAT, N, MODE, ONLY = %r\n' % ((a.what, a.players, a.mode, [x for x in a.only.split(',') if x]),)
    tmp = os.path.join(os.environ.get('TEMP', HERE), 'lobby_card_%d.py' % os.getpid())
    with open(tmp, 'w', encoding='ascii') as f:
        f.write(src + open(os.path.join(HERE, 'lobby_card_scene.py'), encoding='utf-8').read())
    try:
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            run.main(tmp)
        try:
            for k, v in json.loads(json.loads(text.getvalue())).items():
                print(k + ':', v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        except (ValueError, TypeError, AttributeError):
            print(text.getvalue())
    finally:
        os.remove(tmp)


if __name__ == '__main__':
    main()
