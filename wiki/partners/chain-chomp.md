# Chain Chomp

Hits the opponent and both of the opponent's partners. Has the highest salary.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 2 |
| Salary | 6 coins per turn |
| Partner number | 8 |
| First partner of | nobody |
| Model (MainFS) | 10/217: 594 vertices, 198 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `chain_chomp_attack` (`0x8010BCD4`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
