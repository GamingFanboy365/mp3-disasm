# Koopa Troopa

No special ability. Cheap, with enough stamina to defend.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 2 |
| Salary | 1 coin per turn |
| Partner number | 0 |
| First partner of | [Mario](../characters/mario.md) |
| Model (MainFS) | 10/142: 678 vertices, 270 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `koopa_attack` (`0x80106828`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
