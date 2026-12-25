# Customise

**25 December 2026, tested by script only (host and up to two clients, no lag):** 24 more colours, 40 in all, and every one of them can be main or trim. The chosen colour is now apart from the player's seat: see [seats and colours](#seats-and-colours-25-december-2026). The twelve chosen boost trails were redrawn so that they show speed: see [trails that show speed](#trails-that-show-speed-25-december-2026). Not hand-played.

**24 December 2026, tested by script only:** 16 more patterns, 27 more hats (13 of them move, and the propeller now spins), and three new kinds of choice: **faces** (16), **face extras** (16) and **boost trails** (12). The menu has six tabs. See [faces, extras, moving hats and trails](#faces-extras-moving-hats-and-trails-24-december-2026). Clicks, right clicks, hovering and the wheel were tested with scripted pointer events on a client. Not hand-played; a real pad is untested.

**Status, 17 December 2026: built, and reworked the same day after Richard's first try** (equip with A / Enter / click, a tick on what's equipped, a clearer cursor, input taken by the menu itself). Tested by script in Play In Editor with one player and with a listen server and one client. Reworked again that day after his second look: a pedestal, a fixed-size card that scrolls instead of growing, round tiles with the cursor ring centred, a big DONE, and every part a shared widget. Then, after his third look: one colour grid where Q sets main and E sets trim, and a grid that fades at its edges and scrolls smoothly with no scrollbar. Keys were tested as real Slate key events (`WidgetExecutor.PressKey`) on all three tabs, including setting a trim with E and scrolling to the 4th row; clicks, the mouse wheel and a real pad are **untested**.

Players change their ball's look at the lobby's customise station: a main colour, a trim colour, a pattern and a hat. The look is kept on their computer and goes with them into every game.

## What the player sees

