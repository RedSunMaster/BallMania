# Shunt!

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#13-shunt); build with the [playbook](README.md). Build it after [Button It](button-it.md), whose shared puck it reuses on one axis.

## At a glance

| | |
|---|---|
| Pitch | Ram the goods wagon down the track into the other team's buffers; a long run-up sends it further |
| Three words | Ram the wagon |
| Format | Two teams, score on a timer; everyone ranked by personal points plus a win bonus |
| Length | 70 s |
| Players | 2 to 12 (best 6 to 8) |
| Cost | M. First team game: pays for the shared team support. Reuses `BP_Puck` (from Button It) in one-axis mode |
| Modules | Teams (`BP_MGModule_Teams`, new, a child of Score; `Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/Shunt` |
| Theme | A railway goods yard on a bright afternoon: one track in a cutting between grassy banks, sprung buffer stops in team colours at each end, sheds and a water tower behind |

**Changes from the ideas doc**, and why:

- **The run-up counts, not raw speed.** The ideas doc says "how fast you hit it is how far it goes", which breaks the slate's own rule 10: a boost from a standstill beats any run-up. Here the push is scaled by how far the ball travelled in the last second (`RunUpFactor`, 0.35 to 1). A boost at the end of a run-up is best; a boost from beside the wagon is weak.
- **No single hit crashes from the middle.** The wagon's drag is set so the biggest possible push (1000) carries it about 1790, just short of the 1850 needed from the centre. A crash takes two hits from one side, or a hit on a wagon already in the rival half. This is the main guard against one strong player deciding it.
- **Bodies on the line.** A ball in front of a moving wagon is shoved aside and takes 120 off its speed. Defending is possible without the lever.
- **Tiebreak on the ground.** Equal crashes are decided by which half the wagon is in at the horn, so the last seconds still matter.
- **Large lobbies get two tracks** (9 to 12 players), one wagon each.

## Rules

1. **Teams.** Players are split into ORANGE and BLUE as they arrive (shared team support, below). Each ball has a ring in its team's colour and shape on every screen. ORANGE's buffers are at the west end (-X), BLUE's at the east end (+X).
   - ORANGE scores by crashing the wagon into BLUE's buffers; BLUE into ORANGE's.
   - Short sides get an AI filler ball.
2. **The wagon** is a `BP_Puck` in one-axis mode along X, starting still at the centre of the track.
   - It has no collision; contact is by distance on the host.
   - It slows by `WagonDrag` (280 cm/s per second) and stops; it never reflects.
3. **Ramming.** A ball rams the wagon when it touches one end and its speed along the track toward the wagon, read from before contact, is at least `RamMinSpeed` (300). Anything slower is a nudge and does nothing.
   - The push is speed x `RunUpFactor` x `HitTransfer` (0.85), capped at `HitMaxImpulse` (1000). It is added to the wagon's velocity, so a ram against a moving wagon slows or reverses it.
   - `RunUpFactor` = the ball's straight-line distance over the last `RunUpWindow` (1.0 s) / `RunUpFull` (800), clamped between `RunUpMin` (0.35) and 1.
   - The wagon's speed is capped at `MaxSpeed` (1400).
   - The rammer is knocked back (`KickBack` 250 + 0.2 x its speed, `KickLift` 150 up).
4. **What a push is worth** (with drag 280, distance = speed squared / 560):
   - a rolling ram at 700 with a full run-up: push 595, about 630 of travel;
   - a boost at the end of a run-up: push capped at 1000, about 1790;
   - a boost from a standstill 2 m away (factor about 0.4): push about 500, about 450.
5. **Bodies on the line.** A ball touching the wagon's moving front end without ramming is shoved ahead and aside (along the wagon's direction at 0.8 x its speed + 200, sideways 400 away from the track's middle, 250 up), and the wagon loses `BodyBlock` (120) speed.
   - A ball touching its side is pushed out sideways (400, 100 up).
   - All of these go through the shared launch path.
6. **The brake lever** sits on the wagon's roof. A ball whose centre comes down through the lever zone (within `LeverRadius` 110 of the lever across, between 200 and 340 above the floor, moving down) stops the wagon dead.
   - The ball is thrown off the roof sideways (350, 300 up).
   - The lever can't brake again for `LeverCooldown` (1.5 s).
   - A jump from beside the wagon reaches it (apex about 275); so does a jump from a bank top.
7. **A crash:** the wagon reaching either end of its run (centre at 1850 from the middle, its end touching the buffers) at any speed.
   - The attacking team scores 1 crash. Shout "ORANGE CRASH!" or "BLUE CRASH!".
   - The wagon crumples for `CrashPause` (1.0 s) and vanishes.
   - A whistle and a shadow at the centre warn for 1.5 s; a new wagon drops in at the centre, still. Balls under it are pushed out sideways.
   - From crash to new wagon is `ResetSeconds` (2.5).
8. **Personal points** (the Teams module adds them):
   - **Metres:** 1 point per metre the wagon travels toward the rival buffers, credited to the last player of that team whose ram pushed it that way. Paid as each whole metre passes. Travel toward your own buffers earns nothing for anyone on your side.
   - **Crash bonus:** `CrashBonus` (5) to the player credited when it hits the buffers.
   - **Brake bonus:** `BrakeBonus` (3) for braking a wagon heading for your own buffers at 300 or more.
   - Bots earn metres and crashes for their team total but have no placement.
9. **Team result:** most crashes wins. Equal crashes: the team whose rival half the wagon is in at the horn wins (more than 100 from the centre). Otherwise a draw.
10. **Full steam (the last 20 s):** at `FullSteamAt` (50 s) the lever folds away and the drag halves (`LateDragScale` 0.5). Every push travels twice as far, so a single boosted ram from a run-up can crash from the middle.
11. **Nobody falls out.** The yard is walled with invisible Pawn-only walls (800 high); the buffer stops are solid.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep runs along the yard; each player's how-to card names their side and the buffers to hit |
| 0 to 5 s | Both teams pour down the banks; the first rams teach the run-up |
| 5 to 48 s | A crash every 8 to 15 s; brakes from the roof; shoving on the banks |
| 48.5 s | A steam whistle |
| 50 s | Shout "FULL STEAM!"; the lever folds flat; drag halves; the music switches to its intense version |
| 50 to 70 s | Big pushes, fast crashes, everyone defending the track |
| 70 s | Horn. Results: the team title, then everyone ranked by personal points plus the win bonus |

## Tuning

All on `BP_MG_Shunt_GM`, category `Tune` (team settings in category `Teams`), copied onto each `BP_SHU_Wagon` when it is spawned. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `WagonDrag` | 280 | Shorter shunts; more team-work per crash | Longer shunts; quicker crashes |
| `LateDragScale` | 0.5 | Calmer full steam | Wilder full steam |
| `MaxSpeed` | 1400 | | |
| `RamMinSpeed` | 300 | Only real runs count | Nudges count |
| `HitTransfer` | 0.85 | Each ram goes further | Heavier wagon |
| `HitMaxImpulse` | 1000 | Boosts dominate | Rolling rams matter more |
| `RunUpWindow`, `RunUpFull` | 1.0 s, 800 | Demand a longer run | Forgive short runs |
| `RunUpMin` | 0.35 | Standstill boosts are worth more | Standstill boosts are worthless |
| `BodyBlock` | 120 | Defence by bodies stronger | Bodies barely matter |
| `LeverRadius` | 110 | Braking easier (stalemates) | Braking a real skill |
| `LeverCooldown` | 1.5 s | | |
| `CrashBonus`, `BrakeBonus` | 5, 3 | | |
| `ResetSeconds`, `CrashPause` | 2.5, 1.0 s | | |
| `FullSteamAt` | 50 s | | |
| `KickBack`, `KickLift` | 250, 150 | Rammers fly back further | Rammers can follow it |
| `ContactMargin` | 15 | | |
| `TeamRankBonus` (category Teams) | [12, 0] | A good player on the losing side places lower | Team result matters less |
| `BonusMinPersonal` (category Teams) | 3 | Passengers on the winning side drop further | |
| `BotSkill` (category Teams) | 0.6 | Fillers push harder | Fillers weaker |

## Player counts

| Players | Teams | Wagons | Yard | Notes |
|---|---|---|---|---|
| 2 | 1 v 1 | 1 | Small | A duel of run-ups and brakes. No AI |
| 3 | 2 v 1 + bot | 1 | Small | The bot fills the short side; it has no placement |
| 4 | 2 v 2 | 1 | Small | |
| 5, 7 | 3 v 2 + bot, 4 v 3 + bot | 1 | Small | Odd counts always get one bot |
| 6, 8 | 3 v 3, 4 v 4 | 1 | Small | Crowded track: bodies on the line matter |
| 9 to 12 | 5 v 4 + bot to 6 v 6 | 2 | Large (`BP_ArenaExtension`, `MinPlayers` 9) | Two tracks; crashes from either count for the same team total |

- **A player who leaves mid-game:** if their side is now smaller, a bot takes over at the leaver's ball within 1 s. The leaver's metres stay in the team total but they are unranked.
- **A late joiner** takes the place of a bot on the short side if there is one (the bot is removed); otherwise joins the smaller side, and the other side gets a bot if that makes them short.
- **Solo free play:** the player against one bot, so the game can be tried alone.

## Finishing order

From the shared Teams module:

1. **Teams are ranked** by crashes, then by the wagon's half at the horn (with two wagons, the sum of both wagons' signed positions). The title is "ORANGE WIN!", "BLUE WIN!" or "DRAW!" (`WinnerName`). Nobody gets the single winner lift.
2. **Each player's final score** = personal points + their team's rank bonus (`TeamRankBonus`: 12 to the winners, 0 to the losers; a draw gives both 6). A player with fewer than `BonusMinPersonal` (3) personal points gets no bonus: the slate pays for doing, not for being on the right side.
3. **Everyone is placed by final score,** in one list across both teams. Ties share a place. `ResultText` is "`N` points (+12 win)" for winners, "`N` points" for the rest.

