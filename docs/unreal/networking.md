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

  Host and AI balls launch at once. A game that calls `LaunchCharacter` itself on a remote ball still gets the old 0.7 s trust, counted in `LchLegacy`. Prefer `LaunchCharacter_Multicast`. Measured two-ball bumps: 0 corrections in the 600 ms after the hit at 0, 50 and 150 ms. Three-ball piles still show some (peak 90 cm at 50 ms). Details: [Saved/collision/report.md](../../Saved/collision/report.md). Movement that isn't a launch (setting velocity, teleporting) must still set `TrustUntil` itself. A competitive mode would still need a C++ movement component with saved launch moves.
- **Why launch on the ack, and why move to the client's location.** A reliable RPC and the owner's next moves arrive in the order they were sent, so the ack comes before the first move that already contains the launch. Launching the host's copy as soon as the bump is judged made it a full round trip ahead of the owner, and the head-on corrections reached 475 cm. Corrections the host sent before the ack also wiped out the client's own launch. Moving to the client's reported location and holding checks for that short window fixed both.
- **Bumps are judged by a referee, not by the first `OnComponentHit`.** `OnComponentHit` on the host only reports the pair to `Core/Characters/BP_BumpReferee`, which judges at the end of the frame. It reads each ball's recent history at a time both owners have reported. A remote ball's age is estimated as ping/2 + 0.02 s, the client's move-send interval, measured; the remaining skew is 3 to 16 ms. Contacts that share a ball are weighed together: ties within 20 ms are shuffled, a ram beats a head-on touch, and each ball takes part in one bump per group. When a third ball near the pair has a laggier owner, the decision waits for the age difference plus 0.04 s, at most 0.2 s. Use the velocity from before the contact (`BmpFreeVel`), not after it: the host's copy of a remote ball is already blocked when the hit fires, and using it flipped who was named the victim.
- **The host checks boosts.** `Server_Boost(Velocity, ForBall)` refuses a boost if the ball is not the sender's current pawn, if boost is off, if it comes more than 0.1 s before the cooldown ends, or if `CanUseBoost` says no (`Frozen`, `bCustomising`, or a game's own override). The speed comes from the host's settings; only the client's direction is used. A refusal sends `Client_BoostRejected`, which ends the predicted boost and resyncs the meter. Before 21 December an over-speed request of 9999 was stored as the boost speed (max walk 7202).
- An ability the client starts must reach the host through an event set to **Run on Server**. Sumo's `Server_Dash` (since replaced by the shared `Server_Boost`) was a plain event: a client launched itself locally, the host never dashed it, and the host then dragged the client back (the "freezing" in the v1.5 playtest). The name doesn't make it an RPC, and the Blueprint DSL doesn't show replication: check with `BlueprintToolset.GetEventReplication` after writing one.
- Turning costs speed in `CharacterMovementComponent` (ground friction blends velocity toward the input direction and shortens it), which made weaving a brake. `BP_Character.KeepTurnSpeed` gives the lost speed back for turns up to 90 degrees, fading to nothing by 120, on the host and the owning client. It is skipped while riding, frozen, in the air or just after a bounce.
- **Don't change a player's movement on the host outside its moves.** The host replays each client move with the same input; anything else that alters velocity or speed there (a tick that adds speed back, a top speed worked out from the current velocity) makes the host's result differ and it corrects the client. Do it on the machine that moves the ball (`IsLocallyControlled`, or the host for AI), and compute per-move values from the input, not from the velocity. In Pins vs Balls, fixing two such cases (`KeepTurnSpeed` on the host, `MaxWalkSpeed` from velocity) took a weaving client ball from 47 corrections a run to 3 with no lag.
- `p.NetShowCorrections 1` logs every correction as `*** Server: Error for ... is N` (N in units); `Tools/mp_test/pvb_lag.py` counts them for one run at a chosen lag.
- See the remaining network problems in [implementation.md](../implementation.md#known-problems).
- Test with **Network Emulation** (Play settings) at realistic latency, with two clients bumping each other. This is where rubber-banding will show.
- **Count ignored frames as well as corrections.** Zero corrections means nothing while checks are off. `Tools/mp_test/collision_referee.py` records both, per ball, in the 600 ms after each hit, plus the hand-off counters (`LchAcks`, `LchTimeouts`, `LchLegacy`, `LchSnaps`, `LchHeldFrames`).
- **Use fixed inputs to judge fairness.** Push each ball in a set direction from a set start, every frame, on the machine that owns it. Drivers that steer from what they see steer by stale positions and create their own bias. Place balls again until every copy is within 3 cm of its start: moves still in flight can shift a freshly placed client ball by tens of centimetres. Moves in flight across a placement also cause large corrections outside the trial (hundreds to thousands of cm); don't count those.

[Networked Physics](https://dev.epicgames.com/documentation/unreal-engine/networked-physics-overview) (Predictive Interpolation, Resimulation) applies to physics-simulating actors, so it doesn't affect the character. It matters if footballs, pins or similar become simulated objects. Resimulation on a pawn needs C++.

The **Mover** plugin is still Experimental in 5.9. Stay on `CharacterMovementComponent`.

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
