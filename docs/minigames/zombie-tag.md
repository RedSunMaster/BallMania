# Zombie Tag

Built 17 December 2026; rules, Blueprints and the original tests are in [implementation.md](../implementation.md#zombie-tag). This page keeps the playtest notes.

## Playtest notes

### HUD frame, 23 December 2026

On the shared [HUD frame](../minigame-framework.md#hud-frame). Tested by script only: host and three clients, also at 150 ms, leaving mid-round, and on a Cookie Grab board trip (`Tools/hud/games/elim_checks.py`). Captures in `Saved/HUD/games/ZombieTag/`.

- Meter with a zombie face, labelled NEXT ZOMBIE: fills until the next AI zombie rises (`HordeFrom`, `HordeAt` on `BP_ZT_GS`), gone when no more will come.
- Status, bottom right: SURVIVOR or ZOMBIE. Bitten players have ZOMBIE on their row, and "n LEFT" counts the living.
- Your own bite is an alert, YOU'RE A ZOMBIE!; other bites are one feed line each. The "WAS INFECTED!" shout is gone.
- **Camera (Richard, 23 December 2026):** the shot is as close as before the frame, and the view is slid instead, into the slack at the bottom of the screen. A ball against the top fence is just clear of the bar, hat included; its name tag may sit behind the bar. Before GO the top 27% stays clear for the title. Ball size at the widest spread, at 1080 high, with 2 and 4 players: 18.5 → 19.8 px at the far fence, 24.6 → 26.9 px at the near one.
- In windows narrower than 16:9 a ball in the bottom right corner would be behind the role pill, so the pill hides while one is there (`FeelCorner`).
- MORE ZOMBIES! replaces the old shout. The round is 120 s and zombies rise every 30 s, so the third is the last: the bar goes after it, and the fourth, due just as time runs out, no longer comes.
- A bite that ends the round shows "X SURVIVES!" and not YOU'RE A ZOMBIE!, which used to hide it from the player bitten last (`FeedBite`).
- **Checked again 24 December 2026** (script only, host and one client, 16:10 client window, no lag) in a showdown and on a Cookie Grab trip: NEXT ZOMBIE, MORE ZOMBIES!, "X SURVIVES!" on both screens, the role pill hiding over a ball, results and the way back. No errors. Not repeated at 150 ms since these changes. Open: at 16:10 a ball in the top left corner has part of its YOU tag behind the players card, with two players listed.
- `BP_ZT_PC` no longer reads the game state every tick to make `WBP_ZT_HUD`, which logged errors when travel was forced away.

### 22 December 2026 · follow camera from the start, smarter horde (tested by script only)

Richard's two-player hand playtest found two problems:

- At the start the camera zoomed in on his ball, then cut to the full-map shot at GO.
- The AI zombies locked onto one survivor and ignored a nearer one.

**Camera.** The intro zoom-in came from the shared framework view: the overhead follow camera (view mode 6) started only at Phase 1.

- `BP_ZT_PC.ChooseView` now uses mode 6 for any phase up to and including 1. That covers the ready check, the briefing and the countdown, as long as the player's ball exists and the finale hasn't started.
- On the first frame in mode 6, the camera is placed directly on its goal (`bFollowSnap`), so it doesn't swoop in.
- Before GO, the shared HUD's left title card covered a ball standing at the end of the west path. During Phase 0, `CardRoom` (eased at `FollowSpeed`) fits the box into 73% of the width instead of 95%, and moves it right of the card. After GO it eases back.

Camera results (2 players, countdown held because HOLD THE START is on):

- Only mode 6 was seen in the lobby, the briefing, the countdown and play.
- The largest camera move per 0.1 s was 78 to 103 cm while the framing settled. There were no cuts.
- Own ball on screen during the countdown: host (0.46, 0.82), client (0.64, 0.19) of the screen. Both are clear of the card.
- Captures: `Saved/Playtest22/zt_lobby_host.png`, `zt_countdown_0/1.png` (before `CardRoom`; the client's ball is under the card), `zt_countdown2_0/1.png` and `zt_play2_0/1.png` (after).

**AI.** The old pick added 600 cm to any survivor another bot was chasing, and it reran every frame. `BP_ZT_Ball.Chase` now calls the new `PickTarget` every `RetargetEvery` (0.25 s) plus up to 0.08 s of random delay, or at once if the target is gone or bitten. A candidate's score is:

- its flat distance;
- plus `SightPenalty` (250) when a gravestone or wall blocks the straight line (there's no nav mesh, so a blocked line stands in for "harder to reach");
- times 1 + `SpreadShare` (0.15) for each other AI zombie already after it, faded in from 250 to 650 cm so a close zombie never turns away from a catch.

The current target is scored 15% (`TargetHysteresis`) and 40 cm nearer. `ChasedBy` is no longer written.

AI results with 2 bots, from `zt_test.py` in the scratch folder:

- The nearest survivor is picked.
- A clearly nearer survivor takes over within 0.05 to 0.25 s.
- Two survivors at equal distance cause 0 switches in 3 s.
- Two zombies between two survivors split 1 and 1.
- When one survivor is much nearer, both bots take it.

No Blueprint runtime errors.

**Not tested:** a real countdown ticking down (the hold was on), lag, 3 or more players, showdowns and the board.

**For Richard:**

- `SpreadShare`, `SightPenalty` and the retarget rate are first guesses.
- The briefing lists a Look control, but this game ignores look input.

### 21 December 2026 · last one standing, the horde, the follow camera (tested by script only)

Richard hand-played a two-player lobby and asked for four changes: end at one survivor, a camera that shows the whole map with controls that follow the screen, both players starting alive against AI, and a horde so the game always ends. After trying the first fixed camera he added: "the camera for the zombie tag is good, but the players look too small, it's kinda hard to see them."

**What changed**

| Change | Where | Old → new |
|---|---|---|
| Round ends when one survivor is left (two or more players at the start), or when nobody is left alive. A solo round still ends only at 0. | `BP_MG_ZombieTag_GM.TagTick`, `StartFinale` | ended at 0 survivors or the timer |
| Finale shout names the last survivor (`TEAL SURVIVES!`) or `NOBODY SURVIVED!`; `LastStanding` holds the ball | `StartFinale` | no shout |
| Horde: every `HordeEvery` (30 s) one more AI zombie rises from a random grave, up to `HordeMax` (4) extra (3 in a 120 s round), with the shout `MORE ZOMBIES!` | new `HordeStep`, `RaiseBot` | fixed 2 or 3 bots |
| AI zombies reach top speed sooner | `BotRampSeconds` | 100 → 90 |
| Briefing line | `DA_MG_ZombieTag.HowToPlay` | "Don't get infected!" → "Last one alive wins!" → since 22 December 2026 "Zombies infect you with a touch." / "Bitten? You're a zombie. Catch the living.", with `WinRule` "Last survivor wins" and only Move in the controls |
| Overhead camera (view mode 6) for every player during play; yaw held at 0 and look input ignored, so up on the stick is always up the screen | `BP_ZT_PC.ChooseView`, `FixLook` | the usual chase camera |
| Follow framing: the camera frames the box round every ball (players and zombies) plus `FollowPad` (250), at least `FollowMinHalf` (450) each way, at most the whole plot (`PlotHalf` + 1 m), eased at `FollowSpeed` (1.2) | `BP_ZT_PC.FitCamera`, `FitBox`, `FitAim` | first version: fixed whole-map shot |
| Split screen: each seat frames its own ball and every ball within `SplitReach` (700) of it | `FitCamera` | — |
| Ground rings: cream under survivors, green under zombies, larger yellow under your own ball (the UI focus colour) | `BP_ZT_Ball.Marker` (`SM_Telegraph_Ring`, its own dynamic `MI_Kit_TelegraphRing`), `MarkerLook` | none |
| Replicated plot size for the camera | new `BP_ZT_GS` (`PlotHalf`); the game mode's game state class | `BP_Minigame_GS` |

The fit (`FitAim`): 60° pitch, look point slightly toward the near side, a ball at the far fence kept about 18% from the top (27% before GO) and one at the near fence about 5% from the bottom, sides inside 95% of the seat's width. The camera keeps its vertical field of view (half-height tangent 0.3571 whatever the window shape), so only the width depends on the seat's aspect. Two-player split screen is top and bottom, so a seat is twice as wide. Nothing new is replicated: every machine works out its own camera from the ball positions it already has.

**Apparent ball size** (ball diameter 50 cm, in pixels for a 1080-high window, measured by projecting each ball on each machine with `Tools/mp_test/zt_round.py`):

| Shot | Before (fixed whole-map) | After |
|---|---|---|
| Balls spread to the four corners, 16:9 window | about 16 to 19 | 20 to 26 (the whole plot is still the widest shot) |
| Same, square PIE host window (925 x 887) | about 16 to 19 | 18 to 23 |
| Everyone within a few metres of the middle, 16:9 | about 16 to 19 | 55 to 64 |
| Same, square host window | about 16 to 19 | 45 to 49 |
| Two-player split screen (seat 540 high), players apart | about 8 to 10 (estimated: same framing, half the height) | 28 to 33 |

The "before" numbers come from the old camera's position (4,260 cm from the middle of the plot at 65°), not a capture at 1080p. The Play In Editor windows are 1280 x 720 and 925 x 887, so the captures are at those sizes. The pixel figures are scaled to a 1080-high window.

Captures in `Saved/MinigamePass/ZombieTag/`: `before_fixed_client.png`, `before_fixed_host.png`, `after_wholeplot_client.png`, `after_wholeplot_host.png`, `after_huddle_client.png`, `after_split_apart.png`, `after_split_huddle.png`, plus the end screens of the `three`, `solo` and `cap` runs.

**Tested by script only** (`Tools/mp_test/zt_round.py`, modes `two`, `three`, `solo`, `cap`, `split`; listen server plus clients, no lag):

- `two`: a bite at 17 s ends it; host 1st "Survived", client 2nd "Infected at 17 s", client callout `TEAL SURVIVES!`. W on the client moved its ball +X only (velocity up to 520, y 0); yaw stayed 0 after mouse input. Every ball stayed on screen on both machines in the spread and huddle holds.
- `three`: the first bite leaves the round going (2 survivors); the second ends it; placements 1 Survived / 2 Infected at 4 s / 3 Infected at 3 s.
- `solo`: ends only at 0 survivors, `NOBODY SURVIVED!`.
- `cap`: one extra zombie rose about 25 s after the start (`THE DEAD MULTIPLY!`, 3 bots on both machines); at the time limit with two survivors both placed 1st, `SURVIVORS WIN!`.
- `split`: a second local player on the host (made before the trip to the game). Both seats view mode 6, seat aspect 2.09, each seat's own ball in view and ringed yellow.
- No Blueprint runtime errors in any run. `three`, `solo` and `cap` were run with the fixed-camera version; the follow camera and the rings were then run in `two` and `split` only.

**Not tested:** lag, the large plot (7+ players), 3- and 4-seat split screen (the seat-aspect rule for three seats is written but not run), board and showdown routes after these changes (the ending and ranking code they use is the same), and anyone looking at it by hand.

### 21 December 2026 · follow-up: screen-size role tags (tested by script only)

Goal: players read bigger at 1080p on one screen without scaling the balls; about 32 px balls when spread out.

**Camera: not changed, the plot is too large.** A model of the current fit (60° pitch, half-height tangent 0.3571, box between 12.5% from the top and 4% from the bottom) reproduces the measured sizes exactly (D = 2.925 × half-plot; corners 19.5 to 26.2 px). With the 2-to-6-player plot (`SmallHalf` 1050, box limit 1150) the shot is limited by depth, not width, so the viewport aspect has nothing left to give. Best cases for the whole plot at 1080p (far corner / middle / near corner, px):

| Change | Far | Middle | Near |
|---|---|---|---|
| Now | 19.5 | 22.4 | 26.2 |
| Box limit Half + 30 (balls can reach about Half + 125, so balls would leave the screen) | 20.6 | 23.8 | 28.2 |
| Top margin 6% instead of 12.5% (top balls and tags under the HUD title) | 22.2 | 26.0 | 31.4 |
| Plus pitch 50° | 23.5 | 29.3 | 39.0 |

No whole-plot shot reaches 32 px for a far ball. Trade-offs if 32 px is required: (a) cap the zoom-out at about a 1,600 cm square (half 800), so balls past it leave the screen and need edge arrows; or (b) a smaller plot for 2 to 6 players (`SmallHalf` about 700 instead of 1050), which makes the chase much tighter. Both change the game, so neither was done.

**Role tags (`WBP_ZT_Tag`, built by `Tools/zt_tag_build.py`).** A new screen-space widget component `RoleTag` on `BP_ZT_Ball` (62 cm over the ball, drawn at its desired size) shows a `WBP_Pill` with white outlined text, about 37 px tall at 1080p at any zoom:

- your own ball: "YOU" on yellow with a yellow rim; once bitten, "YOU" on green with the yellow rim;
- other survivors: their ball name on their ball colour, white rim;
- zombies: green, white rim, with the player's name, or "ZOMBIE" for the AI horde.

`MarkerLook` hides the shared `NameTag` on Zombie Tag balls and calls `WBP_ZT_Tag.Show` only when the text or role changes (`TagKey`). With two or more local players, "YOU" is replaced by the name (split screen was not run). The pill's rims are thinned for the small tag (`RimWidth` 8 → 4, `FocusRimWidth` 11 → 5, `ShadowDrop` 5 → 3, on this instance only).

Measured (`Tools/mp_test/zt_round.py`, now with a 1920 × 1080 client window):

| Hold | Balls (px at 1080p) |
|---|---|
| `two`, spread to the corners, 0 ms | 19.7 to 26.3 (own 26.3), unchanged |
| `two`, huddle | 55.2 to 61.3 |
| `three`, apart (±600 cm, horde in the corners), 150 ms | 22.5 to 29.5 |

`three` at 150 ms: bites at 8.4 s and 12.7 s, the round went on after the first and ended after the second; the bitten player's own tag turned green with the yellow rim and the others saw a green "BLUE" pill. No Blueprint runtime errors in the `two` (0 ms) or `three` (150 ms) runs. Captures in `Saved/Followup/ZombieTag/`: `before_spread_1280.png` (the previous pass), `after_spread_1080.png`, `after_huddle_1080.png`, `after_bitten_own_view_1080.png`, `after_survivor_view_1080.png`.

**Not tested:** split screen (out of scope), 7+ players (large plot), board and showdown routes, and anyone looking at it by hand.

**Learned:** a screen-space `WidgetComponent` keeps its pixel size at any camera distance, so it is the cheap fix when a top-down shot has to show a large arena. Model the camera before tuning it: here the fit was already depth-limited and no margin or pitch change could reach the target.

**Open**

- With balls in opposite corners the camera shows the whole plot and balls are still only 20 to 26 px at 1080p. The graveyard is too big for 32 px balls in a whole-plot shot (see the follow-up above); the screen-size role tags carry it now.
- In a split-screen seat the HUD title overlaps the "YOU ARE" pill (the HUD's layout, not the camera).
- The `NEEDS 3 PLAYERS`-style shouts sit under the briefing until it closes (shared, not Zombie Tag's).

**Learned**

- A square arena on a 16:9 screen is limited by its depth, not its width, so a whole-map overhead shot can't make balls big. The fix is a camera that closes in when the action is together, with the whole map as its widest shot.
- The camera here keeps its vertical field of view, so fit the depth with a fixed tangent and only scale the width by the seat's aspect. `GetViewportSize` returns the whole window, so split-screen seats need the seat count.
- `MoveCamera` turns the camera to look at `CamLook` instantly, so a moving framing must ease the box itself, not rely on `CamSpeed`.
- `IsLocallyControlled` is true for AI pawns on the host; check `bBot` too when marking "your" ball.