Why this is fair to a good player on the losing side: a typical round should pay 20 to 50 personal points (one rolling ram is about 6, a crash hit 5 more). The bonus of 12 is a third of a strong round, so a player who pushes hard for a losing side still places above a winner who did little. Check it in the fun test (the best loser should place in the top half in at least half of rounds), and change `TeamRankBonus`, not the rule.

## Controls

`BP_SHU_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Run-ups take a second or so to build |
| `JumpZ` | 0 (keep 700) | Reaches the lever from beside the wagon (apex about 275) |
| `bCanBoost` | on, "BOOST" | The big ram |
| `BoostPower` | 3.0 | Default (1470); the run-up factor and push cap keep it honest |
| `bSlopeSpeed` | on | Run-ups down the banks carry up to 35% more speed |
| `bCanDraft` | off | |

`BumpScale` on the game mode: 1.0. Knocking a rival off their run-up is half the game.

## Arena

Units are cm, relative to the yard floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the middle of the track at floor height. X runs along the track. `ViewScale` 1.4.

```
             top view, small yard (not to scale)
  wall y +1800 ------------------------------------------------
        north crest walkway (z 270)   blue spawns ->
  y +1500 ......................................................
        north bank, falls 270 over 1000 toward the track
  y +500  ......................................................
  ORANGE |=|========================[WAGON]====================|=| BLUE
 buffers  x -2100     track bed y -250..+250, rails flush     x +2100 buffers
  y -500  ......................................................
        south bank
  y -1500 ......................................................
        south crest walkway   <- orange spawns
  wall y -1800 ------------------------------------------------
