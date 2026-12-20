# Light Sleeper

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#16-light-sleeper); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Steal from a sleeping dragon, and make sure it wakes up on someone else |
| Three words | Don't wake it |
| Format | Free-for-all, score by banking loot, nobody goes out |
| Length | 80 s |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. New: a dragon of six rigid parts posed from one replicated stage number, and a host noise meter |
| Modules | Score (`Unit` "gold"), Timer (`Duration` 80) |
| Folder | `Content/BallMania/Minigames/LightSleeper` |
| Theme | A dragon's treasure cave: a sunken grotto open to a night sky, blue-violet rock, a gold hoard, a teal dragon curled at the back, torches by the tunnels |

## Rules

1. Balls start on an arc in the south half of the cave (12 `BP_MinigameSpawn` markers), facing the hoard. The dragon lies at the north end.
2. **Loot lies on the hoard.** The host keeps `HoardBase` (8) + `HoardPerPlayer` (2) x players pieces on the hoard, each respawning 2 to 4 s after it is taken, at a random free spot at least 150 from any ball:
   - coin, worth 1, anywhere on the hoard (60% of spawns);
   - goblet, worth 2, inside the inner hoard, radius 550 (25%);
   - gem, worth 3, only in the gem zone by the snout, radius 350 (15%, at most `GemMax` 3 at once).
3. **Carry.** A ball within 80 of a piece (host, 0.05 s tick) takes it, if it carries fewer than `CarryMax` (3). Carried pieces circle the ball. Each piece slows it: top speed x (1 - `CarrySlow` x pieces), with `CarrySlow` 0.07.
4. **Bank.** A ball entering a tunnel mouth's bank zone (radius 300) banks everything it carries: its score goes up by the total value. Only banked gold scores.
5. **Noise.** The host keeps one meter from 0 to 100:
   - each ball on the hoard (within 1000 of its centre) adds `HoardNoise` (2) a second, times 4 / max(4, players), so the fill rate from a crowd is about the same at any head count;
   - each boost adds `BoostNoise` (12), or x `BoostHoardMult` (1.5) if the ball is on the hoard;
   - a boosted bump that knocks loot loose adds `ClatterNoise` (15), and that noise belongs to the **victim**;
   - with nothing added for 1 s, the meter falls `NoiseDecay` (3) a second.

   Every noise event of `TargetMin` (6) or more is recorded with its ball and time.
6. **The dragon's stage** is set from the meter (see the pose table under Blueprints):
   - 0 Asleep, below `StirAt` (35);
   - 1 Stirring, from 35: smoke from the nostrils, tail tip flicks;
   - 2 Twitching, from `TwitchAt` (65): an ear flicks up, a low growl;
   - 3 Peeking, from `PeekAt` (85): one eye opens and glows, and the head turns to follow the current target;
   - 4 Awake, at 100.

   Stages 1 to 3 drop back once the meter falls `StageMargin` (10) below their threshold, so backing off works and is seen.
7. **The target** is the ball with the latest recorded noise event in the last `TargetMemory` (6) seconds. With none, it is the ball on the hoard carrying the most value; with nobody on the hoard, the ball nearest the snout.
8. **Waking:**
   - The head rears for `RearSeconds` (1.0) and roars, while a red marker ring follows the target on every machine.
   - At 1.0 s the spot locks where the target is, the dragon snorts a fireball from its mouth, and a telegraph (`BP_Telegraph`, a ring of `BlastRadius`, `Lead` = `FireballFlight`) appears on the locked spot.
   - The fireball lands `FireballFlight` (0.8) s later on the locked spot, as the telegraph's ring closes. So the target has 1.8 s from the roar, and 0.8 s from the lock, to get clear.
   - Fireballs per wake: ceil(players / `PlayersPerFireball`), with `PlayersPerFireball` 6: one for 2 to 6 players, two for 7 to 12. The second goes to the latest noise maker other than the first target.
9. **The blast** hits every ball within `BlastRadius` (400) of where a fireball lands:
   - it drops everything it carries: the pieces scatter 300 to 700 outward from the blast and lie for `LooseLife` (8 s), and anyone can take them;
   - it is launched outward (`BlastOut` 1100 horizontal, `BlastUp` 500 up);
   - banked gold is never lost.

   A piece that would land outside the cave floor lands at the wall instead.
