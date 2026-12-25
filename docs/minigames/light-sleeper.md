# Light Sleeper

**Status:** spec only, written 20 December 2026, rules revised 25 December 2026 ([what changed](#changes-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#16-light-sleeper), whose version is older; build with the [playbook](README.md).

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
3. **Carry.** A ball within 80 of a piece (host, 0.05 s tick) takes it, if it carries fewer than `CarryMax` (3). Carried pieces circle the ball. Carrying doesn't slow you.
4. **Bank.** A ball entering a tunnel mouth's bank zone (radius 300) banks everything it carries: its score goes up by the total value. Only banked gold scores. There are two tunnels, east and west; a third opens in the south from 9 players.
5. **Loot is noisy.** The host keeps one noise meter from 0 to 100, and it only goes up.
   - Taking a piece: coin 4, goblet 7, gem 10 (`GrabNoise`). Better loot is louder.
   - Being rammed: 15 (`RamNoise`), whether you carry loot or not. That noise is the **victim's**.
   - Both are times `NoiseScale` = 4 / players, kept between 0.35 and 1.5, so the eye opens about as often at any head count.
   - Rolling, jumping, boosting and plain bumps are silent.
   - The round starts at `FirstNoise` (40), so the eye first opens early and teaches the game.
6. **The dragon shows how full the meter is:** asleep, then stirring from 35 (`StirAt`: smoke, tail tip flicks), then twitching from 65 (`TwitchAt`: an ear flicks up, a low growl).
7. **At 100 the eye opens** with a loud "shing". Noise doesn't count for the first `EyeGrace` (1.0 s), so nobody is caught halfway through a grab. Then for `EyeOpenFor` (4 s) **the next ball to make a noise wakes the dragon and gets the fireball.**
   - Take a piece and it's you. Get rammed and it's you. So with the eye open, everybody hunts and everybody runs, and nowhere is safe.
   - If all stay quiet, the eye shuts and the meter goes back to 0.
8. **Waking:**
   - The head rears for `RearSeconds` (1.0) and roars, while a red marker ring follows the target on every machine.
   - At 1.0 s the spot locks **where the target is heading**: its position plus its velocity x `FireballFlight`, at most `AimLeadMax` (600) ahead and never outside the walls. A ring of `BlastRadius` appears there and the dragon snorts a fireball at it.
   - It lands `FireballFlight` (0.8) s later, as the ring closes. Keep rolling, let go of the stick or sit still and you're hit; turn as it locks and you're clear.
   - Noise doesn't count from the roar to the blast. Then the meter is 0 and the dragon sleeps.
9. **The blast** hits every ball within `BlastRadius` (300) of where the fireball lands:
   - it drops everything it carries: the pieces scatter 300 to 700 outward from the blast and lie for `LooseLife` (8 s), and anyone can take them (taking them is as loud as from the hoard);
   - it is launched outward (`BlastOut` 1100 horizontal, `BlastUp` 500 up);
   - it also drops `BankBurn` of its banked gold as loose pieces. It is 5, or all of it if the ball has banked less. This makes a leader who sits out worth hunting, so banked gold isn't quite safe.

   A piece that would land outside the cave floor lands at the wall instead.
10. **Ramming:** a ball that touches another ball within `RamWindow` (0.8 s) of its boost launching rams it. The victim makes `RamNoise`, and drops one piece if it carries any, the **cheapest** first, 150 to 300 behind it. It can't be rammed again for `RamGrace` (3 s). If both were boosting, neither is rammed.
11. **The end is one countdown.** With 12 s left (`LastCallLeft`) the shout is "BANK IT!" and a 10 s countdown runs to the sweep. Everything goes on as before, until the eye shuts for good with 5 s left (`EyeShutLeft`).
    - With 2 s left (`SweepLeft`) balls freeze, the finale camera swoops to the dragon (`FinalePoint`), and its tail sweeps the hoard. Every piece still carried is lost, with a "-N" over each ball. `bFinale` is cleared with 0.5 s left.
12. **Nobody falls out.** The cave wall is solid scenery with invisible Pawn-only walls inside it (800 high). There is no fall zone.

**Changed from the ideas doc:**

- The claw became a **fireball snorted from the head**. A rigid foreleg can't reach every corner of a 56 m cave without looking absurd, and a head that turns to look at its target before firing is a stronger tell than a claw.
- "Where the last boost happened" became **who made a noise while the eye was open**. A spot goes stale as soon as the booster rolls on; a ball can be tracked and looked at.

### Changes, 25 December 2026

Richard approved a simpler version: keep the three-piece limit, the blame for noise and the fireball, drop the slowdown, and end on one "BANK IT!" countdown. The rest came from checking the game against the built ones ([below](#fit-with-the-built-games)) and an independent review, and needs his look.

| Was | Now | Why |
|---|---|---|
| The last loud noise was the target, with three fallbacks. The meter fell when things were quiet | The eye opens, and the next noise gets the fireball | One sentence explains it. With four or more players the meter would almost never have fallen, so backing off couldn't work |
| Boosting was loud | Boosting is silent; being rammed is loud | The boost's own noise would have woken the dragon on the rammer, so setting it on a rival backfired |
| Only a ball carrying loot could be knocked | Any ball can be rammed | A leader with nothing to carry was never in danger |
| Standing on the hoard made noise that was nobody's | Gone | Every noise is somebody's fault |
| Each carried piece slowed you 7% | Gone | A rule nobody would notice |
| Free, silent looting for 3 s after a blast | Gone | The safest time to steal was while the dragon was awake |
| Two fireballs from 7 players | Always one | The second hit somebody who had no warning |
| Louder at 60 s, eye open at 72 s, sweep at 77 s | One "BANK IT!" countdown to the sweep | Two steps nobody needed |
| The fireball aimed where the target was, 400 wide | It aims where the target is heading, 300 wide | Richard found Red Rag Rodeo's bull "a little too easy" to dodge. The build showed why: it aimed at where the holder was. At 400, turning in time still got you hit |
| A knock took your best piece, 1.5 s apart, in a 0.45 s window | It takes the cheapest, 3 s apart, in 0.8 s at the real touch | Following a carrier paid better than stealing from the dragon. The window is Rodeo's, after Richard found its steals too hard |
| Three to five tunnels | Two, and a third from 9 players | Carriers with an exit each never meet |
| The meter started at 0 | Starts at 40 | The dragon is what makes this different, so show it early |

### Fit with the built games

No game here is proven fun in its current rules: most changed after Richard last played them. He has said he liked two, in earlier rules: Lightning Rod, and Gate Crashers ("its a good game"). Both have one announced danger that everybody faces together. This table uses what he said, then what tests measured. The deleted games are used only for what went wrong. No built game has carrying several pieces to a bank, so nothing we have proves that part.

| Question | Evidence | This game |
|---|---|---|
| Is it Cookie Run again? | Richard: "its bad". It had loot in a hub, ramming to knock loot loose, timed bursts and a richer last 20 s. Which part he disliked was never recorded | **The closest match of any spec, and the main risk.** Banking alone doesn't make it new: Whistle Stop was cut from the [ideas list](../minigame-ideas.md#what-was-cut) as "Cookie Run with a bank step". What's new is the dragon. If the dragon isn't the fun, drop the game |
| Can the leader hide? | Button It: "someone could just get ahead and dodge the ball, no motivation to claim it again". Mole in One: his playtest found no way to catch the leader, so the leader now wears a hat others can steal points from | Half solved. Anyone can ram the leader while the eye is open, but a leader carrying nothing only loses about 2 s. `BankBurn` (5, decided 25 December 2026) is meant to finish it |
| Is the danger real but fair? | Rodeo's bull now aims ahead and hits a holder who rolls straight on, but isn't shown to be harder to dodge in whole rounds. Shade Parade's twister: Richard felt nothing when it hit; the thrown ball kept being paid | It aims ahead, costs all you carry, and gives 0.8 s after it locks |
| Can everyone tell who was hit, and why? | Lightning Rod: the other player couldn't tell who was struck; "YOU'RE THE ROD!" didn't warn anyone | One target, the head turns to it, a ring, and "IT SEES YOU!" |
| Do steals land? | Rodeo: "that needs to be easier also" | Rodeo's window, its touch and its boost at the press. They raised steals there in script tests; he hasn't replayed it |
| Do players meet? | Races were boring, "like no competitiveness": players were alone, and nobody could win back places | One hoard, two exits, and a hunt every time the eye opens |
| Does it build up? | Lightning Rod's closing barrage was a mess nobody could react to, but he asked for Gate Crashers' gates to "speed up as the game goes on" | It doesn't build yet, apart from the last call. See [open questions](#open-questions) |
| Is a hit player back quickly? | Gate Crashers: "you spawn far away from the next gate" | The blast costs about 2 s and never removes the ball |
| Is it different enough? | Cookie Crumble's floor breaks where players touch it, but no built game has one danger everybody wakes together that then goes for one player | The dragon is different from every built game. The carrying and ramming are not |

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the cave from above; it ends on the sleeping dragon snoring, so the sound is learned before play |
| 0 to 10 s | Everyone rushes the hoard. The meter starts at 40, so the eye first opens within about 8 s and teaches the rule |
| 10 to 68 s | Three or four more eyes, about 15 to 20 s apart: loot, eye opens, everybody hunts and runs, fireball or quiet, loot again |
| 68 s | "BANK IT!" and a countdown from 10; the music switches to its intense version. One more greedy trip, or home? |
| 75 s | The eye shuts for good |
| 78 s | Finale: the tail sweeps the hoard; carried loot is lost |
| 80 s | Results by gold banked |

The meter's pace, if every ball takes three pieces a trip and a trip lasts about 9 to 10 s: about 7 to 8 a second at 4 and at 12 players, so an eye about 13 s after the last one. With 2 players it is nearer 6 a second.

## Tuning

All on `BP_MG_LightSleeper_GM`, category `Tune`. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `HoardBase`, `HoardPerPlayer` | 8, 2 | Less fighting over pieces | More fighting over pieces |
| `CarryMax` | 3 | Make greed pay more | Force more bank runs |
| `GemMax` | 3 | More reason to go near the snout | Fewer |
| `GrabNoise` (coin, goblet, gem) | 4, 7, 10 | Open the eye more often | Less often |
| `RamNoise` | 15 | Fighting opens the eye sooner | Only loot does |
| `NoiseScale` limits | 0.35, 1.5 | | |
| `FirstNoise` | 40 | An earlier first eye | A quieter start |
| `StirAt`, `TwitchAt` | 35, 65 | Later tells | Earlier tells |
| `EyeGrace` | 1.0 s | Fairer to somebody mid-grab | Catch more people |
| `EyeOpenFor` | 4 s | A longer hunt, more fireballs | More eyes that shut again |
| `RearSeconds`, `FireballFlight` | 1.0, 0.8 s | Easier to dodge | Harder |
| `AimLeadMax` | 600 | Force a turn | Let a rolling ball outrun it |
| `BlastRadius` | 300 | Harder to dodge | Easier |
| `BlastOut`, `BlastUp` | 1100, 500 | A longer way back | Quicker return |
| `LooseLife` | 8 s | More scrambling for dropped loot | Less |
| `RamWindow` | 0.8 s | Easier rams | Harder |
| `RamGrace` | 3 s | Protect a carrier | More rams |
| `BankBurn` | 5 | Make a leader worth hunting | Banked gold is safer |
| `LastCallLeft`, `EyeShutLeft`, `SweepLeft` | 12, 5, 2 s left | | |

## Player counts

| Players | Hoard pieces | Tunnels | Notes |
|---|---|---|---|
| 2 | 12 | 2 | Every open eye is a duel: ram or be rammed. Noise x1.5. No AI. Likely the weakest count |
| 3 to 4 | 14 to 16 | 2 | Noise x1.33 and x1 |
| 5 to 8 | 18 to 24 | 2 | The hoard is busy; setting the dragon on a rival is the main play |
| 9 to 12 | 26 to 32 | 3 (the south one by `BP_ArenaExtension`, `MinPlayers` 9) | An open eye is chaos. Check that people can find somewhere to run |

## Finishing order

The Score module ranks by gold banked. Ties share a place and go to the shared [dice roll-off](../minigame-framework.md#tie-break-dice-roll-off). `ResultText` is "`N` gold".

## Controls

`BP_LS_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | A run of about 2700 from the snout to a tunnel takes about 4 s |
| `JumpZ` | 0 (keep 700) | Hops over a ram and the hoard's lip; jumping makes no noise |
| `bCanBoost` | on, "BOOST" | Rams and escapes |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |
| `bUseHudFrame` | on | The shared HUD |

`BumpScale` on the game mode: 1.0.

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
            \____________________________________/
                     S bank (0, -2600), 9 to 12 only
```

- **Cave floor:** a flat disc of radius 2800, pale sandy stone. Invisible Pawn-only walls at 2800 (a ring of 24 boxes, 800 high) inside a rock wall 20 m tall.
- **Open roof:** the grotto is open to the sky (the roof fell in long ago), with an overhang only beyond radius 3200, so the intro sweep has open sky out to about 2900. Check with captures along the intro path.
- **Hoard:** a low mound centred on `ArenaCentre`, radius 1000, 150 high at the middle (slopes under 17 degrees, so balls roll over it freely). Coins anywhere on it, goblets within 550, gems in the gem zone (centre (0, 750), radius 350) right under the snout.
- **Dragon:** body coiled at (0, 1900), about 9 x 7 m and 3.6 m high, solid. The head lies on the floor pointing -Y with the snout at (0, 1050). The tail curls round the west side of the hoard and sweeps across it in the finale (it has no collision).
- **Tunnels:** two dark arches standing against the wall at west (-2600, -300) and east (2600, -300), each with a glowing gold bank mat (radius 300) in front. A third at south (0, -2600) appears for 9 to 12 (tagged `Extension`).
- **Cover:** eight stalagmites (radius 60 to 120, 2 to 4 m tall, solid) between the hoard and the tunnels, at least 400 from any bank mat, 300 from each other and 200 from a spawn marker. They break up straight runs, so a carrier can shake off a chaser. They don't stop a blast.
- **Spawn markers:** on an arc of radius 2000 from 200 to 340 degrees (the south half), about 440 apart, 92 above the floor.
- **Torches** on the wall beside each tunnel, so the exits are the brightest things in the cave.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_LightSleeper_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `Noise`; `HoardTick` (0.05 s: pickups, banking; if two balls reach a piece together the nearer gets it, exact ties are shuffled), `OfferRam(Rammer, Victim)`, `MakeNoise(Ball, Amount)`, `SetStage(N)`, `OpenEye`, `ShutEye`, `Wake(Target)`, `ThrowFireball(Target)`, `Blast(Location)`, `DropLoot(Ball, Count, From)`, `SpawnPiece`, `Bank(Ball)`, `LastCall`, `StartFinale`, `FinaleSweep`, `FinaleEnd`, `ResetArena`; game-state class `BP_LS_GS`, controller `BP_LS_PC`, pawn `BP_LS_Ball` |
| `BP_LS_GS` | `BP_Minigame_GS` | Replicated: `DragonStage` (byte 0 to 5), `StageStart` (server time), `LookTarget` (player state of the fireball's target, or none) |
| `BP_LS_PC` | `BP_Minigame_PC` | Movement defaults; `FeedHud` fills the shared HUD; the bank arrow |
| `BP_LS_Ball` | `BP_Character` | Replicated `Carried` (array of piece values, up to 3) with three orbiting mesh components; reports real touches as Red Rag Rodeo's ball does |
| `BP_LS_Dragon` | Actor, placed, not replicated | Six part components (below) on pivot scene components; two static Pawn-only blockers (body, resting head). Each machine reads `DragonStage`, `StageStart` and `LookTarget` from the game state and plays the stage's timeline from `StageStart`; spawns local smoke puffs; plays the stage sounds |
| `BP_LS_Piece` | Actor, replicated | `Value`, `StartPos`, `EndPos`, `StartTime` (expose on spawn). Lies still, or flies its arc from the server clock when knocked loose; mesh by value; the host collects |
| `BP_LS_Fireball` | Actor, replicated, life 2 s | `StartPos`, `EndPos`, `StartTime`, `Flight` (expose on spawn). Every machine moves it on the arc from the server clock, draws the landing ring (`SM_Telegraph_Ring`, closing as it lands) and plays the blast (`SM_Blast_Puff` layers in the `BP_BombBlast` style); visual only. The host runs `Blast` on its own timer |
| `DA_MG_LightSleeper` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**The dragon's parts and poses.** Each part is one mesh on its own pivot. Stages 0 to 2 follow the meter; 3 is the open eye; 4 is awake; 5 is a 2 s pose after a blast or a shut eye. A stage change starts that stage's timeline from the current pose. All angles are relative to the rest pose.

| Part | Pivot | 0 Asleep | 1 Stirring | 2 Twitching | 3 Eye open | 4 Awake | 5 Settle |
|---|---|---|---|---|---|---|---|
| `Head` | Neck base, where it meets the body | Pitch bobs 1 degree on a 4 s breath | Same; a snort lifts it 3 degrees every 1.5 s | Same | Lifts 8 degrees; yaw sweeps slowly side to side over the hoard, 60 degrees each way | Rears to pitch 35 degrees over 0.6 s, turns to `LookTarget` (limit 60 degrees each way), snaps down 10 degrees at the snort (1.0 s) | Back to rest over 2 s |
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
| 3 Eye open | The eye opens and glows gold, the head sweeps over the hoard | `S_Cave_EyeOpen` (a bright "shing") once, then `S_Cave_Heartbeat` loop |
| 4 Awake | Rears, jaw opens, ring under the target, fireball | `S_Cave_Roar`, `S_Cave_Fireball` (whoosh), `S_Bomb_Boom` on landing |
| 5 Settle | Head lowers, eye closes | The snore returns |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `noise` (value = amount, player = who made it), `stage` (value = new stage), `wake` (player = target, value = 1 if rammed, 0 if they took loot), `shut` (the eye closed with no wake), `blast` (value = pieces dropped), `ram` (value = piece value, player = rammer), `bank` (value = gold banked).
- **Per-player pop**, for "SCORCHED! -5" and "RAMMED! -1".
- **Head-count scaling** (`PlayersAtStart`), for the hoard size and the noise.

Not shared yet:

- **Boosted touches.** Copy `ReceiveHit`, `Server_Touch` and `NoteBoosted` from [Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only)'s ball and game mode: the hit is taken on the host and on the rammer's own machine, and the host checks it.
- **Landing ring.** `BP_Telegraph` was specified in [High and Dry](high-and-dry.md) but never built; only its meshes exist. `BP_LS_Fireball` draws the ring itself.

## Networking

- The host decides pickups, banking, noise, the eye, the target, the fireball, blasts and rams.
- Pickups and banks are host distance checks on the 0.05 s `HoardTick`, never overlap events.
- **Rams** use the real touch, as Rodeo does. Comparing positions misses touches, because balls bounce apart between two samples. Measure `RamWindow` from the launch (`BoostEndTime - BoostCarry`).
- **The first noise after the grace decides who burns.** The host takes noises in the order it receives them, so the ring and "IT SEES YOU!" come from `LookTarget`, never from a client's guess. A client sees the eye open one trip late, which `EyeGrace` covers.
- The blast launch goes owner first through the shared launch path. Count corrections at 150 ms.
- The dragon isn't replicated: each machine poses it from `DragonStage`, `StageStart` and `LookTarget` on the game state. Call `ForceNetUpdate` on the game state at every stage change. The poses can be up to one trip late on a client; the tells are seconds long, so that doesn't matter.
- Its collision never moves: the body and the resting head are static blockers. The tail and the lifted head have no collision.
- Knocked-loose pieces and fireballs don't replicate movement: every machine computes the arc from `StartPos`, `EndPos` and `StartTime` against `GetServerWorldTimeSeconds`.
- `Carried` replicates on the ball; call `ForceNetUpdate` after changing it. Every machine shows the orbiting pieces.
- **Corrections check at 150 ms:** a client rams another ball, then is blasted. Count `Server: Error for` lines (the aim is 0). Boosted contact still makes small jumps at 150 ms in every built game, so record how big they are.

## UI

**Definition:**

- `DisplayName` LIGHT SLEEPER.
- `WinRule` "Most gold wins".
- `HowToPlay` (three lines, [format](../minigame-framework.md#help-text)):
  - "Take loot and bank it in a tunnel."
  - "Eye open? Don't take loot or get rammed."
  - "Wake it and you get the fireball. Turn fast!"
- `Tagline` "Don't wake it".
- `Controls`: empty (move, jump and boost under their usual names).
- `AccentColour` dragon teal (0.1, 0.6, 0.55).
- `Icon`: a closed dragon eye over a gold coin.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame), filled from `BP_LS_PC.FeedHud`. No HUD widget of its own.

- **Status:** "CARRYING: +7", or "FULL: +7". The pieces circling your ball show the rest.
- **Held alert,** the dragon's only. While the eye is open, everybody sees "SHH! EYE OPEN". Once it wakes, its target sees "IT SEES YOU!", until the blast. It is the single most important element: a fireball must never surprise the player it hits.
- **Last call:** the frame's meter fills over 10 s with the seconds as its tag, so it never fights the dragon's alert.
- **No noise meter on screen.** The dragon is the tell. Richard had Polar Shuffle's landing bar removed for telling you too much. If players can't read the dragon, try a small eye icon in three states first.
- **Bank arrow:** while you carry anything, a small white arrow at the screen edge points to the nearest open tunnel when it is off screen.

**In the world:**

- **Carried loot** circles each ball (on every machine), so a laden rival is easy to spot.
- **Target ring:** during the rear, a red dashed ring follows the target; at the lock it becomes a solid shrinking ring on the ground. Shape plus colour.
- **Bank mats** glow gold with a coin glyph on the floor.
- **Numbers:** a gold "+7" rises over a ball that banks, a red "-5" over a scorched one, for the others to see. Your own "+7" is the HUD frame's.

**Per-player pops:**

- Scorched: "SCORCHED! -5" (red).
- Rammed: "RAMMED! -1" (red) for the victim, "+1 GRAB" (gold) when anyone takes a loose piece.
- Full: "FULL!" (white), once each time you fill up.

**Shouts** (one at a time, so only for global moments): "BANK IT!" with 12 s left, "SWEEP!" with 2 s left.

**Camera:** the default follow camera. A scorched player gets a short camera shake (`BP_BombShake` style, smaller). The finale camera looks at the dragon from the hoard's south edge.

**Results:** "`N` gold".

## Art

Script `Tools/blender/assets/dragon_cave.py`; import with `Tools/light_sleeper_import.py`; map with `Tools/light_sleeper_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Cave_Floor` | Disc, radius 29 m (past the 28 m wall), 1 m thick, a few faceted flagstone seams. Origin at the centre of the top | `Floor` (`MI_Kit_CaveFloor`) | One flat convex box |
| `SM_Cave_Wall` | 30-degree segment of the cave wall, inner radius 28.5 m, 20 m tall, chunky overhanging facets near the top. Origin at the cave centre, floor height. Twelve make the ring | `Rock` (`MI_Kit_CaveRock`), `RockDark` (`MI_Kit_CaveRockDark`) | None (invisible walls block) |
| `SM_Cave_Tunnel` | Shallow rock arch, 6 m wide, 5 m high, 1 m deep, black behind. It stands against the closed wall. Origin at the floor centre of the mouth, facing +X (into the cave) | `Rock`, `RockDark`, `Void` (`MI_Kit_CaveVoid`, black, unlit look) | Two side hulls (`UCX_`) |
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

- floor, twelve wall segments, three tunnel arches (the south one tagged `Extension`), a `BP_ArenaExtension` with `MinPlayers` 9;
- the hoard, three bank mats and torches with warm point lights at each tunnel (the south ones tagged `Extension`), eight stalagmites;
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
| `S_Cave_Heartbeat` | New, 1 s loop | Stage 3: a steady 2 beats a second while the eye is open. It is the warning; it must be heard |
| `S_Cave_Roar` | New | Stage 4 rear |
| `S_Cave_Fireball` | New | Fireball flight whoosh |
| `S_Bomb_Boom` | Existing | Fireball landing |
| `S_Cave_Coin` | New | Pickup: a chink, higher for goblets and gems |
| `S_Cave_Bank` | New | Banking: a cascade of coins, longer for more gold |
| `S_Cave_Clatter` | New | Loot knocked loose or scattered |
| `S_Cave_Drip` | New, 20 s loop | Ambient: water drips and a far draught |
| `S_Music_Cave`, `S_Music_CaveIntense` | New, 38 s loops | Music: tiptoe pizzicato; intense from 68 s |
| Bumps, jump, boost, countdown, win | Existing | |

The dragon's sounds play from its head, attenuated so the whole cave hears them. The heartbeat and the eye-open sting also play quietly on every player's own screen, unattenuated. Synthesise with `Tools/audio/make_cave_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**Richard judges the fun and the balance by playing** (25 December 2026). Scripts only check that the rules work. Don't run bot rounds, models or player-count sweeps for balance.

**What has to be true:**

1. When the eye opens, everybody reacts, and it's the best four seconds of the round.
2. A scorched player knew the fireball was for them, and knew why.
3. Players ram each other on purpose while the eye is open, and the leader most of all.
4. Greed is a choice: some runs bank one piece fast, others wait for three.

**Questions after Richard's rounds:**

- Was the dragon the fun, or just an interruption to collecting? If it's an interruption, this is Cookie Run again.
- Did you ever sit out because you were ahead? Did anybody make you regret it?
- Was the fireball too easy to dodge?
- With the eye open, could you do anything about being rammed?

**What to read in the fun log of those rounds:**

| Measure | Healthy | Unhealthy |
|---|---|---|
| Eyes per round | 4 to 6 | Under 3: raise `GrabNoise`. Over 8: the dragon is the only thing happening |
| Eyes that shut with no wake | 10% to 40% | 0: nobody can stay quiet, shorten `EyeOpenFor`. Over 60%: nobody hunts |
| Wakes caused by a ram | 40% to 80% | Under 20%: ramming is too hard, raise `RamWindow` |
| Fireballs that hit their target | 30% to 60% | Under 20%: too easy to dodge |
| Average pieces carried when banking | 1.5 to 2.5 | Always 3 or always 1: the choice is gone |
| Leader with 20 s left still wins | Under 60% of rounds | Over 75% |

**Lazy play that must lose:** standing still, ramming all round without collecting, and sitting full in the gem zone.

**Kill criteria:** after two rounds of tuning, either Richard finds the dragon an interruption, or players can't say who the fireball is for. Then drop the game.

**Script scenario:** `Tools/mp_test/sleeper_round.py`, host and one client, at 0 and once at 150 ms.

1. Move the host's ball onto the hoard and give it three pieces; put the client 600 away.
2. The client boosts without touching anybody: `Noise` doesn't rise.
3. The client boost-rams the host: `Noise` rises by `RamNoise` x `NoiseScale`, the host drops its cheapest piece, and the same piece exists on both machines.
4. Raise `Noise` to 99 (a dev action, `OPEN THE EYE`, in the dev menu's `Run`) and have the client take a coin. The eye opens on both machines, and noise in the first second does nothing.
5. After the grace: the client takes a coin and gets the fireball. Again, with the client ramming the host: the host gets it. Again with nobody doing anything: the eye shuts and the meter is 0.
6. A ball that keeps rolling straight is hit; one that turns 0.3 s after the lock isn't.
7. Roll the client onto a loose piece and into a bank; check the score on both machines.
8. Carried loot is lost at the sweep, and the eye stays shut in the last 5 s.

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
  as a flattened sphere, stalagmites as cones, tunnels as cube arches against the wall), with invisible walls,
  BP_ArenaExtension for the south tunnel and 12 spawn markers, from a rerunnable
  Tools/light_sleeper_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_LS_GS, BP_LS_PC,
  BP_LS_Ball, BP_LS_Piece and BP_LS_Fireball (it draws its own landing ring; BP_Telegraph was never built). Make
  BP_LS_Dragon from six cube and cylinder parts on pivots, posed by timelines from DragonStage as in the pose
  table, so the tells can be judged before any art.
- Reuse the fun log and head-count scaling, and copy Red Rag Rodeo's boosted touches. Add an OPEN THE EYE row to
  the dev menu.
- Turn on the shared HUD frame and fill it from FeedHud. Put the help text in Tools/help_text.py. Use placeholder
  engine sounds for the snore, growl, eye and heartbeat so the stages can be heard.
- Fill DA_MG_LightSleeper but leave it disabled until Richard has played it.
Check by script that each rule works on host and one client. Don't run balance rounds: Richard playtests. Save
as you go. Restart the editor before trusting a play test after editing graphs by script. Then stop and tell me
how to play it. Don't start art.
```

**Stage 2: network**

```
Network-test Light Sleeper (docs/minigames/light-sleeper.md, Networking and Fun test sections). Write
Tools/mp_test/sleeper_round.py as the spec describes and run it on host and one client at 0 and 150 ms of lag. Check
every pickup, ram, wake, blast and bank from the client side as well as the host, and that the dragon's
stage and head direction agree on every machine. Fix what fails, then record results and lessons in the spec
and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Finish the Light Sleeper screen from the UI section of docs/minigames/light-sleeper.md. Use the shared HUD frame
through FeedHud, with no new HUD widget. Make the target ring, the bank arrow, the pops and the numbers over
balls. Check it by screenshot on host and client at 8 balls, with the dragon at every stage, and show me.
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
them: one sound per dragon stage from the dragon's head, the eye and heartbeat also on each player's own
screen, pickups, banking, clatter and the intense music from 12 s left. Tell me which ones I need to listen to,
and play me the stage sounds in order so I can check each stage is told apart by ear alone.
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
- [ ] Grey-box playable with a cube dragon showing every stage; shared pieces reused
- [ ] Rules work by script on host and client
- [ ] Richard has played the grey-box and wants another go
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with a client at 150 ms; jumps from rams and blasts measured
- [ ] HUD frame filled; target ring, bank arrow and pops built
- [ ] Art reviewed in the gallery; dragon parts turn on their pivots; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; every stage told apart by ear
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should it build up? For example, the eye could stay open a second longer each time. One clear step at a time, never a barrage.
- Is the dragon enough to lift it above a collecting game? Only playing will tell.
- Should a scorched ball keep one piece, so a blast stings without wiping a 3-piece run? Only if players stop carrying three.
- Does the head turning to a target behind the dragon (west or east of the coil) look wrong? The yaw is limited to 60 degrees; past that it fires without facing.

## Playtest notes

None yet.
