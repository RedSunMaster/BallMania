# Minigame framework

How minigames plug into Ball Mania. **Status, 15 December 2026: built.** Cookie Crumble, Sumo, Cookie Run, Cookie Dash and Hot Cookie run on it. It has only been tested by script in Play In Editor, not played by hand. See [Status](#status).

## Goal

- Many small, quick minigames that can be **very different from each other** (Richard, 15 December 2026).
- Three ways to play them: one at a time (free play), a showdown (a fixed number of games, or first to X points), and a board game where each round's minigame sets the roll order.
- A new minigame takes little work, looks and feels like the others, and shows up in every mode without editing those modes.

## Two layers

1. **The contract:** small, and every minigame obeys it. It is all the match layer can see.
2. **Modules:** optional parts for things several games share. A game takes the ones it needs, replaces any of them, or writes its own.

The shared bases must not assume a ball, an arena, elimination, a timer, a score or a single round. If only some games need it, it is a module.

## The contract

**A minigame knows nothing about the mode that launched it.** It receives players, plays one game and leaves a finishing order. Points, playlists and board turns belong to the match layer.

A minigame must:

1. Be described by a definition asset.
2. Use a game mode that is a child of `BP_Minigame_GM`.
3. On the host, give every player a placement, then call `FinishMinigame`. The Elimination and Score modules set placements for you.
4. Cope with any player count in its definition, and with a player leaving.

It must not award match points, open another map, or assume which mode launched it.

### Results

Each player's result is on their `BP_Minigame_PS`:

- `Placement`: 1 is first, 0 means unranked (no match points). Players who tie share a number.
- `ResultText`: shown on the results card ("Survived", "Out", "5 points").
- `CookiesWon`: the cookies paid out for this game, set by the match rules.

The match layer reads only the placement, so higher-wins, lower-wins and no score at all work the same way. `TeamIndex` exists but nothing uses it yet.

`FinishMinigame` ends the modules, names the winner if exactly one player is first, then hands over to the match layer. It does nothing unless the game is in play, so calling it twice is harmless.

## What the bases provide

All in `Content/BallMania/Minigames/Core/`.

| Piece | Asset | Job |
|---|---|---|
| Definition | `BP_MinigameDefinition` (data asset) | Describes one minigame |
| Game mode | `BP_Minigame_GM` (child of `BP_Base_GM`) | Ready check, countdown, staging, `FinishMinigame`, leavers, late joiners |
| Game state | `BP_Minigame_GS` | Replicates phase, countdown, definition, match progress, clock and winner |
| Player state | `BP_Minigame_PS` | Ball colour, placement, result text, round wins, match points; carried between maps |
| Controller | `BP_Minigame_PC` | Pause, the game's input mapping, orbit, intro, spectator and winner cameras, sounds |
| HUD | `UI/WBP_MinigameHUD`, `Lobby/WBP_Ready` | Intro card, countdown, ready check, results, showdown standings |
| Match | `BP_BallMania_GI`, `BP_MatchRules` | Game list, playlist, points, travel |

Every game opens with a ready check, so a new one gets it for nothing: see [lobby.md](lobby.md#ready-rules).

`Phase` on the game state is 0 waiting, 1 playing, 2 over. Anything inside Playing (turns, rounds, waves) belongs to the game.

Events a game mode can override:

| Event | Default |
|---|---|
| `StageBall` | Ball waits, frozen, on a `BP_MinigameSpawn` marker; without markers it floats in a ring above `ArenaCentre` |
| `StartRound` | Unfreezes the balls and starts the modules |
| `PlayerFell` | Called by the fall zone: eliminates, or respawns if `bRespawnOnFall` |
| `EliminatePlayer` | Tells the modules the player is out |
| `RespawnBall` | New ball, dropped in over `ArenaCentre` |
| `ResetArena` | Does nothing. Rebuild your level here between rounds |
| `BumpScale` (variable) | 1. Scales the kick and lift a ball takes from another ball. A game on small or fragile ground lowers it (Cookie Crumble 0.45) instead of changing `BP_Character` |
| `OnBump` | Does nothing. Called on the host when one ball rams another (`Initiator`, `Victim`, closing `Speed`); head-on clashes have no victim. Cookie Run knocks cookies loose with it |

Set `ViewScale` on the game mode above 1 to pull the wide cameras back for a big arena. Name balls with `BallName` on the game state, and use `Shout` on the game mode for a big on-screen callout. `Shout` fills one replicated slot (`Callout`, `CalloutId` on the game state), so two shouts in the same frame show only the second: when an event can end the round in the frame it is announced, hold the end message back a second or so (Pins vs Balls does this in `EndRun`).

Per-game movement goes on the game's controller, never on a ball subclass or in a `DoBoost` override. Every ball is a `BP_Character` and every game uses the same roll, jump and boost code; a game only changes these class defaults on its controller (category Movement):

| Property | Default | What it does |
|---|---|---|
| `maxRollSpeed` | 1000 (500 on `BP_Minigame_PC`) | Top rolling speed |
| `Acceleration`, `Braking`, `GroundFriction` | 0 = keep the ball's 1000, 500, 5 | How quickly the ball picks up speed, stops and grips |
| `JumpZ` | 0 = keep 700 | Jump height |
| `AirControlOverride` | below 0 = keep 1.0 | Steering in the air |
| `bCanBoost`, `AbilityName` | on, "BOOST" | Whether the game has a boost, and its HUD label |
| `BoostPower` | 3.0 | Boost speed is `maxRollSpeed * BoostPower * 0.7` |
| `BoostFixedSpeed` | 0 = use `BoostPower` | A set boost speed instead |
| `BoostLift` | 0 | Upward hop added to the boost |
| `bBoostSteer` | on (off in Pins vs Balls) | Boost goes the way the player is pressing. With nothing pressed, or with this off, it goes where the ball is rolling, or where the camera looks from a stop |
| `BoostCarry` | 1.1 | Seconds the raised top speed lasts; 0 makes it a short lunge |
| `BoostCooldown` | 2.5 | Seconds between boosts; the HUD meter and the host's check both use it |

The boost is refused while the ball is `Frozen` (before the round, winner on show), so the meter can't be spent before play starts. The host sets `BP_Character.BoostHitUntil` for 0.45 s after a boost; a game that wants boosting balls to hit harder reads it in `ModifyLaunch` (Sumo does).

`bCanDraft` turns on the slipstream (rolling close behind another ball builds up to `DraftBonus`, 20%, more top speed; Cookie Dash uses it), and the shared HUD then shows its bar. `bSlopeSpeed` adds downhill momentum: rolling down a slope raises top speed by up to `SlopeBonus` (35%), fading over about a second afterwards. Both are worked out on the host and the owning machine from replicated positions, with no RPC.

For a game that ranks players live rather than by score (a race), set `Placement` on the player states during play and `bRankByPlace` on the game state: the shared scoreboard then lists players in place order under PLACES, and the HUD shows your place big with "UP TO 2ND!" pops. The game must still set the final placements before `FinishMinigame`. A controller that handles `IA_Move` itself must set `bCustomMove`, or the base handler moves the ball as well: Blueprint input bindings in a parent and a child both run.

The shared intro sweeps in from above `ArenaCentre` and ends level with the player's ball, so it needs open sky above the arena out to about 2200 x `ViewScale` units. Check it with captures along the path after building tall scenery.

To keep balls in without a visible wall, use hidden `StaticMeshActor` cubes that block only Pawn (see Hot Bomb's `Dock/SeaWalls`). Walls that depend on `BP_ArenaExtension` take the tag `ExtensionWall` (solid only when it is open) or `NoExtensionWall` (solid only when it is closed); only their collision is switched.

A game controller must keep `bAutoManageActiveCameraTarget` off (the base has it off; check after reparenting). With it on, the server's possess snaps a client's view back to its ball and the client misses intros and finales.

Call the parent event unless you mean to replace it. Set `ArenaCentre` to the middle of your playing surface: staging, respawns, the winner lift and the cameras all use it.

## Finale

For the moment that decides a game, set `FinalePoint` and then `bFinale` on the game state: every screen swoops to that point with widescreen bars until `bFinale` is cleared. Hot Bomb (`StartFinale`, `FinaleBoom`, `FinaleEnd`) is the example for a timed event, and Cookie Crumble (`StartFinale`, `Splash`, `FinaleEnd`) for a fall.

- Freeze the balls, and stop the game's own timers and rule events (no passing, no second explosion).
- Delay `EliminatePlayer` or `FinishMinigame` until the shot is over; those start the winner camera.
- Clear `bFinale` before finishing, and in `ResetArena` along with the finale timers.
- For slow motion, slow the effect itself (`BP_BombBlast.Slow`), not global time: dilation also slows the host's timers.
- Have a way back if the game is somehow still in play afterwards, so it can't hang.

## Optional pieces

- `BP_ArenaExtension` (in `Core`): place it in a map and tag actors `Extension`; they open only when there are `MinPlayers` or more. The opposite tag is `NoExtension`: actors shown and solid only while the extension is closed (Zombie Tag's inner fence). `ExtensionWall` and `NoExtensionWall` do the same for invisible walls, switching collision only.

## Turn-based games and custom pieces

Learned from Bowling (16 December 2026; since deleted, in git).

- **Avoid turns in a game for up to 12.** Bowling began turn-based and a full lobby waited about 6 minutes between goes. If each player only affects their own space, let everyone play at once.
- **A space per player without networking it:** spawn and simulate each player's props on their own machine from their player controller, and send the host only results. No lag and no replicated physics, but the host has to trust them. Show others with cheap replicated events (Bowling rolls a ghost ball).
- **Split screen** then shares one world, so offset each local player's copy far enough to be out of sight.
- **Actors that must stay local** call `SetReplicates false` in `BeginPlay`. Turning off Replicates on a `StaticMeshActor` child's defaults by script did not stop the host sending them.
- **Widgets for local players:** create them when play starts, not in the controller's `BeginPlay` (a second split-screen player isn't attached yet), and use `AddToPlayerScreen`.
- **The playing piece needn't be the pawn.** Leave the character frozen and spawn your own actor. Colour it from `BallIndex` and name it with `BallName`.
- **Own camera:** override `ChooseView` on a child of `BP_Minigame_PC`, call `SetViewMode` with a number of your own and set `CamGoal`, `CamLook` and `CamSpeed`. Also call `SetViewTargetWithBlend` whenever the view target isn't `Cam`: a joining client gets reset to its pawn after the shared code has set it once.
- **The shared HUD:** set `bHideCount` on the game state to drop "balls left" in a game with no elimination. Set `bHideGo` for a game that freezes everyone after the countdown (a get-ready of its own), so the shared "GO!" isn't shown while nobody can move. A Score module with a `Unit` still gives the scoreboard and `Shout` callouts.
- **Per-player history** goes on a child player state (call `ForceNetUpdate` after changing it, or it arrives late).
- **Scenery meshes** imported without `UCX_` hulls get one hull round the whole thing. Set them to no collision and put anything solid in a mesh with its own hulls.

## Games where nobody goes out

Learned from Zombie Tag (17 December 2026).

- **Leave `isPlayerAlive` alone if the player keeps playing.** The shared HUD, the spectator camera and `StartRound`'s player count all read it. Zombie Tag keeps its own replicated state on the ball (`bZombie`) and its own order of infection on the game mode.
- **Write the placements yourself, then call the parent `FinishMinigame`.** Several players may share a placement (every survivor is 1st). The base shows a winner only when exactly one player is 1st; override `DeclareWinner` if that one player shouldn't get the winner shot (the last one infected, when nobody survived).
- **A team result needs a title.** With no winner ball the results card said "DRAW!". Set `WinnerName` on the game state after the parent `FinishMinigame` and the card shows it instead ("THE DEAD WIN!"). `NewRound` clears it.
- **Decide touch on the host by distance, not by hit events.** A timer on the game mode comparing ball positions gave the same answer whichever machine saw the bump, worked for AI and players alike, and needed no RPC. Check it from the client's side anyway.
- **Per-ball speed is a replicated float applied in the ball's tick on every machine.** Simpler than `maxRollSpeed` on the controller when AI balls with no controller need a speed too, and the owner and the host stay in agreement.
- **Local effects can come from the replicated state.** The bite sound, green colour and glow are played by each machine when it sees `bZombie` change. No multicast.
- **Spawn round-to-round scenery as replicated actors with an expose-on-spawn variable** (`BP_ZT_Grave.Variant`): clients have the value by `BeginPlay`. The component must be Movable, or `SetStaticMesh` does nothing at runtime.
- **Rebuild anything that depends on the player count when the lobby closes** (override `StartMatch`, check `LobbyOpen` before calling the parent). At `BeginPlay` the count isn't known yet.
- **The how-to-play card lists Jump only if the controller's `bCanJump` is on** (it always listed it before).
- **Showdown without the lobby:** in Play In Editor, `net.AllowPIESeamlessTravel 1`, call `BeginMatch` on the game instance (`call_method('BeginMatch', (1, 2))`), then `servertravel` to the game's map. The round then runs as game one of a showdown: check `MatchPoints` after it and that it travels on. The game instance's variables can't be set from Python, so the playlist can't be forced.

## Games with roles

Learned from Pins vs Balls (16 December 2026).

- **Keep the shared character as the pawn when players still roll about.** A child of `BP_Character` with a replicated role that swaps meshes got prediction, jump and boost for nothing. Set speed per role on the player controller (`maxRollSpeed`), because the base controller writes `MaxWalkSpeed`.
- **AI can be that same character with no controller.** Turn on `Run Physics with No Controller` and have the game mode call `AddMovementInput`. Input scale also scales top speed, so an AI that must reach a speed needs an input of 1.
- **Override `ModifyLaunch`** on the character to change what a bump does between two roles without touching the shared bounce.
- **Actor scale doesn't replicate.** Replicate a size variable and apply it on every machine, or only the host sees big players.
- **A long or indoor arena needs its own intro camera.** The shared orbit and intro assume a round arena in the open.
- **A tiebreak is a child of the Score module** overriding `ModuleEnded`; the shared scoreboard still works.
- **Restrict a role by taking moves away, not by policing them.** Richard's playtest found pins jumping and boosting while down and throwing themselves into the gutter to win. Pins lost jump and boost, and a downed pin gets no input at all. Check what every role can do with every button, in every state (standing, knocked, between runs).
- **But don't police position every frame.** Holding pins on their spot with `SetActorLocation` each tick looked jumpy, and Richard wanted them to move freely. Fence a role in with collision instead: a hidden wall that blocks only one object type (Pins vs Balls' pin line blocks Pawn, and balls are Vehicles, so they roll through). Make the risky edges a rule with a cost (a gutter loses points) rather than a wall.
- **Split teams the moment players arrive.** Pins vs Balls queued everyone as a ball through the intro and moved the pins when the round began; Richard found it confusing and stuttery. Override `StageBall` to give each player their side and spot, so the ready check and intro already show it, and give each side its own intro camera.
- **Tell each side what to do, every time it changes.** The shared how to play card has a per-player hook on `BP_PlayerController_Base`: `HowCardTitle` and `HowCardText` replace the title and line for that player, and `bHowCardShow` shows the card during play as well as before it. Pins vs Balls sets them from the player's side and shows the card during each run's get-ready.
- **Two copies of one character can ignore each other** by object type: give one role a different object type (Vehicle) that ignores itself, and keep the other blocking it. Balls then pass through balls but still meet pins.
- **Put a cosmetic on the mesh the role shows, not on the capsule.** A role mesh that is animated on its own (a pin's waddle and topple) moves away from anything fixed to the capsule, and the ball's hat lean adds a second, unrelated motion. Pins vs Balls attaches the hat to `PinMesh` at a head point in that mesh's space (`BP_PvB_Character.PinHat`). Attach rather than place it each tick: physics moves a body after the actor ticks, so a placed hat trails it by a frame.
- **A knocked-out role can become a rigid body.** Pins vs Balls turns the pin model into a physics body on the host only and leaves the capsule with no collision and no movement, following the body so the camera and referee still work. Clients copy a replicated transform rather than simulating their own copy, because separate simulations drift apart. Disable movement every frame, not once: `BP_Character.ApplyFrozen` switches movement back on for any character that isn't `Frozen`, and gravity then pulled the client's capsule 100 units under the pin.
- **An AI chaser that aims where its target is gets dodged.** Aim where the target will be when you arrive (its velocity times the time to reach it), and let the chaser turn hard near the end. Pins vs Balls' giant ball did both and went from missing by 118 to within 36.
- **Put tuning numbers in variables on the game mode**, not literals in the graph, so a playtest note ("too slow", "too easy") is one default to change. Script tests can't change them on a running instance, though: set the class default and restart Play In Editor, or reach the state for real (Pins vs Balls' sudden death was tested by evening the scores before the last run ended).
- **A scenery mesh nobody could reach may become reachable.** The bowling hall had no collision because only the main lane was played on, until thrown pins left the lane and fell through the world. For a big imported room, use complex collision as simple rather than its single convex hull, then trace across the playing surface to check gaps such as gutters stay open.
- **Make a forced movement local.** The ball's auto-roll is added by its owning controller, like normal input, so it predicts smoothly on a client.

## Modules

Actor components on the game mode (rules, host only). Each is a child of `BP_MinigameModule` and can react to `ModuleSetup`, `ModuleStarted`, `ModuleEnded`, `ModulePlayerOut` and `ModulePlayerLeft`.

| Module | Does | Settings | Status |
|---|---|---|---|
| `BP_MGModule_Elimination` | Marks players out, ranks by order out, ends on the last one standing | | Built |
| `BP_MGModule_Score` | `AddScore(Controller, Amount)`, ranks by total | `Unit` | Built |
| `BP_MGModule_Timer` | Clock, finishes the game at zero | `Duration` (60 s) | Built |
| `BP_MGModule_Course` (in `Minigames/Race`) | Checkpoints, finish order, 30 s closing countdown, ranks the rest by progress | `FinishWindow` | Built. Needs `BP_Race_PS` as the player state |
| Turns | One player active at a time | | Not built |
| Rounds | Repeats play inside one minigame and totals it | | Not built |
| Roles | Per-player role that can change mid-game | | Not built |

Add a module when the first game needs it. Modules have no HUD of their own: the shared HUD shows the clock and the players left, and `WBP_ScoreHUD` shows a live scoreboard for any game with the Score module.

## Definition

`Content/BallMania/Minigames/Definitions/DA_MG_<Name>`. Every enabled definition in that folder is a game in the menu and the showdown playlist. **Nothing else keeps a list of games.** The list is read from the Asset Registry, and `Config/DefaultGame.ini` always cooks the `Minigames` folder.

| Field | Use |
|---|---|
| `DisplayName`, `Tagline`, `HowToPlay`, `ControlHints` | Menu and intro card |
| `Icon`, `AccentColour` | For menus and the intro card |
| `MapPath` (text) | Travel target. The map's World Settings set the game mode |
| `MinPlayers`, `MaxPlayers` | Filters the showdown playlist |
| `InputMapping` | The game's extra controls |
| `TeamSetup`, `SupportsSplitScreen` | Reserved; nothing reads them yet |
| `Enabled` | Off keeps a half-built game out of the menu and playlist |

`MapPath` is a plain string, so renaming or moving a map does not update it.

## Match layer

The match lives on `BP_BallMania_GI`, which survives map changes. `BP_MatchRules` picks the next game, turns placements into points and decides when the match is over.

| Rules | Next game | Ends |
|---|---|---|
| One game from the lobby | The one the host chose | After that game |
| Free play (map opened directly, for testing) | Repeats | When the host leaves |
| `BP_MatchRules_ShowdownCount` | Random, no repeat until all have been used | After N games |
| `BP_MatchRules_ShowdownFirstTo` | Same | Someone reaches X points |
| Board game (`MatchType` 4, base `BP_MatchRules`) | The board map, then a minigame from the playlist after every round, then the board again | The board's last round, or a piece reaching the goal |

Every finished game pays out cookies by placement: 10, 7, 5, 4, 3, 2, then 1 (`PointTable`). The total is `MatchPoints` on the player state. It builds up over single games and starts from zero when a showdown begins. The results card (`WBP_MinigameHUD`, one `WBP_ResultRow` per player) shows each player's payout and total.

The host picks the mode and starts the match in the [lobby](lobby.md). Each game then waits for everyone to arrive and goes straight into its countdown (or opens a ready check if the host turned one on), and when the match ends everyone returns to the lobby.

Maps change with `servertravel` and seamless travel, through `Minigames/Core/Transition`. Play In Editor needs `net.AllowPIESeamlessTravel 1` in the console.

In a board game a minigame's finishing order is only the next round's roll order (`GI.BoardResults`), and the board's spaces and tokens live on the Game Instance by ball colour. A minigame needs nothing extra for it, except that its results card shouldn't claim a showdown win. See [board-game.md](board-game.md#minigames-between-rounds).

## Adding a minigame

With the editor open and not playing, switch the Output Log command box to Python:

```
import sys; sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
from new_minigame import new_minigame
new_minigame("BallRace", "BALL RACE", modules=["Timer"])
```

This makes `Minigames/BallRace/` (game mode and a copy of the template map) and `Definitions/DA_MG_BallRace`. Modules are `Elimination` (the default), `Score` and `Timer`. Without Elimination, a fallen ball respawns instead of going out.

Then:

1. Build the arena in the map, and set `ArenaCentre` on the game mode to match.
1. Place 12 `Minigames/Core/BP_MinigameSpawn` markers where balls should start, at least 200 apart, on floor that is flat and clear of hazards and pickups. They are player starts, so snap them to the floor (the ball is placed 65 below the marker). A marker in the air gives a mid-air start. Balls take a random marker first, then each next as far as possible from those taken, so any number of players spreads out. Leave markers out only for a floating start (Cookie Crumble's drop onto the cookie); the fallback ring keeps balls `MinRingSpacing` (180) apart.
2. Build the game's rules, ending in placements and `FinishMinigame`.
3. Replace the pawn, controls or camera if the game calls for it.
4. Fill in the definition and tick `Enabled`.

The template (`Minigames/Template`, disabled) is the Cookie Crumble scenery with a flat round platform, and is playable as it is.

After editing a Blueprint graph or widget by script, restart the editor before trusting a play test. In a live session this led to two crashes and one blank main menu.

## Testing by script

To test by hand alone, use the dev menu and test players: [testing.md](testing.md). Play In Editor now sets `net.AllowPIESeamlessTravel 1` by itself.

- Set Play In Editor to two clients for anything networked, and set it back to one afterwards.
- Hold Enter for about 13 s to force past the ready check. Don't send Semicolon (debug camera).
- Check state on both machines, not only the host.
- To screenshot a brief effect, set global time dilation near zero on the server. This doesn't reliably slow the client. `CaptureGameViewport` shows what the player sees; `Capture` with the PIE world shoots from any camera.
- With two players the first elimination ends the game, so test mid-game behaviour with three or more. Hot Bomb's quick blasts followed by its finale are still untested.
- A script can't judge sound or feel. Say so, and play it by hand.
- `InputToolset.ApplyInput` with a PIE world drives that machine's player, client included. Short-lived states (a Pins vs Balls run lasts seconds) need waiting and acting in one script.
- Stop PIE before changing a Blueprint: adding a variable mid-session crashed the editor.
- **Test every ability from the client, not the host.** Sumo's dash passed its script tests for days because they pressed the key on the host; on a client it had never worked (see [networking](unreal/networking.md#movement-and-bouncing)). For each ability, check a server-side variable changed (`LastBoostTime` on the host's copy of the client's controller), not only that the client moved.
- **Test an ability with the keys pointing somewhere else.** The boost passed every script test because they held one direction and pressed boost. Rolling one way and boosting while pressing another launched the ball along its old roll, the input then cancelled the launch, and it stopped dead: Richard felt it at once. Test each ability while turning, reversing and with nothing held.
- **A ball over its top speed can't be steered by the engine.** `CharacterMovementComponent` skips its turn toward the input whenever the speed is over `MaxWalkSpeed`, so anything that eases top speed down (boost, slipstream, downhill momentum) took steering away while it faded. `BP_Character.KeepTurnSpeed` now does the turn in that case. A new effect that sets velocity or top speed needs a steering test while it runs.
- **Measure movement on clear, flat ground.** `Playground` near the spawn has ramps, walls and wander balls, and three test runs were spoiled by them before the ball was moved to open ground (2800, 2300, facing yaw 50) first. Log height and movement mode with the speed so a ramp or a wall shows up in the numbers. In the ball's tick, `GetVelocity` is already this frame's result from the movement component and `LastVelocity` is what went into it.
- **Two keys pressed by script on the same frame aren't a held key.** The boost reads last frame's movement input, so a direction key and boost sent together boost the old way. Start the direction key, wait until `GetCurrentAcceleration` has changed, then press boost.
- **Settings can fork an ability as surely as code.** After Sumo's dash became the shared boost, `BP_Sumo_PC` still set a fixed speed, a hop and no carry to imitate the old dash. Later fixes to the boost (carry, steering while it fades) act on a raised top speed on the ground, so they never reached Sumo, and it looked as if Sumo had the old code. When changing a shared ability, compare each game controller's class defaults against the base (`BlueprintDslToolset.Diff` of two controllers lists them) and test the change in every game that overrides one.
- **Don't give a game its own copy of a shared ability.** Sumo's dash was a separate `DoBoost` override with its own sound, cooldown timer and server event. It drifted: different sound, no burst, and the shared input handler still ran the meter before the round. If a game needs the ability to behave differently, add a property to the shared code and set it on the game's controller.
- To measure rubber-banding, set `NetEmulation.PktLag 50` and `p.NetShowCorrections 1` on both worlds and count `Server: Error for` lines added to `Saved/Logs/BallMania.log` during the move. Zero is the pass mark.
- A marker's height is part of the test. `StageBall` puts the ball 65 below the marker, so a marker must sit 92 above the floor; one Sumo marker sat on the floor and started its ball inside the deck. Check every marker's height above a trace, not only that it is over ground.
- Check a saved map against the doc that describes it. Crumble's wider cookies were described in the docs but the map had never been saved with them, so the playtest ran on the old narrow ones.

## Status

| Work | Status |
|---|---|
| Definition class and game list | Built |
| Base game mode, game state, player state, controller, HUD | Built |
| Elimination, Score and Timer modules | Built. Score and Timer were tried in a temporary game, since removed |
| Cookie Crumble and Sumo moved onto the bases | Done |
| Free play, showdown rules, seamless travel | Built. A two-game showdown ran with two players |
| Lobby: pick a game or a showdown, ready check, return afterwards | Built. A single game and a five-game showdown ran with two players |
| Template map and `new_minigame` | Built |
| Cookie Run rebuilt with Score and Timer | Built. Ran with two players, launched from the lobby |
| A game with its own playing piece, controls and camera | Done: Bowling (tested by script only, deleted 16 December 2026; in git) |
| A game where nobody goes out, with AI opponents | Done: Zombie Tag (17 December 2026, tested by script only) |
| Board game: a minigame between rounds sets the roll order | Built 19 December 2026. Ran with three and four players, launched from the lobby too (tested by script only) |
| Standings screen | Not started |

Not tested: playing by hand, the first-to-X rules, more than two players, a player joining or leaving mid-match, network lag, split screen, Standalone or a packaged build.

Known limits:

- The results card is ordered by this game's placing, not by cookie total.
- The first game of a match is picked before the player count is known, so `MinPlayers` and `MaxPlayers` don't filter it. Free play ignores them too.
- With Score, a late joiner is ranked along with everyone else.
- The order of games in the menu can differ between sessions.