10. **Settle:** for `SettleSeconds` (3) after a blast the head lowers, the eye closes and no noise counts. Then the meter is 0 and the dragon is Asleep.
11. **Knock loose:** a ball that bumps a laden ball while its boost is live (`BoostHitUntil`) knocks `KnockDrop` (1) piece loose, the most valuable first. It lands 150 to 300 behind the victim. The victim is safe from another knock for `KnockGrace` (1.5 s). The clatter adds `ClatterNoise` as the victim's, so a boosted ram on a laden rival near a full meter sets the dragon on them.
12. **Safe at the bank:** a ball inside a bank zone can't be knocked loose, so the tunnel mouths can't be camped.
13. **The last 20 s:**
    - From `LoudAt` (60 s) all noise is x `LoudMult` (1.5). Shout "IT'S STIRRING!"; the music switches to its intense version.
    - At `LastCallAt` (72 s) the dragon goes to Peeking and stays there, looking at the hoard, and no more fireballs are thrown. Shout "BANK IT!".
    - At `SweepAt` (77 s), the finale: balls freeze, the finale camera swoops to the dragon (`FinalePoint`), it rears and its tail sweeps the hoard. Every piece still carried is lost, with a "-N" over each ball. `bFinale` is cleared at 79.5 and the Timer ends the game at 80.
14. **Nobody falls out.** The cave wall is solid scenery with invisible Pawn-only walls inside it (800 high). There is no fall zone.

**Changed from the ideas doc:**

- The claw became a **fireball snorted from the head**. A rigid foreleg can't reach every corner of a 56 m cave without looking absurd, and a head that turns to look at its target before firing is a stronger tell than a claw.
- "Where the last boost happened" became **who made the last loud noise**. A spot goes stale as soon as the booster rolls on; a ball can be tracked and looked at. The clatter rule keeps the idea that a boosted ram on a laden rival sets the dragon on them.
- Added the hysteresis on stages, the safe bank zone, the head-count scaling of the hoard noise, and "carried loot is lost at the sweep" so the end pays the players who bank in time.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the cave from above; it ends on the sleeping dragon snoring, so the sound is learned before play |
| 0 to 10 s | Everyone rushes the hoard. A full hoard fills the meter in 12 to 15 s (8 a second at 4 players, about 7 at 12), plus boosts: the first wake comes around 10 to 15 s and teaches the rule |
| 10 to 60 s | About four wake cycles of 10 to 14 s: grab, back off as the eye opens, bank, ram laden rivals when the meter is high |
| 60 s | "IT'S STIRRING!" Noise x1.5; the music switches to its intense version |
| 60 to 72 s | One or two fast wakes |
| 72 s | "BANK IT!" The eye stays open; no more fireballs. A race to the tunnels |
| 77 s | Finale: the tail sweeps the hoard; carried loot is lost |
| 80 s | Results by gold banked |

## Tuning

All on `BP_MG_LightSleeper_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `HoardBase`, `HoardPerPlayer` | 8, 2 | Less fighting over pieces | More fighting over pieces |
| `CarryMax` | 3 | Make greed pay more | Force more bank runs |
| `CarrySlow` | 0.07 | Make laden balls easier to catch | Let greed escape |
| `GemMax` | 3 | More reason to go near the snout | Fewer |
| `HoardNoise` | 2 | Wake it sooner, more wakes | Fewer wakes |
| `BoostNoise`, `BoostHoardMult` | 12, 1.5 | Make boosting a real risk | Let boosts be used freely |
| `ClatterNoise` | 15 | Make framing a rival stronger | Weaker |
| `NoiseDecay` | 3 | Reward backing off | Make the meter only go up |
| `StirAt`, `TwitchAt`, `PeekAt` | 35, 65, 85 | Later tells | Earlier tells |
| `StageMargin` | 10 | Steadier tells | Tells that drop back quickly |
| `TargetMin`, `TargetMemory` | 6, 6 s | Target only loud recent noise | Keep old noise as the target longer |
| `RearSeconds`, `FireballFlight` | 1.0, 0.8 s | Easier to dodge | Harder |
| `BlastRadius` | 400 | Hit bystanders too | Hit the target only |
| `BlastOut`, `BlastUp` | 1100, 500 | A longer way back | Quicker return |
| `LooseLife` | 8 s | More scrambling for dropped loot | Less |
| `KnockDrop`, `KnockGrace` | 1, 1.5 s | More theft | Less theft |
| `PlayersPerFireball` | 6 | Fewer fireballs | More |
| `SettleSeconds` | 3 | Longer safe grab after a wake | More wakes |
| `LoudAt`, `LoudMult`, `LastCallAt`, `SweepAt` | 60, 1.5, 72, 77 | | |

## Player counts

| Players | Hoard pieces | Tunnels | Fireballs | Notes |
|---|---|---|---|---|
| 2 | 12 | 3 | 1 | A duel of nerves: one ball grabs, the other rams it at the right moment. Noise per ball is x1 (4 / max(4, 2)), so a lone grabber fills the meter in about 50 s: boosts and clatter decide the wakes. No AI |
| 3 to 4 | 14 to 16 | 3 | 1 | One target at a time; the whole table watches the eye |
| 5 to 8 | 18 to 24 | 3 | 1 up to 6, 2 from 7 | The hoard is busy; framing a rival is the main play |
| 9 to 12 | 26 to 32 | 5 (two more by `BP_ArenaExtension`, `MinPlayers` 9) | 2 | Two fireballs every wake, so the hoard never feels safe |

## Finishing order

The Score module ranks by gold banked. Ties share a place. `ResultText` is "`N` gold". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_LS_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | A tunnel run of about 2700 takes 4 to 5 s laden |
| `JumpZ` | 0 (keep 700) | Hops over stalagmites and the hoard's lip; jumping makes no noise |
| `bCanBoost` | on, "BOOST" | The boost is the loud, risky tool: rams and escapes |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

The carry slow-down uses the shared per-ball speed scale (see Blueprints), not `maxRollSpeed`. `BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the cave floor (`FloorZ`; put the floor at z 2000 like the template). `ArenaCentre` is the hoard centre at floor height. North is +Y. `ViewScale` 1.3.