1. Roll onto the customise station (the lilac arch with a spinning paint palette) and press E (R1).
2. The ball floats up off the island onto a white stone pedestal (a fluted column with a key-pattern band, `SM_Customise_Pedestal`), and the camera follows it into the sky. Everyone else disappears from your screen; nobody else sees you float.
3. A sticker card on the right has six tabs of equal width, each with a picture of what you have on: **COLOUR**, **PATTERN**, **HAT**, **FACE**, **EXTRA** and **BOOST TRAIL** (words would not fit, so the card's title names the open tab). The ball stands on the left, turning slowly. The card is the same size on every tab: the grid shows three rows of four round tiles. A longer list (HAT has 39) shows the next row faded at the bottom edge (and the row above faded at the top once scrolled) and glides to follow the cursor; the mouse wheel scrolls it too. There is no scrollbar and there are no pages.
4. COLOUR is one grid of all 40 colours. **Q** (L2/LT) sets the cursor colour as the **main** colour, **E** (R2/RT) as the **trim**; the MAIN and TRIM chips above the grid show the two current colours with those keys and pop up for a moment when one is set. Clicking a chip says which of the two the next click on a tile sets (24 December 2026: it used to set the last tile the mouse crossed on its way up); right-clicking a tile sets trim, once. The main colour has a green tick badge, the trim a pink one at the other corner. Any colour can be main or trim, except that a colour another player has as main is trim only, and the name line says "TAKEN". Pressing Q or E on another tab goes back to COLOUR.
5. Move the cursor with the arrows, WASD, the d-pad or the left stick (held, it repeats), or by pointing with the mouse. The cursor tile gets a pink ring round it, centred on the item, a pale yellow disc behind it, and grows a little; the ball tries the item on.
6. **Equip** with A (Cross), Enter, Space or a click. On COLOUR that equips the colour the way the ball is trying it on: as main, or as trim after the last press was E, or when it can only be trim. The equipped tile gets a green tick, and the name line says EQUIPPED. Moving away without equipping puts the ball back to what is equipped, and so does putting the cursor on DONE or the mouse on anything that isn't a tile (a tab, a chip, DONE, off the card): `ShowPreview` shows the equipped look while `bOnDone` or `bPointerOffItems` is set, and `Refresh` calls it again when either changes. `OnMouseMove` ignores moves with no cursor delta, because Slate sends a resting cursor a move every frame, which would override pad and key input.
7. Turn the ball by dragging anywhere off the card, or with the right stick. Let go and it keeps turning a moment.
8. Esc, B (Circle), Start or the DONE button closes the menu. DONE is also on the cursor: Down from the bottom row lands on it (a big green `WBP_Button`; it grows and gets the yellow focus rim: `WBP_Button.SetFocused`), Up goes back to the grid, and A or Enter there closes. Pointing at it with the mouse does the same. The ball sinks back down, the camera returns, and the others see your new look.

The hint line at the bottom shows the keys as icons (tabs, move, equip, spin, done) and swaps between keyboard and pad as the player changes device.

## The choices

| Tab | Choices | Notes |
|---|---|---|
| Colour, main | BLUE, RED, GREEN, YELLOW, PURPLE, TEAL, PINK, ORANGE, LIME, NAVY, BROWN, BLACK, CREAM, WHITE, LEMON, SKY, CANDY, MAGENTA, CORAL, CRIMSON, PEACH, CARAMEL, GOLD, SAND, NEON, MINT, SEAFOAM, FOREST, CYAN, COBALT, DENIM, OLIVE, LILAC, VIOLET, PLUM, MAUVE, SILVER, STEEL, GREY, COCOA | Unique: a colour another player has shows faded with TAKEN and can't be picked as main (choosing it sets the trim). The main colour is also the player's name colour, callout and portrait |
| Colour, trim | The same 40 | Anyone can share a trim |
| Pattern | CLASSIC, PLAIN, STRIPES, POLKA DOTS, BEACH BALL, CHECKS, ZIGZAG, STARS, SWIRL, TENNIS, SPOTS, HEARTS, GOOGLY EYES, FLAMES, PAW PRINTS, FOOTBALL, LIGHTNING, WATERMELON, SPIDER WEB, TIGER, INVADERS, MAZE, SPRINKLES, 8-BALL, SKULLS, FISH SCALES, RACER, CAMO | CLASSIC is the old two-tone octant ball and the default. Each tile shows the pattern in your own colours |
| Hat | NO HAT, PARTY HAT, TOP HAT, CAP, CROWN, BEANIE, COWBOY HAT, CHEF HAT, PROPELLER (moves), VIKING, CUPCAKE, DAISY, WIZARD, PIRATE, TRAFFIC CONE, TEAPOT, SOMBRERO, TOADSTOOL, FRIED EGG, BIRD'S NEST, BURGER, PLUNGER, PINEAPPLE, LAMPSHADE, PAPER BOAT, SANDCASTLE, and moving: SLEEPY CAT, BUNNY EARS, HALO, UFO, JACK-IN-BOX, FEZ, JESTER, WINGED HELM, WINDMILL, WOBBLY JELLY, CUCKOO CLOCK, CRAB, WEATHER VANE | Each hat has one part painted in the trim colour |
| Face | NO FACE, CHIPPER, STARRY, KITTY, PUPPY, GOOFBALL, FROGGY, SNOOZY, SMUG, GRUMPY, CYCLOPS, ROBOT, SHARKY, RAG DOLL, VAMPIRE, BONES, 8-BIT | Blinks, and changes with what happens to the ball |
| Extra | NO EXTRA, ROUND SPECS, MOUSTACHE, BANDIT, CLOWN, DEAL WITH IT, GOGGLES, DUCK BILL, SCARF, HEART SHADES, EYEPATCH, BUBBLE PIPE, BIG BEARD, SNORKEL, ELEPHANT, MONOCLE, PARTY BLOWER | Worn with or without a face |
| Boost trail | WIND (as before), SILK RIBBON, STARS, PETALS, COOKIE CRUMBS, BUBBLES, HEARTS, MUSIC, PIXELS, PAPER PLANES, GHOSTS, RAINBOW, PUFFS | In the trim colour, or the ball's own when the trim is pale |

The default look is your free colour, CREAM trim, CLASSIC, no hat, no face, no extra, WIND.

## Hats on a rolling ball

The hat doesn't roll with the ball. It sits on top, faces the way the player is looking (since 24 December 2026 a little late, on a spring: [the head follows the camera](#the-head-follows-the-camera-24-december-2026)), and leans with speed: rolling forward tips it forward, braking or reversing tips it back, and turning leans it sideways. It springs back when the ball slows, with a little wobble.

- `BP_Character.UpdateHat` runs on every machine. Facing comes from the control yaw (`HeadRead`): your own straight from the controller, others' from `HatYaw`, which the host sets and replicates (a bot with no controller faces where it rolls).
- Lean is speed along the facing and across it, scaled by `HatFullSpeed` (750) to at most `HatMaxTilt` (28 degrees), through a spring (`HatSpring` 140, `HatDamping` 12).
- The hat is on `HatPivot` at the ball's centre, so a hat mesh's origin is the ball's centre. Its scale follows the ball's.

## The head follows the camera (24 December 2026)

Tested by script only, host and one client in the Lobby and Hot Bomb, no lag. For show only: nothing here steers, bumps or boosts, and none of it adds reliable network traffic. "Head" means the face, the extra and the hat.

| What happens | When |
|---|---|
| **Nods** up and down with the camera | Always. Measured from the angle the camera has had lately (`HeadBase`), because a camera above the ball would have everybody staring at the floor |
| **Hat runs late**, swings past and settles in about a second | On any quick look round. `HatLoose` on `DA_Looks` says how badly each hat fits (0 tight, 1 loose). Your own hat swings 0.4 times as far while you roll |
| **Dizzy** for 2 s, the hat thrown round | About three quick turns in two seconds. A bump or a boost ends the dizzy face at once |
| **Looks back at you**, straight into your camera | After 3 s without rolling or looking about, unless there is danger near. The others see the ball turn its back to its own view |
| **Side-eye**: glances at the nearest ball | Within 3.5 m, up to 110 degrees when slow and 50 when rolling. Two slow balls stare each other out. A quick look round beats it |
| **Watches the danger or the prize** | The nearest actor with the tag `FaceWatch` within 25 m, when no ball is close: Red Rag Rodeo's bull, the cookie jar, the ball holding the Hot Bomb |
| **Mouse or right stick turns the head** | Only where the camera is fixed (Zombie Tag, Hey Presto): up to 120 degrees, let go after 1.2 s |

- **For a new minigame:** put the actor tag `FaceWatch` on whatever everybody should be looking at. Nothing else is needed. Add and remove it while playing on every machine, as `BP_HotCookie_Ball.HotVisual` does.
- **How it works:** `BP_Character.UpdateHat` calls `HeadAim`, and that `HeadPlay` (which calls `HeadMouse`, `HeadRead`, `HeadSpin`, `HeadLookBack` and `HeadWatch`) and `HatSwing`. The host replicates each player's view (`HatYaw`, `HeadPitch`); everything else is worked out on each machine. A fixed-camera push reaches the host through `Server_Head`, unreliable, at most ten times a second. `BP_BallWear.Head(Yaw, Pitch)` turns the face; `SnapOut` ends a dizzy one.
- **On the board** a piece has no player, so the board steers the head: `BP_BoardLife` calls `BP_Character.BrdFeed(yaw, pitch, offset)` every frame. `HeadAim` uses that while it is fresh (0.25 s) and otherwise calls `HeadPlay`, the head of a played ball. `FaceWatch` doesn't count on the board. See [the pieces are alive](board-game.md#the-pieces-are-alive-25-december-2026).
- **Source:** `Tools/customise_wear/Head.bp`, applied by `Tools/customise_wear.py` (step `head`). Test: `Tools/mp_test/head_moves.py`.
- **Learned:** the glance first held your head on a ball beside you however fast you looked round, so nothing seemed to follow the mouse. Whatever a player does with the camera has to beat what the head does by itself.
- **Not tried:** a real mouse or right stick in Zombie Tag and Hey Presto, the bull and the jar being watched, lag, more than two balls, hand play.

## Seats and colours (25 December 2026)

Until now one number, `BallIndex`, was both a player's seat and their colour, so there could never be more than twelve main colours. They are two things now:

| Number | What it is |
|---|---|
| `BP_Minigame_PS.BallIndex`, `BP_Character.ColorIndex` | The **seat**, 0 to 11, one per player for the whole match. Keys, score rows, spawn places, portraits and board saves use it. Picking a colour doesn't change it |
| `BP_Minigame_PS.LookMain` | The **chosen colour**, its place in `DA_Looks.Colours`, one per player. -1 until chosen |

- **For a ball's own colour** nothing changed: read that ball's `BallColours[ColorIndex mod 12]`. `BP_Character.ReadBoostLook` writes the chosen colour into that place on every machine. Read the array of the ball in question, never another ball's.
- **For a player's or a seat's colour** use `BFL_Look`: `MainOf(player)`, `SeatMain(state, seat)`, `SeatColours(state, ink)` (twelve colours by seat; `ink` gives `DA_Looks.Inks`, dark enough to read on a white card) and `FreeMain`. `BP_Minigame_GS.BallName(seat)` gives the name of the chosen colour.
- **A colour painted once needs `LookMain` in its key**, not only the seat: the choice can arrive after the ball. `BP_Character.AppliedLook` has it.
- **A table with an entry for each colour** must go by `LookMain` and have 40 entries (`BP_DR_Ball.BandK`).
- A bot has no player state, so it shows its seat's own colour. Shunt's fillers take a seat whose colour nobody shows.
- **More colours:** add rows to the end of `NEW` in `Tools/ball_colours.py` and run it (saved looks store the place in the list). Keep names to about seven letters, or a score row cuts them beside (YOU).
- **Tests:** `Tools/mp_test/ball_colours.py` (three windows in the Lobby), `ball_colours_trip.py` (a whole showdown or board trip), `customise_menu.py`.

## Trails that show speed (25 December 2026)

Richard: apart from WIND the trails didn't show how fast the ball goes. The cause: their bits moved along the tail by the clock, at about 1.5 to 2.5 m/s, behind a ball doing 9.5 m/s, so they looked tied to it. Now:

- **Bits stream by distance.** Slot 14 of the custom primitive data is the metres rolled while the trail shows (`BP_Character.FxRun`; the menu's stage pretends 9.5 m/s). The faster the ball, the faster they pass.
- Each bit is stretched along the motion and drags a comet tail; ribbon, music and rainbow are pulled taut, with glints racing down them.
- Six thin wind lines run under every trail.
- The tail grows with speed, so `SM_StreakCard`'s half size and bounds went from 220 to 340.
- WIND is unchanged.

For any new trail: move things by `Run`, never by `Time`.

## Faces, extras, moving hats and trails (24 December 2026)

Everything here is drawn on each machine from what it sees; only the three indexes (`LookFace`, `LookExtra`, `LookTrail`, beside `LookHat`) go over the network and into the saved look.

- **`Customise/BP_BallWear`** is a component (`Wear`) on `BP_Character`, the menu's stage, the portrait studio and the menu island's balls. `Dress(...)` puts on a hat's moving parts, the extra and the face. The face and extra ride upright like the hat, not with the rolling ball.
- **Faces** are one texture each, 1536 × 1024, six cells: neutral, blink, boost, ouch, happy, dizzy. `SM_BallFace` is a cap just off the ball, `M_BallFace` picks the cell. It blinks by itself, shows boost and ouch from movement and bumps, happy for the winner. A game can call `Wear.SetMood(mood, seconds)`: Shade Parade and Lightning Rod use 5 (dizzy) while a ball is stunned.
- **Moving hats**: a hat has up to three parts, one row each in `DA_Looks`' `Part...` lists. Kinds: 0 SPIN, 1 SWAY (a spring, from how the ball moves), 2 FLAP, 3 BOB, 4 POP. They speed up with the ball.
- **At rest** for a second, or carried about like a piece on the board, a ball idles: loose parts nod and what pops looks out now and then. Parts also pop on a jump, a boost and a bump.
- **Pointing never scrolls the list** (`OnMouseMove` sets `ScrollKey` itself): it used to slide another tile under a still mouse, so a click took the wrong one. Down from the row above a short last row goes to its last item.
- **Trails** are materials on `BP_Character.StreakCard`, drawn live by `Tools/ball_trails.py`. Custom primitive data: 0 amount, 1 to 3 flow, 4 to 6 ball colour, 7 seed, 8 to 10 trim, 11 to 13 slower flow, 14 metres rolled (25 December 2026). In the first test in Sumo they could hardly be seen: cream trim (everybody's first) on a pale floor, thin pale outlines, and dust over them. So a pale trim gives way to the ball's own colour, the outline is always dark, shapes are 1.35 times bigger on a 1.3 times longer tail, and a ball with a chosen trail kicks up no rolling dust while it shows (`FxDust`). WIND is unchanged.
- **A game that hides or recolours the hat must do the same on `Wear`**: `SetHiddenInGame`, `Outline(Id, On)`, `Overlay(Skin)`, `Data(Index, Value)`. An overlay that needs the ball's centre adds custom primitive data 11 to 13 to the mesh's origin, because a moving part's origin is its pivot (`TellCentre`). `Reach()` gives how high and wide everything worn is.
- **The menu** (`Tools/customise_wear.py`, step `menu`): one tile for each entry of the longest list; on BOOST TRAIL the stage's `ShowTrail` makes the ball pretend to boost.

Known gaps: CYCLOPS has one eye in the middle, and the glasses and the EYEPATCH are made for two. The CAP's peak and the DAISY (17 December) stand a little off the ball. Shade Parade's fire and shade are not drawn on the face. Rock Paper Stampede shows no parts, face or extra (its type caps replace hats) but does use the trail. Portraits always look neutral. The main menu island's balls wear no face until `FaceLook` / `ExtraLook` are set on them. `BP_BoardDie`'s hover height ignores moving parts.

### Crisp face changes (25 December 2026, tested by script only)

Richard saw faces go blurry as the expression changed and asked if it was his monitor. It was the game. The Blueprint swaps the picture in one frame, but the engine's anti-aliasing (TSR) builds each frame out of earlier ones, so the old face stayed mixed in for 13 to 35 frames after a change (0.2 to 0.6 s at 60 a second), at first at up to 60% strength. With anti-aliasing off it was 0 frames.

Three changes, all needed:

1. **Has Pixel Animation** on `M_BallFace`. Alone it hardly helps (first frame 45% old face instead of 60%).
2. **`Fresh`**, a number on `M_BallFace` and `M_Ball`. `BP_BallWear.PickCell` sets it to 1 for the one frame of a change. The material then says it was outside the picture a frame ago (Previous Frame Switch into World Position Offset), so TSR has nothing old to mix in. Nothing moves on screen. The ball needs it too, for where the old mouth was.
3. **`r.TSR.Resurrection=0`** in `Config/DefaultEngine.ini`, for the whole game. TSR otherwise looks up a still older picture and brings the old face back. Without 2 it does nothing. It is read when the editor or game starts.

Old face left in the first frame of a change to or from ouch:

| View | Before | After |
| --- | --- | --- |
| Lobby ball, about 60 px | 51 to 60% | 8% |
| Zoomed in | 33 to 38% | 1 to 3% |
| Customise menu | 25 to 29% | 1 to 2% |

- Single edge pixels still take 3 to 16 frames to settle (before: 13 to 35), while the new face sharpens. In the pictures the new face stands alone from the first frame. A blink on the small lobby ball did not gain in frames (13 before and after), but it starts at 7% old face, from 12%.
- Unrest of a still face went up by 0.3 of 255 at most, and down in most views.
- Not checked: other effects of 3 on moving scenes in the minigames, other window sizes, a fresh start of the editor with the new setting (the test set it by console), hand play. Motion blur is off in every map and plays no part.
- `python Tools/face_crisp.py` installs 1 and 2 or takes them back. Run its `nudge` again after `customise_wear.py assets`, which rebuilds `M_BallFace` without `Fresh`.
- Check with `python Tools/mp_test/face_change.py after` (add `r.TSR.Resurrection=0` if the editor hasn't been restarted since). Scene captures and `HighResShot` don't show this fault.

## How it works

| Piece | Job |
|---|---|
| `Customise/DA_Looks` (`BP_LookCatalog`) | The lists: colours and names, pattern textures and names, hat meshes, names and icons. Menu order is list order. A new choice is a new entry in each matching list |
| `Customise/BFL_Look` | `Catalog` returns `DA_Looks`. `ApplyLook(Ball, Hat, Colour, Secondary, Pattern, HatIndex)` paints a ball mesh and sets its hat; used by the character, the preview and the portrait studio |
| `Art/Stylised/M_Ball` | `Color`, `Secondary` and `Pattern` parameters. The pattern is a black and white texture mapped round the ball from its mesh position (equirectangular): black shows the main colour, white the trim |
| `BP_Minigame_PS` | `LookSecondary`, `LookPattern`, `LookHat`, `LookFace`, `LookExtra`, `LookTrail` (replicated, copied across seamless travel), and `LookMain`, the main colour. `BallIndex` is only the seat |
| `BP_Minigame_PC` | `Server_SetLook` (the host clamps each choice and takes the main colour only if no one else has it), `Server_SetCustomising`, `SendLook` (sends the saved look at every map start) |
| `BP_Minigame_GM.FreeColour` | A new player gets the first free seat; `BFL_Look.FreeMain` gives them a colour nobody shows until their own choice arrives |
| `BP_SettingsSave` | `LookColour` (-1 until chosen), `LookSecondary`, `LookPattern`, `LookHat`, `LookFace`, `LookExtra`, `LookTrail`, in the "Settings" slot |
| `Lobby/BP_Lobby_PC` | `OpenCustomise`, `CloseCustomise`, `UpdateCustomise` (each frame while open), `HideBalls`, `ShowLobbyWidgets`, `SaveLook` |
| `Customise/BP_CustomiseStage` | The floating preview: ball, hat, plinth and camera, spawned on the player's own machine only. `Setup`, `SetLook`, `Turn`, `Leave`, `IsDown` |
| `Customise/WBP_Customise`, `WBP_LookTile` | The menu, and one grid tile (a ball drawn by `UI/Customise/M_UI_PatternBall`, or a hat icon) |
| `Lobby/BP_BallStudio` | Photographs each colour's ball for the ready cards, now with its player's whole look, again whenever the look changes |

**Only you see it.** The stage is spawned locally, `BP_Lobby_PC.HideBalls` sets component `HiddenInGame` on Ball, Hat, NameTag and RollingDirt every frame while open (including new arrivals) and clears it on exit, and your real ball stays where it was. The host sets `bCustomising` on your ball, which makes its capsule ignore other balls, so nobody can knock it about while you're away.

**Late joins, 20 December 2026.** The old `SetActorHiddenInGame` replicated from a listen host to the client even with both looks applied. In two-player PIE with 130 ms lag the client travelled to MainMenu and rejoined by IP while the host was customising. With component hiding both balls stayed visible on the client and returned on the host after closing. Steam invites still need a live test.

**When the look reaches the host.** Picks are saved locally at once but sent with `Server_SetLook` only on close (and at every map start). If the main colour was taken in the meantime, the host keeps your old one.

**Input goes to the menu, not the player controller.** The first version read keys from the player controller each frame in Game and UI mode; Richard found clicks did nothing and the pad didn't navigate properly, because Slate takes mouse clicks over widgets and pad buttons for its own navigation before the player controller sees them. Now `OpenCustomise` sets **UI only** input focused on the menu (`IsFocusable` is on), and the menu overrides:
- `OnKeyDown`: every key and pad button, through `HandleKey`. A, Enter and Space call `Accept`, which equips the cursor tile or, with `bOnDone`, closes (directions move and repeat while held; other keys act once; keys are ignored for 0.25 s after opening, while the E that opened it may still repeat).
- `OnAnalogValueChanged`: both sticks, always handled so Slate never turns them into navigation. The left stick moves the cursor in `Sticks` (one step on a push, repeating after 0.4 s every 0.13 s); the right stick turns the ball.
- `OnMouseButtonDown`, `OnMouseMove`, `OnMouseButtonUp`: clicks are hit-tested with `OverWidget` (the widget's drawn geometry, or Slate's hover); the root canvas is Visible, so clicks off the card arrive too and start a drag. The cursor follows the mouse over the grid.
- Each handler sets the controller's `bUsingGamepad`, which the player controller can't see in UI only mode, so the prompt icons still follow the device. `OnMouseMove` clears it only on a real move (nonzero cursor delta): Slate sends a resting cursor a move every frame, and until 21 December 2026 that put the keyboard icons back a frame after every pad press.

`Move` puts the cursor on DONE (`bOnDone`) when Down would leave the grid, and `Refresh` lights DONE (`WBP_Button.SetFocused`); the tile cursor hides meanwhile. Richard asked for this on 17 December 2026: DONE reachable only by mouse was "kinda pointless".

**Built from the shared widgets.** After Richard's second look (17 December 2026: the cursor ring off centre, a lot of white space, DONE too small, "menus should be made out of actual Widget Blueprints") every part of the card is a reusable widget with variables:

| Part | Widget | Set on the placed copy |
|---|---|---|
| Tabs, card, MAIN/TRIM chips | `UI/Widgets/WBP_Pill` | `Colour`, `CornerRadius` (26 tabs, 34 card; 0 is fully round), `ContentPadding`, tilt. `StyleTab` and `StylePill` call `WBP_Pill.SetColour` |
| DONE | `UI/Widgets/WBP_Button` | Label, green, 300 × 84, font 40 |
| Grid tile | `Customise/WBP_LookTile` | A 112 square: a round `Back` disc and a round pink `Ring` (both Rounded Box brushes, so the ring is centred on the item), the picture, and two `UI/Widgets/WBP_Badge`s: `TickMark` (green, equipped or main) and `TrimMark` (pink, trim). `SetState(bChosen, bCursor, bTaken, bTrim)` |

The card's size is fixed by `CardSize` (540 × 772). The grid sits in `GridScroll` (a Scroll Box, scrollbar collapsed, wheel scrolling animated) inside `GridSize`, centred in the space left. `Refresh` sets `GridSize`'s height: exactly three rows (362) for a list of 12, or `ScrollView` (444: three rows and most of a fourth) for a longer one.

- **The fade** is the scroll box's own scroll hint: its top and bottom "shadow" brushes are `UI/Style/T_UI_FadeV` (white, opaque to clear, 84 high; the bottom one mirrored), tinted the card's colour. Slate draws each only while there is more to scroll that way, fading it in over the first 32 units (`SScrollBox::GetStartShadowOpacity`), so the top edge is crisp until you scroll.
- **The scrolling** is worked out, not `ScrollWidgetIntoView` (which does nothing on the frame a tab opens, since the newly shown tiles have no layout yet). When the tab or cursor changes (`ScrollKey`), `Refresh` picks the smallest move that keeps the cursor row `FadeMargin` (40) clear of a fade (none at the first and last row), from `RowHeight` (120: tile plus slot padding), into `ScrollTarget`; `Tick` eases there with `FInterpTo` (speed 14) and then stops, so the wheel isn't pulled back.
- Tiles past the list's end are Collapsed, not Hidden, so they don't make the list scroll.
- `CanBeMain(Index)`: any colour that is not another player's main. `EquipColour(Index, bTrim)` sets one or the other and saves; `bPreviewTrim` remembers whether the last set was trim, which decides what the ball tries on and what A equips.

While the stage exists, `BP_Lobby_PC.UpdateKeys` skips pause, ready-up and stations. For scripted tests, `PressKey(KeyIndex, bRepeat)` calls `HandleKey` with one of a fixed list of keys (its comment lists them), since Python can't pass a `Key` or call a function that returns a value.

## Assets and tools

- Hats: `Tools/blender/assets/hats.py` (11 hats and the station's `SM_Station_Palette`), built with `blender --background --python Tools/blender/build_kit.py -- hats`. Each hat's origin is the ball's centre (a 0.25 m ball), facing +X, and its slot named `Tint` takes the trim colour.
- Hat icons: `Tools/blender/hat_icons.py` renders each hat on a white ball into `Imports/UI/Hats`. They are customise tiles only: each shows the hat on a grey dummy ball, so never lay one over a ball as its hat. The main menu's YOUR BALL card did until 22 December 2026 (a tiny hat on a grey dome); it now uses the studio portrait like the lobby ([lobby](lobby.md#pieces)). The icons have mips and trilinear filtering since then, so the 256 px renders stay smooth on 70 px tiles.
- Patterns: `Tools/ball_patterns.py` draws the 12 textures into `Imports/Textures/Patterns`, computed on the sphere so nothing stretches at the poles.
- Pedestal: `Tools/blender/assets/pedestal.py` (`SM_Customise_Pedestal`: top slab, key-pattern band in the `Trim` slot, 12-flute shaft, rings and a base; `Stone` slot uses `MI_Kit_Sugar`, `Trim` uses `MI_Kit_China`), built with `-- pedestal` and imported by `customise_import.py`. `BP_CustomiseStage.Plinth` uses it at scale 1, 25 below the ball's origin.
- `Tools/customise_import.py` imports them all. `Tools/customise_widgets.py` built the first layouts and is **out of date**: the shared widgets, the fixed card and the scroll box above were made by hand in the editor and with `Tools/ui_button.py`. Rebuilding with it would undo them.

The second set (24 December 2026):

- Hats: `Tools/blender/assets/hats_fun.py`, `hats_fun2.py`, `hats_moving.py`, `hats_moving2.py`; extras `face_extras.py`; the face's cap `ball_face.py`. Faces: `Tools/ball_faces.py`. Trails: `Tools/ball_trails.py` (`ball_trails_preview.py` draws them without the editor).
- `Tools/customise_import.py` imports what is new and fills `DA_Looks`, only ever adding to the end; its docstring lists the build steps in order. `check` changes nothing.
- `Tools/mp_test/customise_menu.py` presses through all six tabs, saves a look and compares it on both machines; `tour` photographs every choice. It writes the player's settings file, so it keeps a copy first.

To add one: add it to its module (or `PATTERNS`, `FACES`, `TRAILS`), then follow `customise_import.py`'s docstring. Hats, extras, faces and trails need no Blueprint work. Shade Parade's fire goes round any hat by itself (22 December 2026). Add a pattern the same way through `ball_patterns.py`. Keep list order: saved looks store indexes.

## Not done

- Dragging to turn the ball is untested. Clicks, hover and the wheel can be sent with `SlateInspectorToolset`'s `Click`, `Hover` and `Scroll` on refs from its `Snapshot` (24 December 2026); `Hover` moves the real mouse, so not while somebody is using the computer.
- Saved looks store indexes, so reordering `DA_Looks` changes people's looks.
- Two copies of the game on one PC share the save slot, so both ask for the same colour; the second gets a free one.
- No sound on picks or for the float up.
- Split screen: the stage camera and the hidden balls are per player controller, but it hasn't been tried.
