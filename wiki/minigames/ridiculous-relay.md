# Ridiculous Relay

A relay race between one player and a team of three, in which every leg uses another vehicle with its own controls.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Solo: stick to steer, speed up and slow down. Team, one leg each: A and B for the two oars; stick up or down with A or B in a set order; A repeatedly. |
| Overlay (USA) | 7, `mg_ridiculous_relay` |
| ROM (USA) | `0x13E9C0`, 48,720 bytes, 17 functions |
| Files (MainFS) | directory 40 |

## Details

Both halves of the split screen are drawn with their own scrolling sky and hills.

## In the code

Functions: [`mg_ridiculous_relay`](../../config/us/names/mg_ridiculous_relay.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
