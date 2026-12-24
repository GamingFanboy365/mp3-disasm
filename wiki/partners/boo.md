# Boo

Damage dealt to Boo is sent back to the opponent.

| Fact | Value |
|---|---|
| Attack | 2 |
| Stamina | 1 |
| Salary | 3 coins per turn |
| Partner number | 4 |
| First partner of | [Yoshi](../characters/yoshi.md) |
| Model (MainFS) | 10/197: 332 vertices, 144 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `boo_attack` (`0x80109888`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
