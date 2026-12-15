# What is implemented

Read on 15 December 2026 by loading a copy of the project in UE 5.9 headless and exporting every Blueprint graph, class default and map actor list. All 17 Blueprints compiled with no errors reported. **Nothing was play-tested**: behaviour and bugs below come from reading the graphs.

## Summary

- Offline, one player: rolling, camera, jump, boost, bounce, cookie pickup logic, crumbling floor logic.
- **Online:** joining players get a ball, and movement, bouncing, jump and boost work (tested in Play In Editor, listen server with two clients, 60 ms simulated lag each way, on all three maps). Match state (score, timer, elimination) is still not replicated.
- Split screen: set `localPlayers` on the game mode (default 1). Only applies offline; not tested above 1.
- Minigames: Cookie Crumble and Sumo run on a shared framework with free play and showdowns. See [minigame-framework.md](minigame-framework.md); the Cookie Crumble and Sumo notes below were updated to match.
- Lobby: players roll around, ready up and the host picks the games, then everyone returns after the match. Steam join codes and invites are written but untested. See [lobby.md](lobby.md).
- UI: main menu, pause menu, lobby and the minigame in-round display (see [Screens and cameras](#screens-and-cameras)). Cookie Run still only uses Print String.

## Framework

All under `Content/BallMania/Core/`.

| Game mode | Controller | Game State | Player State | Map |
|---|---|---|---|---|
| `BP_Base_GM` | `BP_PlayerController_Base` | engine default | engine default | Playground |
| `BP_CookieRun_GM` | `..._CookieRun` (empty child) | `..._GS` | `..._PS`: `PlayerPoints` | CookieRun |
| `BP_Minigame_GM` (child of `BP_Base_GM`) | `BP_Minigame_PC` | `BP_Minigame_GS` | `BP_Minigame_PS` | none |
| `BP_CookieCrumble_GM` | `..._PC` | `..._GS` | `..._PS` | CookieCrumble |
| `BP_Sumo_GM` | `..._PC` | `..._GS` | `BP_Minigame_PS` | Sumo |

The Crumble and Sumo classes are children of the minigame ones.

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

The round logic is in the minigame bases; `BP_CookieCrumble_GM` only rebuilds the floors, and the Elimination module decides who is out and who wins. The host runs the whole round (tested with a listen server, two clients and 60 ms simulated lag).

1. **Ready check and countdown:** each ball floats in a ring above the arena (`floatRadius` 125, `floatHeight` 3200), held by the replicated `Frozen` flag on `BP_Character`. It starts when everyone is ready, when the auto-ready clock runs out or when the host forces it (`StartMatch`); the first round counts down from `introCountdown` (9) with the intro fly-up, later rounds from `countdownSeconds` (4).
2. **Drop:** the game mode unfreezes everyone.
3. **Floors:** four round "giant cookies", each broken into irregular chunks (30 on the top two, 46 on the lower two). Top to bottom: golden choc chip, pink frosted, mint, double chocolate. One touch starts a chunk crumbling (its trigger, or a ball standing on or hitting it, since a ball can rest on a rim outside the trigger): cracks spread as it heats to orange-red and it shakes, then it falls after about 1.6 s (`crumbleStepTime` 0.8, `maxFloorHealth` 2). Each `BP_BreakawaySpawner` holds its chunk meshes (`PieceMeshes`), their positions (`PieceOffsets`) and a `Flavour`; the spawner's scale sizes the cookie. `floorSize` is no longer used.
4. **Out:** `BP_BreakawayEliminationZone` removes fallen balls, and that player spectates. Late joiners spectate too.
5. **End:** the last ball standing wins, gets a round win, and is lifted above the arena for the finale. A solo round just ends. A player who leaves counts as out.
6. **Again:** after 10 s (`secondsBetweenRounds`) the floors are rebuilt and everyone floats again. Wins carry over until the host leaves.

`BP_Minigame_GS` replicates `Phase` (0 waiting, 1 playing, 2 over), `LobbyOpen`, `Countdown`, `RoundNumber`, `WinnerName` and `WinnerBall`. The player state has `isPlayerAlive`, `BallIndex` (colour, kept for the whole match) and `RoundWins`.

Each ball gets its own colour (`ColorIndex` and `BallColours` on `BP_Character`), and the camera starts tilted down toward the middle (set on the controller).

### Screens and cameras

Widgets are in `Content/BallMania/UI`; the logic is in their graphs.

- `WBP_MainMenu` (map `Maps/MainMenu`, the game's start map, with `Core/Gamemodes/Menu`): play solo or host (both open the lobby), join by code or IP address, settings (graphics quality, fullscreen), quit.
- `WBP_MinigameHUD` (replaces the Crumble HUD): title from the game's definition, countdown, balls left or time left, your colour, "is out" messages, spectating bar, winner banner with round wins or match points, showdown champion.
- `WBP_Pause`: resume, leave to the main menu, quit. The game keeps running.

UI style is "sticker book": tilted, brightly coloured stickers with thick white edges, set in Lilita One (SIL Open Font License, text in `Imports/UI/OFL.txt`). Button and card textures and the font are in `UI/Style`, with their sources in `Imports/UI`. The button labels are centred by each button's style padding, so recheck it after changing a label's size. Join opens its own screen for the code or address.

`BP_Minigame_PC` picks each player's camera locally (`ViewMode`: 0 lobby orbit, 1 intro fly-up, 2 own ball, 3 spectating, 4 winner orbit with confetti). It has `bAutoManageActiveCameraTarget` off.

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
- `M_Stylised` and its `MI_*` colours, `M_CookiePiece` with the `MI_Cookie<flavour>_<Top|Dough|Chip>` set, `M_Milk`, `M_SkyStylised`, `M_Cloud`, `M_Ball`.
- `Pieces/SM_PieceS_*` and `SM_PieceL_*` (cookie chunks), `SM_CookieDisc` (cookies in the milk), cliffs, boulder, puff and pine trees, grass tuft, clouds, milk sheet. Generated in the editor with Geometry Script. `SM_CookieTile` and `M_CookieTile` are the old square tile, now only the floor Blueprint's placeholder.

The level dressing is under the `Environment` Outliner folder. Scenery has no collision. Balls are eliminated as they reach the milk (z 470), by `BP_BreakawayEliminationZone`, which every minigame map can use.

## Sumo

Added 15 December 2026. Knock the other balls off a layer cake over the milk; the last one on it wins. Blueprints are in `Core/Gamemodes/Sumo`, the map is `Maps/Sumo/Sumo` (a copy of Cookie Crumble's scenery) and the menu's **Game** button picks it.

`BP_Sumo_GM`, `_GS` and `_PC` are children of the minigame bases, so the lobby, countdown, spectating, cameras, HUD and round wins are shared with Cookie Crumble. A change to Crumble's own Blueprints no longer affects Sumo.

- **Dash** (boost button): a lunge the way you steer. `DashSpeed` 1300, `DashCooldown` 2.5 s on the PC; the host runs it (`Server_Dash`).
- **Smash:** hitting a ball while dashing throws it `SmashPower` (1.2) harder, and the dasher takes 0.35 of the knockback. Two dashers meet as normal.
- **Heat:** each knock makes a ball fly further (+0.1, +0.22 for a smash, up to +1.0). Shown as "KNOCKBACK %" and an orange pulse.
- **Shrinking:** the outer ring blinks at 21 s and drops at 25 s, the inner ring at 41 s and 45 s. Sudden death at 60 s (knockback x1.5). Times are on `BP_Sumo_GM`.
- **Feel:** `BP_Sumo_Ball` is slippier than the base ball (ground friction 3, air control 0.45), with its own bounce values (`bounceRestitution` 1.0, `maxBounceSpeed` 700, `bounceLift` 150). The camera shakes on a hard knock.
- **Callouts:** `Callout` and `CalloutId` on the game state ("SMASH!", "BLUE knocked out RED!"), drawn by `UI/WBP_SumoHUD`.

`BP_Character` gained one hook for this: `ModifyLaunch(Attacker, Velocity)` writes `LaunchOut`, which the bounce then uses. By default it passes the velocity through.

The platform is 25 `BP_SumoSegment` actors (`Ring` 0 to 2, replicated `State`: solid, blinking, falling). Meshes are in `Art/Stylised/Sumo`, made with Geometry Script.

Tested in Play In Editor with a listen server and one client, driving the balls from script: rounds, dash from both sides, smash, knockout, ring drops and reset. Dash, smash and ring drops were not retested after the move to the minigame bases. **Not played by hand**, no lag emulation, and not tried with more than two players. There are no CPU opponents, so a solo round never ends.

## Playground and menu scene

Added 15 December 2026. The Blueprints are in `Content/BallMania/Playground`:

- `BP_WanderBall`: child of `BP_Character` that drives itself around its start point and jumps now and then, with no controller. `WanderRadius`, `bQuiet` (no rolling sound).
- `BP_LaunchPad` (`LaunchVelocity`), `BP_SoundPad` (`Sound`, `PadText`, `bToggle`), `BP_SplashPool` (splash, then teleport to `ReturnPoint`), `BP_CrumbleReset` (rebuilds the cookie once nobody is within `Radius`).

`Playground` is an island above the milk: sound board ahead of the start, jumps to the right, a crumbling cookie over a milk pool to the left, a bumper pen behind, and cookie pickups. Press Play in the editor to use it; it isn't in the main menu.

The main menu's background is a round island with 10 wander balls, ramps and launch pads (Outliner folder `MenuPlay`). The menu plays the main music, and its background blur is 0.5 (was 2).

Cookies can now be picked up outside Cookie Run; only Cookie Run scores them.

## Audio

Test sounds in `Content/BallMania/Audio`, added 15 December 2026. Sources are in `Imports/Audio/Final`, made by the scripts in `Imports/Audio/Review`. The cookie cracks and breaks are cut from CC0 cracker recordings (`Review/source/CREDITS.txt`); the rest are synthesised.

| Sound | Played by |
|---|---|
| Rolling (volume and pitch follow speed), jump, splash | `BP_Character` |
| Ball hit, soft or hard by `Force` | `BP_ImpactBurst` |
| Cookie crack and break (four takes each, random pitch and volume, at most 6 at once) | `BP_BreakawayFloor` |
| Countdown, go, win sting, music | `BP_Minigame_PC` |

The music switches to the intense track when 3 balls are left of 4 or more, or 2 in a smaller round. There are no volume settings.

## Other

- `Playground` (the editor's start map, `BP_Base_GM`): see [Playground and menu scene](#playground-and-menu-scene).
- Art: five birch trees with foliage types and a procedural spawner, landscape grass with runtime virtual texture, landscape and sky materials, rolling and cookie-break Niagara effects.
- Online: Steam lobbies, join codes and invites are in `Plugins/BallSession` (untested); IP join works without Steam. Not started: matchmaking, tokens, the board game.

## Problems found

Numbers are kept from the first review.

Multiplayer:

1. ~~Joining clients get no character.~~ Fixed.
2. CookieRun score and timer are not replicated.
3. Cookie spawners have no authority check and cookies don't replicate, so each machine gets its own.
4. ~~Boost launches only on the owning client.~~ Fixed.
5. Bounce is now server-only, but untested with real clients; expect a small correction on the client when hit.

Gameplay:

6. ~~Crumble winner check never clears `alivePlayers` and removes by the wrong index. With three or more players the count can't settle at one~~ Fixed.
7. ~~Floor damage timers stack.~~ Fixed.
8. ~~Solo Crumble never ends (the list is empty, not one)~~ Fixed.
9. ~~Breakaway spawner's first row ignores the spawner's Y position~~ Fixed.
10. ~~Character is cached once.~~ Fixed.
11. CookieRun's player state prints to screen every tick.

## Suggested order

1. Replicate CookieRun score and timer; spawn and score cookies on the host only.
2. Start a new round after a Crumble win.
3. Place spawners in `CookieRun` and finish the vertical slice.
