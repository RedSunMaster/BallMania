# Level design

How to make Ball Mania levels that stay fun on the tenth play. Written 15 December 2026 from desk research (sources at the end) and fitted to what the game already has. **Nothing here has been playtested yet.** Numbers marked *(mine)* are starting points I worked out, not figures from a source. Tune them by playing.

Read with [minigame-framework.md](minigame-framework.md). A level is the map a minigame runs on; the rules live in the minigame.

## Pillars

1. **Three-word pitch.** If you can't say what to do in three words, it's too complex (Fall Guys' Joe Walsh). "Reach the end." "Stay on top." "Pass the fuse." Write the pitch in the definition's `Tagline` before building. If a level needs a paragraph on its intro card, simplify the level.
2. **Readable in seconds.** A new player should understand the goal, the danger and the way forward from the intro camera plus the first ten seconds. Use the colour language below, not text.
3. **Mostly skill, a little chaos.** Fall Guys aimed for about 80% skill and 20% chaos for a classic level, though another interview from the same team puts the levels that shipped nearer 50:50. Start at 80/20. Chaos means other balls, moving hazards and crumbling floors. It should never be a coin flip the player can't read.
4. **Fail cheap, fail visibly.** A mistake costs seconds, not the game. Show why you failed (the hammer hit you, the stone crumbled). In a course, one fall should cost about 15 to 20 s at worst *(mine)*, so put a checkpoint at least that often.
5. **Replayable because of choices, not randomness.** Replay value comes from routes, risk and other players. Random variation only changes the shape. See [Replayability](#replayability).

## The ball

Numbers from [implementation.md](implementation.md); gravity assumed to be the default 980, so check it. Units are Unreal centimetres.

| Fact | Value | Design consequence |
|---|---|---|
| Ball size | capsule radius 25 | A 100-wide lane fits two balls. Plan 150 to 200 per ball in a crowd |
| Roll speed | `maxRollSpeed` 750 | Baseline pace for timing hazards |
| Jump | 700 up | Apex about 250 high, airborne about 1.4 s |
| Jump distance | about 1,000 flat at 750 speed | Gaps of 300 to 430 are an easy hop. 700 to 900 is a real jump. Past 1,100 needs a boost or a pad |
| Boost | about 1,150 for 1.1 s, cooldown 2 to 2.5 s | Gives one long jump or one burst. A gap that needs the boost should have a way round, or the boost must be ready on arrival |
| Collision | Balls launch each other apart | In a crowd, narrow lanes are chaos by themselves |

The ball can't stop quickly. Design for momentum: a narrow section straight after a downhill slide is hard, so make it a deliberate beat, not an accident.

## Colour and shape language

Players learn what things do from how they look. Keep one meaning per look across every map:

- **Safe floor:** pale, matte, frosting or sponge. Rest stops use their own colour.
- **Will move or break:** warm accent (orange or red edge), plus crumble cracks on stones.
- **Hazard that hits you:** strong contrast against the floor, always in motion before it can reach you.
- **Boost, bounce or help:** bright, glowing, simple shape (pads, balloons, cookies).
- **Out:** milk, or open air. Never hide it.

Pull hazards into the intro camera sweep so players see them before they run into them. This follows the Fall Guys preview-and-foreshadow idea.

## Rules by minigame type

### Courses (Cookie Dash — maps deleted and disabled 21 December 2026)

*(Cookie Dash's maps were deleted on 21 December 2026 because Richard found them not fun; the Blueprints stay disabled on disk and these course notes are kept for a future rework.)*

- **Teach, test, twist.** Introduce each obstacle alone in a forgiving form, use it properly, then combine it with something else later. Don't open with the hardest element.
- **Easiest and hardest first.** Fix the rules, then decide what the easiest and the hardest section will be, then fill between (Nagoshi, Super Monkey Ball). Don't overdo it. Super Monkey Ball is praised for restraint.
- **A perfect player can finish with no prior knowledge.** Every required move must be learnable from the level itself.
- **Rest stops.** A rest stop (`BP_Race_Checkpoint`) every 4,000 to 6,000 units, or about 15 to 20 s *(mine)*. Keep 450 units of level floor before each gate (the balls are placed behind it).
- **Width follows crowding.** Open wide so a pack of 12 spreads out. Narrow only after that, and keep narrow, hazard-heavy parts short. A narrow lane plus 12 balls plus a hazard is chaos you can't control. Use it once per course, not three times.
- **Rhythm, not walls.** Hazards should be timed. Two pushers a quarter-period apart read as a beat the player can learn. Don't stack hazards that can't be dodged together.
- **Pace the intensity.** Alternate high and low: obstacle, flat, obstacle, rest. A course that is all hazards tires players, and one that is all road bores them.
- **Make the end exciting.** The finish should be where places can still change: a wide, forgiving but visible finale beats a narrow one that one early mistake decides.
- **Length:** aim for 60 to 90 s for the front-runner, with the last place within the 30 s `FinishWindow` *(mine)*. Measure and adjust.

### Arenas (Sumo, Cookie Crumble, Hot Cookie)

- **The arena is the rule.** In Crumble the floor decides who wins, in Sumo the edge does. Decide what the level adds (the shape, a centre, a hazard) and cut the rest.
- **Centre pull, edge push.** Put something worth having in the middle (a pickup, the safe platform) so players are drawn into the fight, and make the edges dangerous. This is the Halo 5 risk-and-reward idea: strong item, in danger, with a cost for rushing it.
- **Check the jump against the arena.** If one jump covers most of the floor, position stops mattering. Richard found this in Cookie Crumble: a 250-high jump with full air control crossed a 900-wide cookie. Make the floor at least twice the jump's reach, or cut the jump for that game (`JumpZ`, `AirControlOverride`).
- **Don't mirror the routes.** Cookie Run's four identical bridges and islands read as basic and boring. Give each way across its own risk and reward (a safe bridge, a guarded one, crumbling stones, a plank over the milk, a high pad to the best prize) so players choose rather than take the nearest.
- **No camping.** Several routes onto and around the middle. A spot where one ball can sit and not be reached will be found and used. Use bounce pads or ramps rather than walls to keep players moving.
- **Shrink or shift over time.** Static arenas go stale in 30 s. Crumbling, shrinking or rising floors make the end of the round different from the start.
- **Chokepoints stall.** If one ball can lock a gap, the round stalls. Keep gaps at least three balls wide.
- **Size follows player count.** A 12-player arena is not a 4-player arena scaled up. Use the definition's `MinPlayers` and `MaxPlayers`, and set `ViewScale` for big arenas.

## Replayability

Order of effect, strongest first.

1. **Other players.** 12 balls on one map is already different every round. Design so their behaviour matters: bumping, crowding, racing for the same thing.
2. **Real choices.** A fork, a shortcut, a risky pickup. Both options should be viable, so aim for each fork lane to be picked at least 40% of the time *(mine)*. If everyone takes one, the other is wrong, and players do find the best route fast ([PC Gamer](https://www.pcgamer.com/fall-guys-guide-best-route-strategy)).
3. **A skill ceiling.** Boost-timing, tight lines and shortcuts that reward mastery without being required.
4. **Variation from a kit.** Build many levels from a small set of well-tuned pieces and combine them (Fall Guys works this way). Cookie Dash's generator and `AltMaps` on a definition were built to do this (its courses were deleted on 21 December 2026, though the mechanism stays in `BP_MinigameDefinition`). Variation changes the layout, not the pitch.
5. **Surprise.** Rare events that change a round: a moving platform, an extra hazard wave, a weather change. Keep them rare and readable.

Don't rely on random-only variation. A generated course is only as good as its hand-made pieces, and a random course with no shape has no pacing. Hand-design the pieces and the order rules, then randomise within them.

## Catching up, fairly

Mario Kart's blue shell shows how a handout makes good play meaningless. Give trailing players **opportunity**, not **help**:

- A shortcut that needs skill, open to everyone but worth more to someone behind.
- Leaders cross the most crowded ground first, and balls ahead trigger hazards and crumbling floors for those behind.
- A late section where places can change (a wide finale with timing hazards).
- Points that reward good places generously but not hugely. The showdown table already pays 10, 7, 5, 4, 3, 2, 1.

Never slow the leader or speed up the pack. Players notice and resent it.

## Races: what Cookie Dash taught us

> **21 December 2026:** Every Cookie Dash map was deleted and `DA_MG_Race` disabled because Richard found the courses not fun ("they were not fun and will not be used"). The race Blueprints stay on disk for a later rework, and these lessons are kept so the next race mode avoids the same traps.

From Richard's playtests, 16 December 2026: the races were boring, "like no competitiveness". Being alone on the track and having no way to win back places fed each other, and a long track made both worse.

- **A race is only a race while you can see someone.** Within seconds of the start the pack spread out and each player was running the course alone. Give players a reason to stay near each other and to chase. Cookie Dash now has a slipstream: rolling right behind another ball builds up to 20% more top speed. That reward goes to whoever is behind and close, which is opportunity, not a handout.
- **Show the race.** A place number on screen and "UP TO 2ND!" when it changes turn a course into a contest. A gate count on the scoreboard doesn't. Steady the number (0.5 s) so side-by-side balls don't flicker it.
- **Shorter is closer.** Gaps grow with distance: every section is another chance for the leader to pull away and for a fall to cost a trailer the race. The five-section courses (33,000 to 39,500 units) were cut to two or three sections (17,700 to 22,300). Aim for 45 to 60 s for the winner and measure it.
- **No rest stop just before the finish.** End on a wide, busy section (spinners, bumps, hills, crumbling stones) straight into the line, so the last few seconds can still change places.
- **Design the risk for good players.** A fork with a narrow lane and a jump was no choice at all: competent players don't miss a 400 jump, so the short way was free. Real risk is something skill can't fully remove: a timed hazard that covers the whole lane (hammers on a clock) and other balls that can bump you off a narrow path. Then make the safe way clearly longer (about 40%, 4 s) and give it its own payoff (hills with downhill momentum), so both lanes get used.
- **Make slopes pay.** A ball that rolls no faster downhill makes hills feel like mud. Momentum from slopes makes the hills a fun lane rather than a slow one.
- **Not yet tried:** heats (best of three short races) and letting finished players set off hazards. Try them if races still feel decided early.

## Arenas: what Hot Bomb taught us

From reviewing Hot Bomb's arena with Richard, 16 December 2026.

- **Ground it in a place.** A platform floating high over the sea read worse than a dock on a beach. Put the play space somewhere believable.
- **The border is part of the set.** A ring of boulders read as brown blobs. Use things that belong there and have a clear shape: a log palisade and a grass bank.
- **Give it height.** A flat floor felt empty. Lookouts with ramps, reachable by jumping (about 2.5 m at most) or driving up, add choices.
- **Size for the player count.** Build the large arena, then close part of it for small games (`BP_ArenaExtension`: actors tagged `Extension` open at `MinPlayers`).
- **Where height is the game, flat ground is dead ground (Lightning Rod, 22 December 2026).** One platform in a flat floor sent everyone to the platform and left the floor pointless. Use slopes, several hills of different heights and pay bands painted as contours, so every spot has its own height. See the [peaks rework](minigames/lightning-rod.md#peaks-rework-22-december-2026-as-built).
- **Heights need depth both ways (Lightning Rod, 22 December 2026).** A game about height needs several distinct tiers, and lows that are clearly low: bowls sunk 2 m into the floor read as refuges, a flat floor does not. Give more than one refuge so 12 players don't queue for one.
- **A bowl spreads players, a hill gathers them (Lightning Rod, 22 December 2026).** High ground all round the rim gives no single spot to crowd and keeps everyone in view. Moving the highest spot (towers rising in turn) stops one place being best. See [Clockwork Square](minigames/lightning-rod.md#clockwork-square-22-december-2026-as-built).
- **Moving platforms: telegraph, cycle, out of step.** Lifts on a fixed cycle with a pulse and a sound before each move are readable; two run half a cycle apart so one is always low. Use the shared `BP_MovingPlatform` (posed from the server clock on every machine).

## Tension and payoff

- **Build readably, end unpredictably.** A fuse that is random from start to finish gave no tension. One that ramps up the same way every time, then sits at full speed for a random while, does.
- **Show the danger on the thing itself and in the sound.** The bomb rattles, reddens and ticks higher; no timer on screen.
- **Don't let the camera miss the deciding moment.** The winner shot cut away from the last explosion. Give it a finale (see [minigame-framework.md](minigame-framework.md#finale)), and only for the moment that decides the game, so play isn't interrupted.
- **Judge effects from the closest camera that will see them.** A ring that looked fine in play filled the screen in the close-up.
- **A bar that counts down to something must end at it (Lightning Rod, 22 December 2026).** A random hold at a full bar read as a broken bar, not as tension. Put the randomness in the bar's length, finish the bar exactly as the hit lands, and draw both from the same replicated times on every machine.
- **Never punish everyone at once.** With two players both were struck and nobody gained. Cap a hazard so at least half the players are safe, and say who was hit on every screen.
- **A hit needs a moment.** Flash, mark on the ground, a short stun with something circling the ball, a camera punch and a sound for the victim, and a pop over the ball for everyone else. The leader bolt shown for 0.3 s before the strike says who it will be.

## Before you call a level done

A level passes when each answer is yes:

1. Can I say the pitch in three words?
2. Does the intro camera show the goal and the danger?
3. Is every required move taught before it's needed?
4. Is a fall or a hit worth about 15 to 20 s or less?
5. Is there a choice somewhere, and do both options work?
6. Does it work with 2 players and with 12?
7. Does the end still decide places?
8. Is it fun to play twice in a row?

## Fixed cameras over stacks: what Crate Expectations taught us

Measured in a Blender mock-up, 25 December 2026.

- With stacks one jump high, the camera needs about 60 degrees of pitch. At 31 degrees a quarter of the tower tops were hidden; at 60 it was 2 in 38, and balls were no smaller.
- A closer camera that follows your ball made it half as big again, but left about a third of the tops hidden or out of view. Where every player has to see the prize, keep the whole arena in view and mark the player's own ball with a ring and an arrow.

## Playtest log

Playing by hand is the only real test. Each session, note:

- Finish times for first and last, and the spread.
- Falls per section. A section with most of the falls is too hard or unclear. One with none teaches nothing.
- Which fork lane was taken, and how often.
- Whether the winner was ahead from the start, or whether places changed in the second half.
- What new players asked ("what do I do?" means the pitch failed).

Test with people who haven't seen the level. After a few rounds, change one thing and play again.

## Sources

Desk research, December 2026. Most are developer interviews and community analysis, not formal documentation, and none is verified by playing.

- Fall Guys: [GamesRadar interview](https://gamesradar.com/fall-guys-interview) (80/20 skill and chaos, colour language, three-word rule, remixing obstacles), [GameSpot](https://gamespot.com/articles/fall-guys-heres-how-the-developers-make-its-levels/1100-6481433/), [Young Post](https://www.scmp.com/yp/discover/entertainment/tech-gaming/article/3104705/talking-level-design-creators-fall-guys), [Josh Hardy's analysis](https://www.joshhardy.co.uk/post/fall-guys-level-design-techniques) (chokepoints, skill gates), [PC Gamer on optimal routes](https://www.pcgamer.com/fall-guys-guide-best-route-strategy)
- Super Monkey Ball: [Nagoshi on level design](https://spong.com/article/3207/Super-Monkey-Ball-creator-talks-on), [dev diary](https://segaretro.org/images/d/df/SMBA_Dev_Diary_1.pdf)
- Arenas: [Halo 5 Plaza](https://gamedeveloper.com/design/level-design-in-halo-5-multiplayer-plaza), [multiplayer level design techniques](https://themindstudios.com/blog/multiplayer-level-design-techniques), [Film Stories](https://filmstories.co.uk/features/the-essential-techniques-for-great-multiplayer-level-design/)
- Party games and comeback: [Mario Party critique](https://tvtropes.org/pmwiki/pmwiki.php/ThatOneLevel/MarioParty), [Runbow 9-player design](https://www.gamedeveloper.com/design/designing-for-local-hordes---problems-and-solutions-for-9-player-design-in-runbow), [Law of Game Design on rubber bands](https://lawofgamedesign.com/tag/mario-kart/), [comeback mechanics](https://bugnet.io/blog/how-to-design-a-comeback-mechanic)

Not found: anything on Mario Kart course design, and no GDC talks. A GDC Vault search for party and minigame talks would add primary sources.
