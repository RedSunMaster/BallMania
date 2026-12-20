# Buzzer Round

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#20-buzzer-round); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Eight instant challenges, eight seconds each: read it, do it, buzzer |
| Three words | Read, roll, buzzer |
| Format | Micro-game medley: free-for-all, a point per challenge passed, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 12) |
| Cost | M. New: challenges as data rows (a struct, two enums and a data table) with one host check function per kind; a host voice |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/BuzzerRound` |
| Theme | A bright TV game-show studio: a round floor with four coloured pads, a stepped podium in the middle, a giant screen, neon trim, audience risers |

## Rules

1. Balls start on a ring 1500 out from the centre (12 `BP_MinigameSpawn` markers), between the pads, none on a pad, the podium or a button.
2. **A round is eight challenges.** The host draws them from the data table at the start of the round (see the draw rules below). Each shows as one line with an icon on the giant screen and the HUD, and is spoken.
3. **Timing:**
   - 0 to 3 s: shout "8 CHALLENGES!".
   - Challenge 1 shows at 3 s; its buzzer is at 13 s (two extra seconds to learn the format).
   - Challenges 2 to 8 are `ChallengeSeconds` (8) each: buzzers at 21, 29, 37, 45, 53, 61 and 69 s.
   - There is no restage: at each buzzer the result is judged, the payers light up, and the next line is already showing.
4. **Pay:** challenges 1 to 6 pay `Pay` (1). The last two pay `FinalPay` (3) and are always drawn from rows marked `bCrowd` (they depend on what everyone else does). Shout "TRIPLE POINTS!" when challenge 7 shows.
5. **Judging at the buzzer** (host only):
   - A check on where you are passes if it is true at **any** host sample from the buzzer to `BuzzGrace` (0.2 s) after it. This covers a client's lag: the host sees a client about one trip late.
   - A ranking check (highest, furthest) is taken from the host's view at the buzzer + 0.1 s.
   - A check on what you did (bumps, buttons, stars, rolling) counts from the challenge showing to the buzzer + `BuzzGrace`.
6. **The challenge pool** is the table below. Each row's check is exactly what the host does.
7. **The end:** at the last buzzer (69 s), after judging, the finale: balls freeze, the finale camera looks down on the studio from above the screen (`FinalePoint`), every ball that scored on the last challenge lights up, and the scoreboard tallies. `bFinale` is cleared at 74.5 and the Timer ends the game at 75.
8. **Nobody falls out.** The floor is walled with invisible Pawn-only walls (800 high) at the edge.

### The challenge pool

Shapes on the floor: four pads, each a disc of radius 300 at radius 1100 from the centre, colour plus a big white symbol: **red circle** (north-east), **blue square** (north-west), **yellow triangle** (south-west), **green star** (south-east). The podium in the middle has three tiers: tier 1 radius 500, top at 100; tier 2 radius 320, top at 200; tier 3 radius 160, top at 300. Ball centres are 25 above what they rest on.

Definitions used by the checks:

- **On a pad:** horizontal distance from the pad centre at most 300 + `Tolerance`, and centre no more than 200 above the floor (a hop over the pad counts).
- **Tier:** the highest tier for which the ball's centre is within the tier's radius + 20 horizontally, and between 5 below and 400 above the tier's top; else tier 0, the floor.
- **Rolled:** horizontal distance the host saw the ball travel, summed from 0.1 s samples.

| Row (`Id`) | Words on screen | Icon | Check, exactly | Tolerance | Pays | `bCrowd` | `MinPlayers` | Group |
|---|---|---|---|---|---|---|---|---|
| `OnRed` | BE ON RED | Red circle | On the red pad | 40 | All who pass | No | 2 | Pad |
| `OnBlue` | BE ON BLUE | Blue square | On the blue pad | 40 | All who pass | No | 2 | Pad |
| `OnYellow` | BE ON YELLOW | Yellow triangle | On the yellow pad | 40 | All who pass | No | 2 | Pad |
| `OnGreen` | BE ON GREEN | Green star | On the green pad | 40 | All who pass | No | 2 | Pad |
| `QuietColour` | QUIETEST COLOUR | Four pads, one with a single ball | Count the balls on each pad. Of the pads with at least 1, find the smallest count. Every ball on a pad with that count passes (tied pads all pass) | 40 on each pad | All who pass | Yes | 2 | Crowd |
| `BusiestColour` | BUSIEST COLOUR | Four pads, one full | Of the pads with at least 2 balls, find the largest count. Every ball on a pad with that count passes. Nobody passes if no pad has 2 | 40 on each pad | All who pass | Yes | 2 | Crowd |
| `OwnColour` | A COLOUR TO YOURSELF | One ball alone on a pad | Every ball that is the only ball on its pad passes | 40 on each pad | All who pass | Yes | 2 | Crowd |
| `Highest` | BE HIGHEST | Arrow up over the podium | Find the highest tier any ball is on. If it is 1 or more, every ball on that tier passes | Tier by footprint + 20; jumps don't count above 400 | All on the top tier | No | 2 | Height |
| `Stamp` | STAMP A BUTTON | A hand pressing a lit button | At the challenge's start, ceil(players / 2) of the 8 buttons light. During the window, the first ball whose centre comes within 90 (horizontal) of a lit button, and no more than 150 above it, claims it. One claim per ball per challenge | 90 radius | Each claimer | No | 2 | Touch |
| `GrabStar` | GRAB A STAR | A star | At the start, ceil(players / 3) stars appear on the floor at random spots at least 500 from every ball. The first ball within 80 of a star takes it. One star per ball | 80 radius | Each taker | No | 2 | Touch |
| `BumpMost` | BUMP THE MOST | Two balls clashing | Count, for each ball, the different balls it bumped as `Initiator` in `OnBump` with closing speed at least 250. The highest count (at least 1) passes; ties all pass | Speed 250 | Top, shared | No | 2 | Bump |
| `Furthest` | GET AWAY FROM EVERYONE | A ball with arrows outward | For each ball, the horizontal distance to its nearest other ball. The top ceil(players / 4) pass; any ball within 50 of the last passing distance also passes | 50 | Top quarter, shared | Yes | 3 | Spread |
| `Alone` | BE ALONE | A ball in an empty ring | No other ball's centre within `AloneRadius` (400, horizontal) | 400 radius | All who pass | Yes | 3 | Spread |
| `BiggestGroup` | JOIN THE BIGGEST GROUP | A huddle of balls | Link every two balls whose centres are within 250. The largest linked group, if it has 2 or more, passes; tied groups all pass | 250 link | All in the group | Yes | 3 | Spread |
| `KeepRolling` | KEEP ROLLING | A ball with speed lines | Rolled at least 800 in the 2 s before the buzzer (about half speed) | Generous: half speed | All who pass | No | 2 | Move |
| `Freeze` | FREEZE! | A snowflake | Rolled no more than 100 in the 1.5 s before the buzzer. A generous dead zone, so the host never judges exact stillness | 100 over 1.5 s | All who pass | No | 2 | Move |
| `Edge` | TOUCH THE EDGE | A ball at a wall | Centre at least `ArenaRadius` - 150 from the centre (within 150 of the wall) | 150 band | All who pass | No | 2 | Edge |
| `Spotlight` | GET IN THE LIGHT | A spotlight beam | A spotlight disc (radius 250) drifts round a loop during this challenge only. Centre within 250 + 40 of its centre at the buzzer (its position from the server clock) | 40 | All who pass | No | 2 | Spot |

Left out on purpose: anything judged on height in the air ("be in the air"), exact stillness or exact timing, which the host can't judge fairly under lag (design rule 9).

**Draw rules** (`DrawRound`, at the start of the round, after the lobby closes so the head count is known):

1. Drop rows whose `MinPlayers` is above the player count.
2. Pick the last two from rows with `bCrowd`, by `Weight`, from different groups if possible (at 2 players only the three colour crowd rows qualify, so two of those).
3. Pick the first six from the rest by `Weight`: never the same group twice in a row, at most one of the four "BE ON" colour rows, no row twice in a round.
4. Challenge 6 must not share a group with challenge 7.

A `ForceRows` Tune array (row names, empty by default) overrides the draw for testing.

**Changed from the ideas doc:**

- The first challenge gets two extra seconds, and the round has a fixed 3 s opener, so 75 s still holds eight challenges.
- Every check has an exact rule and tolerance, and the **buzzer grace** (0.2 s after the buzzer) makes "be on red at the buzzer" fair for a client at 150 ms.
- **Live pass mark:** each player sees a tick or cross under their own ball showing whether they'd pass right now, worked out locally. This answers the reading risk: a child who can't read the line can still roll until the tick shows.
- Height checks use the podium's **tiers**, not exact height, and checks in the air were dropped.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep shows the pads, the podium and the giant screen; the host voice says "Eight challenges!" |
| 0 to 3 s | Shout "8 CHALLENGES!" |
| 3 to 13 s | Challenge 1 (10 s). The buzzer and the payers lighting up teach the format |
| 13 to 53 s | Challenges 2 to 6, 8 s each. A scramble across the floor at every new line |
| 53 s | Challenge 7 shows: "TRIPLE POINTS!"; the music switches to its intense version |
| 53 to 69 s | Challenges 7 and 8, crowd challenges worth 3 |
| 69 s | The last buzzer; finale over the studio |
| 75 s | Results by points |

## Tuning

All on `BP_MG_BuzzerRound_GM`, category `Tune`, except per-row values, which are in `DT_BR_Challenges`. Change the defaults and rows, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `ChallengeSeconds` | 8 | More time to read and get there | Faster, more frantic |
| `FirstExtra` | 2 s | Gentler start | |
| `Pay`, `FinalPay` | 1, 3 | Make the last two decide more | Make every challenge count the same |
| `BuzzGrace` | 0.2 s | Forgive more lag | Stricter buzzer |
| `AloneRadius` | 400 | Harder to be alone | Easier |
| Row `Tolerance` | per row | Easier to pass | Harder |
| Row `Weight` | 1 (0.5 for `Freeze`, 0.25 for each "BE ON" colour) | See it more often | Less often |
| Lit buttons, stars | players / 2, players / 3 | More winners per touch challenge | Fewer |
| `ForceRows` | empty | | For testing only |

## Player counts

| Players | Rows available | Lit buttons, stars | Notes |
|---|---|---|---|
| 2 | All but `Furthest`, `Alone`, `BiggestGroup`. The last two from `QuietColour`, `BusiestColour`, `OwnColour` | 1, 1 | A head-to-head: most rows are a race for the same spot. No AI |
| 3 to 4 | All | 2, 1 to 2 | The design point for reading the crowd rows |
| 5 to 8 | All | 3 to 4, 2 to 3 | Pads get crowded; the crowd rows really split the field |
| 9 to 12 | All | 5 to 6, 3 to 4 | The floor (radius 2000) and pads (radius 300) hold 12 without a bigger arena. The live pass mark matters most here |

## Finishing order

The Score module ranks by total. Ties share a place; with at most 12 points ties will be common, and that's acceptable. `ResultText` is "`N` points". Check how the Score module breaks ties before building: if it doesn't share places, set placements yourself before calling the parent `FinishMinigame`.

## Controls

`BP_BR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 800 | The floor is 4000 across; any spot must be reachable in about 5 s |
| `JumpZ` | 0 (keep 700) | Climb the podium tiers (100 a step) |
| `bCanBoost` | on, "BOOST" | Reach a far pad in time; ram for `BumpMost` |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the studio floor (`FloorZ`; put the floor at z 2000 like the template). `ArenaCentre` is the floor centre. North is +Y. `ViewScale` 1.3. `ArenaRadius` 2000.

