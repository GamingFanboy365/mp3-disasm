# Emulator tests

What happened when the debug menus, unused code and suspected bugs were run. All
tests used Mupen64Plus 2.5.9 with its interpreter; nothing was run on a console.
Addresses are for the USA release unless noted.

Three ways of getting there were used, and each result says which:

- **Unmodified**: the ROM and memory are untouched, only buttons were pressed.
- **Forced scene**: `scene_push` was called from the scene loop to open a scene that
  the game itself never opens.
- **Called**: a function that nothing refers to was called from the scene loop, or
  one value in RAM was changed.

## Boot shortcuts

Unmodified. The prototype's shortcuts all work, but only once the save chip has been
set up. On a blank one it starts scene 103 first, and there only A works, leading to
the tidied menu.

| Held at power-on | Prototype | USA | Japan | Europe |
|---|---|---|---|---|
| A, B and Z | full debug menu | normal start | normal start | language screen |
| A | tidied debug menu | normal start | not tried | language screen |
| Z | story record viewer | normal start | not tried | not tried |
| B | save data setup if a file was ever created, else a normal start | normal start | not tried | not tried |

The USA, Japan and Europe columns were tried with a blank save chip. Europe always
shows its language screen then, and says that holding A brings it back later.

## Debug menus

Both menus open and can be used in all four versions: unmodified in the prototype, as
a forced scene in the releases. In the full menu, left and right change the page, Z
opens an options screen (map, human or computer for each player, group, difficulty,
coins), and START goes to character select and then to the entry.

| Menu | Version | Entries started | Result |
|---|---|---|---|
| Full | prototype | 81 | 78 run, 3 crash |
| Full | USA | 81 | the same 78 run, the same 3 crash |
| Tidied | prototype | 72 | all open; most show the explanation screen first |

"Run" means the scene opened and was still going several seconds later; the
mini-games were not played to the end. Entries of the Europe and Japan menus were not
started one by one.

- **`RESULT3`, `CHANCE` and `RESULT` crash.** The menu starts every entry with the
  mini-game engine in memory. These three screens (115, 106, 113) call board engine
  functions, so they jump into the wrong code. In the USA release `CHANCE` survived
  one of two runs.
- **`GO!GO! ROCKET` and `MOTORBOAT TRIAL` crash if no file was ever created.** The
  best scores are then `0xFFFF`. The record display turns that into a picture number
  that does not exist and `spr_draw` divides by zero. With a normal save both run.
- **`SAMPLE` reruns the scene before it.** The empty slot loads nothing, so the
  code already in memory starts again. From the menu this gives a second menu whose
  cursor moves but which no longer starts anything.
- **The prototype's crash screen works.** It shows the thread, the registers, the
  scene (`eDataNo`), a phase, `DebNum`, and the current object and process.

## Other hidden scenes

Forced scene, releases only.

| Scene | USA | Japan | Europe |
|---|---|---|---|
| 86, first animation viewer | works | not tried | not tried |
| 87, second animation viewer | works | opens | opens |
| 89, save data setup | works | not tried | not tried |
| 102, story record viewer | works | not tried | not tried |
| 118 (Europe 119), message viewer | works | works | opens with an empty box |

- Scene 89 lists `ALL MINIGAME ENABLE`, `WLUIGI & DAISY ENABLE`, `STORY NO.`,
  `STORY HERO`, `STORY DIFF`, `WLUIGILAND & REVKUNMAP ENABLE` and `EXIT`.
- Japan's message viewer shows six characters and waits for A. It then plays one
  screen fade after another before the text appears.
- Why the box stays empty in Europe was not found. The language had not been chosen
  in that run, which may be the reason.

## Unused code

| What | How | Result |
|---|---|---|
| Developer pause menu | called every frame during a mini-game | works; see below |
| Memory box | flag `0x800A1760` set | works |
| Duel map partner menu | player 1 left without a partner | opens, but stays empty |
| TV safe frame | `dbg_font_set_backdrop` called; also through the pause menu | works |
| `ENDLESS` flag of `mg_mpiq` | prototype, instruction that clears the flag changed to set it | works; see below |
| `ENDLESS` label of `mg_mpiq` | prototype, its creating function called | works; blinks at the top right |

In the pause menu, `CANCEL` closes it, `RESET` returns to the logos, `LIGHT` opens a
light editor with direction and colour, `INFO` turns the memory box on, and
`MUSSTP` and `SE STP` clear the music and sound effect switches.

The safe frame is a thin rectangle in any colour. The pause menu opens it in dark
blue. C-left, C-down and C-right turned its red, green and blue up to full, and C-up
made the colour pulse.

The partner menu opens on turn 1 if the partner-dealing scene is skipped. Its window
stays empty and ignores the buttons, so the game is stuck. The USA release, Japan and
the prototype all behave like this. The text is in memory in the USA release; why it
is not drawn was not found. With a partner present the same map plays normally.

### Endless quiz

With the flag set, M.P.I.Q. never ends:

- Questions come in a fixed order instead of at random. The first is number 58; after
  63 it goes on with 0. A second lap starting at 0 was not reached.
- A right answer shows the circle, but gives no point and does not raise the platform.
  A wrong one still squashes the player.
- After ten questions the next ten are prepared and a counter goes up by ten. 39
  questions in a row were answered before the test was stopped.
- Questions that normally need saved records are asked too.

It looks like a way for the developers to check every question.

## Suspected bugs

Called, USA release. All four are real, but the counter is the only one a player is
likely to run into: the other three have no visible effect in normal play as far as we
know.

| Bug | Test | Result |
|---|---|---|
| Board play counter wraps | counter set to 254, one play added at a time | 255, then 0, for party and duel boards |
| LOST banner has the wrong name | opened for Yoshi and for Donkey Kong | `MARIO LOST` both times; the WON banner names them correctly |
| Sound reload never runs | counted over four scene changes | 0 times; 4 times when the check is made to answer yes |
| `mtx_rotate_yxz_f` is wrong | result compared with a pure rotation | right for one angle, distorted when all three are used |
