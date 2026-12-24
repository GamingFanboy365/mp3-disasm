# Overlays

Most of the game's code is not resident. It is split into overlays that the main
segment copies from ROM when a scene starts. This page describes the table, what
each overlay is, and how the versions differ. The same list in machine-readable
form, with the evidence for each name, is in `config/overlays.csv`.

Addresses are for the USA version unless a version is given.

## The table

Each entry is nine big-endian words:

| Word | Meaning |
|---|---|
| 0, 1 | ROM start, ROM end |
| 2 | load address |
| 3, 4 | text start, text end |
| 5, 6 | data start, data end |
| 7, 8 | bss start, bss end |

| Version | Table (ROM) | Entries | Lower slot | Upper slot |
|---|---|---|---|---|
| USA | 0x96EF4 | 131 | 0x800D6B70 | 0x801059A0 |
| Europe | 0x96D54 | 132 | 0x800D69F0 | 0x80105870 |
| Japan | 0x91EE4 | 131 | 0x800CB580 | 0x800FA100 |
| Prototype (USA) | 0x97A34 | 131 | 0x800D99C0 | 0x801087F0 |


There are two load slots. The last three entries are shared engines that go in the
lower slot. Everything else goes in the upper slot, just above them, so a scene and
its engine are in memory together. The scene number used by the game is the overlay
index.

The overlays are contiguous in ROM and in table order, except that the last entry
(the mini-game support code) comes first, right after the main segment.

The functions that change scene are:

| Function | USA | Europe | Japan | Prototype |
|---|---|---|---|---|
| Load an overlay by index | 0x8000B2C4 | 0x8000B2E4 | 0x8000B2C4 | 0x8000B2C4 |
| Go to scene (scene, event, flags) | 0x80048228 | 0x80048268 | 0x80048118 | 0x80048CE8 |
| Push the current scene, then go | 0x80048128 | 0x80048168 | 0x80048018 | 0x80048BE8 |
| Return n levels | 0x8004819C | 0x800481DC | 0x8004808C | 0x80048C5C |

## Matching across versions

Overlays were paired by comparing instruction streams with jump targets and
address-carrying immediates masked out.

- **Prototype**: same indices as USA. 129 of the 130 non-empty overlays have the
  same masked code. Only 103 differs (see below).
- **Japan**: same indices as USA. 99 overlays have the same masked code. The
  least similar are 118 (message viewer, 0.47), 33 (0.78), 103 (0.80) and
  104 (0.88).
- **Europe**: 0 to 105 have the same index. Entry 106 is new, a language selection
  screen, so USA 106 to 130 are Europe 107 to 131. 30 overlays have the same masked
  code. The least similar pairs are 103 (0.82), USA 122 with Europe 123 (0.84),
  33 (0.85) and 61 (0.87).

Overlays 71 and 90 have the same masked code as each other, so they were paired by
position.

## List

