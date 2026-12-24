# Networking

## Model

The server is authoritative. Clients send requests; the server decides and replicates the result.

- Check **Switch Has Authority** before changing score, spawning or destroying.
- Use **replicated variables with RepNotify** for state that late joiners must see. Note that in Blueprint the notify also runs on the server; in C++ it does not.
- Use **multicast** only for short-lived effects such as sounds and particles.
- **Server RPCs** work only from actors the client owns (its controller, pawn or player state).
- Don't trust values sent by a client.

## Local players on a remote client

UE 5.9 gives a remote machine one parent connection. Its extra local players use child connections. In a seamless controller swap the engine transfers the connection and `NetPlayerIndex`, but the client also matches the replacement controller to its local user by `LocalPlayerConnectionIdentifier`. Losing that identifier produces `BadChildConnectionIndex` and can disconnect the whole machine. The index in the log is not the missing identifier.

Ball Mania's `ABallSplitGameModeBase` in `Plugins/BallSession/Source/BallSession` overrides `SwapPlayerControllers`. For a valid replacement of a child controller it copies that identifier **before** calling the engine implementation. The engine still performs the swap for every player. This is independent of Steam and of `BP_Minigame_PS.ReceiveCopyProperties`, which carries score, BallIndex and appearance. Keep the native parent on `BP_Base_GM` only. Lobby, board and minigame modes inherit it. New maps with split players should use that hierarchy.

