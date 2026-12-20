# Bale Out

**Status:** spec only, 20 December 2026. Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#23-bale-out); build with the [playbook](README.md). **Build it after [Shunt!](shunt.md)**: it needs Shunt!'s shared team support.

## At a glance

| | |
|---|---|
| Pitch | Whoever grabs the hay becomes the bale: roll it fat, then roll it into the other team's barn |
| Three words | Roll the hay |
| Format | Two teams, score by deliveries on a timer; everyone ranked by personal points plus a win bonus |
| Length | 70 s, plus up to 8 s for a last bale in play |
| Players | 2 to 12 (best 4 to 8) |
| Cost | M. Built on the team support from Shunt!, the steal helper and per-ball speed and boost mode (both first built by Red Rag Rodeo) |
| Modules | Teams (`BP_MGModule_Teams`, from Shunt!; `Unit` "points"), Timer (`Duration` 70) |
| Folder | `Content/BallMania/Minigames/BaleOut` |
| Theme | A harvest fair on a mown field: a red barn at each end, haystacks, bunting, pumpkins, a marquee and a tractor beyond the fence |

**Changes from the ideas doc**, and why:

- **Comeback by kick-off.** The ideas doc's risk is that a weak side can't do much about the result. After a delivery, the new bale drops in the conceding team's half, as a kick-off in football does. It is visible and fair, not a hidden handicap. A size 3 delivery is worth three size 1s, so one good run can level a two-bale gap.
- **Two doors per barn.** One door would be parked in by defenders (the arena rules ban spots that one ball can hold).
- **The carrier can't boost.** Boosting is how team-mates relay and rivals steal; a boosting carrier would outrun everyone at every size.
- **Last bale.** At the horn a bale in play gets up to 8 s to finish its run, so the game ends on something physical, not a clock, without using a "last 20 s pay double" rule.
- **Steals cost a size, never below 1,** and the thief is launched clear with 2 s of immunity (the slate's rule 6).

## Rules

1. **Teams.** Players are split into ORANGE and BLUE as they arrive (shared team support). ORANGE's barn is at the west end (-X) and BLUE's at the east (+X). You score by rolling the bale into the other team's barn. Short sides get an AI filler ball.
2. **The loose bale** starts on the centre spot. Any ball that touches it (centre within `GrabRange`, 80) becomes the carrier. If two touch in the same check, the nearer takes it.
3. **Carrying.** The carrier's ball is inside a hay sphere tied with twine in their colour.
   - It grows with distance rolled: size 1 when grabbed, size 2 after `GrowAt` (1500) rolled, size 3 after 3500, counted from when the bale was first picked up by that team.
   - Each size is bigger and slower:

     | Size | Worth | Top speed (`SizeSpeed`) | Actor scale (`SizeScale`) | Capsule radius |
     |---|---|---|---|---|
     | 1 | 1 | 620 | 1.5 | 37 |
     | 2 | 2 | 540 | 2.0 | 50 |
     | 3 | 3 | 470 | 2.5 | 62 |

   - The carrier's top speed is set with `SetSpeedScale(SizeSpeed / 700)` and its boost refused with `SetBoostMode(1)` (per-ball speed scale and boost mode, from Red Rag Rodeo). Nobody jumps in this game.
4. **Stealing** (the shared steal helper, `BP_MGModule_Steal`, with `bRequireBoost` off and `MinClosingSpeed` = `StealSpeed`, 350). A rival steals the bale by meeting the carrier with a closing speed of at least 350; a boost always clears that.
   - The thief takes it one size smaller (never below 1); progress is set to the start of that size.
   - The thief is launched clear (the module's `ClearOut` 600, `ClearUp` 250) and can't be stolen from for `StealImmune` (2.6 s; the module asks for more than the 2.5 s boost cooldown, so the old carrier's boost can't take it straight back).
   - The old carrier can't steal back for `StealBackLock` (1.5 s), checked in `CanSteal`.
5. **Relay pass.** A team-mate who boosts into the carrier (inside `BoostHitUntil`, touching) takes the bale at full size and progress, and shoots forward along their boost (`PassLaunch` 900). The bale can't be passed again for `RelayLock` (1.0 s).
6. **Delivery.** The carrier's centre crossing the front wall line of the rival barn inside one of its two doors scores:
   - the team gets the bale's size (1, 2 or 3);
   - the carrier is popped back out into the field (400) with 1 s of immunity;
   - the bale is gone. After `DropDelay` (2.0 s) a new bale drops on the conceding team's spot (800 into their own half), warned by a horn and a shadow with a shrinking ring 1 s before.
7. **Personal points** (the Teams module adds them):
   - delivery: `DeliverPoints` (3) x size to the carrier;
   - assist: `AssistPoints` (2) to each team-mate who carried this bale since your team last took it;
   - growth: `GrowPoints` (1) each time a bale you carry grows;
   - steal: `StealPoints` (1).
   Bots add deliveries to the team total but have no placement.
8. **Last bale.** When the clock reaches 0:
   - if a bale is being carried, play goes on for up to `OvertimeMax` (8 s). Shout "LAST BALE!";
   - a delivery in that time counts; a steal, or the 8 s running out, ends the game at once with no score;
   - if the bale is loose or dropping, the game ends at 0.
9. **Team result:** most delivered size wins; equal is a draw.
10. **Nobody falls out.** Invisible Pawn-only walls (800 high) round the field; the barns are solid except for their doors.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The shared sweep over the field, ending on the bale on the centre spot; each player's card names the barn to hit |
| 0 to 5 s | A scramble for the bale; the first steal teaches the rule |
| 5 to 55 s | A delivery every 10 to 15 s; carriers deciding whether to run now or grow; relay boosts |
| 55 s | The music switches to its intense version |
| 70 s | Horn. "LAST BALE!" if one is being carried |
| Up to 78 s | The last run, then results: the team title, then everyone ranked by personal points plus the win bonus |

## Tuning

All on `BP_MG_BaleOut_GM`, category `Tune` (team settings in category `Teams`). Change the defaults, not the graph.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `GrowAt` | [1500, 3500] | More greed needed to grow | Quicker big bales |
| `SizeSpeed` | [620, 540, 470] | Carriers escape more | Carriers caught more |
| `SizeScale` | [1.5, 2.0, 2.5] | Big bales easier to hit | |
| `GrabRange` | 80 | | |
| `StealSpeed` | 350 | Steals need a real run | Steals easy (keep-away chaos) |
| `StealLaunch` (module `ClearOut`), `StealImmune` | 600, 2.6 s | Thieves get clear | Quicker re-steals (keep above the 2.5 s boost cooldown) |
| `StealBackLock` | 1.5 s | | |
| `PassLaunch`, `RelayLock` | 900, 1.0 s | Relays carry further | |
| `DeliverPoints`, `AssistPoints`, `GrowPoints`, `StealPoints` | 3, 2, 1, 1 | | |
| `DropDelay` | 2.0 s | | Less waiting |
| `KickOffOffset` | 800 | Bigger kick-off edge for the conceding team | |
| `OvertimeMax` | 8 s | | |
| `TeamRankBonus` (category Teams) | [6, 0] | Team result matters more | A good loser places higher |
| `BonusMinPersonal` (category Teams) | 3 | | |
| `BotSkill` (category Teams) | 0.6 | | |

## Player counts

| Players | Teams | Bales | Field | Notes |
|---|---|---|---|---|
| 2 | 1 v 1 | 1 | Small | A duel: carry and dodge, or chase and steal. No AI |
| 3 | 2 v 1 + bot | 1 | Small | The bot fills the short side; it has no placement |
| 4 | 2 v 2 | 1 | Small | Relays start to matter |
| 5, 7 | 3 v 2 + bot, 4 v 3 + bot | 1 | Small | Odd counts always get one bot |
| 6, 8 | 3 v 3, 4 v 4 | 1 | Small | A scrum round the carrier; both doors in use |
| 9 to 12 | 5 v 4 + bot to 6 v 6 | 2 | Large (`BP_ArenaExtension`, `MinPlayers` 9) | The second bale drops on the opposite kick-off spot at the start |

- **A player who leaves mid-game:** a carried bale drops loose where they were; if their side is now smaller, a bot takes over at their ball within 1 s. They are unranked.
- **A late joiner** replaces a bot on the short side if there is one, or joins the smaller side.
- **Solo free play:** the player against one bot.

## Finishing order

From the shared Teams module (see [Shunt!](shunt.md#shared-team-support)):

1. **Teams are ranked** by delivered size. Equal is a draw (`TeamTiebreak` not overridden). The title is "ORANGE WIN!", "BLUE WIN!" or "DRAW!". Nobody gets the single winner lift.
2. **Each player's final score** = personal points + their team's rank bonus (`TeamRankBonus` [6, 0]; a draw gives both 3). Under `BonusMinPersonal` (3) personal points, no bonus.
3. **Everyone is placed by final score** in one list. Ties share a place. `ResultText` "`N` points (+6 win)" or "`N` points".

Why this is fair to a good player on the losing side: a typical round should pay an active player 8 to 20 personal points (a size 2 delivery alone is 6, plus growth and assists). A bonus of 6 is a third to a half of that, so a player who carried and stole well for a losing side places above a winner who mostly watched. Check it in the fun test and tune `TeamRankBonus`.

## Controls

`BP_BO_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 700 | Faster than every bale size, so chasers can catch carriers |
| `bCanJump` | off | Keeps the bump and the relay the only moves; a jumping carrier would dodge every steal |
| `bCanBoost` | on, "BOOST" | Steal and relay. Refused for the carrier by per-ball boost mode |
| `BoostPower` | 3.0 | Default (1470) |
| `bCanDraft`, `bSlopeSpeed` | off | Flat field |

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
  |          |door y -850..-250   x -800         x +800  door|      |
  fence y -1300 ------------------------------------------------------
```

- **Field:** flat, mown, from x -1900 to +1900 (the barn fronts) and y -1300 to +1300 (fences with invisible Pawn-only walls).
- **Barns:** front walls along x +/-1900, each 2000 wide (y -1000 to +1000).
  - Two doors per barn, 600 wide (y +250 to +850 and -850 to -250), 350 tall, with a 500 pillar of wall between them.
  - Each barn is 400 deep inside, with a straw floor and a solid back wall.
  - Scoring is the carrier's centre crossing the front wall line inside a door's span.
  - The barns are solid apart from the doors. A team colour band and the team glyph are painted over the doors; the barn belongs to the team that defends it.
- **Spots:** the centre spot (a straw circle, radius 300) and two kick-off spots at x +/-800 on the centre line.
- **Haystacks:** four, 300 square and 200 tall, at (+/-900, +/-750). They break up the straight runs between the doors and give carriers something to circle while growing.
- **Spawn markers:** 12, `Team` set, 92 above the floor. ORANGE's six in its own half at x -1500 and -1100 on y -800, 0 and +800; BLUE's mirrored.
- **Distances:** centre to a door is about 1950, so 3 s for a size 1 carrier unopposed. Growing to size 3 needs 3500 rolled, about 6.5 s of running: the greed is visible to everyone.
- **Large field** (9 to 12 players, tagged `Extension`; the small barns and fences `NoExtension`):
  - x -2500 to +2500, y -1600 to +1600;
  - barns at x +/-2500, doors at y +/-(300 to 900);
  - six haystacks; kick-off spots at x +/-1000.
- **Colour language:** pale mown stripes (safe), the loose bale glowing gold on its spot (score), barn doors outlined in team colours (goals).
- **Scenery** past the fences: a marquee, bunting on poles, pumpkins, a scarecrow, a tractor and orchard trees. Keep anything over 6 m tall at least 2500 from the centre for the intro sweep.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_BaleOut_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Teams and Timer) | Tune variables; `bTeams` on, `TeamCount` 2, `BotClass` `BP_BO_Bot`; `BaleTick` (0.05 s: grabs, growth, steals, relays, deliveries, all by distance), `GiveBale(Ball, Size, Progress)`, `DropBale(Spot)`, `Deliver(Ball, Team)`, `StartOvertime`; overrides `FinishMinigame` to start the last bale instead when one is carried and overtime hasn't run (then calls the parent when it ends), and `ResetArena`; game-state class `BP_BO_GS`, controller `BP_BO_PC`, pawn `BP_BO_Ball` |
| `BP_BO_GS` | `BP_Minigame_GS` | Replicated: `Carriers` (per bale: the carrying ball, or none), `bOvertime`, `OvertimeEnds` |
| `BP_BO_PC` | `BP_Minigame_PC` | Movement defaults; per-side how-to card; creates `WBP_BO_HUD` when play starts (`AddToPlayerScreen`) |
| `BP_BO_Ball` | `BP_Character` | Replicated `BaleSize` (0 to 3) and `BaleProgress`. Every machine applies `SizeScale` as actor scale, shows `SM_Farm_Bale_<size>` round the ball with its `Tint` twine in the player's main colour, and hides the ball's pattern under it (the hat stays on top). The carrier's top speed and refused boost go through `SetSpeedScale` and `SetBoostMode` (bots: `BotTopSpeed`) |
| `BP_BO_Bale` | Actor, replicated | The loose bale: `Spot`, `DropTime` (expose on spawn). Every machine drops it from 600 up over 0.4 s from `DropTime`; the host only allows a grab after it lands |
| `BP_BO_Bot` | `BP_BO_Ball` | AI filler with no controller. Host only, in `BotTick` (0.1 s): loose bale, go to it; carrying, head for the less guarded rival door, swerving from rivals within 400, and grow to size 2 first if no rival is within 800; a team-mate carrying, run 300 ahead and to the side and body-check the nearest chaser; a rival carrying, chase where the carrier will be (Pins vs Balls' lesson) and boost when within 300. Speed 620 x (0.7 + 0.3 x `BotSkill`) |
| `WBP_BO_HUD` | UserWidget | See UI |
| `DA_MG_BaleOut` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12, `TeamSetup` 1 |

Shared pieces this game uses (see the [playbook](README.md#shared-pieces)); build any that don't exist yet as the playbook describes:

- **Team support** (Shunt!): the split, rings, team bar, Teams module, bots, title and playlist rule. Required: don't start without it.
- **Steal helper** `BP_MGModule_Steal` (Red Rag Rodeo; see [its spec](red-rag-rodeo.md#shared-piece-steal-helper-bp_mgmodule_steal)): judged by distance on the host. Here `SetTargets` lists the carriers; `BPI_StealRules.CanSteal` refuses team-mates (their boost is the relay, handled in `BaleTick`) and thieves inside `StealBackLock`; `StealRange` returns the carrier's capsule radius + 40; `OnSteal` moves the bale down a size and pays `StealPoints`.
- **Per-ball speed scale and boost mode** (Red Rag Rodeo): `SetSpeedScale` and `SetBoostMode` for the carrier's `SizeSpeed` and refused boost. Both set `TrustUntil` themselves.
- **Telegraph kit** (High and Dry): the shadow and shrinking ring where the next bale drops.
- **Head-count scaling** (High and Dry): `PlayersAtStart` for the second bale and the large field.
- **Fun log** and **per-player pop** (Lightning Rod).

**Fun log** events: `score`, `lead` (value = team), `grab`, `grow` (value = new size), `steal` (value = size after), `relay`, `deliver` (value = size), `overtime`, `filler`.

## Networking

- The host decides every grab, growth, steal, relay and delivery, by distance in `BaleTick`. Nothing is judged on a client. Read closing speed for steals from before contact (the bounce has already changed the velocities by the time a hit event would fire).
- **Steal and relay launches** go through the shared launch path, so `TrustUntil` covers them.
- **Size changes** alter the capsule and top speed of a predicted ball. Apply `BaleSize` on every machine from the replicated value (actor scale doesn't replicate: Pins vs Balls' lesson), and set `TrustUntil` 0.5 s ahead on the host at every carrier or size change, so the host accepts the client's position while the two catch up. Count corrections at 150 ms across grabs, steals, growth and relays.
- **Speed** is the per-ball `SpeedScale`, applied on the owner and the host from the replicated value (Red Rag Rodeo's piece), never set on the host alone.
- **The delivery line** is a generous zone (the door span, less the carrier's radius), so a carrier the client saw cross the line but the host saw 75 ms short is scored a frame later, not missed. Count disputed deliveries in the script test.
- `Carriers`, `BaleSize` and `TeamScores` replicate; call `ForceNetUpdate` on the ball and game state at every change.

## UI

**Definition:**

- `DisplayName` BALE OUT.
- `Tagline` "Roll the hay".
- `HowToPlay` "Bale it into their barn!" (24 characters).
- `ControlHints`: move, boost.
- `AccentColour` harvest gold (0.95, 0.7, 0.2).
- `Icon`: a round hay bale rolling into a red barn door.

**How-to card, per side** (shared hook on the controller):

- ORANGE: `HowCardTitle` "ORANGE TEAM"; `HowCardText` "Roll it into the BLUE barn!" (27).
- BLUE: `HowCardTitle` "BLUE TEAM"; `HowCardText` "Roll it into the ORANGE barn!" (29).
- The boost row only. Shown in the ready check, the intro and the first 3 s of play.

**HUD (`WBP_BO_HUD`, over the shared HUD and team bar):**

- **Carrier chip**, bottom centre, while you carry:
  - a `WBP_Pill` in your team colour: "SIZE 2 - WORTH 2" with a bar filling toward the next size;
  - the bar flashes and the chip pops 6% when the bale grows.
- **Bale finder:** when no bale is on screen, a bale glyph (`T_UI_BaleGlyph`, drawn by `Tools/action_icons.py`) at the screen edge pointing to it, on the carrier's team colour (gold while loose).
- **Barn arrow:** while you carry, a team-colour arrow on the ground in front of your ball points at the nearer rival door.
- **Relay hint:** when a team-mate carries and you are within 600, a small `WBP_PromptLine` "{boost} INTO THEM TO TAKE IT".
- **Last bale:** "LAST BALE! 8" under the clock, counting down, during overtime.
- **Scoreboard:** the shared team bar (delivered size) and player list (personal points).

**In the world:**

- **Team rings** under every ball, scaled with a carrier's bale.
- **Size badge** over the carrier: a `WBP_Badge` with 1, 2 or 3 in the carrier's team colour. The twine bands on the bale count the size too (one, two or three), so it reads without the badge.
- **Loose bale:** glowing gold ring on the ground under it.
- **Numbers:** "+6" rises over a delivering carrier; "+1" for a steal or growth.

**Per-player pops:**

- For the carrier: "GREW! +1" (gold), "DELIVERED! +6" (team colour), "STOLEN!" (red) when you lose it.
- For a thief: "STEAL! +1" (team colour).
- For a relay: "PASSED!" to the giver, "TAKE IT!" to the taker.
- For assists: "ASSIST +2".

**Shouts** (global only): "ORANGE SCORE 2!" / "BLUE SCORE 3!" at each delivery (held 1 s if another shout went out in the last 0.5 s), and "LAST BALE!" at the horn.

**Camera:** the default follow camera. The camera distance follows the carrier's actor scale, as in Pins vs Balls.

**Results:** the title from `WinnerName`; rows "`N` points (+6 win)" or "`N` points".

## Art

Script `Tools/blender/assets/farm.py` (`-- farm`); import with `Tools/bale_out_import.py`; map with `Tools/bale_out_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Farm_Field` | Mown field 44 x 32 m (past the fences), 1 m thick, stripes along X, straw centre circle radius 3 m and two kick-off circles. Origin at the centre of the top | `Grass` (`MI_Kit_FarmGrass`), `Stripe` (`MI_Kit_FarmGrassStripe`), `Straw` (`MI_Kit_Straw`) | One flat box |
| `SM_Farm_FieldLarge` | 56 x 38 m, kick-off circles at x +/-10 m | Same | One flat box |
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
- the large field, barns and haystacks tagged `Extension`, the small ones `NoExtension`, a `BP_ArenaExtension` with `MinPlayers` 9;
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
| `S_Farm_Horn` | New | A tractor horn 1 s before each new bale drops, and at the horn for "LAST BALE!". It must be heard |
| `S_Farm_Ambience` | New, 20 s loop | Birds, a distant fair |
| `S_Music_Farm`, `S_Music_FarmIntense` | New, 38 s loops | Music; intense from 55 s |
| Bumps, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_farm_audio.py`, modelled on `make_zombie_audio.py`.

## Fun test

**What has to be true** (stage 1):

1. Carriers face a real choice between running now and growing the bale.
2. Relays happen and feel good: team-mates use the boost on each other.
3. The trailing team gets real chances (kick-off, a size 3 run) and sometimes comes back.
4. A good player on the losing side still places well.

**What to measure** (fun log over five rounds with 3 to 4 windows and test players, the host playing by hand on each side in turn):

| Measure | Healthy | Unhealthy |
|---|---|---|
| Deliveries per round | 4 to 8 | Under 3: stealing too easy or barns too far. Over 12: too easy |
| Share of deliveries at size 2 or 3 | 40 to 70% | Under 25%: growing isn't worth it. Over 85%: size 1 is pointless |
| Relays per round (4 v 4) | 2 or more | 0: the relay isn't found or isn't worth it |
| Steals per round | 6 to 15 | Over 25: keep-away chaos, raise `StealSpeed` |
| Losing team delivers at least once | 80% of rounds | Under 60%: a weak side can't do anything |
| Team behind at 50 s goes on to win or draw | 20% of rounds or more | Under 10% |
| Best player on the losing side places in the top half | 50% of rounds or more | Under 30% |
| One player's share of their team's deliveries (3 v 3 or more) | Under 50% | Over 65%: one strong player decides it |
| Longest a ball waits with no bale in play | Under 3 s | Over 3 s |

**Lazy tests:**

- STAND STILL: last, or tied for last, on 0 (under `BonusMinPersonal`, no win bonus).
- WANDER: below anyone trying.
- Holding boost mustn't win: random boosts rarely hit a carrier.
- Parking in your own barn door mustn't win: it scores no personal points, and the second door stays open.
- A carrier circling a haystack forever to grow mustn't be safe: chasers at 700 catch a size 3 carrier at 470.

**Kill criteria:** after two rounds of tuning (`StealSpeed` 250 to 500, `GrowAt` 1000 to 2500 for size 2, `KickOffOffset` 0 to 1200), either the losing team still fails to deliver in over 40% of rounds, or one player makes over 65% of their team's deliveries in most rounds, or the best loser places in the bottom half in most rounds. Then rework (a bigger field with more doors, a slower carrier, or steals that knock the bale loose rather than handing it over) or drop the game.

**Script scenario:** `Tools/mp_test/baleout_round.py`, with 3 windows (2 v 1 plus a bot).

1. In the ready check, check every ball's team and ring on every machine.
2. Roll a client onto the loose bale. Check the client is the carrier, size 1, scaled 1.5, top speed 620, and can't boost, on every machine.
3. Roll the client 1600. Check size 2 on every machine.
4. Boost the host into the client (rivals). Check the steal: the host carries at size 1, was launched clear, can't be stolen from for 2 s, on every machine.
5. Boost a team-mate into the carrier. Check the relay keeps the size.
6. Roll a carrier through a door. Check the team total, the personal points, the pop-out and the new bale on the conceding spot, on every machine.
7. Hold a carrier in the field past 70 s. Check "LAST BALE!", then a delivery in overtime counts and the game ends.
8. Repeat 2, 4 and 5 at 150 ms of lag and count `Server: Error for` lines during grabs, size changes, steals and relays (the pass mark is 0).

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Bale Out to the board with Tools/board.py (status Ready to build, priority Low,
pitch "Roll the hay"). In its body link docs/minigames/bale-out.md and say it must be built after Shunt!'s
team support exists. Don't change any other card.
```

**Stage 1: grey-box and the fun gate**

```
Build the Bale Out grey-box from docs/minigames/bale-out.md, following docs/minigames/README.md (stage 1) and
docs/minigame-framework.md. Build this only after Shunt!'s shared team support exists (split in StageBall,
TeamIndex, team rings, TeamBar, BP_MGModule_Teams, bots, WinnerName, the TeamSetup playlist rule); check
docs/minigame-framework.md and the playbook's shared pieces table, and if it isn't built, stop and tell me.
- Create it with Tools/new_minigame.py ("BaleOut", "BALE OUT", modules ["Score", "Timer"]), then swap Score
  for BP_MGModule_Teams and turn on bTeams with BotClass BP_BO_Bot.
- Use the steal helper, per-ball speed scale and boost mode, telegraph kit and head-count scaling if they
  exist; if not, build them as the playbook describes. Same for the fun log and per-player pop.
- Build the field from engine cubes and existing kit pieces at the sizes in the Arena section (barns as
  boxes with two door gaps, haystacks as cubes), small and large behind BP_ArenaExtension, with invisible
  walls and 24 team spawn markers, from a rerunnable Tools/bale_out_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_BO_GS,
  BP_BO_PC (per-side how-to card), BP_BO_Ball (an engine sphere of radius 30 as the bale, scaled with
  BaleSize), BP_BO_Bale and BP_BO_Bot, including the last-bale overtime through a FinishMinigame override.
- Use only the shared HUD and team bar for now.
- Fill DA_MG_BaleOut (TeamSetup 1) and enable it.
Then run the fun gate: the lazy tests with dev-mode test players, and five rounds with 3 windows (the host on
each side in turn), and report the fun_report numbers against the spec's Fun test table, including the
losing team's deliveries and the best loser's place. Save as you go. Restart the editor before trusting a
play test after editing graphs by script. Don't start art or custom UI.
```

**Stage 2: network**

```
Network-test Bale Out (docs/minigames/bale-out.md, Networking and Fun test sections). Write
Tools/mp_test/baleout_round.py as the spec describes and run it with 3 windows at 0 and 150 ms of lag. Check
every grab, growth, steal, relay, delivery and the last bale from the client side as well as the host, and
count movement corrections during size changes, steals and relays. Fix what fails, then record results and
lessons in the spec and in docs/minigame-framework.md (especially about changing a predicted ball's size).
```

**Stage 3: UI**

```
Design the Bale Out HUD from the UI section of docs/minigames/bale-out.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/Prompts): three options for the carrier chip,
the bale finder and the size badge, shown over a screenshot of the grey-box at 8 balls with the shared team
bar, and stop for me to pick. After I pick: build WBP_BO_HUD from WBP_Pill, WBP_Badge and WBP_PromptLine (no
new texture per colour), draw T_UI_BaleGlyph with Tools/action_icons.py, and add the barn arrow, pops and
numbers. Check it by screenshot on host and client, on each team, while carrying and while chasing.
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
- [ ] Shunt!'s team support confirmed built
- [ ] Created with `new_minigame`; Teams module in place of Score; definition registered and enabled
- [ ] Grey-box playable; steal helper, per-ball speed and telegraph kit in place
- [ ] Fun gate passed (numbers recorded below, including the losing team's deliveries)
- [ ] Returns a full finishing order; works in free play, showdown and board game
- [ ] Network test with clients at 150 ms, no corrections from size changes, steals or relays
- [ ] HUD mock-up picked; HUD, bale finder, size badge and pops built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should a steal hand the bale over (as specced) or knock it loose for anyone to grab? Loose bales mean more scrambles and fewer one-on-one chases.
- Does growing the capsule with the bale cause corrections that `TrustUntil` can't cover? If so, keep the capsule at 25 and grow only the mesh, with a larger steal range instead.
- Is the kick-off edge enough of a comeback, or does the trailing team need a second door that only opens for them? (That would be a visible rule, not a hidden handicap.)
- With two bales at 9 to 12, does each team split up, or does everyone chase one?

## Playtest notes

None yet.