The Japan and prototype indices equal the USA index. Every overlay has a name, but
the evidence is not equally strong. The names of 73 and 75 come from the order of the
board name strings, and the type handled by 116 follows from its code, which splits the battle coin pot. Overlays 107 to
111 are packs of story cutscenes; see [Story scenes](#story-scenes).

Mini-game names come from the English name strings in the USA ROM, which are in the
same order as the overlays.

| USA | Europe | Name | What it is |
|---|---|---|---|
| 0 | 0 | `debug_menu_minigames` | Debug menu, tidied mini-game list |
| 1 | 1 | `mg_hand_line_and_sinker` | Mini-game: Hand, Line and Sinker |
| 2 | 2 | `mg_coconut_conk` | Mini-game: Coconut Conk |
| 3 | 3 | `mg_spotlight_swim` | Mini-game: Spotlight Swim |
| 4 | 4 | `mg_boulder_ball` | Mini-game: Boulder Ball |
| 5 | 5 | `mg_crazy_cogs` | Mini-game: Crazy Cogs |
| 6 | 6 | `mg_hide_and_sneak` | Mini-game: Hide and Sneak |
| 7 | 7 | `mg_ridiculous_relay` | Mini-game: Ridiculous Relay |
| 8 | 8 | `mg_thwomp_pull` | Mini-game: Thwomp Pull |
| 9 | 9 | `mg_river_raiders` | Mini-game: River Raiders |
| 10 | 10 | `mg_tidal_toss` | Mini-game: Tidal Toss |
| 11 | 11 | `mg_eatsa_pizza` | Mini-game: Eatsa Pizza |
| 12 | 12 | `mg_baby_bowser_broadside` | Mini-game: Baby Bowser Broadside |
| 13 | 13 | `mg_pump_pump_and_away` | Mini-game: Pump, Pump and Away |
| 14 | 14 | `mg_hyper_hydrants` | Mini-game: Hyper Hydrants |
| 15 | 15 | `mg_picking_panic` | Mini-game: Picking Panic |
| 16 | 16 | `mg_cosmic_coaster` | Mini-game: Cosmic Coaster |
| 17 | 17 | `mg_puddle_paddle` | Mini-game: Puddle Paddle |
| 18 | 18 | `mg_etch_n_catch` | Mini-game: Etch 'n' Catch |
| 19 | 19 | `mg_log_jam` | Mini-game: Log Jam |
| 20 | 20 | `mg_slot_synch` | Mini-game: Slot Synch |
| 21 | 21 | `mg_treadmill_grill` | Mini-game: Treadmill Grill |
| 22 | 22 | `mg_toadstool_titan` | Mini-game: Toadstool Titan |
| 23 | 23 | `mg_aces_high` | Mini-game: Aces High |
| 24 | 24 | `mg_bounce_n_trounce` | Mini-game: Bounce 'n' Trounce |
| 25 | 25 | `mg_ice_rink_risk` | Mini-game: Ice Rink Risk |
| 26 | 26 | `mg_locked_out` | Mini-game: Locked Out |
| 27 | 27 | `mg_chip_shot_challenge` | Mini-game: Chip Shot Challenge |
| 28 | 28 | `mg_parasol_plummet` | Mini-game: Parasol Plummet |
| 29 | 29 | `mg_messy_memory` | Mini-game: Messy Memory |
| 30 | 30 | `mg_picture_imperfect` | Mini-game: Picture Imperfect |
| 31 | 31 | `mg_marios_puzzle_party` | Mini-game: Mario's Puzzle Party |
| 32 | 32 | `mg_the_beat_goes_on` | Mini-game: The Beat Goes On |
| 33 | 33 | `mg_mpiq` | Mini-game: M.P.I.Q. |
| 34 | 34 | `mg_curtain_call` | Mini-game: Curtain Call |
| 35 | 35 | `mg_water_whirled` | Mini-game: Water Whirled |
| 36 | 36 | `mg_frigid_bridges` | Mini-game: Frigid Bridges |
| 37 | 37 | `mg_awful_tower` | Mini-game: Awful Tower |
| 38 | 38 | `mg_cheep_cheep_chase` | Mini-game: Cheep Cheep Chase |
| 39 | 39 | `mg_pipe_cleaners` | Mini-game: Pipe Cleaners |
| 40 | 40 | `mg_snowball_summit` | Mini-game: Snowball Summit |
| 41 | 41 | `mg_all_fired_up` | Mini-game: All Fired Up |
| 42 | 42 | `mg_stacked_deck` | Mini-game: Stacked Deck |
| 43 | 43 | `mg_three_door_monty` | Mini-game: Three Door Monty |
| 44 | 44 | `mg_rockin_raceway` | Mini-game: Rockin' Raceway |
| 45 | 45 | `mg_merry_go_chomp` | Mini-game: Merry-Go-Chomp |
| 46 | 46 | `mg_slap_down` | Mini-game: Slap Down |
| 47 | 47 | `mg_storm_chasers` | Mini-game: Storm Chasers |
| 48 | 48 | `mg_eye_sore` | Mini-game: Eye Sore |
| 49 | 49 | `mg_vine_with_me` | Mini-game: Vine With Me |
| 50 | 50 | `mg_popgun_pick_off` | Mini-game: Popgun Pick-Off |
| 51 | 51 | `mg_end_of_the_line` | Mini-game: End of the Line |
| 52 | 52 | `mg_bowser_toss` | Mini-game: Bowser Toss |
| 53 | 53 | `mg_baby_bowser_bonkers` | Mini-game: Baby Bowser Bonkers |
| 54 | 54 | `mg_motor_rooter` | Mini-game: Motor Rooter |
| 55 | 55 | `mg_silly_screws` | Mini-game: Silly Screws |
| 56 | 56 | `mg_crowd_cover` | Mini-game: Crowd Cover |
| 57 | 57 | `mg_tick_tock_hop` | Mini-game: Tick Tock Hop |
| 58 | 58 | `mg_fowl_play` | Mini-game: Fowl Play |
| 59 | 59 | `mg_winners_wheel` | Mini-game: Winner's Wheel |
| 60 | 60 | `mg_hey_batter_batter` | Mini-game: Hey, Batter, Batter! |
| 61 | 61 | `mg_bobbing_bow_loons` | Mini-game: Bobbing Bow-loons |
| 62 | 62 | `mg_dorrie_dip` | Mini-game: Dorrie Dip |
| 63 | 63 | `mg_swinging_with_sharks` | Mini-game: Swinging with Sharks |
| 64 | 64 | `mg_swing_n_swipe` | Mini-game: Swing 'n' Swipe |
| 65 | 65 | `mg_stardust_battle` | Mini-game: Stardust Battle |
| 66 | 66 | `mg_game_guys_roulette` | Mini-game: Game Guy's Roulette |
| 67 | 67 | `mg_game_guys_lucky_7` | Mini-game: Game Guy's Lucky 7 |
| 68 | 68 | `mg_game_guys_magic_boxes` | Mini-game: Game Guy's Magic Boxes |
| 69 | 69 | `mg_game_guys_sweet_surprise` | Mini-game: Game Guy's Sweet Surprise |
| 70 | 70 | `mg_dizzy_dinghies` | Mini-game: Dizzy Dinghies |
| 71 | 71 | `party_board_launcher` | Battle Royal board dispatcher: enters the board, returns, pops the scene stack |
| 72 | 72 | `board_chilly_waters` | Battle Royal board: Chilly Waters |
| 73 | 73 | `board_deep_bloober_sea` | Battle Royal board: Deep Bloober Sea |
| 74 | 74 | `board_spiny_desert` | Battle Royal board: Spiny Desert |
| 75 | 75 | `board_woody_woods` | Battle Royal board: Woody Woods |
| 76 | 76 | `board_creepy_cavern` | Battle Royal board: Creepy Cavern |
| 77 | 77 | `board_waluigis_island` | Battle Royal board: Waluigi's Island |
| 78 | 78 | `party_board_tutorial` | Battle Royal rule map |
| 79 | 79 | `party_board_results` | Battle Royal end of game: bonus stars and winner |
| 80 | 80 | `party_bowser_event` | Bowser space event |
| 81 | 81 | `party_last_five_turns` | Last Five Turns event |
| 82 | 82 | `party_mushroom_genie` | Mushroom Genie item event |
| 83 | 83 | `party_board_opening` | Battle Royal opening on a normal board |
| 84 | 84 | `party_tutorial_opening` | Battle Royal opening on the rule map |
| 85 | 85 | `party_results_table` | Battle Royal final results table |
| 86 | 86 | `debug_animation_test` | Character animation viewer |
| 87 | 87 | `debug_animation_test_alt` | Second, smaller animation viewer (0.87 similar to 86) |
| 88 | 88 | `boot_logos` | Nintendo, Hudson and N64 logo sequence |
| 89 | 89 | `debug_save_setup` | Debug scene that sets story, mini-game and unlock save data |
| 90 | 90 | `duel_board_launcher` | Duel board dispatcher, code identical to 71 after masking |
| 91 | 91 | `duel_gate_guy` | Duel board: Gate Guy |
| 92 | 92 | `duel_arrowhead` | Duel board: Arrowhead |
| 93 | 93 | `duel_pipesqueak` | Duel board: Pipesqueak |
| 94 | 94 | `duel_blowhard` | Duel board: Blowhard |
| 95 | 95 | `duel_mr_mover` | Duel board: Mr. Mover |
| 96 | 96 | `duel_backtrack` | Duel board: Backtrack |
| 97 | 97 | `duel_board_tutorial` | Duel rule map |
| 98 | 98 | `duel_board_results` | Duel end of game |
| 99 | 99 | `duel_results_table` | Duel final results table |
| 100 | 100 | `duel_board_opening` | Duel opening on a normal board |
| 101 | 101 | `duel_tutorial_opening` | Duel opening on the rule map |
| 102 | 102 | `debug_player_viewer` | Text dump of the story record; the page for the four players is never started |
| 103 | 103 | `save_corrupted_notice` | Message pictures (MainFS 32/0 to 32/4) shown at boot when save data was erased |
| 104 | 104 | `minigame_stage_select` | Stage and point-target selection before some mini-games |
| 105 | 105 | `minigame_room` | Mini-Game Room |
| 106 | 107 | `chance_time` | Chance Time |
| 107 | 108 | `story_scenes_1` | Story mode cutscenes, pack 1 (3 sub-scenes) |
| 108 | 109 | `story_scenes_2` | Story mode cutscenes, pack 2 (5 sub-scenes) |
| 109 | 110 | `story_scenes_3` | Story mode cutscenes, pack 3 (2 sub-scenes) |
| 110 | 111 | `story_scenes_4` | Story mode cutscenes, pack 4 (2 sub-scenes) |
| 111 | 112 | `story_scenes_5` | Story mode cutscenes, pack 5 (2 sub-scenes) |
| 112 | 113 | `minigame_instructions` | Mini-game explanation screen, also picks the results scene |
| 113 | 114 | `minigame_results_battle_royal` | Mini-game results, Battle Royal |
| 114 | 115 | `minigame_results_game_guy` | Game Guy mini-game results |
| 115 | 116 | `minigame_results_duel` | Mini-game results, duel |
| 116 | 117 | `minigame_results_battle` | Mini-game results, Battle: shares out the coin pot by placement |
| 117 | 118 | `story_dispatcher` | Story mode step dispatcher |
| 118 | 119 | `debug_message_check` | Message viewer |
| 119 | 120 | `castle_grounds` | Castle Grounds hub |
| 120 | 121 | `game_setup` | Player, character and map setup |
| 121 | 122 | `file_select` | Save file selection |
| 122 | 123 | `title_and_opening` | Title screen and opening story |
| 123 | 124 | `peachs_castle` | Inside Peach's Castle: sound room, records, options |
| 124 | 125 | `staff_credits` | Staff credits |
| 125 | 126 | `story_rating` | Story mode rating after a win |
| 126 | 127 | `empty_sample` | Table slot with no content |
| 127 | 128 | `debug_menu_full` | Debug menu, full rough list |
| 128 | 129 | `engine_party_board` | Battle Royal board engine (shared code) |
| 129 | 130 | `engine_duel_board` | Duel board engine (shared code) |
| 130 | 131 | `engine_minigame` | Mini-game support code (shared code) |
|  | 106 | `language_select` | Language selection screen (Europe only) |

## Overlays that nothing reaches

This is from a static search for scene numbers passed to the scene functions, plus
the board tables in the two board engines. A scene number computed in a way the
search does not follow would be missed.

| USA index | What | USA | Prototype |
|---|---|---|---|
| 0 | tidied debug menu | no caller found | button held at boot |
| 127 | full debug menu | no caller found | button held at boot |
| 102 | story record viewer | no caller found | button held at boot |
| 89 | save data setup | no caller found | button held at boot |
| 87 | second animation viewer | no caller found | no caller found |
| 86 | animation viewer | full debug menu only | full debug menu only |
| 118 | message viewer | debug menus only | debug menus only |
| 126 | empty slot | full debug menu only | full debug menu only |

Europe matches USA here (add one to indices from 106), and so does Japan, except
that Japan's tidied menu leaves the message viewer entry blank.

Selecting `SAMPLE` in the full debug menu asks for the empty slot. Nothing is loaded, so
the menu, which is still in memory, starts again.

## The debug menus

Both menus are lists of 16-byte records: scene number, a constant 0x00640000, a
pointer to the label, and four flag bytes. Scene 1000 marks a blank entry.

| Menu | Records | USA | Europe | Japan | Prototype |
|---|---|---|---|---|---|
| Tidied | 80 | 0x80108BE4 | 0x80108AB4 | 0x800FD344 | 0x8010BA34 |
| Full | 100 | 0x80108C94 | 0x80108B64 | 0x800FD3F4 | 0x8010BAE4 |

The full lists of USA and the prototype are the same. Japan adds `LAST5TURN`
(scene 81). Europe adds `STAFF`, `MLANGSEL`, `MGROOM` and `MESS`.

The menu does not set the scene flags that choose a shared engine, so the mini-game
engine stays loaded. `RESULT3`, `CHANCE` and `RESULT` need a board engine and crash; see
[emulator-tests.md](emulator-tests.md).

## Story scenes

Story mode runs through 15 steps. `story_dispatcher` (117) picks the overlay with
the jump table at `0x80105B40` and writes the number of the sub-scene; the result
screens turn the finished stage into the next step (`story_rating`,
`0x8010A9C8`). Each scene plays before the stage in the last column. Message
numbers are string ids.

| Step | Overlay / sub-scene | What happens | Messages | Then |
|---|---|---|---|---|
| 1 | 122 | opening | | Chilly Waters |
| 2 | 108 / 1 | Wit Stamp disputed (Wario) | `5A0F`-`5A13` | Gate Guy |
| 3 | 107 / 0 | Wit Stamp awarded | `5A14`-`5A1E` | Deep Bloober Sea |
| 4 | 108 / 2 | Kindness Stamp disputed (Yoshi) | `5A1F`-`5A22` | Arrowhead |
| 5 | 107 / 1 | Kindness Stamp awarded | `5A23`-`5A2C` | Spiny Desert |
| 6 | 108 / 3 | Strength Stamp disputed (Donkey Kong) | `5A2D`-`5A30` | Pipesqueak |
| 7 | 107 / 2 | Strength Stamp awarded | `5A31`-`5A37` | Woody Woods |
| 8 | 108 / 4 | Love Stamp disputed (Peach) | `5A38`-`5A3B` | Blowhard |
| 9 | 111 / 0 | Love Stamp awarded | `5A3C`-`5A44` | Creepy Cavern |
| 10 | 109 / 1 | Courage Stamp disputed (Mario) | `5A45`-`5A48` | Mr. Mover |
| 11 | 111 / 1 | Courage Stamp awarded, Daisy claims the Beauty Stamp | `5A49`-`5A59` | Backtrack |
| 12 | 109 / 0 | Beauty Stamp awarded, Waluigi has the Mischief Stamp | `5A5A`-`5A6F` | Waluigi's Island |
| 13 | 110 / 0 | Mischief Stamp awarded, the star is the last opponent | `5A70`-`5A78` | final battle |
| 14 | 110 / 1 | ending | `5A79`-`5A7E` | |
| 15 | 108 / 0 | after a loss, asks whether to try again | `5A7F`-`5A82` | |

If the player is the usual rival, Luigi takes the part with messages
`5B00`-`5B4D`. Save flags `0x33` to `0x3F` record that scenes 2 to 14 were seen.

## Boot

The main segment normally starts scene 88 (logos), or 103 if the save data had to be
erased. Europe has an extra path to its language screen, 106. The prototype also
checks the controller first, unless the save data had to be erased:

| Held at boot (prototype) | Scene |
|---|---|
| A, B and Z | 127, full debug menu |
| A | 0, tidied debug menu |
| Z | 102, story record viewer |
| B | 89, save data setup, only if a byte at 0x800CEF18 is 0x91; otherwise 88 |

In the prototype, overlay 103 has the same A button check when it leaves its
message. That is the only code difference between the two USA builds' overlays.
