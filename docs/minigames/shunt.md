# Shunt!

**Status:** built 25 December 2026, tested by script only (host and one client, 0 and 150 ms), enabled (Richard, 25 December 2026), not hand-played yet ([playtest notes](#playtest-notes)). Every number is a starting point for Richard's playtest. From [minigame-ideas.md](../minigame-ideas.md#13-shunt).

The scoring changed on 25 December 2026: see [Scoring](#scoring-25-december-2026).

## At a glance

| | |
|---|---|
| Pitch | Ram the goods wagon down the track into the other team's buffers; a long run-up sends it further |
| Three words | Ram the wagon |
| Format | Two teams on a timer. Most crashes wins, and every winner places above every loser; metres decide the order inside a team |
| Length | 70 s |
| Players | 2 to 12 (best 6 to 8) |
| Cost | M. First team game: pays for the shared team support. Reuses `BP_Puck` (from Button It) in one-axis mode |
| Modules | Teams (`BP_MGModule_Teams`, new, a child of Score; `Unit` "m"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/Shunt` |
| Theme | A railway goods yard on a bright afternoon: one track in a cutting between grassy banks, sprung buffer stops in team colours at each end, sheds and a water tower behind |

**Changes from the ideas doc**, and why:

- **The run-up counts, not raw speed.** The ideas doc says "how fast you hit it is how far it goes", which breaks the slate's own rule 10: a boost from a standstill beats any run-up. Here the push is scaled by how far the ball travelled in the last second (`RunUpFactor`, 0.35 to 1). A boost at the end of a run-up is best; a boost from beside the wagon is weak.
- **No single hit crashes from the middle.** The wagon's drag is set so the biggest possible push (1000) carries it about 1790, just short of the 1850 needed from the centre. A crash takes two hits from one side, or a hit on a wagon already in the rival half. This is the main guard against one strong player deciding it.
- **Bodies on the line.** A ball in front of a moving wagon is shoved aside and takes 120 off its speed. Defending is possible without the lever.
- **Tiebreak on the ground.** Equal crashes are decided by which half the wagon is in at the horn, so the last seconds still matter.
- **Large lobbies get two tracks** (7 to 12 players), one wagon each.

## Rules

1. **Teams.** Players are split into ORANGE and BLUE as they arrive ([team support](#shared-team-support)). Each ball has a ring in its team's colour and shape on every screen. ORANGE's buffers are at the west end (-X), BLUE's at the east end (+X).
   - ORANGE scores by crashing the wagon into BLUE's buffers; BLUE into ORANGE's.
   - Short sides get an AI filler ball.
2. **The wagon** is a `BP_Puck` in one-axis mode along X, starting still at the centre of the track.
   - It has no collision. A touch is found by distance on the machine that rolls the ball, against the wagon that screen shows, and the host checks it ([Networking](#networking)).
   - It slows by `WagonDrag` (280 cm/s per second) and stops; it never bounces back.
3. **Ramming.** A ball rams the wagon when it touches one end and its speed along the track toward the wagon, from just before the touch, is at least `RamMinSpeed` (300).
   - The push is speed x run-up x `HitTransfer` (0.85), capped at `HitMaxImpulse` (1000). It is added to the wagon's velocity, so a ram against a moving wagon slows or reverses it.
   - The run-up is the ball's straight-line distance over the last second divided by `RunUpFull` (800), between `RunUpMin` (0.35) and 1. The host measures it.
   - The wagon's speed is capped at `MaxSpeed` (1400).
   - The rammer is knocked back (`KickBack` 250 + 0.2 x its speed, `KickLift` 150 up).
   - **A slower touch** bounces the ball back a little and doesn't move the wagon. (The first spec let a slow ball roll into the van and vanish.)
4. **What a push is worth** (with drag 280, distance = speed squared / 560):
   - a rolling ram at 700 with a full run-up: push 595, about 630 of travel;
   - a boost at the end of a run-up: push capped at 1000, about 1790;
   - a boost from a standstill 2 m away (run-up about 0.4): push about 500, about 450.
5. **Bodies on the line.** A ball touching the wagon's moving front end without ramming is shoved ahead and aside (along the wagon's direction at 0.8 x its speed + 200, sideways 400 away from the track's middle, 250 up), and the wagon loses `BodyBlock` (120) speed.
   - A ball touching its side is pushed out sideways (400, 100 up).
6. **The brake lever** sits on the wagon's roof. A ball coming down through the lever zone (within `LeverRadius` 110 of the lever across, between 200 and 340 above the floor) stops the wagon dead.
   - The ball is thrown off the roof sideways (350, 300 up).
   - The lever can't brake again for `LeverCooldown` (1.5 s).
   - A jump from beside the wagon reaches it (apex about 275); so does a jump from a bank top.
7. **A crash:** the wagon reaching either end of its run (centre at 1850 from the middle, its end touching the buffers) at any speed.
   - The attacking team scores 1 crash. Shout "TEAM ORANGE CRASH!" or "TEAM BLUE CRASH!".
   - The wagon crumples for `CrashPause` (1.0 s) and vanishes.
   - A whistle and a striped mark at the centre warn for 1.5 s. A new wagon drops in **at the centre, still**, `ResetSeconds` (2.5) after the crash. Balls under it are pushed out sideways.
8. **Full steam, a clock for each wagon.** `SteamAge` (12 s) after it lands, a wagon goes FULL STEAM: a whistle 1.5 s before, then the lever folds flat and dark and the drag halves (`LateDragScale` 0.5). One good ram from the middle then crashes it. A new wagon starts normal again. For a wagon landing in the last 20 s the age is `LateSteamAge` (5 s).
9. **Scoring:** see [Scoring](#scoring-25-december-2026).
10. **Nobody falls out.** The yard is walled with invisible Pawn-only walls; the buffer stops are solid.

## Scoring (25 December 2026)

Decided for Richard by the coordinator on 25 December 2026 (`Saved/new_games/2026-12-25/rules/shunt-decision.md`). It replaces the first spec's scoring.

**As it is now**

1. **Most crashes wins.** Every player on the winning team places above every player on the losing team.
2. **Inside a team, metres decide the order.** One number:
   - **1 metre** for each whole metre the wagon travels toward the rival buffers while you hold the credit.
   - **Who holds it:** the last player whose ram sent it that way. A team-mate takes it only with a push bigger than the wagon's speed that way at that moment. Otherwise their push still adds speed and you keep the credit. It ends when the wagon stops going that way.
   - **A save is +5 m** (`SaveMetres`): the lever, or a ram that takes 300 or more off the wagon, when it was heading for your own buffers at 300 or more (`SaveMinSpeed`). Once per player every 1.5 s at most (`SaveGap`).
   - No bonus for a crash or for any other use of the lever.
3. **Equal metres share a place**, then the shared dice.
4. **A player who never touched the wagon all round** (no ram, lever or block) places last of all, whichever team they are on. Anybody else on 0 is last inside their own team.
5. **Level on crashes at the horn:** the team whose rival half the wagon is in (more than `DrawHalf` 100 from the centre; two wagons: the sum), then the team with more metres in total, bots included, then the team with the best single player, then the best players' dice. There is no draw (26 December 2026). A crashed or not yet landed wagon counts as centred.
6. **Bots** push and crash for their team but have no place.

**What changed, and why**

| Before | Now | Why |
|---|---|---|
| One list by personal points, +12 for the winning team | Winners above losers, metres inside the team | In 1 v 1 you could win on crashes and still come second |
| +5 for a crash, +3 for a brake, +12 for a win | Metres only, +5 m for a real save | One number everybody can follow, and defending still pays |
| The last rammer always took the credit | A team-mate has to hit harder than the wagon already rolls | A tap no longer steals a long push |
| Full steam for everybody at 50 s | Each wagon 12 s after it lands | No wagon can stall for a whole round, and every wagon builds up |
| Two wagons and the large yard from 9 | From 7 | 4 v 4 on one track is a crowd |

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep runs along the yard; each player's how-to card names their side and the buffers to hit |
| 0 to 5 s | Both teams pour down the banks; the first rams teach the run-up |
| 10.5 s into each wagon | A steam whistle |
| 12 s into each wagon | "FULL STEAM!"; the lever folds flat; drag halves; one good ram crashes it |
| After each crash | 2.5 s later a new wagon drops in at the centre, with a whistle and a striped mark first |
| Last 20 s | Fast music; a wagon that lands now goes full steam after 5 s |
| 70 s | Horn. Results: the winning team's title, winners first, metres on every row |

## Tuning

All on `BP_MG_Shunt_GM`, category `Tune` (`BotSkill` and `bFillTeams` on its `Teams` module), copied onto each `BP_SHU_Wagon` when it is spawned. Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `WagonDrag` | 280 | Shorter shunts; more team-work per crash | Longer shunts; quicker crashes |
| `LateDragScale` | 0.5 | Calmer full steam | Wilder full steam |
| `MaxSpeed` | 1400 | | |
| `RamMinSpeed` | 300 | Only real runs count | Nudges count |
| `HitTransfer` | 0.85 | Each ram goes further | Heavier wagon |
| `HitMaxImpulse` | 1000 | Boosts dominate | Rolling rams matter more |
| `RunUpFull` | 800 | Demand a longer run | Forgive short runs |
| `RunUpMin` | 0.35 | Standstill boosts are worth more | Standstill boosts are worthless |
| `BodyBlock` | 120 | Defence by bodies stronger | Bodies barely matter |
| `LeverRadius` | 110 | Braking easier (stalemates) | Braking a real skill |
| `LeverCooldown` | 1.5 s | | |
| `SaveMetres` | 5 | Defenders place higher in their team | Attackers do |
| `SaveMinSpeed`, `SaveGap` | 300, 1.5 s | Only big stops are saves | Small stops pay too |
| `ResetSeconds`, `CrashPause` | 2.5, 1.0 s | | |
| `SteamAge` | 12 s | Longer duels round the lever | Quicker crashes |
| `LateSteamAge`, `LateFrom` | 5 s, last 20 s | Calmer finish | Wilder finish |
| `DrawHalf` | 100 | More rounds end level | The wagon's half decides more |
| `TwoFrom` | 7 | One crowded track for longer | Must match `MinPlayers` on the map's `YardSize` |
| `KickBack`, `KickLift` | 250, 150 | Rammers fly back further | Rammers can follow it |
| `ContactMargin` | 15 | | |
| `BotSkill` (Teams module) | 0.6 | Fillers push harder | Fillers weaker |

## Player counts

| Players | Teams | Wagons | Yard | Notes |
|---|---|---|---|---|
| 2 | 1 v 1 | 1 | Small | A duel of run-ups and brakes. No AI |
| 3 | 2 v 1 + bot | 1 | Small | The bot fills the short side; it has no placement |
| 4 | 2 v 2 | 1 | Small | |
| 5 | 3 v 2 + bot | 1 | Small | Odd counts always get one bot |
| 6 | 3 v 3 | 1 | Small | |
| 7 to 12 | 4 v 3 + bot to 6 v 6 | 2 | Large (`BP_ArenaExtension`, `MinPlayers` 7, and `TwoFrom` 7) | Two tracks; crashes from either count for the same team total. Was 9 until 25 December 2026 |

- **A player who leaves mid-game:** if their side is now smaller, a bot takes over at the leaver's ball within 1 s. The leaver's metres stay in the team total but they are unranked.
- **A late joiner** takes the place of a bot on the short side if there is one (the bot is removed); otherwise joins the smaller side, and the other side gets a bot if that makes them short.
- **Solo free play:** the player against one bot, so the game can be tried alone.

## Finishing order

From the shared Teams module, by the rules in [Scoring](#scoring-25-december-2026):

1. **The teams:** crashes, then the wagon's half, then total metres, then the team with the best single player (most own metres; bots don't count), then dice: the best players of both teams roll and the highest die wins it for the team (26 December 2026, tested by script only). The title is "TEAM ORANGE WINS!" or "TEAM BLUE WINS!" (`WinnerName`). When crashes are level a second line says what decided it: "2-2, ON THE WAGON", "ON METRES", "BY THE TOP PLAYER" or "ON THE DICE". The results card turns that into its headline: "WON ON THE DICE!". "DRAW!" is left only for a round without a ranked player on a team. Nobody gets the single winner lift: the title is the team's.
2. **The players:** the winning team by metres, then the losing team by metres, then anybody who never touched the wagon. That holds after dice too. Equal metres inside a team share a place and the shared dice settle it. Rivals roll against each other only for the win, or for last place when both never touched the wagon. If nobody touched it, everybody rolls.
3. **Result rows:** "Team Orange won 4-2, 34 m" and "Team Blue lost 2-4, 45 m". Not "pushed", because saves are in the number.

During the round the board stands in the same order, twice a second, from crashes and metres. The wagon's half and the team totals wait for the horn.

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
- **Track:** along y 0, a ballast bed 500 wide (y -250 to +250) with flat apron to y +/-500. The rails have no collision: the whole yard floor is one flat box, so there is no lip beside the wagon to trip a run-up.
- **Buffer stops** at x +/-2100 (their faces), solid, 320 wide and 160 tall. Behind each, flat floor to the end wall at x +/-2400.
- **Wagon:** 500 long, 240 wide, its body from 20 to 220 above the floor. Its centre runs from -1850 to +1850 (`AxisMin`, `AxisMax`).
  - Contact box: half extents (250, 120, 100) + 25 + 15, centred 120 above the floor.
  - Lever on the roof centre, with a 1 m yellow-and-black target disc painted round it.
- **Banks:** north and south, from y +/-500 (toe) up to +/-1500 (crest), rising 270 over 1000 (15 degrees). They run the full length to the end walls (the first spec's sloping ends would have gone through them); the ends stand outside. Each bank is one smooth hull. A crest walkway 300 wide runs along the top, with the yard walls behind it at y +/-1800.
- **Run-ups:** down a bank at 30 to 45 degrees to the track gives a fast diagonal (only the part along the track counts). Along the flat bed behind the wagon is straight but slower. Neither is always better; check which players use (fun test).
- **Spawn markers:** 12, with the actor tag `Team0` or `Team1`. ORANGE's six on the west halves of both crests (x -1500, -1100, -700 at y +/-1650); BLUE's mirrored east. 92 above the crest floor (z 362).
- **Large yard** (7 to 12 players, tagged `Extension`; the small track, banks and buffers `NoExtension`):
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

**No shared Blueprint that exists today is changed.** Sources are in `Saved/new_games/2026-12-25/shunt/game/` (`schema.py` lists every variable, `src/` the graphs, `plan.md` the steps). `python install.py check` there says what differs; it and `Tools/shunt_build.py` (the map) list anything changed by hand and stop, unless given `--overwrite` or `overwrite=True`.

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_Shunt_GM` | `BP_Minigame_GM` (modules Teams and Timer) | The Tune variables; staging by side, wagons, fillers, crashes, saves, the wagon clocks, new rounds |
| `BP_SHU_Wagon` | `BP_Puck` | One-axis mode, used as it is. Its own touches, credit and metres; the lever, heading arrows, name tag, crumple, drop and sounds |
| `BP_SHU_Ball` | `BP_Character` | The team ring. Finds this ball's touches on the machine that rolls it, and the host's checks. The host's record of the last second, for the run-up |
| `BP_SHU_Bot` | `BP_SHU_Ball` | The filler. Goes round behind the wagon, rolls at its end, boosts near it, and jumps for the lever when the wagon heads for home. Slower than a player |
| `BP_SHU_PC` | `BP_Minigame_PC` | Movement, the shared HUD frame's numbers, the side's how-to card, music |
| `BP_MGModule_Teams`, `BP_Team_GS`, `BP_TeamRing` | Score module, `BP_Minigame_GS`, Static Mesh Component | Shared team support, below |
| `DA_MG_Shunt` | `BP_MinigameDefinition` | `MinPlayers` 2, `MaxPlayers` 12, `TeamSetup` 1, enabled (Richard, 25 December 2026) |

**Fun log** events: `hit` (value = push), `credit` (metres when a credit ends), `save`, `brake`, `block`, `crash` (value = team), `steam`, `filler`.

### Shared: team support

First needed here; Bale Out and Glow Net can use it. The first spec put it in the shared bases behind a `bTeams` switch. It is now three new pieces in `Minigames/Core` that a game takes on by choosing them, so games without teams are untouched.

| Piece | Does |
|---|---|
| `BP_MGModule_Teams` | Use it in place of Score. Splits the players, deals new sides each round, weighs up fillers, keeps team scores and personal points, ranks everybody |
| `BP_Team_GS` | The game-state class. `TeamNames`, `TeamColours`, and `TeamScores` and `TeamWinner`, which replicate. `TeamOf(Ball)` answers for players and bots, on every machine |
| `BP_TeamRing` | A component on the game's ball. `Team` replicates; it draws the ring |

- **The split.** `AssignTeam(PlayerState)` before the ball is staged, so the ready check already shows the sides: the side with fewer people, level by lot. When the players are known, a showdown or board game deals the leaders out like a snake (1st, then 2nd and 3rd, then 4th and 5th), with level players by lot. On the board, "leaders" means crumbs in hand, so somebody who has just bought a cookie is dealt as if they were behind. Every new round deals again.
- **Start markers** carry the actor tags `Team0` and `Team1`.
- **The ring.** One flat shape for each team, so nobody needs the colour: ring, six points, square, dashes, four-point star, double ring. It lies on the slope of the ground under the ball, or one side would sink into a bank. It never turns with the ball and never recolours it. Your own is 15% larger.
- **Fillers.** `WeighTeams` says which bot is spare and which side is short; the game spawns its own bot. A leaver's side gets one within about half a second, where the leaver was. A late joiner takes a bot's place.
- **Ranking.** `AddTeamScore` and `AddPoints(PlayerState or none, Team, Amount)`, `MarkActive` for anybody who has taken part. `Lean` is the game's own tiebreak.
- **Two teams only for now.** Names, colours and shapes are ready for six; the split and the ranking are for two. Pairs (Glow Net) still need work.
- **Left out: the playlist rule** (never two team games in a row). It changes `BP_MatchRules`, which every showdown and board game uses, and with one team game it can never matter. `TeamSetup` is set, ready for it.

## Networking

- **A touch counts on the machine that rolls the ball,** against the wagon that screen shows. The ball is thrown back there at once and the host is told (`Server_Touch`, reliable). Rodeo and Hey Presto taught this: judged by the host alone at 150 ms, the kick would come a round trip late with the ball deep inside the wagon.
- **The host checks every report** before it counts: the round is on, the wagon is live and was there within the last moments, the ball is where the host can believe, and it isn't too soon after the last touch. It cuts a client's claimed speed to what it has seen that ball do, plus 200 (the host's own ball is taken at its own speed), and it measures the run-up itself. A refused report moves nothing.
   - The ball may be up to 600 from the host's copy, not the shared 400: at 150 ms an honest boosted ram was 412 away.
   - A wagon that was stopped or turned is also believed where the client still drew it, for one trip.
   - A touch that arrives just after a crash is taken: the ball bounces and has taken part, but no wagon moves and nobody is paid.
- **Two rams at once add up,** so the order never changes how the wagon rolls. One case is left for the credit: if two team-mates both push at the 1000 cap in the same host frame, the one handled first keeps it.
- **Credit, metres, saves, crashes and the lever** are the host's. The lever's zone is 220 across and 140 tall.
- **The wagon** is the shared puck: its position and speed replicate and each machine draws it between. Its steam and drop times are server clock times, so every machine folds the lever and drops the new wagon at the same moment.
- **Teams:** the ring's `Team`, `TeamIndex` and the team scores replicate, with `ForceNetUpdate` at each change.
- **Bots** have no controller: the host moves them and they replicate like any ball.

## UI

**Definition:**

- `DisplayName` SHUNT!, `Tagline` "Ram the wagon", `WinRule` "Most crashes wins".
- `HowToPlay`: "Ram the wagon into the other team's buffers." / "A long run-up hits harder." / "Jump on its lever to stop it."
- `AccentColour` signal green (0.2, 0.6, 0.35). `Icon` `T_Icon_Shunt`.

**How-to card, per side** (in the countdown and the first 3 s of play):

- ORANGE: "ORANGE TEAM", "Ram it into BLUE's buffers!".
- BLUE: "BLUE TEAM", "Ram it into ORANGE's buffers!".

**HUD:** the shared HUD frame. The first spec's own widget, team bar and track strip are not made.

- **Status pill:** both teams' crashes, your side first, in your colour ("ORANGE 3   BLUE 2").
- **Meter under the clock,** with the rival team's name at its full end: how near the nearest wagon is to the buffers you attack. Half full is the middle. It takes the colour of the team whose attack it is.
- **Board:** live places, with each player's metres in their team's colour.
- **Alert:** "HIT THE LEVER!" while a wagon heads for your buffers at 300 or more, you are within 800 and the lever is up.

**In the world:**

- **Team rings** under every ball.
- **Heading arrows** on the wagon's sides and roof, in the colour of the team it rolls for; hidden when it stands still.
- **Name tag** over the wagon: whoever is earning the metres now.
- **Buffers, floor arrows and a big board** at each end in the team's colour and shape.
- **See-through window** (shared) when the wagon is between the camera and your ball.

**Pops for one player:** "+`N` m" when a credit ends, "CRASH!  +`N` m" for the player who held it at the buffers, "SAVE!  +5 m", and "BLOCKED IT!" for taking speed off a wagon heading for your own buffers.

**Shouts** (for everybody): "TEAM ORANGE CRASH!" / "TEAM BLUE CRASH!" and "FULL STEAM!".

**Camera:** the default follow camera.

**Results:** the title from `WinnerName`; each row "Team Orange won 4-2, 34 m" or "Team Blue lost 2-4, 45 m".

## Art

**Made in Blender on 25 December 2026, not imported yet.** What was built, with sizes, slots, collision, lights and layout, is in `Saved/new_games/2026-12-25/shunt/art/handover.md`, which wins over the tables below. The main differences: each bank is one 48 m hull, the track has no collision, the heading arrows and the lever disc are meshes of their own, ironwork is near-black (`MI_Kit_Iron` looked blue, a team's colour), and the ORANGE used everywhere is (1.0, 0.25, 0.02), because the first one read as the lever's yellow. Lights and scenery positions are in `Tools/shunt_layout.py`.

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
- the large ground, tracks, banks and buffers tagged `Extension`, the small ones `NoExtension`, a `BP_ArenaExtension` with `MinPlayers` 7;
- invisible walls (Pawn only, 800 high; `ExtensionWall` / `NoExtensionWall` where they differ), 24 spawn markers tagged `Team0` or `Team1`;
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
| `S_Rail_Whistle` | New | A steam whistle 1.5 s before a wagon goes full steam, and a quieter, higher one 1.5 s before each new wagon drops. It must be heard |
| `S_Rail_Yard` | New, 20 s loop | Ambient: distant shunting, birds |
| `S_Music_Rail`, `S_Music_RailIntense` | New, 38 s loops | Music; intense for the last 20 s |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Made with `Tools/audio/make_rail_audio.py` on 25 December 2026 (in `Imports/Audio/Final`). Nobody has heard them yet.

## Fun test

Richard playtests this one himself, so there are no measurements, bots-versus-bots runs or pass marks. What to feel for:

1. Do run-ups matter? Players should back off to build speed rather than boost from beside the wagon.
2. Can you defend with the lever, your body and counter-rams without the game stalling? If the lever wins every duel, raise `LeverCooldown` first.
3. Does full steam come at the right moment (`SteamAge`)?
4. In 1 v 1, is there enough to do? With 7 or more, do teams split over the two tracks or crowd one?
5. Do the banks get used, or does everybody run along the flat bed?

**Script check:** `Tools/mp_test/shunt_round.py`, host and one client. `rules` goes through the split, rings, a client's ram, save, block, slow and false touches, full steam, a crash, the new wagon, the results, a second round and a leaver's filler. `round` plays one normal round.

## Checklist

- [x] Rules, sources, map script, installer, sounds, icon and test drafted and checked offline (25 December 2026)
- [x] Art made and handed over
- [x] Built in Unreal, compiles without warnings, rounds with a host and a client at 0 and 150 ms
- [ ] Tried in a showdown and on the board
- [x] Art looked at in the engine beside the concept
- [ ] Sounds heard by Richard
- [ ] Played by hand
- [x] Enabled by Richard (25 December 2026)

## Open questions

- Should Pins vs Balls and Zombie Tag get `TeamSetup` 3, for a later playlist rule that keeps team games apart?

Decided 25 December 2026: the big team boards, the fence along the crest and the team-coloured buffer stops stay. Any use of the lever or ram, even the wrong way, counts as having touched the wagon.

## Playtest notes

**26 December 2026, tested by script only:** the results title kept "DRAW!" after the dice had named a winner, because `DeclareWinner` looked only at the teams. It then read `FinalOrder` too, but the places stayed one list, so a rival could come second under "ORANGE WINS!".

**26 December 2026, later the same day, tested by script only: no more draws.** Level on crashes, wagon and metres, the team with the best single player wins, and if that is level the best players roll for their team. Everybody on the winning team then stands above everybody on the other one, so title, list, cookies, crumbs and turn order agree. First place never changes by this. A 5 on the losing team can stand below a 3 on the winning one: the tie-break screen says "HIGHEST DIE WINS IT FOR THE TEAM" and each tile "FOR ORANGE" or "FOR BLUE".

- Tested with 2, 3 and 4 windows, no lag, results forced by script: 13 kinds of ending in one game (dice for two and four, best player, a player who did nothing, nobody touched the wagon, a roller who leaves, bots' metres, the wagon in either half, an ordinary 3-1), four of them again in a showdown and two from a Cookie Grab board. Host and clients had the same winner, order and pay each time, and the game went on.
- Not tried: hand play, lag, more than four players, two tracks, a player who joins while the dice are out.
- Test: `python Tools/mp_test/results_card.py Shunt --players 4 --team 2,2 --metres "9,3/9,3" --tie 3,6`.

**25 December 2026, tested by script only.** Host and one client on one computer. Nobody has played it by hand.

| Check | Result |
|---|---|
| A normal 70 s round, both balls driven by script, nothing forced | 0 ms: ORANGE won 3-1. 150 ms: 2-2, decided for ORANGE by the rule for level scores. Both windows agreed on score, metres and places, and the next round started clean |
| Honest touches by the client | All 30 taken at 0 ms and all 30 at 150 ms. An earlier 150 ms round had 2 of 11 refused. One was a boosted ball 412 from the host's copy, over the old 400 cap. The other is still unexplained and hasn't come back |
| After the review fixes, 150 ms | A normal round: 29 of 29 taken, ended 2-2, won on metres. Six boosted rams from a full run-up: all taken. The host's copy was where the client said each time, so honest play did not reach the old cap again (largest gap 102). With the gap made by force, 450 was taken and 650 refused |
| A touch just after a crash, asked of the host directly | Taken; no wagon moved and nobody was paid. The same claim on the new wagon was refused |
| In front of a wagon stopped at 1285, 150 ms, asked directly | Believed 263 further on, where the client still drew it. The wagon stayed still |
| A false claim, asked of the host directly | Refused; the wagon didn't move |
| Client's ram after a run-up, start forced | Push 975 to 980. Both windows saw the wagon roll |
| Lever, client put above it by force | Stopped dead on both windows, 5 m paid |
| Client in the wagon's way, place forced | 987 down to about 735 at 0 ms, 670 at 150 ms, some of it drag |
| A slow touch and the wagon's side | Moved nothing |
| Full steam, a crash, the new wagon | On both windows. The new wagon came after 2.5 to 2.7 s and fell over its mark in the middle |
| A client disconnects in play | A bot took its side, 0 cm from where the ball was, and reached the wagon. Put behind the buffers by force, it found its way out |
| Rings and walls | Your own ring is 15% larger on each window. All 8 invisible walls stay hidden |
| The large yard, sized by force with two players | A wagon on each track, only the outer walls stop balls |
| `Accessed None`, script errors | 0 in every run |
| Corrections | Normal round: 4 at 0 ms, 38 at 150 ms. Rules: 18 and 172, partly the test moving balls |

**Fixed on the way:** a bot, or anybody driving straight at the wagon, could push against the back of the buffers for ever. Bots now go round.

**Not tried:** more than two real players, the large yard with seven, showdowns, the board, how the sounds sound.

**For Richard:** a ball called BLUE can be on team ORANGE, because ball names are colours. Should teams have other names? Do teams at 2-2 understand the second line of the title?

**The camera (decided 25 December 2026):** every game starts it at -32 degrees. Here that left the wagon off the screen when you line up a ram, and close to it only the lower half showed, partly behind the clock. Now `startPitch` is -8 on `BP_SHU_PC` alone; the player can still turn the camera. Checked by script on host and client. The wagon is now in view for the whole run-up. The "PUSHED BY" tag and the lever still sit behind the clock and meter from far off. Compare `Saved/new_games/2026-12-25/shunt/game/shots/camera_now_and_proposed.png` (now, -14, -8).