```
                      GIANT SCREEN (north, outside the wall)
                  .----------------------------------.
             blue square                        red circle
            (-780, 780)        stamp buttons     (780, 780)
                         o  on a ring r 1650  o
                   o          _______             o
                             / tier1 \
                  o         | tier2   |  podium   o
                             \ tier3 /   r 500, 320, 160
                   o          -------             o
                         o                    o
           yellow triangle                    green star
            (-780, -780)                       (780, -780)
                  '----------------------------------'
                       audience risers (south), camera side
```

- **Floor:** a disc of radius 2000, pale lilac-grey and matte, with thin ring lines every 500 so distance reads. Invisible Pawn-only walls at 2000 (a ring of 24 boxes, 800 high).
- **Pads:** four discs of radius 300 at radius 1100 (centres at (+-780, +-780)), 3 cm proud of the floor (no step to climb). Red circle north-east, blue square north-west, yellow triangle south-west, green star south-east. Each has its symbol filling most of the disc in white and its own rim pattern (solid, dashed, dotted, double), so colour is never the only cue.
- **Podium:** three round tiers in the middle: radius 500 with its top at 100, radius 320 at 200, radius 160 at 300. Two ramps up to tier 1 (300 wide, 100 rise over 600), on the east and west; tiers 2 and 3 are climbed by jumping (100 a step). Tier 3 holds two or three balls.
- **Buttons:** 8 on a ring of radius 1650, at 22.5 degrees off the pads' angles so none sits on a pad. Each is a 180-wide dome 10 high with no collision (a ball rolls over it).
- **Spotlight loop:** a closed path of radius 1300 round the centre, passing over two pads, used only by `Spotlight`.
- **Spawn markers:** 12 on a ring of radius 1500, on the angles of the gaps between pads and buttons, 92 above the floor.
- **Giant screen:** 16 x 9 m on a truss behind the north wall, tilted 10 degrees down, showing the challenge line and icon (a widget component). The intro sweep must clear it.
- **Scenery:** audience risers on the south and side arcs, outside the wall; a presenter's desk by the screen; TV cameras on pedestals; a lighting truss ring 12 m up, kept wider than the intro path.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `S_BR_Challenge` | Struct | `Words` (Text, capitals, three or four words at most), `Hint` (Text, a few words for the how-card, optional), `Icon` (Texture2D), `Check` (`E_BR_Check`), `Param` (int: the pad for "BE ON"), `Tolerance` (float), `Threshold` (float: distance, speed or radius the check uses), `Window` (float: seconds looked back by movement checks), `PayMode` (`E_BR_Pay`), `TopShare` (float, 0.25), `bCrowd` (bool), `Group` (Name), `MinPlayers` (int), `Weight` (float), `Voice` (SoundBase), `Sting` (SoundBase) |
| `E_BR_Check` | Enum | `OnPad`, `QuietColour`, `BusiestColour`, `OwnColour`, `HighestTier`, `StampButton`, `GrabStar`, `BumpMost`, `Furthest`, `Alone`, `BiggestGroup`, `RolledAtLeast`, `RolledAtMost`, `NearEdge`, `InSpotlight` |
| `E_BR_Pay` | Enum | `All`, `TopShared`, `FirstTouch` |
| `DT_BR_Challenges` | Data table of `S_BR_Challenge` | The 18 rows in the pool table. A new challenge is a new row, plus a new `E_BR_Check` value and check function only if no existing check fits |
| `BP_MG_BuzzerRound_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `Draw` (eight row names), `Index`; `Samples` (per ball, 0.1 s positions for the last 2 s), `BumpVictims` (map ball to set), `Claims`; `ChallengeTick` (0.05 s: touches, samples), `OnBump` override, `DrawRound`, `StartChallenge(Row)`, `Buzz`, `Judge(Row)` (switch on `Check` to one function per check: `CheckOnPad`, `CheckQuietColour`, and so on, each returning the passing balls), `Pay(Balls, Amount)`, `StartFinale`, `FinaleEnd`, `ResetArena`; game-state class `BP_BR_GS`, controller `BP_BR_PC` |
| `BP_BR_GS` | `BP_Minigame_GS` | Replicated: `RowName`, `Index` (1 to 8), `ShowAt`, `BuzzAt` (server times), `LitButtons` (byte mask), `ButtonOwners` (8 player states), `Payers` (array of player states from the last buzzer), `PayAmount` |
| `BP_BR_PC` | `BP_Minigame_PC` | Movement defaults; creates `WBP_BR_HUD` when play starts (`AddToPlayerScreen`); plays the row's `Voice` and `Sting` when `RowName` changes; the live pass mark (local, display only) |
| `BP_BR_Button` | Actor, placed, not replicated | Index 0 to 7; lit and owner colour from `LitButtons` and `ButtonOwners` |
| `BP_BR_Star` | Actor, replicated | Spawned and destroyed by the host for `GrabStar` |
| `BP_BR_Spot` | Actor, placed, not replicated | The spotlight on its loop from the server clock, shown only while the row is `Spotlight`. The host uses the same function |
| `BP_BR_Screen` | Actor, placed, not replicated | The giant screen with a widget component (`WBP_BR_Screen`) that reads the game state |
| `WBP_BR_HUD`, `WBP_BR_Screen` | UserWidget | See UI |
| `DA_MG_BuzzerRound` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `challenge` (value = row index in the table), `pass` (player, value = points), `nobody` (a buzzer nobody passed), `everybody` (a buzzer everyone passed), `firstmove` (seconds from the line showing to a player's first move toward a passing spot, measured as the first sample where the live check would pass).
- **Per-player pop**, for "+1 YES!" and "+3 YES!". This game needs it from the start: a buzzer can pay up to 12 players in one frame, which one `Shout` slot can't carry.
- **Head-count scaling** (`PlayersAtStart`), for the draw, lit buttons and stars.

## Networking

- The host decides every check at the buzzer, from its own positions, plus bump counts from `OnBump` and touches by distance on its 0.05 s tick. Nothing is judged on a client.
- **Generous by design:** every positional check has a tolerance (40 on pads, 150 at the edge, tiers by footprint), and passes if true at any host sample in the 0.2 s after the buzzer. A client that arrives on its own screen up to about 0.1 s before the buzzer still passes at 150 ms.
- Movement checks look back 1.5 to 2 s with wide thresholds (800 rolled, or 100 at most), so a trip of lag doesn't change the answer.
- **First touch** (buttons, stars) goes to whoever the host sees first. At 150 ms a client may see itself arrive first and lose the claim. The 90 radius and having a button for every two players keep this rare; the claimed button turns the claimer's colour on every machine, so the result is visible.
- The game adds no movement of its own: no launches, teleports or pulls. Only normal bumps move balls.
- `RowName`, `BuzzAt`, `Payers` and the button state replicate on the game state; call `ForceNetUpdate` at every buzzer and line change.
- The live pass mark is worked out on each machine from replicated positions with the same check function. It is a display and can disagree with the host near a tolerance edge; the host's result is the one that counts.
- **Corrections test at 150 ms:** a full round with 3 windows bumping for `BumpMost`. Count `Server: Error for` lines; the pass mark is 0 from the game's own systems (any from bumps alone show up in the 0 ms baseline too). Check the same scores on every machine after every buzzer.

## UI

**Definition:**

- `DisplayName` BUZZER ROUND.
- `Tagline` "Read, roll, buzzer".
- `HowToPlay` "Do what the screen says!" (24 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` show pink (0.95, 0.2, 0.55).
- `Icon`: a big round buzzer with a lightning flash.

