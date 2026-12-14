# What is implemented

Read on 15 December 2026 by loading a copy of the project in UE 5.9 headless and exporting every Blueprint graph, class default and map actor list. All 17 Blueprints compiled with no errors reported. **Nothing was play-tested**: behaviour and bugs below come from reading the graphs.

## Summary

- Offline, one player: rolling, camera, jump, boost, bounce, cookie pickup logic, crumbling floor logic.
- **Online:** joining players get a ball, and movement, bouncing, jump and boost work (tested in Play In Editor, listen server with two clients, 60 ms simulated lag each way, on all three maps). Match state (score, timer, elimination) is still not replicated.
- Split screen: set `localPlayers` on the game mode (default 1). Only applies offline; not tested above 1.
- No UI (as intended). Results are shown with Print String, which shipping builds don't display.

## Framework

All under `Content/BallMania/Core/`.

| Game mode | Controller | Game State | Player State | Map |
|---|---|---|---|---|
| `BP_Base_GM` | `BP_PlayerController_Base` | engine default | engine default | Playground |
| `BP_CookieRun_GM` | `..._CookieRun` (empty child) | `..._GS` | `..._PS`: `PlayerPoints` | CookieRun |
| `BP_CookieCrumble_GM` | `..._PC` (empty child) | `..._GS` | `..._PS`: `isPlayerAlive` | CookieCrumble |

The game modes use `BP_Character` as Default Pawn Class, so the engine spawns a ball for every player that joins. `BP_Base_GM` also adds split screen players and prints the winner on `gameEnded`.

## Character and controls

- `BP_Character`: capsule radius and half height 25, camera boom 400, Character Movement (max speed 1000, jump 700, air control 1.0). Tick rotates the ball mesh, adds a downhill push on slopes and drives the rolling dust effect.
- Bounce (rewritten 15 December 2026): on capsule **Hit**, the server alone resolves each pair once (0.2 s cooldown). It uses both balls' velocity from before the collision (`LastVelocity`), pushes them apart along the line between centres and keeps sideways speed, then multicasts the launch. Balls can't step up onto each other.
  - `bounceRestitution` 1.6: bounciness
  - `bounceBackPower` 300: minimum kick for gentle touches
  - `maxBounceSpeed` 2000: maximum kick
  - `bounceLift` 200: upward pop
  - Aggressor advantage: whoever is driving harder into the other is pushed back less, so players can bully each other. It scales in proportion to the difference in closing speed; an equal clash stays even. `initiatorKnockback` 0.3 and `victimKnockback` 1.35 are the multipliers when only one ball is driving in (1.0 and 1.0 turns it off)
  - Character Movement `Air Control` (1.0) sets how much a player can steer against a bounce
  - Impact feedback, deliberately subtle, no sound yet:
    - One `Effects/Bounce/BP_ImpactBurst` per collision, spawned by the server at the contact point and replicated: a single camera-facing quad with a procedural material (`M_ImpactSprite`) drawing a thin ten-sided force arc.
    - `Force` (0 to 1, from closing speed 150 to 1150) sets size, thickness, opacity, duration (0.14 to 0.24 s) and tint (white to amber).
    - The arc sits on the side the victim is knocked toward (both sides for an even clash, `OneSided` 0). Seen from directly behind the hit it reads as a full ring.
    - Each ball also pops slightly in size (`bouncePop` 0.18), more for the one launched harder.
  - The ball mesh has no collision; only the capsule collides.
- `BP_PlayerController_Base` handles input. Picks up the character whenever it is possessed or replaced and sets max speed (`maxRollSpeed` 1000, Crumble 500).
- Boost: velocity times 3, 5 s cooldown. Disabled in Crumble. `DoBoost` calls `Server_Boost` (reliable, run on server), which enforces the cooldown (4.5 s minimum) and speed cap; a joining player also launches locally straight away so it feels instant.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move | WASD | Left stick |
| Look | Mouse | Right stick |
| Jump | Space | Bottom face button |
| Boost | Left Shift | Right face button |

Camera zoom from the design document is not implemented.

## Cookie Run

- `BP_Cookie` picks a type by weight: regular 1 point (70), silver 3 (30), gold 5 (10).
- `BP_CookieSpawner` spawns a cookie after 0–10 s, awards points on overlap, plays the break effect and respawns after 5–10 s.
- `BP_CookieRun_GS` counts down from `gameLength` (130 s), picks the highest score, fires `gameEnded` and pauses.
- **The `CookieRun` map has no cookie spawners**, in the current files or any commit. It has landscape, ocean, foliage, a Player Start and blocking volumes. This is the main gap for the vertical slice.

## Cookie Crumble

- `BP_BreakawaySpawner` makes a 5×5 grid; the map stacks four.
- `BP_BreakawayFloor` has 3 health, loses 1 on overlap and then 1 per second, changing colour.
- `BP_BreakawayEliminationZone` marks the player dead, asks the game state to check for a winner and destroys the character.

## Other

- `Playground`: test map, now built from engine cubes (Outliner folder `Blockout`) with three stationary balls to hit (`TestTargets`). `BP_PhysicsObject` exists but is not placed in it.
- Art: five birch trees with foliage types and a procedural spawner, landscape grass with runtime virtual texture, landscape and sky materials, rolling and cookie-break Niagara effects.
- Not started: audio, menus, matchmaking, sessions, tokens, moving between minigames.

## Problems found

Numbers are kept from the first review.

Multiplayer:

1. ~~Joining clients get no character.~~ Fixed.
2. No replicated variables: score, alive state and timer are not shared.
3. Cookie and floor spawners have no authority check and spawned actors don't replicate, so each machine gets its own cookies and floor.
4. ~~Boost launches only on the owning client.~~ Fixed.
5. Bounce is now server-only, but untested with real clients; expect a small correction on the client when hit.

Gameplay:

6. Crumble winner check never clears `alivePlayers` and removes by the wrong index. With three or more players the count can't settle at one.
7. Each new overlap on a floor tile starts another damage timer and only the latest handle is kept, so timers stack.
8. Solo Crumble never ends (the list is empty, not one).
9. Breakaway spawner's first row ignores the spawner's Y position.
10. ~~Character is cached once.~~ Fixed.
11. Both player states print to screen every tick.

## Suggested order

1. Make scores, timer and alive state replicated; run spawning and scoring only on the server; replicate cookies and floor tiles.
2. Fix the winner check and floor timers.
3. Place spawners in `CookieRun` and finish the vertical slice.
