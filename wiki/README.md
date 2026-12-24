# Mario Party 3 wiki

Articles about the things in the game, each with where to find it in the code and in the files. For file formats and the inner workings see [docs](../docs).

Mario Party 3 was made by Hudson Soft and published by Nintendo for the Nintendo 64. It came out in Japan in December 2000, in North America in May 2001 and elsewhere later that year.

| Section | Articles |
|---|---|
| [Items](items/README.md) | 20 |
| [Characters](characters/README.md) | 8 |
| [Duel partners](partners/README.md) | 12 |
| [Party boards](boards/README.md) | 6 |
| [Duel maps](duel-maps/README.md) | 6 |
| [Mini-games](minigames/README.md) | 72 |

## Rules and events

- [Spaces](gameplay/spaces.md)
- [Item shop](gameplay/item-shop.md)
- [Koopa Bank](gameplay/koopa-bank.md)
- [Boo](gameplay/boo.md)
- [Bowser events](gameplay/bowser-events.md)
- [Game Guy](gameplay/game-guy.md)
- [Hidden Blocks](gameplay/hidden-blocks.md)
- [Last five turns](gameplay/last-five-turns.md)
- [Winning](gameplay/winning.md)
- [Duel rules](gameplay/duel-rules.md)
- [Story Mode](gameplay/story-mode.md)
- [Glitches](gameplay/glitches.md)

## Where the facts come from

Numbers such as prices, odds, ratings and space counts are read from the USA version of the ROM. How things work comes from the code and from the game's own explanations, retold in our words. Release dates and the glitch reports cannot be read from the ROM and were not checked against it; everything else was, unless a page says otherwise. The versions can differ: Europe, for one, runs at another speed. See [version differences](../docs/version-differences.md).

Function names are ours, not the developers', and are given without the prefix of their overlay: `dynamite_event` of `board_waluigis_island` is `board_waluigis_island_dynamite_event` in the assembly. MainFS numbers such as 19/570 mean directory and file, the way the extraction scripts number them. The wiki holds no pictures or text from the game; run `make assets` with your own ROM to get those.
