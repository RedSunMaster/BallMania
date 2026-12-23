"""One short round of any game on the current shared parents, host and clients, ended on 1 point against 0 (or the game's own order), with
the results screen of both machines. Captures: Saved/HUD/games/regress/. About 30 s each. UE_MCP_URL set, editor open and not playing.

    python Tools/hud/games/regress.py Sumo [--players 2]"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
import party_checks as pc

HERE = Path(__file__).resolve().parent
HOOK = r'''
def results(w):
    out = []
    for r in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
        if r.get_class().get_name() == 'WBP_ResultRow_C' and r.is_visible():
            out.append(str(gp(r, 'ResultText').get_text()))
    return out


async def hook():
    log.pop('timeline')
    await asyncio.sleep(3)
    for w in worlds():
        await key(w, ['W'], 0.5)
    await snap('play', C)
    log['huds'] = [huds(w) for w in worlds()]
    score = [c for c in gm().get_components_by_class(u.ActorComponent) if 'Score' in c.get_class().get_name()]
    for c in score:                                              # exactly one point for the first player, none for the rest
        for i, p in enumerate(pcs()):
            c.call_method('AddScore', (p, (1 if i == 0 else 0) - gp(p.player_state, 'Score' if gp(p.player_state, 'Score') != 'ERR' else 'Points')))
    log['score_module'] = [c.get_class().get_name() for c in score]
    gm().call_method('FinishMinigame')
    log['phase2'] = await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 10)
    task = asyncio.ensure_future(dice(lambda: False))            # level players throw
    await asyncio.sleep(5)
    log['results'] = [results(w) for w in worlds()]
    await snap('client', C)
    await snap('host', S)
    task.cancel()
    return log
'''
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('game')
    p.add_argument('--players', default='2')
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'hook.py'
        small = "\nSHAPE = (960, 540)\n" + pc.HOOK['wide'].split('async def hook')[0] if a.players != '2' else ''
        f.write_text((HERE / 'party_shots.py').read_text('utf-8') + pc.COMMON + small + HOOK, 'utf-8')
        sys.exit(subprocess.run([sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), a.game, '--tag', 'regress', '--at', '1', '--players', a.players, '--hook', str(f)]).returncode)
