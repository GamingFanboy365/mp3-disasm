# Mr. Blizzard

Throws snowballs at whoever stands farthest away.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 3 |
| Salary | 2 coins per turn |
| Partner number | 10 |
| First partner of | nobody |
| Model (MainFS) | 10/319: 416 vertices, 186 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `blizzard_attack` (`0x8010A210`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
