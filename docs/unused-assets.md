# Unused graphics and models

Pictures, sprites and models that are in the ROMs but that the game does not
appear to use. Some of these leads had been documented by the community before;
each one listed here was found again and checked against the ROMs.

Ids are MainFS `directory/file`. "Same" means that the file has the same id and
the same bytes in that version. The prototype's MainFS is identical to the USA
one, so its ids are always the USA ids and it has no column of its own.

## How it was checked

For the USA version, every overlay and the main segment were searched for:

- the 32-bit id, built by `lui` + `ori`/`addiu`, or stored as a data word;
- an id built from a directory constant and a number from a register or a table,
  with the start of each such range;
- helper functions that take the directory and the file as separate arguments;
- for directory 0, whose ids are small numbers, constants passed to the loaders
  and tables of small numbers.

The direct searches were repeated on the other versions with the same result,
except where a table says otherwise. Two things look like references and are
not: board data is full of number pairs such as `1, 5`, and flag words such as
`0x00010001` are common.

This is a static search. Nothing was tested in an emulator, and an id computed
in an unusual way could be missed. Confidence is one of:

| Word | Meaning |
|---|---|
| unreferenced | no reference found, and the code that uses its neighbours is understood or skips it |
| likely | no reference found, but how the neighbours are loaded was not fully traced |
| dead code | referenced, but only by code or table entries that are never reached |
| debug only | referenced only by a debug scene |

## Test models

Directory 1 is a scrap directory. The game loads only 1/19, 1/20 and 1/31
(effects), and 1/32 from the debug menus. The names are the ones stored in the
models.

| Id (USA) | Europe | Japan | Shows | Evidence | Confidence |
|---|---|---|---|---|---|
| 1/0 | same | same | orange flower (`flawer_map`) | no reference | unreferenced |
| 1/1 | same | same | green mound on a woven base (`No47happy`) | no reference | unreferenced |
| 1/2, 1/3 | same | same | two more parts named `No47happy`; 1/3 is a flat blue grid | no reference | unreferenced |
| 1/4 | same | same | dark green room without a roof (`jail9`) | no reference | unreferenced |
| 1/5 to 1/8, 1/12 | same | same | five cubes with the numbers 3.0, 2.5, 2.0, 1.5 and 0.5 | no reference | unreferenced |
| 1/15 | same | same | second cube with 3.0 | no reference | unreferenced |
| 1/9, 1/10 | same | same | plain grey cylinder, closed and open (`cylinder`) | no reference | unreferenced |
| 1/11 | same | same | green steps and a grey ramp (`slope2`) | no reference | unreferenced |
| 1/13, 1/14 | same | same | red prism with a blue top | no reference | unreferenced |
| 1/16 | same | same | red box on a blue floor | no reference | unreferenced |
| 1/17 | same | same | Boo (`teresa1`) | no reference | unreferenced |
| 1/18, 1/30 | same | same | yellow mallet; brown mallet | no reference | unreferenced |
| 1/27 | same | same | flat blue grid | no reference | unreferenced |
| 1/33 | same | same | grey light beam (`spotlight`) | no reference | unreferenced |

## Character and enemy models

| Id (USA) | Europe | Japan | Shows | Evidence | Confidence |
|---|---|---|---|---|---|
| 10/303 | same | same | Snifit with a white head and no hood; the Snifit the game uses is 10/310 | no reference, nor to 10/304 to 10/309 after it | unreferenced |
| 10/36 | same | same | Toad in a black jacket and bow tie | no reference, nor to 10/37 to 10/39 after it | unreferenced |
| 10/92 | same | same | second Shy Guy, next to 10/91 | no reference | unreferenced |
| 10/220 | same | same | second Chain Chomp, next to 10/217 | no reference | unreferenced |
| 10/326 | same | same | Piranha Plant, byte-identical to 82/3, which is used | no reference | unreferenced |
| 19/187 to 19/198 | same | same | small low-detail models of the twelve duel partners | the tables that list 19/179 to 19/186 (the eight characters) go on with 19/199 | likely |

## Faces

| Id (USA) | Europe | Japan | Shows | Evidence | Confidence |
|---|---|---|---|---|---|
| 9/31, 9/32, 9/33, 9/35, 9/36 | same | same | faces in Peach's skin colour, kept in Daisy's directory | the per-character face tables use only 9/26 to 9/29 and 9/39 for Daisy | unreferenced |
| 9/30, 9/34, 9/37, 9/38 | same | same | more Daisy faces; 30 equals 34 and 37 equals 38 | as above | unreferenced |
| 2/167 to 2/170, and the same numbers in 3, 4, 6 and 7 | same | same | four more expressions for each character | in no face table | likely |
| 5/167, 5/168, 8/167 to 8/169 | same | same | the same for Wario and Waluigi | in no face table | likely |
| 10/71 to 10/74 | same | same | Bowser's eyes: round, two animated sets, and a dizzy spiral | only 10/70 and 10/256 are referenced | likely |
| 10/44, 10/164, 10/185, 10/230 | same | same | single face parts for Toad, Koopa, Goomba and Chain Chomp | their neighbours are referenced, these are not | likely |

