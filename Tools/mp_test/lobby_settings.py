"""Pictures and checks of the lobby's GAME SETTINGS screen (docs/lobby.md, "Game settings screen"), host and one client, windows at
1920 x 1080, into Saved/LobbyUI/ue/settings/. Editor open with its MCP server, nothing playing, UE_MCP_URL set. From a terminal:

    python Tools/mp_test/lobby_settings.py shots     # every mode as the host sees it, drawn in the client's window, and a guest's view
    python Tools/mp_test/lobby_settings.py keys      # real key events: every option, pad and keyboard, what changes and who is cleared
    python Tools/mp_test/lobby_settings.py games     # the catalogue: out and back, leaving the whole menu from it, one game
    python Tools/mp_test/lobby_settings.py guest     # a guest opens, looks, tries to change, goes back
    python Tools/mp_test/lobby_settings.py mouse     # hover and click in the client's window (moves the mouse pointer)
    python Tools/mp_test/lobby_settings.py focus     # the engine's own record of where the focus went, Cookie Grab, pad
    python Tools/mp_test/lobby_settings.py start --mode 4   # start a match and read what arrived
Prints what every machine has and every new Blueprint error. Play settings are put back at the end.
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=('shots', 'keys', 'games', 'guest', 'mouse', 'focus', 'start'))
    p.add_argument('--mode', type=int, default=1)
    p.add_argument('--only', default='', help='shots: only these pictures, comma between')
    p.add_argument('--size', default='', help='another window for the pictures, such as 1600x1000')
    a = p.parse_args()
    if not os.environ.get('UE_MCP_URL'):
        sys.exit('Set UE_MCP_URL first: which editor is not guessed.')
    sys.path.insert(0, HERE)
    import run
    card = open(os.path.join(HERE, 'lobby_card_scene.py'), encoding='utf-8').read()
    shared, end = card.split('\nasync def live(')[0], card[card.index('\nbig = N <= 5'):]
    if a.size:
        end = end.replace('1904 if big', a.size.split('x')[0] + ' if big').replace('1071 if big', a.size.split('x')[1] + ' if big')
    mine = open(os.path.join(HERE, 'lobby_settings_scene.py'), encoding='utf-8').read()
    src = 'WHAT, N, MODE, ONLY = %r\n' % ((a.what, 2, a.mode, [x for x in a.only.split(',') if x]),)
    tmp = os.path.join(os.environ.get('TEMP', HERE), 'lobby_settings_%d.py' % os.getpid())
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(src + shared + '\n\n' + mine + '\n' + end)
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
