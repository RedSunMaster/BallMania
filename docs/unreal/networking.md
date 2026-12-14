# Networking

## Model

The server is authoritative. Clients send requests; the server decides and replicates the result.

- Check **Switch Has Authority** before changing score, spawning or destroying.
- Use **replicated variables with RepNotify** for state that late joiners must see. Note that in Blueprint the notify also runs on the server; in C++ it does not.
- Use **multicast** only for short-lived effects such as sounds and particles.
- **Server RPCs** work only from actors the client owns (its controller, pawn or player state).
- Don't trust values sent by a client.

## Replication system

Use the default replication system. **Iris is still labelled Experimental** and opt-in in the 5.9 [Iris documentation](https://dev.epicgames.com/documentation/unreal-engine/iris-replication-system-in-unreal-engine), and 12 players don't need it.

## Movement and bouncing

`BP_Character` uses `CharacterMovementComponent` with `LaunchCharacter`, plus server and multicast launch events.

- Keep the collision decision on the server.
- See the remaining network problems in [implementation.md](../implementation.md#problems-found).
- Test with **Network Emulation** (Play settings) at realistic latency, with two clients bumping each other. This is where rubber-banding will show.

[Networked Physics](https://dev.epicgames.com/documentation/unreal-engine/networked-physics-overview) (Predictive Interpolation, Resimulation) applies to physics-simulating actors, so it doesn't affect the character. It matters if footballs, pins or similar become simulated objects. Resimulation on a pawn needs C++.

The **Mover** plugin is still Experimental in 5.9. Stay on `CharacterMovementComponent`.

## Sessions and online services (not yet verified for 5.9)

- Local testing needs no online service.
- For friends-only online play, the usual route is a listen server with session nodes on top of Steam or Epic Online Services.
- Research the current plugin choice (Online Subsystem or Online Services) before starting the backend cards. The 5.9 release notes don't settle it.
- A listen server gives the host a latency advantage. Dedicated servers cost money and need a source build of the engine.

## Further reading

- [Cedric Neukirchen's Multiplayer Network Compendium](https://cedric-neukirchen.net/docs/category/multiplayer-network-compendium/): still a good introduction. It states no engine version (pages are dated 2023 and 2024) and the pages checked don't cover Iris.
- The UE4 compendium slides linked on the board are superseded by the site above.
