# Game design

Sources: `Ball Mania Design Document.pdf` (5 December 2023) and the Trello board (last activity 13 February 2026).

## Concept

A fast, family-friendly multiplayer game of minigames in a low-poly cartoon world. Minigames are played in succession and award tokens, more for better placing. Most tokens wins.

- **Players:** local split screen, or online with up to 12
- **Controls:** mouse and keyboard or gamepad. Roll in four directions, boost, jump
- **Collisions:** both balls are launched apart
- **Camera:** perspective, follows the ball, rotates and zooms
- **Art:** low poly and stylised, modelled in Blender. Scenery and foliage are decorative

## Screen display (deferred: no UI yet)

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

**Cookie Run / Collect the Cookies:** collect the most within the time limit. Gold is 5 points, silver 3, regular 1; higher value spawns less often. Map: circular spawn area, a centre landmark, respawning cookies, jumps and bridges.

**Cookie Crumble:** platforms destroy themselves when touched.

**Hot Cookie:** one ball is lit; bump someone to pass the fuse on, and whoever holds it at zero is out. The fuse gets shorter each pop. See [implementation.md](implementation.md#hot-cookie).

**Cookie Dash (race):** first across an obstacle course over the milk. See [implementation.md](implementation.md#cookie-dash).

### In the design document

| Mode | Rules |
|---|---|
| Sumo | Knock others off a small raised platform |
| Race | First from A to B; top three get tokens |
| Zombie Tag | One random zombie infects by touch. Survivors win at the time limit, or the first zombie wins if all are infected. **Built differently on 17 December 2026, following the ticket:** the first zombies are AI, and the infected rank by how long they lasted (see [implementation](implementation.md#zombie-tag)) |
| Balance Beams | Tilt a platform to roll your ball into holes without falling off |

### Trello backlog

| Mode | Rules |
|---|---|
| Obstacle Course | First through hurdles and narrow passages |
| Capture the Flag | Collect flags without being tagged |
| King of the Hill | Stay on a small platform the longest |
| Last Man Standing | Survive on a shrinking platform |
| Time Attack | Fastest course time |
| Maze | First to the end |
| Balloon Pop | Pop the most balloons in the time limit |
| Football | Score goals |
| Ball Bowling | Knock down the most pins in the time limit |
| Musical Chairs | Claim a chair before the music stops |
| Ball Balance | Stay on a platform while knocking others off |

### New ideas (20 December 2026)

[minigame-ideas.md](minigame-ideas.md) has 27 further ideas across many themes and styles, none built. From this backlog it reworks King of the Hill (as Shade Parade) and Musical Chairs (as High and Dry, Up and Away and Gate Crashers); Football is left for later.

## Open questions

- Which mode list is current? The design document and the board overlap only loosely (Sumo, King of the Hill and Ball Balance are similar).
- How are in-round points converted into tokens?
- Split screen is configured for up to 4 players per machine. Can online and split screen be combined toward the 12?
- The bounce card says to use overlap components instead of On Hit, but `BP_Character` implements it with On Component Hit. Change it, or update the card?
