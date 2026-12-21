# Up and Away with 2 players reached directly (backstop): the hold message shows and everyone
# returns to the lobby 15 s after the host starts it. Run from the Lobby with PIE stopped.
assert await start_pie(2)
await asyncio.sleep(1.0)
u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Minigames/UpAndAway/UpAndAway')
out = {'t': []}
try:
    for i in range(400):
        await asyncio.sleep(0.1)
        if len(worlds()) == 2 and all('UpAndAway' in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()):
            break
    out['arrived'] = [w.get_name() for w in worlds()]
    await asyncio.sleep(2.0)
    rec = Rec()
    gm().call_method('StartMatch')   # the host holds start (the game waits for it since 21 December)
    await asyncio.sleep(1.0)
    rec.tick(0)
    out['shouts'] = rec.calls
    out['host_shot'] = await shot(worlds()[0], 'ua_hold_host')
    out['client_shot'] = await shot(worlds()[1], 'ua_hold_client')
    out['how'] = [gp(u.GameplayStatics.get_player_controller(w, 0), 'HowCardTitle') for w in worlds()]
    t0 = 4.0
    for i in range(300):
        await asyncio.sleep(0.1)
        names = [w.get_name() for w in worlds()]
        if names and all('Lobby' in n and 'Transition' not in n for n in names):
            out['back_in_lobby_after_s'] = round(t0 + i * 0.1, 1)
            break
    out['final'] = [w.get_name() for w in worlds()]
finally:
    stop_pie(1)
out
