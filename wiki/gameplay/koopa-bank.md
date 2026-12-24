# Koopa Bank

Every player who walks past pays 5 coins into the bank, or whatever they have if it is less. Landing exactly on the Bank Space pays out everything saved so far.

- A [Koopa Kard](../items/koopa-kard.md) does the same when you only pass.
- Each party board has two Bank Spaces that share one account.
- The pile of coins beside the bank grows by one for every ten coins inside, up to ten piles.

## In the code

`bank_event` (`0x8010A860`) and `bank_coins_update` (`0x80108478`) in `board_chilly_waters`; the other boards have copies.

[Wiki index](../README.md)
