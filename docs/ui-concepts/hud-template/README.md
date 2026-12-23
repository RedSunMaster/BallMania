# Ball Mania HUD template study

Six generated 1920 × 1080 free-play concepts based on the [approved UI](../README.md) and gameplay captures. These are layout proposals. The generator approximated the arenas, portraits and Kenney prompts. Use the project assets in UMG. The yellow YOU marker follows the local ball. Bumps happen on contact.

## Sumo

![Sumo HUD](sumo.png)

| Template zone | On screen |
|---|---|
| Top left | Teal portrait, four left |
| Top centre | Sumo · Three seconds to the next ring drop |
| Top right | Last ball wins |
| Upper centre | RING DROPPING! |
| Left middle | Pink out |
| Bottom left | Empty |
| Bottom centre | Move, Jump, Boost and recharge |
| Bottom right | Knockback 100% |
| Centre | Gameplay only, no fixed panel |

The countdown uses the ring schedule. There is no fixed finish time. Boost into a rival to smash them.

## Hot Bomb

![Hot Bomb HUD](hot-bomb.png)

| Template zone | On screen |
|---|---|
| Top left | Pink, five left |
| Top centre | Hot Bomb · Fuse intensity |
| Top right | Bump to pass |
| Upper centre | YOU HAVE THE BOMB! |
| Left middle | Empty |
| Bottom left | Empty |
| Bottom centre | Move, Jump, Boost and recharge |
| Bottom right | Empty |
| Centre | Gameplay only, no fixed panel |

Pink is the black bomb. Contact passes it without resetting the fuse. The meter tracks ticking speed and stays full through the random final stretch.

## Mole in One

![Mole in One HUD](mole-in-one.png)

| Template zone | On screen |
|---|---|
| Top left | Scores with Teal highlighted at 18 |
| Top centre | Mole in One · 0:32 of 70 seconds left |
| Top right | First, two ahead of Blue |
| Upper centre | TEAL TAKES THE HAT! |
| Left middle | Empty |
| Bottom left | Empty |
| Bottom centre | Crawl, Putt and two-second recharge |
| Bottom right | Empty |
| Centre | Gameplay only, no fixed panel |

Teal putted into the leader. The +3 and −3 belong to the two balls. The 5 and 6 belong to ripening cups.

## Lightning Rod

![Lightning Rod HUD](lightning-rod.png)

| Template zone | On screen |
|---|---|
| Top left | Scores with Teal highlighted at 36 |
| Top centre | Lightning Rod · 0:24 of 60 seconds left, charge full |
| Top right | Second, six behind Blue |
| Upper centre | STRUCK! −17 |
| Left middle | Empty |
| Bottom left | Empty |
| Bottom centre | Move, Jump, Boost and recharge |
| Bottom right | One-second stun |
| Centre | Gameplay only, no fixed panel |

The bolt lands as the bar fills. Teal drops from 53 to 36. Other players see “ZAP! −17” over Teal.

## Zombie Tag

![Zombie Tag HUD](zombie-tag.png)

| Template zone | On screen |
|---|---|
| Top left | Teal portrait and survivor role |
| Top centre | Zombie Tag · 1:48 left, three survivors |
| Top right | Stay alive |
| Upper centre | RED INFECTED! |
| Left middle | Empty |
| Bottom left | Empty |
| Bottom centre | Move only |
| Bottom right | Empty |
| Centre | Gameplay only, no fixed panel |

Five players and two AI zombies. Green tags distinguish infected players and the horde from survivors. The round ends early at one survivor.

## Up and Away

![Up and Away HUD](up-and-away.png)

| Template zone | On screen |
|---|---|
| Top left | Teal identity |
| Top centre | Up and Away · 0:11 of 40 seconds left |
| Top right | Last flight wins |
| Upper centre | RED TOOK THE SEAT! |
| Left middle | Empty |
| Bottom left | Empty |
| Bottom centre | Move, Jump, Boost and recharge |
| Bottom right | Empty |
| Centre | Gameplay only, no fixed panel |

Red displaced Blue from the one-seat summit basket. Teal is approaching from below. The rim shows the potential place. Lower riders switch to Aim and Drop while they have a sandbag. No points are awarded.

## What the template gets wrong for Ball Mania

- **Unused space.** Party chat, voice, FPS and permanent equipment slots stay empty throughout. Only Sumo needs the feed here. Let one elimination fade away. Reserve cookie rewards for results.
- **World labels need their own rules.** Anchor cup values, steal pops, role tags, basket pips and potential places to their targets. Protect the local marker first when labels collide. Mole’s marker moved below the ball to fit the steal pop, which makes tracking less predictable.
- **The clock has several jobs.** A ring warning, fuse intensity and bolt charge carry different meanings. Hot Bomb’s pink bar looks too much like boost. Give it a burning fuse silhouette and pulse at maximum intensity.
- **The upper stack is tall.** Lightning Rod’s alert nearly touches the local marker. Zombie Tag’s banner narrows the visible escape route. Shrink the title after the opening and put the clock alongside it as in Up and Away.
- **Scale the scoreboard and controls.** Four rows already occupy a quarter of the image height. With twelve players, keep the leader, local row and nearest rivals. Fade familiar movement prompts after the opening, keep recharge visible and restore prompts when the action changes. Standardise the meter directly under its action as in Sumo.

