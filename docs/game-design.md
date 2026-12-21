# Game design

Sources: `Ball Mania Design Document.pdf` (5 December 2023) and the Trello board (last activity 13 February 2026).

## Concept

A fast, family-friendly multiplayer game of minigames in a low-poly cartoon world. Minigames are played in succession and award tokens, more for better placing. Most tokens wins.

- **Players:** local split screen, or online with up to 12
- **Controls:** mouse and keyboard or gamepad. Roll in four directions, boost, jump
- **Collisions:** both balls are launched apart
- **Camera:** perspective, follows the ball, rotates and zooms
- **Art:** low poly and stylised, modelled in Blender. Scenery and foliage are decorative

## Screen display

Boost cooldown, current points, time remaining, and rule popups at the top of the screen.

## Ways to play

Set by Richard on 15 December 2026. See [minigame-framework.md](minigame-framework.md) for how minigames plug into each.

- **Free play:** pick one minigame and play it.
- **Minigame showdown:** a set number of games (such as 25), or first to a target.
- **Board game:** in the style of Wii Party's Board Game Island or Pummel Party. A minigame at the start of each round sets the roll order.

## World

Each map holds one minigame and varies in size.

- **Ground types:** road, ice/snow, inflatable, water
- **Objects:** blockades, walls, cones, ramps
- **Weather ideas:** snow or rain (less traction), sandstorm (poor visibility, dunes)

## Game modes

### Built

Enabled: Cookie Crumble, Sumo, Hot Bomb, Pins vs Balls, Zombie Tag, Lightning Rod, High and Dry, Rock Paper Stampede, Mole in One, Shade Parade, Meltdown and Up and Away. See [implementation.md](implementation.md) for the first five and [docs/minigames](minigames/README.md) for the rest.

Removed on 21 December 2026 because Richard found them not fun: Cookie Run (collect the most cookies) and Cookie Dash (race; Blueprints kept, `DA_MG_Race` disabled). See [level-design.md](level-design.md#races-what-cookie-dash-taught-us).

### Ideas

[minigame-ideas.md](minigame-ideas.md) has 27 ideas (20 December 2026) and the [specs](minigames/README.md) track which are built. Ideas from the original design document and Trello board that aren't covered there (Balance Beams, Capture the Flag, Maze, Balloon Pop, Football) are on the [ticket board](roadmap.md) if wanted.

## Open questions

- How are in-round points converted into tokens?
- Split screen is configured for up to 4 players per machine. Can online and split screen be combined toward the 12?
- The bounce card says to use overlap components instead of On Hit, but `BP_Character` implements it with On Component Hit. Change it, or update the card?
