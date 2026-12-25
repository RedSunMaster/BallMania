# Buzzer Round

**Status:** spec only, written 20 December 2026, pay and challenge pool rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#20-buzzer-round); build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Eight instant challenges, eight seconds each: read it, do it, and shove a rival off it before the buzzer |
| Three words | Read, roll, buzzer |
| Format | Micro-game medley: free-for-all, a pass scores for every ball that missed, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 4 to 12) |
| Cost | M. New: challenges as data rows (a struct, an enum and a data table) with one host check function per kind; a host voice |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/BuzzerRound` |
| Theme | A bright TV game-show studio: a round floor with four coloured pads, a stepped podium in the middle, a giant screen, neon trim, audience risers |

## Rules

1. Balls start on a ring 1500 out from the centre (12 `BP_MinigameSpawn` markers), between the pads, none on a pad, the podium or a button.
2. **A round is eight challenges.** The host draws them from the data table at the start of the round (see the draw rules below). Each shows as one line with an icon on the giant screen and the HUD, and is spoken. Nobody goes out.
3. **Timing:**
   - 0 to 3 s: shout "8 CHALLENGES!".
   - Challenge 1 shows at 3 s; its buzzer is at 13 s (two extra seconds to learn the format).
   - Challenges 2 to 8 are `ChallengeSeconds` (8) each: buzzers at 21, 29, 37, 45, 53, 61 and 69 s.
   - There is no restage: at each buzzer the result is judged, the balls that passed light up, and the next line is already showing.
4. **Pay:** every ball that passes scores 1 point for each ball that did **not** pass, at least `PayMin` (1) and at most `PayMax` (5).
   - Six of eight pass: they get 2 each. One of eight passes: it gets 5. Everybody passes: 1 each. Nobody passes: nobody scores.
   - A player who has left doesn't count as a miss.
   - The eighth challenge pays double (`FinalMult` 2), after the limit of 5, so 10 at most. Shout "LAST ONE! DOUBLE!" when it shows, at 61 s.
5. **Shoving is the game.** Boost and bumps work normally. A rival knocked off the spot loses the whole challenge and is worth 1 more to everybody who passes. Pads are small enough to be knocked off (`PadRadius`, by player count). Only where you are at the buzzer counts.
6. **What it is worth, live.** The screen and the HUD show "WORTH 5": how many balls are failing right now, between 1 and 5, doubled on the last challenge. The fewer balls are passing, the bigger the number.
7. **Judging at the buzzer** (host only):
   - A check on where you are passes if it is true at **any** host sample from the buzzer to `BuzzGrace` (0.2 s) after it. This covers a client's lag: the host sees a client about one trip late.
   - The height ranking is taken from the host's view at the buzzer + 0.1 s.
   - A check on what you did (bumps, buttons, stars, stillness) counts from the challenge showing to the buzzer + `BuzzGrace`.
   - Pay is worked out once, when the grace is over and everybody's result is known.
8. **The challenge pool** is the table below. Each row's check is exactly what the host does.
9. **The end:** at the last buzzer (69 s), after judging, the finale: balls freeze, the finale camera looks down on the studio from above the screen (`FinalePoint`), every ball that scored on the last challenge lights up, and the scoreboard tallies. `bFinale` is cleared at 74.5 and the Timer ends the game at 75. Most points wins.
10. **Nobody falls out.** The floor is walled with invisible Pawn-only walls (800 high) at the edge.

There is no catch-up rule. One pass that others miss is worth several ordinary ones, and shoving the leader off costs them the whole challenge.

### Scoring, 25 December 2026

The first version paid 1 point to everybody who passed and 3 on each of the last two challenges. Twelve balls could park on one pad, all score the same and never touch, and half of all the points sat in the last 16 s. With two players the last challenges could hardly separate anybody. Compared on paper only:

| Option | Verdict |
|---|---|
| **1 for each ball that misses** | **Chosen.** One sentence makes every challenge a fight: a rival shoved off is a point more for you |
| 1 for passing, 3 on the last two (the old rule) | Easy to explain, but no reason to meet, and many ties |
| Places for half the players | "First to get there", the fault Richard found in Mole in One |
| Miss one and you're out | Several games here already do this, and a child who misreads one line sits out |
| 3, 2 and 1 for the best three | "Best" means nothing on half the challenges, and most of a big field gets nothing |

Two limits were added after a second look. Pay stops at 5, or a sole pass among twelve would pay 22 on the last challenge; now the last is worth at most 10 of a possible 45. Challenges nobody can spoil, or that everybody passes together, are cut: QUIETEST COLOUR is only used from 5 players, FREEZE! only with two, and BUSIEST COLOUR, A COLOUR TO YOURSELF, GET AWAY FROM EVERYONE, KEEP ROLLING and TOUCH THE EDGE are gone.

### The challenge pool

Shapes on the floor: four pads, each a disc of radius `PadRadius` (200, 250 or 300) at radius 1100 from the centre, colour plus a big white symbol: **red circle** (north-east), **blue square** (north-west), **yellow triangle** (south-west), **green star** (south-east). The podium in the middle has three tiers: tier 1 radius 500, top at 100; tier 2 radius 320, top at 200; tier 3 radius 160, top at 300. Ball centres are 25 above what they rest on.

Definitions used by the checks:

- **On a pad:** horizontal distance from the pad centre at most `PadRadius` + `Tolerance`, and centre no more than 200 above the floor (a hop over the pad counts).
- **Tier:** the highest tier for which the ball's centre is within the tier's radius + 20 horizontally, and between 5 below and 400 above the tier's top; else tier 0, the floor.
- **Rolled:** horizontal distance the host saw the ball travel, summed from 0.1 s samples.

| Row (`Id`) | Words on screen | Icon | Check, exactly | Tolerance | Who passes | `bFinal` | Players | Group |
|---|---|---|---|---|---|---|---|---|
| `OnRed` | BE ON RED | Red circle | On the red pad | 40 | All who are on it | Yes | 2 or more | Pad |
| `OnBlue` | BE ON BLUE | Blue square | On the blue pad | 40 | All who are on it | Yes | 2 or more | Pad |
| `OnYellow` | BE ON YELLOW | Yellow triangle | On the yellow pad | 40 | All who are on it | Yes | 2 or more | Pad |
| `OnGreen` | BE ON GREEN | Green star | On the green pad | 40 | All who are on it | Yes | 2 or more | Pad |
| `Highest` | BE HIGHEST | Arrow up over the podium | Find the highest tier any ball is on. If it is 1 or more, every ball on that tier passes | Tier by footprint + 20; jumps don't count above 400 | All on the top tier | Yes | 2 or more | Height |
| `Stamp` | STAMP A BUTTON | A hand pressing a lit button | At the challenge's start, ceil(players / 2) of the 8 buttons light. The first ball whose centre comes within 90 (horizontal) of a lit button, and no more than 150 above it, claims it. One claim per ball per challenge | 90 radius | Each claimer | No | 2 or more | Touch |
| `GrabStar` | GRAB A STAR | A star | At the start, ceil(players / 3) stars appear on the floor at random spots at least 500 from every ball. The first ball within 80 of a star takes it. One star per ball | 80 radius | Each taker | No | 2 or more | Touch |
| `BumpMost` | BUMP THE MOST | Two balls clashing | Count, for each ball, the hits it made as `Initiator` in `OnBump` with closing speed at least 250, each victim at most once a second. The highest count (at least 1) passes; ties all pass | Speed 250 | Top, shared | No | 2 or more | Bump |
| `Spotlight` | GET IN THE LIGHT | A spotlight beam | A spotlight disc (radius 250) drifts round a loop during this challenge only. Centre within 250 + 40 of its centre at the buzzer (its position from the server clock) | 40 | All in the light | Yes | 2 or more | Spot |
| `Freeze` | FREEZE! | A snowflake | Rolled no more than 100 in the 1.5 s before the buzzer. A generous dead zone, so the host never judges exact stillness | 100 over 1.5 s | All who are still | No | 2 only | Move |
| `Alone` | BE ALONE | A ball in an empty ring | No other ball's centre within `AloneRadius` (400, horizontal) | 400 radius | All who are alone | Yes | 3 or more | Spread |
| `BiggestGroup` | JOIN THE BIGGEST GROUP | A huddle of balls | Link every two balls whose centres are within 250. The largest linked group, if it has 2 or more, passes; tied groups all pass | 250 link | All in the group | No | 4 or more | Spread |
| `QuietColour` | QUIETEST COLOUR | Four pads, one with a single ball | Count the balls on each pad. Of the pads with at least 1, find the smallest count. Every ball on a pad with that count passes (tied pads all pass) | 40 on each pad | All on a quietest pad | No | 5 or more | Crowd |

`bFinal` marks the challenges a late shove can still change, so they may come last. Left out on purpose: anything judged on height in the air ("be in the air"), exact stillness or exact timing, which the host can't judge fairly under lag (design rule 9).

**Draw rules** (`DrawRound`, at the start of the round, after the lobby closes so the head count is known):

1. Drop rows that don't fit the player count (`MinPlayers`, `MaxPlayers`).
2. The first challenge is always one of the four "BE ON" colours, to teach the format.
3. The eighth comes from rows with `bFinal`, by `Weight`.
4. The other six come from the rest by `Weight`.
5. No row twice in a round, and never the same group twice running, the eighth included.
6. At most two "BE ON" colours in a round. With two players all four may come up.
7. If the draw gets stuck, start it again. If eight rows can't be found at all, allow one more "BE ON" colour. That only happens with 3 players if a row is cut.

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
| 3 to 13 s | Challenge 1 (10 s). Always a "BE ON" colour. The buzzer, the balls lighting up and the pay teach the format |
| 13 to 61 s | Challenges 2 to 7, 8 s each. A scramble across the floor at every new line, and shoving in the last second of each |
| 53 s | The music switches to its intense version |
| 61 to 69 s | Challenge 8: "LAST ONE! DOUBLE!" |
| 69 s | The last buzzer; finale over the studio |
| 75 s | Results by points |

## Tuning

All on `BP_MG_BuzzerRound_GM`, category `Tune`, except per-row values, which are in `DT_BR_Challenges`. Change the defaults and rows, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `ChallengeSeconds` | 8 | More time to read and get there | Faster, more frantic |
| `FirstExtra` | 2 s | Gentler start | |
| `PayMin`, `PayMax` | 1, 5 | A higher limit pays a sole pass in a big field more | A lower limit makes every challenge count the same |
| `FinalMult` | 2 | The last challenge decides more rounds | 1 turns it off |
| `PadRadius` (2 to 4, 5 to 8, 9 to 12 players) | 200, 250, 300 | More balls pass together | More shoving, fewer passes |
| `BuzzGrace` | 0.2 s | Forgive more lag | Stricter buzzer |
| `AloneRadius` | 400 | Harder to be alone | Easier |
| Row `Tolerance` | per row | Easier to pass | Harder |
| Row `Weight` | 1 (0.5 for `Freeze`, 0.25 for each "BE ON" colour). The first challenge ignores it | See it more often | Less often |
| Lit buttons, stars | players / 2, players / 3 | More winners per touch challenge | Fewer |
| `ForceRows` | empty | | For testing only |

## Player counts

| Players | Rows available | Pad radius | Lit buttons, stars | Notes |
|---|---|---|---|---|
| 2 | 10: the four colours, `Highest`, `Stamp`, `GrabStar`, `BumpMost`, `Spotlight`, `Freeze` | 200 | 1, 1 | A duel: pass alone and you gain 1 on your rival, pass together and nothing changes. The last is worth 2. Rounds repeat sooner than with more players. No AI |
| 3 | 10, with `Alone` in place of `Freeze` | 200 | 2, 1 | At most two colours, so the other six rows all come up |
| 4 | 11, with `BiggestGroup` | 200 | 2, 2 | |
| 5 to 8 | 12, with `QuietColour` | 250 | 3 to 4, 2 to 3 | With more balls than pads somebody always has to share |
| 9 to 12 | 12 | 300 | 5 to 6, 3 to 4 | The floor (radius 2000) holds 12 without a bigger arena. The limit of 5 mostly matters here, and so does the live pass mark |

## Finishing order

The Score module ranks by total. Ties share a place and go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_BR_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 800 | The floor is 4000 across; any spot must be reachable in about 5 s |
| `JumpZ` | 0 (keep 700) | Climb the podium tiers (100 a step) |
| `bCanBoost` | on, "BOOST" | Reach a far pad in time; ram a rival off a spot |
| `BoostPower` | 3.0 | Default |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0, so a ram clears a pad.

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
- **Pads:** four discs of radius 200, 250 or 300 (`PadRadius`, by player count) at radius 1100 (centres at (+-780, +-780)), 3 cm proud of the floor (no step to climb). Red circle north-east, blue square north-west, yellow triangle south-west, green star south-east. Each has its symbol filling most of the disc in white and its own rim pattern (solid, dashed, dotted, double), so colour is never the only cue.
- **Podium:** three round tiers in the middle: radius 500 with its top at 100, radius 320 at 200, radius 160 at 300. Two ramps up to tier 1 (300 wide, 100 rise over 600), on the east and west; tiers 2 and 3 are climbed by jumping (100 a step). Tier 3 holds two or three balls.
- **Buttons:** 8 on a ring of radius 1650, at 22.5 degrees off the pads' angles so none sits on a pad. Each is a 180-wide dome 10 high with no collision (a ball rolls over it).
- **Spotlight loop:** a closed path of radius 1300 round the centre, passing over the outer part of each pad, used only by `Spotlight`.
- **Spawn markers:** 12 on a ring of radius 1500, on the angles of the gaps between pads and buttons, 92 above the floor.
- **Giant screen:** 16 x 9 m on a truss behind the north wall, tilted 10 degrees down, showing the challenge line and icon (a widget component). The intro sweep must clear it.
- **Scenery:** audience risers on the south and side arcs, outside the wall; a presenter's desk by the screen; TV cameras on pedestals; a lighting truss ring 12 m up, kept wider than the intro path.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `S_BR_Challenge` | Struct | `Words` (Text, capitals, three or four words at most), `Icon` (Texture2D), `Check` (`E_BR_Check`), `Param` (int: the pad for "BE ON"), `Tolerance` (float), `Threshold` (float: distance, speed or radius the check uses), `Window` (float: seconds looked back by movement checks), `bFinal` (bool), `Group` (Name), `MinPlayers` and `MaxPlayers` (int), `Weight` (float), `Voice` (SoundBase), `Sting` (SoundBase) |
| `E_BR_Check` | Enum | `OnPad`, `QuietColour`, `HighestTier`, `StampButton`, `GrabStar`, `BumpMost`, `Alone`, `BiggestGroup`, `RolledAtMost`, `InSpotlight` |
| `DT_BR_Challenges` | Data table of `S_BR_Challenge` | The 13 rows in the pool table. A new challenge is a new row, plus a new `E_BR_Check` value and check function only if no existing check fits |
| `BP_MG_BuzzerRound_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `Draw` (eight row names), `Index`; `Samples` (per ball, 0.1 s positions for the last 2 s), `BumpCounts` (per ball, with the time of its last counted hit on each victim), `Claims`; `ChallengeTick` (0.05 s: touches, samples), `OnBump` override, `DrawRound`, `StartChallenge(Row)`, `Buzz`, `Judge(Row)` (switch on `Check` to one function per check: `CheckOnPad`, `CheckQuietColour`, and so on, each returning the passing balls), `Pay(Passers)` (counts the misses among balls still playing, applies `PayMin`, `PayMax` and `FinalMult`), `StartFinale`, `FinaleEnd`, `ResetArena`; game-state class `BP_BR_GS`, controller `BP_BR_PC` |
| `BP_BR_GS` | `BP_Minigame_GS` | Replicated: `RowName`, `Index` (1 to 8), `ShowAt`, `BuzzAt` (server times), `LitButtons` (byte mask), `ButtonOwners` (8 player states), `Payers` (array of player states from the last buzzer), `PayAmount`, `PadRadius` |
| `BP_BR_PC` | `BP_Minigame_PC` | Movement defaults; `bUseHudFrame` and `FeedHud`; plays the row's `Voice` and `Sting` when `RowName` changes; the live pass mark and the live "WORTH" number (local, display only) |
| `BP_BR_Pad` | Actor, placed 4 times, not replicated | Pad index; scales its mesh to `PadRadius` from the game state, pulses when it is the target, and shows how many balls are on it for `QuietColour` |
| `BP_BR_Button` | Actor, placed, not replicated | Index 0 to 7; lit and owner colour from `LitButtons` and `ButtonOwners` |
| `BP_BR_Star` | Actor, replicated | Spawned and destroyed by the host for `GrabStar` |
| `BP_BR_Spot` | Actor, placed, not replicated | The spotlight on its loop from the server clock, shown only while the row is `Spotlight`. The host uses the same function |
| `BP_BR_Screen` | Actor, placed, not replicated | The giant screen with a widget component (`WBP_BR_Screen`) that reads the game state |
| `WBP_BR_Screen` | UserWidget | The picture on the giant screen in the world. See UI |
| `DA_MG_BuzzerRound` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

