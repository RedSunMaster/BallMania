# Roadmap

**Live board (since 16 December 2026):** the private GitHub Project [Ball Mania board](https://github.com/users/RedSunMaster/projects/2). Tickets are draft cards (the repo is public, drafts are not), each with a design sheet for its kind: minigame, ability, level, art, audio, UI, feature or bug. Add one with `python Tools/board.py add "Title" --kind Minigame`; the sheets are defined in that script. The Trello snapshot below was copied onto the board and is kept for history.

Snapshot of the Trello board [Ball Mania Development](https://trello.com/b/dAR4WuYn/ball-mania-development), taken from a JSON export on 15 December 2026. It does not sync; the board's last activity was 13 February 2026.

## Sprint backlog (all dated 22 February 2026, now overdue)

- [ ] Vertical slice: Cookie Run
- [ ] Stylised rocks
- [ ] Stylised house
- [ ] Stylised trees (tree meshes and materials are in the repo; card still open)
- [ ] Stylised grass (grass mesh and materials are in the repo; card still open)

## Standing note

**Don't add any UI elements yet.** (Lifted by Richard on 15 December 2026.)

## Done

- [x] Basic movement
- [x] Mesh rolls with movement
- [x] Characters bounce off each other
- [x] Cookie collectable
- [x] Collect the Cookies game mode
- [x] Map for the cookie game mode
- [x] Crumble platform object
- [x] Cookie Crumble

## Backlog

**Game modes:** see [game-design.md](game-design.md#trello-backlog).

**User experience**

| Item | Priority |
|---|---|
| User interface | High |
| Audio | High |
| Matchmaking | High |
| Rewards and achievements | Medium |
| Leaderboard | Low |
| In-game chat | Low |
| Spectator mode | Low |

**Backend:** cross-platform integration, Steam integration, Epic Online Services.
