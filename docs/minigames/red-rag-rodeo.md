# Red Rag Rodeo

**Status** Built in Unreal 5.9 on 22 December 2026. Enabled 24 December 2026. Tested by script only. The original design follows. See [playtest notes](#playtest-notes) for the shipped differences and remaining tests.

## At a glance

| | |
|---|---|
| Pitch | Keep the rag to score, but the bull only ever charges whoever has it |
| Three words | Keep the rag |
| Format | Free-for-all keep-away, score on a timer, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. First user of the per-ball speed scale and boost mode, and of the steal helper; a rigid-parts bull moved from the server clock |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75), Steal (new, `BP_MGModule_Steal`) |
| Folder | `Content/BallMania/Minigames/RedRagRodeo` |
| Theme | Wild west rodeo ring at noon: dirt ring, timber rails, hay bales, a grandstand of cheering balls, cacti and red rock beyond |

## Rules

1. Balls start round the fence (12 `BP_MinigameSpawn` markers). The rag hangs on a post in the middle (two posts with two rags). The bulls wait in their pens on the rim.
2. **Taking a free rag:** the first ball whose centre comes within `PostReach` (100) of a post's axis, or of a rag lying on the ground, takes it. Taking a free rag pays nothing.
3. **Holding pays.** Every 1 s the host pays each holder `HoldPay` (1).
   - The holder's **WANTED** number starts at `WantedBase` (2) and rises by 1 each whole second held, up to `WantedMax` (10). It is shown on a poster over the holder.
   - The holder rolls at `HolderSpeedScale` (1.05) times normal speed, can jump, and **can't boost** (boost mode Refused).
