# Loose textures, board layouts and fonts

Implementation: [`tools/mp3/misc.py`](../../tools/mp3/misc.py). Extract with
`tools/extract_misc.py`. Ids are MainFS `directory/file` in the USA version.

## Loose textures

19/533 to 19/554 and 19/584 to 19/594 are 32-bit colour:

| Offset | Field |
|---|---|
| `0x00` | u32 4 |
| `0x04` | u32 bits per texel, 32 |
| `0x08` | u32 width, u32 height |
| `0x10` | RGBA8888 texels |

19/555 to 19/569 are 32x32 with a palette:

| Offset | Field |
|---|---|
| `0x00` | u32 5 |
| `0x04` | u32 number of colours |
| `0x08` | u32 width, u32 height |
| `0x10` | RGBA5551 palette, padded to 8 bytes, then one index byte per texel |

They are board spaces and small character icons. Many space pictures hold only
one half, presumably mirrored when drawn.

## Board layouts

19/570 to 19/583, fourteen files. The first six have 138 to 154 spaces and the
other eight 21 to 48.

| Offset | Field |
|---|---|
| `0x00` | u16 number of spaces |
| `0x02` | u16 number of chains |
| `0x04` | u16 8, offset of the first space |
| `0x06` | u16 offset of the chain table |
| `0x08` | spaces: u16 flags, u16 type, f32 x, y, z |
| table | u16 offset of each chain, counted from the table |
| then | chains: u16 length, u16 space ids |

A chain is a run of spaces in walking order; code of the board decides how
chains join at junctions. The flags are zero in all but three spaces of 19/581.
In the extracted maps the circles carry the type number.

| Files | Boards |
|---|---|
| 19/570 to 19/575 | Chilly Waters, Deep Bloober Sea, Spiny Desert, Woody Woods, Creepy Cavern, Waluigi's Island |
| 19/576 | party board of the tutorial |
| 19/577 to 19/582 | Gate Guy, Arrowhead, Pipesqueak, Blowhard, Mr. Mover, Backtrack |
| 19/583 | duel map of the tutorial |

Types on party boards: 1 Blue, 2 Red, 3 no space drawn, 4 Happening, 5 Chance,
6 Item, 7 Bank, 9 Battle, 12 Bowser, 13 arrow, 14 star, 15 Game Guy. Type 8 is
only in 19/573 and 19/575, where it marks the forks at which a player chooses a
way; the other boards use type 3 for that. All tables in the engine give 3 and 8
the same entry: no picture, no sound, not counted as a step, no event of its own.

Types on duel maps: 1 no space drawn, 2 Happening, 3 Game Guy, 4 special fork,
5 Reverse, 6 Basic, 7 and 9 starts, 8 Mini-Game, 10 Power Up; 11 and up is a
Basic Space owned by character number type minus 11.

What the spaces do is in the wiki: [party boards](../../wiki/gameplay/spaces.md)
and [duel maps](../../wiki/gameplay/duel-rules.md).

## Fonts

0/43 (Japanese) and 0/44 (other languages); see [text.md](text.md) for the
characters. Three u32 offsets (palettes, icons, glyphs), then RGBA5551 palettes,
10x12 icons with 8 bits per pixel, and 10x12 glyphs with 4 bits per pixel, 60
bytes each, starting at character `0x30`.

### Large lettering

Headings such as the title on the explanation screen, START or GAME OVER are made of
sprites, one file per letter, in MainFS directory 12. `banner_text_create_scaled` sets
them, `banner_char_load` finds the file:

| Characters | Small, 16x16 | Large, 24x24 |
|---|---|---|
| A-Z | 0-25 | 63-88 |
| symbols (`!` first, `?` third, `'` fifth) | 27- | 90- |
| a-z | 37-62 | the small ones |
| accented letters | 97-133 | the small ones |
| 0-9, one frame each | 134 | 135 |

The numbers are those of the USA, Europe and prototype ROMs. The Japanese one lacks file
36, a comma, so everything after it is one lower. A small capital or digit takes 15
pixels, a small letter 10, an apostrophe or space 8; a large capital takes 22, an
apostrophe 12, a space 11.
