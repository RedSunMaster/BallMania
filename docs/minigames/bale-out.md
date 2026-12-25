# Bale Out

**Status:** spec only, written 20 December 2026, points rules rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#23-bale-out); build with the [playbook](README.md). **Build it after [Shunt!](shunt.md)**: it needs Shunt!'s shared team support, and is only worth building if Richard likes Shunt!'s team play.

## At a glance

| | |
|---|---|
| Pitch | Whoever grabs the hay becomes the bale: roll it fat, then roll it into the other team's barn |
| Three words | Roll the hay |
| Format | Two teams, score by deliveries on a timer; every winner places above every loser |
| Length | 70 s, plus up to 10 s for a last bale |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. Built on the team support from Shunt!, the steal helper and per-ball speed and boost mode (both built for Red Rag Rodeo) |
| Modules | Teams (`BP_MGModule_Teams`, from Shunt!; `Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/BaleOut` |
| Theme | A harvest fair on a mown field: a red barn at each end, haystacks, bunting, pumpkins, a marquee and a tractor beyond the fence |

**Changes from the ideas doc**, and why:

- **Team first.** The team that delivers most hay wins, and all its players place above the other team's. Personal points only decide the order inside a team.
- **One bale, one pot.** The bale grows with every metre anybody rolls it and keeps its size when stolen. The longer the fight, the bigger the prize.
- **Comeback by kick-off.** After a delivery the new bale drops 6 m towards the barn the conceding team attacks. They are about 13 m from scoring, the other side about 25 m. It is visible and fair, not a hidden handicap.
- **Two doors per barn.** One door would be parked in by defenders (the arena rules ban spots that one ball can hold).
- **The carrier can't boost.** Boosting is how team-mates relay and rivals steal; a boosting carrier would outrun everyone at every size.
- **Last bale.** At the horn play goes on for up to 10 s, but only if the bale can still change who wins.

## Rules

1. **Teams.** Players are split into ORANGE and BLUE as they arrive (shared team support). ORANGE's barn is at the west end (-X) and BLUE's at the east (+X). You score by rolling the bale into the other team's barn. Short sides get an AI filler ball.
2. **The loose bale** starts on the centre spot. Any ball that touches it (centre within `GrabRange`, 80) becomes the carrier. If two touch in the same check, the nearer takes it. A ball carries one bale at a time.
3. **Carrying.** The carrier's ball is inside a hay sphere tied with twine in their colour.
   - **The bale remembers how far it has been rolled** since it dropped, whoever was carrying it. That distance sets its size (`GrowAt`): size 2 from 26 m and size 3 from 55 m on the small field, 36 m and 65 m on the large one.
   - A straight dash from the centre is about 19.5 m, and the longest run after a kick-off about 25 m (25 m and 33 m on the large field), so both are worth 1. A bigger bale means somebody chose to roll it further or fought over it. A size 3 takes about 10 s of rolling, and everybody can see it coming.
   - Each size is bigger and slower:

     | Size | Worth | Top speed (`SizeSpeed`) | Actor scale (`SizeScale`) | Capsule radius |
     |---|---|---|---|---|
     | 1 | 1 | 620 | 1.5 | 37 |
     | 2 | 2 | 540 | 2.0 | 50 |
     | 3 | 3 | 470 | 2.5 | 62 |

   - The carrier's top speed is set with `SetSpeedScale(SizeSpeed / 700)` and its boost refused with `SetBoostMode(1)` (per-ball speed scale and boost mode, from Red Rag Rodeo). Nobody jumps in this game.
4. **Stealing.** A rival steals the bale by touching the carrier:
   - with a boost, always. The touch counts for `StealTouch` (0.8 s) after the boost launches;
   - or by rolling into it with a closing speed of at least `StealSpeed` (200). A chaser at 700 can do that from behind only to a size 3 (470). Smaller bales need a boost or a hit from the front or side.

   The bale keeps its size and its distance. The thief is launched clear (`ClearOut` 600, `ClearUp` 250), and nobody can take the bale from them for `StealImmune` (2.0 s). That covers about 12 m at size 1 and 9 m at size 3, well short of the run from the middle to a door.
5. **Relay pass.** A team-mate who boosts into the carrier (a touch inside the same 0.8 s) takes the bale with its size and distance, and shoots forward along their boost (`PassLaunch` 900). The bale can't be passed again for `RelayLock` (1.0 s), nor passed at all in the 2.0 s after a steal.
6. **Delivery.** The carrier's centre crossing the front wall line of the rival barn inside one of its two doors scores:
   - the team gets the bale's size (1, 2 or 3);
   - the carrier is popped back out into the field (400);
   - the bale is gone. After `DropDelay` (2.0 s) a new bale drops `KickOffOffset` (600; 800 on the large field) from the centre, on the side of the barn **the conceding team attacks**. A horn, a shadow and a shrinking ring warn 1 s before. The new bale starts at size 1.
7. **Two bales** (from 7 players): each has its own lane, y -600 and y +600, for the start and for every kick-off, so they never land together. Each has its own size.
8. **Personal points** (they only order players inside a team):
   - delivery: `DeliverPoints` (3) x size to the carrier;
   - assist: `AssistPoints` (2) to each team-mate who carried this bale since your team last took it;
   - steal: `StealPoints` (1).

   Growing the bale pays nothing. Bots add deliveries to the team total but have no placement.
9. **Last bale.** When the clock reaches 0, play goes on for up to `OvertimeMax` (10 s) in two cases only. Shout "LAST BALE!":
   - **the teams are level**, whether the bale is carried, loose or about to drop;
   - **the team behind is carrying a bale and is 3 or fewer behind** (`LastBaleGap`). The bale's size doesn't matter. This case ends at once if they lose the bale to the leaders.

   The first delivery by either side, or the 10 s, ends the round. With two bales, both stay in play until then. In every other case the round ends at 0.
10. **Team result:** most delivered hay wins; equal is a draw.
11. **Nobody falls out.** Invisible Pawn-only walls (800 high) round the field; the barns are solid except for their doors.

### Scoring, 25 December 2026

The first version put everybody in one list by personal points, with 6 more for the winning team. A player on the losing team could come first, even in 1 v 1. After a goal the new bale dropped nearer to the scorers' next goal, a thief was safe for almost the whole run home, and a stolen bale shrank, so the one most fought over was worth least. Circling a haystack paid points. Five rules were compared on paper only:

| Option | Verdict |
|---|---|
| **One bale, one pot** (grows with every metre, keeps its size when stolen) | **Chosen.** The harder the fight, the bigger the prize, with one rule fewer |
| The first version, but team first | Fixes the results screen only. Keeps the backwards kick-off and the free run after a steal |
| First team to seven | Ends on a delivery, but a tight game could last minutes |
| Fattest bale held at each of five bells, no barns | Keep-away like Red Rag Rodeo, and it loses the goal that makes this a team game |
| The first version unchanged | All the faults above |

A second look moved the sizes to 26 m and 55 m (at 20 m the leaders' longer run after a kick-off would have been worth 2 and the helped side's 1), left one steal timer instead of two, and made the last-bale rule ignore the bale's size.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the field, ending on the bale on the centre spot; each player's card names the barn to hit |
| 0 to 5 s | A scramble for the bale; the first steal teaches the rule |
| 5 to 55 s | Deliveries, kick-offs and steals; carriers deciding whether to run now or grow; relay boosts |
| 55 s | The music switches to its intense version |
| 70 s | Horn. "LAST BALE!" if it can still change who wins, otherwise the end |
| Up to 80 s | The last run, then results: the team title, the winners in order, then the losers in order |

## Tuning

All on `BP_MG_BaleOut_GM`, category `Tune` (team settings in category `Teams`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `GrowAt` small, large field | [2600, 5500], [3600, 6500] | More rolling for a big bale. **Try this first** if almost every bale reaches size 3 | Quicker big bales. Keep size 2 above the longest straight run: 25 m small, 33 m large |
| `SizeSpeed` | [620, 540, 470] | Carriers escape more | Carriers caught more |
| `SizeScale` | [1.5, 2.0, 2.5] | Big bales easier to hit | |
| `GrabRange` | 80 | | |
| `StealSpeed` | 200 | Rolling steals need a real run | Rolling steals easy |
| `StealTouch` | 0.8 s | Boosts steal for longer after the press | Only the start of a boost steals |
| `ClearOut`, `ClearUp`, `StealImmune` | 600, 250, 2.0 s | Thieves get clear, and more bales come home | Quicker re-steals (keep-away) |
| `PassLaunch`, `RelayLock` | 900, 1.0 s | Relays carry further | |
| `DeliverPoints`, `AssistPoints`, `StealPoints` | 3, 2, 1 | Changes the order inside a team only | |
| `DropDelay` | 2.0 s | | Less waiting |
| `KickOffOffset` small, large field | 600, 800 | Bigger edge for the conceding team | Nearer to a neutral drop |
| `OvertimeMax`, `LastBaleGap` | 10 s, 3 | A longer finish; a gap above 3 can't be closed by one bale | |
| `bTeamFirst` (category Teams) | on | Winners always place above losers. | |
| `BotSkill` (category Teams) | 0.6 | | |

## Player counts

| Players | Teams | Bales | Field | Notes |
|---|---|---|---|---|
| 2 | 1 v 1 | 1 | Small | A duel: carry and dodge, or chase and steal. No AI |
| 3 | 2 v 1 + bot | 1 | Small | The bot fills the short side; it has no placement |
| 4 | 2 v 2 | 1 | Small | Relays start to matter |
| 5 | 3 v 2 + bot | 1 | Small | Odd counts always get one bot |
| 6 | 3 v 3 | 1 | Small | A scrum round the carrier; both doors in use |
| 7 to 12 | 4 v 3 + bot to 6 v 6 | 2 | Large (`BP_ArenaExtension`, `MinPlayers` 7) | One bale a lane, from the start |

- **A player who leaves mid-game:** a carried bale drops loose where they were; if their side is now smaller, a bot takes over at their ball within 1 s. They are unranked.
- **A late joiner** replaces a bot on the short side if there is one, or joins the smaller side.
- **Solo free play:** the player against one bot.

## Finishing order

From the shared Teams module, with `bTeamFirst` on (see [Shunt!](shunt.md#shared-team-support)):

1. **Teams are ranked** by delivered hay. The title is "ORANGE WIN!", "BLUE WIN!" or "DRAW!". Nobody gets the single winner lift.
2. **Every winner places above every loser.** Inside a team, personal points decide the order. A player on 0 is last inside their own team.
3. **A draw** puts everybody in one list by personal points.
4. **An idle player** places last of all, whichever side won. Idle means they did nothing that counts all round: never carried a bale, stole one or hit a rival.
5. Equal points inside a team share a place, and the shared [dice roll-off](../minigame-framework.md#tie-break-dice-roll-off) settles it. `ResultText` is "Won 7-4 (11 points)", "Lost 4-7 (13 points)" or "Drew 5-5 (8 points)".

## Controls

`BP_BO_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Faster than every bale size, so chasers can catch carriers |
| `bCanJump` | off | Keeps the bump and the relay the only moves; a jumping carrier would dodge every steal |
| `bCanBoost` | on, "BOOST" | Steal and relay. Refused for the carrier by per-ball boost mode |
| `BoostPower` | 3.0 | Default (1470) |
| `bCanDraft`, `bSlopeSpeed` | off | Flat field |
| `bUseBallSpeed` | on | The carrier's speed by size |

The carrier's top speed comes from per-ball speed scale (`SizeSpeed`), not the controller.

`BumpScale` on the game mode: 1.0.

## Arena

Units are cm, relative to the field (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the centre spot. X runs barn to barn. `ViewScale` 1.4.

```
                top view, small field (not to scale)
  fence y +1300 ------------------------------------------------------
  |  ORANGE  |door y +250..+850                      door|  BLUE    |
  |  barn    |      [hay]                   [hay]        |  barn    |
  |  x -1900 |            (o)           (*)          (o) |  x +1900 |
  |          |      [hay]   kick-off  centre  kick-off   |          |
  |          |door y -850..-250   x -600         x +600  door|      |
  fence y -1300 ------------------------------------------------------
```

- **Field:** flat, mown, from x -1900 to +1900 (the barn fronts) and y -1300 to +1300 (fences with invisible Pawn-only walls).
- **Barns:** front walls along x +/-1900, each 2000 wide (y -1000 to +1000).
  - Two doors per barn, 600 wide (y +250 to +850 and -850 to -250), 350 tall, with a 500 pillar of wall between them.
  - Each barn is 400 deep inside, with a straw floor and a solid back wall.
  - Scoring is the carrier's centre crossing the front wall line inside a door's span.
  - The barns are solid apart from the doors. A team colour band and the team glyph are painted over the doors; the barn belongs to the team that defends it.
- **Spots:** the centre spot (a straw circle, radius 300) and two kick-off spots at x +/-600 on the centre line. ORANGE attacks the east barn, so when ORANGE concedes the bale drops at x +600; when BLUE concedes, at x -600.
- **Haystacks:** four, 300 square and 200 tall, at (+/-900, +/-750). They break up the straight runs between the doors and give carriers something to dodge round.
- **Spawn markers:** 12, `Team` set, 92 above the floor. ORANGE's six in its own half at x -1500 and -1100 on y -800, 0 and +800; BLUE's mirrored.
- **Distances:** centre to a door is about 1950, so 3 s for a size 1 carrier unopposed. From a kick-off spot it is about 1300 to the near barn and 2500 to the far one. Size 3 needs 5500 rolled, about 10 s: the greed is visible to everyone.
- **Large field** (7 to 12 players, tagged `Extension`; the small barns and fences `NoExtension`):
  - x -2500 to +2500, y -1600 to +1600;
  - barns at x +/-2500, doors at y +/-(250 to 850), as on the small ones (the same mesh);
  - two lanes, y -600 and y +600: a starting spot at x 0 and kick-off spots at x +/-800 in each;
  - six haystacks, none within 250 of a lane's line.
- **Colour language:** pale mown stripes (safe), the loose bale glowing gold on its spot (score), barn doors outlined in team colours (goals).
- **Scenery** past the fences: a marquee, bunting on poles, pumpkins, a scarecrow, a tractor and orchard trees. Keep anything over 6 m tall at least 2500 from the centre for the intro sweep.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_BaleOut_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Teams and Timer) | Tune variables; `bTeams` and `bTeamFirst` on, `TeamCount` 2, `BotClass` `BP_BO_Bot`; `BaleTick` (0.05 s: grabs, rolled distance and size, deliveries), `TakeTouch` (steals and relays, from reported touches), `GiveBale(Bale, Ball)`, `DropBale(Bale, Spot)`, `Deliver(Bale, Ball, Team)`, `CanLastBale` (the test in rule 9), `StartOvertime`, `bDidSomething` per player (the idle rule); overrides `FinishMinigame` to start the last bale when `CanLastBale` says so and overtime hasn't run (then calls the parent when it ends), and `ResetArena`; game-state class `BP_BO_GS`, controller `BP_BO_PC`, pawn `BP_BO_Ball` |
| `BP_BO_GS` | `BP_Minigame_GS` | Replicated, per bale: the carrying ball (or none), `Rolled` (distance since it dropped) and `SafeUntil` (the steal timer); `bOvertime`, `OvertimeEnds` |
| `BP_BO_PC` | `BP_Minigame_PC` | Movement defaults; per-side how-to card; `bUseHudFrame` and `FeedHud`; the ground arrow |
| `BP_BO_Ball` | `BP_Character` | Replicated `BaleSize` (0 to 3). Every machine applies `SizeScale` as actor scale, shows `SM_Farm_Bale_<size>` round the ball with its `Tint` twine in the player's main colour, and hides the ball's pattern under it (the hat stays on top). The carrier's top speed and refused boost go through `SetSpeedScale` and `SetBoostMode` (bots: `BotTopSpeed`). `ReceiveHit` reports real touches |
| `BP_BO_Bale` | Actor, replicated | The loose bale: `Spot`, `DropTime` (expose on spawn). Every machine drops it from 600 up over 0.4 s from `DropTime`; the host only allows a grab after it lands. It also draws its own warning before the drop: a shadow disc and a shrinking ring (`SM_Telegraph_Disc`, `SM_Telegraph_Ring`) |
| `BP_BO_Bot` | `BP_BO_Ball` | AI filler with no controller. Host only, in `BotTick` (0.1 s): loose bale, go to it; carrying, head for the less guarded rival door, swerving from rivals within 400. If its team is ahead it delivers at once; otherwise it rolls on to size 2 first if no rival is within 800; a team-mate carrying, run 300 ahead and to the side and body-check the nearest chaser; a rival carrying, chase where the carrier will be (Pins vs Balls' lesson) and boost when within 300. Speed 620 x (0.7 + 0.3 x `BotSkill`) |
| `DA_MG_BaleOut` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12, `TeamSetup` 1 |

Shared pieces this game uses (see the [playbook](README.md#shared-pieces)); build any that don't exist yet as the playbook describes:

- **Team support** (Shunt!): the split, rings, team totals, Teams module with `bTeamFirst`, bots, title and playlist rule. Required: don't start without it.
- **Steal helper** `BP_MGModule_Steal` (Red Rag Rodeo; see [its spec](red-rag-rodeo.md#shared-piece-steal-helper-bp_mgmodule_steal)) for the targets, the vetoes, the thief's launch and the immunity: `bRequireBoost` off, `MinClosingSpeed` 200, `StealImmune` 2.0. `CanSteal` refuses team-mates (their boost is the relay), balls already carrying and any bale inside `SafeUntil`. `OnSteal` moves the bale unchanged and pays `StealPoints`. Its own position check misses real touches, so feed it reported touches as Rodeo does (see Networking).
- **Per-ball speed scale and boost mode** (Red Rag Rodeo): `SetSpeedScale` and `SetBoostMode` for the carrier's `SizeSpeed` and refused boost.
- **Warning shapes:** the `SM_Telegraph_*` meshes, driven by the bale itself.
- **Head-count scaling** (High and Dry): `PlayersAtStart` for the second bale, `GrowAt` and the large field.
- **Fun log** and **per-player pop** (Lightning Rod).

**Fun log** events: `score`, `lead` (value = team), `grab`, `grow` (value = new size), `steal` (value = size), `relay`, `deliver` (value = size), `overtime`, `filler`.

## Networking

- The host decides every grab, size, steal, relay and delivery.
- **Steals and relays count at the touch,** as in [Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only): the machine that rolls the thief's ball reports its real hits, and the host accepts one if that ball was within reach of the carrier in the last 0.5 s. Positions compared on a timer miss real touches. Read the closing speed from before the contact; the bounce has already changed the velocities by the time a hit event fires.
- **Boosts start at the press** on a client (`bConfirmBoost` off), as in Rodeo.
- **Launches** (steal, relay, pop-out) go through `LaunchCharacter_Multicast`, which hands a client's launch to its owner first ([networking](../unreal/networking.md#movement-and-bouncing)).
- **Speed changes** use the shared `SetSpeedScale` hand-off: the owner applies the new speed, then the host does. Never set a speed on the host alone.
- **Size changes** alter the capsule of a predicted ball. Apply `BaleSize` on every machine from the replicated value (actor scale doesn't replicate: Pins vs Balls' lesson), and look for corrections at 150 ms when a bale is grabbed, stolen or grows.
- **The delivery line** is a generous zone (the door span, less the carrier's radius). A carrier the client saw cross the line but the host saw 75 ms short is scored a moment later, not missed.
- The bale's carrier, distance and timer replicate on the game state, `BaleSize` on the ball, and `TeamScores` with the team support; call `ForceNetUpdate` on the ball and game state at every change of carrier or size.

## UI

**Definition:**

- `DisplayName` BALE OUT.
- `Tagline` "Roll the hay".
- `WinRule` "Most hay wins".
- `HowToPlay`, three lines: "Roll the hay into the other team's barn." / "The further it rolls, the more it's worth." / "Ram the carrier to steal it."
- `Controls`: Move, Boost.
- `AccentColour` harvest gold (0.95, 0.7, 0.2).
- `Icon`: a round hay bale rolling into a red barn door.

**How-to card, per side** (shared hook on the controller):

- ORANGE: `HowCardTitle` "ORANGE TEAM"; `HowCardText` "Roll it into the BLUE barn!".
- BLUE: `HowCardTitle` "BLUE TEAM"; `HowCardText` "Roll it into the ORANGE barn!".
- The boost row only.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Team totals:** delivered hay, from the shared team support. The player list shows personal points.
- **Meter** (`SetMeter`), while you carry: how close the bale is to its next size, full at size 3.
- **Status** (`SetStatus`), bottom right: "SIZE 2, WORTH 2" while you carry; otherwise who has the nearest bale, "TEAL HAS IT" in their team's colour, or "BALE IS FREE" in gold.
- **Boost:** locked while you carry (boost mode 1). Within 600 of a team-mate who is carrying, its label reads "TAKE IT" (`SetControls`).
- **Last bale:** a held alert, "LAST BALE! 8", counting down during overtime.

**In the world:**

- **Ground arrow** in front of your own ball, on your screen only: towards the nearer rival door in your team's colour while you carry, towards the nearest bale when none is on screen.
- **Team rings** under every ball, scaled with a carrier's bale.
- **Size badge** over the carrier: a `WBP_Badge` with 1, 2 or 3 in the carrier's team colour. The twine bands on the bale count the size too (one, two or three), so it reads without the badge.
- **Safe shimmer** on a thief for the 2.0 s in which the bale can't be taken.
- **Loose bale:** glowing gold ring on the ground under it.
- **Numbers:** personal points rise over the ball that earned them, such as "+6" for a size 2 delivery.

**Per-player pops:**

- For the carrier: "SIZE 2!" (gold), "DELIVERED! +6" (team colour), "STOLEN!" (red) when you lose it.
- For a thief: "STEAL! +1" (team colour).
- For a relay: "PASSED!" to the giver, "GO!" to the taker.
- For assists: "ASSIST +2".

**Shouts** (global only): "ORANGE SCORE 2!" / "BLUE SCORE 3!" at each delivery (held 1 s if another shout went out in the last 0.5 s), and "LAST BALE!" at the horn when it applies.

**Camera:** the default follow camera. The camera distance follows the carrier's actor scale, as in Pins vs Balls.

**Results:** the title from `WinnerName`; rows "Won 7-4 (11 points)" or "Lost 4-7 (13 points)".

## Art

Script `Tools/blender/assets/farm.py` (`-- farm`); import with `Tools/bale_out_import.py`; map with `Tools/bale_out_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Farm_Field` | Mown field 48 x 32 m (past the fences and under both barns), 1 m thick, stripes along X, straw centre circle radius 3 m and two kick-off circles, radius 1.5 m, at x +/-6 m. Origin at the centre of the top | `Grass` (`MI_Kit_FarmGrass`), `Stripe` (`MI_Kit_FarmGrassStripe`), `Straw` (`MI_Kit_Straw`) | One flat box |
| `SM_Farm_FieldLarge` | 60 x 38 m. In each lane (y +/-6 m) a starting circle at x 0 and kick-off circles at x +/-8 m, all radius 1.5 m | Same | One flat box |
| `SM_Farm_Barn` | Red barn 20 m wide (Y), 4.5 m deep, 7 m to the ridge; two door openings 6 m wide, 3.5 m tall at y 2.5 to 8.5 m each side of the middle; white trim; straw inside; a band over the doors for the team colour. Origin at the foot of the front wall's centre, doors facing +X | `Wall` (`MI_Kit_FarmBarn`), `Trim` (`MI_Kit_FarmTrim`), `Roof` (`MI_Kit_FarmRoof`), `Straw` (`MI_Kit_Straw`), `Team` (`MI_Kit_TeamMarker`, dynamic) | Boxes (`UCX_`) for the wall pieces beside and between the doors, the lintels, the back and side walls; the doors open |
| `SM_Farm_Bale_1`, `_2`, `_3` | Hay sphere, radius 0.3 m, faceted (about 16 facets round), straw tufts 0.05 m, one, two or three twine bands. Origin at the centre | `Straw` (`MI_Kit_Straw`), `Tint` (repainted with the carrier's main colour, like the hats' `Tint`) | None |
| `SM_Farm_BaleGlow` | Flat ring 1.2 m across, 0.02 m thick, for under the loose bale. Origin at the centre | `Glow` (`MI_Kit_Sun`) | None |
| `SM_Farm_Haystack` | Stack of rectangular bales, 3 x 3 m, 2 m tall, stepped top. Origin at the foot centre | `Straw` (`MI_Kit_Straw`), `Twine` (`MI_Kit_FarmTwine`) | One box hull |
| `SM_Farm_Fence` | 4 m of post-and-rail fence along X, 1.2 m tall. Origin at the foot centre | `MI_Kit_DockWoodLight` | None (invisible walls block) |
| `SM_Farm_Marquee` | Striped fair marquee, 10 m across, 7 m tall. Origin at the foot centre | `Canvas` (`MI_Kit_FarmTrim`), `Stripe` (`MI_Kit_CandyRed`) | None |
| `SM_Farm_Bunting` | 10 m string of 12 triangular flags between two poles, sagging 0.8 m. Origin at the first pole's foot | `Pole` (`MI_Kit_DockWood`), `Flag` (`MI_Kit_CandyRed`, `MI_Kit_Sun`, `MI_Kit_ChinaBlue` in turn as three slots) | None |
| `SM_Farm_Pumpkin` | 1.2 m pumpkin with a stalk. Origin at the foot | `Pumpkin` (`MI_Kit_FarmPumpkin`), `Stalk` (`MI_Kit_Hedge`) | None |
| `SM_Farm_Scarecrow` | 4 m scarecrow with a straw hat. Origin at the foot | `Straw`, `Cloth` (`MI_Kit_ClothCheck`), `Pole` (`MI_Kit_DockWood`) | None |
| `SM_Farm_Tractor` | 6 m tractor with big rear wheels. Origin at the foot centre | `Body` (`MI_Kit_Mint`), `Wheel` (`MI_Kit_BombIron`), `Trim` (`MI_Kit_Sun`) | None |
| `SM_Farm_Tree` | 7 m orchard tree, round faceted crown with red apples. Origin at the foot | `Trunk` (`MI_Kit_DockWoodDark`), `Leaf` (`MI_Kit_Hedge`), `Apple` (`MI_Kit_CandyRed`) | None |

**New materials** (instances of `M_Kit_Master`; check that the names are free; `MI_Kit_Straw` already exists and is reused):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_FarmGrass` | Pale mown green (0.55, 0.72, 0.35) | `Variation` 0.12. Safe floor |
| `MI_Kit_FarmGrassStripe` | Slightly darker (0.47, 0.65, 0.3) | Same |
| `MI_Kit_FarmBarn` | Barn red (0.6, 0.12, 0.08) | Emissive 0.2 = `Color` on the inside faces (giant walls go dark) |
| `MI_Kit_FarmTrim` | Off-white (0.92, 0.9, 0.85) | |
| `MI_Kit_FarmRoof` | Slate blue-grey (0.3, 0.32, 0.38) | |
| `MI_Kit_FarmTwine` | Twine (0.75, 0.6, 0.35) | |
| `MI_Kit_FarmPumpkin` | Pumpkin (0.95, 0.42, 0.05) | Scenery only, kept outside the field so it doesn't read as orange team |

**Map** (`Tools/bale_out_build.py`, safe to rerun):

- field, two barns (west tinted orange, east blue, each with its glyph over the doors), four haystacks, centre and kick-off markings;
- the large field, barns and haystacks tagged `Extension`, the small ones `NoExtension`, a `BP_ArenaExtension` with `MinPlayers` 7;
- invisible walls (Pawn only, 800 high; `ExtensionWall` / `NoExtensionWall` where they differ), 24 spawn markers with `Team` set;
- fences, marquee, bunting, pumpkins, scarecrow, tractor and trees outside;
- a warm late-summer sun from the side, so both barns' doors are lit.

Add a `Gallery/Farm` group to `KitGallery`.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_Farm_Rustle` | New, about 2 s, loopable | On the carrier, 3D, louder with size and speed: you hear the carrier coming. It must be heard |
| `S_Farm_Grab` | New | Picking up the bale: a soft hay crunch |
| `S_Farm_Grow` | New | Growing: a stuffing pop, higher for size 3 |
| `S_Farm_Steal` | New | A steal: a hay burst |
| `S_Farm_Pass` | New | A relay: a whoosh and a rustle |
| `S_Farm_Deliver` | New | A delivery: a cowbell and a small crowd cheer |
| `S_Farm_Horn` | New | A tractor horn 1 s before each new bale drops, and at 0 on the clock. It must be heard |
| `S_Farm_Ambience` | New, 20 s loop | Birds, a distant fair |
| `S_Music_Farm`, `S_Music_FarmIntense` | New, 38 s loops | Music; intense from 55 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_farm_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Is there a real choice between running home now and rolling the bale bigger?
2. Do bales get home, or does the game turn into keep-away? If so, raise `StealImmune` first.
3. Do sizes 1, 2 and 3 all turn up? If almost every bale is a 3, raise `GrowAt` before anything else.
4. After a goal, does the conceding team have a real chance, without scoring every time?
5. Do team-mates find the relay?
6. Is it clear why the last bale plays on, or doesn't?

**Script:** `Tools/mp_test/baleout_round.py`, host and one client, 1 v 1.

1. Roll the client onto the loose bale. Both windows show it as the carrier at size 1, and its boost is refused.
2. Roll it 27 m. Both windows show size 2.
3. Boost the host into the client. The host carries the bale, still size 2 with the same distance, and the client's boost can't take it back for 2.0 s but can after that.
4. Roll the carrier through a door. Both windows show the team total going up by 2, and the new bale lands on the side the conceding player attacks.
5. With two dev test players added, boost a team-mate into the carrier. The bale changes hands with its size kept.
6. Level at the horn: play goes on, and the first delivery ends it. Four behind at the horn: it ends at once.
7. Check the results: the winner is above the loser on both windows even when the loser has more personal points. A second round starts clean.

Run steps 1 to 4 once more with the client at 150 ms of lag.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Bale Out to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Roll the hay"). In its body link docs/minigames/bale-out.md and say it must be built after Shunt!'s
team support exists, and only if I like Shunt!'s team play. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Bale Out grey-box from docs/minigames/bale-out.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. Build this only after Shunt!'s shared team support exists (split in StageBall,
TeamIndex, team rings and totals, BP_MGModule_Teams with bTeamFirst, bots, the TeamSetup playlist rule); check
docs/minigame-framework.md and the playbook's shared pieces table, and if it isn't built, stop and tell me.
- Create it with Tools/new_minigame.py ("BaleOut", "BALE OUT", modules ["Score", "Timer"]), then swap Score
  for BP_MGModule_Teams and turn on bTeams and bTeamFirst with BotClass BP_BO_Bot.
- Use the steal helper, per-ball speed scale and boost mode, head-count scaling, the fun log and per-player
  pop. Take steals and relays from reported touches, as Red Rag Rodeo does.
- Build the field from engine cubes and existing kit pieces at the sizes in the Arena section (barns as
  boxes with two door gaps, haystacks as cubes), small and large behind BP_ArenaExtension, with invisible
  walls and 24 team spawn markers, from a rerunnable Tools/bale_out_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_BO_GS,
  BP_BO_PC (per-side how-to card), BP_BO_Ball (an engine sphere of radius 30 as the bale, scaled with
  BaleSize), BP_BO_Bale and BP_BO_Bot, including the last-bale overtime through a FinishMinigame override.
- Use only the shared HUD frame and team totals for now.
- Fill DA_MG_BaleOut (TeamSetup 1) and enable it.
Then run the script in the spec's What to check section and tell me it's ready to play. Save as you go. Restart
the editor before trusting a play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Bale Out (docs/minigames/bale-out.md, Networking and What to check sections). Run
Tools/mp_test/baleout_round.py with the host and one client, once without lag and once at 150 ms. Check every
grab, size, steal, delivery and the last bale from the client side as well as the host, and look for movement
corrections during size changes and steals. Fix what fails, then record results and lessons in the spec and in
docs/minigame-framework.md (especially about changing a predicted ball's size).
```

**Stage 3: UI**

```
Fill the shared HUD frame for Bale Out from the UI section of docs/minigames/bale-out.md: bUseHudFrame and FeedHud
on BP_BO_PC, no widget of its own. Add the ground arrow, the size badge, the safe shimmer, the pops and the
numbers. Show me captures from the host and the client, on each team, while carrying and while chasing.
```

**Stage 4: art**

```
Make the Bale Out art from the Art section of docs/minigames/bale-out.md, following docs/art-kit.md. Write
Tools/blender/assets/farm.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, UCX collision as
listed), build it with build_kit.py, import with a new Tools/bale_out_import.py (Nanite off, materials from
manifest.json, create the listed MI_Kit_ instances after checking the names are free; reuse MI_Kit_Straw),
and add a Gallery/Farm group to KitGallery. Show me captures of each piece in the lit gallery, with the
three bale sizes on a ball in two players' colours and both barns in team colours, before placing them.
After I approve, switch Tools/bale_out_build.py from grey-box to the real pieces, set the sun and sky, and
check the intro sweep has open sky with captures along its path.
```

**Stage 5: sound**

```
Make the Bale Out sounds from the Sound section of docs/minigames/bale-out.md with a new
Tools/audio/make_farm_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and wire
them: the carrier's rustle in 3D from size and speed, grab, grow, steal, pass, deliver, the horn before each
new bale and at the last bale, the ambience and the intense music from 55 s. Tell me which ones I need to
listen to.
```

**Stage 6: playtest and docs**

```
Bale Out has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Shunt!'s team support confirmed built, with `bTeamFirst`
- [ ] Created with `new_minigame`; Teams module in place of Score; definition registered and enabled
- [ ] Playable: grabs, rolled distance, steals, relays, deliveries, kick-offs and the last bale
- [ ] Returns a full finishing order; works in free play, showdown and board game
- [ ] Host and one client agree on a full round, once at 150 ms
- [ ] HUD frame filled; ground arrow, size badge and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Is it worth building next to Shunt! (two teams, two goals) and Red Rag Rodeo (chase the carrier)? Never play it straight after either.
- Should a steal hand the bale over (as specced) or knock it loose for anyone to grab? Loose bales mean more scrambles and fewer one-on-one chases.
- Does growing the capsule with the bale cause corrections? If so, keep the capsule at 25 and grow only the mesh, with a larger steal range instead.
- Does the kick-off help the conceding team too much? They start 13 m from scoring. If goals just alternate, lower `KickOffOffset`.
- With two bales from 7 players, does each team split up, or does everyone chase one?

## Playtest notes

None yet.
