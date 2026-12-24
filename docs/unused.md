# Unused content

What the ROMs contain but the game does not appear to use. Some of these leads
had been documented by the community before; each one listed here was checked
again against the ROMs.

"Nothing refers to it" is the result of a static search: no call, pointer or
literal was found. A reference computed at run time could be missed. The menus,
hidden scenes and bugs below were also run: see [emulator-tests.md](emulator-tests.md).
Sprites and models have their own page: [unused-assets.md](unused-assets.md).

## Code

| What | USA | Europe | Japan | Prototype |
|---|---|---|---|---|
| Developer pause menu | `0x80048EE8` | `0x80048F28` | `0x80048DD0` | `0x800499B8` |
| Memory box (test for its flag) | `0x8004853C` | `0x8004857C` | `0x8004842C` | `0x80048FFC` |
| TV safe frame (test for its flag) | `0x8004E30C` | `0x8004E34C` | `0x8004E1AC` | `0x8004EDDC` |

- **Developer pause menu.** Items `CANCEL RESET LIGHT INFO MUSSTP SE STP`.
  Nothing refers to it in any version; the game uses a different pause menu.
  Every item works when the function is called.
- **Memory box.** Shows the counts `OVL`, `OBJ` and `PRC` and heap use. Only the
  unused pause menu can turn it on.
- **TV safe frame.** Four one-pixel lines, x 24 to 296 and y 16 to 224. Also
  only enabled by the unused pause menu, where the C buttons change its colour.
- **Sprite microcode.** S2DEX2, an RSP program of `0x18C0` bytes for sprites and
  backgrounds, is in the table of graphics programs, but nothing was found that asks
  for it. See [rsp.md](rsp.md).
- **Audio filter.** The audio microcode holds a recursive filter that no audio command
  reaches. See [rsp.md](rsp.md).
- **Character locks.** The setup screen refuses characters 3 and 7 unless save
  flags `0x2E` and `0x2F` are set, but creating a save always sets both.

### Unreferenced functions in the main segment

In the USA version 205 functions below `0x80071B00` have no call, no pointer and
no address built in code, in the main segment or any overlay. Many are library
leftovers. The notable ones, also described in
[main-segment.md](main-segment.md):

| Address | What it does |
|---|---|
| `0x80009F64`-`0x8000A228` | stream reader for MainFS files: open, close, read, seek |
| `0x8000C538` | writes any range of the EEPROM |
| `0x80035974` | resizes a block in the temporary heap |
| `0x80047F50` | creates a child object process |
| `0x8004DCFC`, `0x8004DFE4` | remove and replace debug text |
| `0x8004F23C`, `0x8004F26C` | allocate and free on a process heap |
| `0x800528EC` | removes sprite group members |
| `0x80055DBC` | another sprite data loader |
| `0x80052A90` | inserts members into a sprite group |
| `0x80062A30` | screen fade that dissolves into a mosaic |
| `0x8000CAC0` | overwrites the signature at the start of the EEPROM, which invalidates all save data |
| `0x80019E84` | leak check: prints the memory blocks that are new since the last call |

Nothing refers to these either. The names are ours, from
`config/us/symbol_addrs.txt`:

- models: `model_change_attr_all`, `model_change_named_object_attr`, `model_get_override_motion_time`, `model_get_override_motion_length`, `model_blend_object_vertices`, `model_blend_object_pair_vertices`, `model_burst_object_faces`, `model_set_object_vertex_color`, `model_change_motion_attr_select`, `model_is_lod_far`, `model_set_prim_env_color`, `model_disable_lighting`
- collision maps: `map_is_square`, `map_point_in_face`, `map_draw_rect`, `map_draw_circle`, `map_face_near_circle`, `map_face_list_seek`, `map_face_list_free`
- motions: `motion_set_frame_step`, `hmf_advance_color_animation`, `hmf_advance_motion`, `hmf_rewind_motion`, `hmf_motion_to_start`, `hmf_motion_to_end`, `hmf_get_motion_time`
- textures: `hmf_free_palettes`, `texture_replace_with_placeholder`, `texture_animation_get_frame_count`

A light editor (`0x80046728`) and a debug backdrop (`0x8004DF4C`) are called only
from the unused developer pause menu.

### In the overlays

USA addresses. Overlays share their address range, so the overlay name is part
of the location. "No caller" means no call or pointer in the disassembly.