```
                         north (+Y)
              ________________________________
            /     tail~~   DRAGON BODY coil     \      body centre (0, 1900)
           /           \___ head ___ snout       \     snout at (0, 1050)
          |                 [gem zone r 350]       |    gem zone centre (0, 750)
  W bank  |              (      HOARD        )     |  E bank
 (-2600,  |             (  r 1000, 150 high   )    |  (2600, -300)
   -300)  |              (___________________)     |
           \     spawn arc, r 2000, south half    /
   SW bank  \____________________________________/  SE bank (9 to 12 only)
 (-1850,-1850)            S bank (0, -2600)           (1850, -1850)
```

- **Cave floor:** a flat disc of radius 2800, pale sandy stone. Invisible Pawn-only walls at 2800 (a ring of 24 boxes, 800 high) inside a rock wall 20 m tall.
- **Open roof:** the grotto is open to the sky (the roof fell in long ago), with an overhang only beyond radius 3200, so the intro sweep has open sky out to about 2900. Check with captures along the intro path.
- **Hoard:** a low mound centred on `ArenaCentre`, radius 1000, 150 high at the middle (slopes under 17 degrees, so balls roll over it freely). Coins anywhere on it, goblets within 550, gems in the gem zone (centre (0, 750), radius 350) right under the snout.
- **Dragon:** body coiled at (0, 1900), about 9 x 7 m and 3.6 m high, solid. The head lies on the floor pointing -Y with the snout at (0, 1050). The tail curls round the west side of the hoard and sweeps across it in the finale (it has no collision).
- **Tunnels:** three arched mouths in the wall at west (-2600, -300), south (0, -2600) and east (2600, -300), each with a glowing gold bank mat (radius 300) just inside. Two more at south-west and south-east open for 9 to 12 (tagged `Extension`; their wall plugs tagged `NoExtension`).
- **Cover:** eight stalagmites (radius 60 to 120, 2 to 4 m tall, solid) between the hoard and the tunnels, at least 400 from any bank mat and 300 from each other. They break up straight runs and give somewhere to wait out a fireball.
- **Spawn markers:** on an arc of radius 2000 from 200 to 340 degrees (the south half), 250 apart, 92 above the floor.
- **Torches** on the wall beside each tunnel, so the exits are the brightest things in the cave.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LightSleeper_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `Noise`, `NoiseEvents` (array: ball, time, amount), `Target`, `LastBoostSeen` (map ball to `BoostHitUntil`); `HoardTick` (0.05 s: pickups, banking, hoard noise), `NoiseTick` (0.1 s: boosts seen, decay, stage), `OnBump` override (knock loose), `AddNoise(Ball, Amount)`, `SetStage(N)`, `Wake`, `ThrowFireball(Target)`, `Blast(Location)`, `DropLoot(Ball, Count, From)`, `SpawnPiece`, `Bank(Ball)`, `StartFinale`, `FinaleSweep`, `FinaleEnd`, `ResetArena`; game-state class `BP_LS_GS`, controller `BP_LS_PC`, pawn `BP_LS_Ball` |
| `BP_LS_GS` | `BP_Minigame_GS` | Replicated: `DragonStage` (byte 0 to 5), `StageStart` (server time), `LookTarget` (player state, or none to look at the hoard) |
| `BP_LS_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_LS_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_LS_Ball` | `BP_Character` | Replicated `Carried` (array of piece values, up to 3) with three orbiting mesh components; sets the per-ball speed scale from the count |
| `BP_LS_Dragon` | Actor, placed, not replicated | Six part components (below) on pivot scene components; two static Pawn-only blockers (body, resting head). Each machine reads `DragonStage`, `StageStart` and `LookTarget` from the game state and plays the stage's timeline from `StageStart`; spawns local smoke puffs; plays the stage sounds |
| `BP_LS_Piece` | Actor, replicated | `Value`, `StartPos`, `EndPos`, `StartTime` (expose on spawn). Lies still, or flies its arc from the server clock when knocked loose; mesh by value; the host collects |
| `BP_LS_Fireball` | Actor, replicated, life 2 s | `StartPos`, `EndPos`, `StartTime`, `Flight` (expose on spawn). Every machine moves it on the arc from the server clock and plays the blast (`SM_Blast_Puff` layers in the `BP_BombBlast` style) on landing; visual only. The host runs `Blast` on its own timer |
| `WBP_LS_HUD` | UserWidget | See UI |
| `DA_MG_LightSleeper` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**The dragon's parts and poses.** Each part is one mesh on its own pivot. A stage change starts that stage's timeline from the current pose, so a stage dropping back blends back. All angles are relative to the rest pose.

