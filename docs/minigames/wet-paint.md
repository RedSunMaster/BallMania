# Wet Paint

**Status:** spec only, written 20 December 2026, rules rewritten 25 December 2026 ([why](#scoring-25-december-2026)). Not built, grey-boxed or played. Every number is a starting point to tune by playing. From [minigame-ideas.md](../minigame-ideas.md#19-wet-paint), whose version is older; build with the [playbook](README.md).

## At a glance

| | |
|---|---|
| Pitch | Everybody is invisible: follow the wet footprints, and boost into whoever is making them |
| Three words | Splat the unseen |
| Format | Free-for-all, everybody hunts and is hunted, nobody goes out |
| Length | 75 s |
| Players | 2 to 12 (best 3 to 8) |
| Cost | M. Hides every other ball on each player's screen; uses the boosted touch from Red Rag Rodeo |
| Modules | Score (`Unit` "points"), Timer (`Duration` 75) |
| Folder | `Content/BallMania/Minigames/WetPaint` |
| Theme | An art studio in afternoon light: pale floorboards, easels, plaster busts, paint tins, a big sink, skylights |

## Rules

1. Balls start round the studio walls (12 `BP_MinigameSpawn` markers), all visible until GO.
2. **Everybody vanishes at GO.** From then on nobody sees any other ball, hat, face, name or dust. You see yourself as a see-through ghost.
3. **Wet footprints.** Every ball that is rolling on the ground leaves a print every `PrintEvery` (0.4 s), pointing the way it is going.
   - A print lasts `PrintLife`: 3 s, or 2 s from 7 players so trails don't pile up.
   - All rivals' prints are the same varnish blue. Your own are faint white.
   - **Jumping leaves a gap,** then a print where you land.
   - **Standing still grows a puddle:** after 1 s under `StillSpeed` (80), a puddle spreads under you, up to `PuddleMax` (220) across.
4. **Splat.** For `SplatWindow` (0.8 s) after your boost starts, coming within `SplatRange` of a rival splats it: **1 point**. `SplatRange` is 90 between centres with up to 6 players, and 70 from 7.
   - One boost can splat more than one rival, but each only once.
   - An ordinary bump scores nothing, but makes a splash everybody can see.
   - If two balls splat each other at the same time, both score.
5. **Splatted.** You are thrown clear (`SplatOut` 700, `SplatUp` 350) and covered in paint. You lose no points.
   - For `PaintedTime` (2 s) everybody sees you. You can't boost and can't be splatted.
   - Then you vanish, and for `FreshTime` (1 s) more you still can't be splatted and leave no prints. So nobody can wait beside you for the paint to dry.
6. **Boosting shows you.** From the press, everybody sees your ball. Hit somebody and you vanish again at once. Hit nobody and you stay in view for `MissShow` (2 s) from the press. Touching a ball that is still safe counts as hitting nobody. The boost cooldown is 3 s.
7. **No farming.** With 3 or more players, a ball can't score off the same rival again for `SameRivalWait` (6 s). The splat still paints that rival, and still hides the attacker. With 2 players this is off.
8. **Gold footprints.** The leader's prints are gold and last 5 s (`GoldLife`), its landing prints are 160 across (`GoldLanding`), and splatting it pays **2** (`LeaderPay`).
   - Tied leaders are all gold. Nobody is gold on 0 points.
   - It is a colour on the floor, never a marker over the ball. On its own screen the leader's prints are faint gold instead of faint white.
9. **The last 20 s: "WETTER PAINT!"** After a 2 s chime, every new print lasts 2 s longer (`WetterBonus`), gold ones too. Everybody gets easier to find. Splats still pay the same.
10. **The end.** At 75 s everybody reappears, then the results come up.
11. **Nobody leaves the studio.** Invisible Pawn-only walls, 800 high, inside the walls. There is no fall zone.

### Scoring, 25 December 2026

In the first version one ball held a pot of varnish that made it invisible and paid a point a second, and the others boosted into it to steal the pot. That was [Red Rag Rodeo](red-rag-rodeo.md) with the holder hidden, and Richard found those steals hard even when he could see the holder. Hiding paid steadily, and with 6 players one had the fun while five looked at the floor. The replacements were compared on paper only:

| Option | Verdict |
|---|---|
| **Everybody's invisible** | **Chosen.** Everybody hunts and is hunted from the first second, only hits pay, and nothing else here plays like it |
| Hidden holder (the first version) | A harder Red Rag Rodeo, with most players hunting one ball they can't see |
| Last one unseen (a splat puts you out) | Tense, but last ball standing again, and the best plan is to creep and never attack |
| Cover the floor in your colour | Players paint separate corners and rarely meet; 12 colours are hard to tell apart |
| Take turns to hide | With 12 players each hides for about 6 s and waits the rest |

Several limits came out of the comparison: the safe second after the paint dries and the 6 s wait stop two balls farming each other; the longer show after a miss and the 70 reach in a crowd stop blind boosting; the longer gold trail stops a leader hiding.

## Round timeline

| Time | What happens |
|---|---|
| Intro | The sweep passes the easels and the sink, then settles over the open floor with every ball in view |
| GO | Everybody vanishes. The first prints appear |
| 0 to 53 s | Hunts: trails, jumps, puddles, splashes, missed boosts, painted balls running for cover. Gold footprints from the first splat |
| 53 s | A chime: the warning |
| 55 s (20 s left) | "WETTER PAINT!" Prints last 2 s longer; the music turns intense |
| 72 to 75 s | The last three seconds tick aloud |
| 75 s | Everybody reappears; results by score |

## Tuning

All on `BP_MG_WetPaint_GM`, category `Tune`. Change the defaults, not the graph. The print values are copied to `BP_WP_GS` at the start, because every machine draws the prints.

| Variable | Default | Raise it to | Lower it to |
|---|---|---|---|
| `SplatWindow` | 0.8 s | Easier splats | Demand better timing |
| `SplatRange` (up to 6, from 7 players) | 90, 70 | Easier splats, more lucky ones | Demand a read |
| `SplatPay`, `LeaderPay` | 1, 2 | Pull hunters onto the leader (`LeaderPay`) | 1 and 1 makes every target equal |
| `PrintEvery` | 0.4 s | Sparser trails | Denser trails |
| `PrintLife` (up to 6, from 7 players) | 3 s, 2 s | Easier to follow | Harder to follow |
| `GoldLife`, `GoldLanding` | 5 s, 160 | Make the leader easier to hunt | Harder |
| `WetterAtLeft`, `WetterBonus` | 20 s, 2 s | A longer or busier ending | |
| `StillSpeed`, `PuddleMax` | 80, 220 | Punish creeping and standing still more | Less |
| `PaintedTime`, `FreshTime` | 2 s, 1 s | A splatted ball stays out of it longer | Back in the hunt sooner |
| `MissShow` | 2 s | Punish blind boosts more | Less |
| `SameRivalWait` | 6 s | Force hunters to change target | Let duels run on |
| `SplatOut`, `SplatUp` | 700, 350 | Throw a splatted ball further | Less far |
| `BumpSplash` | 160 | Make a bump easier to spot | Harder |

If fewer than about one boost in five lands, make prints last longer first, then widen `SplatRange`.

## Player counts

Read from `PlayersAtStart` (the head-count scaling piece). There are no AI balls: hunting a trail is only fun against a person.

| Players | Studio | Print life | `SplatRange` | Notes |
|---|---|---|---|---|
| 2 | Small (2000 x 1600) | 3 s | 90 | A duel of reading trails, with both hunting at once. `SameRivalWait` is off. The leader is worth 2, so a one-splat lead is never safe |
| 3 to 6 | Small | 3 s | 90 | Hunting one trail puts you on somebody else's screen |
| 7 to 12 | Large (3200 x 2400) | 2 s | 70 | Many trails at once. Check the floor is still readable at 12 |

## Finishing order

The Score module ranks by total. Ties go to the shared dice roll-off ([framework](../minigame-framework.md#tie-break-dice-roll-off)). `ResultText` is "`N` points".

## Controls

`BP_WP_PC` (child of `BP_Minigame_PC`), class defaults:

| Property | Value | Why |
|---|---|---|
| `maxRollSpeed` | 600 | The same for everybody |
| `JumpZ` | 600 | A hop of about 180 and about 0.9 s in the air: a gap of about 5 m in the trail |
| `bCanBoost` | on, "BOOST" | The only way to splat, and it gives you away |
| `BoostPower` | 3.0 | About 1260 |
| `BoostCooldown` | 3.0 | A miss should cost something |
| `bCanDraft`, `bSlopeSpeed` | off | |

`BumpScale` on the game mode: 1.0.

**Every state against every button:**

| State | Seen by others | Move | Jump | Boost | Can be splatted |
|---|---|---|---|---|---|
| Frozen (before GO) | Yes | No | No | No (shared rule) | No |
| Hidden | No, only its prints | Yes | Yes: a gap in the trail | Yes | Yes |
| Boosting | Yes, until it hits or for 2 s | Yes | Yes | No (cooldown) | Yes |
| Painted (2 s) | Yes | Yes | Yes | No (boost mode 1) | No |
| Fresh (the next 1 s) | No, and no prints | Yes | Yes | Yes, and it shows the ball as usual | No |

Check each row with a test player and from a client, while turning, reversing and with nothing held.

## Arena

Units are cm, relative to the studio floor (`FloorZ`; put it at z 2000 like the template). `ArenaCentre` is the middle of the floor. `ViewScale` 1.1 (1.4 with the large studio).

```
            top view, large studio 3200 x 2400 (small 2000 x 1600 inside it)
   +-------------------------[ SINK ]----------------------------+
   |  easel        tins                  easel          bust      |
   |        +----------------------------------------+            |
   |  bust  |  easel         bust        tins        |   easel   |
   |        |                                         |           |
   |        |  tins                          easel    |   tins    |
   |        |            open floor                   |           |
   |  easel |  bust          easel           tins     |   bust    |
   |        +----------------------------------------+            |
   |  tins          easel                 bust            easel   |
   +--------------------------------------------------------------+
      dashed inner box = canvas-flat screens 140 high (NoExtension)
```

- **Floor:** a floorboard slab 3600 x 2800 with dried paint spots kept muted and few, so fresh prints read.
- **Small studio:** 2000 x 1600, fenced by a ring of canvas flats on stands, 140 high (`SM_Studio_Flat`, tag `NoExtension`), with invisible walls on their inner face (`NoExtensionWall`). `BP_ArenaExtension` with `MinPlayers` 7 opens the large studio (3200 x 2400), walled at its edge (`ExtensionWall`). About 320 m² small, 770 m² large.
- **Sink:** a china basin against the middle of the north wall, outside the play walls. Scenery only, and visible over the flats from the small studio.
- **Props** (things to circle and to break up a trail, never a wall to sit behind for long):
  - easels: footprint 100 x 80, 240 high (block view);
  - plaster busts on stands: 60 x 60, 150 high;
  - paint tin stacks: 80 x 80, 50 high (hop over).
  - Small: 3 easels, 2 busts, 3 tin stacks. Large: 9 easels, 6 busts, 6 tin stacks. Keep the middle 600 x 600 clear.
- **Spawn markers:** 12, round the walls, 92 above the floor.
- **Trail check:** at 600 a ball covers 240 between prints, so 3 s of life leaves about seven prints over 18 m, and 2 s about five over 12 m. The small studio's diagonal is 25.6 m, so a trail always points somewhere useful. Re-measure after tuning.
- **Colour language:** pale floor; prints in bright, glowing varnish blue, or gold for the ball worth 2.

## Blueprints

| Asset | Parent | Holds |
|---|---|---|
| `BP_MG_WetPaint_GM` | `BP_Minigame_GM` (from `new_minigame`, modules Score and Timer) | Tune variables; `OfferSplat(Attacker, Victim, TouchTime)` (checks and pays), `StateTick` (0.05 s: who is showing, painted, fresh), `LastSplat` (attacker and victim to time, for `SameRivalWait`), `OnBump` override (the splash), `WetterPaint`, `RevealAll` (before finishing), `ResetArena`; game-state class `BP_WP_GS`, controller `BP_WP_PC`, pawn `BP_WP_Ball` |
| `BP_WP_GS` | `BP_Minigame_GS` | Replicated: `LeaderIds` (player states on the top score, empty at 0), `bVanished` (on at GO, off at the end), `bWetter`, and the print values. `bHideCount` on |
| `BP_WP_PC` | `BP_Minigame_PC` | Movement defaults; `PrintTick` (local: lays every ball's prints on this machine); `SplatTick` (local: watches for touches during its own boost), `Server_Splat(Victim, TouchTime)` (Run on Server, reliable); `bUseHudFrame` and `FeedHud` |
| `BP_WP_Ball` | `BP_Character` | Replicated: `ShowUntil`, `PaintedUntil`, `SafeUntil` (server times). RepNotifies and the ball's tick call `ApplyHidden`. Components: `GhostMesh` (the ball mesh with `M_BoostGhost`, on its owner's machine only), `Coat` (the paint) |
| `BP_WP_Print` | Actor, local only, pooled | `Born`, `Life`, `Kind` (rival, own, leader), `Size`. A flat mesh with a dynamic material instance: it fades to the floor colour and shrinks over its last second, from the server clock |
| `DA_MG_WetPaint` | `BP_MinigameDefinition` | See UI; `MinPlayers` 2, `MaxPlayers` 12 |

**Hiding, on each machine.** `ApplyHidden` runs on every machine for every ball. A ball shows if the round hasn't vanished yet, or `ShowUntil` or `PaintedUntil` is still ahead.

- **Somebody else's ball, hidden:** hide the ball mesh, hat, face, face extras, floating name, shadow, boost trail, rolling dust, jump and landing puffs, wind streaks, speed lines and the bump arc. Set its rolling sound to 0.35 volume.
- **Showing again:** the reverse, fading the ball in over 0.3 s.
- **Your own ball:** draw `GhostMesh` instead of the ball while you are hidden, and the solid ball while others can see you. So your own screen always tells you the truth.
- **Heads:** faces follow the camera and watch things tagged `FaceWatch`. Never tag a ball here, and turn off any watching of other balls, or a painted ball's head would turn toward a hidden one.
- Check nothing else draws a hidden ball: a new cosmetic, an edge arrow, or a marker the HUD adds for every ball.

**Prints.** Each machine lays the prints itself from where it sees each ball, visible or not, so there is no list of prints to send. The game state says who leads and whether the paint is wetter. A print keeps the colour it was laid with. A machine that joins late sees only prints laid after it joined.

The shared pieces needed here (see the [playbook](README.md#shared-pieces)):

- **Boosted touch** ([Red Rag Rodeo](red-rag-rodeo.md#boost-steals-count-at-the-touch-24-december-2026-tested-by-script-only)): the same idea, seen by the attacker's machine and checked by the host, but by distance instead of a real hit.
- **Boost mode** (`SetBoostMode`, from Red Rag Rodeo): mode 1 refuses the boost while painted.
- **Head-count scaling** (High and Dry): `PlayersAtStart` sets the studio, the print life and the reach.
- **Fun log.** Events: `score`, `lead`, `boost`, `splat` (value = points, 0 for a repeat inside the 6 s), `miss`, `puddle`, `bump`.

## Networking

- **The attacker's machine sees the splat; the host decides it.** The prints a player follows are drawn from where that machine sees the balls, so the touch has to be judged there too: what you see is what is judged.
  - `SplatTick` checks the distance between its own ball and every other during its own boost window, and sends `Server_Splat` with the time.
  - The host accepts it if the attacker's boost really was running then, the victim wasn't safe, and the victim was within `SplatRange` + 80 of the attacker's place at some moment in the last 0.5 s.
- **Two balls splatting each other:** if the second claim reaches the host within 0.35 s of the first, and its touch was inside that ball's own boost window, both score. Being painted by the first claim doesn't cancel the second.
- **The throw** goes through `LaunchCharacter_Multicast`, the shared launch hand-off ([networking](../unreal/networking.md#movement-and-bouncing)). A splat is often a bump as well: if the bump referee has already launched the pair, don't launch the victim a second time.
- **What a player sees:** your own hit shows a small splash at once. The paint, the points and your vanishing come from the host.
- `ShowUntil` is set by the host when the boost arrives. The booster's own ball turns solid at the press.
- Hidden balls' positions still replicate to everybody. They have to, for bumps and prints. A cheat could read them; that is accepted for a party game.
- Prints are local actors: about 80 at once in the small studio and about 130 in the large one at the end. Pool them.
- Call `ForceNetUpdate` on a ball when its times change.

## UI

**Definition:**

- `DisplayName` WET PAINT.
- `Tagline` "Splat the unseen".
- `WinRule` "Most points wins".
- `HowToPlay`, three lines: "Balls vanish. Follow their wet footprints." / "Boost into a hidden ball to splat it." / "Gold footprints? The leader is worth 2."
- `Controls`: Move, Jump, Boost.
- `AccentColour` varnish blue (0.1, 0.5, 0.95).
- `Icon`: a trail of three wet prints ending in a splat.

**HUD:** the shared [HUD frame](../minigame-framework.md#hud-frame) (`bUseHudFrame`, filled in `FeedHud`). No widget of this game's own.

- **Status**, bottom right, your own state: "HIDDEN" (blue), "YOU'RE SHOWING!" (pink), "PAINTED! SAFE" (white), then "SAFE" for the last second.
- **Held alert:** "MAKING A PUDDLE!" in pink, urgent, while you stand still. **The most important element here:** standing still must never give you away without a warning.
- **Row note:** "x2" on the leaders' rows.
- **Feed:** "TEAL SPLATTED RED".
- **Alerts:** "SPLAT!" for the attacker, "SPLATTED!" for the victim. "+1" and "+2" come by themselves. A repeat inside the 6 s says "TOO SOON: +0".

**In the world:**

- **Prints:** one shape, pointing the way the ball was going. Blue for rivals, gold for the leader, faint white for your own.
- **Your own ghost:** `M_BoostGhost`, see-through with a bright rim. It turns solid while others can see you.
- **Painted ball:** dripping varnish over its top half, its own colour below, and its name showing.
- **Fresh ball:** its ghost flashes white at 6 Hz on its own screen only.
- **Bump splash:** 160 across, seen by everybody.

**Shouts** (global only): "WETTER PAINT!" at 20 s left.

**Camera:** the default follow camera.

**Results:** "`N` points".

## Art

Script `Tools/blender/assets/studio.py`; import with `Tools/studio_import.py`; map with `Tools/wetpaint_build.py`.

| Mesh | Size and origin | Slots and materials | Collision |
|---|---|---|---|
| `SM_Studio_Floor` | Floorboard slab 36 x 28 m, 0.5 m thick, a few muted dried paint spots. Origin at the centre of the top | `Boards` (`MI_Kit_StudioFloor`), `Seams` (`MI_Kit_StudioFloorDark`), `Dried` (`MI_Kit_StudioDried`) | One flat box |
| `SM_Studio_Wall` | 6 m wall panel, 5 m high, with a window and skirting (a second mesh `SM_Studio_WallPlain`). Origin at the foot centre | `Wall` (`MI_Kit_StudioWall`), `Frame` (`MI_Kit_DockWoodLight`), `Glass` (`MI_Kit_Glass`) | None (invisible walls block) |
| `SM_Studio_Skylight` | 4 x 4 m roof light, scenery overhead with an open middle so the intro sweep passes. Origin at the centre | `Frame`, `Glass` | None |
| `SM_Studio_Flat` | Canvas flat on a stand, 4 m wide, 1.4 m high, along Y. Origin at the foot centre | `Canvas` (`MI_Kit_StudioCanvas`), `Frame` | None (invisible walls block) |
| `SM_Studio_Easel` | Easel with a painting, 2.4 m high, footprint 1.0 x 0.8 m. Origin at the foot centre | `Frame`, `Canvas`, `Paint` (`MI_Kit_StudioDried`) | Box over the legs' footprint, 1.8 m high |
| `SM_Studio_Bust` | Plaster bust on a square stand, 0.6 x 0.6 m, 1.5 m high. Origin at the foot centre | `Plaster` (`MI_Kit_Sugar`) | Box |
| `SM_Studio_Tins` | Stack of three paint tins with drips, 0.8 x 0.8 m, 0.5 m high. Origin at the foot centre | `Tin` (`MI_Kit_Silver`), `Drip` (`MI_Kit_StudioDried`) | Box |
| `SM_Studio_Sink` | China basin 3 x 2 m on a tiled stand, 0.9 m high, with a tap and paint stains. Scenery outside the play walls. Origin at the foot, centre of the back | `China` (`MI_Kit_China`), `Tap` (`MI_Kit_Silver`), `Paint` (`MI_Kit_StudioDried`) | None |
| `SM_Studio_Print` | Flat wet footprint 0.8 m long: a fat blob with a tail of drops that shows the direction, one-sided (`Mesh.one_sided`), 1 cm above the floor. Points along +X. Origin at the centre of the bottom | `Tint` (dynamic instance: varnish blue, gold or white) | None |
| `SM_Studio_Splat` | Flat splat 1 m across (scaled to size) with irregular edges and two satellite drops, one-sided, 1 cm above the floor. For puddles, landings, bumps and hits. Origin at the centre of the bottom | `Tint` | None |
| `SM_Studio_Coat` | A coat of varnish over the top half of a ball, 0.52 m across, with five drips. Origin at the ball's centre | `Tint` | None |

The ghost uses the ball's own mesh with `M_BoostGhost`; nothing new is modelled for it.

**New materials** (instances of `M_Kit_Master`; none of these names exists yet; check again before creating, and don't reuse the existing `MI_Kit_Paint`):

| Material | Colour | Other settings |
|---|---|---|
| `MI_Kit_StudioFloor` | Pale ash boards (0.86, 0.82, 0.76) | `Variation` 0.08, `VariationScale` 500 |
| `MI_Kit_StudioFloorDark` | Seams (0.6, 0.55, 0.48) | |
| `MI_Kit_StudioDried` | Muted dried paint (0.72, 0.64, 0.62) | `Variation` 0.3, `VariationScale` 120 (patches of hue) |
| `MI_Kit_StudioWall` | Warm white plaster (0.92, 0.9, 0.84) | |
| `MI_Kit_StudioCanvas` | Canvas (0.97, 0.95, 0.9) | |
| `MI_Kit_StudioVarnish` | Varnish blue (0.1, 0.5, 0.95) | Emissive strength 0.8 |
| `MI_Kit_StudioVarnishGold` | Gold (1.0, 0.65, 0.05) | Emissive strength 0.8. Must read as gold, not as sunlight on the boards |
| `MI_Kit_StudioOwnPrint` | White (1.0, 1.0, 1.0) | Faint. If it is lost on the pale boards, give it a thin grey edge |

**Map** (`Tools/wetpaint_build.py`, safe to rerun):

- floor, walls with windows, skylights, the canvas-flat fence and invisible walls with extension tags, a `BP_ArenaExtension` with `MinPlayers` 7;
- the sink, easels, busts and tins as laid out above;
- 12 spawn markers round the walls;
- warm afternoon sun through the windows in long shafts, soft sky light from the skylights.

Add a `Gallery/Studio` group to `KitGallery`, with a trail of prints in each colour ending in a splat.

## Sound

| Sound | Source | Use |
|---|---|---|
| `S_WP_Squelch` | New, short, three variants by pitch | Each print, played there by every machine, quiet and short range (about 10 m). **A clue for hunters; it must be heard and tuned so it helps without giving a ball away from across the room** |
| `S_WP_Vanish` | New | GO, and a ball vanishing again: a shimmer and a soft pop |
| `S_WP_Splat` | New | A splat: a fat wet slap and a rising sparkle |
| `S_WP_Reveal` | New | Two hidden balls bumping: a smaller splash |
| `S_WP_Chime` | New | The warning at 22 s left: a rising three-note chime. **It must be heard** |
| `S_WP_Puddle` | New, 1 s loop | A drip under a still ball, for its own player only, getting faster as the puddle grows |
| `S_Music_Studio`, `S_Music_StudioIntense` | New, 38 s loops | Music; intense from 20 s left |
| Bumps, jump, boost, countdown, win | Existing (`S_Hit_Soft`, `S_Hit_Hard`, `S_Jump`, `S_Boost`, `S_Countdown_Tick`, `S_Countdown_Go`, `S_Win`) | |

Synthesise with `Tools/audio/make_studio_audio.py`, modelled on `make_zombie_audio.py`.

## What to check

Richard plays for feel and balance. The build only has to show that it works.

**When playing, look for:**

1. Can you follow a trail and hit the ball making it, or are most splats luck?
2. Does boosting blindly into a crowd do as well as following a trail? It must not: following should land about twice as often.
3. Can a leader hide by hopping about and never boosting?
4. Does being splatted feel funny, and do you get back into it quickly?
5. With many balls, is the floor still readable? Can you see your own faint prints on the pale boards?

**Script:** `Tools/mp_test/wetpaint_round.py`, host and one client.

1. Start the round. On each window the other ball, its hat, face and name are gone, and its own ball is a ghost. Take a screenshot of both.
2. Roll the client for 5 s. The host's window shows its prints about 240 apart, pointing the way it went.
3. Stand the client still for 3 s. A puddle grows on the host's window.
4. Boost the client into the host. The host is painted on both windows and the client scores 1. The client vanishes again at once.
5. Boost the client into nothing. It stays in view for 2 s on the host's window.
6. Boost at the host while it is painted, and again in the second after it vanishes. Nothing scores.
7. The leader's prints are gold on both windows, and splatting it pays 2.
8. Play the round out: both balls reappear before the results, both windows agree, and a second round starts clean.

`SameRivalWait` needs three players: check it with a third window once.

## Prompts

Paste one per session, in order. Each assumes the editor is open and not playing.

**Stage 0: ticket**

```
Add a Minigame ticket for Wet Paint to the board with Tools/board.py (status Ready to build, priority Medium,
pitch "Splat the unseen"). In its body link docs/minigames/wet-paint.md. Don't change any other card.
```

**Stage 1: grey-box**

```
Build the Wet Paint grey-box from docs/minigames/wet-paint.md, following docs/minigames/README.md (stage 1)
and docs/minigame-framework.md.
- Create the game with Tools/new_minigame.py ("WetPaint", "WET PAINT", modules ["Score", "Timer"]) and set the
  Timer to 75.
- Build the studio from engine cubes and cylinders and existing kit pieces at the sizes in the Arena section
  (both studios, canvas-flat fence, invisible walls with extension tags, easels, busts, tins, spawn markers),
  from a rerunnable Tools/wetpaint_build.py.
- Write every rule in the Rules section with the Tune variables as game mode defaults, plus BP_WP_GS,
  BP_WP_PC, BP_WP_Ball (with ApplyHidden and the GhostMesh) and BP_WP_Print (flat engine shapes for now).
- Before anything else in play, check the hiding: with a host and one client, screenshot that each window shows
  its own ghost and nothing at all of the other ball, hat, face, name, trail and dust included.
- Launch only through LaunchCharacter_Multicast. Judge splats on the attacker's machine and check them on the
  host, as the Networking section says.
- Use the shared HUD frame, with the status line and the puddle warning.
- Fill DA_MG_WetPaint and enable it.
Then run the lazy tests in docs/minigames/README.md with dev-mode test players and play one full round with a
client. Report what you saw against the spec's What to check list. Save as you go. Restart the editor before
trusting a play test after editing graphs by script. Don't start art.
```

**Stage 2: network**

```
Network-test Wet Paint (docs/minigames/wet-paint.md, Networking and What to check sections). Write
Tools/mp_test/wetpaint_round.py as the spec describes and run it with a host and one client, once at 0 and once
at 150 ms of lag. Check every splat, miss, print, puddle and the hiding from the client side as well as the
host. Fix what fails, then record results and lessons in the spec and in docs/minigame-framework.md.
```

**Stage 3: UI**

```
Design the Wet Paint prints and states from the UI section of docs/minigames/wet-paint.md and the UI style in
docs/unreal/conventions-and-resources.md. First make an HTML mock-up with the real font
(Imports/UI/LilitaOne-Regular.ttf) and prompt icons (Imports/UI/PromptsKenney): three options for the print
shape and its three colours, and for the "you're showing" and puddle warnings in the shared HUD frame, shown
over grey-box screenshots at 6 balls, and stop for me to pick.
After I pick: build them, filling the frame from FeedHud (no widget of this game's own). Check it by screenshot
on host and client, hidden, showing, painted and leading.
```

**Stage 4: art**

```
Make the Wet Paint art from the Art section of docs/minigames/wet-paint.md, following docs/art-kit.md. Write
Tools/blender/assets/studio.py (kit_lib helpers, TUNE values at the top, seeded, coarse facets, collision as
listed, prints and splats one-sided), build it with build_kit.py, import with a new Tools/studio_import.py (Nanite off,
materials from manifest.json, create the listed MI_Kit_ instances after checking the names are free), and add
a Gallery/Studio group to KitGallery. Show me captures of each piece in the lit gallery, and a trail of
prints in each colour on the floor, before placing them.
After I approve, switch Tools/wetpaint_build.py from grey-box to the real pieces, set the sun shafts and
lighting, check fresh prints still read against the floor at 12 balls, and check the intro sweep has open sky
through the skylights with captures along its path.
```

**Stage 5: sound**

```
Make the Wet Paint sounds from the Sound section of docs/minigames/wet-paint.md with a new
Tools/audio/make_studio_audio.py modelled on make_zombie_audio.py (loops without clicks), import them, and
wire them: the squelch at each print with a short range, vanish, splat, the bump splash, the chime before the
last 20 s, the puddle drip for that player only and the intense music from 20 s left. Tell me which
ones I need to listen to, and play the squelch at three distances so I can judge its range.
```

**Stage 6: playtest and docs**

```
Wet Paint has been played by hand; my notes are below. Turn each note into a tuning change or a rule change,
explain each in the spec's Playtest notes, apply them, and add what was learned to docs/implementation.md and
docs/minigame-framework.md. Tick the checklist.
<notes>
```

## Checklist

- [ ] Ticket on the board
- [ ] Created with `new_minigame`; definition registered and enabled
- [ ] Playable: hiding, prints, puddles, splats, paint, gold footprints
- [ ] Nothing gives a hidden ball away except its prints, splashes and quiet rolling
- [ ] Returns a finishing order; works in free play, showdown and board game; every ball visible on the results
- [ ] Host and one client agree on a full round
- [ ] HUD frame filled; prints and paint built
- [ ] Art reviewed in the gallery; map rebuilt on real pieces
- [ ] Sounds made and heard by Richard
- [ ] Played by hand with real players
- [ ] Lessons added to the docs

## Open questions

- Should the squelch be heard at all? It may make trails too easy in a quiet room, or too noisy with 12. Decide by ear at stage 5.
- Two hidden balls bouncing off each other may feel odd. Is the splash enough to explain it?
- **Split screen is on hold.** When it comes back, remember that two players on one screen can see each other's ghosts.

## Playtest notes

None yet.
