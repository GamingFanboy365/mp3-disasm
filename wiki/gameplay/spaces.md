# Spaces on party boards

| Space | Type number | What happens |
|---|---|---|
| Blue | 1 | Get 3 coins, or 6 in the last five turns |
| Red | 2 | Lose 3 coins, or 6 in the last five turns |
| Happening (?) | 4 | An event of the board |
| Chance (!) | 5 | [Chance Time](../minigames/chance-time.md) |
| Item | 6 | See below |
| Bank | 7 | Get everything in the [Koopa Bank](koopa-bank.md) |
| Battle | 9 | A [battle mini-game](../minigames/README.md#battle) for a pot of coins |
| Bowser | 12 | A [Bowser event](bowser-events.md) |
| Game Guy | 15 | Bet all your coins in one of [his mini-games](game-guy.md) |

Type 3 draws nothing (forks, shops, gates), 13 is an arrow and 14 the star. Type 8 is a second kind of invisible fork, used only on Woody Woods and Waluigi's Island; the engine treats it exactly like type 3.

## Item Space

One draw of five decides who meets you:

- **1 in 5: Toad** asks a question. Greed gets you nothing. An honest answer may get you up to three items, only Skeleton Keys or Mushrooms, or a rare item.
- **1 in 5: Baby Bowser** asks a question. He dislikes flattery. A good answer gets you one item or more, or a handful of Skeleton Keys or Warp Blocks.
- **3 in 5:** an [item mini-game](../minigames/README.md#item).

Nothing happens on the final turn, or if you already carry three items.

## Panel colours

After everyone has moved, the panel colours choose the mini-game type. Blue counts as blue, and Red and Bowser as red. All other spaces turn green, which becomes blue or red at random. One colour gives a 4-player game, three and one a 1 vs. 3 game, and two and two a 2 vs. 2 game.

## Battle Space

The pot is shared by rank:

| Result | Shares |
|---|---|
| All ranks different | 70% and 30% to the first two |
| Two share first place | 50% each |
| Three share first place | a third each |
| Two share second place | 60%, then 20% each |
| Three share second place | 70%, then 10% each |
| All four tie | everyone gets their own coins back |

Coins left by rounding fall to one of the players afterwards. `pot_share_out` (`0x801060A4`) in the overlay `minigame_results_battle`.

## In the code

The switch over types is in `turn_process` (`0x800FCA7C`) of `engine_party_board`; the item space is `item_space_event` (`0x800F7FE8`).

[Wiki index](../README.md)
