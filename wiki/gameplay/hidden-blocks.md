# Hidden Blocks

Three Blue Spaces hide a block: one for a star, one for coins and one for an item. The spaces are picked at random.

| Block | Contents |
|---|---|
| Star | A star, free of charge |
| Coins | 20 coins, one for each of twenty hits |
| Item | [Skeleton Key](../items/skeleton-key.md), [Magic Lamp](../items/magic-lamp.md), [Koopa Kard](../items/koopa-kard.md), [Barter Box](../items/barter-box.md), [Lucky Charm](../items/lucky-charm.md) or [Wacky Watch](../items/wacky-watch.md) |

You get no item if you already carry three.

## In the code

`hidden_blocks_place` (`0x800FC594`) places them; `hidden_star_block_start` (`0x800DDDD4`), `hidden_coin_block_start` (`0x800DE7E4`) and `hidden_item_block_start` (`0x800DE414`) play them.

[Wiki index](../README.md)
