# Snifit

Has a 34% chance to find two, three or four coins at the start of your turn. A second Snifit does not raise the chance.

| Fact | Value |
|---|---|
| Attack | 2 |
| Stamina | 2 |
| Salary | 5 coins per turn |
| Partner number | 6 |
| First partner of | [Daisy](../characters/daisy.md) |
| Model (MainFS) | 10/310: 588 vertices, 208 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `snifit_attack` (`0x8010CE68`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
