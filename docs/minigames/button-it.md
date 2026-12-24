# Button It

**Status** Built 22 December 2026, enabled 24 December 2026, tested by script only. See [playtest notes](#playtest-notes) for actual tuning and limitations. The [review of 23 December 2026](#review-23-december-2026) is the latest and wins where they differ. The original plan follows. The second editor turn in the playtest notes supersedes the original tuning and the first build. From [minigame-ideas.md](../minigame-ideas.md#12-button-it); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Ram the giant yarn ball so it glows your colour; the next ball it rolls over is pressed into a button and you score |
| Three words | Flatten your friends |
| Format | Free-for-all, score on a timer, nobody goes out |
| Length | 70 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. First user of two shared pieces: the host-driven puck (`BP_Puck`) and the flattened state (`BP_Character.Flatten`) |
| Modules | Score (`Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/ButtonIt` |
| Theme | Inside a wicker sewing box: a round felt court in a biscuit-tin rim, giant cotton reels, pins and a tape measure, under a warm lamp |

**Changes from the ideas doc**, and why:

- **One button per glow.** The ideas doc has the yarn glow your colour and score for "whoever hit it hardest". Here a glow is spent by the first button it makes, so every point needs a fresh ram. Without that, one hard hit could farm several buttons while its owner hid, which fails the lazy tests.
- **Seconds count too (Richard, 24 December 2026).** After his playtest: a leader could dodge the yarn for the rest of the round. Now every second the yarn is yours is a point.
- **"Hit it hardest" made readable.** The glow has a charge equal to the owner's hit, draining over a few seconds. A rival takes the glow only by hitting harder than what is left. Brighter yarn means harder to steal.
- **Your own glowing yarn passes over you.** Being flattened by the ball you just aimed felt like a trap with no counterplay.
- **More yarn at larger counts** (one per four players), following the design rule of one prize per three or four balls. The golden yarn in the last 15 s is an extra ball worth double, not a doubling of everything.

## Rules

1. Balls start spread round the court (12 `BP_MinigameSpawn` markers). The yarn ball (or balls) is already rolling, neutral (cream), during the intro.
2. **The yarn never stops.** It is a `BP_Puck`: host-driven, overlap-only, sliding on the court at a fixed height. Its motion model is in [Blueprints](#blueprints). In short:
   - it slows toward `MinSpeed` (250) but never below it;
   - it bounces off the rim;
   - a weak pull bends its path back through the middle.
3. **Ramming.** A ball rams the yarn when it is within contact range (centre distance under 240) and its own speed toward the yarn's centre, read from before contact, is at least `RamMinSpeed` (300).
   - The yarn gets a push along the line from the ball to the yarn: `HitTransfer` (0.55) x that speed, capped at `HitMaxImpulse` (650). Its speed is then capped at `MaxSpeed` (1100).
   - The rammer is knocked back (`KickBack` 300 + 0.3 x its speed, `KickLift` 150 up).
   - The same ball can't ram the same yarn again for `HitCooldown` (0.35 s).
4. **The glow.** A ram with a push of at least `OwnMinPush` (200) gives the rammer the glow if the push is larger than the yarn's current `Charge`.
   - The yarn turns the owner's colour and a name tag appears over it.
   - `Charge` is set to the push, then drains at `ChargeDrain` (110 a second). At zero the yarn is neutral again.
   - The owner ramming again sets `Charge` to the larger of the two.
5. **Buttons.** A ball inside contact range that isn't ramming is run over:
   - if it is the glow's owner, or flat-immune, nothing happens: the yarn passes over it;
   - otherwise it is flattened (`Flatten(FlatSeconds 2, FlatImmune 1.5)`): pressed into a button in its own colours, unable to move.
   - If the yarn was glowing, the owner scores `ButtonPoints` (3), and the glow goes out: the yarn is neutral.
   - A neutral yarn still flattens, for no points.
6. **Flattened balls** can't move, boost or be bumped (other balls roll over the button). They pop back up after 2 s and shimmer white while immune for 1.5 s more.
7. **Golden yarn.** At `GoldenAt` (55 s) a gold yarn ball drops onto the court centre. A shadow with a shrinking ring and a bell warn of it from 53.5 s; balls under it at the drop are pushed out to the side. It plays by the same rules, but each of its buttons is worth `ButtonPoints` x `GoldenMult` (2), so 6. It has `MinSpeed` 350.
8. **Several yarn balls** pass through each other with an even swap of the speed along the line between their centres (equal masses), worked out on the host.
9. **Nobody falls out.** The rim is a solid tin wall with invisible Pawn-only walls (800 high) above it.
10. **Holding.** The host pays `HoldRate` (1) point for each full second a yarn glows for you, times `GoldenMult` on the golden yarn. Part seconds add up over the round, and start again from nothing in the next.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the court with the yarn already rolling; its rumble is heard as it passes the camera |
| 0 to 5 s | Everyone rams the yarn. The first button, with its pop and "+2", teaches the rule |
| 5 to 53 s | A ram every couple of seconds per yarn; steals of the glow; buttons popping up round the court |
| 53.5 s | Bell, and a shadow with a shrinking ring at the centre |
| 55 s | Shout "GOLDEN YARN!"; the gold yarn drops; the music switches to its intense version |
| 55 to 70 s | Everyone fights for the gold yarn while the others keep rolling |
| 70 s | Results by score |

## Tuning

All on `BP_MG_ButtonIt_GM`, category `Tune`, and copied onto each `BP_BI_Yarn` when it is spawned. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `MinSpeed`, `MinSpeedGold` | 250, 350 | Make the yarn harder to dodge | Make it easier to line up a ram |
| `MaxSpeed` | 1100 | Wilder, faster swerves | Calmer yarn |
| `Drag` | 90 (cm/s per second above `MinSpeed`) | A ram's speed fades sooner (heavier) | A ram carries further |
| `CentrePull` | 140 (cm/s per second at the rim) | Keep the yarn in the middle | Let it reach the rim more |
| `PullDeadRadius` | 500 | Wider calm middle | Pull from nearer the centre |
| `RimRestitution`, `RimJitter` | 0.85, 10 degrees | Livelier, less predictable bounces | Duller, more predictable |
| `RamMinSpeed` | 300 | Ramming takes a real run | Gentle touches count as rams |
| `HitTransfer` | 0.55 | Rams swerve the yarn more | Heavier yarn |
| `HitMaxImpulse` | 650 | Boosted rams dominate | Rolling rams matter more |
| `ContactMargin` | 15 | Easier to touch (and to be flattened) | Tighter contact |
| `KickBack`, `KickLift` | 300, 150 | Rammers fly further back | Rammers can follow up |
| `HitCooldown` | 0.35 s | | |
| `OwnMinPush` | 200 | Only real rams take the glow | Taps take it |
| `ChargeDrain` | 110 a second | Glows run out sooner (more neutral yarn) | Glows last |
| `ButtonPoints`, `GoldenMult` | 3, 2 | | |
| `HoldRate` | 1 point a second | Having the yarn matters more | Buttons matter more |
| `HoldLag` | 0.25 s | How far behind the clock the host pays, so a steal judged late is never paid twice | |
| `FlatSeconds`, `FlatImmune` | 2, 1.5 s | Longer setback | Quicker return |
| `PlayersPerYarn` | 4 | Fewer yarn balls | More yarn balls |
| `GoldenAt` | 55 s | | |
| `StartSpeed` | 450 | | |

## Player counts

| Players | Yarn balls | Court | Notes |
|---|---|---|---|
| 2 | 1 (+ gold at 55 s) | Small (radius 1800) | A duel: steer it at your rival while they steer it back. No AI |
| 3 to 4 | 1 (+ gold) | Small | Steals of the glow decide most buttons |
| 5 to 8 | 2 (+ gold) | Small | Two yarn balls crossing; nowhere is calm for long |
| 9 to 12 | 3 (+ gold) | Large (radius 2400, `BP_ArenaExtension`, `MinPlayers` 9) | Busy, chaotic court. Check the camera copes with three 4 m balls |

- The yarn count is `ceil(PlayersAtStart / PlayersPerYarn)`, from the shared head-count scaling, set when the lobby closes (not at `BeginPlay`).
- **A player who leaves mid-game:** their glow, if any, goes neutral; any button they were in disappears; the yarn count stays. They are unranked, as the framework does for leavers.
- A late joiner starts flat-immune for 1.5 s at a free spawn marker.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_BI_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | A rolling ram (about 385 push) should be worth doing, not only boosted ones |
| `bCanJump` | off | The yarn is 4 m tall; a jump can't clear it, so it would only confuse |
| `bCanBoost` | on, "BOOST" | The big ram, and the escape |
| `BoostPower` | 3.0 | Default: 1470 boost, which the push cap (650) limits |
| `bCanDraft`, `bSlopeSpeed` | off | Flat court |

`BumpScale` on the game mode: 1.0. Shoving a rival into the yarn's path is part of the game.

## Arena

Units are cm, relative to the court floor (`FloorZ`; put the floor at z 2000 like the template). `ArenaCentre` is the court centre at floor height. `ViewScale` 1.4.

```
            top view (not to scale)
        ___________________________
     _-'  tin rim r 1800 (2400 large)'-_
   /    spawn ring r 1300 (12 markers)   \
  |        ____                            |
  |      /      \   calm middle r 500      |
  |     |   O    |  (no pull inside)        |
  |      \______/      yarn r 200          |
  |   pull rises toward the rim            |
   \                                     /
     '-_____________________________-'
```

- **Court:** a flat felt disc of radius 1800 (small) or 2400 (large). No obstacles inside the rim: the yarn is overlap-only and would pass through them.
- **Rim:** a solid tin wall 300 high, blocking balls, with invisible Pawn-only walls up to 800. The yarn reflects by rule when its centre reaches `RimRadius - 200` (1600 small, 2200 large); it never touches the wall's collision.
- **Spawn markers:** 12 on a circle of radius 1300 (small) and 1800 (large), 92 above the floor.
- **Yarn start:** one at the centre; two at (-600, 0) and (600, 0); three at radius 700, 120 degrees apart. Random headings, `StartSpeed` 450.
- **Large court** for 9 to 12 players: a second rim and court tagged `Extension`, the small rim's walls tagged `NoExtensionWall`, and the small rim mesh tagged `NoExtension`. The game mode reads `RimRadius` from whether the extension is open.
- **Floor markings** teach the space: a pale centre circle of radius 500 (the calm middle) and a stitched seam at radius 1200.
- **Scenery** outside the rim only: cotton reels, a thimble, a tomato pincushion with pins, open scissors and the box's quilted wall at radius 4000, 1200 tall. Keep tall pieces past 2500 so the intro sweep has open sky (check with captures along its path).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_ButtonIt_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `SpawnYarn` (at `StartRound`, count from `PlayersAtStart`), `OnYarnHit`, `OnYarnOverrun`, `GoldenWarn` (53.5 s), `DropGolden` (55 s), `ResetArena` (destroys the yarn and clears flats); game-state class `BP_BI_GS`, controller `BP_BI_PC`, pawn `BP_BI_Ball` |
| `BP_BI_GS` | `BP_Minigame_GS` | Replicated `GoldenAt` (server time, for the HUD countdown and bell) |
| `BP_BI_PC` | `BP_Minigame_PC` | Movement defaults; `bUseHudFrame` on, feeds the frame in `FeedHud` |
| `BP_BI_Ball` | `BP_Character` | Shows `SM_Sewing_Button` in the player's colours while flat (`OnFlatChanged`) |
| `BP_BI_Yarn` | `BP_Puck` | Replicated `Owner` (player state), `Charge`, `bGolden`. Tints its dynamic material from the owner's main colour, glow strength from `Charge / HitMaxImpulse`; spins the mesh from its displayed velocity (spin rate = speed / 200 radians a second); `WBP_BI_YarnTag` widget component over it |
| `WBP_BI_HUD` | UserWidget | No longer created (23 December 2026), kept for rollback |
| `WBP_BI_YarnTag` | UserWidget | Owner name on a `WBP_Pill` in their colour; "YOURS" for the local owner |
| `DA_MG_ButtonIt` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12, `TeamSetup` 0 |

The shared pieces first needed here (see the [playbook](README.md#shared-pieces)). Build both in the shared bases so Shunt! and a later football game can reuse them, then document them in [minigame-framework.md](../minigame-framework.md).

### Shared: host-driven puck (`Minigames/Core/BP_Puck`)

A replicated actor (Replicates on, Replicate Movement **off**). Its mesh has no collision at all and ignores the camera. The host moves it; every other machine draws it where it predicts it to be.

**Settings** (instance-editable, set by the game mode at spawn):

| Variable | Button It | Meaning |
|---|---|---|
| `Shape` | Sphere | Sphere (`Radius`) or Box (`HalfExtent`) for the contact test |
| `Radius` / `HalfExtent` | 200 / - | Contact size |
| `MinSpeed`, `MaxSpeed`, `Drag` | 250, 1100, 90 | Speed floor, ceiling, and how fast speed above the floor fades (cm/s per second). `MinSpeed` 0 lets it stop |
| `CentrePoint`, `CentrePull`, `PullDeadRadius` | `ArenaCentre`, 140, 500 | The pull toward the centre |
| `RimRadius`, `RimRestitution`, `RimJitter` | 1600, 0.85, 10 | Circular bound for the centre, bounce, random turn added at each bounce |
| `bLockAxis`, `Axis`, `AxisMin`, `AxisMax` | off | One-axis mode (Shunt!): moves only along `Axis`, between `AxisMin` and `AxisMax` |
| `RamMinSpeed`, `HitTransfer`, `HitMaxImpulse`, `ContactMargin`, `HitCooldown` | 300, 0.55, 650, 15, 0.35 | The hit model |
| `KickBack`, `KickLift` | 300, 150 | Rammer knock-back |

**Motion model** (`Step(Pos, Vel, Dt)`, a pure function used by the host and by client prediction, in sub-steps of at most 1/60 s; positions are in the court plane, height fixed at `FloorZ + Radius`):

1. **Drag:** if speed > `MinSpeed`, speed = max(`MinSpeed`, speed - `Drag` x Dt). Direction unchanged. If speed is under `MinSpeed` and `MinSpeed` > 0, speed is raised to `MinSpeed` (it never stops).
2. **Centre pull:** with d the distance from `CentrePoint`, beyond `PullDeadRadius` add an acceleration toward the centre of `CentrePull` x (d - `PullDeadRadius`) / (`RimRadius` - `PullDeadRadius`). Then put the speed back to what it was before the pull. The pull only bends the path, so it can't speed the yarn up or stall it. At 450 speed the turning radius at the rim is about 1450, a gentle curve.
3. **Move:** Pos += Vel x Dt.
4. **Rim:** if d > `RimRadius` and the velocity points outward (Vel . n > 0, n the outward normal), reflect: Vel = Vel - (1 + `RimRestitution`) x (Vel . n) n. Turn the result by a random angle up to `RimJitter` (host only), and put Pos back on the circle. Then re-apply step 1's floor.
5. **One-axis mode:** velocity and position are projected onto `Axis`. Reaching `AxisMin` or `AxisMax` fires `OnAxisEnd` (host) and stops it; nothing reflects.

**Hits** (host only, in the puck's tick, which runs every frame on the host; contact is by distance, never by hit events):

- The puck keeps each nearby ball's velocity from the previous host frame (`PrevVel`, a map from ball to vector, filled for balls within twice the contact range). **Speed from before contact** is the larger of the current and previous velocity's component toward the puck's centre, so a ball that has just been slowed by another bump or a wall still counts what it brought.
- **Contact:** sphere, the 3D centre distance is under `Radius` + 25 + `ContactMargin` (240 here); box, the ball centre is within `HalfExtent` + 25 + `ContactMargin` on every axis.
- **Ram:** contact, the ball isn't in `HitCooldown` for this puck, and its speed toward the centre is at least `RamMinSpeed`. Then:
  - n = the horizontal unit vector from ball to puck (one-axis mode: the sign of the ball's side along `Axis`);
  - push = `ComputePush(Ball, Speed)`, an overridable function that returns min(`HitMaxImpulse`, speed x `HitTransfer`) by default (Shunt! overrides it to scale by run-up);
  - Vel += n x push, then the speed is capped at `MaxSpeed`;
  - the ball is launched with `LaunchCharacter` through the shared launch path (so `BP_Character.OnLaunched` sets `TrustUntil`): -n x (`KickBack` + 0.3 x speed), plus `KickLift` up, overriding its horizontal velocity;
  - `OnPuckHit(Ball, Push, Speed)` fires for the game;
  - the new state is sent at once (below).
- **Overrun:** contact without a ram fires `OnPuckOverrun(Ball)`. The game decides what it does (Button It flattens; Shunt! shoves aside). The puck never decides it alone, so a game can let some balls through.
- **Puck against puck:** two sphere pucks closer than the sum of their radii and closing swap the parts of their velocities along the line between centres (equal masses), then each is pushed apart to touching.

**Replication:**

- Replicated with RepNotify: `PuckState` (struct: `Pos`, `Vel`, `StateTime` from `GetServerWorldTimeSeconds`, `Seq`).
- The host refreshes it 10 times a second (`NetUpdateFrequency` 10) and at once, with `ForceNetUpdate`, after every ram, rim bounce, puck-against-puck swap and game event that changes velocity.
- **Clients extrapolate:** each frame, predicted = `Step` run from `PuckState` forward to the current server time (sub-steps of 1/60 s, at most 0.5 s ahead; past that, hold). Rim jitter is host-only, so after a bounce the client is briefly off until the forced update lands.
- **Smoothing:** when a new state arrives, the gap between where the client was drawing the puck and the new prediction is stored as `ErrorOffset` and faded to zero over `SmoothTime` (0.15 s). Over `SnapDistance` (250) it snaps instead.
- The host draws the true state.
- Spin, glow and sounds come from the displayed velocity on each machine, so no extra RPC.

**Why overlap-only, and why not physics:**

- A moving blocking collider pushes a predicted client ball on the host differently from on the client, and the host corrects it: rubber-banding (see [networking](../unreal/networking.md#movement-and-bouncing)).
- A replicated simulated body drifts apart between machines (Pins vs Balls' lesson) and needs C++ to resimulate.
- So the puck has no collision, and every effect on a ball goes through `LaunchCharacter` (covered by `TrustUntil`) or a state the owning machine applies itself (the flattened state).

### Shared: flattened state (`BP_Character.Flatten`)

- **`Flatten(Seconds, ImmuneAfter)`** (host only):
  - sets the replicated `FlatUntil` and `FlatImmuneUntil` (server times);
  - sets `TrustUntil` to `FlatUntil` + 0.5, so the host takes the client's stopped position as it comes;
  - calls `ForceNetUpdate`.
- **`IsFlat()` and `IsFlatImmune()`** are pure, from the server clock.
- **Every machine, in the ball's tick,** while flat:
  - the mesh eases to scale (1.6, 1.6, 0.2) over 0.08 s, sitting on the floor; the hat is hidden;
  - the capsule ignores Pawn and Vehicle, so other balls roll over the button but it still rests on the world;
  - `OnFlatChanged(bFlat)` fires for the game's own look (Button It shows its button mesh).
- **On the owning machine and the host:**
  - input is ignored and velocity zeroed;
  - the boost is refused, as for `Frozen`.
  - `ApplyFrozen` must treat flat as frozen. It switches movement back on for anything not `Frozen` (Pins vs Balls' lesson), so check `IsFlat()` there rather than disabling movement once.
- **Pop back:** at `FlatUntil` the mesh stretches to (0.8, 0.8, 1.4) and back over 0.25 s.
- **Immune:** until `FlatImmuneUntil` the ball's material flashes white at 6 Hz (the same shimmer as Lightning Rod's immune state; share it).
- Scrap Heap and Demolition Day reuse it.

**Fun log** events (the shared `FunLog`, built with Lightning Rod): `score`, `lead`, `hit` (a ram; value = push), `own` (glow changes hands; value = charge), `steal` (glow taken from another player), `button` (value = points), `flat` (player flattened), `lapse` (a glow drained to nothing), `golden`.

**Per-player pop** (built with Lightning Rod) for "+2 BUTTON", "FLATTENED!", "GLOW STOLEN!".

## Networking

- The host decides every ram, glow, button and point, by distance in the puck's host tick. Nothing is judged on a client.
- **Rams** launch the rammer through the shared launch path, so `TrustUntil` covers them. **Flattening** stops a ball without a launch, so `Flatten` sets `TrustUntil` itself. Count corrections at 150 ms for both.
- **The yarn** is never replicated as movement: clients extrapolate `PuckState` (see the puck above). Measured at 150 ms, the client should draw the yarn within 60 of the host's position at the same server time on a straight run, and within 250 just after a ram or rim bounce, settled in 0.2 s.
- **What a client sees at 150 ms:** the host judges contact where it sees the client's ball, about 75 ms behind. A client ramming the yarn may see its ball sink a little into the yarn before the knock-back arrives. `ContactMargin` covers some of it. If it reads badly, widen the contact range for a remote ball by its closing speed x its one-way ping, capped at 60, and say so in the spec.
- `Owner` and `Charge` replicate on the yarn; flats replicate on the ball. Call `ForceNetUpdate` on the yarn at each glow change and on the ball at each flatten.

## UI

**Definition:**

- `DisplayName` BUTTON IT.
- `Tagline` "Flatten your friends".
- `HowToPlay`: "Hit the yarn fast, or it flattens you." / "Score every second it's your colour." / "Score 3 more when it flattens a rival."
- `ControlHints`: move, boost.
- `AccentColour` thread pink (0.95, 0.35, 0.6).
- `Icon`: a yarn ball rolling over a four-hole button.

**How-to card:** the shared card, with the boost row and no jump row.

**HUD as built (23 December 2026):** on the shared [HUD frame](../minigame-framework.md#hud-frame). Tested by script only, 24 December 2026: host and one client, no lag and 150 ms, a showdown, a Cookie Grab trip, back to the lobby in mid round, and a third player leaving in mid round. No errors. BUTTON! on a client at 150 ms was not seen: the test's real yarn flattened the host first. Captures in `Saved/HUD/games/ButtonIt/`, sheet `Saved/HUD/games/elimination/sheet_new_three.jpg`.

Open: GOLD BUTTON! is pale yellow on pale felt, so it reads weakly. A stolen glow is told up to about 2 s late when FLATTENED! is already showing, because alerts take turns.

- Meter with a yarn icon: fills to the golden yarn, urgent in its last 5 s, gone once it is live.
- Status, bottom right: "YOUR YARN n%" in your colour while a yarn glows for you, "BACK IN n.n" while flattened. Otherwise the nearest yarn's holder, "TEAL HAS IT" in that player's colour, or "YARN IS FREE".
- Alerts, yours only: FLATTENED!, FLATTENED BY X, GLOW STOLEN!, BUTTON!, GOLD BUTTON!
- YOU marker when yarn hides your ball. The boost prompt hides while you are flat.

**First HUD design (`WBP_BI_HUD`, replaced by the above):**

- **Your glow chip**, beside your score: while a yarn glows your colour, a `WBP_Pill` in your colour reads "YOUR YARN" with a bar draining with `Charge`. It pops 6% when you take or lose the glow.
- **Gold countdown:** from 50 s, a gold `WBP_Pill` under the clock, "GOLDEN YARN IN 5".
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Yarn glow:** the yarn takes the owner's main colour, glowing in proportion to `Charge`; neutral is cream with dark strands. Over it, `WBP_BI_YarnTag` shows the owner's name on a pill in their colour, with "YOURS" on your own screen. The tag is the shape cue: colour alone could match a rival's customised ball.
- **Button:** a flattened ball is a four-hole button in that player's main and trim colours, so you can see who was pressed.
- **Numbers:** a white "+2" rises over the owner when a button scores, and a gold "+4" for the gold yarn.
- **Immune shimmer** after popping up (shared with the flattened state).

**Per-player pops:**

- For the owner: "+2 BUTTON" (pink), "+4 GOLD BUTTON" (gold), "GLOW STOLEN!" (Slate) when a rival takes it.
- For the flattened player: "FLATTENED BY `NAME`" (red), or "FLATTENED!" by a neutral yarn.

**Shouts** (global only): "GOLDEN YARN!" at 55 s.

**Camera:** the follow camera with a 600 arm (`ViewArm`). When a yarn hides your ball, the shared [see-through window](../minigame-framework.md#see-through-window) opens over it.

**Results:** "`N` points".

## Art

**The court, rim, walls and props were replaced on 23 December 2026: see [the scenery](#the-scenery-23-december-2026).** The table below is the first set. Yarn, button, reel, thimble, pincushion, pin and scissors are still used.

Script `Tools/blender/assets/sewing_box.py` (`-- sewing_box`); import with `Tools/button_it_import.py`; map with `Tools/button_it_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Sewing_Court` | Felt disc, radius 18.6 m (under the rim), 0.6 m thick; a pale centre circle of radius 5 m and a stitched seam ring at 12 m. Origin at the centre of the top | `Felt` (`MI_Kit_SewingFelt`), `Pale` (`MI_Kit_SewingFeltPale`), `Stitch` (`MI_Kit_SewingStitch`) | One flat box |
| `SM_Sewing_CourtLarge` | The same at radius 24.6 m | Same | One flat box |
| `SM_Sewing_Rim` | Tin wall ring, inner radius 18 m, 0.4 m thick, 3 m tall, rolled lip, 32 facets; a tape-measure band round the top. Origin at the floor centre | `Tin` (`MI_Kit_Silver`), `Tape` (`MI_Kit_SewingTape`) | 32 box hulls (`UCX_`) |
| `SM_Sewing_RimLarge` | The same at inner radius 24 m, 40 facets | Same | 40 box hulls |
| `SM_Sewing_Yarn` | Yarn ball, radius 2 m: a coarse sphere (about 24 facets round) wrapped in about 16 flat strand ribbons on tilted great circles, and a loose 1 m tail. Origin at the centre | `Yarn` (`MI_Kit_SewingYarn`, recoloured per actor), `Strand` (`MI_Kit_SewingYarnDark`) | None |
| `SM_Sewing_Button` | Four-hole button, 0.8 m across, 0.1 m thick, raised rim and dished face. Origin at the bottom centre | `Tint` (main colour), `Trim` (trim colour), both repainted like the hats' `Tint` | None |
| `SM_Sewing_Spool` | Cotton reel, 3 m tall, 2.4 m flanges, thread wound on it. Origin at the foot | `Wood` (`MI_Kit_DockWoodLight`), `Thread` (`MI_Kit_CandyRed`, `MI_Kit_Mint` or `MI_Kit_ChinaBlue` per actor) | None |
| `SM_Sewing_Thimble` | 4 m tall, dimpled in coarse rows. Origin at the foot | `MI_Kit_Silver` | None |
| `SM_Sewing_Pincushion` | Tomato pincushion 8 m across, 5 m tall, segmented, leaf cap. Origin at the foot | `Cushion` (`MI_Kit_SewingCushion`), `Leaf` (`MI_Kit_Mint`) | None |
| `SM_Sewing_Pin` | 6 m pin with a 0.8 m round head. Origin at the tip | `Head` (`MI_Kit_CandyRed`), `Steel` (`MI_Kit_Iron`) | None |
| `SM_Sewing_Scissors` | Open scissors, 14 m long, lying flat. Origin at the pivot, on the ground | `Blade` (`MI_Kit_Silver`), `Handle` (`MI_Kit_CandyRed`) | None |
| `SM_Sewing_BoxWall` | One of 12 quilted wall panels of the sewing box, 21 m wide, 12 m tall, curved for radius 40 m, wicker outside. Origin at the foot centre, facing -X (inward) | `Lining` (`MI_Kit_SewingLining`), `Wicker` (`MI_Kit_SewingWicker`) | None |

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_SewingFelt` | Pale sage (0.62, 0.72, 0.6) | `Variation` 0.12, `VariationScale` 120. Safe floor: pale and matte |
| `MI_Kit_SewingFeltPale` | Cream sage (0.82, 0.86, 0.76) | The calm middle |
| `MI_Kit_SewingStitch` | Cream (0.95, 0.9, 0.8) | |
| `MI_Kit_SewingTape` | Tape yellow (1.0, 0.78, 0.2) | |
| `MI_Kit_SewingYarn` | Warm cream (0.95, 0.88, 0.75) | `EmissiveColor` = `Color`; both set per actor by a dynamic instance; strength 0 neutral, up to 1.5 at full charge |
| `MI_Kit_SewingYarnDark` | Cream x 0.6 | Dynamic too, 0.6 x the owner colour |
| `MI_Kit_SewingGold` | Gold (1.0, 0.75, 0.15) | Emissive strength 1.2, green kept below red |
| `MI_Kit_SewingCushion` | Tomato red (0.8, 0.15, 0.1) | |
| `MI_Kit_SewingLining` | Dusky pink quilt (0.85, 0.6, 0.65) | Emissive 0.3 = `Color`, shadows off on the panels (giant room walls go dark) |
| `MI_Kit_SewingWicker` | Wicker (0.65, 0.45, 0.25) | `Variation` 0.25, `VariationScale` 60 |

**Map** (`Tools/button_it_build.py`, safe to rerun):

- court and rim, large court and rim tagged `Extension` / `NoExtension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- invisible walls (a ring of 24 boxes for each rim, Pawn only, 800 high, tagged `NoExtensionWall` / `ExtensionWall`), 12 spawn markers per size;
- the scissors, the 12 box-wall panels and 88 pieces placed by `Tools/button_it_layout.py`;
- a warm lamp light from above one side, a soft fill, and a sky light.

`KitGallery` has `Gallery/Sewing` and `Gallery/SewingEnv`.

### The scenery (23 December 2026)

Pink quilted sewing box in a sewing room, matched to [the concept](../../MinigameConcepts/12-button-it.jpg). Looks only: rules, tuning and collision are unchanged. Tested by script only.

- **Court:** pale linen in large quiet facets, a scalloped hem, stitched rings and wheat sprigs. Everything is flat to the eye, 1.6 cm at most, so nothing trips a ball. Neutral yarn stands out more than on the old checks.
- **Rim:** planked wood with the tape measure along the inside top. Its hulls match the old rim.
- **Behind the rim:** big reels, the pincushion, a button tin, thimble, fabric, tape and wooden buttons, in uneven clusters. There is one set per rim size, tagged `NoExtension` and `Extension`, so `BP_ArenaExtension` shows the right one. Both overlap in the editor.
- **Beyond:** quilted walls, open lid, wallpaper, shelves and a window on the side the light comes from.
- **Light:** sun 3.2, fill 1.9 without shadows, sky 2.8. The sky light captures the room, so it needs more strength than in an open map.

**Rules for changing it**

- The rim must block the camera channel. The arm stops there, 298 long at 16 m out and 128 at 17.6 m. The other props have no collision.
- Keep props over 292 cm tall at least 240 cm beyond the rim's inner face: the camera can look over by 200.
- Nothing stands inside the rim, and props between 190 and 290 degrees stay low for the results camera.
- After moving a prop run `python Tools/button_it_layout.py`. It checks overlaps, both cameras, shadows and heights. Then run `build()` in the open map.

Meshes: `Tools/blender/assets/sewing_env.py` (`-- sewing_env`), 14 `SM_SewEnv_` pieces with 32 `MI_Kit_SewEnv` colours. Import with `import_env()` and refresh the gallery with `env_gallery()`, both in `Tools/button_it_import.py`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Sewing_Rumble` | New, about 2 s, loopable | On each yarn, 3D, volume and pitch from its speed. The warning that it's behind you; it must be heard |
| `S_Sewing_Thump` | New | A ram: a heavy woollen thud, lower for a harder push |
| `S_Sewing_Squash` | New | A flatten: a squeaky press and a button click |
| `S_Sewing_Pop` | New | Popping back up |
| `S_Sewing_Glow` | New | The glow changing hands: a short rising chime, louder when it becomes or stops being yours |
| `S_Sewing_Bell` | New | A shop bell at 53.5 s: the gold yarn's warning; it must be heard |
| `S_Music_Sewing`, `S_Music_SewingIntense` | New, 38 s loops | Music; intense from 55 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_sewing_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. The yarn feels heavy and steerable: players aim rams at rivals, not just hit it anywhere.
2. Stealing the glow happens and is readable.
3. Being flattened feels funny, not unfair: you saw it coming.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Buttons per minute per yarn | 8 to 15 | Under 5: the yarn is too slow, the court too big, or `RamMinSpeed` too high |
| Share of buttons that scored (yarn glowing) | Over 60% | Under 40%: glows drain too fast or rams are too rare |
| Glow steals per round | 3 or more | 0: `OwnMinPush` or the charge is too high |
| Share of time the yarn spends beyond radius 1200 | 20 to 40% | Over 60%: raise `CentrePull`. Under 10%: lower it |
| Top player's share of all points (4+ players) | Under 40% | Over 55%: one strong player decides it |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |
| Longest flattened chain (one ball flattened again within 5 s of popping up) | Never | Any: immunity too short |

**Lazy tests:**

- STAND STILL: flattened often, last on 0.
- WANDER: must score below the host playing on purpose.
- Holding boost (boosting every cooldown, wherever the ball rolls) mustn't win: random rams should rarely aim the yarn.
- Hiding at the rim mustn't win: it scores nothing, and the centre pull keeps the yarn away. Check it doesn't sit there unflattened while scoring by luck.

**Kill criteria:** after two rounds of tuning (`HitTransfer` 0.4 to 0.8, `CentrePull` 80 to 250, `Drag` 60 to 150), either Richard says the yarn still "feels like a script" (no weight), players stop ramming and only dodge (under 2 rams per player per minute), or one player takes over 55% of the points in most 4-player rounds. Then rework (a smaller court, one yarn per three, or a heavier yarn that only boosts can swerve) or drop the game.

**Script scenario:** `Tools/mp_test/buttonit_round.py`, with 3 windows.

1. Sample the yarn's displayed position on the host and both clients each 0.1 s for 10 s, against server time. Check the gap (under 60 on straight runs).
2. Steer a client ball to ram the yarn with a boost. Check on every machine: the yarn's `Owner` is that client, `Charge` is about the push, the yarn swerves the same way.
3. Put the host's ball in the yarn's path. Check: the host is flat on every machine, can't move (input sent, position unchanged), the client scored 2 on every machine, and the glow is neutral.
4. Pop-up and immunity: the yarn passes over the host for 1.5 s after it pops up.
5. Repeat 2 and 3 at 150 ms of lag and count `Server: Error for` lines during the ram knock-back and the flatten (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Button It to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Flatten your friends"). In its body link docs/minigames/button-it.md and say it builds the shared
puck (BP_Puck) and flattened state that Shunt! needs. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Button It grey-box from docs/minigames/button-it.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("ButtonIt", "BUTTON IT", modules ["Score", "Timer"]).
- Build the arena from engine cylinders and cubes and existing kit pieces at the sizes in the Arena section
  (a flat disc court, a ring of wall boxes for the rim, the large court behind BP_ArenaExtension), with
  invisible walls and 12 spawn markers per size, from a rerunnable Tools/button_it_build.py.
- Build the shared host-driven puck Minigames/Core/BP_Puck exactly as the spec's "Shared: host-driven puck"
  describes (Step function used by host and clients, hits by distance from pre-contact velocity, launches
  through LaunchCharacter, PuckState with client extrapolation and smoothing, one-axis mode for Shunt!), and
  the shared flattened state on BP_Character (Flatten, IsFlat, ApplyFrozen treating flat as frozen,
  TrustUntil). Use an engine sphere of radius 200 for the yarn.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_BI_GS,
  BP_BI_PC, BP_BI_Ball (a flat cylinder for the button) and BP_BI_Yarn.
- Use the shared fun log and per-player pop if they exist; if not, build them as the playbook describes.
  Use the shared head-count scaling (PlayersAtStart) for the yarn count; build it if it doesn't exist.
- Use only the shared HUD plus a plain text owner name over each yarn for now.
- Fill DA_MG_ButtonIt and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report
the fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting a
play test after editing graphs by script. Don't start art or custom UI. Document BP_Puck and Flatten in
docs/minigame-framework.md and mark both built in the playbook's shared pieces table.
```

**Stage 2: network**

```
Network-test Button It (docs/minigames/button-it.md, Networking and Fun test sections). Write
Tools/mp_test/buttonit_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Measure the yarn's position gap between host and clients against server time, check every ram, glow,
flatten and score from the client side as well as the host, and count movement corrections during rams and
flattens. Fix what fails, then record results and lessons in the spec, in the BP_Puck notes in
docs/minigame-framework.md, and in docs/unreal/networking.md if the puck taught anything general.
```

**Stage 3: UI**

```
Design the Button It HUD from the UI section of docs/minigames/button-it.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the glow chip,
the yarn's owner tag and the gold countdown, shown over a screenshot of the grey-box at 8 balls, and stop for
me to pick. After I pick: build WBP_BI_HUD and WBP_BI_YarnTag from WBP_Pill, WBP_Badge and WBP_PromptLine
(no new texture per colour), the pops and the numbers over balls. Check it by screenshot on host and client,
including a client who owns the yarn.
```

**Stage 4: art**

```
Make the Button It art from the Art section of docs/minigames/button-it.md, following docs/art-kit.md.
Write Tools/blender/assets/sewing.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/button_it_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Sewing group to KitGallery. Show me captures of each piece in the lit gallery, with the yarn in
neutral, owned and gold colours and the button in two players' colours, before placing them. After I approve,
switch Tools/button_it_build.py from grey-box to the real pieces, set the lighting, and check the intro sweep
has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Button It sounds from the Sound section of docs/minigames/button-it.md with a new
Tools/audio/make_sewing_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the yarn rumble in 3D from its speed, the thump on each ram, squash and pop on each flatten, the
glow chime, the bell at 53.5 s and the intense music from 55 s. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Button It has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md (especially about the puck's feel and the flattened state). Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [x] Created with `new_minigame` and registered. Enabled 24 December 2026.
- [x] Shared `BP_Puck` and `Flatten` built and documented in the framework
- [x] Playable with finished meshes
- [ ] Fun gate passed (numbers recorded below)
- [x] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from rams or flattens; yarn gap measured
- [x] HUD mock-up picked; HUD, yarn tag and pops built
- [x] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- Settled 23 December 2026: when the yarn hides your ball, the see-through window opens. Awaiting a hand play.
- Should a flattened player lose a point, or is 2 s of lost time enough? Start with no loss; revisit if players stop dodging.
- One yarn for every four players, or for every three? See the review's yarn trial. Richard's choice.
- The score module initially shares places on a tie. The shared roll-off then settles the order.

## Playtest notes

22 December 2026, tested by script only. The definition is disabled. Run `python Tools/mp_test/run.py Tools/mp_test/button_it.py` with ButtonIt open and PIE stopped. The script writes the input mode, host events, per-machine samples and results to `Saved/new_games/button-it/`. The production prompts above describe the initial plan.

### Points for having the yarn, 24 December 2026, quick check by script only, long tests pending

Richard's playtest: somebody gets ahead, then dodges, with no reason to claim the yarn again. The host now pays by the second (`PayHolders`, `PayYarn`, `BankHold` and `OpenBooks` on the game mode, `PaidTo` on the yarn, `HoldBank` on the controller). A glow that changes hands is settled at the moment of the hit, not when the host judged it. Model and rejected ideas: `Saved/playtest24/button-it/plan.md`.

Test: `python Tools/mp_test/button_it_hold.py dodge --players 4 --lag 150`. The last player, on a client, is put 6 points clear at 15 s and then only runs away.

| Round | Leader caught after | Leader finished | Steals |
|---|---|---|---|
| 2 players, no lag (twice) | 7.2 s, 8.3 s | last, 16 to 74 and 13 to 68 | 4, 5 |
| 4 players, no lag | 17.3 s | last | 45 |
| 4 players, 150 ms (twice) | 10.6 s, 12.1 s | last | 47, 38 |
| 3 players, 150 ms, leader keeps fighting | 26.1 s | last, 24 to 59 | 38 |

Points paid matched the seconds the yarn itself showed, and every machine had the same final scores. No Blueprint errors. Fixed on the way: the "HAS IT" pill kept the previous holder's colour after a steal.

- **A runaway is still possible, the other way round.** With two players, if one hides, the other takes nearly every second.
- In the model, keeping the yarn away from a rival who only attacks wins about 9 rounds in 10 with two players. Dearer buttons or a shorter glow don't change that.
- In all three 150 ms rounds the winner was on the host's machine. That is too few to tell whether lag is unfair to clients.
- Not run: the rest of `Saved/playtest24/button-it/pending-tests.md`, with showdown, board, joiners and leavers. Not seen: the pill with a 16-letter Steam name.

### First build, superseded by the second editor turn

- The first four-ball rounds had 48 and 35 rams but only five and three buttons. Moving the approach threshold from 300 to 475 cm/s, raising transfer to 0.72 and lowering drag to 70 still made only five buttons. The second pass raised the threshold to 610 cm/s. The centre pull is 250 with a small inward turn on a glancing bounce. A slow touch now risks a press. Tune no further until someone has played.
- The court follows the tin and sage felt in the written plan. The concept has a wooden rim. There are 17 larger spools and extra loose buttons outside the rim. The buttons have real holes and a coloured edge. The yarn tail is decorative. Yarn swells on a hit, buttons squash on landing and recovering balls stretch and flash. Sound and charge indicate ownership. The HUD shows the strongest of your glows. A local YOU marker appears when the yarn covers your ball. The yarn stayed opaque in this build.
- One yarn per four players, rounded up, plus gold at 55 s. A late join is set up to use a free start, zero points and brief immunity. Court size and yarn count are fixed until a rematch. The deadline closes contacts even if the timer callback is late. A departing owner loses the glow.
- The puck sends three sequence-tagged vectors and extrapolates on clients. The host samples the yarn path at the age of the remote ball and checks both possible paths briefly after an impulse. Clients can still see a snap. The generic one-axis mode has only offline coverage.

### Multiplayer

- At 150 ms each way, four active balls in three windows made 35 rams, 18 steals and 11 buttons, eight of which scored. All machines ended on 6, 6, 4, 0 with equal first places. The countdown differed by at most one second. On 630 samples compared with linearly interpolated host positions at the reported server time, the median yarn gap was 1.7 cm, the 95th percentile 39.2 cm and the peak 84.2 cm. This paired yarns by array order. Sampling every quarter second misses some turns and cannot certify a maximum error or recovery time.
- In that round the host logged 348 movement corrections. Matching the same ball within 600 ms gave zero after rams, 66 after presses and 47 after recovery. Four came near the start and 231 outside those windows. Those windows were based on log times and an assumed two-second release. The logs do not identify the causes of the other corrections. The largest press correction was 289 cm. No new trust window was added. **The zero-correction target failed.**
- Twelve balls in three windows with nine extra local controllers had distinct starts and three yarns. Taking four local players out across several machines removed just one on the host. A separate nine-player run with one local departure correctly rematched on the small court with eight balls and two yarns.
- High and Dry and Zombie Tag passed their scripts before and after the shared character edit. A forced press with speed scale 1.12 and replacement boost mode retained both settings after recovery.

- By calling the hit and overrun events directly in a separate two-player fixture, the client kept a stronger glow, resisted its own yarn, lost it to a harder hit and was pressed. Repeat contact during immunity did nothing. The remote player then scored four with gold. Both machines read 4-2. This fixture included a 210 push below the live threshold and called the gold rule after stopping the court. It checked the callbacks only. At 150 ms the isolated kick had one acknowledgement, no legacy launch, zero corrections and 28 log entries for ignored checks during the existing hand-off. The press and recovery each had 17 corrections and no ignored checks in 600 ms. The separate zero-lag capture run did not count corrections.
- Three-window showdown used forced map selection, release, scores and finish. Placements 1, 2 and 3 paid 10, 7 and 5 match points, then Hot Cookie loaded.
- Three-window board travel used a forced round end, map choice, release, scores and finish. The first return exposed a HUD tick reading the outgoing game state. After adding a validity check, all three machines returned to Magma Loop and the host resumed round two. The forced switch out of Zombie Tag logged a separate pending-kill error in `BP_ZT_PC`.
- A full two-window capture round finished 2-2 and showed the shared roll-off. The four-player tests used two or three windows and extra local controllers because four windows exhaust graphics memory. The test drivers were scripted. There was no human host.

### Original fun checks before review

| Driver | Points | Host points | Buttons in round | Steals | Top share |
|---|---|---|---|---|---|
| All aiming, 150 ms | 6 on one client | 4 | 11 | 18 | 38% |
| Stand still | 0 | 4 | 12 | 16 | 50% |
| Wander | 0 | 0 | 1 | 26 | 100% |
| Hold boost on cooldown | 0 | 2 | 5 | 24 | 75% |
| Hide at the rim | 0 | 2 | 2 | 28 | 50% |

**Fun gate failed.** The stationary player was pressed seven times and came last. The wanderer tied the host instead of losing. Holding boost and hiding did not win. The hider escaped every press. Across the five rounds there were 159 rams and 31 buttons, 23 of them scoring. Only two rounds had a player above 55% of all points. These were one active and four mixed rounds. They did not establish a competitive pass. No numerical kill criterion fired in that sample, but 67-82% of yarn samples were beyond radius 1200, there were at most two changes of leader, and two rounds had repeated presses within five seconds of recovery.

### Second editor turn, 22 December 2026

Tested by script only. The review found that the earlier 29.7% near the rim came from random impulses. The earlier pursuit model already gave 65%. With the real speed threshold and nearer rivals the offline pursuit reached 72.5%, close to the observed 72.4%. Damping the normal part of a glancing bounce left most of the sideways movement intact. Button It now keeps the speed after the bounce and turns glancing returns inwards. The minimum inward fraction is about 0.94, with three percentage points of variation. The comparison by area is 43.75% beyond 1200 on the small court and 70.25% on the large one.

The shared stop and speed change use the same owner acknowledgement. The host reserves the press, blocks new launches, then clears outstanding launches when the stop commits. Both sides change collision and movement together. The shared freeze remains independent. Button It resets the movement role on leaving the court. Immunity now lasts 5.02 seconds after the scheduled two-second press. An acknowledged release can arrive later than that schedule.

The host checks the gap between each ball and the historical yarn position at the ball's estimated time. A line segment between successive relative positions catches fast crossings. Every yarn offers entries to one queue. The host waited 290 ms (now adaptive, see the review), takes the earliest, breaks exact ties at random and measures the remaining glow at that entry time. A pressed player cannot be pressed again by another yarn at the same time. A new approach requires leaving contact. At 70 seconds the host rejects later entries and allows 340 ms to finish earlier ones. Each pair of yarns is checked once per pass in spawn order. This is an estimate. The host applied the resulting push on resolution (now at the touch). It does not rewind the entire court or reconstruct turns within a frame. A disconnect clears the owner's glow immediately.

High and Dry repeated four waves, four sweeps, the doubled post and tower and results on both machines. Zombie Tag repeated TEAL SURVIVES. On Red Rag Rodeo, rolling, speed changes, pressing, overlapping speed and press, launch then press and boost then press all logged zero corrections at 0, 50 and 150 ms. One zero-lag respawn correction measured 0.475 cm. The former isolated Button It fixture had 17 on entry and 17 on release at 150 ms. The new isolated test uses another map. Crowded play is reported separately.

A two-player test cut the clock with both scores on zero, sent the throw requests and waited for the settled order at 150 ms. Both machines showed dice 4 and 1, ranks 1 and 2, and payouts 10 and 7.

#### Contact and balance results

All six rounds below used four active balls in three windows. The fourth was a local controller. The scripts aimed at rivals and tried to reach the centre before gold. Each lag is one way. The first three rounds used a threshold of 655 cm/s, the last three 665. An earlier smoke round before swept entries made 14 buttons and is excluded. The original five-round rate of 4.38 included four lazy drivers, so it is a different mix.

| Threshold | Lag in ms | Buttons | Scoring | Steals | Beyond 1200 | Lead changes | Top share | Corrections |
|---|---|---|---|---|---|---|---|---|
| 655 | 0 | 9 | 7 | 48 | 45% | 1 | 43% | 21 |
| 655 | 50 | 11 | 9 | 49 | 40% | 1 | 64% | 191 |
| 655 | 150 | 11 | 7 | 34 | 44% | 0 | 43% | 91 |
| 665 | 0 | 15 | 14 | 42 | 41% | 2 | 41% | 23 |
| 665 | 50 | 12 | 11 | 41 | 36% | 1 | 50% | 136 |
| 665 | 150 | 10 | 8 | 33 | 37% | 0 | 75% | 161 |

Keep 665. The active rate rose from 7.29 to 8.71 buttons per yarn-minute, allowing for 15 seconds with a second yarn. At 665, 33 of 37 presses scored. The average top share was 55% and the sole leader at 52.5 seconds remained first in two of three rounds. The average was one change of leader. No repeat presses within seven seconds appeared. **The competition targets still fail.** Three rounds per setting do not establish how real players will fare.

All three machines agreed on results and the clock spread was at most one second. The 0 and 50 ms traces included 11 weaker hits that left the charge timestamp unchanged while the old glow was alive. No contact timestamps went backwards across those samples. The client reached within 26 cm of centre at gold in each final run. Natural gold scores included the client. These are sampled observations. Exact expiry and reversed arrival tests were offline only.

The 150 ms run had 161 corrections, including 17 around the end. Zero were in the same ball's 600 ms windows after a measured stop, release or ram. The 50 ms run still had 12 near a stop and 17 near a ram. The 196 cm burst at 50 ms followed two launch requests 160 ms apart. The traces recorded no launch timeouts. Correlation does not identify every cause. Existing launch hand-offs still have their normal ignored checks. The shared stop adds none. See `Saved/new_games/button-it/fixes/trace.py` and `stats.py`. The maximum-error and recovery requirements for the visible yarn remain unverified.

#### Other checks

With the same final settings, the wandering, stationary, hiding and boost-on-cooldown players all came last on zero. The host scored 2, 4, 4 and 2 respectively. The stationary player was pressed twice. The hider escaped every press. Those rounds made 9, 7, 10 and 6 buttons. Together with the three active rounds this gives 69 presses in 595 yarn-seconds, or 6.96 per minute. **The mixed sample still misses eight.**

A fifth player joined during play with zero points, claimed the yarn and left. The host returned to four players and a neutral yarn. Rematching after one local departure changed five to four with one yarn and nine to eight with two. Twelve players across three windows had twelve distinct starts and three yarns. These were short roster checks. Two complete rounds in a single session and every retained-pawn possession case remain unverified. At zero lag the timed tie fixture settled on 5 and 2 and both machines agreed on ranks and payouts.

The court now uses cream cloth, wooden rims, channelled lining and warmer fill. The yarn faded locally when it passed between the camera and a player (replaced by the see-through window on 23 December). A two-window capture shows the marked local ball through the yarn with a rival beside it. The effect has not been checked in every camera angle or a four-yarn crowd. The boost label hides during recovery. The gold announcement takes priority over simultaneous personal notices.

The travel retest forced selection and distinct scores. Showdown paid 10, 7 and 5 and continued to Cookie Crumble. Magma Loop resumed round two. The forced departure from Zombie Tag again logged an invalid outgoing game state in its controller. No Button It runtime error was logged in these rounds. New captures sit beside `MinigameConcepts/12-button-it.jpg`. The editor overview shows both alternative court sizes at once.

### Try by hand

Aim a boost across the yarn at another player, then try stealing a fading glow. Check whether the yarn feels heavy, whether the see-through window shows your ball in time, whether a slow touch feels fair, and whether a press at 150 ms feels late. Check whether a ram feels solid at the touch and whether the leader can be caught. Listen for the rumble behind you and the bell before gold. Check recovery in a crowd. Keep the definition off pending review.

### Review, 23 December 2026

Tested by script only. Nobody has played it by hand. The definition stays off.

**What changed**

- **Rams count at the touch.** The push, the kick back and the thump now happen as the ball reaches the yarn (`BP_Puck.TouchContact`). Glow and presses are still settled later in time order (`JudgeContact`). Before, everything waited about 310 ms, so host balls sank to 43 to 68 cm from the yarn's centre. They now stop at about 150 cm; touching is about 166.
- **The wait adapts.** `MeasureWait` uses the age of the oldest ball near a yarn (`LateReach` 700). The median is about 35 ms with no lag, instead of 310. In no round did the glow order go backwards.
- **Boosts are predicted** (`bConfirmBoost` off, `BoostCarry` still 1.1). A client's boost answers in about 0.04 s.
- **Camera** arm 600, was 400. **See-through window** over your own ball, replacing the fade. The boost ring hides while you are flattened.
- **Models:** the yarn has six clean strand groups and a curling tail, the thimble has flat dents, the pincushion a leaf cap and the box thicker piping.
- The three help lines say what a slow touch does.

**Four balls in three windows, two on the host and one on each client**

| Build | Lag in ms | Rounds | Host points | Client points | Buttons a round | Lead changes | Top share | Corrections |
|---|---|---|---|---|---|---|---|---|
| Before | 0 / 50 / 150 | 2 / 2 / 2 | 20 / 18 / 36 | 32 / 20 / 6 | 14 / 12.5 / 11.5 | 0.5 / 1.5 / 0.5 | 36 / 48 / 53% | 17 / 143 / 228 |
| New rams, boost waits for the host | 0 / 50 / 150 | 2 / 4 / 4 | 24 / 28 / 58 | 16 / 24 / 14 | 9.5 / 6.5 / 8.5 | 0.5 / 0.2 / 0.5 | 57 / 54 / 46% | 9 / 114 / 180 |
| **New rams, boost at once (kept)** | 0 / 50 / 150 | 4 / 5 / 5 | 34 / 26 / 58 | 16 / 48 / 34 | 6.2 / 7.2 / 9.4 | 0.8 / 0.8 / 1.4 | 54 / 54 / 45% | 7 / 121 / 261 |

- **Host against client:** 118 to 98 over 14 rounds, so clients take 45%. At 150 ms alone they take 37% (5 rounds). At 50 and 150 ms together it is 49%, against 31% while the boost waited (8 rounds). A shuffle test puts the chance of that gap by luck at about 4%, and frame rates differed between runs, so treat it as likely, not certain.
- **`BoostCarry` 0** halved the correction lines but clients scored worse (100 to 28 over six rounds with the boost waiting) and the boost lost about half its fast time. Not kept.
- **Corrections remain in crowds:** more at 150 ms than while the boost waited. In many of the longer runs a client's ball had stopped against a rival drawn where it was a moment ago, while on the host it rolled on. Likely cause, not proven. The fix would be in the shared ball.
- **Fewer presses than before**, about 7.7 a round instead of 12.7. Lead changes and top share still miss their targets.

**Yarn trial, not kept.** One yarn for every three players (so two yarns for four balls), set in memory only, two rounds each at 0, 50 and 150 ms:

| Yarn | Rounds | Buttons a round | Scoring | Lead changes | Top share | Host to client points |
|---|---|---|---|---|---|---|
| One per four (kept) | 14 | 7.7 | 6.6 | 1.0 | 51% | 118 to 98 |
| One per three | 6 | 12.7 | 9.5 | 0 | 46% | 80 to 38 |

More presses and scoring, but the lead never changed hands in those six rounds. The choice is Richard's (`PlayersPerYarn`).

**Other checks, all passed:** a full two-player round at 0 and 150 ms with agreed results; a 0-0 tie settled by dice at 150 ms; 12 balls with separate starts and three yarns; nine down to eight after one left; a late join and leave; a slow touch presses; the results title is blank only on the card's first frame. The window was checked on host and client in two screen shapes, with plain, owned, gold and overlapping yarns and a plain cube.

**Not run:** showdown and board travel, the lazy players and hand play, since these changes. Sounds are unheard.

### Leaving mid-round, 23 December 2026, tested by script only

Leaving a round with two or more yarns logged about 35 Blueprint errors, because `Drain` kept running after the yarns had gone. `CheckCourt` now stops `Drain` and `DropGolden` when no yarn is left. Host and one client, five ways of leaving: 0 errors after. Counts and scripts: `Saved/new_games/red-rag-rodeo/opus-review/leave-map-fix.md`.

### Scenery check, 23 December 2026

Tested by script only. See [the scenery](#the-scenery-23-december-2026).

- **Camera:** looking three ways from each spot, arm lengths match the old map at five spots, and only the rim ever stopped it at 18 spots on the small court and 12 on the large one.
- **Full round, host and one client, no lag:** results agreed, no Blueprint errors, no corrections.
- **Same scenery on both machines:** every placed mesh and light compared, with no difference on the small or the large court.
- **See-through window:** opens on both machines for plain, owned and gold yarn, and stays shut for an untagged cube.
- **Colours:** all 12 ball colours seen on the cloth and the hem.
- **Rebuild:** `build()` followed by a reload gives the same map.

**Not run:** nine or more real players (the large court was forced from the dev menu with two), lag, showdowns, the board and hand play. The editor showed its "video memory exhausted" message in some captures while a second editor was open on the same card.