```

- **Floor:** flat yard from x -2400 to +2400 and y -1800 to +1800 at the edges of the banks.
- **Track:** along y 0, a ballast bed 500 wide (y -250 to +250) with flat apron to y +/-500. Rails are flush: the bed collides as one flat box at rail height, so balls roll over it without bumps.
- **Buffer stops** at x +/-2100 (their faces), solid, 320 wide and 160 tall. Behind each, flat floor to the end wall at x +/-2400.
- **Wagon:** 500 long, 240 wide, its body from 20 to 220 above the floor. Its centre runs from -1850 to +1850 (`AxisMin`, `AxisMax`).
  - Contact box: half extents (250, 120, 100) + 25 + 15, centred 120 above the floor.
  - Lever on the roof centre, with a 1 m yellow-and-black target disc painted round it.
- **Banks:** north and south, from y +/-500 (toe) up to +/-1500 (crest), rising 270 over 1000 (15 degrees) and running x -2000 to +2000. Their ends slope down at the same 15 degrees. A crest walkway 300 wide runs along the top, with the yard walls behind it at y +/-1800.
- **Run-ups:** down a bank at 30 to 45 degrees to the track gives a fast diagonal (only the part along the track counts). Along the flat bed behind the wagon is straight but slower. Neither is always better; check which players use (fun test).
- **Spawn markers:** 12, `Team` set. ORANGE's six on the west halves of both crests (x -1500, -1100, -700 at y +/-1650); BLUE's mirrored east. 92 above the crest floor (z 362).
- **Large yard** (9 to 12 players, tagged `Extension`; the small track, banks and buffers `NoExtension`):
  - two tracks along y -600 and +600 (beds 500 wide), with a flat walkway between them;
  - banks from y +/-1100 up to +/-2100, crest walkways to the walls at y +/-2400;
  - buffers at x +/-2100 on both tracks, one wagon per track, 12 more spawn markers.
- **Colour language:**
  - yard floor pale sandy gravel (safe);
  - the wagon oxide red with a warm edge (it moves);
  - buffers in team colours with the team shape painted on (the goal);
  - the lever's target disc bright yellow (help).
- **Scenery** past the walls: an engine shed, a water tower, signals, lamp posts, stacked crates and barrels from the dock kit. Keep anything over 6 m tall at least 2500 from the centre so the intro sweep has open sky.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_Shunt_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Teams and Timer) | Tune variables; `bTeams` on, `TeamCount` 2, `BotClass` `BP_SHU_Bot`; `SpawnWagons` (at `StartRound`, one or two from the extension), `OnWagonHit` (credit, fun log), `OnWagonOverrun` (body block, side push), `LeverTick` (host, 0.05 s), `Crash(Wagon, Team)`, `DropWagon`, `MetreTick` (pays whole metres to the credited player), `FullSteam` (50 s), `TeamTiebreak` (the wagon's half), `ResetArena`; game-state class `BP_SHU_GS`, controller `BP_SHU_PC`, pawn `BP_Character` |
| `BP_SHU_GS` | `BP_Minigame_GS` | Replicated: `Crashes` per team (also `TeamScores`), `WagonCredit` (player state per wagon, for the tag), `bFullSteam` |
| `BP_SHU_PC` | `BP_Minigame_PC` | Movement defaults; per-side how-to card; creates `WBP_SHU_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_SHU_Wagon` | `BP_Puck` | One-axis mode along X; `ComputePush` override (run-up factor); `LeverMesh` (folds on brake and at full steam, from replicated `bLeverDown`, `LeverUpAt`); direction chevrons on its sides lit in the colour of the team it is heading to score for; crash crumple on replicated `bCrashed` |
| `BP_SHU_Bot` | `BP_Character` | AI filler with no controller (Run Physics with No Controller). Host only, in `BotTick` (0.1 s): pick its team's attacking end of the nearest wagon; go to a point `RunUpFull` behind it, slightly off the track; roll at the end; boost 300 from contact. If a wagon heads for its own buffers at over 300 and it is within 400, jump for the lever (while it exists). Speed 620 x (0.7 + 0.3 x `BotSkill`); reaction delay 0.4 s / `BotSkill`. Aims where the wagon will be (Pins vs Balls' lesson) |
| `WBP_SHU_HUD` | UserWidget | See UI |
| `DA_MG_Shunt` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12, `TeamSetup` 1 |

The run-up factor needs each ball's position a second ago. The game mode records every ball's position every 0.1 s in a ring of 11 samples (`RunUpTrail`) and `ComputePush` reads the oldest.

**Fun log** events: `score`, `lead` (value = team that took the crash lead), `hit` (a ram; value = push), `runup` (value = factor x 100), `credit` (metres paid when a credit ends), `crash` (value = team), `brake`, `block` (body block), `filler` (a bot spawned or removed).

### Shared: team support

First needed here; Bale Out and Glow Net build on it. Put the split, staging, markers and filler in the shared bases (switched off unless `bTeams`), and the scoring in a module, so games without teams are untouched. Document it in [minigame-framework.md](../minigame-framework.md) and mark it built in the [playbook](README.md#shared-pieces).

**Settings** on `BP_Minigame_GM`, category Teams:

| Variable | Default | Meaning |
|---|---|---|
| `bTeams` | off | Turns everything below on |
| `TeamCount` | 2 | Number of teams (2 to 6) |
| `TeamSize` | 0 | 0 splits evenly into `TeamCount`; 2 makes pairs, with `TeamCount` = ceil(players / 2) (Glow Net) |
| `TeamNames` | ORANGE, BLUE, GREEN, PINK, YELLOW, PURPLE | Shown on the HUD and in the title |
| `TeamColours` | orange (1.0, 0.45, 0.05), blue (0.1, 0.4, 1.0), green (0.2, 0.75, 0.3), pink (1.0, 0.3, 0.7), yellow (1.0, 0.85, 0.1), purple (0.55, 0.3, 0.95) | Orange and blue first: the pair most colour-blind players can tell apart |
| `BotClass` | none | The game's AI filler pawn. None means no fillers |
| `bFillTeams` | on | Fill short sides with bots |
| `BotSkill` | 0.6 | Read by the game's bot |

**1. The split, in `StageBall`.**

- `AssignTeam(PlayerState)` runs before a marker is picked, so the ready check and intro already show each side (Pins vs Balls' lesson).
- On arrival, a player joins the team with the fewest members (players plus bots). Ties go to the team with fewer total `MatchPoints`, then by a random draw seeded per round. Pairs fill one pair at a time.
- When the lobby closes (`StartMatch`, once the count is known), `BalanceTeams` runs:
  - in a showdown or board game (any `MatchPoints` above 0), it redoes the split as a snake draft by `MatchPoints` (1st to A, 2nd and 3rd to B, 4th and 5th to A, and so on), so the leaders aren't stacked on one side;
  - it restages any ball whose team changed, before the intro;
  - then `FillTeams` runs.
- Free play: a fresh random split every round, so players mix.

**2. Team index.**

- `BP_Minigame_PS.TeamIndex` (int, -1 none), replicated with RepNotify. Call `ForceNetUpdate` after setting it.
- Bots have no player state: `BP_Character.BotTeam` (replicated) holds theirs. Anything that asks "which team is this ball" uses `TeamOf(Ball)`, which reads either.
- `BP_Minigame_GS` replicates `bTeamGame`, `TeamNames`, `TeamColours` and `TeamScores` (int array), copied from the game mode at `StartMatch`.

**3. Spawn markers.** `BP_MinigameSpawn.Team` (int, -1 any). `StageBall` uses only markers of the player's team when any exist, with the usual spread rule inside that set.

**4. The ring under each ball.**

- `BP_Character.TeamMarker`: a static mesh component with no collision and no shadow, absolute rotation, at the bottom of the capsule (2 above the floor when grounded).
- Its mesh is `TeamShapes[TeamIndex]`, one shape per team:

  | Team | Mesh | Shape |
  |---|---|---|
  | 0 | `SM_Team_Ring` | Solid ring |
  | 1 | `SM_Team_Spikes` | Ring of six outward triangles |
  | 2 | `SM_Team_Square` | Square frame |
  | 3 | `SM_Team_Dashes` | Ring of eight dashes |
  | 4 | `SM_Team_Diamond` | Diamond frame |
  | 5 | `SM_Team_Double` | Two thin rings |

- Its colour is the team colour, through a dynamic instance of `MI_Kit_TeamMarker`, with a dark ink edge (`MI_Kit_TeamEdge`) so it reads on any floor.
- It is 90 across (the ball is 50), so it shows round the ball. **It never recolours the ball**: customised colours stay, and the ring's shape carries the team for colour-blind players.
- The local player's ring is 15% larger and thicker.
- Set on every machine from `TeamOf(Ball)`, rechecked in the tick until it is known (the player state can arrive after the pawn). Hidden at -1. It scales with the actor (Bale Out's growing carrier).

**5. Two totals on the scoreboard.**

- `WBP_ScoreHUD` gains `TeamBar`, shown when `bTeamGame`.
- Per team, a `WBP_Pill` in the team colour holding:
  - a `WBP_Badge` with the team's glyph (`T_UI_TeamGlyph_0` to `_5`, white glyphs matching the ring shapes, drawn by `Tools/action_icons.py`, on the team colour darkened 30%);
  - the team name and its total in white.
- Two teams: side by side under the clock. The leading pill is 8% larger and pops 6% when the total changes.
- More than two teams (pairs): a column on the right, sorted by total, your own team's pill with the yellow focus rim (`SetFocused`).
- The player list is grouped under each team's badge, with personal points.

**6. Personal points plus a win bonus: `BP_MGModule_Teams`.**

- A child of `BP_MGModule_Score` used in its place. `AddScore(Controller, Amount)` adds personal points as before.
- `AddTeamScore(Team, Amount)` updates `TeamScores` on the game state (bots score through this only).
- `TeamRankBonus` (int array, by team rank: two teams [12, 0]; pairs [8, 5, 3, 2, 1, 0]).
- `ModuleEnded`:
  1. ranks teams by `TeamScores`, breaking ties with the game mode's overridable `TeamTiebreak` (default: none, so a tie stands);
  2. gives each player their team's rank bonus; tied teams share the average of their ranks' bonuses, rounded down. A player with fewer than `BonusMinPersonal` personal points (3 by default) gets none, so a ball that did nothing still finishes last or tied for last;
  3. final = personal + bonus; placements by final across all teams, ties sharing;
  4. `ResultText` "`N` points (+`B` win)" when the bonus is above 0, else "`N` points";
  5. stores the team order on the game state for the title.
- Leavers are unranked; bots get no placement.

**7. AI filler.**

- `FillTeams` spawns `BotClass` for each team below the largest team's head count, at that team's spawn markers.
- A bot is the game's child of `BP_Character` with no controller (Run Physics with No Controller, `bBot`), steered by the game on the host, named "BOT" on its tag.
- `PlayerLeft`: if the leaver's team is now short, a bot spawns at the leaver's ball within 1 s.
- Late joiners replace a bot on the short side, or join the smaller side (filling the other if needed).
- Fun log event `filler`.

**8. Title and winner.**

- After the parent `FinishMinigame`, `WinnerName` is set to "`TEAM` WIN!" or "DRAW!" (pairs: "`NAME` & `NAME` WIN!"), as Zombie Tag does.
- `DeclareWinner` lifts nobody when `bTeams` is on, even if one player is first on points: the title is the team's.

**9. How-to card per side.** The game sets `HowCardTitle` and `HowCardText` on each controller after `AssignTeam`, and `bHowCardShow` for the first 3 s of play.

**10. Playlist rule.**

- `BP_MinigameDefinition.TeamSetup` (reserved until now; check its type and make it an int if it isn't): 0 free-for-all, 1 two teams, 2 pairs, 3 sides (Pins vs Balls, Zombie Tag, Rock Paper Stampede).
- `BP_MatchRules` (the next-game pick, used by showdowns and by `GI.PickFromPlaylist` for the board) never picks a game with `TeamSetup` above 0 straight after another one, unless nothing else is left.
- This is the slate's rule 12. Fall Guys had to block back-to-back team rounds after complaints.

## Networking

- The host decides every ram, push, credit, brake, crash and point. Nothing is judged on a client.
- **The wagon** is never replicated as movement: clients extrapolate `PuckState` along the axis (see Button It's puck). With no rim jitter and no centre pull, the one-axis prediction is exact between rams, so the client should draw the wagon within 30 of the host at the same server time, and within 200 just after a ram, settled in 0.2 s.
- **Rams, body blocks, side pushes and the lever throw** all launch balls through the shared launch path, so `TrustUntil` covers them. Count corrections at 150 ms.
- **The lever** is a height judgement on a client's ball (the slate's rule 9). It uses a generous zone (220 across, 140 tall) rather than the owner-judged pattern. If clients at 150 ms miss brakes they saw land, widen the zone for remote balls by their one-way ping x fall speed, capped at 40.
- **Teams:** `TeamIndex` and `BotTeam` replicate with `ForceNetUpdate`; the ring, HUD and how-to card read them on every machine. `TeamScores` and `WagonCredit` replicate on the game state; call `ForceNetUpdate` at each crash and credit change.
- **Bots** are `BP_Character` with no controller: the host moves them and they replicate like any ball.

## UI

**Definition:**

- `DisplayName` SHUNT!.
- `Tagline` "Ram the wagon".
- `HowToPlay` "Shunt it into their buffers!" (28 characters).
- `ControlHints`: move, jump, boost.
- `AccentColour` signal green (0.2, 0.6, 0.35).
- `Icon`: a wagon between two buffer stops, one orange and one blue.

**How-to card, per side** (shared hook on the controller):

- ORANGE: `HowCardTitle` "ORANGE TEAM"; `HowCardText` "Ram it into BLUE's buffers!" (27).
- BLUE: `HowCardTitle` "BLUE TEAM"; `HowCardText` "Ram it into ORANGE's buffers!" (29).
- Jump and boost rows shown. Shown in the ready check, the intro and the first 3 s of play.

**HUD (`WBP_SHU_HUD`, over the shared HUD and team bar):**

- **Track strip**, top centre under the team totals:
  - a long `WBP_Pill` bar with an orange end on the left and a blue end on the right, each with its team badge, always in that order on every screen;
  - a wagon glyph (`T_UI_WagonGlyph`, drawn by `Tools/action_icons.py`) slides along it from the wagon's position, with a chevron showing which way it is moving;
  - with two wagons, two strips stacked.
  - It answers "which way is it going and how close" for anyone who can't see the wagon.
- **Your metres chip**, beside your score: "+`N` m" ticking up while you hold the credit, on your team colour; pops 6% when a credit starts.
- **Lever chip**, while the lever exists: a small yellow `WBP_Pill` "BRAKE: {jump} ON THE LEVER" (`WBP_PromptLine`), shown only while a wagon heads for your buffers at 300 or more and you are within 800 of it.
- **Scoreboard:** the shared team bar (crashes) and player list (personal points).

**In the world:**

- **Team rings** under every ball (shared team support).
- **Wagon chevrons** on both sides, lit in the colour of the team it is heading to score for; dark when still.
- **Credit tag** over the wagon: the credited player's name on a pill in their team colour.
- **Buffers** painted with their team's colour and glyph, so the goal is readable from the intro.
- **Numbers:** a white "+6 m" rises over a rammer when their credit ends; "+5" for a crash, "+3" for a brake.

**Per-player pops:**

- For the rammer: "+`N` m" when the credit ends; "CRASH! +5" (team colour).
- For a braker: "BRAKE! +3" (yellow).
- For a ball shoved off the track: "BLOCKED IT!" (Slate) when it took speed off a wagon heading for its own buffers.

**Shouts** (global only): "ORANGE CRASH!" / "BLUE CRASH!" at each crash (held 1 s if another shout went out in the last 0.5 s, as in Pins vs Balls' `EndRun`), and "FULL STEAM!" at 50 s.

**Camera:** the default follow camera.

**Results:** the title from `WinnerName`; each row "`N` points (+12 win)" or "`N` points".

## Art

Script `Tools/blender/assets/railyard.py` (`-- railyard`); the team markers in `Tools/blender/assets/team_markers.py` (`-- team_markers`, shared, built at stage 3); import with `Tools/shunt_import.py`; map with `Tools/shunt_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Rail_Ground` | Yard slab 50 x 40 m, 1 m thick, ballast strip 5 m wide along X at y 0. Origin at the centre of the top | `Gravel` (`MI_Kit_RailGravel`), `Ballast` (`MI_Kit_RailBallast`) | One flat box |
| `SM_Rail_GroundLarge` | 50 x 52 m, ballast strips at y +/-6 m | Same | One flat box |
| `SM_Rail_Track` | 4 m of track along X: two rails 1.6 m apart, 0.06 m tall, sleepers every 0.6 m. Origin at the centre, rail tops at 0 | `Steel` (`MI_Kit_Iron`), `Sleeper` (`MI_Kit_DockWoodDark`) | One flat box, top at 0.06 m, 5 m wide |
| `SM_Rail_Bank` | 4 m of embankment along X: rises 2.7 m over 10 m toward +Y (check the FBX Y flip), then 3 m of flat crest; grass slope with a cinder path. Origin at the toe centre | `Grass` (`MI_Kit_RailGrass`), `Gravel` | One wedge hull plus one crest box (`UCX_`) |
| `SM_Rail_BankEnd` | The bank's sloping end, a quarter cone at 15 degrees, 10 m. Origin at the toe corner | Same | Three wedge hulls |
| `SM_Rail_Wagon` | Box van 5 x 2.4 x 2.0 m, body from 0.2 to 2.2 m, flat roof with a walkway, 0.8 m wheels, a sprung buffer on each end, planked sides with a number plate. Origin at rail level, centre | `Body` (`MI_Kit_RailOxide`), `Frame` (`MI_Kit_Iron`), `Plank` (`MI_Kit_DockWood`), `Trim` (`MI_Kit_Cream`), `Chevron` (`MI_Kit_TeamMarker`, dynamic) | None |
| `SM_Rail_Lever` | Brake lever: a 0.6 m post with a 0.35 m red ball handle, on a 1 m disc with yellow and black stripes. Origin at the foot of the post (the pivot) | `Pad` (`MI_Kit_RailTarget`), `Handle` (`MI_Kit_CandyRed`), `Steel` (`MI_Kit_Iron`) | None |
| `SM_Rail_Buffer` | Buffer stop: steel frame, beam 3.2 m wide at 1.0 m, two sprung heads facing +X, 1.6 m tall; team glyph panel on the beam. Origin at the foot centre | `Steel` (`MI_Kit_Iron`), `Beam` (`MI_Kit_TeamMarker`, dynamic), `Head` (`MI_Kit_Silver`) | One box |
| `SM_Rail_Shed` | Brick engine shed front, 20 m wide, 9 m tall, two arched doors. Origin at the foot centre | `Brick` (`MI_Kit_RailBrick`), `Trim` (`MI_Kit_Cream`), `Roof` (`MI_Kit_RailSlate`) | None |
| `SM_Rail_WaterTower` | 10 m tank on legs with a swinging spout. Origin at the foot | `Tank` (`MI_Kit_RailOxide`), `Steel` (`MI_Kit_Iron`) | None |
| `SM_Rail_Signal` | 5 m semaphore post with an arm and lamp. Origin at the foot | `Steel`, `Arm` (`MI_Kit_CandyRed`), `Lamp` (`MI_Kit_Sun`) | None |
| `SM_Rail_Lamp` | 6 m yard lamp post. Origin at the foot | `Steel`, `Lamp` (`MI_Kit_Sun`) | None |
| `SM_Rail_Fence` | 4 m of wooden paling fence along X, 1.2 m tall, for the crest walls. Origin at the foot centre | `MI_Kit_DockWoodLight` | None (invisible walls block) |

Dressing reuses `SM_Dock_Crate` and `SM_Dock_Barrel`.

**Team markers** (shared, `team_markers.py`): `SM_Team_Ring`, `SM_Team_Spikes`, `SM_Team_Square`, `SM_Team_Dashes`, `SM_Team_Diamond`, `SM_Team_Double`.

- Each is a flat shape 0.9 m across and 0.03 m thick, inner opening about 0.66 m, with a 0.03 m ink edge.
- Origin at the centre. Slots `Fill` (`MI_Kit_TeamMarker`), `Edge` (`MI_Kit_TeamEdge`). No collision.
- Check each at 12 balls in a screenshot from the follow camera: the six must be told apart by shape alone in greyscale.

**New materials** (instances of `M_Kit_Master`; check that the names are free):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_RailGravel` | Pale sandy gravel (0.68, 0.62, 0.52) | `Variation` 0.2, `VariationScale` 80. Safe floor |
| `MI_Kit_RailBallast` | Grey stone (0.45, 0.45, 0.48) | `Variation` 0.3, `VariationScale` 40 |
| `MI_Kit_RailGrass` | Bank grass (0.42, 0.62, 0.28) | `Variation` 0.15 |
| `MI_Kit_RailOxide` | Oxide red (0.55, 0.18, 0.1) | The wagon: warm, it moves |
| `MI_Kit_RailTarget` | Hazard yellow (1.0, 0.8, 0.1) | Emissive 0.4: help |
| `MI_Kit_RailBrick` | Brick (0.55, 0.25, 0.18) | `Variation` 0.2, emissive 0.2 = `Color` (backdrop) |
| `MI_Kit_RailSlate` | Slate roof (0.28, 0.3, 0.36) | |
| `MI_Kit_TeamMarker` | White (set per team by a dynamic instance) | Emissive 0.6 = `Color`, so rings read in shade. Shared by every team game |
| `MI_Kit_TeamEdge` | Ink (0.08, 0.05, 0.14) | Shared |