## Icons and sprites

| Id (USA) | Europe | Japan | Shows | Evidence | Confidence |
|---|---|---|---|---|---|
| 0/114 to 0/124 | same | same | eleven item icons that differ from the final ones: a mushroom, a key of another shape, a winged red arrow, a chest, a dark green round fruit with a red mark, a glove, a "?" block, a golden mushroom, a bell, the Bowser Suit and a lamp | not in the portrait and icon tables at `0x800A25D0`, and never passed to a loader | unreferenced |
| 0/97 | same | same | bag with Baby Bowser's face | missing from the same table, between 0/96 and 0/69 | likely |
| 33/0 to 33/7 | same | same | first set of eight side-view heads. Waluigi (33/6) and Daisy (33/7, with red hair) differ from their final icons | code adds 8 to the character number, or uses lists that start at 8, 16 or 45 | unreferenced |
| 19/595 | same | same | Boo | no reference | likely |
| 19/597 to 19/602 | same | same | six small heads: Mario, Luigi, Peach, Yoshi, Wario, DK. No Waluigi or Daisy | no reference | unreferenced |
| 19/610 | same | same | Bullet Bill | no reference | unreferenced |
| 19/615, 19/617 | same | same | cloud with eyes; blue block-shaped figure with a green cap on a cloud | no reference | unreferenced |
| 19/609 | same | same | "VS" on a yellow star burst; the game uses 19/277 | loaded only by `0x800F6E3C` in the duel engine, which nothing calls (also uncalled in Europe and the prototype) | dead code |
| 19/530 | same | same | "1st" to "4th" in red and yellow; the game uses 19/272 | no reference | unreferenced |
| 19/522 | same | same | number block, 1 to 10, blue and white checks | not in the dice tables | unreferenced |
| 19/253 | same | same | blue block with 1, 2, 3 and swirls; its red twin 19/256 is used | not in the dice tables | unreferenced |
| 19/524 | same | same | block with red and purple mushrooms, spinning | no reference | unreferenced |
| 19/495, 19/521 | same | same | "?" cube models; 495 is a copy of 520, which is used, and 521 is blue | not in the dice tables | unreferenced |
| 19/527, 19/613 | same | same | two spinning coins; 613 is a copy of 274, which is used | no reference | unreferenced |
| 19/529, 19/612 | same | same | small white digits; 612 is a copy of 207, which is used | no reference | unreferenced |
| 19/121, 19/122 | same | same | "1P" and "2P" | no reference; the used set is 20/67 to 20/70 | likely |
| 20/66 | same | same | pointing hands marked 1 to 4 and COM | no reference | likely |
| 14/0 to 14/3 | same | same | parrot and three Toad musicians, copies of 14/32 to 14/35, which are used | no reference | unreferenced |
| 0/22 | same | same | Koopa Troopa outline for a screen wipe | wipe type 7; no call or variable in the USA code asks for type 7 | likely |
| 21/14, 21/15, 21/16 | same | same | story ratings D, E and F | in the rating table at `0x8010AA5C` of overlay 125, but its loop loads only the first four entries: C, B, A and S. The table in overlay 130 has S in the three extra places | dead code |
| 23/208 | same | same | red words "Now Printing" on white | picture of entry 64 in the mini-game table at `0x800A6D40`, which reuses the texts of entry 0; not proven that the entry is never shown | likely |
| 1/32 | same | same | six portraits; Donkey Kong is a silhouette with "?" | loaded only by the debug menus, overlays 0 and 127 | debug only |
| 1/21, 1/22, 1/23 | same | same | "Km/h", "MAX" and "Pts" | no reference | unreferenced |
| 1/24, 1/25, 1/28, 1/29 | same | same | quarter circle, blank picture, bird-like shapes, sea and sky | no reference | unreferenced |

## Language selection

Two sets of flags. Only the European version has a language screen.

