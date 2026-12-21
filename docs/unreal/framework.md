# Gameplay framework

Updated from the Trello resource cards. Class roles have been stable across UE5; this is general engine knowledge and was not re-checked page by page against 5.9 documentation.

| Class | Exists on | Put here |
|---|---|---|
| Game Mode | Server only | Rules, win conditions, spawning, round timer control |
| Game State | Server and all clients | Shared match state: time remaining, round phase, `PlayerArray` |
| Player State | Server and all clients | Per-player public data: name, score, tokens |
| Player Controller | Server and the owning client | Player-wide input, client-to-server requests, camera and local logic |
| Pawn / Character | Server and relevant clients | Movement, collision, ball mesh, abilities such as boost |
| Game Instance | Each machine separately, never replicated | Local data that survives map loads |

## Notes

- **Base classes come in pairs.** Use `GameModeBase` with `GameStateBase`, or `GameMode` with `GameState` (which adds match states such as waiting and in progress). Don't mix them. The project uses `GameModeBase`.
- **Clients can't read the Game Mode.** `Get Game Mode` returns nothing on a client; replicate what they need through Game State.
- **Player index is local.** `Get Player Controller(0)` means the listen server's own player on the host, each client's own player on a client, and the first connected player on a dedicated server. Don't use it to find "the player who did this"; get the controller from the pawn or the event. With split screen, indices 1 to 3 are the extra local players.
- **Character** already replicates movement through `CharacterMovementComponent`. The ball is a Character with a capsule, not a simulated physics body.

## Example: Cookie Run *(minigame deleted 21 December 2026; kept as a conceptual example)*

- **Game Mode:** has time run out, who has the most points
- **Game State:** remaining time, round phase
- **Player State:** each player's points

## Tokens across minigames

Player State is recreated on a normal map load. To keep tokens between minigames, enable **Use Seamless Travel** on the game mode and copy the values in Player State's **Copy Properties** event. Test this in standalone or packaged builds, not only Play In Editor.