| Part | Pivot | 0 Asleep | 1 Stirring | 2 Twitching | 3 Peeking | 4 Awake | 5 Settle |
|---|---|---|---|---|---|---|---|
| `Head` | Neck base, where it meets the body | Pitch bobs 1 degree on a 4 s breath | Same; a snort lifts it 3 degrees every 1.5 s | Same | Lifts 8 degrees; yaw turns toward `LookTarget` at up to 45 degrees a second, limit 60 degrees each way | Rears to pitch 35 degrees over 0.6 s, faces the target, snaps down 10 degrees at the snort (1.0 s) | Back to rest over 2 s |
| `Jaw` | Hinge under the head | Closed | Closed | Chatters 2 degrees at 8 Hz for 0.3 s every 2 s | Opens 5 degrees | Opens 30 degrees at the roar, shuts at the snort | Closes |
| `Lid` | Top of the eye | Shut | Shut | Shut | Opens 70 degrees over 0.4 s; the eye's glow comes up | Open | Closes over 1 s |
| `Ear` | Base, behind the eye | Flat back | Flat back | Flicks up 40 degrees and back every 1.2 s | Up 40 degrees, held | Up 50 degrees | Flat back over 1 s |
| `Tail` | Joint at the body | Still | Tip flicks 10 degrees every 2 s | Sways 8 degrees on a 1.5 s cycle | Held raised 15 degrees | Raised 25 degrees | Back to rest |
| `Body` | Fixed (it has collision) | Smoke ring from the nostrils every 4 s | Puffs every 1.5 s, darker | Puffs every 1 s | Thin steady smoke | A burst of smoke at the snort | One last puff |

In the finale the tail sweeps 120 degrees across the hoard over 1.2 s (no collision; balls are frozen) while the head rears as in stage 4.

**Tells at each stage, by sight and sound:**

| Stage | Sight | Sound |
|---|---|---|
| 0 Asleep | Slow breathing bob, smoke rings, eye shut | `S_Cave_Snore` loop, slow and even |
| 1 Stirring | Snort puffs, tail tip flicks | The snore breaks into `S_Cave_Snort` every 1.5 s |
| 2 Twitching | Ear flicking, jaw chatter, tail sway | `S_Cave_Growl` low loop under the snorts |
| 3 Peeking | The eye opens and glows gold, the head turns to the target | `S_Cave_EyeOpen` (a bright "shing") once, then `S_Cave_Heartbeat` loop, faster as the meter nears 100 |
| 4 Awake | Rears, jaw opens, ring under the target, fireball | `S_Cave_Roar`, `S_Cave_Fireball` (whoosh), `S_Bomb_Boom` on landing |
| 5 Settle | Head lowers, eye closes | The snore returns |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `noise` (value = amount, player = who made it), `stage` (value = new stage), `wake` (player = target), `blast` (value = pieces dropped), `knock` (value = piece value, player = thief), `bank` (value = gold banked).
- **Per-player pop**, for "+7 BANKED", "SCORCHED! -5", "KNOCKED! -3".
- **Telegraph kit** (`BP_Telegraph`, specified in [High and Dry](high-and-dry.md)), for the fireball's landing spot. First built by High and Dry; build it here if this game comes first.
- **Per-ball speed scale** (`BP_Character`), for the carry slow-down. First built by Red Rag Rodeo; build it here if this game comes first.
- **Head-count scaling** (`PlayersAtStart`), for the hoard size, the hoard noise and the fireball count.

## Networking

