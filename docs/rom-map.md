# ROM map

Offsets are for the big-endian image. `vram = rom + 0x7FFFF400` inside the main
segment.

| Region | USA | Europe | Japan | Prototype |
|---|---|---|---|---|
| Header, IPL3 | `0x0` | `0x0` | `0x0` | `0x0` |
| Main: CPU code | `0x1000` | `0x1000` | `0x1000` | `0x1000` |
| Main: [RSP microcode](rsp.md) | `0x8FCF0` | `0x8FB50` | `0x8ACE0` | `0x90830` |
| Main: data | `0x96D20` | `0x96B80` | `0x91D10` | `0x97860` |
| Overlay table | `0x96EF4` | `0x96D54` | `0x91EE4` | `0x97A34` |
| Overlays | `0xA96F0` | `0xA9570` | `0xA44E0` | `0xAA370` |
| MainFS | `0x557E20` | `0x55B9A0` | `0x5517F0` | `0x558AC0` |
| Extra table (9 files) | - | - | `0x11E4638` | - |
| Messages, first bank | `0x1209850` | `0x120D880` | `0x1206E00` | `0x120A4F0` |
| Backgrounds (HVQ) | `0x128CC60` | `0x1273E80` | `0x1287380` | `0x128D900` |
| Music, `MBF0` | `0x1881C40` | `0x1868E60` | `0x187C360` | `0x18828E0` |
| Sound effects, `SBF0` | `0x1A56870` | `0x1A3DA90` | `0x1A50F90` | `0x1A57510` |
| Reverb presets, `FXD0` | `0x1EFD040` | `0x1EE4260` | `0x1EF2CB0` | `0x1EFDCE0` |

The rest of the 32 MiB is `0xFF`.

## Overlay table

An array of nine words per overlay, in the order of NuSystem's
`NUPiOverlaySegment`: ROM start, ROM end, load address, then start and end of
text, data and BSS. The European ROM has 132 entries, the others 131. One entry
near the end is empty in every version. The last three share a lower load
address and are the shared engines that the remaining overlays run on top of.

## Filesystems

MainFS, the message banks and the background store all use the same table:

```
u32 count
u32 offset[count]      relative to the start of the table
```

MainFS nests it: 104 directories, each a table of files. The game names a file
with one 32-bit id, `directory << 16 | file`. Offsets are aligned to 2 bytes.
The MainFS contents of the prototype and the USA release are identical.
