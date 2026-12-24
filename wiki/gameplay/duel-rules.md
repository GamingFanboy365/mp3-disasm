# Duel rules

Two players walk round a small map, each with up to two [partners](../partners/README.md): one in front and one behind. You win by taking the opponent's five hearts.

## Fighting

- A battle starts when a player passes or lands on the opponent.
- Walking forward, the front partner attacks. Walking backward, the rear one does.
- Damage goes to the partner on the side that was hit. What is left over goes to the player.
- Without a partner on that side the player is hit directly.
- A game can end after 20 turns. Then more hearts win, and coins if hearts are level.
- Partners must be paid at the start of each turn. If you cannot pay, they leave.

## Spaces

| Space | Type number | What happens |
|---|---|---|
| Basic | 6 | Becomes yours. Your opponent pays you there, and you get coins when you land on it again |
| Happening | 2 | See below |
| Mini-Game | 8 | Tumble starts a [duel mini-game](../minigames/README.md#duel) for 10 coins |
| Game Guy | 3 | One of [his games](game-guy.md) for all your coins |
| Power Up | 10 | Doubles the ratings of your partners, and their salary, until you reach your start or draw Power Down |
| Reverse | 5 | Roll again and walk backwards |

The coins for an owned space grow with the game: 3 up to turn 5, 5 up to turn 10, 8 up to turn 15 and 10 after that.

## Happenings

A roulette picks one of eleven, leaving out those that would do nothing:

- hearts back to five
- the players change places
- lose 10 coins, get 10 coins, or get 20 coins
- back to the start
- all of the opponent's spaces become yours
- partners powered up, or back to normal
- your partners change sides
- all owned spaces are cleared

[Backtrack](../duel-maps/backtrack.md) turns its arrows instead.

## Laps and Belltop

Reaching your start gives you 10 coins and a new partner from a roulette, which runs slowly one time in three. Two partners of the same kind get one more attack point; if they have no attack, as with Whomp and Thwomp, their salary goes down by one.

Five mixed pairs get a remark but no bonus: Boo and Mr. Blizzard, Bob-omb and Chain Chomp, Whomp and Thwomp, Koopa Troopa and Toad, Snifit and Mr. Blizzard.

Belltop's counter starts at five and goes down each time someone passes. At zero he calls the other player over for a bonus mini-game for coins.

## In the code

`turn_process` (`0x800FD6F4`), `battle_run` (`0x800F924C`) and `owned_space_get_price` (`0x800FD498`) in `engine_duel_board`.

[Duel maps](../duel-maps/README.md) | [Wiki index](../README.md)