| Id (USA) | Europe | Japan | Shows | Evidence | Confidence |
|---|---|---|---|---|---|
| 17/3, 17/4, 17/6 | same | same | flags of the United Kingdom, France and Germany | no reference in any version | unreferenced |
| 17/5 | same | same | dark blue background with small coloured shapes | no reference in any version | unreferenced |
| 30/0, 30/2, 30/3, 30/4 | 30/0, 30/1, 30/2, 30/3 | same | flags of France, Spain, Germany and the United Kingdom | used by the language screen in Europe; no reference elsewhere | unreferenced outside Europe |
| 30/1 | not present | same | flag of Italy | no reference | unreferenced |
| 30/5 | not present; its 30/4 is a new picture | same | castle and stacked cubes in the sky | no reference | unreferenced |
| 30/7 | 30/6 | same | warning in English, German and French that the saved data was corrupted and erased | no reference in any version; the notice in use is in directory 32, loaded by overlay 103 | unreferenced |

## Mini-game leftovers

These files sit in the directory of a mini-game whose code loads the files
around them by number and never these.

| Id (USA) | Europe | Japan | Shows | Mini-game | Confidence |
|---|---|---|---|---|---|
| 42/5 | same | same | bag with a star | River Raiders | likely |
| 47/13 | same | same | flame, a copy of 10/140, which is used | Hyper Hydrants | likely |
| 51/7 | same | same | puff of smoke | Etch 'n' Catch | likely |
| 65/13 | same | same | dark blue disc | The Beat Goes On | likely |
| 73/5 | same | same | pale ice textures | Snowball Summit | likely |
| 91/1, 91/2 | same | same | tree with fruit; tuft of grass | Fowl Play | likely |
| 96/7, 96/9 | same | same | grey wedge; faint effect | Swinging with Sharks | likely |
| 97/3 | same | same | plain yellow star | Swing 'n' Swipe | likely |
| 13/6 | same | same | two clouds with eyes | not a mini-game: Castle Grounds | likely |
| 14/8, 14/29 | same | same | dark sloped floor; copy of the ring 14/28 | not a mini-game: inside the castle | likely |
| 20/9 | same | same | oval with a landscape | not a mini-game: game setup | likely |
| 28/10 | same | same | strip with rainbow colours | not a mini-game: Chance Time | likely |

## In the ROM and used

Looked unused at first, but code reaches them.

| Id (USA) | Shows | Where it is used |
|---|---|---|
| 22/75 | second Waluigi model; not in the Japanese ROM | table of the staff credits, overlay 124 |
| 22/66 (Japan 22/64) | "HVQ" logo | same overlay |
| 19/606 | "no item" | board engine, overlay 128 |
| 20/28 | portrait with "?" | game setup, overlay 120 |
| 37/1 | plain red and blue slide | loaded by Boulder Ball next to the real course 37/0, probably for collisions |
| 72/0 | 3D room with pipes | loaded by Pipe Cleaners, which also has a flat background, 72/12 |

## Differences between regions

Japan has its own copy of nearly every sprite with words in it: menus, board
names, mini-game screens, story mode and file selection. The more interesting
differences are below.

| USA | Europe | Japan | Difference |
|---|---|---|---|
| 12/152, 12/153 | same | 12/151, 12/152 | "GAME OVER" and its shadow; Japan has "MISS!" |
| 19/243 | same | 19/243 | "DK START"; Japan "DONKEY START" |
| 19/474 | same | 19/474 | "DK"; Japan "DONKEY" |
| 29/36 | same | 29/36 | "DK" in the large name lettering of directory 29; Japan "DONKEY" |
| 19/489 | same | 19/489 | "BOWSER EVENT"; Japan "KOOPA EVENT" |
| 19/289 | same | 19/289 | letters for "BATTLE!"; Japan has seven frames, with S and R and no "!" |
| 19/606 | same | 19/606 | "no item" redrawn |
| 16/2 | same | 16/2 | title logo; the Japanese one is in Japanese |
| 16/0, 16/1 | same | 16/0, 16/1 | title pictures; the Japanese ones have the copyright line in the picture |
| 18/34 | 18/34 | "DUEL GAME" as in the USA | Europe says "1 vs 1 GAME" |
| 16/5 | 16/5 to 16/8 | 16/5 | "no controller" message; Europe adds French, German and Spanish |
| 46/21 | same, unused | not present | height display in yards; Europe and Japan use 46/20, in metres, which the USA version leaves unused |
| 46/35 | same, unused | not present | the word "yards" |
| 85/12, 85/13 | 85/12, 85/13 | 85/12, 85/13 | "yards"; "m" in Europe and Japan |
| none | 22/76 to 22/82 | none | accented capitals and a dash for the credits |
| none | 32/5 | none | "no controller" notice in four languages, loaded by overlay 103 |
