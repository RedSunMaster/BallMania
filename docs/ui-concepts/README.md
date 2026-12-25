# Ball Mania UI direction • Approved 20 December 2026

**Approved target look for Unreal Engine UMG implementation** (Richard, 20 December 2026). The four `*-ue.png` images (`catalogue-ue.png`, `briefing-ue.png`, `hud-ue.png`, `results-ue.png`) are the visual reference for how new and updated Ball Mania UI screens should look inside Unreal Engine 5. Earlier `catalogue.png`, `briefing.png`, and `results.png` in this folder are superseded first-pass drafts.

Build all text, buttons, pills, badges, prompts and interactions in UMG (`WBP_MenuBase`, `WBP_Button`, `WBP_Pill`, `WBP_Badge`, `WBP_PromptLine`) and use actual arena captures for minigame previews. Keep cards as clean Slate Rounded Box `#FAFAFF` stickers with subtle 1°–2° tilts and soft shadows — no scalloped borders or hand-drawn rays.

## What to borrow

[Pummel Party's developer notes](https://store.steampowered.com/news/posts/?appgroupname=Pummel+Party&appids=880940&enddate=1722207294&feed=steam_community_announcements) describe enabling individual mod games in a ruleset. Give hosts a reusable game pool independent of the installed catalogue. [Wii Party's manual](https://device.report/m/9048903e4b2547037a6e3c57706770c70066fcc20f2cba25a9ecb06ab15e142d.pdf#page=12) separates rules and controls. [Nintendo's Board Game Island overview](https://www.nintendo.com/en-gb/News/2010/Wii-Party-comes-bundled-with-Wii-Remote--252651.html) connects placement to bonus dice. Show the equivalent consequence in Ball Mania, where the next turn order comes from results.

## 1. Choose the games

![Minigame catalogue](catalogue-ue.png)

Keep mode, rounds, ready check and a Minigames button on the host setup page. Show the eligible count on that button. Guests can inspect the same catalogue with editing disabled.

- One Game uses a single selection. Other modes toggle inclusion. Yellow means focus, a check means included. Keep disabled games visible with a reason such as “Needs 4 players”. Preserve host preferences as players come and go. Block launch if no eligible game remains.
- Sort by display name with stable ID as tie breaker. D-pad moves within the 3 × 2 grid, bumpers change filters, triggers and mouse wheel scroll horizontally. Show the filtered game count. Remember focus by ID. Hide empty categories. Team can overlap Score.
- Done applies a draft. Back discards it. Start with All and Clear actions, then add named presets saved by ID. Keep the enabled total global when filtering. Single-game mode hides bulk actions.

## 2. Learn and play

![Round briefing](briefing-ue.png)

Use the existing intro camera and ready window. Show an objective, a twist and only relevant controls. With ready checks off, hide the Ready action and portraits and use the existing intro timing. Never add a second confirmation. For 12 players use two rows of six portraits with checks and a ready count.

During play collapse the card. Keep time or survivors top centre, standings left, local boost low on screen and the play area clear. Show the leader and local rank when the list is long. Give urgent warnings priority over score pops. Keep device glyphs current.

![Unified live gameplay HUD](hud-ue.png)

Built as an optional shared frame with fixed zones, first in Lightning Rod (22 December 2026, tested by script only, awaiting review): zones, API and world label rules are in [HUD frame](../minigame-framework.md#hud-frame). It differs from the mockup in two places: the top right shows only your place instead of "You are TEAL", and your state sits bottom right.

## 3. Explain the outcome

**Layout replaced (Richard, 26 December 2026).** The new results screen is the [side card](results-side-card/1_minigame.png): the winner fills the left half and is never covered, and one card on the right holds the rest. Same family: [12 players on the board](results-side-card/2_minigame12.png), [tie-break](results-side-card/3_tiebreak.png), [end of a showdown](results-side-card/4_final.png). Not built yet, and still to be fixed in the drawing: names of 16 characters run off the card, lead changes need a headline, and the draw, team win, late joiner and One Game screens are missing. The picture below is kept for its sticker look only.

![Board Race results](results-ue.png)

Use the existing results interval. Keep the same names, hats, colours and patterns through every screen. Highlight the local row with YOU. Use two columns of six for 7–12 players with explicit ranks. Read resolved order from the host, including ties. Replace the next-step line with the winner on match end.

| Mode | Show alongside the round result |
|---|---|
| Board Race | Next turn order and who rolls first |
| Cookie Grab (was Board Cookie Jars) | Shards earned, shard total, jars and next roller |
| Showdown / First to Cookies | Cookie gain, running total and overall standing |
| One Game | Final placement and return destination |

## First Unreal pass

Extend existing game definitions where needed with preview, tags, player range, duration when timed, objective, twist and input actions. Use a default image for missing art. Keep selection and rankings authoritative on the host. Reuse WBP_MenuBase, WBP_Button, WBP_Pill, WBP_Badge, WBP_PromptLine and ready portraits. Keep Lilita One, navy text, pink headings, cyan context and green confirmation. Reserve tilt for headings.

Build the catalogue first. Test with 1, 7, 32 and 60 entries, long names, missing thumbnails, an empty filter and a player leaving. Then run Lightning Rod, Cookie Dash and Hot Bomb through briefing and results to cover score, race and survival. Check controller, keyboard, mouse, client read-only access, 720p couch readability and split-screen safe areas before rollout.
 
## Implemented Widget Blueprints • 20 December 2026

The assets are saved in Content. The concept images above remain design references. Current two-player PIE captures show the [catalogue](playtest/catalogue.png), [briefing](playtest/intro.png), [live HUD](playtest/live.png), [results](playtest/results.png) and [board order](playtest/board_result.png).

- Open [GAME SETTINGS](../lobby.md#game-settings-screen) as host. PICK A GAME (One Game) or PICK GAMES (other modes) opens the catalogue. Every pick updates the Game Instance and tells everyone at once. Done or Back returns to the settings. At least one game stays enabled.
- D-pad, left stick or arrows move focus. A or Enter selects. B or Escape returns. LB/RB or Q/E cycle filters. Move past either horizontal edge, use LT/RT or Page Up/Page Down, click the arrows or turn the mouse wheel to [slide one column](playtest/catalogue-scroll.png). The strip wraps in both directions and keeps the same row. Six or fewer games fit without scrolling.
- WBP_HostMenu reads the Game Instance All array. Set CatalogueArt on BP_MinigameDefinition to an arena Texture2D. Icon is the fallback. CatalogueGroup values are 0 for uncategorised, 1 for Race, 2 for Survival and 3 for Score. All includes every group. Six visible slots and two offscreen slots are reused regardless of game count. The clipped strip uses the rotated Customise edge fade during motion. WBP_MenuBase uses GridCount and GridCommand only when the grid is active.
- WBP_Ready counts ready players. WBP_ScoreHUD reads DisplayName, HowToPlay and Tagline and keeps custom per-player instruction overrides. WBP_MinigameHUD owns the shared clock and match tag. WBP_ResultRow uses the ball studio portraits and switches its right column to turn order during board minigames.
- Tools/catalogue.py is the editor migration source. The saved assets run without Python. To regenerate catalogue events on this migrated project, execute the file in Unreal Python outside PIE, then await graphs() and save(bp). The setup and layout routines are for initial migration. Keep a backup before applying to a different host menu.
- Tested with simulated Slate gamepad keys and keyboard in PIE. Two-player Board Cookie Jars travelled to Cookie Dash and resumed with the same order. Physical pads, split screen, twelve-player layouts and packaged builds still need validation. Saved presets, guest browsing and a separate Team filter are future work.
