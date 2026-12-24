# Goomba

No special ability. Good attack for the price, but weak in defence.

| Fact | Value |
|---|---|
| Attack | 2 |
| Stamina | 1 |
| Salary | 2 coins per turn |
| Partner number | 1 |
| First partner of | [Luigi](../characters/luigi.md) |
| Model (MainFS) | 10/165: 376 vertices, 126 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `goomba_attack` (`0x80107188`) |
| Fight | `battle_run` (`0x800F924C`) |

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
