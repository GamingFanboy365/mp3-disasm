# Main segment (USA)

The main segment is the resident part of the game: everything that is not an
overlay. This page covers its layout, the boot flow, the services the overlays rely
on, and the code in it that never runs. All addresses are for the USA version.
Symbol names are those in `config/us/symbol_addrs.txt`; the library functions
carry their SDK names, the rest are ours.

| | ROM | RAM |
|---|---|---|
| CPU code | `0x1000`-`0x8FCF0` | `0x80000400`-`0x8008F0F0` |
| [RSP microcode](rsp.md) | `0x8FCF0`-`0x96D20` | `0x8008F0F0`-`0x80096120` |
| Data | `0x96D20`-`0xA96F0` | `0x80096120`-`0x800A8AF0` |
| BSS | - | `0x800A8AF0`-`0x800D6B70` |

`ram = rom + 0x7FFFF400`. The lower overlay slot starts right after the BSS.

## Address map

Module boundaries are where the subject of the code changes. They are not proven
object file boundaries.

| RAM | Module |
|---|---|
| `80000400` | Entry point, boot, idle thread |
| `800007FC` | Hudson audio driver: loading, music player, effect player |
| `80008320` | Audio thread and sample DMA, in the form of the SDK's audio manager |
| `80008DD0` | Controllers |
| `80009AC0` | MainFS |
| `8000A230` | Decompressors |
| `8000B0A0` | Loading wrappers, random numbers, overlay loader, simple sprite objects |
| `8000C210` | EEPROM access |
| `8000CBA0` | Particle emitters and pools |
| `8000DC24` | Sphere and triangle tests |
| `8000E3C0` | Main processes |
| `8000EA10` | Graphics thread |
| `8000F0A0` | HMF model parser |
| `80012220` | Cameras |
| `80013390` | Particle system (faces of a model become camera-facing particles), then the model engine: skinning, lights, motion, materials |
| `800354A0` | Main thread, heap wrappers, saved values and flags |
| `800360D0` | Heap allocator |
| `80036380` | Message bank |
| `80036610` | Banners: START, FINISH, WON, NEW RECORD, timers and similar lettering |
| `800453BC` | Mini-game pause, character voices tied to motions, light editor |
| `80047160` | Scene objects and object processes |
| `80048128` | Scene manager, pause, sound wrappers |
| `8004B340` | Views and screen helpers |
| `8004D410` | Performance meter, ROM DMA, debug text |
| `8004EB20` | Processes |
| `8004F290` | Save packing and checks |
| `80050F50` | Scheduler |
| `80051750` | SI manager thread |
| `80052330` | Sprites |
| `8005A32C` | Rumble |
| `8005A6B0` | Message windows |
| `80061B50` | Screen fades |
| `80066500` | `setjmp`, `longjmp` |
| `8006B6FC` | n_audio library |
| `80071B50` | 64DD boot code |
| `80072020` | libultra |
| `800733E0` | libaudio |
| `80078BA0` | libultra, libgultra, C library |
| `80084A30` | Remote debugger (rmon), more libultra |
| `80087840` | C maths and string functions |
| `800880D0` | Vector, matrix and trigonometry library, angles in degrees |

Both libaudio and n_audio are linked. The game's own players sit on n_audio.

### Banners

`banner_create` fills one of 8 slots with one of 38 types. Types 3 to 9 are START
and 14 to 20 FINISH, one for each kind of mini-game: 4-player, 1-vs-3, 2-vs-2, duel,
battle, item and Game Guy. The others are WON with one to four names, LOST, NEW
RECORD, READY and GO, the timer, and pictures for FINISH, TIME UP, GOAL, DRAW and
GAME OVER.

### Screen fades

| Type | Shape | Type | Shape |
|---|---|---|---|
| 0 | blinds | 7 | Koopa |
| 1 | circle | 8 | Goomba |
| 2 | stars | 9 | Shy Guy |
| 3 | Bowser | `0xA` | Toad with a dice head |
| 4 | `?` | `0xB` | plain |
| 5 | `!` | `0xC` | Boo |
| 6 | Toad | `0xFE` | captured screen |

## Boot flow

1. `entrypoint` (`80000400`) clears the BSS, sets the stack to `0x800D0300` and
   jumps to `boot_main`.