**Map** (`Tools/shunt_build.py`, safe to rerun):

- ground, track pieces, buffers (west tinted orange, east blue, each with its glyph), banks and bank ends, crest fences;
- the large ground, tracks, banks and buffers tagged `Extension`, the small ones `NoExtension`, a `BP_ArenaExtension` with `MinPlayers` 9;
- invisible walls (Pawn only, 800 high; `ExtensionWall` / `NoExtensionWall` where they differ), 24 spawn markers with `Team` set;
- shed, water tower, signals, lamps, crates and barrels past the walls;
- a bright afternoon sun from the south-west, so both banks are lit.

Add a `Gallery/Railyard` group and a `Gallery/TeamMarkers` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Rail_Roll` | New, about 2 s, loopable | On each wagon, 3D: wheel clatter over rail joints, rate and volume from its speed. The warning it is coming at you; it must be heard |
| `S_Rail_Clunk` | New | A ram: a heavy coupling clunk, louder with the push |
| `S_Rail_Brake` | New | A brake: lever clack and a short wheel screech |
| `S_Rail_Crash` | New | A crash: crunch, buffer spring and a scatter of debris |
| `S_Rail_Whistle` | New | A steam whistle 1.5 s before each new wagon drops, and at 48.5 s before full steam. It must be heard |
| `S_Rail_Yard` | New, 20 s loop | Ambient: distant shunting, birds |
| `S_Music_Rail`, `S_Music_RailIntense` | New, 38 s loops | Music; intense from 50 s |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_rail_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Run-ups matter: players back off to build speed rather than boosting from beside the wagon.
2. Defence is possible (brakes, bodies, counter-rams) but doesn't stall the game.
3. Both teams' players feel they contributed, and one strong player doesn't decide it.
4. A good player on the losing side still places well.

**What to measure** (fun log over five rounds with 3 to 4 windows and test players, the host playing by hand on each side in turn):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Crashes per round | 4 to 10 | Under 3: drag too high or defence too strong. Over 14: too easy |
| Share of rams with `RunUpFactor` over 0.8 | Over 50% | Under 25%: the run-up isn't worth it, lower `RunUpMin` |
| Brakes per round | 2 to 6 | 0: the lever is too hard. Over 10: it stalls the game, shrink `LeverRadius` |
| One player's share of their team's metres (3 v 3 or more) | Under 50% | Over 60% in most rounds: one strong player decides it |
| Best player on the losing side places in the top half | 50% of rounds or more | Under 30%: raise personal pay or lower `TeamRankBonus` |
| Team leading at 75% of the clock wins | Under 70% | Over 85%: full steam isn't swinging it |
| Longest time a ball waits with no wagon (resets) | Under 3 s | Over 3 s |

**Lazy tests:**

- STAND STILL: last, or tied for last, on 0: under `BonusMinPersonal` it gets no win bonus even on the winning side.
- WANDER: below anyone trying.
- Holding boost (boosting every cooldown) mustn't win: with no run-up each boost is worth about 450 of travel and often the wrong way.
- Parking on the track as a body block mustn't be the best play: a parked ball scores nothing personally and is shoved aside.
- Camping by your own buffers to brake: check it can't hold off a whole team; full steam removes the lever anyway.

**Kill criteria:** after two rounds of tuning (`WagonDrag` 200 to 400, `TeamRankBonus` 8 to 16, `LeverRadius` 80 to 140), either one player takes over 60% of their team's metres and their team wins over 80% of the rounds they play, or the best player on the losing side places in the bottom half in most rounds, or rounds stall at 0 or 1 crashes. Then rework (shorter track, a wagon per three players, the lever only for the defending team) or drop the game.

**Script scenario:** `Tools/mp_test/shunt_round.py`, with 3 windows (2 v 1 plus a bot, so the filler is covered).

1. In the ready check, read every ball's team, ring mesh and ring colour on all three machines; they must match, with a bot on the short side.
2. Steer a client 900 back along the track, roll and boost into the wagon. Check:
   - the wagon moves the same way on every machine, within 30 at the same server time;
   - the client holds the credit and earns metres on every machine.
3. Push the wagon to a crash. Check the crash, the team total, the crash bonus and the new wagon on every machine.
4. Jump a client onto the lever of a moving wagon. Check the brake on every machine.
5. Disconnect a client (`disconnect`, as in `board_leave.py`). Check a bot takes its place within 1 s.
6. End the round. Check `WinnerName`, the placements (personal plus bonus) and nobody lifted, on every machine.
7. Repeat 2 and 4 at 150 ms of lag and count `Server: Error for` lines during rams, body blocks and the lever throw (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Shunt! to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Ram the wagon"). In its body link docs/minigames/shunt.md, and say it needs Button It's BP_Puck first
and that it builds the shared team support Bale Out and Glow Net need. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Shunt! grey-box from docs/minigames/shunt.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. BP_Puck must already exist (Button It); if it doesn't, stop and tell me.
- Build the shared team support exactly as the spec's "Shared: team support" section describes: the split in
  StageBall with BalanceTeams at StartMatch, TeamIndex on BP_Minigame_PS and BotTeam on BP_Character,
  BP_MinigameSpawn.Team, the TeamMarker ring (engine cylinder and cone placeholders, one shape per team for
  now), TeamBar in WBP_ScoreHUD built from WBP_Pill and WBP_Badge, BP_MGModule_Teams (child of Score:
  personal points, AddTeamScore, TeamRankBonus, placements), FillTeams and bot replacement on leave and join,
  WinnerName with no lift, and the TeamSetup playlist rule in BP_MatchRules.
- Create the game with Tools/new_minigame.py ("Shunt", "SHUNT!", modules ["Score", "Timer"]), then swap
  Score for BP_MGModule_Teams.
- Build the yard from engine cubes and existing kit pieces (SM_Track_Ramp pieces scaled for the banks) at
  the sizes in the Arena section, small and large behind BP_ArenaExtension, with invisible walls and 24
  team spawn markers, from a rerunnable Tools/shunt_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_SHU_GS,
  BP_SHU_PC (per-side how-to card), BP_SHU_Wagon (child of BP_Puck in one-axis mode, ComputePush with the
  run-up factor, a cube wagon and a cylinder lever) and BP_SHU_Bot.
- Use the shared fun log and per-player pop if they exist; if not, build them as the playbook describes.
- Use only the shared HUD and team bar for now.
- Fill DA_MG_Shunt (TeamSetup 1) and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows (the host
on each side in turn), and report the fun_report numbers against the spec's Fun test table, including the
best loser's place. Save as you go. Restart the editor before trusting a play test after editing graphs by
script. Don't start art or custom UI. Document the team support in docs/minigame-framework.md and mark it
built in the playbook's shared pieces table.
```

