# Lightning Rod • Round briefing

All eight 1920 × 1080 studies use the [PIE intro](../playtest/intro.png) and a [live frame](../playtest/live.png), Lilita One and project prompt textures. The hat portraits are drawn stand-ins for ball studio renders. The still shows the targeting warning. For the loop, record a climb, target change and strike without the live HUD. These are composites, untested in UMG or on a TV.

## A · Split

![Four players with keyboard prompts](concept-a-split.png)

Pummel Party’s side-by-side demonstration and instructions keep the warning large enough to read. The tall crop costs peripheral vision. Use a HorizontalBox with a clipped Media Texture and a separate vertical rules card. Keep one shared clip in split screen and switch the right grid by local device. The footer fits two rows of six or swaps to the intro clock.

![Twelve players](concept-a-12p.png)
![Automatic start](concept-a-noready.png)

## B · Theatre

![Eight players with Xbox prompts](concept-b-theatre.png)

Board Game Island’s single instruction page puts the title and round above both columns. This preserves a conventional video aspect ratio but leaves less space for longer rules. Use a centred Rounded Box over Background Blur with a header and two columns. Share the card across local views, stacking device glyphs in each row. Expand the eight portraits to two rows of six or replace the footer with the countdown.

## C · Ringside

![Two players with keyboard prompts](concept-c-ringside.png)

Keep the arena reveal and borrow Pummel Party’s compact demonstration. The camera has space to move, though the smallest preview makes fine timing harder to teach. Anchor a horizontal instruction band above the ready strip in an Overlay. For mixed local inputs use a second glyph row. Twelve portraits use two rows of six. With checks off, collapse the strip to a countdown pill.

## D · Playbook

![Four players with Xbox prompts](concept-d-playbook.png)

Board Game Island’s rules-first reading order gives the match context a dedicated header. The wide video suits lateral action but needs extra framing for taller scenes. Stack a header, two-column body and footer in a VerticalBox. Share the page and widen the left column for mixed devices. The footer holds two rows of six or the automatic countdown.

![Twelve players](concept-d-12p.png)
![Automatic start](concept-d-noready.png)

## Shared behaviour and recommendation

Host one WBP_MenuBase in the viewport Safe Zone before splitting for play. Use WBP_Pill for context, WBP_Badge for the loop, WBP_PromptLine per mapped action and WBP_Button for Ready. Bind the title and rules to DisplayName and HowToPlay (the tagline left the briefing on 22 December 2026). Add preview media and action metadata with CatalogueArt as fallback. Keep two or four portraits centred in one row, eight in two fours and twelve in two sixes. WBP_Ready supplies ticks and count. Associate local prompts with portrait colours and accept each controller independently. Only the host sees the 0.8 s hold action.

When checks are off, hide the entire roster and both actions. Use the existing intro time once everyone arrives. With checks on, advance on all ready, timeout or host hold. Stop the loop, fade the cards over 200 ms and move the time pill to the HUD clock position as the camera settles. No further confirmation.

**Choose A.** The warning and all four actions remain easy to scan even with twelve players. The footer can change independently without moving the lesson. Prefer D for games where a wide view explains the route.

## First Unreal pass • 21 December 2026

Richard picked A. `UI/WBP_Briefing` is a first look, built by `Tools/briefing_build.py` (tree and variables) and `Tools/briefing.dsl` (graph). Seen by script with three players: [ready check on](playtest-ready.png) in Up and Away, and with the ready check off in Lightning Rod, [the host's view](playtest-host-start.png) and [a guest's view](playtest-guest-waiting.png). Not played by hand, and not tried in split screen, with a pad or with 12 players.

- `BP_Minigame_PC` creates it in `ReceiveBeginPlay` beside the other HUD widgets (z-order 4) and hands it the three it covers (`U0` to `U2`: `WBP_MinigameHUD`, `WBP_ScoreHUD`, `WBP_Ready`). While the screen is up it sets their render opacity to 0, so the old intro card and ready strip still run underneath. To switch the screen off, remove those lines from the controller.
- It shows while `Phase` is 0 and `LobbyOpen` is true, so it stays up until the match starts; the intro sweep and countdown then have the whole screen. ([playtest-countdown.png](playtest-countdown.png) shows an earlier version that stayed up into the countdown; that row is gone.)
- **With the ready check off the host starts the game by hand** (Richard, 21 December 2026). `BP_Minigame_GM.CheckAutoStart` no longer calls `StartMatch` when `ReadySeconds` is 0; it waits for the host's hold-to-start, which `BP_Minigame_PC.ReadyKeys` already had (Enter or the pad's left face button, held 0.8 s). The footer shows the player count and portraits, then a green "Hold to start" pill for the host or "Waiting for the host to start" for everyone else. With the ready check on, the footer is the ready count, the Ready pill and the host's smaller hold-to-start line, and the ready timer still starts the game. `Tools/briefing_build.py` `manual_start()` made the game mode change. Tested by script only: a guest holding Enter did nothing, the host holding it started the match and hid the screen on all three machines.
- This applies to every minigame in free play, showdowns and the board game, so a host who walks away stalls the game. There is no time limit yet.
- `bReadyCheck` defaults to true and is only set once `CheckAutoStart` runs. With the dev menu's HOLD THE START on it never runs, so the footer shows the ready check layout until the hold is released.
- Layout is a 1920 × 1080 canvas inside a Scale Box, so it fits any window shape. Cards are `WBP_Pill` with `CornerRadius` 40; controls are `WBP_PromptLine`; portraits are `WBP_ReadyCard` in a Uniform Grid, six to a row, shrunk to fit.
- The picture is the definition's `CatalogueArt`, a still. There is no recorded clip yet and no loop badge until there is one.
- The time pill reads `TimeLeft`, which is -1 before the round in Up and Away, so it stayed hidden. A definition needs a duration for this.
- The per-player `HowCardTitle` / `HowCardText` overrides aren't read, so Pins vs Balls would lose its per-side card.
- A rebuild of the tree leaves the graph's widget nodes unconnected, so the widget only compiles again after the graph is rewritten: `build()` does tree, variables, then graph.
- A client's player state arrives after its controller. Reading `bReady` from it on the first frames raised "Accessed None"; the graph now checks the cast first.

## Rules, win badge and per-game controls • 22 December 2026

Tested by script only: all 11 enabled games captured at 1920 × 1080 in a client window, and on the host in the editor's wide viewport (`Saved/HelpText`). Not tried with a pad, by hand or with 12 players.

- **Rules only.** `Rule0` to `Rule2` show the lines of the definition's `HowToPlay`, size 25. Each is its own text block with a gap between, so a wrapped rule still reads as one. The tagline is gone from this screen.
- **Win badge.** `WinPill` (a `WBP_Pill` in the results mockup's pale yellow, `#FFF3B0`) shows `WinRule` beside the mode pill. The pill row sits in a Scale Box and shrinks if mode, time and badge don't fit together.
- **Controls per game.** `DrawControls` builds the list from what the controller allows and the definition's `Controls` map, and fills the four cells (`Ctl0` to `Ctl3`) in order, so hidden actions leave no holes.
- **Room.** 47 characters fit on one line. Four text lines with four controls fit; five at size 29 pushed the bottom row off the card. Only Shade Parade's last rule wraps.
- The text format is in the [minigame framework](../../minigame-framework.md#help-text).