2. `boot_main` (`80000460`) initialises libultra, registers the pre-NMI event,
   clears three framebuffers and starts thread 1.
3. `idle_thread` (`800004D0`) starts thread 3, drops its own priority to 0 and spins.
4. `main_thread` (`800354A0`) sets up, in order:
   - the scheduler, with VI mode 2 on an NTSC console and `0x1E` otherwise
   - the two heaps
   - the graphics thread (3 framebuffers, 2 tasks), performance meter, SI manager,
     controllers, rumble and ROM DMA
   - MainFS at ROM `0x557E20`
   - the process system, whose first process is `game_main_process`
5. `main_thread` then loops on the scheduler's messages. On a retrace, if at least
   two have passed since the last frame, it reads the controllers and calls
   `prc_run_all(1)`. This gives the usual 30 frames per second. A pre-NMI message
   ends the loop.
6. `game_main_process` (`8000E3C0`) sets up fades, models, one camera, debug text
   and the message bank at ROM `0x1209850`. It creates three permanent processes,
   loads the save, requests the first scene, starts the audio driver and ends.

| Process | Priority | Work |
|---|---|---|
| `gfx_begin_process` | `0xF000` | Starts the display list |
| `scene_main_process` | `0x4000` | Runs `scene_main_loop` |
| `gfx_draw_process` | `0x1000` | Updates sprites and draws the models |

The first scene is `0x58` with flags `0x84` when `save_init` returns 0, and `0x67`
with flags `0x82` when it does not.

## Memory

| Heap | Start | Size | Functions |
|---|---|---|---|
| Main | `0x80140000` | `0x1A0000` | `heap_*` |
| Temporary | `0x80128000` | `0x18000` | `heap_temp_*` |
| Audio | `0x802E0000` | `0x80000` | used only by the audio driver |

The first two share an allocator (`800360D0`). Blocks have a 16-byte header: size, a
magic byte `0xA5`, a used flag, and the previous and next blocks. `heap_create` takes
the heap address and size, `heap_block_alloc` the heap and a byte count. The `mem_*`
functions add a tag to allocations from the main heap, so that everything with one
tag can be freed at once or a few frames later.

## Processes

Game code runs as cooperative processes, switched with `setjmp` and `longjmp` inside
the main thread.

- `prc_create(function, priority, stack size, extra heap)` returns the process. A
  stack size of 0 means `0x800`. Each process has a private heap that holds its stack.
- The list is kept in priority order, and `prc_run_all` runs higher values first.
- `prc_sleep(frames)` and `prc_vsleep()` (one frame) yield. A process that never
  yields stops the game.
- Processes can have children. `prc_wait_children` sleeps until they are gone, and
  killing a parent kills them.
- A killed process is resumed at `prc_end`, which runs its destructor and frees it.

| Offset | Field |
|---|---|
| `00`, `04` | next, previous |
| `08`, `0C` | first child, parent |
| `10`, `14` | siblings |
| `18` | private heap |
| `1C` | state: 0 ready, 1 sleeping, 2 waiting for children, 3 dying |
| `1E` | bit 0: paused |
| `20` | priority |
| `24` | frames left to sleep |
| `28` | top of stack |
| `2C` | saved registers |
| `88` | destructor |
| `8C` | user pointer |

Scenes normally use `obj_process_create`, a wrapper that also records the process in
a table so the scene's processes are cleaned up with it.

## Scenes and overlays

A scene number is an index into the overlay table at `0x800962F4`. See
[overlays.md](overlays.md) for the table and the list of scenes.

| Function | Arguments | Effect |
|---|---|---|
| `scene_goto` (`80048228`) | scene, event, flags | Requests a scene |
| `scene_push` (`80048128`) | scene, event, flags | Same, and adds it to the history |
| `scene_return` (`8004819C`) | levels | Goes back that many history entries |
| `scene_set_history` (`80048460`) | level, scene, event, flags | Edits an entry |
| `overlay_load` (`8000B2C4`) | overlay index | Copies the overlay from ROM and clears its BSS |
| `shared_overlay_load` (`8000B1A0`) | bank, parts | Same for one of the three shared engines |

A request only stores the values and sets `scene_change_pending`. The current scene
is remembered as `scene_previous`, unless it is 0 or `0x7F`. The change itself happens
in `scene_main_loop` (`80048504`): it cleans up the old scene, resets the graphics
state, calls `shared_overlay_select`, then `overlay_load(scene_current)`, and jumps to
`0x801059A0`, the start of the upper slot. This is the only call to `overlay_load`.

