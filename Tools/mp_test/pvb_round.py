# Pins vs Balls: a whole round with three players (host + 2 network clients), one scenario per run.
# Run 0: the only pin dodges, a client ball chases it.   Run 1: a pin walks into the gutter while
# the ball goes for the other pin.   Run 2: the pin walks off the back edge.   Run 3: chain knock.
# Checks: who is down on every machine, every callout (and when two land in one frame), points
# against the rules, and each pin's camera facing down the lane.
await start_pie(3)
out = {}
async def dodge(w, secs):
    for i in range(int(secs / 0.6)):
        await key(w, ['A' if i % 2 else 'D'], 0.6)
for run in range(4):
    if not await next_live():
        out['stopped'] = (run, gsv('Phase'), gsv('RunState'))
        break
    ws, names, B, Pn = sides()
    rec, p0, rn = Rec(), pts(), gsv('RunNo')
    cam = cams()
    tasks = []
    if rn == 2:
        x0 = find(srv(), names[Pn[0]]).get_actor_location().x
        back = 'S' if [c for c in cam if c[0] == names[Pn[0]][-4:]][0][2] == 180 else 'W'
        tasks.append(kick(ws[Pn[0]], [back], (10600 - x0) / 580.0))
    elif len(Pn) == 1:
        tasks.append(asyncio.ensure_future(dodge(ws[Pn[0]], 8)))
        tasks.append(asyncio.ensure_future(steer(ws[B[-1]], names[Pn[0]], 10)))
    elif rn == 1:
        tasks.append(kick(ws[Pn[0]], ['D'], 2.5))
        tasks.append(asyncio.ensure_future(steer(ws[B[-1]], names[Pn[1]], 10)))
    else:
        a, b = (find(srv(), names[i]).get_actor_location() for i in Pn[:2])
        front = Pn[0] if a.x < b.x else Pn[1]
        tasks.append(asyncio.ensure_future(steer(ws[B[-1]], names[front], 10)))
    await watch(rec, 22)
    for t in tasks:
        try:
            await t
        except Exception:
            pass
    out[rn] = dict(roles=[(names[i][-4:], 'ball' if i in B else 'pin') for i in range(len(names))],
                   pin_cameras=[c for c in cam if c[1] == 1], callouts=rec.calls, points_before=p0,
                   points_after=pts(), end=rec.tl[-1])
out