The shared pieces used here (see the [playbook](README.md#shared-pieces)):

- **Fun log.** Events: `score`, `lead`, `challenge` (value = row index in the table), `pass` (player, value = points), `nobody` (a buzzer nobody passed), `everybody` (a buzzer everyone passed).
- **Pop over a ball** (`UI/Widgets/WBP_WorldPop`), for "+2" over every ball that passes. A buzzer can pay up to 12 players in one frame, which one `Shout` slot can't carry.
- **Head-count scaling** (`PlayersAtStart`), for the draw, `PadRadius`, lit buttons and stars.

## Networking

- The host decides every check at the buzzer, from its own positions, plus bump counts from `OnBump` and touches by distance on its 0.05 s tick. Nothing is judged on a client.
- **Generous by design:** every positional check has a tolerance (40 on pads and in the light, tiers by footprint), and passes if true at any host sample in the 0.2 s after the buzzer. A client that arrives on its own screen up to about 0.1 s before the buzzer still passes at 150 ms.
- **Late shoves are the weak point.** A client pushed off a pad just before the buzzer may see itself still on it, or the other way round. The grace favours the ball that was on the spot.
- `Freeze` looks back 1.5 s with a wide threshold (100 rolled), so a trip of lag doesn't change the answer.
- **`BumpMost` may not survive lag.** In Shade Parade's tests bumps with a known starter fell from 450 to 14 between 0 and 150 ms. If a client's hits don't count, cut the row: every player count still has enough rows (draw rule 7).
- **First touch** (buttons, stars) goes to whoever the host sees first. At 150 ms a client may see itself arrive first and lose the claim. The 90 radius and having a button for every two players keep this rare; the claimed button turns the claimer's colour on every machine, so the result is visible.
- The game adds no movement of its own: no launches, teleports or pulls. Only normal bumps move balls.
- `RowName`, `BuzzAt`, `Payers`, `PayAmount` and the button state replicate on the game state; call `ForceNetUpdate` at every buzzer and line change.
- The live pass mark and the "WORTH" number are worked out on each machine from replicated positions with the same check function. They are a display and can disagree with the host near a tolerance edge; the host's result is the one that counts.
- Every machine shows the same scores after every buzzer.

## UI

**Definition:**

- `DisplayName` BUZZER ROUND.
- `Tagline` "Read, roll, buzzer".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Do what the screen says before the buzzer." / "Pass to score 1 for each ball that fails." / "Shove rivals off! The last one is double."
- `Controls`: Move, Jump, Boost.
- `AccentColour` show pink (0.95, 0.2, 0.55).
- `Icon`: a big round buzzer with a lightning flash.

**Briefing:** the shared screen, with jump and boost rows.

**The challenge line** (the most important element; it must be readable by a child):

- Shown on the giant screen and in the HUD frame's top centre at the same time.
- **Icon first:** on the giant screen a big white glyph on a coloured `WBP_Badge` (the pad colour for "BE ON" rows; show pink otherwise), then the words in Lilita One, capitals, at most four words, with "WORTH 5" under them.
- **Spoken** as it appears (see [Sound](#sound)), so a player who can't read yet hears it.
- The icons are `T_UI_BR_<Id>`, one white glyph per row, drawn by `Tools/action_icons.py` in the style of `T_UI_TickGlyph`: they must read at 34 pixels as well as 96.
- **In the world**, the target lights up: the named pad pulses; the podium tiers glow for `Highest`; lit buttons glow; stars spin; the spotlight appears. For `QuietColour`, a white number with a dark purple outline floats over each pad showing how many balls are on it, so the quietest can be found.

**HUD:** the shared HUD frame (`bUseHudFrame`, filled in `FeedHud`). No HUD widget of this game's own.

- **The line:** `SetHeldAlert`, in the pad's colour for "BE ON" rows. The longest lines wrap to two.
- **Buzzer bar:** `SetMeter`, emptying over the challenge and pulsing for the last 3 s, with the row's icon (`SetMeterIcon`) and its worth as the tag (`SetMeterTag`, "WORTH 5").
- **How far along:** the pill under your place (`SetWinRule`), "3 OF 8", and "LAST ONE x2" on the eighth.
- Clock, scores and the boost ring come from the frame itself.

**Live pass mark**, in the world under your own ball: a green tick badge when you'd pass right now, a grey cross when not. Shape plus colour. On touch rows it turns to a tick once you have claimed.

**At the buzzer:**

- Every passing ball flashes green and a tick with the real amount ("+3") rises over it, seen by everyone. Gold on the last challenge.
- For a miss, a small white "NOT THIS TIME" beside your own ball (`PushValue`).

**Shouts** (one at a time, so only for global moments): "8 CHALLENGES!" at 0 s, "LAST ONE! DOUBLE!" at 61 s, "FINAL BUZZER!" at 69 s. "NOBODY!" if a buzzer pays nobody, unless another shout is showing.

**Camera:** the default follow camera, with `ViewScale` 1.3, so the giant screen is behind the action and the HUD carries the line.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/game_show.py`; import with `Tools/buzzer_round_import.py`; map with `Tools/buzzer_round_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Show_Floor` | Disc, radius 20.6 m (past the 20 m wall), 1 m thick, thin ring lines every 5 m. Origin at the centre of the top | `Floor` (`MI_Kit_ShowFloor`), `Line` (`MI_Kit_ShowLine`) | One flat convex box |
| `SM_Show_Pad_Circle`, `_Square`, `_Triangle`, `_Star` | Disc, radius 3 m (the Blueprint scales it across to 2, 2.5 or 3 m), 3 cm proud, the symbol in white filling 70% of it, rim pattern solid, dashed, dotted or double. Origin at the centre of the base | `Pad` (one of `MI_Kit_ShowRed`, `MI_Kit_ShowBlue`, `MI_Kit_ShowYellow`, `MI_Kit_ShowGreen`, set per actor), `Symbol` (`MI_Kit_Cream`) | None (the floor carries the ball) |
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

- floor, four `BP_BR_Pad`, the podium, eight `BP_BR_Button`, `BP_BR_Spot` on its loop;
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
| `S_Show_Sting_<Group>` | New, one per group (Pad, Crowd, Height, Touch, Bump, Spread, Move, Spot), about 1 s | Plays as a new line shows, so the ear learns the kind of challenge before the words |
| `S_Show_Fanfare` | New | "LAST ONE! DOUBLE!" |
| `S_Show_Applause` | New | The finale |
| `S_Show_Voice_<Id>` | New, placeholder | The host voice until real lines exist (below) |
| `S_Show_Line_<Id>` | Recorded by Richard | The real host voice |
| `S_Music_Show`, `S_Music_ShowIntense` | New, 38 s loops | Music: a bouncy game-show bed; intense from 53 s |
| Bumps, jump, boost, countdown go, win | Existing | |

**The host voice.** No text-to-speech service is assumed.

- **The real voice is recorded lines.** Richard records one short line per row (the row's `Words`, said cheerfully) plus four announcer lines: "Eight challenges!", "Last one, double!", "Final buzzer!" and "Nobody!". That is 17 lines of one to four words. Each goes in `Imports/Audio/Voice/<Id>.wav`.
- `Tools/audio/make_show_audio.py` trims, normalises and adds a light studio reverb to each recorded line, writing `S_Show_Line_<Id>`.
- **Until a line is recorded**, the same script synthesises a placeholder `S_Show_Voice_<Id>`: one formant "syllable" per word on a rising, cheerful contour. It isn't words, but it marks the moment and the rhythm.
- The row's `Voice` points at the recorded line when there is one, else the placeholder. The voice plays on every machine, unattenuated, just after the sting.

The rest is synthesised by the same `Tools/audio/make_show_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Do you know what to do within a couple of seconds of a line showing, from the icon, the voice and the tick? Ideally ask a child too.
2. Do balls shove each other off in the last second, or does everybody sit on the pad together? If so, make `PadRadius` smaller.
3. Does the "WORTH" number make you go for the challenge others are missing?
4. Do late shoves feel fair to the player who was pushed?
5. Does any challenge feel like a chore, or come up too often with two players?

**Script:** `Tools/mp_test/buzzer_round.py`, host and one client, with `ForceRows` set to `OnRed`, `Highest`, `Stamp`, `GrabStar`, `BumpMost`, `Spotlight`, `Freeze`, `OnBlue`.

1. `OnRed`: put the host on red and the client off it. Only the host scores, 1 point, on both windows.
2. `Highest`: put the client on tier 2 and the host on tier 1. Only the client scores.
3. `Stamp` and `GrabStar`: roll the client onto each. It claims them, and both windows show it.
4. `BumpMost`: have the client ram the host twice. Only the client scores.
5. `Spotlight` and `Freeze`: both pass, and both get 1.
6. `OnBlue` last, with the host shoving the client off just before the buzzer: the host gets 2.
7. Both windows agree on the results, and a second round starts clean.

A forced row skips the player limits. With only two balls the script can't show the limit of 5: check `Pay` by calling it with made-up counts (1 of 8 pays 5, and 10 on the last).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Buzzer Round to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Read, roll, buzzer"). In its body link docs/minigames/buzzer-round.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Buzzer Round grey-box from docs/minigames/buzzer-round.md, following docs/minigames/README.md
(stage 1) and docs/minigame-framework.md.
- Create it with Tools/new_minigame.py ("BuzzerRound", "BUZZER ROUND", modules ["Score", "Timer"]).
- Build the studio from engine cubes, cylinders and existing kit pieces at the sizes in the Arena section (pads
  as thin coloured cylinders with a white cube or cone symbol, podium as three stacked cylinders with ramps),
  with invisible walls and 12 spawn markers, from a rerunnable Tools/buzzer_round_build.py.
- Make S_BR_Challenge, E_BR_Check and DT_BR_Challenges with every row in the challenge pool table,
  exactly as written (tolerances, final flags, groups, player limits). Write one host check function
  per E_BR_Check value, the draw rules, the buzzer grace, ForceRows, and every rule in the Rules section with
  the Tune variables as game mode defaults, plus BP_BR_GS, BP_BR_PC, BP_BR_Pad, BP_BR_Button, BP_BR_Star and BP_BR_Spot.
- Use the shared fun log and world pop.
- Use the shared HUD frame (bUseHudFrame, FeedHud) for the challenge line (words only, no icon yet) and the buzzer
  bar, and a plain live tick under your ball. Play the engine's default beep as a placeholder voice.
- Fill DA_MG_BuzzerRound and leave it disabled until Richard has played it.
Then play one full round with a host and one client and check every rule once. Save as you go.
Restart the editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Buzzer Round (docs/minigames/buzzer-round.md, Networking and What to check sections). Write
Tools/mp_test/buzzer_round.py as the spec describes and run it with a host and one client. Check
every forced row's result from the client side as well as the host, and that the same scores show on both
machines after every buzzer. Fix what fails, then record results and lessons in the
spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Build the Buzzer Round UI from the UI section of docs/minigames/buzzer-round.md and the UI style in
docs/unreal/conventions-and-resources.md, on the shared HUD frame. The line must be readable by a child: icon
first, a few big words. Draw the 13 T_UI_BR_ glyphs with Tools/action_icons.py and check each at 34 and 96
pixels, fill the frame in FeedHud (line, buzzer bar, worth, how far along), build WBP_BR_Screen from WBP_Pill
and WBP_Badge (no new texture per colour), the pad counts, the live tick and the pops. Check it by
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
the recording when there is one. Import and wire them. Then give me the list of the 17 lines to record, with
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
- [ ] Created with `new_minigame`; definition registered; Richard enables it after playing
- [ ] Grey-box playable; all 13 rows in the data table with their checks
- [ ] Returns a finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on every challenge and the results
- [ ] HUD frame filled; screen, glyphs, live tick and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard; voice lines recorded or placeholders accepted
- [ ] Played by hand with real players, ideally a child
- [ ] Lessons added to the docs

## Open questions

- Should the next line show (greyed) during the current challenge, to give readers a head start? Only if players keep starting late.
- Does `BumpMost` work for a client under lag, or should it go?
- With two players, is `Freeze` worth keeping? Standing still is dull, but the pool is thin without it.
- Can the giant screen be read at the follow camera's distance, or is the HUD line enough on its own?

## Playtest notes

None yet.
