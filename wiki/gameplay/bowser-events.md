# Bowser events

A Bowser Space or a [Bowser Phone](../items/bowser-phone.md) brings Bowser. If you have no coins he gives you some; if not, a roulette of five events runs.

| Event | What it does |
|---|---|
| Coins for Bowser | You pay him |
| Bowser's Coin Potluck | Everybody pays him |
| Bowser Suit Giveaway | You get a [Bowser Suit](../items/bowser-suit.md) |
| Bowser Phone Giveaway | You get a [Bowser Phone](../items/bowser-phone.md) |
| Bowser's Curse | Nobody can move more than three spaces on their next turn |
| Bowser's Reverse Curse | Everybody walks backwards on their next turn |
| Bowser Shuffle | The players change places |
| Bowser Revolution | All coins are added up and shared equally |

The roulette can also show presents of 10,000 coins or 100 stars. If one is picked, Bowser runs away without giving anything.

## Amounts

By [game phase](item-shop.md#game-phase) and place:

| Payment | Phase | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|---|
| Coins for Bowser | Early | 20 | 20 | 10 | 10 |
| | Middle | 20 | 20 | 15 | 15 |
| | Late | 30 | 30 | 20 | 20 |
| Coin Potluck, each | Early | 10 | 10 | 10 | 10 |
| | Middle | 20 | 20 | 20 | 20 |
| | Late | 30 | 30 | 30 | 30 |
| Gift to a player with no coins | Early | 20 | 20 | 30 | 30 |
| | Middle | 30 | 30 | 40 | 40 |
| | Late | 30 | 40 | 50 | 50 |

## In the code

Overlay 80, [`party_bowser_event`](../../config/us/names/party_bowser_event.csv). The amounts are at `0x80109434` and `0x80109464` in the USA version.

[Wiki index](../README.md)