4. **Stealing:** a ball that really touches a holder within `StealWindow` (0.8 s) of its boost launching takes the rag ([as built](#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only)). The steal helper decides between touches (see Blueprints).
   - The thief is paid the holder's WANTED number.
   - The thief is launched clear along its travel (`ClearOut` 700, `ClearUp` 350) and is immune to steals for `StealImmune` (2.5 s).
   - The robbed ball keeps every point it earned. Its WANTED number is gone.
5. **The bull cycle** (per bull, only while its rag has a holder):
   - Paw (`PawSeconds`, 1.6 s): the bull faces the holder and scrapes the ground. An orange lane with moving arrows shows the whole run and points where the holder is heading, not where it is. A new holder gets at least `FreshWarning` (1.2 s) of orange before red. The holder sees BULL!, with an arrow if the bull is off screen.
   - Lock (`LockSeconds`, 0.4 s, plus the holder's own lag up to `LagGrace`, 0.2 s): the lane stops following, turns solid red and flashes, and the bull lowers its head. The warning changes to DODGE! and stays until the charge ends.
   - Charge: the bull runs straight along the locked line at `BullSpeed` (1500), to `Overrun` (400) past the locked point. Its nose stops 20 short of the fence, so a ball on the fence is always in reach.
   - Recover (`RecoverSeconds`, 1.2 s): it skids, snorts and turns. Then it paws again.
   - The first paw waits until the rag has been held for `FirstPawDelay` (1.0 s).
6. **Bales stop the bull.** The host works out the run against the hay bales on every paw tick and again at the lock, so the lane always ends where the charge will. Bales count as 55 wider on every side, the bull's half width.
   - A charge that meets a bale stops with the nose at the hay. A ball behind it is safe. A ball standing on it is shaken off and counts as gored.
   - The bull is stunned for `CrashStun` (1.5 s) instead of recovering, then walks 260 sideways towards the holder, so circling one bale doesn't jam it.
7. **Gored:** any ball the charging bull passes within `BullHitRadius` (95) of its body line is tossed:
   - launched up `GoreUp` (900), off the bull's line sideways `GoreSide` (500) and along its travel `GoreAlong` (300);
   - no input and no boost for `GoreSeconds` (2.0 s), and it can't take, hold or steal the rag meanwhile.
   - If it is the holder, the rag drops where it was hit (pulled 300 inside the fence) and is free.
   - If it isn't the holder, the holder is paid `LurePay` (3) for leading the bull through the pack.
8. **Two rags** (7 or more players at the start): two posts, two rags, two bulls. Each bull charges only its own rag's holder. A ball can hold one rag at a time; a holder can't take or steal a second.
9. **The last 20 s** (from `MergeAtLeft`, 20 s left):
   - With two rags, the rag whose holder has the lower WANTED number (or a free one) vanishes in a puff; its holder keeps their points. Both bulls now charge the one remaining holder, their paws `SecondBullOffset` (1.0 s) apart.
   - With one rag, the second bull is let out of its pen and does the same.
   - The trigger reads the clock's time left, so the dev menu's CLOCK TO 10 SECONDS starts it at once.
10. **Nobody leaves the ring.** Invisible Pawn-only walls, 800 high, stand just inside the fence. There is no fall zone. As a safety net the host checks every 0.25 s (`KeepIn`), in play and in results: a ball more than 40 outside the ring or 150 below the floor respawns in the middle, and a rag it held drops just inside the fence.
11. **A holder who leaves** drops the rag where they were.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep passes the bulls snorting in their pens, then the rag on its post |
| 0 to 3 s | Everyone races to the post; first touch takes the rag. Bulls leave their pens at `BullRelease` (3 s) |
| 4 to 6 s | The first paw and charge. The red line teaches the rule |
| 6 to 55 s | About 10 bull cycles per bull. Steals, gores, leading the bull into the pack and round the bales |
| 55 s (20 s left) | Shout "LAST RAG!"; the music turns intense; two bulls on one holder |
| 75 s | Results by score |

## Tuning

All on `BP_MG_RedRagRodeo_GM`, category `Tune`. Change the defaults, not the graph. The steal numbers are on the Steal module's component in the game mode.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `HoldPay` | 1 | Make holding the main way to score | Push points toward steals |
| `WantedBase`, `WantedMax` | 2, 10 | Reward stealing a long hold more | Make holding safer to try |
| `HolderSpeedScale` | 1.05 | Make holds last longer (if under 2 s) | Shorten holds |
| `StealRange` (module) | 70 | No effect here since 24 December 2026: only a real touch steals | The same |
| `StealImmune` (module, set on the game mode's component) | 2.5 s | Lengthen holds | More steals |
| `StealWindow` | 0.8 s | Let slower, later boosts steal. Keep under `BoostCarry` (1.1) | Make only fresh boosts count |
| `AimLead` | 0.94 | Don't: 1 is exact | Let a holder who just keeps rolling get away |
| `FreshWarning` | 1.2 s | Give a new holder longer | Punish late steals |
| `LagGrace` | 0.2 s | Help laggy holders more | Treat everyone the same |
| `ClearOut`, `ClearUp` (module) | 700, 350 | Throw the thief further from the pack | Keep the thief close |
| `PawSeconds`, `LockSeconds` | 1.6, 0.4 s | Give the holder more time to read the line | Raise tension |
| `BullSpeed` | 1500 | Make the bull hard to sidestep late | Make it fair at short range |
| `Overrun` | 400 | Gore more of the pack behind the holder | Keep gores to the holder |
| `RecoverSeconds`, `CrashStun` | 1.2, 1.5 s | Longer breathing room | More charges |
| `BullHitRadius` | 95 | Wider bull | Narrower bull |
| `GoreUp`, `GoreSide`, `GoreAlong` | 900, 500, 300 | Bigger toss | Smaller toss |
| `GoreSeconds` | 2.0 s | Harsher penalty | Quicker return. Keep at or under 2.5 |
| `LurePay` | 3 | Make leading the bull a tactic | Stop farming the pack |
| `FirstPawDelay`, `BullRelease` | 1.0, 3 s | | |
| `MergeAtLeft`, `SecondBullOffset` | 20, 1.0 s | | |
| `MergeWarning` | 1.2 s | Longer to react to LAST RAG! or TWO BULLS! before the first paw | Shorter warning |
| `TwoRagsFrom` | 7 players | Keep one rag longer | Split the lobby sooner |

## Player counts

Read from `PlayersAtStart` (the head-count scaling piece).

| Players | Rags and bulls | Ring | Notes |
|---|---|---|---|
| 2 | 1 rag, 1 bull | Small (radius 1400) | A duel: one runs, one boosts. The bull is the second chaser. No AI |
| 3 to 4 | 1, 1 | Small | Two or three chasers on one holder |
| 5 to 8 | 1 rag to 6 players, 2 from 7 | Small to 6, large (radius 1800) from 7 | About three or four chasers per holder |
| 9 to 12 | 2, 2 | Large | Two chases at once; bulls cross through both |

In the last 20 s every game has one rag and two bulls. There are no AI balls.

## Finishing order

The Score module ranks by total. Ties share a place. `ResultText` is "`N` points". Check how the Score module breaks ties before building; if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_RRR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 600 | Holders at 1.05x (630) just outrun one chaser without a boost, but not a boost |
| `JumpZ` | 600 | A hop of about 180 to jump a lunging thief; the bull is too tall to jump |
| `bCanBoost` | on, "BOOST" | Steals need it |
| `BoostPower` | 3.0 | A lunge of about 1260 |
| `BoostCooldown` | 2.5 | Equal to `StealImmune` since 24 December 2026 |
| `bConfirmBoost` | off | A client's boost starts at the press ([why](#easier-steals-a-bull-you-must-dodge-24-december-2026-quick-check-by-script-only-long-tests-pending)) |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

**Every state against every button** (restrict by taking moves away, never by policing):

| State | Move | Jump | Boost | Can take or steal | Can be stolen from |
|---|---|---|---|---|---|
| Frozen (before the round) | No | No | No (shared rule) | No | No |
| Chaser | Yes, 600 | Yes | Yes: a steal inside the boost window | Yes | n/a |
| Holder | Yes, 630 (`SpeedScale` 1.05) | Yes | **Refused** (boost mode 1); meter shows locked | No (one rag each) | Yes, unless immune |
| Holder, immune after a steal | Yes, 630 | Yes | Refused | No | No, for 2.5 s |
| Gored | No input (owner ignores `IA_Move`) | No | Refused | No | n/a (the rag dropped) |

Check each row with a test player and from a client, while turning, reversing and with nothing held.

## Arena

Units are cm, relative to the ring floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the ring's centre at floor height. `ViewScale` 1.2 (1.4 with the large ring).

```
            top view (not to scale)
               pen (bull 2)
        .-----[gate]------.          large fence r 1800 (Extension)
     .-'  .--------------. '-.       small fence r 1400 (NoExtension)
    /   .'  bale    bale  '.  \
   |   |      [post]        |  |     posts: one at centre, or two at x +-400
   |   |  bale        bale  |  |     bales at r 800 (small) / r 1100 (large)
    \   '.               .'   /
     '-.  '-------------'  .-'
        '-----[gate]------'
               pen (bull 1)
   grandstand outside the large fence, cacti and red rock beyond
```

- **Ring floor:** a flat dirt disc to radius 2400, so the large ring and the pens sit on it.
- **Fences:** a small ring of timber rails at radius 1400 (tag `NoExtension`) and a large one at 1800 (tag `Extension`), each 130 high with no collision. Each has a ring of 24 invisible boxes, Pawn only, 800 high, just inside it (`NoExtensionWall` / `ExtensionWall`). `BP_ArenaExtension` with `MinPlayers` 7.
- **Pens:** two gates in the large fence at 90 and 270 degrees, with a small pen behind each. A bull walks from its pen to 200 inside whichever fence is closed or open; in the small ring the gate is drawn in the small fence too.
- **Posts:** `SM_Rodeo_Post`, 220 high, no collision. The rag hangs at 100. A post sinks out of view once its rag is taken, so it can't hide a charge, and is back up for the next countdown. One post at the centre, or two at x -400 and +400 (tagged so `ResetArena` shows the right ones).
- **Bales:** 160 x 100 x 100 (a jump clears them, the bull doesn't).
  - Small ring: 4 at radius 800, at 45, 135, 225 and 315 degrees.
  - Large ring: 6 at radius 1100, every 60 degrees from 30. The small ring's four are tagged `NoExtension` and the large ring's six `Extension`.
- **Spawn markers:** 12 on a circle of radius 1200 (fits inside the small ring), 92 above the floor, clear of bales and the bull's start spots.
- **Space check:** the small ring is 28 m across. The bull crosses it in about 1.9 s at 1500; a holder at 600 to 672 moves 1.1 m to 1.3 m sideways in the 0.4 s lock plus 1.4 m more during a 10 m charge, so a charge from 10 m is dodgeable and one from 3 m only just. That is the intended tension. Re-measure after tuning `BullSpeed`.
- **Grandstand:** outside the large fence from 120 to 240 degrees, filled with `BP_PvB_NPC` spectator balls set to `Kind` 1 (cheering). They are scenery with no collision or networking.
- **Colour language:** dirt is the pale safe floor; the bull's red line is the hazard (strong contrast, always seen before the charge); the rag is bright red and glows a little (the prize); bales are warm straw (they stop things).

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_RedRagRodeo_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer, plus a `BP_MGModule_Steal` component) | Tune variables; `FloorZ`, `RagCount`; `PayTick` (1 s), `GoreTick` (0.05 s), `TakeRag`, `DropRag(Location)`, `SetHolder(Rag, Pawn)`, `Gore(Ball, Bull)`, `MergeRags`, `ReleaseBull`, `ResetArena`. Implements `BPI_StealRules`. Game-state class `BP_RRR_GS`, controller `BP_RRR_PC`, pawn `BP_RRR_Ball` |
| `BP_RRR_GS` | `BP_Minigame_GS` | Replicated: `Rags` (array of `BP_RRR_Rag`), `Bulls` (array of `BP_RRR_Bull`), `bLastRag` |
| `BP_RRR_PC` | `BP_Minigame_PC` | Movement defaults; ignores `IA_Move` while its ball is gored; `bUseHudFrame` on, feeds the frame in `FeedHud`; creates `WBP_RRR_HUD` |
| `BP_RRR_Ball` | `BP_Character` | Replicated `RagIndex` (-1 none), `GoredUntil` (server time). `WantedPoster` world widget shown on every machine while `RagIndex` is set; rag mesh attached at the hat point (so it doesn't roll); immune shimmer from `StealImmuneUntil` |
| `BP_RRR_Rag` | Actor, replicated | `Index`, `Holder` (pawn), `bOnPost`, `GroundSpot`, `HeldSince`, `Wanted`. Shows itself on the post or the ground when free; hidden while held (the ball shows it) |
| `BP_RRR_Bull` | Actor, replicated, no collision | `Index`, `Phase` (0 penned, 1 walk, 2 paw, 3 lock, 4 charge, 5 recover, 6 crashed), `PhaseStart` (server time), `From`, `To`, `AimPoint` (updated by the host every 0.1 s during the paw). Every machine places it from these and the server clock. Rigid parts (body, head, four legs, tail) moved by timelines from `Phase`. The lane is the `Solid` plane with `M_RRR_Lane`; its length covers the last point the charge can hit |
| `WBP_RRR_HUD` | UserWidget | Only the rag posters since 23 December 2026 |
| `DA_MG_RedRagRodeo` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Bull motion.** The bull is not a character and has no collision, so nothing moves collision against predicted balls. Walking and charging are straight lines at a fixed speed from `From` at `PhaseStart`; every machine computes the position from `GetServerWorldTimeSeconds`, as Lightning Rod's sparks do. While it stands (paw, lock, recover, crashed), the host gives any ball inside its body a soft push out (launch 400 away, no lift) every 0.25 s, so balls don't sit inside it.

**Gore check** (`GoreTick`, host, 0.05 s): the bull's body line is the segment from its nose to 3/4 of its length back. Sweep it from last tick's position to this tick's (it moves 75 a tick at 1500), and gore every ball whose centre comes within `BullHitRadius` of the swept area. Skip balls already gored.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Fun log** (Lightning Rod). Events: `score`, `lead`, `take` (rag from post or ground), `steal` (value = WANTED paid), `hold` (at the end of each hold, value = seconds), `charge` (value = balls gored), `gore` (value = 1 if the holder), `lure`, `merge`.
- **Per-player pop** (Lightning Rod).
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets `RagCount` and the ring.
- **Per-ball speed scale and boost mode.** This game is its first user; specified below.
- **Steal helper**, `BP_MGModule_Steal`. This game is its first user; specified below.

### Shared piece: per-ball speed scale and boost mode

Lifted from Zombie Tag's per-ball `Speed` and made general. Put it in the shared character and the shared boost, not in this game.

**On `BP_Character`:**

| Variable | Type | Default | Use |
|---|---|---|---|
| `SpeedScale` | float, replicated | 1.0 | Multiplies the ball's top speed |
| `BotTopSpeed` | float, replicated | 0 | Top speed for a ball with no controller (AI); 0 keeps the movement component's own |
| `BoostMode` | byte, replicated | 0 | 0 normal, 1 refused, 2 replaced by a game action |
| `BoostLabel` | text, replicated | empty | The meter's label in mode 2 ("SLAM"); empty uses the controller's `AbilityName` |
| `StealImmuneUntil` | float, replicated | 0 | Server time until which steals against this ball are refused (written by the steal helper; drives a shimmer) |

- `SetSpeedScale(Scale)` and `SetBoostMode(Mode, Label)`: host only. Each sets the value, sets `TrustUntil` 0.7 s ahead (the owner learns the new value one trip later, so the host must accept its moves meanwhile), and calls `ForceNetUpdate`.
- **Applying the speed.** Top speed is already worked out in one place for players (`UpdateDraft` on `BP_PlayerController_Base`, from `maxRollSpeed`, slipstream and downhill momentum). Multiply that result by the pawn's `SpeedScale`. It runs on the host and the owning machine from replicated values, never from the current velocity, so the two agree (see [networking](../unreal/networking.md#movement-and-bouncing)). A ball with no controller applies `BotTopSpeed x SpeedScale` in its own tick on the host. Check where the top speed is written before building; if it is written in more than one place, multiply in each.
- **Applying the boost mode.** The check goes in the shared boost path on `BP_PlayerController_Base`, next to the existing `Frozen` check, on both machines:
  - Owner, in `DoBoost`: mode 1 does nothing (the meter isn't spent, no local launch, no sound). Mode 2 spends the meter but doesn't launch locally; it calls `Server_Boost` as usual.
  - Host, in `Server_Boost`: mode 1 refuses. Mode 2 checks the cooldown as usual, records `LastBoostTime`, doesn't launch and doesn't set `BoostHitUntil`, and calls `BoostAction(Controller)` on the game mode.
  - `BoostAction(Controller)` is a new event on `BP_Minigame_GM` that does nothing by default.
- **HUD.** The shared boost meter reads the pawn's `BoostMode`: in mode 1 the bar turns Slate with a lock badge (`WBP_Badge`, glyph `T_UI_LockGlyph`, drawn by `Tools/action_icons.py` like `T_UI_TickGlyph`); in mode 2 it shows `BoostLabel`. The how-to card is unchanged.
- **Not changed:** Zombie Tag keeps its own `Speed` on `BP_ZT_Ball`. Moving it onto `SpeedScale` is a later clean-up, not part of this game.
- **Tests for the piece** (on a client, at 0 and 150 ms): `SpeedScale` 0.5 then 1.5 mid-roll halves and raises top speed on both machines with 0 `Server: Error for` lines; mode 1 from the client leaves `LastBoostTime` on the host's copy of its controller unchanged and the meter full; mode 2 fires `BoostAction` once per press within the cooldown with no launch; mode 0 boosts as before in Sumo and Cookie Run.

### Shared piece: steal helper (`BP_MGModule_Steal`)

A module (child of `BP_MinigameModule`) for "bump the holder with a boost to take the prize". It judges by distance on the host, not by hit events.

**Settings** (on the component, so each game sets its own):

| Setting | Default | Use |
|---|---|---|
| `StealRange` | 70 | Centre-to-centre distance that counts as a hit (two balls touch at 50) |
| `bRequireBoost` | on | The thief must be inside its boost window (`BoostHitUntil`) |
| `MinClosingSpeed` | 0 | Optional floor on closing speed (from last tick's velocities); 0 is off |
| `StealImmune` | 3.0 s (Rodeo sets 2.5) | Steals against the new holder are refused for this long |
| `ClearOut`, `ClearUp` | 700, 350 | Launch for the thief, along its horizontal travel before the hit |
| `PairCooldown` | 1.0 s | The same two balls can't trigger twice in this time |
| `TickSeconds` | 0.05 | Check interval |

**Calls and events:**

- `SetTargets(Pawns)`: the game mode lists who can be stolen from (the holders) whenever that changes.
- Each tick, for each target and each other ball, the module sweeps both balls' paths over the tick (closest approach of the two segments from last tick's position to this one; a boost at 1260 crosses 63 cm a tick) and compares it with the range.
- Before stealing it asks the game mode through the interface `BPI_StealRules` (in `Minigames/Core`):
  - `CanSteal(Thief, Victim) -> bool`: game vetoes (gored, already holding, wrong side). Return true to allow.
  - `StealRange(Victim) -> float`: a per-victim range (a bigger ball); 0 or less uses the module's `StealRange`.
- On a steal it: sets the thief's `StealImmuneUntil`, launches the thief with `LaunchCharacter` (so `TrustUntil` covers the client), notes the pair time, writes `FunLog("steal", thief)` and calls `BPI_StealRules.OnSteal(Thief, Victim, ClosingSpeed)`. The game mode moves the prize, pays and sends the pops. The module sends no callout of its own, so each game words its pops.
- Immune targets are skipped. `ModuleEnded` stops the timer.

**Why not `OnBump`:** the playbook's shared-pieces table describes this helper as `OnBump` inside the boost window, but its networking rules say every catch and touch is judged by distance on a timer, never by hit events. A distance check works the same for both machines' views of the bump and for balls that never quite touch. The `OnBump` version is not used. See Open questions.

## Networking

- The host decides rag takes, steals, pay, the bull's phases, gores and the merge. Nothing is judged on a client.
- Steals are a swept distance check on the host, reading `BoostHitUntil` (set by the host when the boost arrives). A client's lunge is in its own position, which the host accepts during `TrustUntil`.
- The bull has no collision. Its position comes from replicated `From`, `To`, `PhaseStart` and the server clock on every machine; `AimPoint` replicates during the paw only. Call `ForceNetUpdate` on the bull at each phase change.
- Gores and the thief's launch use `LaunchCharacter` through the shared launch path, so `TrustUntil` covers them. Count corrections at 150 ms during a gore and a steal.
- The gored state (`GoredUntil`) is replicated on the ball; the owning controller ignores move input while it lasts, so the host and the owner both see no input.
- `RagIndex`, `SpeedScale` and `BoostMode` change together in `SetHolder`; call `ForceNetUpdate` on the ball afterwards.

## UI

**Definition:**

- `DisplayName` RED RAG RODEO.
- `Tagline` "Keep the rag".
- `HowToPlay` "Keep the rag, dodge the bull!" (29 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` rodeo red (0.85, 0.15, 0.1).
- `Icon`: a red rag on a post with a horned silhouette behind it.

**How-to card:** the shared card, with jump and boost rows. The roles change by play every few seconds, so there is no per-player card; the holder's banner and the pops carry it. `HowCardTitle` / `HowCardText` stay empty.

**HUD as built (23 December 2026):** on the shared [HUD frame](../minigame-framework.md#hud-frame). Tested by script only, also in a [showdown and on the board](#showdown-and-board-24-december-2026-tested-by-script-only). Captures in `Saved/HUD/games/RedRagRodeo/`, sheet `Saved/HUD/games/elimination/sheet_new_three.jpg`.

- Held, urgent alert BULL! or DODGE!, with an arrow for the side it comes from.
- Status, bottom right: SAFE, WANTED n or BACK IN n.n. The boost prompt reads NO BOOST with a locked ring while you hold a rag.
- Alerts, yours only: GOT THE RAG!, ROBBED!, STOLE IT!, GORED!, TOSSED!, BULL LURED!, RAG GONE!
- `WBP_RRR_HUD` keeps the rag posters, pinned to the screen edge when the rag is off screen and moved clear of your own ball.

**First HUD design (replaced by the above):**

- **Holder banner** (while you hold a rag), bottom centre: a red `WBP_Pill` "YOU'VE GOT THE RAG!" and under it a `WBP_PromptLine` "No {boost} while you hold it". Your WANTED number beside it in a `WBP_Badge`.
- **Bull warning** (while a bull's line is on you, paw or lock): a big pink headline "BULL!" with a white outline, pulsing with the snort, and a red edge arrow toward the bull if it is off screen. During the lock it turns solid and stops pulsing. **This is the most important element**: a charge must never surprise the holder.
- **Rag pointer** (chasers): an edge arrow toward each holder, with the rag's shape (square or star) and their WANTED number in a `WBP_Pill`.
- **Boost meter:** the shared meter, locked look while you hold (from the boost mode piece).
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **WANTED poster** over each holder (world widget, every machine): a parchment card, "WANTED" and the number, with the rag's shape in the corner.
- **Rags differ by shape as well as colour:** rag 1 is a plain red square; rag 2 is a red pennant (triangle) with a yellow star. Each bull carries the same shape on its flank.
- **The red line:** a dashed strip of arrow heads on the ground, red-orange and glowing, from the bull to `AimPoint`. Dashes crawl toward the holder during the paw and go solid at the lock.
- **Immune shimmer:** the ball's material flashes white at 6 Hz while `StealImmuneUntil` is ahead.
- **Numbers:** a white "+7" over a thief, "+1" over a holder each second (small), "+1 LURE" over the holder when the bull tosses someone.

**Per-player pops:**

- Thief: "STOLE IT! +7" (gold).
- Robbed: "ROBBED!" (red).
- Taking a free rag: "GOT THE RAG!" (red).
- Gored holder: "GORED!" (red); gored chaser: "TOSSED!" (red).
- Holder on a lure: "+1 LURE" (gold).
- Merged-away holder: "RAG GONE!" (Slate).

**Shouts** (global only): "LAST RAG!" at 20 s left.

**Camera:** the default follow camera. A gored ball's camera gets a short shake (`BP_BombShake` style, smaller).

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/rodeo.py`; import with `Tools/red_rag_rodeo_import.py`; map with `Tools/red_rag_rodeo_build.py`.

The map now uses `SM_RodeoEnv_` versions of the ground, bales and bull bodies, and no longer uses the mesas or the pennants on the rails: see [scenery](#scenery-23-december-2026-tested-by-script-only).

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Rodeo_Ground` | Dirt disc, radius 24 m, 1 m thick, low hoof-scuffed lumps at the edge only. Origin at the centre of the top | `Dirt` (`MI_Kit_RodeoDirt`), `DirtDark` (`MI_Kit_RodeoDirtDark`) for scuffs | One flat convex box |
| `SM_Rodeo_Fence` | 4 m of rail fence along Y: three rails, a post at one end, 1.3 m high. Origin at the foot of the post | `Wood` (`MI_Kit_DockWood`), `WoodDark` (`MI_Kit_DockWoodDark`) | None (the invisible walls block) |
| `SM_Rodeo_Gate` | 4 m swing gate with a cross brace, 1.5 m high. Origin at the hinge foot | `Wood`, `Iron` (`MI_Kit_Iron`) | None |
| `SM_Rodeo_Post` | 2.2 m timber post with a hook arm at 1.0 m and a little roof. Origin at the foot | `WoodDark`, `Iron` | Cylinder hull, radius 0.25 m |
| `SM_Rodeo_Bale` | 1.6 x 1.0 x 1.0 m hay bale, two twine bands. Origin at the foot centre | `Straw` (`MI_Kit_Straw`), `Twine` (`MI_Kit_Rope`) | Box |
| `SM_Rodeo_RagSquare` | 0.6 x 0.5 m cloth with two folds, on a 0.15 m loop. Origin at the loop (attach point) | `Rag` (`MI_Kit_RodeoRag`) | None |
| `SM_Rodeo_RagPennant` | 0.7 m long triangle pennant with a star on both faces. Origin at the loop | `Rag`, `Star` (`MI_Kit_Gold`) | None |
| `SM_Rodeo_BullBody` | Torso 2.6 m long, 1.3 m wide, 1.3 m deep, hump at the shoulders; back at 1.9 m. Origin at the body centre at hip height (0.75 m) | `Hide` (`MI_Kit_RodeoBull`), `Belly` (`MI_Kit_RodeoBullLight`), `Mark` (`MI_Kit_Gold`) for the flank shape (square on one copy, star on the other: two meshes, `SM_Rodeo_BullBody` and `SM_Rodeo_BullBodyStar`) | None |
| `SM_Rodeo_BullHead` | 1.0 m head with horns 1.4 m tip to tip, a brass nose ring, glowing eyes. Origin at the neck joint | `Hide`, `Horn` (`MI_Kit_Cream`), `Ring` (`MI_Kit_Brass`), `Eye` (`MI_Kit_RodeoEye`) | None |
| `SM_Rodeo_BullLeg` | 0.8 m leg with a dark hoof. Origin at the hip joint (one mesh, used four times) | `Hide`, `Hoof` (`MI_Kit_RodeoDirtDark`) | None |
| `SM_Rodeo_BullTail` | 0.7 m tail with a tuft. Origin at the root | `Hide` | None |
| `SM_Rodeo_ChargeLine` | 1 m long, 1.2 m wide strip of two arrow heads, flat, one-sided (`Mesh.one_sided`), 2 cm above the floor. Origin at the back centre; scale X to length | `Line` (`MI_Kit_RodeoLine`) | None |
| `SM_Rodeo_Poster` | 0.8 x 1.0 m parchment card, torn corners, nail holes. Origin at the centre (text comes from the world widget in front of it) | `Paper` (`MI_Kit_RodeoPaper`) | None |
| `SM_Rodeo_Stand` | Grandstand section 8 m wide, four benches rising 2.4 m, a plank roof. Origin at the front foot | `Wood`, `WoodDark`, `Roof` (`MI_Kit_RodeoRoof`) | None (outside the walls) |
| `SM_Rodeo_Cactus` | 3 m saguaro with two arms. Origin at the foot | `Cactus` (`MI_Kit_Hedge`) | None |
| `SM_Rodeo_Mesa` | Red rock butte, 30 m across, 18 m tall, for the horizon. Origin at the foot | `Rock` (`MI_Kit_RodeoRock`) | None |

**Animated bull:** one `BP_RRR_Bull` with the body, head, four legs and tail as components. Timelines, chosen by `Phase`:

- Paw: right fore leg scrapes back and forth twice a second; head lowers 15 degrees; dust puffs (`MI_Kit_Smoke` puffs from `bomb.py`'s `SM_Blast_Puff`, scaled 0.3).
- Lock: head down 30 degrees; tail up.
- Charge: legs swing in a gallop at 3 cycles a second (fore and hind pairs opposite, 35 degrees); body bobs 8 cm; tail streams back.
- Recover: skid lean 10 degrees, then turn to face the next aim at 180 degrees a second; a snort.
- Crashed: head shakes, three stars circle the head (reuse `SM_Storm_Spark` if Lightning Rod is built, or a small gold star from this script).

**New materials** (instances of `M_Kit_Master`; none of these names exists yet; check again before creating):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_RodeoDirt` | Pale tan (0.72, 0.55, 0.36) | `Variation` 0.18, `VariationScale` 400 |
| `MI_Kit_RodeoDirtDark` | Brown (0.38, 0.25, 0.15) | |
| `MI_Kit_RodeoRag` | Red (0.85, 0.06, 0.04) | Emissive strength 0.3 (the prize glows a little) |
| `MI_Kit_RodeoBull` | Near black brown (0.1, 0.06, 0.04) | Emissive 0.1 so it reads in shadow |
| `MI_Kit_RodeoBullLight` | Dusty brown (0.32, 0.2, 0.12) | |
| `MI_Kit_RodeoEye` | Hot orange (1.0, 0.35, 0.05) | Emissive strength 3 |
| `MI_Kit_RodeoLine` | Red-orange (1.0, 0.2, 0.05) | Emissive strength 2.5, green kept low so it doesn't wash to yellow |
| `MI_Kit_RodeoPaper` | Parchment (0.9, 0.8, 0.58) | |
| `MI_Kit_RodeoRoof` | Faded red (0.6, 0.2, 0.15) | |
| `MI_Kit_RodeoRock` | Red rock (0.7, 0.32, 0.18) | `Variation` 0.2, `VariationScale` 900 |

**Map** (`Tools/rodeo_build.py`, safe to rerun):

- ground, both fence rings and their invisible walls with the extension tags, a `BP_ArenaExtension` with `MinPlayers` 7;
- two gates and pens, posts (centre, and the pair, tagged), bales for both rings (tagged);
- 12 spawn markers, two bull start points (tag `BullStart`);
- grandstand with about 30 `BP_PvB_NPC` cheering balls, cacti, four mesas on the horizon;
- a hot noon sun from high and slightly behind the stand, pale blue sky, light dust haze.

Add a `Gallery/Rodeo` group to `KitGallery` further along X, with a folder and a label; show the bull assembled in its paw pose.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Rodeo_Snort` | New | Paw start: a deep snort from the bull. **A warning; it must be heard** |
| `S_Rodeo_Scrape` | New, about 0.5 s | Each hoof scrape during the paw, rising in pitch; a second warning layer |
| `S_Rodeo_Hooves` | New, 1 s loop | The charge: thundering hooves, loud near the bull |
| `S_Rodeo_Toss` | New | A gore: a dull thump and a rising whistle |
| `S_Rodeo_Crash` | New | The bull into a bale: a crunch of straw and a wood creak |
| `S_Rodeo_Whip` | New | A steal: a whip crack |
| `S_Rodeo_Crowd` | New, 20 s loop | Ambient crowd; swells for a second on each gore and steal |
| `S_Rodeo_Bell` | New | "LAST RAG!": a ranch bell rung three times |
| `S_Music_Rodeo`, `S_Music_RodeoIntense` | New, 38 s loops | Music; intense from 20 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_rodeo_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. A hold is a chase, not a blink: the holder has a few seconds of running and dodging.
2. The holder reads the bull's line and sidesteps it, and sometimes leads it through the chasers on purpose.
3. Stealing with a boost feels earned: a miss costs the chaser its boost, a hit is a big swing.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand; repeat one round at 8 with test players):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Median hold (4 players) | 3 to 8 s | Under 2 s: raise `HolderSpeedScale` or `StealImmune`. Over 12 s: lower them |
| Steals per minute (4 players) | 4 to 10 | Under 3: lower `StealImmune` a little. Over 15: the rag is a hot potato |
| Charges that gore the holder | 20 to 45% | Over 60%: longer `PawSeconds`. Under 10%: the bull is scenery; raise `BullSpeed` |
| Charges that toss a chaser | 30% or more | Under 15%: raise `Overrun` or `LurePay` |
| Points from holding / steals / lures | Each 15 to 60% | Holding over 70%: raise `WantedMax`. Steals over 70%: raise `HoldPay` |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |
| Leader changes per round | 3 or more | Under 2 |

**Lazy tests:**

- STAND STILL: last on 0.
- WANDER: may touch a free rag by chance, but must finish below anyone trying.
- A ball that only boosts every cooldown and never aims must not win.
- A holder that hugs the fence must be gored or robbed: the charge runs along the fence and stops 150 short of it.
- A holder that circles one bale forever: check the bull's crash rule doesn't make it untouchable; if it does, shorten `CrashStun` or move the bales out.

**Kill criteria:** after two rounds of tuning (`HolderSpeedScale` 1.0 to 1.3, `StealImmune` 2.6 to 4, `PawSeconds` 1.2 to 2.2), either the median hold at 6 or more players is still under 2 s, or players can't say in a screenshot taken during a paw who the bull is about to charge. Then rework (holder sprints in short bursts with a game action from boost mode 2, or a bigger ring) or drop the game.

**Script scenario:** `Tools/mp_test/rodeo_round.py`, with 3 windows.

1. Drive the host's ball to the post: it takes the rag on every machine (`RagIndex`, poster shown).
2. Press boost on the host: the meter stays full and `LastBoostTime` is unchanged (mode 1). Do the same as a client holder later.
3. Steer a client at the host and boost while turning toward it: the rag moves to the client on every machine, the client is paid the WANTED number, and is launched clear and immune.
4. Let the bull paw and charge: record the bull's position on all three machines at the same server time (within 30 cm), and the gore and dropped rag on all three.
5. Cut the clock to 10 s: with two players' worth of bulls, check the second bull is released and "LAST RAG!" is seen once.
6. Repeat 3 and 4 at 150 ms of lag and count `Server: Error for` lines during the steal launch and the gore (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Red Rag Rodeo to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Keep the rag"). In its body link docs/minigames/red-rag-rodeo.md and note that it builds two shared
pieces: the per-ball speed scale and boost mode, and the steal helper. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Red Rag Rodeo grey-box from docs/minigames/red-rag-rodeo.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- First build the two shared pieces exactly as the spec's Blueprints section describes: the per-ball speed
  scale and boost mode (BP_Character, the shared boost path in BP_PlayerController_Base, BoostAction on
  BP_Minigame_GM, the locked meter) and the steal helper module BP_MGModule_Steal with BPI_StealRules. Run the
  piece tests listed there from a client, and check Sumo and Cookie Run still boost as before.
- If the fun log, per-player pop or head-count scaling (PlayersAtStart) aren't built yet, build them as the
  playbook describes.
- Create the game with Tools/new_minigame.py ("RedRagRodeo", "RED RAG RODEO", modules ["Score", "Timer"]),
  add the Steal module component to the game mode, and set the Timer to 75.
- Build the ring from engine cubes and cylinders and existing kit pieces at the sizes in the Arena section
  (both rings, invisible walls with extension tags, posts, bales, spawn markers), from a rerunnable
  Tools/rodeo_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_RRR_GS,
  BP_RRR_PC, BP_RRR_Ball, BP_RRR_Rag and BP_RRR_Bull (a cube on four cube legs, moved from the server clock,
  with a flat red strip for the line).
- Use only the shared HUD plus a plain text "BULL!" and "YOU'VE GOT THE RAG!" for now.
- Fill DA_MG_RedRagRodeo and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, five rounds with 3 windows and one round with
8 test players, and report the fun_report numbers against the spec's Fun test table. Save as you go. Restart the
editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Red Rag Rodeo (docs/minigames/red-rag-rodeo.md, Networking and Fun test sections). Write
Tools/mp_test/rodeo_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag.
Check every take, steal, gore, refused boost and the bull's position from the client side as well as the host.
Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md, and mark the
speed scale, boost mode and steal helper as built in docs/minigames/README.md.
```

**Stage 3: UI**

```
Design the Red Rag Rodeo HUD from the UI section of docs/minigames/red-rag-rodeo.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the holder banner,
the bull warning, the rag pointer and the WANTED poster, shown over a screenshot of the grey-box at 8 balls,
and stop for me to pick.
After I pick: build WBP_RRR_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
T_UI_LockGlyph with Tools/action_icons.py for the locked boost meter, and build the WANTED poster, the red line
and the numbers over balls. Check it by screenshot on host and client.
```

**Stage 4: art**

```
Make the Red Rag Rodeo art from the Art section of docs/minigames/red-rag-rodeo.md, following docs/art-kit.md.
Write Tools/blender/assets/rodeo.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, collision
as listed; the bull as separate rigid parts with the origins given), build it with build_kit.py, import with a
new Tools/rodeo_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_ instances after
checking the names are free), and add a Gallery/Rodeo group to KitGallery with the bull assembled. Show me
captures of each piece in the lit gallery before placing them.
After I approve, switch Tools/rodeo_build.py from grey-box to the real pieces, wire the bull's timelines, set
the sky and lighting, and check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Red Rag Rodeo sounds from the Sound section of docs/minigames/red-rag-rodeo.md with a new
Tools/audio/make_rodeo_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: snort and scrapes on the paw, hooves during the charge, toss, crash, whip on a steal, the crowd
swelling, the bell and the intense music from 20 s left. Tell me which ones I need to listen to.
```

**Stage 6: playtest and docs**

```
Red Rag Rodeo has been played by hand; my notes are below. Turn each note into a tuning change or a rule
change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Per-ball speed scale and boost mode built and tested from a client in this game, Sumo and Cookie Run
- [x] Steal helper built
- [ ] Created with `new_minigame`; definition registered and enabled
- [x] Grey-box playable
- [ ] Fun gate passed (numbers recorded below)
- [x] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from steals or gores
- [ ] HUD mock-up picked; HUD, poster, red line and pops built
- [x] Art reviewed in the gallery; map rebuilt on real pieces; bull animated
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [x] Lessons added to the docs

## Open questions

- **Changed from the ideas doc:** a gored ball is tossed high inside the ring for 2 s, not flung over the fence. Over the fence and back in took about 3.5 s of flight and waiting, which breaks the playbook's 3 s limit on being out of control. Try the fence version only if tossing reads as too soft.
- **Added to the ideas doc:** bales that stop a charge, and `LurePay` for leading the bull through the pack. Both give the holder something to do besides run. Drop either if playtests show it unused or abused.
- **The steal helper judges by distance, not `OnBump`.** The playbook's shared-pieces table says `OnBump`; its networking rules say never hit events. This spec follows the networking rule. The table should be reworded once this is built.
- **Where the boost mode lives.** The playbook puts it in `BP_Minigame_PC`, but the boost code is in `BP_PlayerController_Base`, and the framework's lesson is not to give a game its own copy of a shared ability. This spec puts the check in the base boost path.
- With eleven chasers, can any hold last? If not, try `StealImmune` 4 and `HolderSpeedScale` 1.25 before reworking.
- The Score module shares places on a tie. Two players finished first on 69 in a lagged round.
- Keep it away from Hot Bomb in playlists (both keep-away; design rule 12).

## Playtest notes

### Easier steals, a bull you must dodge (24 December 2026, quick check by script only, long tests pending)

Richard's playtest with real players: dodging was a little too easy, and taking the rag with a boost too hard.

- **Steals.** A boosted touch counts for 0.8 s, not 0.45 s (the boost lasts 1.1 s). A thief is safe for 2.5 s, not 3. The holder rolls at 1.05, not 1.12. A client's boost starts at the press instead of waiting for the host.
- **Bull.** The lane aimed at where the holder was, so anyone who kept rolling was missed. Now it aims where the holder is heading. Turn when it goes red. Speed, paw and red time are unchanged.

`Tools/mp_test/red_rag_steal_bull.py`, final numbers, host at 0 ms and client at 0 and 150 ms one way:

| | Old rules | Now |
|---|---|---|
| Boosted touch 0.45 to 0.8 s after the boost starts | No steal | Steals: all 27 touches inside 0.8 s stole, none of the 3 later ones |
| Holder keeps rolling, bull at 5, 8 and 11 m | Never hit (0 of 6) | Always hit (9 of 9) |
| Holder turns 0.3 s after red | Never hit | Never hit (0 of 9) |
| Client's boost answers after, 150 ms | 0.39 s | 0.03 s |

Scripted rounds of four balls (one or two rounds a row, so a direction only; old rules four rounds a lag):

| Rounds | Steals a minute | Clients' boosts at a robbable holder that stole |
|---|---|---|
| Old rules, 12 rounds | 8.1 | 45 of 250 (18%) |
| Now, waiting for the host's approval, 3 rounds at 50 and 150 ms | 8.5 | 10 of 73 (14%) |
| Now, boost at the press, 3 rounds at 0, 50 and 150 ms | 13.1 | 26 of 64 (41%) |

- **Why the boost no longer waits.** With approval, clients stole no more often than before. The host refused at most one boost a round. The price is at 150 ms: one round had 22 steps of a metre or more on clients' own balls, against 4 and 5 with approval. At 50 ms both had 5. To go back, set `bConfirmBoost` on `BP_RRR_PC`.
- **The bull hits scripted holders less, not more:** 12 of 50 charges in those last three rounds, 70 of 192 before. Holds now change hands sooner. The bull is only shown to be harder in the table of single charges.
- One ball is lifted to the middle as the round ends, which logs one correction of 6 to 14 m. It did so before too.
- Median hold 3.1 to 3.3 s. The leader at 75% won 1 of the last 3 rounds, and 10 of 12 over all saved rounds with the new rules (slightly different builds), against 9 of 12 with the old rules. The lead problem is still open.
- **Not done:** hand play, repeated rounds, two rags, 12 balls, showdown and board since this change. Commands: `Saved/playtest24/red-rag-rodeo/pending-tests.md`. Reasons and model: `plan.md` there.

### Showdown and board, 24 December 2026, tested by script only

Host and one client, no added lag, with the boost-steal fix in. No Blueprint errors. The game was switched on in memory only.

| Check | Showdown | Cookie Grab trip |
|---|---|---|
| A held rag rolled over, or its holder touched without a boost | Not measured | Stays held |
| Boost steal, host and client as thief | Client: once, paid WANTED 8. Host: seen in a capture (+6) | Once each, paid WANTED 6 and 4 |
| Last 20 s | LAST RAG! on both, RAG GONE! first on the loser (second rag forced) | TWO BULLS! on both |
| Final scores, host and client | Same, 56 to 13 | Same, 12 to 9 |
| Pay | 10 and 7 | 7 and 1 crumbs |
| Afterwards | Next game, then the lobby | Back on the board, round 2 |

- STOLE IT!, ROBBED!, GOT THE RAG! and GORED! each showed on the right player's screen.
- The computer was busy with another editor. One run froze for about 35 s, so its first rag checks don't count, and scores were up to 0.9 s apart while it stuttered.
- **Not checked:** the host's HUD at 16:9 (its test view was taller than wide, so STOLE IT! touched the scores there), seven or more players with two real rags, and lag in a showdown or on the board.
- Repeat with `Tools/hud/games/new_three_checks.py showdown RedRagRodeo GateCrashers` and `board RedRagRodeo`.

### Rag hand-overs, 24 December 2026, tested by script only

- **Fault:** a ball rolling over a rag's old spot took it from its holder, and the vanished rag could be taken after the merge. A text edit to `Resolve` on 23 December had moved one step out of its branch ([why](../unreal/editor-scripting.md#blueprint-graph-dsl)).
- **Fixed:** `TryFree` only hands out a rag that is in play and unheld. The step is back in its branch, by moving links only. **Never write `Resolve` or the rag's Tick back from a printout.**
- **Also fixed:** a ball that stole just as its toss wore off no longer forgets it holds the rag. The first bull now paws 1.2 s after LAST RAG! or TWO BULLS! (it was 0.04 s), the second 1 s later.
- **Tested:** every way a rag changes hands, host and client each as holder and roller, 0 and 150 ms.
- **The host's boost steals often didn't count:** fixed the same day, next section.

### Boost steals count at the touch (24 December 2026, tested by script only)

**Cause.** Balls touch with their centres 51 apart and bounce off at once. The rule compared positions about 0.05 s apart, so it often never saw a gap under 70. Three more faults:

- **Two clocks.** With a client in the game the host's own ball was judged against where the client's ball was at another moment. A host that hit a fleeing holder got nothing, even at 0 ms.
- **A client's boost launched late.** Rodeo waited (until the section above) for the host's approval (`bConfirmBoost`), so at 150 ms one way the ball launched 0.35 to 0.5 s after the host started counting the 0.45 s window.
- **Steals without a touch.** Passing within 70 was enough.

**Now.**

- `BP_RRR_Ball.ReceiveHit` reports every real hit between two balls. The host notes its own copies' hits. A remote thief's machine also sends `Server_Touch`, and the host accepts it only if that ball is within `TouchProof` (130) of where the holder was in the last `TouchRewind` (0.5 s).
- The game mode's `NoteBoosted` keeps the touch if the thief's boost has launched within 0.45 s (`StealWindow`, now 0.8 s), read from its controller's `BoostEndTime - BoostCarry`.
- `OfferTouches` replaces the position sweep in `Resolve`. Time order with the bulls, 3 s of immunity, stuns and one steal per touch are as before. The old sweep's nodes are still in the graph, not connected.
- Only Rodeo's game mode and ball changed. The shared steal helper did not.

| Real boosted touches that stole | Before | After |
|---|---|---|
| Host thief, 0 ms | 6 of 14 | 12 of 12 |
| Host thief, 150 ms | 6 of 10 | 13 of 13 |
| Client thief, 0 ms | 8 of 8 | 10 of 10 |
| Client thief, 150 ms | 1 of 1; 4 of 4 fleeing holders it saw itself hit gave nothing | 16 of 16 |

Still, crossing and fleeing holders, seven directions or more in turn (`Saved/new_games/red-rag-rodeo/opus-review/t_touch.py`). No steal without a touch, without a boost, during immunity, or by a ball already holding a rag; one steal per touch (`t_neg.py`). A stunned ball's boost is refused, so a ball stunned in mid-boost was not tested.

- **What a holder may notice:** at 150 ms a client's steal can land while the thief still looks a little behind on the holder's screen, because the thief's own screen counts.
- **Not checked:** 50 ms after the fix, two rags, leaving the map, and the 18 balance rounds. **Steals now count more often for the host, so the old balance figures (14 of 18 for the leader at 75%, 8.9 steals a minute) no longer describe the game.**
- Ignore the 77 to 28 round from 23 December, 17:23: it had the fault. The balance figures are from before it.

Details and scripts: `Saved/new_games/red-rag-rodeo/opus-review/rag-fix.md`.

### Leaving mid-round, 23 December 2026, tested by script only

Leaving during a round logged about 866 Blueprint errors while the next map loaded, because `GoreTick` kept running after the bulls had gone. `CheckRing` now stops the game's timers when no bull is left, and `BP_RRR_GS` reads its own clock. Host and one client, five ways of leaving: 0 errors after. Counts and scripts: `Saved/new_games/red-rag-rodeo/opus-review/leave-map-fix.md`.

### Scenery, 23 December 2026, tested by script only

Rules, HUD and tuning are unchanged.

- **Look:** faceted orange sand with hoof prints and rake marks, straw bales tied with twine, a bull with brown hindquarters, dark timber, a seated crowd, ranch gateways behind the pens, wagon wheels, barrels, dry grass, a water tower and a red rock horizon.
- **No red in the scenery.** The bunting is cream, blue and gold, so the rag and the bull's lane are the only red things in the ring.
- **Pieces:** `Tools/blender/assets/rodeo_env.py`, 13 `SM_RodeoEnv_` meshes and 18 `RodeoEnv` colours. The floor and the bale have the same collision as the ones they replace. Nothing else added collides.
- **Rebuild:** `import_env()` in `Tools/red_rag_rodeo_import.py`, save the Rodeo map, then `build()` in `Tools/red_rag_rodeo_build.py`. Importing marks an open map as changed, and `build()` refuses a changed map. The build was checked against the hand-dressed map: 541 pieces, no differences.
- **Loose straw is in group `Straw`, not `Hay`.** The build tags each piece with its group, and the bull treats everything tagged `RRR_Hay` as a bale.
- **Judge colours in play.** An editor capture shows the sand more orange than the play window does.

| Check | Result |
|---|---|
| Camera at 14 places, three directions each | Never shortened: 441 to 450 cm |
| Balls rolling across the ring, host and client | Full speed |
| Lane, BULL!, DODGE!, SAFE, WANTED, rag and bales | Clear on host and client |
| Full round, host and one client, 0 ms | 76 to 40, same result on both, no new log errors |
| Forced rules and a rematch | Passed |
| Scenery on host against client, 2 and 8 balls | Same, apart from the hopping spectators, which each machine animates itself |

Not run: lag, showdowns, the board, hand play.

### Review pass, 23 December 2026, tested by script only

**Enabled 24 December 2026 by Richard, before the balance was re-measured.** Balance and hold figures in the older passes below no longer hold: client boosts then lasted about half as long as the host's.

**Changed.**

- Hay bales protect the ball behind them. Before, the bull's horns reached through the hay.
- The warning lane is drawn live (`M_RRR_Lane`) over exactly the ground the charge can hit.
- BULL! changes to DODGE! at the lock and stays up until the charge ends.
- The holder's card says SAFE while they can't be robbed.
- The post sinks once its rag is taken.
- The gates swing for the bull, its legs join its body and it turns instead of snapping round.
- The crowd has mixed colours and no longer hops in step.
- With one rag the last 20 s are announced as TWO BULLS!, with two rags as LAST RAG!
- The bulls stop when the round does. Before, hooves or scraping could carry on over the results.
- A rematch counts down with the post up and the bulls in their pens.
- A ball that ends up outside the ring comes back (`KeepIn`), and drops its rag.

**Getting out.** No way over the fence was found. Eight throws at 1,500 outwards and 900 up, and twelve jumping boosts at the fence, never got a ball past 1,364 of 1,400. Not tried under lag.

**Balance.** 18 full rounds, four balls, three windows, six rounds each at 0, 50 and 150 ms, about 30 frames a second.

| Measure | Result | Target |
|---|---|---|
| Steals a minute | 8.9 | 4 to 10 |
| Charges that hit the holder | 20% (64 of 319) | 20 to 45%, so only just |
| Charges that hit a chaser | 50% | 30% or more |
| Points from holding, steals, lures | 40%, 39%, 21% | each 15 to 60% |
| Leader at 75% still wins | 14 of 18 (78%) | under 60%, **fails** |

Host against client, from the 15 rounds that recorded seats: the host window won 5 of 15 and the two client windows won 10 of 30, the same rate. Average points were 44 for the host and 51 for clients. That rules out a large advantage, not a small one.

Doubling points in the last 20 s, worked out from the same 18 logs, would change 2 winners and leave the 75% leader winning 12. Not built: Richard's choice.

**Lag, during play only.** Average per round, six rounds each. An incident is one mistake; it logs a line on every move until it is fixed.

| Lag each way | Incidents | Log lines | Largest error |
|---|---|---|---|
| 0 ms | 2.8 | 3.3 | 31 cm |
| 50 ms | 7.5 | 29 | 173 cm |
| 150 ms | 9.2 | 51 | 284 cm |

Most follow a boost or an ordinary bump, both shared code.

**Not run.** Showdowns, the board and seven or more balls since these changes, and any hand play. Sounds are unheard.

**Try by hand.** Hide behind a bale, circle one, and see if the bull is still a threat to a good holder. If not, raise `BullSpeed` first. At 150 ms, check whether waiting for a boost to be approved feels late.

**Lessons.**

- Changing a component in a Blueprint doesn't reach copies already placed in a map when their values were saved there. Check the placed actor too.
- The Blueprint reader can show an `else` block as if it ran every time. Test the result in play before pasting that text back.
- If a stopping point is worked out from an object's centre, check how far its hit area reaches past it.

Captures and scripts: `Saved/new_games/red-rag-rodeo/opus-review/`.

### Second pass, 22 December 2026, tested by script only

**Keep disabled for review.** Earlier measurements below describe the first build. The current game uses a 3 point lure, a single payment clock, alternating paw starts after the merge, confirmed remote boosts and an acknowledged movement change.

**Buzzer rule.** Pay each played whole second once. A steal before the boundary transfers the payment to the thief. A gore that drops the rag before it leaves nobody to pay. On the exact boundary pay the previous holder first. At the final boundary exclude the contact. The host waits for the last movement samples before publishing results. A forced clock cut pays only elapsed play. The first timer arrangement missed payment 75 in two of three saved four-ball rounds.

**Contacts.** Each 50 ms scan reads the ball history used for bumps. The host uses the largest estimated move age, capped at 200 ms, for a common sample. A missing history sample falls back to the host position. The bull test sweeps relative movement against five points from the rear to the horns. This approximates the body. The host compares earliest hits and steals, snapshots lure recipients before a hit group and allows one hit per victim. A fresh drop waits for a new sweep. Pair cooldown clips the opening of the steal window. WANTED uses whole seconds since pickup at the estimated contact. The second bull waits for the first actual paw and the two take turns at least one second apart. These are estimates. The drawing test compares each machine with its own clock and does not establish identical views at the same instant.

**Controls and art.** The controller opts into confirmed boosts. Waiting for approval can make the button feel slower under lag. Speed and Flatten now use the shared movement mechanism. The opaque cream immunity sphere has become an orbiting star. The holder pill has more padding and the controller hides the complete boost meter while locked. The shared point popup remains. The floor uses ClayTop. Pennants reuse the rag mesh along both fences. The warning strip stays visible during the paw. Dust, crash stars, a merge puff and local shake on a toss use existing assets. The camera is lower than the concept and a post can still hide part of the lane.

**Try by hand.** Compare the timing of an approved boost with an ordinary game. Chase the same holder from opposite sides at 150 ms and try a steal just as the bull arrives. Check a late comeback, the second warning after an unclaimed merge and the line beside a post. Try leading the pack across the bull, then circling a bale. Check the popups, camera shake, snort and music change at twenty seconds. No human sign-off yet.

**Balance.** Five full rounds used three windows plus one extra local controller. The players now steer towards the pack during the paw. The first round used the previous boost time estimate. The next two used the corrected estimate and the last two capped horizontal bump impulses at 1,050 cm/s in the Rodeo ball. BumpScale stays at 1. Lures paid 210 of 822 points (25.5%, previously 11 of 452). The script and payout both changed. Steals fell from 10.67 to 8.16 per minute. Four of five leaders at 56.25 s won, previously three of three. One player came back from 22 against 60 to win 66 to 62. The under-60% target still fails. The fun gate stays open.

| Lag and run | Scores | Median hold | Steals | Charges | Gores | Lure points | Lead changes | Corrections between first and last event | Peak cm |
|---|---|---|---|---|---|---|---|---|---|
| 150 ms B | 66, 62, 35, 15 | 5.08 s | 9 | 20 | 24 | 57 | 8 | 35 | 245.5 |
| 0 ms C | 49, 48, 36, 26 | 3.26 s | 11 | 18 | 22 | 39 | 6 | 8 | 23.0 |
| 150 ms C | 63, 40, 28, 22 | 3.24 s | 11 | 16 | 24 | 36 | 3 | 45 | 404.9 |
| 0 ms D | 68, 48, 32, 26 | 3.41 s | 11 | 18 | 25 | 42 | 3 | 4 | 41.0 |
| 150 ms D | 61, 43, 33, 21 | 4.42 s | 9 | 17 | 18 | 36 | 7 | 67 | 207.6 |

**Lag evidence.** The original 330 cm error lacks impulse markers. In C a 405 cm error followed the same ball's bump, launch and acknowledgement. The initial horizontal impulse measured about 1,790 cm/s. The cap reduced the largest observed error during the next lagged round, while correction count rose. In D at 150 ms there were 14 earlier and 11 later corrections outside the table window, 92 overall. A 1,298 cm correction during results showed the server at Z 2,896 and the client at Z 2,027. The script keeps raw logs, samples changes per pawn and records client input requests. Overlapping events and the 150 ms polling interval limit attribution. The earlier whole-log comparison was 145 at 150 ms. Crowd play still needs human review.

**Targeted checks.** A remote steal followed by a gore passed at 150 ms with zero server corrections in both windows. The first attempt missed because it still used the old predicted boost start. The window now accounts for the outbound delay after acceptance. Forced rule and rematch scripts passed at 0 and 150 ms. The merge fixture now builds a real WANTED lead instead of relying on a cached value. A pickup at 74.92 s in round C at zero lag earned the final point. In lagged D two chasers hit alongside the holder paid two lures before the holder dropped the rag. Delayed free merge and every possible contact tie have not been established in PIE. The offline reference tests cover equal contact times and reversed roles.

**Final clock and lazy-player checks.** A forced client held the prize for a full uncut 75 seconds with the bulls held back. Both machines finished 75 to 0 at 150 ms. The bale circler had won 56 to 28 in the earlier build. With a pursuer cutting the orbit it lost 3 to 69, then 17 to 58 with seats reversed and 4 to 86 at 150 ms. This tests the counterplay available to a chaser. It does not show that a stationary pursuer could dislodge it. The other lazy scenarios below were not repeated after the movement changes.

**Regression runs.** High and Dry completed four waves and sweeps, doubled the post and tower and reached both results screens before and after. Zombie Tag reached 520 cm/s both times and ended on a bite after 17.25 and 17.09 seconds respectively. Button It finished 4 to 2 both times. Press and release each went from one correction to zero. The second script checks MotionFlat and requires Frozen to remain false. An intermediate failed cast on scenery caused runtime errors. The fixed graph guards the cast and the subsequent runs logged none. The default controller still predicts boosts. See the motion tests in docs/unreal/networking.md.

**Evidence.** See `Saved/new_games/red-rag-rodeo/fixes/comparison.html` for the concept and captures. The same directory contains `matrix3.txt`, the raw round logs, the per-pawn records and the offline reference model. The first set of active three- and eight-ball game summaries below has no archived raw stream. The first launch and speed tests cannot prove general movement agreement. The twelve-seat check covered distinct pawns, not twelve independent clients.

### First pass, 22 December 2026, historical measurements

**For Richard to try.** Chase with three or more people and try to steal just as another thief arrives. Draw the bull across a bale and check the line as it locks. Check the second bull at 20 seconds, the warning when a bull approaches from behind, the snort against the crowd and whether the WANTED reward dominates. Please compare the game camera with the concept. No human playtest or listening sign-off yet.

**What changed.** The mode uses two placed bulls and two rags. It retires the second rag below seven players and randomises exact ties at the merge. A new player joins as a chaser. The ring size is fixed during play. The same twelve markers suit both rings. The last one-second payment is scheduled before the timer ends the round. The host checks swept contacts every 50 ms. It clips both paths to the legal part of the boost and immunity window, orders candidates by first contact and randomly samples equal times. The module takes offers from the game mode, which handles eligibility and payouts, in place of a new Blueprint interface. At lock, the host clips the charge to the fence and active bale boxes. The head and legs are posed from the replicated clock. In the outer 225 cm the bull projects the current angular speed along the rim, with the projected aim shown throughout the paw. This is a deliberate change from aiming at the centre of the ball. The client can start the charge from the prior lock packet while the phase update travels.

**Shared movement.** The normal boost checks bCanBoost and CanUseBoost on both machines. Refusal leaves the cooldown alone. Replacement spends it and calls the controller's BoostAction without launching. A remote top-speed change uses the specified 0.7 s movement allowance only when the speed changes. This suppresses movement checks during that interval. The thief and gored player use the owner-first launch hand-off instead. The original 16-error comparison has no saved baseline. Zero errors under suppression did not establish agreement. The replacement test checked the cooldown and unchanged hit window. High and Dry passed four waves and Zombie Tag reached 520 cm/s and finished on a bite before and after the shared changes. Sumo and Cookie Run were not run.

**UI and art.** The score HUD remains shared. The local overlay hides its normal boost text and fill while showing a lock badge and key prompt. WANTED appears over the prize for chasers and below the local ball for its holder, keeping the warning clear. Score deltas are local. Two red rags have different outlines. The ring uses warmer sunlight, a saloon, notice boards, cacti, mesas and stands. The controller switches both music tracks from replicated state. The game uses clock-driven poses instead of timelines. The proposed dust, crash stars, camera shake and merge puff are still absent.

**First active full rounds.** Three windows chased, boosted and tried to lead bulls towards bales. At zero lag, scores were 66, 62 and 29, median hold 4.96 s, 15 steals, 23 charges, two gores and eight lead changes. At 150 ms one way, scores were 69, 69 and 9, median hold 3.40 s, 15 steals, 20 charges, ten gores and three lead changes. All machines agreed on results. Steals ran at 12 per minute and lures supplied only 2 of 157 and 6 of 147 points. The lure share was low. Three seats do not test the four-player steal target. The fun gate remains open.

**Four active balls.** Three windows and one extra local controller played three full rounds without captures. The leader at 56.25 s won all three. Across the rounds, 215 points came from holding, 226 from steals and only 11 from lures. The median holds and lead changes were healthy. Steals averaged 10.67 per minute, just above target. The lure share and late comebacks failed the targets. Gores count balls hit, so these totals cannot give the percentage of charges that hit a chaser.

| One-way delay | Scores in order of finish | Median hold | Steals | Charges | Gores | Lead changes | Corrections near steal / gore / other |
|---|---|---|---|---|---|---|---|
| 0 ms | 70, 36, 24, 21 | 3.79 s | 13 | 21 | 10 | 5 | 0 / 0 / 4 |
| 150 ms | 61, 50, 35, 0 | 4.55 s | 13 | 22 | 4 | 9 | 11 / 6 / 128 |
| 0 ms | 80, 47, 28, 0 | 4.68 s | 14 | 22 | 3 | 6 | 1 / 0 / 7 |

**Eight active balls.** Three windows and five extra local controllers played the wide ring. The top two finished 43 to 42. Median hold was 3.28 s, above the 2 s minimum. There were 14 steals, 34 charges, 24 gores and four lead changes. Holding, steals and lures paid 113, 83 and 16. Two corrections followed steals, three followed gores, one followed a take and 17 were outside those windows. Four simultaneous windows were skipped for GPU memory.

**Network.** Isolated, capture-free steal and gore windows each recorded zero server corrections at 0 and 150 ms. In the first active rounds three and five corrections respectively occurred within 600 ms of steals. That timing alone cannot separate the boost, bump and steal. A further 8 and 139 fell outside the measured take, steal and gore windows. One lagged correction was near a free take. Do not claim correction-free crowd play. Each machine sampled its drawn charging bull against the segment at its own server timestamp within the 30 cm limit.

**Forced cases.** Client pickup, refusal, held pay, simultaneous-candidate order, immunity, bale stop, lure, gore, clamped drop, retake, merge from a clock skip and second round passed at zero and 150 ms. A departing local holder now records a drop point even if removed immediately. Twelve distinct pawns were checked in three windows with nine extra local controllers. A separate seven-to-six rematch checked the ring change and six distinct start positions before release. Showdown paid 10 and 7 with a forced finish. The board travelled from Magma Foundry to Rodeo and back to board round two with the expected order after a forced opening and result. The definition is disabled.

**Lazy checks.** Against an active host the still, wandering and unaimed boost clients finished last on zero. The host scored 62, 60 and 70 respectively. A client circling one bale lost the rag but still won 56–28. The first fence run never lost the rag and won 76–0. The first-gore time was not retained. The fence client lost 6 to 63 on the repeat. Try changing direction as the line locks.

**Reproduction.** Run Tools/mp_test/red_rag_rodeo.py via Tools/mp_test/run.py. Set RRR_MODE, RRR_COUNT and RRR_LAG in the script namespace. Use Lobby for board and showdown, the Rodeo map for other scenarios. Captures and per-run logs are in Saved/new_games/red-rag-rodeo. The scripts use forced starts for specific rule checks and real movement inputs for active rounds.
