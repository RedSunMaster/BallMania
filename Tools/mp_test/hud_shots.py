"""HUD captures of any minigame, by definition name (DA_MG_<name>), from a client window at 1920 x 1080 into
Saved/HUD/games/<game>/. Editor open with its MCP server, nothing playing. From a terminal:

    python Tools/mp_test/hud_shots.py Sumo                          # countdown, start of play, at rest
    python Tools/mp_test/hud_shots.py Sumo --players 3 --tag after --hook Tools/hud/games/sumo_shots.py
    python Tools/mp_test/hud_shots.py HighAndDry --at 1,4,20 --results --lag 150

    --players N   windows, host included (2; never more than 4 while two editors are open)
    --tag T       goes in front of the file names, so rounds don't overwrite each other
    --at A,B      seconds into play to capture (1.2,9: with every prompt up, and at rest once they have faded)
    --hook FILE   Python with `async def hook():`, run in play after the captures. It can use everything in helpers.py and:
                    S, C            the host's world and the first client's (OTHERS: the rest)
                    await snap(name, w=C)     a capture; frame(w=C) the WBP_HudFrame; state(w=C) what it shows
                    await until(fn, secs)     wait for fn() to be true
                    call(w, event, *args)     run an event on w's frame, such as call(C, 'SetBoardMode', 1)
                    out(i), res               knock player i out as the game would; res is printed at the end
    --results     finish the round and capture the results
    --mode M      showdown: starts from the lobby and travels in as a showdown game
    --keep        carry on with a dirty map open (normally refused)

UE_MCP_URL must be set in the same shell call (http://127.0.0.1:8000/mcp, or 8001 for the second editor): it refuses to
guess, because a run in the wrong editor lands in somebody else's play session. Prints the files, what each window's frame
showed and every new Blueprint error in the editor's log. Keep a run to about a minute.
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('game')
    p.add_argument('--players', type=int, default=2)
    p.add_argument('--tag', default='')
    p.add_argument('--at', default='1.2,9')
    p.add_argument('--hook')
    p.add_argument('--results', action='store_true')
    p.add_argument('--lag', type=int, default=0)
    p.add_argument('--mode', default='')
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    if not os.environ.get('UE_MCP_URL'):
        sys.exit('Set UE_MCP_URL first (http://127.0.0.1:8000/mcp or http://127.0.0.1:8001/mcp): which editor is not guessed.')
    sys.path.insert(0, HERE)
    import run
    hook = open(a.hook, encoding='utf-8').read() if a.hook else ''
    src = 'GAME, N, TAG, AT, LAG, MODE, RESULTS, KEEP = %r\n' % ((a.game, a.players, a.tag + '_' if a.tag else '', [float(x) for x in a.at.split(',') if x],
                                                                 a.lag, a.mode, a.results, a.keep),)
    tmp = os.path.join(os.environ.get('TEMP', HERE), 'hud_shots_%d.py' % os.getpid())
    scene = open(os.path.join(HERE, 'hud_shots_scene.py'), encoding='utf-8').read()
    with open(tmp, 'w') as f:                                   # run.py reads the file with the system code page
        f.write((src + scene.replace('#HOOK#', hook)).encode('ascii', 'backslashreplace').decode())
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