- The host decides pickups, banking, noise, stage, target, fireballs, blasts and knocks. Nothing is judged on a client.
- Pickups and banks are host distance checks on the 0.05 s `HoardTick`, never overlap events.
- A boost is noticed on the host by watching each ball's `BoostHitUntil` change in `NoiseTick`. The shared boost is unchanged.
- Knock loose is decided in `OnBump` on the host, with the boost read from `BoostHitUntil` at contact.
- The blast launch uses `LaunchCharacter` through the shared launch path, so `TrustUntil` covers it. Count corrections at 150 ms.
- The dragon isn't replicated: each machine poses it from `DragonStage`, `StageStart` and `LookTarget` on the game state. Call `ForceNetUpdate` on the game state at every stage change. The poses can be up to one trip late on a client; the tells are seconds long, so that doesn't matter.
- Its collision never moves: the body and the resting head are static blockers. The tail and the lifted head have no collision.
- Knocked-loose pieces and fireballs don't replicate movement: every machine computes the arc from `StartPos`, `EndPos` and `StartTime` against `GetServerWorldTimeSeconds`.
- `Carried` replicates on the ball; call `ForceNetUpdate` after changing it. Every machine shows the orbiting pieces and applies the speed scale from it in the ball's tick.
- **Corrections test at 150 ms:** a client carrying three pieces (speed scale applied) rolls a loop round the cave, then is blasted. Count `Server: Error for` lines during both; the pass mark is 0. A speed scale applied on the host but not the owner would show up here.

## UI

**Definition:**