**How-to card:** the shared card, with jump and boost rows. `HowCardText` stays the definition's line.

**The challenge line** (the most important element; it must be readable by a child):

- Shown on the giant screen and as the top-centre card of the HUD at the same time.
- **Icon first:** a 96-pixel white glyph on a coloured `WBP_Badge` (the pad colour for "BE ON" rows; show pink otherwise), then the words in Lilita One at size 56, capitals, at most four words. Optional `Hint` under it at size 24 ("fewest balls wins").
- **Spoken** as it appears (see Sound), so a player who can't read yet hears it.
- The icons are `T_UI_BR_<Id>`, one white glyph per row, drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`: they must read at 34 pixels as well as 96.
- **In the world**, the target lights up: the named pad pulses; the podium tiers glow for `Highest`; lit buttons glow; stars spin; the spotlight appears. For the crowd rows, a white number with a dark purple outline floats over each pad showing how many balls are on it, so "quietest" and "busiest" can be counted.

**HUD (`WBP_BR_HUD`, over the shared HUD):**

- **The challenge card** above, in a white `WBP_Pill` card.
- **Buzzer bar:** under the card, a `WBP_Pill` bar (pink fill, dark outline) emptying over the challenge; the last 3 s tick and flash.
- **Round pips:** eight small `WBP_Badge` pips under the bar: done ones filled, the current one pulsing, the last two gold with "x3".
- **Live pass mark:** under your own ball in the world, a green tick badge when you'd pass right now, a grey cross when not. Shape plus colour. Hidden for touch rows once you've claimed (then it shows a tick).
- **Scoreboard:** the shared `WBP_ScoreHUD` with the Score module.

**At the buzzer:**

- Every passing ball flashes green and a tick badge with "+1" (or "+3") rises over it, seen by everyone.
- **Per-player pops:** "+1 YES!" (green) for a pass; "NOT THIS TIME" (white, small) for a miss; "+3 YES!" (gold) on the last two.

**Shouts** (one at a time, so only for global moments): "8 CHALLENGES!" at 0 s, "TRIPLE POINTS!" at 53 s, "FINAL BUZZER!" at 69 s. "NOBODY!" if a buzzer pays nobody, unless another shout is showing.

**Camera:** the default follow camera, with `ViewScale` 1.3, so the giant screen is behind the action and the HUD card carries the line.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/game_show.py`; import with `Tools/buzzer_round_import.py`; map with `Tools/buzzer_round_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Show_Floor` | Disc, radius 20.6 m (past the 20 m wall), 1 m thick, thin ring lines every 5 m. Origin at the centre of the top | `Floor` (`MI_Kit_ShowFloor`), `Line` (`MI_Kit_ShowLine`) | One flat convex box |
| `SM_Show_Pad_Circle`, `_Square`, `_Triangle`, `_Star` | Disc, radius 3 m, 3 cm proud, the symbol in white filling 70% of it, rim pattern solid, dashed, dotted or double. Origin at the centre of the base | `Pad` (one of `MI_Kit_ShowRed`, `MI_Kit_ShowBlue`, `MI_Kit_ShowYellow`, `MI_Kit_ShowGreen`, set per actor), `Symbol` (`MI_Kit_Cream`) | None (the floor carries the ball) |
| `SM_Show_Podium` | Three round tiers, radius 5, 3.2 and 1.6 m, tops at 1, 2 and 3 m, white with gold edges and lit steps, two ramps on tier 1 (3 m wide, rising 1 m over 6 m) along +X and -X. Origin at the base centre | `Podium` (`MI_Kit_ShowPodium`), `Trim` (`MI_Kit_Gold`), `Glow` (`MI_Kit_ShowNeon`) | One hull per tier, one per ramp (`UCX_`) |
| `SM_Show_Button` | Dome 1.8 m across, 10 cm high, chrome rim. Origin at the centre of the base | `Rim` (`MI_Kit_Silver`), `Top` (`MI_Kit_ShowLit`, the Blueprint swaps a dynamic colour) | None |
| `SM_Show_Star` | Fat five-point star, 0.6 m across, 0.2 m thick. Origin at the centre | `Star` (`MI_Kit_ShowStar`) | None |
| `SM_Show_Spot` | Spotlight disc, 5 m across, one-sided (`Mesh.one_sided`), 1 cm above the floor. Origin at the centre | `Spot` (`MI_Kit_ShowSpot`) | None |
| `SM_Show_Screen` | Screen 16 x 9 m in a chunky frame on a truss, 4 m off the ground. Origin at the foot centre, screen facing -Y | `Frame` (`MI_Kit_ShowFrame`), `Neon` (`MI_Kit_ShowNeon`), `MI_Kit_Iron` | None |
| `SM_Show_Desk` | Presenter desk with a big buzzer on it, 4 m wide. Origin at the foot centre | `Frame`, `Neon`, `MI_Kit_ShowRed` | None |
| `SM_Show_Riser` | 30-degree arc of audience risers, three steps of seats, inner radius 22 m. Origin at the arena centre, floor height | `Riser` (`MI_Kit_ShowRiser`), `Seat` (`MI_Kit_ShowBlue`) | None (outside the wall) |
| `SM_Show_Camera` | TV camera on a pedestal, 2 m. Origin at the foot | `MI_Kit_Iron`, `Frame` | None |
| `SM_Show_Truss` | 30-degree arc of lighting truss with lamps, radius 26 m. Origin at the arena centre | `MI_Kit_Iron`, `MI_Kit_ShowSpot` | None |
| `SM_Show_Flat` | Back wall flat, 8 m wide, 8 m tall, with a neon stripe. Origin at the foot centre | `Riser`, `Neon` | None |

