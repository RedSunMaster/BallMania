# Button It

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#12-button-it); build with the [playbook](README.md).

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
   - If the yarn was glowing, the owner scores `ButtonPoints` (2), and the glow goes out: the yarn is neutral.
   - A neutral yarn still flattens, for no points.
6. **Flattened balls** can't move, boost or be bumped (other balls roll over the button). They pop back up after 2 s and shimmer white while immune for 1.5 s more.
7. **Golden yarn.** At `GoldenAt` (55 s) a gold yarn ball drops onto the court centre. A shadow with a shrinking ring and a bell warn of it from 53.5 s; balls under it at the drop are pushed out to the side. It plays by the same rules, but each of its buttons is worth `ButtonPoints` x `GoldenMult` (2), so 4. It has `MinSpeed` 350.
8. **Several yarn balls** pass through each other with an even swap of the speed along the line between their centres (equal masses), worked out on the host.
9. **Nobody falls out.** The rim is a solid tin wall with invisible Pawn-only walls (800 high) above it.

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
| `ButtonPoints`, `GoldenMult` | 2, 2 | | |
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
| `BP_BI_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_BI_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_BI_Ball` | `BP_Character` | Shows `SM_Sewing_Button` in the player's colours while flat (`OnFlatChanged`) |
| `BP_BI_Yarn` | `BP_Puck` | Replicated `Owner` (player state), `Charge`, `bGolden`. Tints its dynamic material from the owner's main colour, glow strength from `Charge / HitMaxImpulse`; spins the mesh from its displayed velocity (spin rate = speed / 200 radians a second); `WBP_BI_YarnTag` widget component over it |
| `WBP_BI_HUD` | UserWidget | See UI |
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
- `HowToPlay` "Ram the yarn, squash a pal!" (27 characters).
- `ControlHints`: move, boost.
- `AccentColour` thread pink (0.95, 0.35, 0.6).
- `Icon`: a yarn ball rolling over a four-hole button.

**How-to card:** the shared card, with the boost row and no jump row.

**HUD (`WBP_BI_HUD`, over the shared HUD):**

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

**Camera:** the default follow camera. Check the 4 m yarn passing between the camera and your ball: it ignores the camera channel, so the boom won't snap in. If it hides your ball for long, add a dither fade on the yarn when it is between the camera and the local ball (open question).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/sewing.py` (`-- sewing`); import with `Tools/button_it_import.py`; map with `Tools/button_it_build.py`.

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
- 8 spools, the thimble, the pincushion with 5 pins, the scissors and the 12 box-wall panels;
- a warm lamp light from above one side, a soft fill, and a dim warm sky beyond the box.

Add a `Gallery/Sewing` group to `KitGallery`.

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
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Shared `BP_Puck` and `Flatten` built and documented in the framework
- [ ] Grey-box playable
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from rams or flattens; yarn gap measured
- [ ] HUD mock-up picked; HUD, yarn tag and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Does the yarn hide the player's ball from the follow camera too often? If so, a dither fade on the yarn between camera and local ball.
- Should a flattened player lose a point, or is 2 s of lost time enough? Start with no loss; revisit if players stop dodging.
- Is the contact range fair to clients at 150 ms, or does it need widening by ping?
- Does the Score module share places on a tie?

## Playtest notes

None yet.