When upgrading the engine, compare `GameModeBase.cpp`, `PlayerController.cpp` and the child lookup in `NetConnection.cpp` before retaining the workaround. Repeat the [split-screen tests](../testing.md#split-screen-tests) on every map change. To remove the class, reparent the Blueprint back to GameModeBase and verify and save it **while the module is still installed**, then close the editor and rebuild without the two files.

## Replication system

Use the default replication system. **Iris is still labelled Experimental** and opt-in in the 5.9 [Iris documentation](https://dev.epicgames.com/documentation/unreal-engine/iris-replication-system-in-unreal-engine), and 12 players don't need it.

## Movement and bouncing

`BP_Character` uses `CharacterMovementComponent` with `LaunchCharacter`, plus server and multicast launch events.

- Keep the collision decision on the server.
- `LaunchCharacter` isn't predicted, so `ClientAuthorativePosition=true` is set under `[/Script/Engine.GameNetworkManager]` in **`DefaultGame.ini`**. `GameNetworkManager` is a Game config class: until 18 December 2026 these lines were in `DefaultEngine.ini` and did nothing (the loaded defaults were still `false`, tolerance 3, bandwidth 32000). Check with `getall GameNetworkManager ClientAuthorativePosition showdefaults` after an editor restart; `set` from the console doesn't change them. On its own this is **not enough**: the server only accepts the client's position while the two are within `MAXPOSITIONERRORSQUARED` (400, so 20 units), and a launch opens a bigger gap than that within a frame or two, so the server still corrects and the client stutters.
- **Launch hand-off (21 December 2026, tested by script only).** Until 21 December, `OnLaunched` on the host set `TrustUntil` 0.7 s ahead and turned movement checks off for that long, hiding every correction after a bump (about 95 ignored frames per hit). A launch of a remote human ball through `LaunchCharacter_Multicast` now goes to its owner first:
  1. The host calls `Client_ApplyLaunch` (owning client, reliable).
  2. The owner launches and replies `Server_AckLaunch(id, its location)` (Run on Server, reliable).
  3. On the ack, the host moves its copy to that location if the gap is plausible (at most 400 cm), then launches.
  4. Checks are held only while the launch is in flight and for half a round trip plus 0.05 s after the ack: about 8 frames per hit at 0 ms lag, 39 at 50 ms and 88 at 150 ms.
  5. With no ack, the host launches anyway after `clamp(RTT + 0.1, 0.15, 0.5)` s.

  Host and AI balls launch at once. A game that calls `LaunchCharacter` itself on a remote ball still gets the old 0.7 s trust, counted in `LchLegacy`. Prefer `LaunchCharacter_Multicast`. Measured two-ball bumps: 0 corrections in the 600 ms after the hit at 0, 50 and 150 ms. Three-ball piles still show some (peak 90 cm at 50 ms). Details: [Saved/collision/report.md](../../Saved/collision/report.md). The cap and Flatten transitions below leave movement checks enabled. A competitive mode would still need a C++ movement component with saved launch moves.
- **Why launch on the ack, and why move to the client's location.** A reliable RPC and the owner's next moves arrive in the order they were sent, so the ack comes before the first move that already contains the launch. Launching the host's copy as soon as the bump is judged made it a full round trip ahead of the owner, and the head-on corrections reached 475 cm. Corrections the host sent before the ack also wiped out the client's own launch. Moving to the client's reported location and holding checks for that short window fixed both.
- **Bumps are judged by a referee, not by the first `OnComponentHit`.** `OnComponentHit` on the host only reports the pair to `Core/Characters/BP_BumpReferee`, which judges at the end of the frame. It reads each ball's recent history at a time both owners have reported. A remote ball's age is estimated as ping/2 + 0.02 s, the client's move-send interval, measured; the remaining skew is 3 to 16 ms. Contacts that share a ball are weighed together: ties within 20 ms are shuffled, a ram beats a head-on touch, and each ball takes part in one bump per group. When a third ball near the pair has a laggier owner, the decision waits for the age difference plus 0.04 s, at most 0.2 s. Use the velocity from before the contact (`BmpFreeVel`), not after it: the host's copy of a remote ball is already blocked when the hit fires, and using it flipped who was named the victim.
- **The host checks boosts.** `Server_Boost(Velocity, ForBall)` refuses a boost if the ball is not the sender's current pawn, if boost is off, if it comes more than 0.1 s before the cooldown ends, or if `CanUseBoost` says no (`Frozen`, `bCustomising`, or a game's own override). The speed comes from the host's settings; only the client's direction is used. A refusal sends `Client_BoostRejected`, which ends the predicted boost and resyncs the meter. Before 21 December an over-speed request of 9999 was stored as the boost speed (max walk 7202).
- An ability the client starts must reach the host through an event set to **Run on Server**. Sumo's `Server_Dash` (since replaced by the shared `Server_Boost`) was a plain event: a client launched itself locally, the host never dashed it, and the host then dragged the client back (the "freezing" in the v1.5 playtest). The name doesn't make it an RPC, and the Blueprint DSL doesn't show replication: check with `BlueprintToolset.GetEventReplication` after writing one.
- Turning costs speed in `CharacterMovementComponent` (ground friction blends velocity toward the input direction and shortens it), which made weaving a brake. `BP_Character.KeepTurnSpeed` gives the lost speed back for turns up to 90 degrees, fading to nothing by 120, on the host and the owning client. It is skipped while riding, frozen, in the air or just after a bounce.
- **Don't change a player's movement on the host outside its moves.** The host replays each client move with the same input; anything else that alters velocity or speed there (a tick that adds speed back, a top speed worked out from the current velocity) makes the host's result differ and it corrects the client. Do it on the machine that moves the ball (`IsLocallyControlled`, or the host for AI), and compute per-move values from the input, not from the velocity. In Pins vs Balls, fixing two such cases (`KeepTurnSpeed` on the host, `MaxWalkSpeed` from velocity) took a weaving client ball from 47 corrections a run to 3 with no lag.
- **Don't change it on the owner outside its moves either (24 December 2026, tested by script only).** The host takes over the owner's position but never its speed. A brake in the owner's tick leaves the host's speed too high, and the next rejected move sends that speed back: the ball jumps forward. Put such a rule in `OnCharacterMovementUpdated`, using only the move's time step, input and speed. Mole in One went from 5.6 corrections a putt to 0 this way (`BP_MO_Ball.BrakeMove`). `BP_Character.KeepTurnSpeed` still has the fault for any ball over its top speed with a key held.
  - **Timers in such a rule:** use the owner's clock on the owner and add up the received moves on the host. Over 60 fps the owner redoes frames as one longer move, so adding up its moves counts time twice.
  - **A steady 60 fps hides this fault.** Cap the test at 44 or 30 fps.
  - **Bumps at high lag:** the referee's 0.2 s `Cooldown` is shorter than a 300 ms round trip, so one touch can be judged and launched twice. Not fixed.
- `p.NetShowCorrections 1` logs every correction as `*** Server: Error for ... is N` (N in units); `Tools/mp_test/pvb_lag.py` counts them for one run at a chosen lag.
- **Check frame lengths before blaming a game (23 December 2026, tested by script only).** A client moves for at most 0.125 s of a frame; the host accepts 1.75 times that (`p.NetServerMaxMoveDeltaTimeScalar`). A longer client frame leaves them apart by the extra time times the speed, and the mistake repeats in the log until the correction arrives. Count incidents as well as lines. Keep the default: at 1 the corrections mostly go, but one 0.19 s frame shortened a 12 m roll by over 1.2 m and a 6 fps client rolled 42% less far.
- **Judge a hit's angle from the hit result's `Location`,** not the actor's location afterwards. Within a long move the ball has already slid on, so host and owner can disagree.
- See the remaining network problems in [implementation.md](../implementation.md#known-problems).
- Test with **Network Emulation** (Play settings) at realistic latency, with two clients bumping each other. This is where rubber-banding will show.
- **Count ignored frames as well as corrections.** Zero corrections means nothing while checks are off. `Tools/mp_test/collision_referee.py` records both, per ball, in the 600 ms after each hit, plus the hand-off counters (`LchAcks`, `LchTimeouts`, `LchLegacy`, `LchSnaps`, `LchHeldFrames`).
- **Use fixed inputs to judge fairness.** Push each ball in a set direction from a set start, every frame, on the machine that owns it. Drivers that steer from what they see steer by stale positions and create their own bias. Place balls again until every copy is within 3 cm of its start: moves still in flight can shift a freshly placed client ball by tens of centimetres. Moves in flight across a placement also cause large corrections outside the trial (hundreds to thousands of cm); don't count those.

[Networked Physics](https://dev.epicgames.com/documentation/unreal-engine/networked-physics-overview) (Predictive Interpolation, Resimulation) applies to physics-simulating actors, so it doesn't affect the character. It matters if footballs, pins or similar become simulated objects. Resimulation on a pawn needs C++.

The **Mover** plugin is still Experimental in 5.9. Stay on `CharacterMovementComponent`.

**Moving scenery without sending positions** (Hey Presto's spotlights, 24 December 2026, quick check by script only): replicate a seed, a start time, a stop time and the stopping points, and work out the place from the server clock on every machine. Send the stop well before it is needed. When news changes the sum, keep the difference and let it die away, so nothing on screen jumps. Judge only what stands still.

**A new ball can be thrown out of the place you put it.** `RestartPlayer` makes it at a start spot. If a ball stands there, the engine takes that ball as its floor and throws the new one off (`JumpOff`) on its next move, wherever it is by then. After moving it, call `SetMovementMode` with Falling, which lets go of the floor (Hey Presto `PlaceBall`, 24 December 2026).

**Teleporting a predicted ball** (no game does this any more; Hey Presto was rebuilt without it on 24 December 2026, kept as a warning. Hey Presto's swap, 23 December 2026, tested by script only; it still failed in some cases):

- **`Ball` on `BP_Character` replicates its relative location.** If the host moves the mesh to hide lag, the owner gets that offset too and it is applied twice. Turn off "Component Replicates" on the game's own child ball, as `BP_HP_Ball` does. Move `HatPivot` and `NameTag` with it; they hang on the capsule.
- **A client's `GetServerWorldTimeSeconds` runs one trip late.** Add half the ping for anything that must happen at the same moment everywhere. Gate Crashers does it once per gate in `BP_GC_Frame.Pose` (`GateNow`). Use the same corrected clock for drawing and movement, or what is drawn and what is judged drift apart.
- **A correction already queued on the host can undo a teleport.** Stop the host's checks just before the move, not when it is sent.
- **A reliable message can arrive several frames before the replicated position it describes.** Send the position in the message and wait for the replicated one to match it.
- **Hold the host's checks early.** Stop them 0.25 s before the move. One sent just before it arrives just after it.
- **Replicate a stamp the owner confirms** (`SwapDone` on the ball). Watchers wait for it, with a time limit, before showing the ball.
- **Always send an answer, even "stay".** An owner that gets no message can't tell a cancelled move from a lost one.
- **While the owner's moves are paused the host's copy stands still** for everyone watching. Mark it as walking and carry it on at its new speed until the owner confirms.
- **A controller can survive a seamless trip back to the same game** and keep its last move number. Start new numbers above the highest any controller holds, or the first moves are ignored.
- **The host's old copy stays solid until it moves,** so other balls can still hit it.
- **Let one machine decide when a ghost ball is solid again.** In Hey Presto each machine decides for itself, at different moments. A ball that lands against another is then solid on the host and a ghost for its player, and one of them gets shoved or pulled back 56 cm. Not fixed yet: see `Saved/new_games/hey-presto/jump-options.md`.
- **Score every ball in the test,** not only the ones that moved. The parked ball's jump was missed until all three were scored. Count corrections until the balls settle, and keep every try.
- **Hide only the mesh, not its children.** `SetHiddenInGame` on `Ball` with "propagate" also switches the camera's hidden parts on again.

## Sessions and online services

Researched and set up on 15 December 2026. **Steam is wired in but untested.** See [lobby.md](../lobby.md#steam-and-join-codes).

- **Steam** (chosen): `Plugins/BallSession` (C++) makes lobbies, join codes and invites. `DefaultEngine.ini` turns on Online Subsystem Steam with the SteamSockets net driver, which relays connections, and falls back to the IP driver when Steam isn't available. App ID 480, shared by all developers, is enough for first tests.
- **Epic Online Services:** free, with NAT traversal and relay. Epic account login is limited to your organisation until [brand review](https://dev.epicgames.com/community/learning/tutorials/9VyP/unreal-engine-epic-online-services-signing-in) passes, and login without an Epic account (Device ID) appears to need C++ or a plugin.
- **LAN:** Steam has a LAN mode (`?bIsLanMatch` on the travel URL; [write-up](https://www.stevestreeting.com/2026/06/22/steam-friends-only-and-lan-games-in-unreal/)). A Steam-hosted game doesn't accept joins by IP.
- **Testing:** Steam doesn't run in the Play In Editor viewport. Use Standalone or a packaged build, on two machines with two accounts.
- **Without Steam:** join by IP still works, over a LAN, a virtual LAN (Tailscale, ZeroTier) or with UDP port 7777 forwarded to the host.
- **Release:** a Steam app costs [US$100](https://partner.steamgames.com/doc/gettingstarted/appfee); builds can then go to testers with [Playtest](https://partner.steamgames.com/doc/features/playtest) or [keys](https://partner.steamgames.com/doc/features/keys).
- A listen server gives the host a latency advantage. Dedicated servers cost money and need a source build of the engine.

## Further reading

- [Cedric Neukirchen's Multiplayer Network Compendium](https://cedric-neukirchen.net/docs/category/multiplayer-network-compendium/): still a good introduction. It states no engine version (pages are dated 2023 and 2024) and the pages checked don't cover Iris.
- The UE4 compendium slides linked on the board are superseded by the site above.


### Speed and Flatten, 22 December 2026, tested by script only

`BP_Character.SendMotion` takes a snapshot of desired scale and stop. For remote humans it sends reliable `Client_Motion`. The owner applies both before replying with just the sequence in `Server_MotionAck`. The host accepts only its current outstanding ID. Further requests update the desired values independently without moving the deadline. On acknowledgement or timeout the host commits the sent snapshot, then sends any change still needed. Host and AI apply immediately.

The timeout uses the launch RTT reader and clamps RTT plus 0.1 s to 0.15–0.5 s. The launch queue accepts a position and is cleared by a press, so it cannot carry this handshake. No location is accepted and the motion events never disable correction. An acknowledgement approximates the move boundary. Blueprint cannot replay saved moves with their original caps. Test overlapping boosts and delayed release under packet lag.

`ResetMotionRole` advances the sequence, clears both timers and the pending state and requests an owner reset. Call it while the old controller still owns the pawn. A reliable RPC cannot reach an owner that has already left. Measure ordinary rolling separately from teleports, spawn and scripted impulses. In two windows with alternating W and S, Sumo and Rodeo each gave zero server corrections at 0, 50 and 150 ms before and after the change. This short test says little about crowded play.

A pending press blocks new launches. Let a launch already accepted by the host complete its normal acknowledgement until the stop commits. Clearing that queue on reservation caused 35 corrections at 150 ms in the first overlap test. Clearing it on commit gave zero in the repeat. The shared `OnMotionFlat` hook now clears the queue on committed entry. The temporary bridge events have been removed. An external freeze still takes priority.

`BP_PlayerController_Base.bConfirmBoost` defaults to false. Rodeo opted in until 24 December 2026 (see below) so a remote owner waited for approval and received an owner-first launch instead of applying an impulse on a request that the host may refuse. At 150 ms the refusal test fell from 32 corrections with a 260 cm peak to zero. The request was rejected.

**An approved boost must reach the owner whole (23 December 2026, tested by script only).** Until this date only the host raised its top speed after an approved boost, so a client's boost was weaker and silent. Now:

1. The host sends `Client_BoostAccepted` just ahead of the launch. The owner starts the same `BoostCarry`, whoosh and camera kick.
2. The host stores the launch's id in `BoostPendingId` and starts its own carry in `ReceiveTick` once that id leaves `LchIds` (acknowledged or timed out), so both machines raise the limit over the same moves. If the ball is frozen or flat by then, there is no carry.
3. The launch keeps the ball's own rise or fall unless `BoostLift` is above zero.

Only `bConfirmBoost` games use this path. Waiting for approval still costs one round trip: at 150 ms one way a client is fast 0.35 to 0.6 s after the press, and about 0.04 s with prediction. Choose approval where a refusal is common (a prize changes hands in mid-boost), prediction where it is rare. Button It moved to prediction on 23 December 2026: with approval its two client balls took 31% of the points at 50 and 150 ms (8 rounds), with prediction 49% (10 rounds). It costs somewhat more correction lines at 150 ms. Rodeo followed on 24 December 2026 (quick check by script only): refusals turned out rare, at most one a round, and in a few scripted rounds approval left its clients with about a third of the steals ([figures](../minigames/red-rag-rodeo.md#easier-steals-a-bull-you-must-dodge-24-december-2026-quick-check-by-script-only-long-tests-pending)).

**Two traps found in review, 23 December 2026:**

- **`BP_Character.Ball` replicates its position, rotation, scale and visibility.** Don't read its current relative location as a resting place: another client can already hold the host's moved value. `Flatten` did, and left a remote ball up to 20 cm low on third machines after it popped up. Use the Blueprint's fixed value (`FlatMeshHome`). Test anything that moves this mesh with three machines, since two can't show it.
- **`GetServerWorldTimeSeconds` runs about one trip late on clients.** The engine takes the host's time as it arrives and adds nothing for travel. Everything on that machine agrees with itself, but at 150 ms one way a client's last 0.3 s or so before a deadline reaches the host too late.

To reproduce the motion checks open Rodeo and run `python Tools/mp_test/run.py Saved/new_games/red-rag-rodeo/fixes/motion_test.py`. The same scenario accepts Button It. Check its live hazards before interpreting results. It samples the real remote pawn and host, excludes setup teleports and records a separate respawn. The final Rodeo script found zero corrections in rolling, scale, Flatten, combined scale and Flatten, launch then Flatten and boost then Flatten at 0, 50 and 150 ms. A respawn at 0 ms recorded one 0.55 cm correction. The two other respawns recorded none.
