# Minigame framework

How minigames plug into Ball Mania. **Status, 15 December 2026: built.** Cookie Crumble, Sumo, Hot Bomb, Pins vs Balls, Zombie Tag, Lightning Rod, High and Dry, Rock Paper Stampede, Mole in One, Shade Parade and Meltdown run on it (Cookie Run was deleted and Cookie Dash disabled with all its maps deleted on 21 December 2026 because Richard found them not fun; a similar mode or race rework may come later). It has only been tested by script in Play In Editor, not played by hand. See [Status](#status).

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

- `Placement`: 1 is first, 0 means unranked (no match points). Players who tie share a number (e.g. `1, 1, 3`). This stays unchanged after a tie-break.
- `ResolvedRank`: strict `1..N` finishing order after any tie-break (0 for unranked late joiners).
- `ResultText`: shown on the results card ("Survived", "Out", "5 points").
- `CookiesWon`: the cookies paid out for this game, set by the match rules from `ResolvedRank`.
- `RollFace` (`0..6`) and `RollState` (`0` none, `1` rolling this round, `2` still tied, `3` settled; `4`, the old random draw, is no longer used), `bRollWaiting` (still has to press to throw) and `RollThrownAt`: replicated tie-breaker die state for the results screen.

The match layer reads only the resolved order, so higher-wins, lower-wins and no score at all work the same way. `TeamIndex` exists but nothing uses it yet.

`FinishMinigame` ends the modules and hands the places to `BP_ResultsRollOff` (host only). When the order is settled, at once if nobody is tied, it calls `FinishResults`, which names the winner, pays the match rules and schedules travel. It does nothing unless the game is in play, so calling it twice is harmless.

#### Tie-break dice roll-off

Built 21 December 2026; **tested by script only**, never played by hand. When two or more ranked players share a `Placement`, `BP_ResultsRollOff` (added to the game mode on the host only) settles one strict order, `GS.FinalOrder` and `PS.ResolvedRank`, before cookies, shards, board bonuses or travel run. Each tied player throws their own die (Richard, 21 December 2026): the results card shows `WBP_PromptLine` "Press {jump} to roll!" (Space, Enter, Cross or A, the board's roll keys), `BP_Minigame_PC.RollOffKeys` sends `Server_RollOffThrow`, and the host picks the face (1 to 6) when the throw arrives, so a client can't choose it. Each split-screen seat presses for itself. Dev test players (F6) press for themselves after 0.8 s.

- **Who rolls:** only the tied players, and a tied group is settled among its own members, so groups never swap. In board minigames every tied group rolls, because every place sets the turn order. Elsewhere a group rolls if it starts at 1st to 6th, where the cookie table (`10, 7, 5, 4, 3, 2, 1`) differs; a tie starting at 7th or lower pays the same either way and is settled by a silent server shuffle with no dice. This split is the builder's choice and waits for Richard to confirm.
- **Flow:** announce (1.1 s), then the throw stage, which waits for every tied player to press (there is no timeout: the computer never throws for a player); each die tumbles for 1.3 s from its own throw, and the reveal (1.0 s) starts 1.4 s after the last throw. Higher roll wins. Players still tied throw again, with no limit on rounds and no random draw, until every place has one player (Richard, 21 December 2026). Before each round every key is turned into 7 × (number of same-place players below it), then the face is added, so a later roll never overtakes an earlier higher one and the key stays small however many rounds there are.
- **Timing:** an untied game is unchanged (10 s results). After a roll-off the card stays `PostRollOffSeconds` (6 s), so a two-player tie settled in one roll takes about 9.5 s plus however long the players take to press.
- **Leavers and late joiners:** a player who leaves is dropped from the roll-off; a partner left alone settles without rolling. A late joiner has `Placement` 0, never rolls, gets nothing and is left out of the board order (the board adds them last). A leaver during the announce and during the throw stage (partner left alone: no die, no throw needed), and a local split-screen seat added during the announce, have been tested. A player who never presses holds the results screen: there is no timeout, by design.
- **Winner:** `DeclareWinner` now runs after the roll-off, from `FinishResults`, and crowns `GS.FinalOrder[0]`. If that player has no ball left, the title reads "NAME WINS!" and they still get the round win. This also changes untied rounds whose sole winner had no ball: they used to show "DRAW!" or "EVERYONE FELL".
- **Replicated state:** `GS.RollOffState` (`0` none, `1` announce, `2` throwing and rolling, `3` reveal, `5` done; `4` is no longer reached), `GS.RollOffRound`, `GS.RollOffStepAt`, `GS.bRollOffDraw` (always false now), `GS.FinalOrder` (ranked players only); `PS.ResolvedRank`, `PS.RollFace`, `PS.RollState`, `PS.bRollWaiting`, `PS.RollThrownAt`.

**What a minigame needs to do about ties.** Nothing extra to break them: keep setting `Placement` (shared numbers for ties) before calling `parent.FinishMinigame`, or use the Elimination or Score modules. Don't roll dice, pay cookies or change `Placement` yourself. Games that already break ties their own way (Pins vs Balls sudden death, the board end in `RankBoard`) give distinct places and never trigger a roll-off. A game must take care of these:

- With a tie, `WinnerBall`, `WinnerName`, `RoundWins`, `CookiesWon`, `MatchPoints` and the board order are set seconds after `parent.FinishMinigame` returns, not during it. Don't read them straight after that call. Zombie Tag sets its team title there, which still works because it only fills an empty title.
- An override of `DeclareWinner` should crown `GS.FinalOrder[0]` or the player with `ResolvedRank` 1. Meltdown calls the inherited `PickWinnerPS` and moves the results camera without teleporting the winning pawn. Counting shared places can leave the title empty after a tie for first.
- Don't add variables named `FinalOrder`, `ResolvedRank`, `RollFace`, `RollState`, `RollKey`, `RollDrawOrder` or `RollOff*` to a child game state or player state. Check the child and parent separately with `ListVariables`. The Meltdown draft had a duplicate declaration, removed before installation. Only the parent owns the live field.
- In a team win, the dice still split the shared place: Zombie Tag survivors who all lived roll for 1st, 2nd and 3rd cookies under a "SURVIVORS WIN!" title.
- A custom results or split-screen view should show `GS.FinalOrder` and `PS.ResolvedRank`, and can draw the dice from `GS.RollOffState`, `PS.RollFace` and `PS.RollState`.

## What the bases provide

All in `Content/BallMania/Minigames/Core/`.

| Piece | Asset | Job |
|---|---|---|
| Definition | `BP_MinigameDefinition` (data asset) | Describes one minigame |
| Game mode | `BP_Minigame_GM` (child of `BP_Base_GM`) | Ready check, countdown, staging, `FinishMinigame`, leavers, late joiners |
| Tie-break | `BP_ResultsRollOff` (actor component) | Host-run dice roll-off in which tied players press to throw; produces `GS.FinalOrder` and `PS.ResolvedRank` |
| Game state | `BP_Minigame_GS` | Replicates phase, countdown, definition, match progress, clock, winner and roll-off state |
| Player state | `BP_Minigame_PS` | Ball colour, placement, resolved rank, roll-off die state, result text, round wins, match points; carried between maps |
| Controller | `BP_Minigame_PC` | Pause, the game's input mapping, orbit, intro, spectator and winner cameras, sounds, split-screen HUD creation |
| HUD | `UI/WBP_MinigameHUD`, `UI/WBP_ResultRow`, `UI/Widgets/WBP_RollDie`, `Lobby/WBP_Ready` | Intro card, countdown, ready check, results + roll-off dice, showdown standings |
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
| `OnBump` | Does nothing. Called on the host when one ball rams another (`Initiator`, `Victim`, closing `Speed`), after both balls have been launched; head-on clashes have no victim. Since 21 December 2026 the shared bump referee decides the bump first (see "Bumps and launches" below). Cookie Run (deleted 21 December 2026) knocked cookies loose with it |
| `ChooseBumpContact` | Off unless `bUseBumpContactHook` is set. When several balls hit the same victim in one decision, the referee calls it with the victim, the other balls and, for each one, its contact time, velocities, closing speed and imbalance, plus the index it would pick. Return an index to credit that ball, or a negative number for a plain bounce with no credit. The base returns `DefaultIndex` |

Set `ViewScale` on the game mode above 1 to pull the wide cameras back for a big arena. Name balls with `BallName` on the game state, and use `Shout` on the game mode for a big on-screen callout. `Shout` fills one replicated slot (`Callout`, `CalloutId` on the game state), so two shouts in the same frame show only the second: when an event can end the round in the frame it is announced, hold the end message back a second or so (Pins vs Balls does this in `EndRun`).

Per-game movement goes on the game's controller, never on a ball subclass or in a `DoBoost` override. Every ball is a `BP_Character` and every game uses the same roll, jump and boost code; a game only changes these class defaults on its controller (category Movement):

| Property | Default | What it does |
|---|---|---|
| `maxRollSpeed` | 1000 (500 on `BP_Minigame_PC`) | Top rolling speed |
| `Acceleration`, `Braking`, `GroundFriction` | 0 = keep the ball's 1000, 500, 5 | How quickly the ball picks up speed, stops and grips |
| `BrakingFriction` | -1 = leave Character Movement alone | A non-negative value enables separate braking friction. Mole in One uses 0 so the ball coasts under `Braking` while `GroundFriction` still governs steering. |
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

**Boost rules (21 December 2026).**
- The boost key calls `TryBoost`. It checks `bCanBoost`, a valid pawn and `CanUseBoost(Ball)` before any cooldown is spent.
- To refuse boost in a game state of your own (a sinking ball, a sunk ball), override `CanUseBoost` on the game's controller and call the parent. The base refuses an invalid ball, a ball that is not the current pawn, a `Frozen` ball and a `bCustomising` ball.
- A `DoBoost` override that refuses no longer burns the meter: the cooldown is spent only if the base `DoBoost` ran.
- The host checks every boost again (`Server_Boost`) and works out the speed from the controller's settings, so the class defaults above are the only way to change boost speed.
- A game with its own boost key should call `TryBoost` rather than `DoBoost`, so the shared checks run.

**Bumps and launches (21 December 2026).**

- **Report, then judge.** `OnComponentHit` on the host reports ball-to-ball contacts to `Core/Characters/BP_BumpReferee` (one per level, spawned on demand, server only). The referee judges them at the end of the frame from each ball's recent history, read at a time both owners have reported, so a remote ball is no longer judged by where the host last saw it.
- **Several hits on one victim.** Contacts that share a ball are judged together. Ties within 20 ms are shuffled, a ram beats a head-on touch, and each ball takes part in one bump per decision. A head-on touch still spends both balls' 0.2 s cooldown, but no longer blocks a second attacker that hit in the same frame.
- **Strength.** The launch formula is the old one, using each ball's own bounce settings and `BumpScale`.
- **Order of calls.** Then `ModifyLaunch` on each ball, `LaunchCharacter_Multicast`, and `OnBump` if one ball rammed the other.
- **Launch through `LaunchCharacter_Multicast`, on the host.** It hands a remote ball's launch to its owner first and keeps movement checks on except for a short hold (see [networking](unreal/networking.md#movement-and-bouncing)). Calling `LaunchCharacter` directly on a remote ball, or setting `TrustUntil` before the launch, turns checks off for 0.7 s, as before, and shows up in `LchLegacy`.
- **Where games stand.** Rock Paper Stampede and Mole in One still override `OnLaunched` with their own trust windows and don't call the parent, so they don't get the hand-off yet. High and Dry and Lightning Rod set `TrustUntil` before their launches. What each would need is listed in `Saved/collision/report.md`.
- **The contact hook is opt-in.** Set `bUseBumpContactHook` on the game mode and override `ChooseBumpContact` (table above) to decide credit yourself, for example to credit the first tagger in a tag game.
- **Lessons.**
  - Judge a bump from both balls' samples at the same moment, using the velocity from before contact. The host's copy of a remote ball has already been stopped by the hit when `OnComponentHit` fires.
  - Decide all contacts of a frame together, not first-come.
  - A game's private launch queue and the shared hand-off launch twice: Shade Parade's had to be removed.
  - A short hold after a remote launch still beats none for piles of three: without it, three-ball corrections rose from a peak of 90 cm to 317.
  - But it costs a game that never needed it. Shade Parade's devil throw went from 0 corrections and no hold to 14 held frames and 2 corrections of 21 cm.

`bCanDraft` turns on the slipstream (rolling close behind another ball builds up to `DraftBonus`, 20%, more top speed; `BP_MG_Race_PC` uses it), and the shared HUD then shows its bar. `bSlopeSpeed` adds downhill momentum: rolling down a slope raises top speed by up to `SlopeBonus` (35%), fading over about a second afterwards. Both are worked out on the host and the owning machine from replicated positions, with no RPC.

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
- **Shared layers (21 December 2026, tested by script only).** `BP_Minigame_PC.EnsureResultsHUD` runs from BeginPlay and retries from Tick until the local controller has an attached user and all four widgets are on that player's screen. Use the existing `HUD` (Z 0), `OwnedScore` (1), `OwnedBriefing` (4) and `ReadyWidget` (5). Pause uses 10. For an extra layer, create once in the local `UpdateKeys` override, preserve the parent call, use self as owner, check attachment and remove the layer on EndPlay. The board and Sumo controllers do this.
- Avoid scanning all score widgets during travel. A detached previous score can still resolve to the new controller through the same LocalPlayer. Shade Parade, Meltdown, Up and Away and Rock Paper Stampede still have their own shared-layer moves. The score widget now removes a stale copy when a different `OwnedScore` is present. Keep game-specific layout and gameplay when retiring those moves. The ready strips share one portrait studio per world. The primary strip fills missing results portraits for seats that missed ready-up.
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
| `BP_MGModule_ZonePay` | `PayForZ` for height or `RankDistances` for a sampled zone | `RankPay`, `DistBands`, `LagComp` | Distance is opt-in. See Shade Parade |
| `BP_MGModule_Course` (in `Minigames/Race`) | Checkpoints, finish order, 30 s closing countdown, ranks the rest by progress | `FinishWindow` | Built. Needs `BP_Race_PS` as the player state. Kept on disk for a later race rework after Cookie Dash's maps were deleted on 21 December 2026 |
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

The host picks the mode and starts the match in the [lobby](lobby.md). Each game then waits for everyone to arrive and shows the briefing screen until the host holds start (or opens a ready check if the host turned one on), and when the match ends everyone returns to the lobby.

Maps change with `servertravel` and seamless travel, through `Minigames/Core/Transition`. Play In Editor needs `net.AllowPIESeamlessTravel 1` in the console.

In a board game the finishing order determines the next round’s roll order and bonus dice (`GI.BoardResults`), and the board's spaces and tokens live on the Game Instance by ball colour. A minigame needs nothing extra for it, except that its results card shouldn't claim a showdown win. See [board-game.md](board-game.md#minigames-between-rounds).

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

For a contested seat, record the closest approach on the server for each pawn as well as the winning time. In [Up and Away](minigames/up-and-away.md#playtest-notes), identical scripted inputs sometimes took one ball inside the 30 cm radius while the other stopped at 35–38 cm. An unbiased draw on identical synthetic arrivals can coexist with a strong advantage in motion. Preserve failed runs, including runs with no entrant. Separate corrections during forced positioning from the movement window and count the lines where checking was disabled. Check a carried pawn throughout the ride. A frozen pawn can keep submitting moves while its position is set from the animation clock.

To test by hand alone, use the dev menu and test players: [testing.md](testing.md). Play In Editor now sets `net.AllowPIESeamlessTravel 1` by itself.

- Set Play In Editor to two clients for anything networked, and set it back to one afterwards.
- Hold Enter for about 13 s to force past the ready check. Don't send Semicolon (debug camera).
- From 21 December 2026 a game with the ready check off waits for the host: nothing starts by itself. Hold Enter on the host for a second (`InputToolset.ApplyInput`) or call `StartMatch` on the game mode. A script that used to wait for the countdown will now wait for ever.
- `ReadySeconds` and `bDevHeld` can't be set from Python on a running instance. With HOLD THE START saved on, `CountdownStep` skips `CheckAutoStart`; call `CheckAutoStart` on the game mode a few times to step it.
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
- **Guard every cached actor and every cast at a map change.** On 21 December 2026 the roll-off suite's board cases logged 10 `Accessed None` errors from the shared `WBP_MinigameHUD` (`UpdatePhase2Text` fed `Show` an `and` of the player-state cast's success and `bRollWaiting`: an `and` reads both, so a failed cast still read `bRollWaiting`), 1,386 from `BP_HD_GS` (its beach timer kept drawing actors it had cached at BeginPlay after they were destroyed for the travel back to the board) and one from `BP_LR_PC` (a pending-kill game state passed its cast). Each now checks first: the HUD sets `RollWaitShown` inside `if _bsuccess`, High and Dry draws each site, star and ring through its own event behind `IsValid`, and Lightning Rod's tick adds `IsValid` on the game state. Run the roll-off `modes` suite (`Tools/mp_test/rolloff.py`, `SUITE = "modes"`) after touching a results or travel path: it draws a random game for each board case, so run it more than once.
- Check a saved map against the doc that describes it. Crumble's wider cookies were described in the docs but the map had never been saved with them, so the playtest ran on the old narrow ones.

- **A hidden spawn is still a spawn.** `GetAllActorsOfClass` includes both sets of markers even after `BP_ArenaExtension` has hidden one. Give each marker a unique tag including layout and slot. Deal by rank in sorted `BallIndex` order, since the indices can have gaps and index zero can be a client. Repeat the deal when the roster closes.
- **For simultaneous moving targets, sweep relative motion.** Find the closest point to the origin on the segment from `Aprevious - Bprevious` to `Anow - Bnow`. Checking two independent segments also counts paths that crossed at different times. Initialise both previous positions after staging.
- **Bound movement trust and measure disagreement.** A packet can arrive before the next character tick. On the server, set both `bIgnoreClientMovementErrorChecksAndCorrection` and `bServerAcceptClientAuthoritativePosition` immediately for a specific launch or thaw, then clear both at expiry or rejection. Override any inherited renewable launch deadline. Stampede grants at most 0.8 s followed by 0.35 s of normal movement checks. Proximity cannot renew trust. Reject implausible speed and displacement before scoring. Log both ends of the window. Report correction counts, replay error and simultaneous owner/server position gaps separately. A gap includes transport delay and can grow even when corrections are suppressed.
- **Check the owner’s viewport for personal callouts.** The shared `Pop` event is local. Mole in One replicates skip count and sink time on the ball. Its controller waits until it belongs to a local player and retries until `AddToPlayerScreen` succeeds. Offset the root of each pop because the pill animates its own translation. A ball can still slow enough to score inside a cup, so count a skip only on exit.
- **Test simultaneous arrivals and network timing separately.** Collect eligible players before paying anyone. Estimate entry time and shuffle exact ties on the server. Mirror the starts with identical owner inputs and record scores by machine. Server order can still favour the listen host. Record when Character Movement checks are disabled, compare positions during and after launches and count corrections after checks resume. Dev lag is one way.
- **Copy positions used as test baselines.** A Vector returned by `get_editor_property` can refer to live Blueprint storage. Snapshot it with `unreal.Vector(*value.to_tuple())` before waiting for the next target.
- **Keep scoring and paint together.** Shade Parade calls the same server-clock path for both. A round mesh is a polygon. Test the projection onto the nearest edge normal against its apothem if the visible edge must be exact. Keep the ranking distance radial. Compare each machine's actual mesh transform with the expected position at its draw timestamp, then compare the time-aligned residuals across machines.
- **Distance pay is called explicitly.** For each zone shuffle the eligible roster on the host, sample one distance per entrant into `DistancesMM` (negative outside) and call `RankDistances`. Read `Ranks` and `Amounts` in that same order. With empty `RankPay`, the first matching `DistBands` vector pays Y points within X centimetres. The caller updates `Centres` and `Radius`, handles eligibility, cadence and score writes, and can rewind the target with `RewindSeconds(Player)` (half ping capped at 250 ms when `LagComp` is on). Height callers need no changes.

### Judging moves of different ages

In [Rock Paper Stampede](minigames/rock-paper-stampede.md#networking), the server may see the host's current position alongside a remote move made roughly 175 ms earlier. At 620 cm/s that difference can exceed the 70 cm catch radius. A delayed sample can favour either player, depending on the direction of travel and what the game rewards. Record the age of each sample before concluding that one machine always wins.

1. **Store accepted movement on the server.** The reusable parts of `BP_RPS_Ball` are `ClearTrail`, `Remember(Point, Stamp)` and `ReadTrail(T0, T1)`. Keep parallel position and server-time arrays in strictly increasing order. Stampede retains ten samples at a nominal 20 Hz. Reject invalid movement before recording. Clear on spawn, teleport, rejection or eligibility change. After a reset, never interpolate across the boundary.
2. **Choose the time once per decision.** `BP_RPS_Ball.Track` uses server time for local players and AI. For remote humans it subtracts half of `PlayerState.GetPingInMilliseconds`, in seconds, capped at 200 ms. This estimates the sample age. Use the actual accepted move timestamp mapped to the server clock if available. Never trust an arbitrary client timestamp. Stampede’s `JudgeWindow` waits for the oldest valid latest sample across contenders, capped at 200 ms behind the current server time. Clip each pair to that common cutoff and its own available history. Start at the latest of the preceding common time, both oldest retained samples, each eligibility start and the rewind limit. Skip empty intervals. Interpolate each trajectory at both endpoints without moving live actors. A single sample can support a point check.
3. **Compare all competitors on the same basis.** For a contested zone payout such as Shade Parade, use one timestamp supported by all eligible contestants and evaluate the moving zone at that time too. A target already sampled on that clock must not be rewound a second time. For a race such as Mole in One, solve the time each trajectory first crossed the goal. Allow a bounded interval for equally early remote entries before finalising a place. Comparing separate pairs at different times can still favour the pair whose evidence arrives first.
4. **Keep the rules separate.** Stampede's `TryCatch` selects the interval. `SweepPair` solves first entry on the relative path. `ClearContact` rejects obstructed paths and a blocked line between the balls. The server gathers candidates, breaks rounded-microsecond ties by lottery, then rechecks eligibility before each award. A shared component should return valid samples, their timestamps and reset boundaries. The game still owns obstacle traces, eligibility, ties and pay. For moving blockers, sample their historical transform too or reject unverifiable hits. Stampede checks static obstacles only.
5. **Report movement and fairness separately.** Dev-menu packet lag is outbound on each peer. Simultaneous position gaps include transit. Also compare the accepted position against interpolated owner observations at the estimated move time. Keep the original gaps, correction lines, peak correction, stalls and rejected moves. Rotate the owning machine, index and start independently and mirror the assignments. Declare score and win limits before playing. Better alignment alone cannot prove fair outcomes or smooth movement.

Separate ordering, steering and collision. Stampede paid the earlier tested entry on all 18 synthetic crossings and all 18 live straight approaches. At 150 ms the host still won five of six local-view chases. Giving every driver the same delayed targets produced two wins each but left the host 27.6% ahead on points. At 50 ms the direction of the comparison changed. Measure which targets a driver chose, how old they were and how many points came from each kind of target. A winning driver can spend less time close to a target because a catch removes that target from consideration.

The shared character records both pawns’ `LastBounceTime` on a pair launch, even on a head-on hit with no `OnBump` victim. Check both signals and the actual Pawn channel before attributing an advantage to knockback. Stampede ignored that channel and recorded zero pair launches across 36 chases. Its scoring flings and moving boundary pushes still operated. Other games with blocking capsules can displace players before a history check ever runs.

In single-process PIE with one remote, `Log LogNetPlayerMovement VeryVerbose` records `ClientMove Time`, `TimeStamp … Accepted!` with pawn name and `ServerMove Time`. Join by move timestamp and compare positions. Use log wall time for transit and age at payment. A client timestamp has its own origin. The listen host has no incoming client move. With multiple remotes the anonymous move rows need more identification. Restore verbosity after the test. A fixed script on a common clock can isolate local target observations. A separate forced control must change the winner when the lag allowance is disabled. Shade Parade also counts ignored checks and measures owner gaps even when a single launch shows zero corrections.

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
| Cookie Run rebuilt with Score and Timer | Built, then deleted 21 December 2026 (Richard found it not fun; in git, a similar mode may come later) |
| A game with its own playing piece, controls and camera | Done: Bowling (tested by script only, deleted 16 December 2026; in git) |
| A game where nobody goes out, with AI opponents | Done: Zombie Tag (17 December 2026, tested by script only) |
| Board game: a minigame between rounds sets the roll order | Built 19 December 2026. Ran with three and four players, launched from the lobby too (tested by script only) |
| Shared results dice roll-off for ties | Built 21 December 2026, press-to-throw and no round cap the same day; tested by script only: free play, both showdown kinds and both board modes, two to twelve players, 150 ms lag on some cases, real key presses on host and client, split screen |
| Standings screen | Not started |

Script coverage varies by feature. A single game, a playlist change and a board round trip passed with the second local seat on the listen host and on a remote client after the [native travel fix](unreal/networking.md#local-players-on-a-remote-client). See [split-screen tests](testing.md#split-screen-tests). Physical controllers, a separate Standalone process and a packaged build remain unverified here.

Known limits:

- Shade Parade's `BP_SP_PC.FitScreens` sets ResultPanel opacity to zero for split seats. The roll-off can still wait for a throw while its prompt is invisible. Confirmed by script and screenshots on 21 December 2026. The per-game workaround remains in place.

- The results card is ordered by this game's placing, not by cookie total.
- `MinPlayers` and `MaxPlayers` filter every draw from 2 players up (21 December 2026): the lobby, the board and the dev menu set `GI.Expected` before picking, a lobby's chosen game that doesn't fit is swapped for a draw, and only the last fallback (no game fits) ignores the count. With 0 or 1 expected players nothing is filtered, for solo tests. The host menu still lists games that don't fit.
- With Score, a late joiner is ranked along with everyone else.
- The order of games in the menu can differ between sessions.
