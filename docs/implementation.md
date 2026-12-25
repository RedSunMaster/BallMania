# What is implemented

First written on 15 December 2026 from an export of every Blueprint graph, and updated as features were added. Blueprints change faster than this page: recheck a graph before relying on what it says here.

## Summary

- Offline, one player: rolling, camera, jump, boost, bounce, cookie pickup logic, crumbling floor logic.
- **Online:** joining players get a ball, and movement, bouncing, jump and boost work (tested in Play In Editor, listen server with two clients, 60 ms simulated lag each way, on all three maps). The minigames replicate their match state.
- Split screen: set `localPlayers` on the game mode (default 1). Only applies offline; not tested above 1.
- Minigames: Cookie Crumble, Sumo, Hot Bomb, Pins vs Balls, Zombie Tag, Lightning Rod, High and Dry, Rock Paper Stampede, Mole in One, Shade Parade, Meltdown and Up and Away run on a shared framework with free play, showdowns and the board game. Cookie Run was deleted and Cookie Dash disabled on 21 December 2026. See [minigame-framework.md](minigame-framework.md); games after Zombie Tag are documented in [minigames/](minigames/README.md).
- Lobby: players roll around, ready up and the host picks the games, then everyone returns after the match. Steam join codes and invites are written but untested. See [lobby.md](lobby.md).
- Customise (17 December 2026): main and trim colours, 12 patterns and 11 hats, chosen at the lobby's customise station, saved on the player's computer and worn in every game; hats lean with speed. 24 December 2026, tested by script only: 28 patterns, 38 hats (14 with moving parts), 16 faces, 16 face extras and 13 boost trails, on six tabs. 25 December 2026: 40 colours, all as main or trim. See [customise.md](customise.md).
- UI: main menu, pause menu, lobby, the minigame in-round display, live scoreboard and floating player names (see [Screens and cameras](#screens-and-cameras)).

## Framework

All under `Content/BallMania/Core/`.

| Game mode | Controller | Game State | Player State | Map |
|---|---|---|---|---|
| `BP_Base_GM` | `BP_PlayerController_Base` | engine default | engine default | Playground |
| `BP_Minigame_GM` (child of `BP_Base_GM`) | `BP_Minigame_PC` | `BP_Minigame_GS` | `BP_Minigame_PS` | none |
| `BP_CookieCrumble_GM` | `..._PC` | `..._GS` | `..._PS` | CookieCrumble |
| `BP_Sumo_GM` | `..._PC` | `..._GS` | `BP_Minigame_PS` | Sumo |

The Crumble and Sumo classes are children of the minigame ones (`BP_MG_CookieRun_*` was deleted on 21 December 2026).

The game modes use `BP_Character` as Default Pawn Class, so the engine spawns a ball for every player that joins. `BP_Base_GM` also adds split screen players and prints the winner on `gameEnded`.

## Character and controls

- `BP_Character`: capsule radius and half height 25, camera boom 400, Character Movement (max speed 1000, jump 700, air control 1.0, walkable floor angle 55, step height 45). Tick rotates the ball mesh, adds a downhill push on slopes and runs the [ball effects](#ball-effects-22-december-2026).
- Bounce (rewritten 15 December 2026): on capsule **Hit**, the server alone resolves each pair once (0.2 s cooldown). It uses both balls' velocity from before the collision (`LastVelocity`), pushes them apart along the line between centres and keeps sideways speed, then multicasts the launch. Balls can't step up onto each other.
  - `bounceRestitution` 1.6: bounciness
  - `bounceBackPower` 300: minimum kick for gentle touches
  - `maxBounceSpeed` 2000: maximum kick
  - `bounceLift` 200: upward pop
  - Aggressor advantage: whoever is driving harder into the other is pushed back less, so players can bully each other. It scales in proportion to the difference in closing speed; an equal clash stays even. `initiatorKnockback` 0.3 and `victimKnockback` 1.35 are the multipliers when only one ball is driving in (1.0 and 1.0 turns it off)
  - Character Movement `Air Control` (1.0) sets how much a player can steer against a bounce
  - Impact feedback, deliberately subtle, no sound yet:
    - One `Effects/Bounce/BP_ImpactBurst` per collision, spawned by the server at the contact point and replicated: a single camera-facing quad with a procedural material (`M_ImpactSprite`) drawing one thin force arc with tapered ends.
    - `Force` (0 to 1, from closing speed 150 to 1150) sets size, thickness, opacity, duration (0.14 to 0.24 s) and tint (gold to orange with a white core).
    - The arc sits on the side the victim is knocked toward (both sides for an even clash, `OneSided` 0). Seen from directly behind the hit it reads as a full ring.
    - Each ball also pops slightly in size (`bouncePop` 0.18), more for the one launched harder.
  - The ball mesh has no collision; only the capsule collides.
- `BP_PlayerController_Base` handles input. Picks up the character whenever it is possessed or replaced and sets max speed (`maxRollSpeed` 1000, Crumble 500). A game can also set the jump there: `JumpZ` (0 keeps the ball's 700) and `AirControlOverride` (below 0 keeps 1.0). A child controller with its own `IA_Move` handler sets `bCustomMove`, because the parent's handler runs as well.
- Boost: disabled in Crumble. `DoBoost` calls `Server_Boost` (reliable, run on server), which enforces the cooldown and speed cap; a joining player also launches locally straight away so it feels instant. Current speed and cooldown are under "Second playtest fixes" below, and the per-game settings under [One boost for every game](#one-boost-for-every-game-17-december-2026).
- **Speed feel** (16 December 2026), all in `BP_Character.UpdateSpeedFeel`, run from Tick on every machine:
  - `SpeedFeel` (0 to 1) follows speed from `SpeedFeelStart` 400 to `SpeedFeelFull` 1300, counting half the vertical speed so falls count too. At 750 it is about 0.4.
  - Field of view is `BaseFOV` 90 + `SpeedFOV` 10 x `SpeedFeel` + `BoostFOV` 12 x `BoostFX`.
  - Speed lines: `Effects/Speed/M_SpeedLines`, a post-process material (after tonemapping, one Custom node) added to `FollowCamera` as a blendable at BeginPlay, so each split-screen view has its own. `Intensity` = `SpeedFeel` + 0.9 x `BoostFX`: a few faint streaks at the edges at cruising speed, a full burst on boost. Since 22 December 2026 the lines run outward from the point the ball is heading for (`Flow`, from `FxFlow`). `LineCount`, `MaxOpacity` and `Tint` are parameters.
  - Camera boom lag is on (speed 10, at most 150), so the ball surges ahead of the camera when it speeds up.
  - Boost (`PlayBoostFX`): `BoostFX` jumps to 1 and fades (rate 2.5), the ball pops in size (`BounceSquash` 0.7), `S_Boost` whooshes, and wind streaks trail behind it (see [Ball effects](#ball-effects-22-december-2026)). The ghost copies are gone; `BP_BoostGhost` is unused.
  - Networking: `Server_Boost` calls `Boost_Multicast` (reliable) so everyone sees and hears a boost; the joining player's machine already played it from `DoBoost` and skips the multicast.
  - Sumo's dash used to override `DoBoost` with its own `DashFx`; since 17 December 2026 it uses the shared boost and gets the same burst and sound.
  - `S_Boost` is synthesised by `Tools/audio/make_boost_whoosh.py` (filtered noise sweep with a low thump).
  - Tested by script in `Race_Gumdrop` (screenshots at cruise and boost). **Not played by hand**, not tested online or in split screen, and the sound is unjudged.

### Ball effects (22 December 2026)

Tested by script only: host and one client, no lag, in all eleven enabled games (Up and Away with three players). Not hand-played. Captures in `Saved/BallFX/shots`. Every ball in every game inherits these from `BP_Character`. Nothing goes over the network: each machine works them out from the ball it sees. Built by `Tools/ball_fx.py` (materials, `Effects/Ball/`), then `Tools/ball_fx_wire.py` (`BP_Character`); both can be run again.

- **Dust** (`FxDust`): toon puffs above 420 cm/s, bigger with speed and closer together on a boost. They break up instead of fading. `M_BallPuff` takes its colour from the lit floor on screen, read 38 cm nearer the camera than the puff so the ball can't be sampled.
- **Jump and landing** (`FxRing`): six puffs pushed outward; a landing counts from 420 cm/s of fall and grows up to 1,400.
- **Puff pool** (`BP_BallFX`): one actor per machine with 160 instanced cards, spawned by the first ball. `Puff(Where, Drift, Size, Life)` reuses the oldest; the material moves and draws it. Any game can call it.
- **Wind streaks** (`FxStreaks`, `StreakCard`, `M_BoostStreaks`): nine lines in the ball's colour along its own velocity, on a boost or when knocked past about `SpeedFeel` 0.78. The card ignores depth and the shader tests each line against the scene's depth, so ball, hat and floor cover it properly.
- **Confetti** (`M_Confetti`): strips flutter, fall slower when flat, and have a light and a dark side.
- **Cost:** about 0.6 to 0.7 ms a frame more in two-window PIE with roughly 12 boosting balls' worth of puffs, script calls included.
- **Own effect in one game:** a game can swap the shared dust for its own by overriding `FxDust` on its ball and leaving out the call to the parent (`BP_DR_Ball` does, for foam).
- **Switched off, not deleted:** `NS_Rolling` and the `RollingDirt` component (`BP_Lobby_PC` refers to it).
- **Lesson:** mixing a floor colour toward white washes out dark floors; multiply it instead.

### Minigame effects (22 December 2026)

Tested by script only: host and one or two clients, no lag. Not hand-played, not in showdowns or on the board. Captures in `Saved/GameFX`. Built by `Tools/game_fx.py` (materials and `BP_Splash`, in `Effects/Burst/`), then `Tools/game_fx_wire.py` (the games); photographed by `Tools/mp_test/game_fx.py`. Each effect is one camera-facing card drawn live in the shader; bursts and the dust devil are tested against the scene's depth per pixel, so floors and balls cover them.

- **Explosion** (`M_ToonBlast`): Hot Bomb's `BP_BombBlast`. Fire that cools into smoke, sparks, a star flash and a ground shockwave. Still the host's replicated actor.
- **Splash** (`M_ToonSplash`): a liquid crown with drops, a jet and ripples. **Only for real liquid** (Richard, 22 December 2026, after slime, paint and lava versions didn't fit their games). Spawn `BP_Splash` on each machine and call `Go(Tint, Size, Glow)`. Used for the Cookie Crumble finale (`BP_MilkSplash`), balls falling in the sea or milk (`BP_Character.SplashTint`, in `ReceiveEndPlay`), Sumo's falling ring pieces and High and Dry's swept balls.
- **One-game bursts:** the same `BP_Splash` actor with another material set on its `Card` before `Go`.
  - Zombie Tag's bite: `M_ZombieBite`, jaws that snap shut on the bitten ball, then thin mist. Size is the ball's radius; primitive data 7 is the floor below it.
  - Rock Paper Stampede's type change: `M_PaperScraps`, torn paper in the new type's colour.
  - Meltdown's sink: `M_FireJet`, fire coughed up out of the hole. The returning coal kicks up a ring of the balls' own dust (`BP_BallFX.Puff`) where it lands.
- **Flame** (`M_ToonFlame`): Up and Away's burner and the trail behind Meltdown's coal. Points along the component's Z axis.
- **Dust devil** (`M_ToonTwister`): Shade Parade. Reads its size and spin from the component, which `BP_SP_Devil` already animates.
- **Left as they were** because they looked good: Cookie Crumble's cracks and crumbs, Shade Parade's fire, Mole in One's burst and ring, Sumo's warning blink.
- **Cost:** Sumo frames in the editor took 9.7 ms idle and 10.0 ms with six splashes (three windows).
- **Lessons:** the parasols' shade patches are translucent and drew over the twister until it had a higher translucency sort priority. `half` is a type name in HLSL, so it can't name a variable.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move | WASD | Left stick |
| Look | Mouse | Right stick |
| Jump | Space | Bottom face button |
| Boost | Left Shift | Right face button |

Camera zoom from the design document is not implemented.

## Hot Bomb

**HUD frame (23 December 2026, tested by script only):** the game has its own controller, `BP_HotCookie_PC`. The meter shows how hot the bomb looks (replicated `Intensity`) and stays full for the last, random part of the fuse, so the time it blows is never given away. BOMB on the holder's row, PASS THE BOMB! held while you have it, WASHED UP! for a swim, "X BLEW UP" and then the new holder in the feed (0.4 s later, so they read in order).

The HUD checks for Hot Bomb, Sumo, Cookie Crumble and Zombie Tag are in `Tools/hud/games/elim_checks.py`: every event once, two Sumo rounds, 150 ms lag, leaving, a showdown and the board.

Added 15 December 2026 as Hot Cookie, renamed and rethemed on 16 December. One ball carries a bomb. Bump another ball to pass it on; whoever holds it when it blows is out. Last ball standing wins. Everything is in `Minigames/HotCookie`; the definition is `DA_MG_HotCookie`. Made with `new_minigame` (Elimination module) on the template map, and is being rethemed as a pirate dock bomb. Stage one (16 December 2026) is the arena: a 14 x 24 m sand beach with a T-shaped plank pier running out from it, crates, barrels, two masts and rope rails, sharing Sumo's sea and sky. Both beach and pier are play area; the sea is just below the planks (z 1880), so `BP_BreakawayEliminationZone` is raised in this map (actor z 1415). A log fence and grass bank close the back of the beach. Solid lookouts with ramps (`SM_Dock_Block`, `SM_Dock_Ramp`) give height. The wide end of the pier only exists with `MinPlayers` (5) or more: its actors are tagged `Extension` and `Minigames/Core/BP_ArenaExtension` hides them otherwise. The host decides between rounds and replicates it (`bOpen`); the Blueprint works in any minigame map.  `HotCookie.umap` was overwritten by a Race course by mistake on 15 December 2026 and re-copied from `Minigames/Template/Template`; its game mode is set to `BP_MG_HotCookie_GM` and it is in `MapsToCook`. Re-tested in Play In Editor after the restore: lit a ball, popped it, reset the fuse to 9 s.

- **Rules (host only, `BP_MG_HotCookie_GM`):** `StartRound` lights a random live ball (`PickHot`). `FuseTick` (0.1 s timer) counts `FuseLeft` down and calls `Explode` at zero. `Explode` calls `EliminatePlayer`; the override notes whether the ball was hot, runs the parent, then lights someone else.
- **Nobody reaches the sea:** invisible walls (`Dock/SeaWalls`, 800 high, block balls only, so the camera passes through) run along the beach front and sides and both sides of the pier. The fence and bank close the back. The pier end is walled only while the end deck is hidden (`NoExtensionWall` tag), and the end deck's own edges only while it is shown (`ExtensionWall`). Rope rails (`PierRail_*`) mark the inner pier's edges. Letting fallen balls wash up near the middle (16 December) was exploitable, so the walls replaced it; the wash-up stays only as a fallback if a ball ever gets past them. Tested by launching a ball hard at every edge, including straight up beside the pier.
- **Passing:** `BP_HotCookie_Ball.ModifyLaunch` (called on both balls of every bump) calls `TryPass`. A hot ball bumping a cold one hands over the fuse; the fuse time carries on rather than resetting. `PassCooldown` (0.8 s) stops it passing straight back, since the bump calls both balls.
- **Fuse:** two parts. The ticking ramps up over `RampTime` (0.7 times a base that starts at `FuseStart`, 10 s, and drops by `FuseStep`, 1 s, per explosion down to `FuseMin`, 5 s), then stays flat out for a random 1 to 7 s before the bomb goes off. The ramp is readable; the last stretch is not. Passing the bomb does not reset it.
- **Ticking:** the host counts beats (`Beat`, replicated on the holder), from one a second to five a second. Each beat plays `Audio/S_Bomb_Tick` (tick and tock by pitch, quieter for other players), swells the bomb, and flashes it and the holder red. Flat out (`Panic`, replicated on the holder) the ticks go higher, the bomb rattles and stays red, and the spark grows.
- **Explosion:** the host spawns `BP_BombBlast` (replicated, gone after 1.6 s): fire, smoke, sparks and a shockwave ring drawn live on one card (see [Minigame effects](#minigame-effects-22-december-2026)), a light flash, a camera shake (`BP_BombShake`) and `S_Bomb_Boom`. It is visual only; nobody is knocked back.
- **Finale:** when two or fewer are alive, the blast decides the game and `StartFinale` runs instead: balls freeze, the ticking stops, and every screen swoops in on the holder with widescreen bars. After 1.4 s it blows in slow motion (`BP_BombBlast.Slow`) while the camera pulls back; 2.4 s later the holder is eliminated and the winner shot starts.
- **Look:** the holder *is* the bomb: while `Hot`, the ball mesh hides and `BombMesh` (scale 1.1, dark, tinted 30% toward the ball's colour) and `SparkMesh` (`Tools/blender/assets/bomb.py`) take its place. Everyone else is `ColdScale` (1.3x) bigger, so the holder has bigger targets; the size eases over in `HotVisual`. The holder moves 1.2x faster. Callouts: "RED HAS THE BOMB!", "BLUE BLEW UP!". The folder, Blueprints and definition asset keep the old Hot Cookie name.
- **Bomb motion** (v1.5 fixes): a bomb has a top, so it can't spin like a ball, and it used to slide along upright and facing one way. `HotVisual` now turns it to face its heading, leans it up to 24 degrees into the run and rocks it up to 13 degrees side to side, faster with speed (`BombRot`, `RockPhase`; all scaled by speed over 700 and eased). Each machine works it out from the ball's velocity, so nothing is replicated. Seen in one capture only; whether it reads well in motion needs a look by hand.
- **Tested:** in Play In Editor, by script, solo (lit, counted down, popped, ended, next round) and with a listen server plus one client (a forced bump passed the fuse). **Not played by hand.** The bomb, ticking, two-part fuse and explosion were tested on 16 December with a listen server and one client. The sounds have not been checked by ear.

## Zombie Tag

Added 17 December 2026 from the [Zombie Tag card](roadmap.md). Everyone starts alive in a fenced graveyard at night. AI zombie balls rise from the mounds in the middle and chase the living; a touch infects. An infected player isn't out: they turn green and hunt too. Survive to the time limit to win. Everything is in `Minigames/ZombieTag`; the definition is `DA_MG_ZombieTag`. Made with `new_minigame` (Timer module, 120 s). The map is built by `Tools/zombietag_build.py` and can be rebuilt by running it again.

- **Rules (host only, `BP_MG_ZombieTag_GM`):** `StartRound` spawns the AI zombies on the actors tagged `ZombieGrave` (`SmallBots` 2, or `LargeBots` 3 with `LargeFrom` 7 or more players) and starts `TagTick` (0.05 s). `TagTick` infects any living ball within `TagRange` (75) of a moving zombie. Touch is a distance check on the host, not a hit event, so a tag never depends on which machine saw the bump. `Infect` freezes the victim for `TurnSeconds` (1.5), then they play on as a zombie.
- **Nobody is eliminated.** `isPlayerAlive` stays true for the infected, so the shared HUD never says "is out". The replicated `bZombie` on `BP_ZT_Ball` is the state; the game mode keeps the order of infection (`Order`, `BiteTimes`).
- **21 December 2026 changes** (Richard's hand playtest, tested by script only; details in [zombie-tag.md](minigames/zombie-tag.md#playtest-notes)): the round ends when one survivor is left (two or more players at the start) or none; a horde adds an AI zombie every 30 s (`HordeEvery`, up to `HordeMax` 4); everyone gets an overhead follow camera with screen-relative controls (`BP_ZT_PC.FitCamera`, view mode 6, plot size from the new `BP_ZT_GS.PlotHalf`); ground rings mark survivors, zombies and your own ball (`BP_ZT_Ball.Marker`).
- **Ending:** the Timer module ends the round at zero; if one survivor (with two or more players) or nobody is left first, `StartFinale` holds every screen on the last bite for 2.4 s and shouts the survivor's colour or "NOBODY SURVIVED!". `Rank` gives every survivor 1st ("Survived") and ranks the infected below them, last infected highest ("Infected at 18 s"). With nobody left alive, the last infected is 1st. One survivor gets the usual winner shot; otherwise nobody is lifted out (`DeclareWinner` override) and the results title is "SURVIVORS WIN!" or "THE DEAD WIN!" (the game state's `WinnerName`, which `WBP_MinigameHUD` now shows as the title when there is no winner ball).
- **Movement:** no jump and no boost (`BP_ZT_PC`). Each ball has a replicated `Speed` that every machine applies to its top speed each tick: the living 520, player zombies 560 (`ZombieSpeed`), AI zombies from 400 rising to 540 over 100 s (`BotSpeedStart`, `BotSpeedEnd`, `BotRampSeconds`). All first guesses.
- **Push, not bump:** `BP_ZT_Ball.ModifyLaunch` replaces the bounce with the average of the two balls' velocities and no lift, so a ball shoves another along instead of knocking it away.
- **AI zombies** are the same ball with no controller (`bBot`, Run Physics with No Controller), steered on the host in `Chase`: nearest living ball, with a bonus for the one it is already chasing and a penalty for one another AI zombie is chasing, so they split up. A line trace ahead slides them along gravestones and fences; a zombie that still stops for over half a second sidesteps.
- **Arena:** two fence rings on `SM_Grave_Ground`. The small plot (24 m) is for 1 to 6 players; with 7 or more `BP_ArenaExtension` hides it and its walls, leaving the large plot (40 m). The visible fences have no collision; one tall invisible wall a side does the blocking and ignores the camera. `BP_ArenaExtension` gained a `NoExtension` tag (shown and solid only while the extension is closed), used for the inner fence and for the gravestones standing between the two fences in a small game.
- **Gravestones move every round:** `BuildGraves` spawns replicated `BP_ZT_Grave` actors (five kinds, `Variant`) in random spots, clear of the middle, the start markers, the lanterns (tag `GraveClear`) and each other: 14 asked for on the small plot (about 12 fit), 34 on the large. They are laid out again when the lobby closes, once the player count is known.
- **Look:** night lighting (blue moon, fog, dark sky material `M_ZT_NightSky`, the cel shading kept), lanterns with warm point lights, a green glow in the middle. Zombies turn green with a green point light (`ZombieLook`, worked out on each machine from `bZombie`).
- **HUD:** the shared HUD shows the seconds left; `WBP_ZT_HUD` adds the player's role and the number of survivors, counted on each machine from the balls it can see.
- **Sound:** `S_Music_Graveyard` and `S_Music_GraveyardIntense` (38 s loops) replace the music in this game, and `S_Zombie_Bite` plays when a ball turns. All three are synthesised by `Tools/audio/make_zombie_audio.py` and **have not been heard by anyone**.
- **Tested** on 17 December 2026 in Play In Editor, by script, with a listen server and one client: zombies rising and chasing, a bite, the host as a zombie catching the client, all three endings (nobody left, one survivor, time up), ranking and results on both machines, gravestones the same on both machines and different each round, the next round in free play, the large plot with its threshold lowered to 2 for the test, a solo round, and a showdown game (travelled in with `servertravel` after `BeginMatch`; it paid 10 and 7 cookies and travelled on). **Not played by hand, and never with more than two players.** Not tested: 7 real players, a player leaving mid-round, split screen, picking it from the lobby menu.

## Cookie Dash (maps deleted and disabled 21 December 2026)

> **Maps deleted and disabled 21 December 2026:** Richard found the Cookie Dash courses not fun ("delete the maps also, they were not fun and will not be used"). Every map (`Minigames/Race/Race.umap`, `Minigames/Race/Courses/*` and the per-course hill meshes under `Courses/Meshes/`) was deleted. The race Blueprints (`BP_MG_Race_GM`, `BP_MG_Race_PC`, `BP_Race_PS`, `BP_MGModule_Course`, `BP_CourseRules`, `BP_Race_Checkpoint`, `BP_Race_Hazard`, `BP_Race_CrumbleStone`), `MI_Race_*` materials and `DA_MG_Race` remain on disk for a later rework, with `DA_MG_Race` disabled (`Enabled` off, `MapPath` and `AltMaps` cleared) so it is not offered anywhere. The course generator scripts (`Tools/race_kit_gen.py`, `race_course_gen.py`, `race_kit_course.py`, `race_wire_kit.py`) remain on disk, though the courses they built are gone. Keep the playtest lessons below and in [level-design.md](level-design.md#races-what-cookie-dash-taught-us).

Added 15 December 2026. Race to the finish line. The kept Blueprints and materials are in `Minigames/Race`; the disabled definition is `DA_MG_Race`.

- **Course:** about 25,000 units, rising and falling: a jumping staircase, a two-tier cake with spinners, crumbling cookie stones stepping down, climbing beams with sliding pushers, two bounce pads up to the top, a downhill hammer bridge, then a slide and a leap to the finish.
- **Rules:** falling into the milk puts you back at your last checkpoint. The first ball to finish starts a 20 s countdown (`FinishWindow`, was 30); anyone still racing is placed by checkpoint, then distance to the next one. The race is capped at 120 s (Timer module, was 180).
- **Slipstream** (16 December 2026): rolling close behind another ball (100 to 900 units ahead along your direction of travel, within 160 to the side, and at over 400 speed) charges `Draft` from 0 to 1 in about 1.2 s and raises your top speed by up to 20% (`DraftBonus`). It drains in about 0.7 s once you pull out. It is `UpdateDraft` on `BP_PlayerController_Base`, switched on by `bCanDraft` (only `BP_MG_Race_PC` has it on), and gives way to the boost while that runs. The host and the owning machine each work it out from the balls' positions; a two-player test read the same charge and top speed on both. The HUD shows a SLIPSTREAM bar above the boost bar while it is charged.
- **Downhill momentum** (16 December 2026): before this a ball rolled down a slope no faster than on the flat, because CharacterMovement caps speed at `MaxWalkSpeed`. With `bSlopeSpeed` on (only `BP_MG_Race_PC`), `UpdateDraft` reads the floor normal while rolling on the ground at over 300 and builds `Momentum` (0 to 1) from how steeply the road falls along your direction of travel. It rises quickly downhill and fades over about 1.2 s, so you carry some speed into the next rise. Top speed is `maxRollSpeed * (1 + DraftBonus*Draft + SlopeBonus*Momentum)`, with `SlopeBonus` 0.35. On Sunrise's humps, holding forward went from about 750 at most downhill to about 920, and uphill held about 760 to 820.
- **Fork lanes** (16 December 2026): each fork is now a narrow 4 m lane straight on, under three hammers a third of a period apart with a 300 hop, or a wide hills loop about 40% longer (about 4 s). Richard's point: with plain gaps nobody had a reason to take the long way, because competent players don't miss jumps. A hammer covers the whole lane, so it has to be timed, and a bump there can knock you into the milk. The hills loop pays back with downhill momentum. In `race_kit_gen.py` (`k_fork`, lane kind `gauntlet`) and `race_kit_course.py` (`KitBuilder.fork`). Not played by hand.
- **Live places** (16 December 2026): the Course module's `LiveRank` runs every 0.25 s while racing and sets everyone's `Placement` with the same rule as the final result (finishers in order, then gate, then distance to the next gate). It sets `bRankByPlace` on the game state, so `WBP_ScoreHUD` lists the board in place order under PLACES, shows your place big at the bottom left ("2ND", "OF 6"), and pops "UP TO 2ND!" or "DOWN TO 3RD" when it changes. A new place only shows once it has held for 0.5 s, so two balls side by side don't flicker it. The end-of-race ranking in `ModuleEnded` still sets the final placements.
- **Why** (16 December 2026): Richard found the races boring, with no competition. Players spread out within seconds and raced alone, the winner was clear early, and the courses were long. Slipstream rewards chasing and bumps, live places show who you're racing, and the courses were cut to two or three sections ending on a wide section where places can still change (see [art-kit.md](art-kit.md#the-generated-courses-on-the-kit-16-dec-2026)). None of it has been played by hand yet.
- **Checkpoints:** `BP_Race_Checkpoint`, ordered by `Index` (0 is the start), one with `bFinish`. Balls are placed behind a gate, so leave about 450 units of level floor before each one.
- **Hazards:** `BP_Race_Hazard` spins (`SpinRate`), swings (`SwingDegrees`) or slides (`SlideOffset`, `Period`, `Phase`). Its pose comes from the server clock, so it needs no replication; the host alone knocks balls (`KnockSpeed`, `KnockLift`).
- **Stones:** `BP_Race_CrumbleStone` grows a `BP_BreakawayFloor` piece back `Reform` (4 s) after it falls.
- **Controls:** move, jump and boost (`maxRollSpeed` 750, `BoostPower` 2.2).

The map was laid out by script, so it can be edited by hand. Tested in Play In Editor by a scripted ball and, with a listen server and one client, the finish countdown and results. Richard has played it. Not tried: lag, more than two players, split screen.

## Pins vs Balls

Added 16 December 2026, replacing Bowling in the menu. Half the players are bowling balls and half are pins, and they swap over four runs of 20 s. Everything is in `Minigames/PinsVsBalls`; the definition is `DA_MG_PinsVsBalls`. It reuses Bowling's meshes and materials from the art kit (`SM_Bowling_*`, `MI_Kit_Bowl_*`). The spectator balls in the level's `NPCs` folder are `BP_PvB_NPC` (Bowling's `BP_Bowl_NPC`, moved): scenery only, with no collision or networking. `Kind` 0 idles, 1 cheers, 2 bowls on a neighbouring lane; `Colour` and `Phase` vary each one.

- **One pawn for both roles:** `BP_PvB_Character` (child of `BP_Character`) wears the ball or the pin mesh from its replicated `Kind` (0 ball, 1 pin); a standing pin's capsule is 66 high. `BP_PvB_PC` sets the top speed by role (`BallSpeed` 1400 for a ball, raised from 1150 on 18 December 2026 when Richard found balls too slow; 580 for a pin).
- **Controls during a run** (reworked 18 December 2026 after Richard's playtest): nobody jumps or boosts (`RoleTick` keeps `bCanJump` and `bCanBoost` off; both are off on the class defaults too). A ball rolls forward by itself and only weaves. A pin walks anywhere on its end of the lane with the camera-relative keys (it used to be held on its spot, which snapped it back every frame and looked jumpy). It can't come up the lane past the **pin line** at x 7000 (`PinLine_Wall`, a hidden cube that blocks only Pawn, with the red `PinLine_Paint` on the lane), and it can walk into a gutter or off the end, which puts it out. A knocked pin ignores input and falls with real physics (below).
- **Physics topple** (18 December 2026, Richard asked for a more natural fall): `Knock` no longer launches the capsule. It stores the push in `KnockPush`, and on the host `PosePin` turns `PinMesh` into a rigid body (profile PhysicsActor, ignoring Pawn, Vehicle and Camera, so it lands on the lane, gutters and walls and clatters off other fallen pins but not off characters). It starts with the push as velocity and a tumble of `TumbleSpin` (480°/s) about the axis across the push, plus up to `TumbleWobble` (150°/s) at random. While down, the capsule has no collision and no movement (`DisableMovement` every frame, because `BP_Character.ApplyFrozen` turns movement back on for anything not `Frozen`). On the host it follows the rigid body, so the camera, name tag and referee use it. The host sends the body's transform in the replicated `PinTf`, and clients ease their pin and capsule to it (`PinInterp` 18). They stayed within 30 units in flight and 2 units at rest. When the pin is stood up for the next run, the model is reattached to the capsule and the character walks again. It replaced a fixed 720°/s end-over-end spin that snapped to lying flat after 0.9 s. A ball passes through a lying pin's capsule but kicks the pin itself (`KickDown`, host only, from `Referee`): a ball moving over 250 that comes within `KickReach` (80) plus its radius of a lying pin sends the rigid body on at `KickPower` (1.1) times the ball's speed, plus 300 outward and 250 up, with a random spin. The kick doesn't fire again while the pin is already moving away fast enough. It resets the pin's `DownAt` and credits the ball's player, so a kicked pin flying into a standing pin knocks it down for that ball. By script, a ball at 1400 sent a lying pin on at about 1850.
- **Weaving** (v1.5 fixes, redone 18 December 2026): steering used to come out of the forward roll, so a weaving ball slowed down. `RoleTick` adds one movement input of (1, 0.88 x `SideInput`) scaled by 0.7071, and a ball's `MaxWalkSpeed` is `BallSpeed` x 1.4142. Movement takes the top speed as the max times the input's length, so the forward part is always `BallSpeed` and the side part tops out at 0.88 of it. By script: 1400 straight; with A and D held in turn every 0.45 s it held 1200 to 1290 forward (friction on each turn) and went back to 1400 when straight. The v1.5 version raised `MaxWalkSpeed` each frame from the ball's current velocity, which the host and the client never agree on exactly, so the host kept correcting client balls (see below).
- **Spamming left and right** (18 December 2026): Richard found a ball could stop dead. `IA_Move` now only stores the sideways amount (`SideInput`) and `RoleTick` adds one movement input of (1, `SideInput`) in the same frame, instead of two separate inputs from two places. By script on a client, alternating A and D every 0.05 s at full speed kept 1150 forward the whole way. The old stop wasn't reproduced by script, so check it by hand.
- **Balls pass through balls** (18 December 2026): a ball's capsule is object type Vehicle and ignores Vehicle; a pin's is Pawn and blocks Vehicle (`Dress`, switched when `Kind` changes, tracked by `CollKind`). Two balls steered into each other by script crossed without a bump; pins still block balls and each other.
- **Your own ball** (18 December 2026): a player's ball is their customised `Ball` mesh (colours, pattern, hat, painted by `BP_Character.ApplyColour`); only the AI ball uses the bowling ball mesh `BowlMesh`. A player pin keeps its colour stripe and wears its hat on its head. `PinHat` attaches `HatPivot` to `PinMesh` at `PinHatZ` (66.7, the head in the mesh's own space), at `PinHatScale` 0.5, and moves it back to the capsule when the player is a ball. Attached, the hat rides the physics topple with no frame of lag (placed by hand in the tick, it trailed a sliding pin). The hat follows the waddle and the topple and stays on when the pin is down. It used to sit on the capsule at a fixed height with the ball's spring lean, so the waddling pin slid about under a hat that leaned on its own, and the hat vanished on a knockdown.
- **Teams split at once** (18 December 2026): `StageBall` is overridden to call `SplitTeams`, which gives every player their side and spot as they arrive, so the ready check and intro already show the teams. Before, everyone queued as a ball through the intro and pins were teleported down the lane when the round started. A pin's intro (`FlyIn`) is the ball's in reverse: it starts on the waiting balls and backs down the lane to end behind its own pin. `Dress` no longer lifts a pin that is already standing high enough (it floated 70 units up through the intro, then dropped).
- **How to play every run** (18 December 2026): each player gets a card for their side, YOU'RE A BALL! or YOU'RE A PIN! (`BP_PvB_PC.RoleCard`), during the ready check, the intro and the get-ready of every run (`ReadyTime` 5 s, was 3.5). It uses the shared card's per-player hook (`HowCardTitle`, `HowCardText`, `bHowCardShow` on `BP_PlayerController_Base`).
- **Gutters** (18 December 2026): a player ball in a gutter before the pit (`GutterEndX` 9900) is out until the next run: it lies still in the gutter (`GutterBall`, `bDown` on a ball), its player loses `GutterPenalty` (1) x the run's multiplier, and everyone sees "NAME GUTTERED!". A ball that reaches the end still rolls again from the start. A standing pin is out only when its capsule bottom drops below `LowZ` (1950), 50 units below the lane, in either gutter or over the striped back edge (`CheckPin` calls `PinOut` and announces "FELL OFF!"). Crossing the edge at lane height is safe. `PinGutterY` (640) only selects the direction of the tumble. The pin goes down, with no credit to anyone and the same penalty, and doesn't count as the last pin knocked. The run ends early when no ball is left in play (`BallsIn`). A toppled pin below z 950 is put back in the gutter beside the deck (`Rescue`).
- **Pin spots:** `Place` fills four rows in turn (x 7900 to 8890, 330 apart), each half a step across from the last, so the first pins placed, the players, each get a row of their own. They used to stand four across on one line.
- **Pins and the floor:** a pin's capsule is taller than a ball's, and growing it in place put its bottom inside the lane, which could drop the pin through (it then came back as a ball on the next run). `Dress` lifts the actor by the extra height first, and `KeepOnDeck` puts any standing pin found just below the deck (`DeckZ` 2000) back on it, but only over the deck itself (`DeckHalfY` 600, `DeckEndX` 9950), so a pin can still fall into a gutter.
- **The hall has collision** (18 December 2026): only the main lane had any, so a pin thrown off it fell through the neighbouring lanes and the floor. `SM_Bowling_Room` and `SM_Bowling_Return` now use complex collision as simple (one convex hull round the whole room would have filled it), and their actors block everything but the camera. Traces confirm the gutters (z 1887) and the pit (z 1600) are still open.
- **AI pins** only play when no player is a pin (solo); with two or more players the deck holds only player pins (Richard, 18 December 2026). Each AI pin gets a `Wit` (0.25 to 1) that sets its speed and how early it sees a ball coming. They predict where the nearest ball crosses their row and step out of its path, and sway when it's clear. AI balls always roll forward.
- **Host referees** in `BP_MG_PinsVsBalls_GM` (`Referee`): a ball over 450 speed close to a standing pin knocks it down, and a pin still flying takes out others, credited to the ball that started it. `RunState` on the game state is 1 get ready, 2 live, 3 result.
- **Points:** 2 for each player pin flattened, 1 for an AI pin, 2 for surviving as a pin, 1 for last pin standing, minus 1 for going in a gutter (ball or pin). The last run is worth double with bigger balls, penalties included. `BP_PvB_Score` breaks ties by pins flattened.
- **Roles** come from each player's rank by `BallIndex` and the run number; runs 3 and 4 pair people differently.
- **Sudden death** if first place is tied: the leaders are pins against a giant AI ball, up to three tries, then the pin tiebreak decides. Richard found the giant ball easy to dodge, so on 18 December 2026 it got faster (`GiantSpeed` 1350, was 800) and more accurate. It aims where its target pin will be when it arrives (`AimLead` 1, the pin's sideways velocity times the time to reach it), and it steers harder (`GiantSteer` 350: its input is the aim with the forward part at least 350, where the solo AI ball keeps 900). By script against a pin dodging the same way each time, the old ball ended at least 118 off the pin's line and the new one within 10 to 36. That dodger was crude, so how hard it really is needs playing by hand. `AimLead` also applies to the solo AI ball, which barely feels it at its gentler steering. Player balls are parked out of the way at `ParkX` (-1900).
- **AI** is the same character with no controller (`bAI`): pins fill the deck to 6, and a ball is spawned when no player is one (solo).
- **Map:** the Bowling hall scaled 2.5x about (0, 0, 2000). The lane top is at z 2000, the deck is 620 either side of the middle, the gutters run from there to 940 at z 1887, and the pit past x 10250 is at z 1600. The red and white stripes mark the last 50 units of wood. Balls reset past x 10270 so pins can be hit across the entire deck. A player ball in a gutter is out until the next run; one past `EndX` (or the AI ball in a gutter) goes back to the start; a pin in a gutter is down.
- **Size** is the replicated `Size` on the character: pins 1.7, balls `BallSize` 2.0 and last-run balls `BigBallSize` 2.8 (1.7 and 2.5 until 18 December 2026), giant ball `GiantSize` 4.5. All except the pins' size are variables on the game mode, which each machine applies as actor scale along with the camera distance. Knockdown and gutter checks scale with it.
- **Cameras:** `BP_PvB_PC` overrides `ChooseView` for the ready check (`PanHall`) and the intro (`FlyIn`), because the shared orbit and intro are framed for a round arena.
- **Tested** by script in Play In Editor: a whole match with a listen server and two clients (roles, knockdowns, scores, sudden death, placements and payouts matched on all three), and solo against the AI ball. **Not played by hand**: speeds, knockdown radius and run length are first guesses. Not tried: lag, more than three players, split screen, gamepad, a player leaving mid-run, launch from the lobby, a showdown.
- **Rework tested** on 18 December 2026 by script in Play In Editor, listen server plus one and two clients, and solo: sides split in the ready check, per-side cards in the ready check and each run's get-ready (seen in captures), the pin's intro, customised balls and a hat on the pin, A/D spammed at full speed on a client (forward speed held at 1150), a pin walking to the line (stopped at x 7042) and into a gutter (down, -1), a ball into a gutter (lay still, -1, run ended with no ball left), two balls steered through each other, solo still getting AI pins or an AI ball, and a whole four-run match with no Blueprint errors. **Not played by hand**, and the old stop when spamming left and right was never reproduced by script.
- **Not built:** sabotages for flattened players.
- **Multiplayer test fixes** (18 December 2026). Problems found by the scripted multiplayer test (`Tools/mp_test/pvb_round.py`, host plus two clients) and fixed the same day, each checked by rerunning it:
  - **Callouts:** when the last pin fell off by itself everyone saw "STRIKE!", and "NAME FELL OFF!" (or a last ball's "GUTTERED!") was never shown, because `Shout` has one replicated slot and `EndRun` shouted in the same frame. `PinOut` and `GutterBall` now note the time in `LastOutAt`, and `EndRun` holds its message (`EndMsg`) for 1.3 s (`EndShoutAt`, shouted from the tick) when something was announced in the last 0.5 s. It is "STRIKE!" only when the balls knocked every pin down (`SelfOuts` counts pins that fell off by themselves); otherwise "ALL PINS DOWN!". Seen: "TEAL FELL OFF!" then "ALL PINS DOWN!" 1.3 s later, one callout per frame in every run.
  - **Backwards pin camera:** a client pin sometimes started a run facing the back wall, keys reversed. `RoleTick` aimed the camera once when `RunId` changed, and `RunId` (game state) can arrive before `Kind` (character). It now aims again when either changes (`SeenKind`). All pin cameras faced 180 in every later run.
  - **"GO!" during the get-ready:** `UI/WBP_MinigameHUD.Draw` showed "GO!" whenever the phase turned to 1, then everyone stood frozen for 5 s. The new `bHideGo` on `BP_Minigame_GS` (set on `BP_PvB_GS`) hides it; the run's own "GO!" still shows.
  - **Sliding pins:** a pin slid about 185 units after the key was let go, because it used the ball's acceleration 1000, braking 500 and friction 1. `Dress` now gives a pin `PinAccel` 3000, `PinBraking` 3000, braking friction 4 and ground friction 8 (and puts a ball's values back): it reaches 580 in under 0.3 s and stops within 22 to 24 units.
  - **Rubber-banding:** a weaving client ball was corrected by the host 47 times in one run with no lag and 88 at 50 ms, by up to 340 units. Three causes: the per-frame `MaxWalkSpeed` (above); `BP_Character.KeepTurnSpeed` changing velocity on the host outside the client's moves (now it runs only on the machine that moves the ball, so the host still runs it for AI); and the network settings sitting in the wrong file (see [networking](unreal/networking.md#movement-and-bouncing)). After the first two, 3 corrections with no lag (one at GO, two of 2 units) and 97 at 50 ms, the largest 31 units; the network settings take effect after an editor restart and should accept most of what is left.
  - **Narrow screens:** at 640 wide the role banner ran under the "YOU ARE" pill and the scores card. `RoleText` sits in a `ScaleBox` between them (340 in from each side) and shrinks to fit.
  - **Pin's view:** the pin hid the middle of the lane. A pin's camera aims `PinCamUp` (120) above it (`CameraBoom` target offset in `Dress`).
  - **Left for Richard:** when every pin goes down, the last one knocked (`LastDown`) still gets the 1 for last pin standing (`EndRun`), so a lone pin scores even when it's flattened. A pin that falls off by itself no longer gets it.

## Cookie Crumble

**HUD frame (23 December 2026, tested by script only):** on, with nothing of its own. No meter for sudden death.

The round logic is in the minigame bases; `BP_CookieCrumble_GM` rebuilds the floors and runs sudden death and the finale, and the Elimination module decides who is out and who wins. The host runs the whole round (tested with a listen server, two clients and 60 ms simulated lag).

1. **Ready check and countdown:** each ball floats in a ring above the arena (`floatRadius` 125, `floatHeight` 3200), held by the replicated `Frozen` flag on `BP_Character`. It starts when everyone is ready, when the auto-ready clock runs out or when the host forces it (`StartMatch`); the first round counts down from `introCountdown` (9) with the intro fly-up, later rounds from `countdownSeconds` (4).
2. **Drop:** the game mode unfreezes everyone.
3. **Floors:** four round "giant cookies", each broken into irregular chunks (30 on the top two, 46 on the lower two). Top to bottom: golden choc chip, pink frosted, mint, double chocolate. One touch starts a chunk crumbling (its trigger, or a ball standing on or hitting it, since a ball can rest on a rim outside the trigger): it splits into 3 to 5 real chunks along jagged seams, flashes, rattles and sheds crumbs in its own colours, then falls after about 1.0 s in Cookie Crumble (`CrumbleStep` 0.5 on each spawner) or 1.6 s by default (`crumbleStepTime` 0.8, `maxFloorHealth` 2). Each `BP_BreakawaySpawner` holds its chunk meshes (`PieceMeshes`), their positions (`PieceOffsets`) and a `Flavour`; the spawner's scale sizes the cookie. `floorSize` is no longer used.
   **Cracks, warning and crumbs rework (21 December 2026):** the old world-space Voronoi cracks with a lava-orange tint were replaced, first by cracks drawn in the material and then, the same day, by pieces that really split (`Tools/cookie_crumble_rework.py`, `Tools/blender/cookie_split.py`, `Tools/cookie_split_import.py`, `Tools/blender/assets/cookie_crumbs.py`). Tested by script only, two players.
   - **Why the old approach failed:** the crack pattern was worked out from world position, so it slid across the face whenever a shard tilted, moved or shook. Turning the whole shard orange did not read as a cookie.
   - **What now exists:**
     - **Split meshes.** Each of the 76 pieces has a pre-broken copy in `Art/Stylised/Pieces/Split/<name>_Split`, cut in Blender into 3 to 5 chunks along jagged lines from a point near the middle. The cut faces are real geometry. Every vertex carries its chunk's data in the three UV channels: UV0 is the chunk pivot (divided by 128 cm), UV1 the direction away from the hub, UV2 the chunk number and a cut-face flag. Source FBX files are in `Imports/Meshes/PiecesSource` and `PiecesSplit`.
     - **Material.** `M_CookiePiece` moves each chunk rigidly with World Position Offset, in the mesh's own space, so nothing depends on texture UVs or world position. `Split` (0 to 1) opens the seams, `Warn` flashes the top pale and lights the cut faces, `Fall` throws the chunks apart as the piece drops. `SplitMesh` must be 1 for any of this to run: `BP_BreakawayFloor` sets it only for meshes in its `SplitKeys`/`SplitVals` table, so `SM_CookieDisc`, `BP_Cookie` and other users of the material are untouched.
     - **Floor.** `BP_BreakawayFloor` swaps its visible `Floor` mesh for the split copy on the first touch. Stage 1: seams half open, a jolt and a few crumbs. Stage 2: seams fully open, a fast pale pulse, a stronger rattle and crumbs shed every 0.22 s. Then the chunks separate and tumble as it falls (a scripted drop since the follow-up lag pass, not a physics body). The hidden flat `SolidCollider` still decides where balls stand, so timings, collision and replication are unchanged.
     - **Crumbs.** `PS_CookieBreak_System` has a `CrumbColor` user value and uses `Effects/Cookie/M_CookieCrumb`. The floor spawns one burst in the flavour's dough colour and one in its topping colour (plus chip-coloured bits on the break), read from the flavour's `MI_Cookie*` instances into `DoughCols`, `TopCols` and `ChipCols`.
     - **Lag pass (21 December 2026, tested by script only).** Richard saw lag on a weaker machine when many pieces broke. The crumbs were the cost: 2 to 3 unpooled CPU bursts of 50 mesh particles each with ray-traced collision, several times per piece. Now `Crumbs` spawns one pooled burst (`AutoRelease`) that carries both colours (`User.TopColor` added; each crumb takes dough or topping by `Particles.UniqueID` parity), chips only on the break (`ChipBurst`), 16 particles a burst (was 50), no `Collision` module, and the last-stage shed every 0.3 s at size 0.2 (was 0.22 s at 0.3). The system has the effect type `Effects/Cookie/FXT_CookieCrumbs`: at most 12 live bursts, culled past 6,000. A culled spawn returns no component, so both spawns check `IsValid`. Measured by `Tools/mp_test/cc_perf.py` (host plus client in one editor process, 50 ms lag, sudden death plus 20 pieces at once): process frame mean 52 → 30 ms, p95 89 → 45 ms, worst 102 → 50 ms; with the round idle it is 31 to 32 ms mean and 43 to 46 ms p95, so a mass break now costs about nothing on top. Live crumb systems on the client peaked at 168 before and 11 after. Not tested on a weak machine or a packaged build. The editor process runs both machines, so the numbers are a proxy for one client.
     - **Follow-up lag pass (21 December 2026, tested by script only).** The rest of the plan was done, one step at a time with a profile in between (`Tools/mp_test/cc_perf2.py`, which breaks the stat frame tree into editor Slate, world tick, the floor's Blueprint, Niagara, physics, net and scene rendering):
       - **No World Position Offset on intact pieces.** `ReceiveBeginPlay` turns `Floor`'s WPO off; `ApplyCrackVisuals` and `OnRep_Falling` turn it back on (`StaticMeshComponent.SetEvaluateWorldPositionOffset`). Intact pieces no longer invalidate their virtual shadow map pages every frame.
       - **Custom Primitive Data, not material parameters.** `M_CookiePiece` reads `Split`, `Warn`, `Fall`, `CrackSeed` and `SplitMesh` from Custom Primitive Data 0 to 4 (the scalar parameters' "Use Custom Primitive Data"); the floor calls `SetCustomPrimitiveDataFloat` instead of `SetScalarParameterValueOnMaterials`, so no dynamic material instances are made. Every other user of the material (the `MI_Cookie*` instances on `SM_CookieDisc`, `BP_Cookie`, the Sumo ring, `KitGallery`) sets no primitive data, reads 0 and looks as before (all five defaults were 0; no instance overrode them).
       - **Scripted fall, no physics body.** `OnRep_Falling` no longer simulates physics: it stores a random `FallSpin` (±60, ±60, ±25 °/s, the old angular impulse) and `ReceiveTick` drops `Floor` by 490·t² and turns it by `FallSpin`·t. End-of-physics time in a stress frame went from 0.65 to 0.35 ms.
       - **Dormancy.** The class is `DORM_DormantAll`; `StartCrumbling` calls `SetNetDormancy(DORM_Awake)` on the host before its state first changes. Dormant pieces still send their initial state, so a fresh round's 152 pieces arrive as before.
       - **Overlaps and hidden shadows off.** `Floor` and `SolidCollider` no longer generate overlap events (crumbling is started by `Collision`'s overlap and the ball's hits, not by these); `SolidCollider` and `Collision` (hidden) don't cast shadows.
       - **What the profile showed.** In one-process PIE the frame is about 25 ms mean whether pieces break or not: the editor's Slate UI takes 12 to 14 ms and three scene renders (editor viewport, host, client) about 9 ms on the render thread. The crumble's own cost, both machines together, was about 2 ms in a stress frame before these steps and about 1.2 ms after (floor Blueprint ticks 0.6 to 0.8, Niagara 0.25, material writes 0.24 → 0.1). So the 45 ms p95 left after the first pass was editor overhead, not the crumble.
       - **The client on its own.** `Tools/mp_test/cc_perf_proc.py` runs the client as a separate `-game` process (PIE "run under one process" off, `-nosteam`, CSV profiler from launch) against the host in the editor, with the same worst case at 50 ms lag: client frame mean 8.7 ms / p95 12.3 ms idle and **9.0 ms / p95 11.9 ms / worst 14.1 ms during the mass break** (game thread p95 6.3, GPU p95 10.3). The client logged one `[VSM] Non-Nanite Marking Job Queue overflow` warning during the break (many shadow-casting non-Nanite pieces at once); GPU time didn't rise measurably on this machine.
       - **Same look, same timing.** `Tools/mp_test/cc_look.py` captures one piece per layer from the client (stage 1, stage 2, falling) and logs when each machine sees each stage: seams, pale pulse, crumbs and the chunks parting as they drop all show, the client sees each stage 0.05 to 0.15 s after the host (the fall up to 0.39 s while captures stall the editor), and a client ball stood on a breaking piece falls through on both machines. `Tools/mp_test/cc_maps.py` checks the other users: Playground's spawner cookie and KitReview's race crumble stone (which grows its piece back) crack, fall and regrow on host and client. No Blueprint runtime errors. Captures in `Saved/Followup/CookieCrumble/`.
       - **Lesson.** Profile before optimising, and profile the client alone: in one editor process the editor's own UI hid the game's cost, and the remaining steps were each worth well under a millisecond on this machine. They matter more on a weak CPU, where every Blueprint tick and physics body costs several times as much.
   - **What was learned:**
     - **Draw nothing that should be geometry.** A crack drawn in a material, however deep it is made to look, cannot become separate pieces. Cutting the mesh once in Blender and moving chunks in the material costs about 300 triangles a piece and no extra actors or physics.
     - **Keep per-chunk data in UV channels and move chunks in local space.** It survives rotation, scale and tumbling. Unreal's FBX import mirrors Y and flips V, so the Blender script writes the data pre-flipped; `check_split()` reads it back to prove it.
     - **A missing UV channel reads as a copy of the last one, not zero.** A material that reads chunk data must be switched off (`SplitMesh`) on ordinary meshes or they distort.
     - **Separate what is seen from what is stood on.** The flat hidden collider avoids slope differences between host and client while the visible piece tilts and opens.
     - **Warn with brightness and motion, not hue.** Lower cookies sit in the shadow of upper ones, and Double Chocolate is dark, so the warning is a pale pulse, lit cut faces, rattle and crumbs. Double Chocolate's crumb colour was lightened so its seams show.
   **Size and jump** (16 December 2026): the cookies were made about 1.75x wider (spawner scale 1.66 to 1.86), about three times the area, because a jump could reach anywhere on the old ones. Crumble's controller sets `JumpZ` 520 (about 140 high instead of 250) and `AirControlOverride` 0.35, so a jump is a short hop you have to commit to. Balls float in a wider ring at the start (`floatRadius` 320) and the spectate camera sits further back.
   **Harder to stay up** (v1.5 fixes, 16 December 2026): the wider cookies above had never been saved into the map, so the v1.5 playtest ran on the old narrow ones with the new wide starting ring, and balls dropped past the edge. They are saved now. Chunks fall about 1.0 s after a touch (`CrumbleStep` 0.5 on each spawner, which sets `crumbleStepTime` on its pieces) and are closer to one size (`SizeMin` 0.9, `SizeMax` 1.1), so there are fewer big safe slabs. Bumps are gentler here (`BumpScale` 0.45 on the game mode): a 300-speed ram moves the other ball about 150, where a full bump on a crumbling floor ended your round.
   **Sudden death:** `SuddenDeathAfter` (40 s; was 70, before that 45) into a round, "SUDDEN DEATH!" shows and every 0.3 s one more chunk on the layer under a random ball starts crumbling (`CrumbleMore`).
   **Finale:** when the deciding fall reaches the milk (two or fewer alive), the balls freeze, that ball hangs just over the milk while every screen closes in, then it splashes in slow motion (`BP_MilkSplash`, `S_Milk_Splash`) and is eliminated (`StartFinale`, `Splash`, `FinaleEnd`). If another ball falls meanwhile, the first is eliminated at once so the order stays right.
4. **Out:** `BP_BreakawayEliminationZone` removes fallen balls, and that player spectates. Late joiners spectate too.
5. **End:** the last ball standing wins, gets a round win, and is lifted above the arena for the finale. A solo round just ends. A player who leaves counts as out.
6. **Again:** after 10 s (`secondsBetweenRounds`) the floors are rebuilt and everyone floats again. Wins carry over until the host leaves.

`BP_Minigame_GS` replicates `Phase` (0 waiting, 1 playing, 2 over), `LobbyOpen`, `Countdown`, `RoundNumber`, `WinnerName` and `WinnerBall`. The player state has `isPlayerAlive`, `BallIndex` (the seat, kept for the whole match; the colour is `LookMain` since 25 December 2026, see [seats and colours](customise.md#seats-and-colours-25-december-2026)) and `RoundWins`.

Each ball gets its own colour (`ColorIndex` and `BallColours` on `BP_Character`), and the camera starts tilted down toward the middle (set on the controller).

### Screens and cameras

Widgets are in `Content/BallMania/UI`; the logic is in their graphs.

- `WBP_MainMenu` (map `Maps/MainMenu`, the game's start map, with `Core/Gamemodes/Menu`): play solo or host (both open the lobby), join by code or IP address, settings (graphics quality, fullscreen), quit.
- `WBP_MinigameHUD` (replaces the Crumble HUD): title from the game's definition, countdown, balls left or time left, your colour, "is out" messages, spectating bar, results card with each player's cookie payout and total (`WBP_ResultRow`), showdown champion.
- `WBP_ScoreHUD`: only in games that keep score. Live scoreboard, the how-to card during the ready check (text, then a Controls list with a picture and key for jump and boost; see [Key and button prompts](unreal/conventions-and-resources.md#key-and-button-prompts)), "+N" pops, callouts and the boost meter (a bar with "BOOST READY" and the key, the same in every mode that allows boost; `AbilityName` on the PC names it; every game uses "BOOST").
- `WBP_NameTag`: the name floating over each ball in a minigame or the lobby, drawn by `BP_Character`. Your own is hidden unless two or more players share the screen.
- `WBP_Pause`: resume, leave to the main menu, quit. The game keeps running.

**Player names** come from `BallName` on `BP_Minigame_GS`: the Steam name when Steam is running (cut short past 16 characters), otherwise the ball's colour. Use it wherever a ball is named. Set `bUsePlayerNames` on the game instance to test names without Steam.

UI style is "sticker book": tilted, brightly coloured stickers with thick white edges, set in Lilita One (SIL Open Font License, text in `Imports/UI/OFL.txt`). Button and card textures and the font are in `UI/Style`, with their sources in `Imports/UI`. The button labels are centred by each button's style padding, so recheck it after changing a label's size. Join opens its own screen for the code or address.

`BP_Minigame_PC` picks each player's camera locally (`ViewMode`: 0 lobby orbit, 1 intro sweep, 2 own ball, 3 spectating, 4 winner orbit with confetti). It and every child controller have `bAutoManageActiveCameraTarget` off. Until 16 December 2026 it was on everywhere but Crumble, which is why clients missed the intro: the server's possess snapped their view back to the ball.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Ready | R | Top face button |
| Force start (host, hold) | Enter | Left face button |
| Pause menu | P or Escape | Menu button |
| Watch next or previous ball | D / A, arrows or mouse buttons | Shoulder buttons |
| Overview | Space | Top face button |
| Look around while watching | Mouse | Right stick |

Menus are mouse only: gamepad focus isn't set up. Escape also ends Play In Editor, so use P there. There's no HUD for extra split screen players yet.

### Art
Style: chunky low-poly, cel-shaded, warm and whimsical (Peak as inspiration). Everything is in `Content/BallMania/Art/Stylised`:

- `M_CelShade`: post process for stepped light and thin outlines, applied by `PostProcess_Crumble`.
- `M_Stylised` and its `MI_*` colours, `M_CookiePiece` with the `MI_Cookie<flavour>_<Top|Dough|Chip>` set, `M_Milk`, `M_SkyStylised` (Sumo uses recoloured copies, `M_SumoSea` and `M_SumoSky`), `M_Cloud`, `M_Ball`.
- `Pieces/SM_PieceS_*` and `SM_PieceL_*` (cookie chunks), `SM_CookieDisc` (cookies in the milk), cliffs, boulder, puff and pine trees, grass tuft, clouds, milk sheet. Generated in the editor with Geometry Script. `SM_CookieTile` and `M_CookieTile` are the old square tile, now only the floor Blueprint's placeholder.

Cookie Crumble is set on a breakfast table (16 December 2026): the milk is in a giant bowl, with a cereal box, glass, mug, spoon and a few cereal stars (`Tools/blender/assets/breakfast.py`). The table stands in a kitchen with cupboards, sink, fridge, cooker, shelves and open windows onto a garden (`Tools/blender/assets/kitchen.py`). The older islands, cliffs and trees are no longer in this map. The level dressing is under the `Environment` Outliner folder. Scenery has no collision. Balls are eliminated as they reach the milk (z 470), by `BP_BreakawayEliminationZone`, which every minigame map can use.

## Sumo

Added 15 December 2026. Knock the other balls off a raised duel arena; the last one on it wins (over a sea with palm islands, under its own blue sky). Blueprints are in `Core/Gamemodes/Sumo`, the map is `Maps/Sumo/Sumo` and the menu's **Game** button picks it.

`BP_Sumo_GM`, `_GS` and `_PC` are children of the minigame bases, so the lobby, countdown, spectating, cameras, HUD and round wins are shared with Cookie Crumble. A change to Crumble's own Blueprints no longer affects Sumo.

- **Boost** (boost button): the shared boost with the base settings, labelled "BOOST" as in every other game. `BP_Sumo_PC` sets no boost property of its own, so the speed is `maxRollSpeed` 700 x `BoostPower` 3.0 x 0.7 = 1470, with the 1.1 s carry and 2.5 s cooldown. Until late on 17 December 2026 it was a "DASH": the shared code, but with Sumo's own settings (a fixed 1300, a hop of 110, no carry), which made it a short hop that the carry and mid-boost steering never reached. Sumo's own `DoBoost` override, `Server_Dash`, `DashFx` and the `Dash*` variables went earlier the same day. See [the shared boost](#one-boost-for-every-game-17-december-2026).
- **Smash:** hitting a ball while boosting throws it `SmashPower` (1.2) harder, and the booster takes 0.35 of the knockback. Two boosters meet as normal. "Boosting" is `BP_Character.BoostHitUntil`, set by the host for 0.45 s after any boost, so the smash window is shorter than the 1.1 s the boost now carries.
- **Heat:** each knock makes a ball fly further (+0.1, +0.22 for a smash, up to +1.0). Shown as "KNOCKBACK %" and an orange pulse.
- **Shrinking:** the outer ring blinks at 21 s and drops at 25 s, the inner ring at 41 s and 45 s, and the gold centre ring (ring 3) at 61 s and 65 s, leaving only the red dot. Sudden death at 60 s (knockback x1.5). Times are on `BP_Sumo_GM`.
- **Feel:** Sumo is slippier than other games (ground friction 3, air control 0.45, acceleration 1400, braking 400). These are now set on `BP_Sumo_PC`, not on the ball. `BP_Sumo_Ball` keeps its own bounce values (`bounceRestitution` 1.0, `maxBounceSpeed` 700, `bounceLift` 150). The camera shakes on a hard knock.
- **HUD frame (23 December 2026, tested by script only):** meter to the next ring drop (`DropFrom`, `DropAt`, `DropStage` on `BP_Sumo_GS`), with OUTER RING!, IT'S SHRINKING! or LAST STAND! held for the last 3 s. Your knockback is bottom right, everyone else's on their row. SMASH! goes only to the two balls in it; YOU KNOCKED OUT X! and KNOCKED OUT BY X! only to those two players (`BP_Sumo_PC.Note`). Being knocked out never also says YOU'RE OUT!; rolling off alone does (`FeedOut`). `UI/WBP_SumoHUD` is no longer created.

`BP_Character` gained one hook for this: `ModifyLaunch(Attacker, Velocity)` writes `LaunchOut`, which the bounce then uses. By default it passes the velocity through.

The platform is 37 `BP_SumoSegment` actors (`Ring` 0 the dot, 3 the gold ring round it, 1 blue, 2 red; replicated `State`: solid, blinking, falling). Meshes are the `SM_Duel_*` kit pieces (`Tools/blender/assets/duel_ring.py`); the old ones in `Art/Stylised/Sumo` are unused. Material slot 2 is the one that blinks. The fourth ring and the warning blink were tested on 16 December with a listen server and one client by script.

Under the deck is `SM_Duel_Pillar`; around it `SM_Duel_Island` and `SM_Duel_Palm` (`assets/duel_scenery.py`, plus a few puff trees and boulders) on the sea sheet `SM_Sea`, in the `Environment/Islands` Outliner folder. The sheet's top is still at z 470, where balls are eliminated.

Tested in Play In Editor with a listen server and one client, driving the balls from script: rounds, dash from both sides, smash, knockout, ring drops and reset. Dash, smash and ring drops were not retested after the move to the minigame bases. **Not played by hand**, no lag emulation, and not tried with more than two players. There are no CPU opponents, so a solo round never ends.

## Playground and menu scene

Added 15 December 2026. The Blueprints are in `Content/BallMania/Playground`:

- `BP_WanderBall`: child of `BP_Character` that drives itself around its start point and jumps now and then, with no controller. `WanderRadius`, `bQuiet` (no rolling sound).
- `BP_LaunchPad` (`LaunchVelocity`), `BP_SoundPad` (`Sound`, `PadText`, `bToggle`), `BP_SplashPool` (splash, then teleport to `ReturnPoint`), `BP_CrumbleReset` (rebuilds the cookie once nobody is within `Radius`).

`Playground` is an island above the milk: sound board ahead of the start, jumps to the right, a crumbling cookie over a milk pool to the left, a bumper pen behind, and cookie pickups. Press Play in the editor to use it; it isn't in the main menu.

The main menu's background is a round island with 10 wander balls, ramps and launch pads (Outliner folder `MenuPlay`). The menu plays the main music, and its background blur is 0.5 (was 2).

The ring of +3 / -3 discs (`Tools/main_menu.py`, tag `MenuDisc`, Movable) turns with the orbiting camera: `BP_Menu_PC.FaceDiscs` sets each disc's yaw to the camera's every tick, because a numeral's up is the mesh's +X. With a fixed radial yaw the near side of the orbit read "+3" upside down as "E+" (fixed 21 December 2026, tested by script only: `Tools/mp_test/menu_discs.py`, captures in `Saved/Followup/main_menu_discs/`).

Cookie pickups (`Core/Pickups/Cookie`) remain for `Playground`; no current minigame scores them.

## Audio

Test sounds in `Content/BallMania/Audio`, added 15 December 2026. Sources are in `Imports/Audio/Final`, made by the scripts in `Imports/Audio/Review`. The cookie cracks and breaks are cut from CC0 cracker recordings (`Review/source/CREDITS.txt`); the rest are synthesised.

| Sound | Played by |
|---|---|
| `S_Bomb_Tick` | Hot Bomb's ticking (`BP_HotCookie_Ball`); made by `Review/make_bomb_tick.py` |
| `S_Bomb_Boom` | Hot Bomb's explosion (`BP_BombBlast`); made by `Review/make_bomb_boom.py` |
| `S_Milk_Splash` | Cookie Crumble's finale (`BP_MilkSplash`); made by `Review/make_milk_splash.py` |
| Rolling (volume and pitch follow speed), jump, splash | `BP_Character` |
| Ball hit, soft or hard by `Force` | `BP_ImpactBurst` |
| Cookie crack and break (four takes each, random pitch and volume, at most 6 at once) | `BP_BreakawayFloor` |
| Countdown, go, win sting, music | `BP_Minigame_PC` |
| `S_Music_Graveyard`, `S_Music_GraveyardIntense`, `S_Zombie_Bite` | Zombie Tag (`BP_ZT_PC`, `BP_ZT_Ball`); made by `Tools/audio/make_zombie_audio.py`. Not yet heard |

**Music** was replaced on 16 December 2026, because Richard found the first tracks annoying: they were 7 and 10 second mono loops with no reverb and a note on every half beat. `S_Music_Main` is now "Stroll" (80 s, 96 bpm) and `S_Music_Intense` is "Crunch" (58 s, 132 bpm), both stereo. Richard chose them by ear from `Imports/Audio/Review2`; **not yet heard in game**. `Review2/make_review2.py` and `make_blend.py` synthesise the candidates, and `make_final_music.py` copies the chosen two to `Final`. Lessons for the next track:

- Make loops a minute or longer, rest the melody for half the bars, and put reverb on everything but the bass and kick.
- Reimporting a sound wave resets `Looping`, `Volume` and the sound class. Set them again (music: looping, 0.85 main and 0.8 intense, `SCL_Music`) or the track plays once and ignores the volume slider.
- The other candidates in `Review2` (rolling, jump, hit, countdown, win, pickup, button click) are **not chosen or imported**.

The main track plays from the start of each map and is turned down, not stopped, while the intense track plays; the intense track starts from its beginning each time. The music switches to the intense track when 3 balls are left of 4 or more, or 2 in a smaller round. Players set Master, Music and Effects volume with `WBP_SoundSettings`, shown in the main menu's settings and the pause menu. The choice is saved in the `Settings` save slot (`BP_SettingsSave`). The game instance applies it through `MIX_Volume` to `SCL_Music` and `SCL_Effects` whenever a controller starts. **Give every new sound one of those two sound classes**, or the sliders won't affect it.

The mix (quietened 15 December 2026) is set on the assets, so change it there:

- **Loudness:** `Volume` on each sound wave.
- **Limits on sounds at once:** `SC_Roll` 3, `SC_Hit` 3, `SC_Jump` 2, `SC_Splash` 2 and `SC_Crumble` 3 (all cookie sounds, pickups included). Leave `Enable Max Count Platform Scaling` off, or the limit is replaced by 16.
- **Distance:** `SA_Ball` is full volume within 500 units, then fades over 2600.
- **Wandering balls** (Playground and menu) make no rolling or jumping sound.

## Packaging

A Windows Development build, with the editor's own build of `BallSession` already made:

```
"G:\Programs\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="G:\Documents\Projects\BallMania\BallMania.uproject" -platform=Win64 -clientconfig=Development -unrealexe="G:\Programs\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" -build -cook -stage -pak -prereqs -archive -archivedirectory="G:\Documents\Projects\BallMania-Builds" -nocompileeditor -nop4 -unattended -utf8output
```

Run it from PowerShell with `&` in front. From Git Bash the space in the engine path stops it at once and it still returns 0, so check that the log ends with `BUILD SUCCESSFUL` (24 December 2026). The open editor can stay open: the build reads the saved files.

`-unrealexe` is needed because the project has no editor target of its own. Travel names maps as text, so **every map must be listed under `MapsToCook` in `Config/DefaultGame.ini`** or it is left out of the build (`new_minigame` adds it). The editor-only plugins are limited to the editor in `BallMania.uproject`.

**Everything under `Minigames/` is packaged, used or not.** One leftover Blueprint that no longer compiles stops the whole build (25 December 2026: Gate Crashers' old number widget, still reading variables its redo had removed). After removing variables, compile what is left in the folder. An unused asset worth keeping goes in `Content/BallMania/Unused/`, which isn't packaged; `WBP_GC_Number` is there.

**Controllers in the packaged game.** The packaged game starts Steam as app 480 (Spacewar), so Steam Input takes over the pad and applies Spacewar's own controller layout. The game reads pads through XInput, so it gets no input. The editor isn't a Steam app, which is why the same pad works in Play In Editor. Richard's DualSense runs through DSX (a virtual Xbox 360 pad with HidHide), which Steam can also take over. Fix for testing: Steam Library, Spacewar, Properties, Controller, **Disable Steam Input**. Running the exe with Steam closed confirms the cause (the pad should then work, without Steam lobbies). For release, on the game's own app ID, set the Steam Input default in Steamworks to off, or to a layout that sends a gamepad. Diagnosed from the log and Steam settings on 17 December 2026; not yet confirmed with the pad.

## Other

- `Playground` (the editor's start map, `BP_Base_GM`): see [Playground and menu scene](#playground-and-menu-scene).
- Art: five birch trees with foliage types and a procedural spawner, landscape grass with runtime virtual texture, landscape and sky materials, rolling and cookie-break Niagara effects.
- Online: Steam lobbies, join codes and invites are in `Plugins/BallSession` (untested); IP join works without Steam. Not started: matchmaking, tokens, the board game.

## Known problems

Still open. Fixed problems and the dated fix logs (15 to 20 December 2026) were folded into this page and the docs linked below on 21 December 2026; git history has the full logs.

- **Network:** bounce is server-only and untested with real clients (expect a small correction when hit). `ClientAuthorativePosition=true` in `DefaultGame.ini` stops boost and bounce rubber-banding by trusting each player's position: fine for friends, not for a competitive mode. **Untested on Steam.**
- **Gamepad:** `IMC_Default` has pad mappings and is a default context, but a pad was once not found at all; needs a test with a real pad (Steam Input may remap it).
- **Boost:** with no key held a ball brakes to a stop after a boost (about 1.6 s from 2100), as after any roll. Sumo's base boost (1470 with a 1.1 s carry) may be too strong for the ring; `BoostPower` on `BP_Sumo_PC` is the dial. The Sumo smash is untested since the boost change.
- **Sumo:** once seen, not reproduced: a ball 55 below its spot on the deck in walking mode. If a ball sinks into the dohyo again, that is this.
- **Runtime-error guards** (17 December 2026) are unproven in Hot Bomb, the main menu with clients leaving and a showdown map change. Read `Saved/Logs` for `Blueprint Runtime Error` after a session.
- **Briefing and ready check at a map change:** each logs one "pending kill" error reading `bReady`; players see nothing. Both draw once more after the player's state is destroyed, and a destroyed state still passes their cast. The fix is one `IsValid` node each, postponed (24 December 2026) because both are shared and need every other editor closed. In `WBP_Briefing`'s `DrawFoot`, the branch asks `IsValid` on the cast's result instead of the cast's `bSuccess`. In `WBP_Ready`'s Tick, an `IsValid` macro goes between the cast and `SetLine`. `Tools/hud/games/briefing_isvalid.py` does both by links and compares every node; it has never been run, not even its `--rehearse`.
- **Board:** the results card's COOKIES column shows 0 in a race and the shards total in the jar mode; the old `LavaLuck` event and `Tokens` variable are still in the board Blueprints, unused.

## Rules learned in play

Things a new map, ball, material or widget must follow, from the December playtests.

- **Camera:** every ball's capsule and mesh, and all scenery (trees, rocks, posts, barrels, lamps), ignore the camera channel, so the boom never zooms in on them. `Tools/scenery_camera.py` applies it to scenery by name; a new ball class needs it set too.
- **Walkable floor angle** is 55 on every ball (90 let balls climb tree trunks).
- **Collision:** rocks and cliffs get convex hulls, trees 8 hulls over the whole mesh, placed scenery `BlockAll`. Clouds, grass and decals don't collide.
- **Dust** reads the lit floor colour off the screen, so a floor material needs nothing special for it.
- **Start spots:** place 12 `BP_MinigameSpawn` markers on the ground (see [minigame-framework.md](minigame-framework.md)); `StageBall` puts a ball 65 below its marker, so check marker heights.
- **Intro camera** sweeps from high and wide to 850 above your ball; scaled by `ViewScale`.
- **Long names:** big callouts and results titles sit in a `ScaleBox` inside a capped `SizeBox`.
- **Alternative maps:** any definition can list `AltMaps`; `BP_MinigameDefinition.PickMapPath` picks one at random.
- **Generators run headless, never in the open editor** (`UnrealEditor-Cmd BallMania.uproject -run=pythonscript -script=... -unattended -nosplash -nullrhi`): loading a map inside a shared editor session can fail silently, and a script once overwrote `HotCookie.umap`.
- **Shared functions:** before rewriting one, search every Blueprint for the variables it sets. Rewriting `BP_Character.ApplyColour` stopped setting `AppliedColor`, which broke Zombie Tag, Sumo and Hot Bomb looks.
- **Null guards:** `CreateWidget` can return nothing while a client leaves, the game state can be pending kill for a frame at a map change, and a Select node reads both inputs. Check `IsValid` before using them.
- **Customise:** one `M_Ball` material takes a black and white pattern texture and two colours; the main colour (`LookMain`) is the player's identity and must stay unique. Frame menu cameras with `ProjectWorldToScreen`, not field-of-view maths, and judge framing in a 16:9 client window. See [customise.md](customise.md).
- **Menus:** keys are handled in `OnPreviewKeyDown` in `WBP_MenuBase` (Slate's own navigation skipped tilted buttons and the stick moved twice); see [Menu navigation](unreal/conventions-and-resources.md#menu-navigation-pad-and-keys). A Rounded Box outline needs `bUseBrushTransparency` to fade with render opacity. Replacing widgets by script copies margins and breaks click events; see [editor-scripting.md](unreal/editor-scripting.md).

## Board game fixes in shared Blueprints (19 December 2026)

Found while adding the minigame between board rounds (see [board-game.md](board-game.md#minigames-between-rounds)); tested by script only.

- **Client camera after travel** (`BP_Minigame_PC.UpdateView`): a client whose ball had been unpossessed came back from the next map with its view target on the controller itself, looking at nothing. `UpdateView` now clears `WantView` when the view target is the controller, so the normal camera is picked again. This runs in every game.
- **Cookie Crumble** (`BP_CookieCrumble_GM.PlayerFell`): when the finale knocked a ball out it could be destroyed before `PlayerFell` read it (Accessed None on a pending-kill ball). The validity check now runs again in a new `FellCheck` event after the finale check.
- **Results card** (`WBP_MinigameHUD`): in a board game it says "Back to the board in a moment" and never shows "TAKES THE SHOWDOWN".
- **Dev menu** (`WBP_DevMenu`): a BOARD GAME OF 3 ROUNDS row. Adding it briefly swapped FIRST TO 20 COOKIES's target to 3; fixed and checked.
- **Game Instance, lobby and host menu:** the board match type 4, the Board game mode and its Rounds button (6, 9 or 12). See [lobby.md](lobby.md#game-settings-screen).

## Board game: two modes and a bigger map (20 December 2026)

Magma Foundry now has a **race** (first to the temple) and a **cookie jar** mode (a loop with a mine-cart ride back to the start; buy jars with cookie shards, first to the set number of jars wins), new spaces (swap, eruption, geyser, lava chute, a chance die weighted toward trailing players), a player die, and a rebuilt, much bigger island (about 180 × 160 m) with spaces 6 m apart. Tested by script only; not played by hand. Details in [board-game.md](board-game.md#two-modes).

Shared Blueprints changed: `BP_BallMania_GI` (`BoardMode`, `BoardJars`, `BoardJarSpace`, `SaveBoardJars`, `SetBoardMode`; `ReportResults` pays no cookies in a board race), `BP_Lobby_GM` (`StartMatch`, `BoardSummary`), `WBP_HostMenu` (five modes, No limit, Jars to win), `WBP_DevMenu` (BOARD RACE OF 3 ROUNDS and COOKIE JAR BOARD OF 3 ROUNDS). See [lobby.md](lobby.md#game-settings-screen) and [testing.md](testing.md#the-dev-menu).

Known problems: the results card's COOKIES column shows 0 in a race and the shards total in the jar mode; the old `LavaLuck` event and `Tokens` variable are still in the board Blueprints, unused.

