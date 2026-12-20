# Pins vs Balls: count the server's movement corrections in one run at a given lag.
# Pass mark is zero (docs/minigame-framework.md). Search Saved/Logs/BallMania.log for
# "Server: Error for" between the MPTEST lines.
LAG = 50
await start_pie(3)
set_lag(LAG)
await next_live()
trust_clients()
ws, names, B, Pn = sides()
u.log('MPTEST corrections start lag %d' % LAG)
tasks = [asyncio.ensure_future(steer(ws[B[-1]], names[Pn[0]], 8))]
for k in ['D', 'A', 'D', 'A']:
    tasks.append(kick(ws[Pn[-1]], [k], 0.5)); await tasks[-1]
for _ in range(80):
    await asyncio.sleep(0.1)
    if gsv('RunState') == 3:
        break
u.log('MPTEST corrections end')
for t in tasks:
    await t
set_lag(0, False)
'done: count "Server: Error for" in the log between the MPTEST lines'