The scene receives no arguments. It reads them from globals.

| Global | Contents |
|---|---|
| `800CE200` | current scene |
| `800A1756` | previous scene |
| `800A1764` | event, used by a scene to choose what it does |
| `800A1766` | flags |
| `800A1768` | history depth. A push is refused at 12 |
| `800D2010` | history: scene (32 bits), event (16), flags (16) |

`scene_goto` also reads three graphics buffer sizes for each scene from a table at
`0x800A1920`, eight bytes per scene.

Scene flags understood so far:

| Flag | Meaning |
|---|---|
| `0x0001`, `0x0004` | use shared engine bank 2 |
| `0x0002` | use shared engine bank 0 |
| `0x4000` | use shared engine bank 1 |
| `0x0040`, `0x0080` | 2 or 3 framebuffers |
| `0x0100`-`0x1000` | sound setup 1 to 5 |
| `0x2000` | keep the current sound setup |

With `0x0002` or `0x0004` the sound setup comes from a per-stage table instead. Banks
0, 1 and 2 are overlay table entries 128, 129 and 130. If the bank is already loaded,
only its data and BSS are restored, not its code.

## 64DD boot code

`80071B50`-`80072020` is a leftover for starting a 64DD disk. Part of it is encrypted
in the ROM, so a plain disassembly of `80071C8C`-`80072020` (ROM `0x7288C`-`0x72C20`)
is meaningless. `tools/make_config.py` decodes it before the split.

`leo_boot_decrypt` (`80071B50`) undoes this in place:

1. The key is the low byte of the sum of the four bytes of the address `0x80071C8C`:
   `0x80 + 0x07 + 0x1C + 0x8C = 0x12F`, so `0x2F`.
2. In each 32-bit word, the key is subtracted from byte 2 and added to byte 3. The
   upper half of each word is not changed.
3. This is done for `0x344` bytes at `80071C8C` and `0x50` bytes at `80071FD0`. The
   caches are updated after each.
4. It calls `80071C8C` with its own argument.

Because the key comes from the address, moving the code changes the key.

The decrypted function clears the decryption code, stops if the console is shutting
down, waits for the RSP, DMA and VI to finish, resets the PI and the interrupt
registers and clears the RSP memory. It then clears itself and calls `80071FD0`,
which invalidates the caches and jumps to the address given as the argument.

Nothing calls it. There is no `jal` to `80071B50` in the main segment or any overlay,
and its address appears once, in the table described next.

## Unused code

Of the 1805 functions found in the main segment, 205 below `0x80071B00` (that is,
outside the libraries that follow) have no reference at all: no `jal`, no address
built in code, no pointer in data, in the main segment or any overlay. This is a
static search, so an address computed in some other way would be missed.

| Address | Size | Function |
|---|---|---|
| `80048EE8` | `0xAC8` | A pause menu drawn with the debug text ("- PAUSE -" and a `>` cursor) |
| `80062A30` | `0xA24` | Fading out with a mosaic of the screen |
| `80052A90` | `0x348` | Inserting members into a sprite group |
| `8006E4A0` | `0x298` | n_audio sequence function, not identified |
| `80055DBC` | `0x238` | Another way to load sprite data |
| `80009F64`-`8000A228` | `0x2C4` | Reading a MainFS file as a stream: open, close, get byte, read, seek |
| `800528EC` | `0x1A4` | Removing members of a sprite group |
| `80070030` | `0x17C` | Creating the n_audio sequence player for uncompressed sequences |
| `8000C538` | `0x100` | Writing any range of the EEPROM |
| `8004DCFC`, `8004DFE4` | `0xD8` | Removing and replacing debug text |
| `80047F50` | `0xB8` | Creating a child object process |
| `8004F23C`, `8004F26C` | `0x4C` | Allocating from and freeing to a process's private heap |
| `80035974` | `0x2C` | Resizing a block in the temporary heap |

`8000A028`, get byte, does have one caller: the unused read function.

At `0x80096120`, the start of the data, is a table of 116 words, 113 of which are the
addresses of maths, C library and system functions. Nothing refers to the table. It
probably kept those functions in the build for the overlays' benefit, whether or not
anything used them.