**Stage 2: network**

```
Network-test Shunt! (docs/minigames/shunt.md, Networking and Fun test sections). Write
Tools/mp_test/shunt_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
the team split, rings, every ram, credit, brake, crash and score from the client side as well as the host,
the bot replacing a leaver, and the final placements. Count movement corrections during rams, body blocks
and the lever throw. Fix what fails, then record results and lessons in the spec, in the team support notes
in docs/minigame-framework.md, and in docs/unreal/networking.md if anything general was learned.
```

**Stage 3: UI**

```
Design the Shunt! HUD from the UI section of docs/minigames/shunt.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the shared team
bar, the track strip and the lever chip, and the six team ring shapes, shown over a screenshot of the
grey-box at 8 balls, and stop for me to pick. After I pick: build WBP_SHU_HUD and finish the shared TeamBar
from WBP_Pill, WBP_Badge and WBP_PromptLine (no new texture per colour), draw T_UI_TeamGlyph_0 to _5 and
T_UI_WagonGlyph with Tools/action_icons.py, make the six team marker meshes with a new
Tools/blender/assets/team_markers.py (import them and MI_Kit_TeamMarker / MI_Kit_TeamEdge after checking
the names are free), and add the credit tag, pops and numbers. Check it by screenshot on host and client,
on each team, and in greyscale for the ring shapes.
```

