# Piranha Plant

Highest attack. After your move it may bring out a dice block for up to three more spaces.

| Fact | Value |
|---|---|
| Attack | 3 |
| Stamina | 1 |
| Salary | 5 coins per turn |
| Partner number | 7 |
| First partner of | [Waluigi](../characters/waluigi.md) |
| Model (MainFS) | 10/269: 386 vertices, 166 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `piranha_plant_attack` (`0x8010D424`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
