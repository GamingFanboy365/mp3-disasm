# Bob-omb

Jumps over the opponent's partner and hits the opponent directly. It is gone after one attack.

| Fact | Value |
|---|---|
| Attack | 1 |
| Stamina | 1 |
| Salary | 3 coins per turn |
| Partner number | 3 |
| First partner of | [Wario](../characters/wario.md) |
| Model (MainFS) | 10/193: 171 vertices, 75 triangles |

## In the code

| Part | Where (USA) |
|---|---|
| Ratings | table at `0x8010186C` in `engine_duel_board`, 20 bytes per partner: model type, stamina, attack, salary, then pointers to functions |
| Attack scene, Gate Guy | `bobomb_attack` (`0x80107EBC`) |
| Fight | `battle_run` (`0x800F924C`) |

A function that runs after its attack, `bob_omb_after_attack` (`0x800FB148`), sets its own stamina to 0.

Every duel map has its own copy of the attack scenes. See [duel rules](../gameplay/duel-rules.md).

[All partners](README.md)