**New materials** (instances of `M_Kit_Master`; `MI_Kit_Studio*` belongs to another game; check that every `MI_Kit_Show*` name is free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_ShowFloor` | Pale lilac grey (0.72, 0.7, 0.8) | `Variation` 0.06 |
| `MI_Kit_ShowLine` | White (0.9, 0.9, 0.95) | |
| `MI_Kit_ShowRed` | Red (0.9, 0.1, 0.1) | Emissive 0.3 |
| `MI_Kit_ShowBlue` | Blue (0.1, 0.35, 0.95) | Emissive 0.3 |
| `MI_Kit_ShowYellow` | Yellow (1.0, 0.8, 0.05) | Emissive 0.3 |
| `MI_Kit_ShowGreen` | Green (0.1, 0.75, 0.25) | Emissive 0.3 |
| `MI_Kit_ShowPodium` | White (0.92, 0.92, 0.95) | |
| `MI_Kit_ShowNeon` | Cyan (0.2, 0.9, 1.0) | Emissive strength 3 |
| `MI_Kit_ShowLit` | Pink (1.0, 0.2, 0.55) | Emissive strength 0; the Blueprint raises it to 3 when lit |
| `MI_Kit_ShowStar` | Gold (1.0, 0.8, 0.2) | Emissive strength 2, green kept below red |
| `MI_Kit_ShowSpot` | Pale yellow (1.0, 0.95, 0.7) | Emissive strength 1.5 |
| `MI_Kit_ShowFrame` | Dark navy (0.05, 0.06, 0.15) | |
| `MI_Kit_ShowRiser` | Purple (0.3, 0.12, 0.45) | Emissive 0.3 (= colour), no shadow casting |

**Map** (`Tools/buzzer_round_build.py`, safe to rerun):

- floor, four pads, the podium, eight `BP_BR_Button`, `BP_BR_Spot` on its loop;
- `BP_BR_Screen`, desk, risers, cameras, truss, flats;
- invisible walls (24 boxes, Pawn only, 800 high), 12 spawn markers;
- bright, even studio light: a soft key from the south, coloured rim lights, no deep shadows on the floor.

Add a `Gallery/Show` group to `KitGallery`, with all four pads and the podium.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Show_Buzzer` | New | The buzzer at every challenge's end: loud, short, unmistakable |
| `S_Countdown_Tick` | Existing | The last 3 s of each challenge |
| `S_Show_Ding` | New | Your pass, on your machine only |
| `S_Show_Sting_<Group>` | New, one per group (Pad, Crowd, Height, Touch, Bump, Spread, Move, Edge, Spot), about 1 s | Plays as a new line shows, so the ear learns the kind of challenge before the words |
| `S_Show_Fanfare` | New | "TRIPLE POINTS!" |
| `S_Show_Applause` | New | The finale |
| `S_Show_Voice_<Id>` | New, placeholder | The host voice until real lines exist (below) |
| `S_Show_Line_<Id>` | Recorded by Richard | The real host voice |
| `S_Music_Show`, `S_Music_ShowIntense` | New, 38 s loops | Music: a bouncy game-show bed; intense from 53 s |
| Bumps, jump, boost, countdown go, win | Existing | |

**The host voice.** No text-to-speech service is assumed.

- **The real voice is recorded lines.** Richard records one short line per row (the row's `Words`, said cheerfully) plus four announcer lines: "Eight challenges!", "Triple points!", "Final buzzer!" and "Nobody!". That is 22 lines of one to four words. Each goes in `Imports/Audio/Voice/<Id>.wav`.
- `Tools/audio/make_show_audio.py` trims, normalises and adds a light studio reverb to each recorded line, writing `S_Show_Line_<Id>`.
- **Until a line is recorded**, the same script synthesises a placeholder `S_Show_Voice_<Id>`: one formant "syllable" per word on a rising, cheerful contour. It isn't words, but it marks the moment and the rhythm.
- The row's `Voice` points at the recorded line when there is one, else the placeholder. The voice plays on every machine, unattenuated, just after the sting.

The rest is synthesised by the same `Tools/audio/make_show_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. A first-time player (and a child) knows what to do within 2 s of a line showing, from the icon, the voice and the live tick.
2. The crowd challenges make players read each other: they change their minds mid-challenge.
3. The medley feels varied: no two consecutive challenges feel the same.
4. The last two can change the result without making the first six pointless.

**What to measure** (fun log over five rounds with 3 to 4 windows, the host playing by hand):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Pass rate per row (players trying) | 30% to 80% | A row under 15% or over 95% over five rounds: retune its tolerance or cut it |
| Buzzers that pay nobody | Under 1 in 10 | Over 2 in 10 |
| Seconds from the line showing to the first move toward a passing spot (`firstmove`) | Under 2.5 s | Over 4 s: the line doesn't read; simplify the words or add time |
| Crowd rows where a player's live mark changed from tick to cross or back in the last 3 s | Over 40% | Under 15%: nobody reads the crowd |
| Leader after challenge 6 still wins | Under 60% of rounds | Over 80%: the triple points don't matter |
| Leader changes per round | 2 or more | Under 1 |

**Lazy tests:**

- STAND STILL: last, or tied for last (it may pass `Freeze` or a crowd row by chance).
- WANDER: below anyone trying.
- Boost every time it is ready: must not win (it passes `KeepRolling` and maybe `BumpMost`, nothing else reliably).
- Park on the podium's top tier: must not win (it passes only `Highest` and sometimes `Alone`).
- Hug the wall: must not win (only `Edge`).

**By hand, with a first-timer:** if possible, have someone who hasn't seen the game (ideally a child) play three rounds with the placeholder voice and then with any recorded lines, and note which lines they didn't act on.

**Kill criteria:** after two rounds of tuning (`ChallengeSeconds` 8 to 10, tolerances, the pool trimmed), first-time players still take over 4 s to move on most lines, or the rows that pass are the same few balls every time (the fastest roller wins everything). Then rework (fewer, bigger challenge kinds with a longer window, or show the next line during the current one) or drop the game.

**Script scenario:** `Tools/mp_test/buzzer_round.py`, with 3 windows, with `ForceRows` set to `OnRed`, `Highest`, `Stamp`, `BumpMost`, `QuietColour`, `Furthest`, `Alone`, `BiggestGroup`.

1. `OnRed`: move the host's ball onto red and a client off it; check at the buzzer only the host scores, on every machine.
2. `Highest`: put a client on tier 2 and the host on tier 1; check only the client scores.
3. `Stamp`: roll a client onto a lit button and check it claims it on every machine and the button shows its colour.
4. `BumpMost`: have a client bump two balls and the host one; check only the client scores.
5. `QuietColour`: two balls on blue, one on green; check the green ball scores 1 and the others don't. Then the crowd rows at 3 points.
6. **Grace at 150 ms:** a client that reaches red on its own screen 0.1 s before the buzzer passes; one that reaches it 0.3 s after doesn't.
7. Count `Server: Error for` lines over the whole round at 150 ms (the pass mark is 0 above the bump baseline).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Buzzer Round to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Read, roll, buzzer"). In its body link docs/minigames/buzzer-round.md. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Buzzer Round grey-box from docs/minigames/buzzer-round.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("BuzzerRound", "BUZZER ROUND", modules ["Score", "Timer"]).
- Build the studio from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section (pads
  as thin coloured cylinders with a white cube or cone symbol, podium as three stacked cylinders with ramps),
  with invisible walls and 12 spawn markers, from a rerunnable Tools/buzzer_round_build.py.
- Make S_BR_Challenge, E_BR_Check, E_BR_Pay and DT_BR_Challenges with every row in the challenge pool table,
  exactly as written (tolerances, pay modes, crowd flags, groups, MinPlayers). Write one host check function
  per E_BR_Check value, the draw rules, the buzzer grace, ForceRows, and every rule in the Rules section with
  the Tune variables as game mode defaults, plus BP_BR_GS, BP_BR_PC, BP_BR_Button, BP_BR_Star and BP_BR_Spot.
- Build the shared fun log and per-player pop if they don't exist yet, as the playbook describes, and use them.
- Use only the shared HUD plus a plain text challenge line (words only, no icon yet), a plain buzzer bar and a
  plain live tick under your ball. Play the engine's default beep as a placeholder voice.
- Fill DA_MG_BuzzerRound and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows, and report the
fun_report numbers against the spec's Fun test table, including the pass rate of every row seen. Save as you go.
Restart the editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Buzzer Round (docs/minigames/buzzer-round.md, Networking and Fun test sections). Write
Tools/mp_test/buzzer_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
every forced row's result from the client side as well as the host, the buzzer grace at 150 ms, and that the
same scores show on every machine after every buzzer. Fix what fails, then record results and lessons in the
spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Buzzer Round HUD from the UI section of docs/minigames/buzzer-round.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the challenge card
(icon, words, hint), the buzzer bar with round pips and the live tick under your ball, shown over a screenshot
of the grey-box at 8 balls, with four sample rows including a crowd row, and stop for me to pick. The line must
be readable by a child: icon first, a few big words. After I pick: draw the 18 T_UI_BR_ glyphs with
Tools/action_icons.py and check each at 34 and 96 pixels, build WBP_BR_HUD and WBP_BR_Screen from WBP_Pill,
WBP_Badge and WBP_PromptLine (no new texture per colour), the pad counts, payer ticks and pops. Check it by
screenshot on host and client.
```

**Stage 4: art**

```
Make the Buzzer Round art from the Art section of docs/minigames/buzzer-round.md, following docs/art-kit.md.
Write Tools/blender/assets/game_show.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed, one-sided spot disc), build it with build_kit.py, import with a new
Tools/buzzer_round_import.py (Nanite off, materials from manifest.json, create the listed MI_Kit_Show
instances after checking the names are free; MI_Kit_Studio is another game's), and add a Gallery/Show group to
KitGallery. Show me captures of each piece in the lit gallery before placing them. After I approve, switch
Tools/buzzer_round_build.py from grey-box to the real pieces, set the studio lighting, and check the intro sweep
clears the screen and truss with captures along its path.
```

**Stage 5: sound**

```
Make the Buzzer Round sounds from the Sound section of docs/minigames/buzzer-round.md with a new
Tools/audio/make_show_audio.py modelled on make_zombie_audio.py (loops without clicks): the buzzer, ding, one
sting per group, fanfare, applause, music, and a placeholder voice per row. Make the script also take any
recorded lines in Imports/Audio/Voice/<Id>.wav (trim, normalise, light reverb) and point each row's Voice at
the recording when there is one. Import and wire them. Then give me the list of the 22 lines to record, with
file names, and tell me which sounds I need to listen to.
```

**Stage 6: playtest and docs**

```
Buzzer Round has been played by hand; my notes are below. Turn each note into a tuning change, a row change or a
rule change, explain each in the spec's Playtest notes, apply them, and add what was learned to
docs/implementation.md and docs/minigame-framework.md (especially about data-driven challenges). Tick the
checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Grey-box playable; all 18 rows in the data table with their checks
- [ ] Fun gate passed (numbers recorded below, with every row's pass rate)
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms; buzzer grace checked; same scores on every machine
- [ ] HUD mock-up picked; HUD, screen, glyphs, live tick and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; voice lines recorded or placeholders accepted
- [ ] Played by hand with real players, ideally a child
- [ ] Lessons added to the docs

## Open questions

- Should the next line show (greyed) during the current challenge, to give readers a head start? Only if `firstmove` stays over 2.5 s.
- With at most 12 points, should there be a tiebreak (points from the last two first)? The framework allows shared places.
- Is `KeepRolling` paired badly with "boost every time"? Check in the lazy test.
- Can the giant screen's widget read at the follow camera's distance, or is the HUD card enough on its own?
- Does the Score module share places on a tie?

## Playtest notes

None yet.