**Stage 4: art**

```
Make the Shunt! art from the Art section of docs/minigames/shunt.md, following docs/art-kit.md. Write
Tools/blender/assets/railyard.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX
collision as listed), build it with build_kit.py, import with a new Tools/shunt_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
Gallery/Railyard and Gallery/TeamMarkers groups to KitGallery. Show me captures of each piece in the lit
gallery, with the buffers and wagon chevrons in both team colours, before placing them. After I approve,
switch Tools/shunt_build.py from grey-box to the real pieces, set the sun and sky, and check the intro sweep
has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Shunt! sounds from the Sound section of docs/minigames/shunt.md with a new
Tools/audio/make_rail_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the wagon's rolling clatter in 3D from its speed, the clunk on each ram, brake, crash, the whistle
before each new wagon and at 48.5 s, the yard ambience and the intense music from 50 s. Tell me which ones I
need to listen to.
```

**Stage 6: playtest and docs**

```
Shunt! has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md (especially about team support, bots and team placements). Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; Teams module in place of Score; definition registered and enabled
- [ ] Shared team support built and documented in the framework
- [ ] Grey-box playable
- [ ] Fun gate passed (numbers recorded below, including the best loser's place)
- [ ] Returns a full finishing order; works in free play, showdown and board game
- [ ] Playlist never puts two team games next to each other
- [ ] Network test with clients at 150 ms, no corrections from rams, blocks or the lever; bot replaces a leaver
- [ ] HUD mock-up picked; HUD, team bar, track strip, team markers and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should Pins vs Balls and Zombie Tag get `TeamSetup` 3, so the playlist rule keeps them away from team games? The slate's rule 12 suggests yes; it changes built games, so ask Richard.
- Do the banks get used, or does everyone run along the flat bed? If one route always wins, change the bank angle or the bed's length behind the wagon.
- Is the lever a skill or a stall? Watch for players parking on the roof line.
- With two wagons at 9 to 12, does each team split itself, or does everyone crowd one track?
- Should teams in a showdown be kept the same across team games, or redrawn each time (the spec redraws)?

## Playtest notes

None yet.