- `DisplayName` LIGHT SLEEPER.
- `Tagline` "Don't wake it".
- `HowToPlay` "Bank loot, don't wake it!" (25 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` dragon teal (0.1, 0.6, 0.55).
- `Icon`: a closed dragon eye over a gold coin.

**How-to card:** the shared card, with jump and boost rows. `HowCardText` stays the definition's line.

**HUD (`WBP_LS_HUD`, over the shared HUD):**

- **Carry chip,** beside your score: three `WBP_Badge` slots, filled with the piece glyph (coin, goblet or gem) in its colour, empty Slate otherwise. A "+N" `WBP_Pill` beside them shows what you would bank. It pulses gently while you are full.
- **Dragon eye,** top centre under the clock: a `WBP_Badge` with an eye glyph in three states (shut, half, open) mirroring the stage, so a player looking away from the dragon still knows. It is small: the dragon is the main tell, and the HUD only backs it up. The glyphs are `T_UI_EyeShut`, `T_UI_EyeHalf`, `T_UI_EyeOpen`, white glyphs drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`.
- **Target warning:** while you are the target in stage 3 or 4, a big pink headline "IT'S LOOKING AT YOU!" with a white outline, pulsing with the heartbeat. It is hidden once the fireball is thrown. It is the single most important element: a fireball must never surprise the player it hits.
- **Bank arrows:** while you carry anything, a small white arrow at the screen edge points to the nearest open tunnel when it is off screen.
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**In the world:**

- **Carried loot** circles each ball (on every machine), so a laden rival is easy to spot.
- **Target ring:** during the rear, a red dashed ring follows the target; at the lock it becomes the telegraph's solid shrinking ring on the ground. Shape plus colour.
- **Bank mats** glow gold with a coin glyph on the floor.
- **Numbers:** a gold "+7" rises over a ball that banks, a red "-5" over a scorched one.

**Per-player pops:**

- Banking: "+7 BANKED" (gold).
- Scorched: "SCORCHED! -5" (red).
- Knocked: "KNOCKED! -3" (red) for the victim, "+1 GRAB" (gold) when anyone takes a loose piece.
- Full: "FULL! BANK IT" (white), once each time you fill up.

**Shouts** (one at a time, so only for global moments): "IT'S STIRRING!" at 60 s, "BANK IT!" at 72 s, "SWEEP!" at 77 s.

**Camera:** the default follow camera. A scorched player gets a short camera shake (`BP_BombShake` style, smaller). The finale camera looks at the dragon from the hoard's south edge.

**Results:** "`N` gold".

## Art

Script `Tools/blender/assets/dragon_cave.py`; import with `Tools/light_sleeper_import.py`; map with `Tools/light_sleeper_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Cave_Floor` | Disc, radius 29 m (past the 28 m wall), 1 m thick, a few faceted flagstone seams. Origin at the centre of the top | `Floor` (`MI_Kit_CaveFloor`) | One flat convex box |
| `SM_Cave_Wall` | 30-degree segment of the cave wall, inner radius 28.5 m, 20 m tall, chunky overhanging facets near the top. Origin at the cave centre, floor height. Twelve make the ring | `Rock` (`MI_Kit_CaveRock`), `RockDark` (`MI_Kit_CaveRockDark`) | None (invisible walls block) |
| `SM_Cave_Tunnel` | Arched mouth, 6 m wide, 5 m high, 3 m deep, dark inside. Origin at the floor centre of the mouth, facing +X (into the cave) | `Rock`, `RockDark`, `Void` (`MI_Kit_CaveVoid`, black, unlit look) | Two side hulls (`UCX_`) |
| `SM_Cave_WallPlug` | Rock fill for an unused tunnel, 7 x 6 m. Origin as the tunnel | `Rock` | None (scenery; walls block) |
| `SM_Cave_BankMat` | Disc, radius 3 m, 4 cm proud of the floor, gold rim and coin glyph. Origin at the centre of the base | `Gold` (`MI_Kit_Gold`), `Glow` (`MI_Kit_CaveBank`, emissive) | None |
| `SM_Cave_Hoard` | Mound, radius 10 m, 1.5 m high, built from a faceted cap with heaped coin bumps and a few half-buried goblets and chests. Origin at the base centre | `Gold` (`MI_Kit_Gold`), `Brass` (`MI_Kit_Brass`), `Wood` (`MI_Kit_DockWoodDark`) | One convex hull (smooth cap, under 17 degrees) |
| `SM_Cave_Coin` | Coin, 0.5 m across, 0.08 m thick, stamped star. Origin at the centre | `Gold` | None |
| `SM_Cave_Goblet` | Goblet, 0.6 m tall, cup 0.35 m across. Origin at the centre | `Brass`, `Gem` (`MI_Pickup_Gem`) | None |
| `SM_Cave_Gem` | Faceted gem, 0.5 m long, 0.35 m wide. Origin at the centre | `Gem` (`MI_Pickup_Gem`) | None |
| `SM_Cave_Stalagmite` | Tapering rock spike, 2 to 4 m tall, base radius 0.6 to 1.2 m; three variants by seed. Origin at the foot | `Rock`, `RockDark` | One hull |
| `SM_Cave_Torch` | Iron bracket and flame bowl, 1.5 m. Origin at the wall mount | `MI_Kit_Iron`, flame `M_Kit_BlastFire` | None |
| `SM_Cave_DragonBody` | Coiled torso with folded wings and back spikes, 9 x 7 m, 3.6 m high. Origin at the floor centre of the coil | `Scales` (`MI_Kit_CaveDragon`), `Belly` (`MI_Kit_CaveBelly`), `Horn` (`MI_Kit_CaveHorn`), `Wing` (`MI_Kit_CaveWing`) | Six hulls (`UCX_`) |
| `SM_Cave_DragonHead` | Neck stub and head, 4.5 m from the neck pivot to the snout, 1.6 m wide, 1.4 m high, two horns, nostrils. Points -Y in Unreal (check the FBX Y flip). Origin at the neck pivot | `Scales`, `Belly`, `Horn`, `Eye` (`MI_Kit_CaveEye`, emissive) | None (a static blocker in the Blueprint) |
| `SM_Cave_DragonJaw` | Lower jaw, 2.2 m, with teeth. Origin at the hinge | `Scales`, `Belly`, `Teeth` (`MI_Kit_Cream`) | None |
| `SM_Cave_DragonLid` | Eyelid shell, 0.6 m across. Origin at the hinge on top of the eye | `Scales` | None |
| `SM_Cave_DragonEar` | Fin ear, 1.2 m, membrane between two spines. Origin at its base | `Scales`, `Wing` | None |
| `SM_Cave_DragonTail` | Tail end, 6 m along a gentle curve, spade tip. Origin at the joint with the body | `Scales`, `Belly`, `Horn` | None |

The fireball and blast reuse `SM_Blast_Puff` (fire `M_Kit_BlastFire`, smoke `MI_Kit_Smoke`) and `SM_Blast_Ring`. The nostril smoke is `SM_Blast_Puff` with `MI_Kit_Smoke` at 0.3 scale.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_CaveFloor` | Pale sandy stone (0.62, 0.55, 0.45) | `Variation` 0.15, `VariationScale` 300 |
| `MI_Kit_CaveRock` | Blue-violet rock (0.2, 0.18, 0.32) | Emissive 0.25 (= colour) so the walls read at night; no shadow casting on the wall pieces |
| `MI_Kit_CaveRockDark` | Deep violet (0.08, 0.06, 0.14) | Emissive 0.15 |
| `MI_Kit_CaveVoid` | Near black (0.01, 0.01, 0.02) | |
| `MI_Kit_CaveBank` | Gold glow (1.0, 0.7, 0.15) | Emissive strength 2, green kept below red |
| `MI_Kit_CaveDragon` | Teal (0.08, 0.45, 0.4) | `Variation` 0.2, emissive 0.15 |
| `MI_Kit_CaveBelly` | Pale cream yellow (0.85, 0.75, 0.45) | |
| `MI_Kit_CaveHorn` | Bone (0.8, 0.75, 0.65) | |
| `MI_Kit_CaveWing` | Dull red (0.45, 0.1, 0.1) | |
| `MI_Kit_CaveEye` | Gold (1.0, 0.75, 0.1) | Emissive strength 0 in the mesh; the Blueprint raises it to 5 through a dynamic instance when the lid opens |

**Map** (`Tools/light_sleeper_build.py`, safe to rerun):

- floor, twelve wall segments, five tunnels (two tagged `Extension`) and two wall plugs (`NoExtension`), a `BP_ArenaExtension` with `MinPlayers` 9;
- the hoard, five bank mats (two tagged `Extension`), eight stalagmites, torches with warm point lights at each tunnel;
- `BP_LS_Dragon` at (0, 1900);
- invisible walls (24 boxes, Pawn only, 800 high), 12 spawn markers;
- a night sky, a cool moon light from above the open roof, a warm glow from the hoard (a low point light, gold).

Add a `Gallery/Cave` group to `KitGallery`, with the dragon's parts posed at rest and once at stage 4.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Cave_Snore` | New, 4 s loop | Stage 0: slow breath in and out. The baseline the other tells break from |
| `S_Cave_Snort` | New | Stage 1 puffs, with each smoke puff |
| `S_Cave_Growl` | New, 3 s loop | Stage 2, low and rumbling |
| `S_Cave_EyeOpen` | New | Stage 3 start: a short bright metallic "shing" |
| `S_Cave_Heartbeat` | New, 1 s loop | Stage 3: rate from 1.2 to 2.5 beats a second with the meter. It is the warning; it must be heard |
| `S_Cave_Roar` | New | Stage 4 rear |
| `S_Cave_Fireball` | New | Fireball flight whoosh |
| `S_Bomb_Boom` | Existing | Fireball landing |
| `S_Cave_Coin` | New | Pickup: a chink, higher for goblets and gems |
| `S_Cave_Bank` | New | Banking: a cascade of coins, longer for more gold |
| `S_Cave_Clatter` | New | Loot knocked loose or scattered |
| `S_Cave_Drip` | New, 20 s loop | Ambient: water drips and a far draught |
| `S_Music_Cave`, `S_Music_CaveIntense` | New, 38 s loops | Music: tiptoe pizzicato; intense from 60 s |
| Bumps, jump, boost, countdown, win | Existing | |

The dragon's sounds play from its head, attenuated so the whole cave hears them. The heartbeat and the eye-open sting also play quietly on the target's own screen, unattenuated. Synthesise with `Tools/audio/make_cave_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Players watch the dragon and back off as it stirs: the meter often falls from stage 2 or 3 without waking.
2. A scorched player knew the dragon was looking at them before the fireball landed.
3. Framing works: a boosted ram on a laden rival near a full meter sets the dragon on them, and players do it on purpose.
4. Greed is a choice: some runs bank one piece fast, others wait for three.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Wakes per round | 4 to 7 | Under 3: it's Cookie Run with banking. Over 9: the meter is the only thing happening |
| Stage 2 or 3 reached and dropped back without waking | 30% to 60% of the times it is reached | Under 15%: backing off doesn't work, raise `NoiseDecay` |
| Wakes whose target got there by clatter (framed) | Over 10% | 0: framing is too hard, raise `ClatterNoise` |
| Pieces lost per wake | 2 to 6 | Over 10: too punishing |
| Average pieces carried when banking | 1.5 to 2.5 | Always 3 or always 1: the choice is gone |
| Share of banked gold that was once knocked loose | Under 30% | Over 50%: mugging pays more than stealing |
| Leader at 75% still wins | Under 60% of rounds | Over 75% |

**Lazy tests:**

- STAND STILL: last on 0.
- WANDER: picks up by accident and almost never banks; below anyone trying.
- Boost every time it is ready: must lose, because it makes you the target over and over.
- Camp a tunnel mouth and ram laden balls just outside it: must not win (the host does it for one round against test players and by hand against one client).
- Sit in the gem zone and never move: must lose (full at once, never banks).

**Kill criteria:** after two rounds of tuning (`HoardNoise` 1.5 to 3, `BoostNoise` 8 to 18, `NoiseDecay` 2 to 5), either players can't say who the fireball will hit in a screenshot taken during the rear, or the meter never drops back (nobody backs off), or wakes feel random to the person hit. Then rework (try a fixed visible meter over the dragon, or wakes on a clock with noise only choosing the target) or drop the game.

**Script scenario:** `Tools/mp_test/sleeper_round.py`, with 3 windows.

1. Move the host's ball onto the hoard and give it three pieces; put a client 600 away.
2. Have the client boost twice and check `Noise` rose by `BoostNoise` each time, and the target is the client.
3. Have the client boost-ram the host and check one piece dropped, the same piece exists on every machine, and the target is now the host.
4. Raise `Noise` to 99 (a dev action, `WAKE THE DRAGON`, in the dev menu's `Run`), and check `DragonStage` reaches 4 on every machine, the fireball lands where the host was at the lock, and the host's pieces scatter on every machine.
5. Roll the client onto a loose piece and into a bank; check the score on every machine.
6. Repeat at 150 ms of lag and count `Server: Error for` lines during the blast launch and a laden client's loop (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Light Sleeper to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Don't wake it"). In its body link docs/minigames/light-sleeper.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Light Sleeper grey-box from docs/minigames/light-sleeper.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("LightSleeper", "LIGHT SLEEPER", modules ["Score", "Timer"]).
- Build the cave from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section (hoard
  as a flattened sphere, stalagmites as cones, tunnels as gaps with cube arches), with invisible walls,
  BP_ArenaExtension for the two extra tunnels and 12 spawn markers, from a rerunnable
  Tools/light_sleeper_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_LS_GS, BP_LS_PC,
  BP_LS_Ball, BP_LS_Piece and BP_LS_Fireball. Make BP_LS_Dragon from six cube and cylinder parts on pivots,
  posed by timelines from DragonStage as in the pose table, so the tells can be judged before any art.
- Build the shared pieces the spec lists if they don't exist yet (fun log, telegraph kit, per-ball speed scale,
  head-count scaling) as the playbook describes, and use them here. Add a WAKE THE DRAGON row to the dev menu.
- Use only the shared HUD plus a plain text "IT'S LOOKING AT YOU!" for now. Use placeholder engine sounds for
  the snore, growl and heartbeat so the stages can be heard.
- Fill DA_MG_LightSleeper and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report the
fun_report numbers against the spec's Fun test table. Save as you go. Restart the editor before trusting a play
test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Light Sleeper (docs/minigames/light-sleeper.md, Networking and Fun test sections). Write
Tools/mp_test/sleeper_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
every pickup, knock, wake, blast and bank from the client side as well as the host, and that the dragon's
stage and head direction agree on every machine. Fix what fails, then record results and lessons in the spec
and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Light Sleeper HUD from the UI section of docs/minigames/light-sleeper.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the carry chip,
dragon eye and target warning, shown over a screenshot of the grey-box at 8 balls, and stop for me to pick.
After I pick: build WBP_LS_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw
the eye glyphs and the coin, goblet and gem glyphs with Tools/action_icons.py, build the shared per-player pop
(playbook) if it doesn't exist, and the bank arrows and numbers over balls. Check it by screenshot on host and
client.
```

**Stage 4: art**

```
Make the Light Sleeper art from the Art section of docs/minigames/light-sleeper.md, following docs/art-kit.md.
Write Tools/blender/assets/dragon_cave.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed; the dragon is six separate rigid meshes with origins at their pivots, no rig), build it
with build_kit.py, import with a new Tools/light_sleeper_import.py (Nanite off, materials from manifest.json,
create the listed MI_Kit_ instances after checking the names are free), and add a Gallery/Cave group to
KitGallery with the dragon at rest and at stage 4. Show me captures of each piece in the lit gallery before
placing them. After I approve, switch BP_LS_Dragon and Tools/light_sleeper_build.py from grey-box to the real
pieces, check each part turns on its pivot as the pose table says, set the night sky and lighting, and check
the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Light Sleeper sounds from the Sound section of docs/minigames/light-sleeper.md with a new
Tools/audio/make_cave_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: one sound per dragon stage from the dragon's head, the heartbeat rate from the meter, the target's own
quiet copy, pickups, banking, clatter and the intense music from 60 s. Tell me which ones I need to listen to,
and play me the five stage sounds in order so I can check each stage is told apart by ear alone.
```

**Stage 6: playtest and docs**

```
Light Sleeper has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md (especially about rigid-part animated props). Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable with a cube dragon showing every stage; shared pieces built or reused
- [ ] Fun gate passed (numbers recorded below)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from blasts or carrying
- [ ] HUD mock-up picked; HUD, eye glyphs and pops built
- [ ] Art reviewed in the gallery; dragon parts turn on their pivots; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; every stage told apart by ear
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should the meter itself be visible (a smoke gauge over the dragon) if the stage tells alone don't read? Try only if the kill criterion on readability is near.
- Should a scorched ball keep one piece, so a blast stings without wiping a 3-piece run? Only if players stop carrying three.
- Does the head turning to a target behind the dragon (west or east of the coil) look wrong? The yaw is limited to 60 degrees; past that it fires without facing.
- Does the Score module share places on a tie?

## Playtest notes

None yet.
