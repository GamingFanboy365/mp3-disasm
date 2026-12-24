# RSP microcode

Between the CPU code and the data of the main segment lie the programs for the
RSP, the N64's signal processor. The block is `0x7030` bytes long and
byte-identical in all four versions. `tools/rsp.py` disassembles it into
`asm/<version>/main/rsp.s` during setup.

| Program | ROM (USA) | RAM (USA) | Size | Role |
|---|---|---|---|---|
| `rspboot` | `0x8FCF0` | `0x8008F0F0` | `0xD0` | loads the program of a task |
| F3DEX2 | `0x8FDC0` | `0x8008F1C0` | `0x1390` | graphics, the default |
| F3DEX2.NoN | `0x91150` | `0x80090550` | `0x1390` | graphics, for models that ask for it |
| F3DLX2.Rej | `0x924E0` | `0x800918E0` | `0x1190` | graphics, for models that ask for it; drops triangles that would need clipping |
| S2DEX2 | `0x93670` | `0x80092A70` | `0x18C0` | sprites and backgrounds, apparently unused |
| L3DEX2 | `0x94F30` | `0x80094330` | `0x1190` | lines |
| `n_aspMain` | `0x960C0` | `0x800954C0` | `0xC60` | audio synthesis |

The graphics programs identify themselves in the data as version 2.08, "fifo".
Start addresses in the other versions are in the [ROM map](rom-map.md).

## Which program draws what

`gfx_ucode_entries` lists the code and data address of each graphics program:

| Index | Program |
|---|---|
| 0, 5 | F3DEX2 |
| 1, 6 | F3DEX2.NoN |
| 2, 7 | F3DLX2.Rej |
| 3 | S2DEX2 |
| 4 | L3DEX2 |

Bits `0x1C00` of a model's attribute flags hold the index, so each model picks its
own program. `model_set_ucode` changes it. When the next model needs another
program, the drawing code ends the display list and submits it as a task of its own.

The indices were recorded in the USA release while 79 entries of the debug menu
ran for about seven seconds each:

| Program | Entries that used it |
|---|---|
| F3DEX2 | 79 |
| F3DEX2.NoN | 79 |
| F3DLX2.Rej | 23 |
| L3DEX2 | 1, the fishing line in Hand, Line and Sinker |
| S2DEX2 | 0 |

No model load or attribute change with a fixed value asks for S2DEX2 either. About
one call in five takes its flags from a variable, so this is strong evidence but
not proof.

## Reading the listing

A graphics program is larger than the instruction memory it runs in (`0x1000`
bytes), so it swaps parts of itself in and out:

| Segment | Runs at | Content |
|---|---|---|
| `start` | `0x1080` | start-up; overwritten by `ovl1` |
| `main` | after `start` | the resident part, with the DMA routines at its end |
| `ovl0` | `0x1000` | end of a task, yielding, loading another program |
| `ovl1` | `0x1000` | further command handlers |
| `ovl2` | `0x12D8` | F3DEX2 only: replaces part of `main` |
| `ovl3` | `0x16C8` | S2DEX2 only: replaces part of `main` |

- `<program>_cmd_<name>` is the handler of a display list or audio command, taken
  from the jump table in the program's data. A handler shared by several commands
  carries the name of one of them, or `sync`, `rdp` or `set_image`.
- `<program>_<segment>_<name>` is a routine or loop inside the program. The names are
  our own descriptions, from reading the code; `tools/mp3/rsp_names.py` holds them.
  The same work has the same name in every graphics program.
- 21 labels keep their address in instruction memory instead, such as
  `s2dex2_main_1278`. They only skip a few instructions, or their purpose is unclear.
- GNU `as` does not know the vector instructions. `tools/rsp.inc` defines them and
  explains the notation.
- `bne $6, $0, . + 4 + (0x5 << 2) # label` is a branch into another segment. The label
  is the code expected there at that moment.

The audio program is the n_audio variant with 16 command slots. Slots 7, 8 and 14
have no handler. The program also holds a
filter with eight coefficient vectors, whose output feeds back into the next samples
(`aspmain_text_recursive_filter`, `0x04001658`), but no slot points to it.

## How the programs work

**Command loop.** `load_display_list` copies `0xA8` bytes of the display list at a
time and `next_command` jumps through the table. Handlers return to `next_command`,
or to `flush_then_next_command` after writing RDP commands. `flush` sends those to a
ring buffer in main memory and waits while it is full.

**Leaving.** `ovl0_leave` is loaded at the end of a task, when the CPU asks the task to
yield, and to start another program. In the last case it returns into the new
program, which has just overwritten it.

**Vertices.** `vertices_transform` and `vertices_project` handle two vertices per round.
`vertices_update_mvp` first multiplies the matrices, if one has changed.

**Lighting and clipping.** In F3DEX2 they share the memory at `0x12D8`, so a model
with lighting that also needs clipping makes the program swap them again and again.
`load_lighting` and `load_clipping` do the swap. F3DLX2.Rej cannot clip, which
leaves room to keep its lighting loaded.

**Triangles.** `clip_triangle` cuts a triangle at one plane after another and draws what
is left as a fan. `triangle_draw` drops hidden triangles and computes the edges, then
`triangle_gradients` the change of colour, texture and depth across it. F3DLX2.Rej
prepares two triangles at once.

**Lines.** L3DEX2 draws a triangle as three lines (`triangle_outline`). `line_draw` treats
lines wider than they are high separately (`line_wide`), and horizontal ones again.

**Backgrounds.** S2DEX2 draws a background in strips that fit texture memory. The
`_seam` routines handle the strip where the image wraps around. The scaled version
(`bg_1cyc`) is in `ovl3`; the `reload_for_` routines bring back the code it replaced.
