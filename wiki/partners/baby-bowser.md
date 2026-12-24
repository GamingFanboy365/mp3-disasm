# Baby Bowser

Two times in five he turns into Bowser and does three times the damage. If he does not, he does nothing.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 1 |
| Salary | 3 coins per turn |
| Partner number | 11 |
| First partner of | nobody |
| Model (MainFS) | 10/257: 704 vertices, 260 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `baby_bowser_attack` (`0x8010B54C`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