| Overlay | Function | What it is |
|---|---|---|
| `engine_party_board` | `0x800DA810`, `0x800DA8BC` | waits for a given sequence of button presses, like a cheat code; no caller |
| `engine_party_board` | `0x800DA950` | prints two counters, `KMS:` and `KMC:`, for hidden star and coin spaces |
| `engine_minigame` | `0x800E04C8` | live editor for camera and movement constants |
| `chance_time` | `0x801086DC`, `0x801086F0` | start a cut scene in which the two host Toads raise trumpets; no caller |
| `mg_cheep_cheep_chase` | `0x8010A938`, `0x8010AF70` | second control scheme with alternating A and B. The switch, `0x8010E010`, is 0 in the ROM and nothing writes it |
| `mg_mpiq` | `0x8010C504`, `0x8010C558` | print `ENDLESS`. The flag at `0x8010C9F8` is read in eight places and only ever set to 0. Setting it gives a [working endless quiz](emulator-tests.md#endless-quiz) |
| `mg_tidal_toss` | `0x80108F08` | second version of the player setup; no caller |
| `mg_dizzy_dinghies` | `0x80106494` | camera move after the goal; no caller |
| all six duel maps | `0x80110C3C` in `duel_gate_guy` | Japanese debug menu for giving any of the twelve partners to either player. It opens on turn 1 only if player 1 has no partner at all, which normal play does not seem to allow. When forced, it opens an empty window and the game is stuck |
| `file_select` | `0x8010BE30`, `0x8010C25C` | updates for an 18-column keyboard that only the Japanese version calls |
| `story_rating` | `0x801083A4` | fills the story record with test values and opens the viewer |
| `debug_player_viewer` | `0x80105BB4` | page for the four player records; never started |
| `debug_message_check`, Japan only | `0x800FA724` | moves a window with the stick, turns it with L and R and enlarges it with Z, while a timer counts down; no caller |

Smaller leftovers without a caller:

- both board engines: setting the tab width of messages, and creating or
  replacing the face textures of a board character
- `engine_duel_board`: `0x800DCB04`, a second way to start the burst effect
- `mg_popgun_pick_off`, `mg_crowd_cover`, `mg_fowl_play`: reading back a record of
  the shared billboard code
- `game_setup`: looking up a model's material by texture name and setting a flag
  on it
- 32 functions in 23 overlays that are empty and that nothing refers to, named
  `unused_empty`

Camera test code, driven by a controller and often printing its values, is left
in these overlays: `mg_log_jam`, `mg_hide_and_sneak`, `mg_hyper_hydrants`,
`mg_curtain_call`, `mg_stacked_deck`, `mg_slap_down`, `mg_three_door_monty`,
`mg_merry_go_chomp`, `mg_cheep_cheep_chase`, `mg_rockin_raceway`,
`mg_bowser_toss`, `mg_silly_screws`, `mg_swinging_with_sharks`,
`minigame_stage_select`, `minigame_room` and `story_scenes_4`. Most of it has no
caller.

Two messages give away original names or limits: `Can't Find TextureName!
mSetupGetMpAttrIdx` in `game_setup`, and `BlockDelete Over` in
`mg_marios_puzzle_party`, after which the code loops forever.

### Scrambled 64DD code

`0x80071C8C`-`0x80072020` is stored scrambled in the ROM: two bytes of each
instruction are offset by a key taken from the block's own address. The routine
that would restore it, `0x80071B50`, is never called. Its address appears once,
in a table of 113 function pointers at `0x80096120` that nothing refers to. The
restored code sets the reset type to 2 and writes a country code to the start of
RAM, which fits handing control to a 64DD disk. The split shows it restored,
and the build scrambles it again.

## Scenes

The overlay numbers are those of the USA version; add one from 106 on for
Europe. See [overlays.md](overlays.md) for the evidence.

| Overlay | What it is | How it can be reached |
|---|---|---|
| 0, 127 | the two debug menus | not in the releases; boot shortcut in the prototype |
| 86, 87 | animation viewers | 86 from the debug menus; nothing refers to 87 |
| 89 | save setup, sets unlock flags | no caller found in the USA release; boot shortcut in the prototype |
| 102 | story record viewer | no caller found in the USA release; boot shortcut in the prototype |
| 118 | message viewer | debug menus |
| 126 | empty slot, labelled `SAMPLE` in the full debug menu; reruns the scene before it | debug menu |

The tidied menu has 80 entries and the full one 100.

## Text

- **Script of Mario Party 2.** Every language bank with 107 files holds the
  previous game's messages: `de`, `fr`, `it` and `es` in the USA, Japanese and
  prototype ROMs, and also `en` in the Japanese ROM. No ROM contains an Italian
  translation of Mario Party 3.
- **Unselectable banks.** The USA ROM also carries the complete Japanese script,
  but start-up code always selects English and no other direct write to the
  language was found. The Japanese ROM likewise always selects Japanese.
- 50 strings in the USA English bank and 37 in the Japanese bank are blank.

## Sound

- 47 of the 131 song slots hold the same two-note placeholder, and it is the
  only song that uses instrument bank 0. The slots are listed in
  [formats/audio.md](formats/audio.md).
- Songs 105 and 106 are identical, as are effect pairs 68/106, 118/122, 252/256
  and 268/270.

Whether each of the other songs and effects is played has not been traced.

## Pictures

- MainFS file 23/208 is a red "Now Printing" card that stands in for a mini-game
  screenshot. Entry 64 of the mini-game table refers to it; whether that entry
  can appear has not been traced.
- All 35 backgrounds are referenced.

## Code that does not do what it seems meant to

Found in the USA code and confirmed in an emulator
([how](emulator-tests.md#suspected-bugs)).

- **Board play counter** (`0x80035D1C`): limited to 999 but stored in one byte,
  so it wraps to 0 after 255.
- **LOST banner** (`0x8003E4A4`): reads the character from another field than the
  one `banner_create` fills, so it always says MARIO. The mini-game engine opens it
  for result kind 8; no mini-game was found that asks for that kind.
- **Sound reload** (`0x8004B2C0`): the check always answers no, so the reload in
  the scene loop never runs.
- **Rotation matrix** (`0x80018978`): one of the two terms in the first element has
  the wrong sign, which distorts the result when all three angles are used. It is
  only used for models with another rotation order, and there are none.
