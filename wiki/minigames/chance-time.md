# Chance Time

Toads show a machine with three blocks. Hitting them sets who gives, who receives, and what changes hands.

| Fact | Value |
|---|---|
| Type | [Chance Time](README.md#chance-time) |
| Controls | A to hit the block |
| Overlay (USA) | 106, `chance_time` |
| ROM (USA) | `0x481970`, 42,176 bytes, 102 functions |

## Details

- The two player blocks show the characters in random order. A player cannot be both giver and receiver.
- The prize block has 13 entries, chosen by the [phase of the game](../gameplay/item-shop.md#game-phase).
- Prizes are coins or stars, moving one way or swapped.
- Nobody can go above 999 coins or 99 stars.
- Computer players hit after a random delay.

## In the code

Setting up the blocks: `reels_init` (`0x8010CF78`). Paying out: `prize_transfer` (`0x8010E4D0`). Functions: [`chance_time`](../../config/us/names/chance_time.csv).

[All mini-games](README.md)
