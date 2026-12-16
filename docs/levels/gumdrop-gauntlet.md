# Cookie Dash course: Gumdrop Gauntlet

A hand-ordered Cookie Dash course, designed 15 December 2026 using [level-design.md](../level-design.md). **The layout code is written and checked offline, but the course has not been built in the editor or played.** Every number is a starting point *(mine)* to tune once it exists.

> **Cut, 16 December 2026.** Built on the art kit it measured 39,500 units, and Richard found the races too long and lonely. It is now three sections: Hop Along, The Fork (a hammer lane or a hills loop, the shared fork since the same day: the steps were no risk to a good player), Cookie Stones straight into the finish, with rest stops after the first two (22,300 units). Pusher Alley, Sugar Slide, Hammer Run and The Leap were dropped. The design below is the original seven-section plan; see [level-design.md](../level-design.md#races-what-cookie-dash-taught-us).

**Pitch:** *Race. Choose. Survive.* (Reach the finish first.)

**Why hand-order one?** The generated courses ([implementation.md](../implementation.md#cookie-dash)) mix sections at random. This one fixes the order so we can test pacing, then feed what works back into the generator's rules.

## At a glance

| | |
|---|---|
| Players | 2 to 12 |
| Length | about 30,000 units (the classic course is 25,000), 7 sections, 3 rest stops |
| Target time | 70 to 90 s for the winner, last place within the 30 s finish window. **Unmeasured**: cut a section if it runs long |
| Teaches | jumping, then timed hazards, a choice, crumbling floor, speed, a precise run, a long leap |
| Chaos | pushers, crumbling stones, hammers: about 20% |
| Palette | `pink` (frosting top, mint rest stops) |

An earlier draft had 12 sections and was about 57,000 units once the generator's real section lengths were measured (2,500 to 6,000 each), so it was cut to the 7 below.

## Shape of the run

Intensity from 0 (calm) to 5 (frantic): waves with rests, building to a finale where places can still change.

| # | Section | Generator piece | Intensity | Job |
|---|---|---|---|---|
| Start | Start platform | built in `layout` | 0 | 12 balls spread out over 1,900 flat units |
| 1 | Hop Along | `gaps` | 2 | Teach jumping: 4 to 5 gaps of 300 to 430, on a lane about 300 to 420 wide each side |
| **R1** | Rest stop 1 | `rest` | 0 | Checkpoint |
| 2 | Pusher Alley | `pushers` | 3 | Three or four pushers a quarter-period apart: run, wait, run |
| 3 | The Fork | `fork` | 3 | Choose a lane (see below) |
| **R2** | Rest stop 2 | `rest` | 0 | Checkpoint |
| 4 | Cookie Stones | `stones` | 4 | Crumbling stones over milk, 6 to 8 rows |
| **R3** | Rest stop 3 | `rest` | 0 | Checkpoint |
| 5 | Sugar Slide | `slide` | 3 | Downhill drop of about 330, two bends. Fast, nothing to hit |
| 6 | Hammer Run | `hammers` | 5 | Three hammers a third of a period apart, 330 half-width. Short, narrow, once only |
| 7 | The Leap | `pad` | 4 | A bounce pad over a 1,100 to 1,500 gap to the finish platform |

Falling puts you back at the last rest stop, so no fall costs more than one section: the longest gap between checkpoints is Pusher Alley plus the Fork, about 10,000 units. **That is longer than the 15 to 20 s guideline** ([level-design.md](../level-design.md#pillars)). If playtests show fall-offs in the Fork hurting too much, put a rest between Pusher Alley and the Fork.

## Beat by beat

**1. Hop Along.** Gaps start easy and get wider, and falling costs only a few seconds because the start gate is just behind. A new player learns to jump here without being told.

**R1.** A calm flat. The pushers are visible beyond the gate, so the next danger is seen before it's met.

**2. Pusher Alley.** Pushers slide across the track, staggered so a pattern appears. The track is wide enough to dodge. Chaos comes from other balls crowding the gap and from being shoved. This is the first "other players matter" moment.

**3. The Fork.** Two lanes that split and rejoin:

| | Left lane: *The Steps* | Right lane: *The Hills* |
|---|---|---|
| Surface | Gaps of 300 to 400 on a 340 half-width lane | Two hills over a 420 half-width lane |
| Feel | Stop-and-go hops, skill-heavy | Fast flow |
| Cost of a mistake | Fall and lose about 8 s | Knocked back about 2 s |
| Crowding | Narrow: a queue forms at busy gaps | Wide, so you can pass |

The Steps should be faster for a good player and slower for everyone else, and jam when a pack arrives together. The Hills are safer but give up time. Neither is wrong, so both should be used. **Test target: each lane taken by 40 to 60% of players.** If the Steps are never used, make them shorter or add a reward. If everyone uses them, the Hills are too slow.

**R2.** The last calm moment before the harder half.

**4. Cookie Stones.** Crumbling stones over the milk, each reforming 4 s after it falls. This is the chaos peak of the first two-thirds. The front pack crumbles stones the rest need, but because they reform, people behind find a gap in the crowd.

**R3.**

**5. Sugar Slide.** The fastest ground on the course and nothing to hit. It's here to feel good, and to deliver you into the next section faster than you want to be. Boost on it if you dare.

**6. Hammer Run.** The hardest element and it appears once. The slide delivers you at speed, so the player has to slow down, read the rhythm and go. A hit should cost about 3 to 4 s, not a fall. *Chokepoint warning:* the lane is narrow (330 half-width, about three balls). If playtests show queues, widen it before touching the timing.

**7. The Leap.** Everyone ends on the same unmistakable jump over the milk, which is exciting and fair. A pad aimed by calculation, as in `sec_padjump`; **fly it by hand**, because the shortcut pad in the classic course was never flown.

## What the generator can't do yet

The design had two things the generator doesn't build, which are left for a second pass:

- **A skill shortcut** over the stones from a ledge, so a trailing player has an opportunity and not a handout. Without it, the catch-up chances are the Fork's lane choice and the Leap. It needs new geometry I couldn't test without the editor.
- **A wide finale field with spinners.** `sec_spinners` adds about 2,400 units and would push the course past 33,000. Add it only if the course plays short.

## How it's built

Done in `Tools/race_course_gen.py`:

- `AUTHORED["Gumdrop"]` holds the order, which sections get a rest stop after them, and the Fork's lane types (`steps` on the left, `hills` on the right).
- `layout(seed, authored=...)` follows that order instead of `compose()`. Widths, counts and phases still vary by seed.
- `build_course` looks the name up in `AUTHORED`, so the other courses are unchanged.
- `("Gumdrop", 5, "pink")` is in `COURSES_LIST`.

Checked outside the editor with a stub of `unreal` (seeds 5 to 8): it makes 7 sections, 5 gates (start, three rests, finish), about 30,300 to 31,600 units long, within the height limits the generator already enforces.

**Built 15 December 2026:** `Minigames/Race/Courses/Race_Gumdrop` (307 actors: 12 crumble stones, 6 hazards, 5 checkpoints) is saved and listed in `DA_MG_Race.AltMaps`, so it comes up at random in Cookie Dash. Not yet played. Note: `build_course` refused to run from a script call because `load_map` didn't switch levels, so it was built by saving the copy, loading it with `LevelEditorSubsystem.load_level`, then running `clear_level`, `layout`, `populate` and `environment` by hand.

**Rebuilt on the kit, 16 December 2026** by `Tools/race_kit_gen.py` (same order, rest stops and fork lanes; Steps is a 4 m lane with 300 to 400 gaps, run straight; Hills loops out to the side). About 39,500 units along the racing line, longer than the 30,000 target: cut a section if it plays long.

**Still to do:**

1. Fly it by hand, with two players and then more, and check the Fork lanes and the Leap (the pad is aimed by calculation, not flown).
2. Add the shortcut and the spinner field if it plays short or flat.
3. Fix `build_course` so a scripted rebuild works.

## What to look for when we play it

Use the [playtest log](../level-design.md#playtest-log). For this course specifically:

- Falls per section. Hop Along should have a few and the Hammer Run the most.
- The split at the Fork, and the time difference between lanes.
- Whether the lead changes after the Hammer Run.
- The winner's time. Over 90 s means cut a section or shorten the Fork. Under 60 s means add the spinner field.
- Whether new players can tell what to do without being told.
