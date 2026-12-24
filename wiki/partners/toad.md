# Toad

You lose no coins on a space the opponent owns while Toad is with you.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 1 |
| Salary | 1 coin per turn |
| Partner number | 2 |
| First partner of | [Peach](../characters/peach.md) |
| Model (MainFS) | 10/0: 580 vertices, 220 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `toad_attack` (`0x801079B8`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
