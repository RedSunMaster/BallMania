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
- `LaunchCharacter` isn't predicted, so `ClientAuthorativePosition=true` is set in `DefaultEngine.ini` to stop the server snapping clients back after a boost or bounce. A competitive mode would need a C++ movement component with saved launch moves.
- See the remaining network problems in [implementation.md](../implementation.md#problems-found).
- Test with **Network Emulation** (Play settings) at realistic latency, with two clients bumping each other. This is where rubber-banding will show.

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
