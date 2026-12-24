# Thwomp

Crushes a partner in one hit whatever its stamina, but never hurts the opponent.

| Fact | Value |
|---|---|
| Attack | 0 |
| Stamina | 2 |
| Salary | 4 coins per turn |
| Partner number | 9 |
| First partner of | nobody |
| Model (MainFS) | 10/231: 132 vertices, 44 triangles |

Some guides give Thwomp an attack of 2. The ROM says 0.

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `thwomp_attack` (`0x80108550`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
