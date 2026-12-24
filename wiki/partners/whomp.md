# Whomp

Cannot do damage. Has the highest stamina of all partners.

| Fact | Value |
|---|---|
| Attack | 0 |
| Stamina | 4 |
| Salary | 3 coins per turn |
| Partner number | 5 |
| First partner of | [Donkey Kong](../characters/donkey-kong.md) |
| Model (MainFS) | 10/206: 126 vertices, 52 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `whomp_attack` (`0x801084A4`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
