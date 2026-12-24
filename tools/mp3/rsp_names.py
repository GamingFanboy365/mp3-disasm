"""Names of the routines and loops inside the RSP microcode.

They describe what the code does and are not Nintendo's. Each table maps a segment to
{address: name}. A label missing here would show its address instead.
"""

DMA = {0x1FB4: "load_overlay", 0x1FC8: "dma_wait", 0x1FCC: "dma_wait_loop", 0x1FD4: "return",
       0x1FD8: "dma_start", 0x1FDC: "dma_start_wait", 0x1FF8: "dma_start_write"}


def flush(base, wait_start, wait_wrap, wait_room, send):
    """The routine that hands finished RDP commands to the FIFO in main memory."""
    return {base - 0xC: "flush_then_next_command", base - 8: "flush_if_full", base: "flush",
            wait_start: "flush_wait_start", wait_wrap: "flush_wait_wrap", wait_room: "flush_wait_room",
            send: "flush_send"}


F3D_START = {0x10C4: "check_fifo", 0x10FC: "reset_fifo", 0x111C: "store_fifo_pointer",
             0x1130: "relocate_overlays", 0x1168: "load_ovl1"}
F3D_LOOP = {0x1178: "load_display_list", 0x1190: "wait_then_next_command", 0x1194: "next_command"}
F3D_FLUSH = flush(0x1264, 0x1288, 0x1298, 0x12A8, 0x12BC)
OVL0 = {0x1000: "leave", 0x1060: "yield", 0x1084: "task_done", 0x1088: "stop"}
F3D_OVL1 = {0x1008: "jump_display_list", 0x1020: "store_dl_depth", 0x1040: "store_word",
            0x1068: "popmtx_store", 0x1078: "mtx_multiply", 0x1088: "multiply_matrices",
            0x108C: "multiply_rows", 0x10A0: "multiply_term", 0x1118: "mtx_load", 0x1124: "movemem_load"}

F3DEX2 = {
    "start": F3D_START,
    "main": {
        **F3D_LOOP, **F3D_FLUSH, **DMA, 0x1224: "segmented_to_physical",
        0x12D8: "load_lighting", 0x12E4: "clip_triangle", 0x1308: "clip_plane", 0x1320: "clip_edge",
        0x134C: "clip_intersect", 0x1478: "clip_store_vertex", 0x1494: "clip_next_edge",
        0x14A8: "clip_plane_done", 0x14C4: "clip_draw_fan", 0x14EC: "clip_done",
        0x1534: "vertices_update_mvp", 0x1550: "vertices_load_mvp", 0x15A4: "vertices_transform",
        0x15E8: "vertices_project", 0x176C: "load_viewport", 0x17C4: "triangle_fetch",
        0x17F4: "triangle_draw", 0x190C: "triangle_flat_shade", 0x1938: "triangle_edges",
        0x1AA4: "triangle_gradients", 0x1C2C: "triangle_without_depth", 0x1C50: "culldl_next_vertex"},
    "ovl0": OVL0,
    "ovl1": F3D_OVL1,
    "ovl2": {0x12D8: "lighting", 0x12E4: "load_clipping", 0x12F4: "lighting_prepare",
             0x1350: "transform_light", 0x1398: "normalize_light", 0x13D8: "light_vertices",
             0x13F0: "add_lights", 0x1454: "texture_from_normal", 0x14B8: "last_light"}}

F3DLX2_REJ = {
    "start": {**F3D_START, 0x1130: None, 0x1148: "relocate_overlays"},
    "main": {
        **F3D_LOOP, **F3D_FLUSH, **DMA, 0x1224: "segmented_to_physical",
        0x12D8: "lighting", 0x133C: "transform_light", 0x1384: "normalize_light",
        0x13C4: "light_vertices", 0x13DC: "add_lights", 0x1440: "texture_from_normal",
        0x14A4: "last_light", 0x150C: "vertices_update_mvp", 0x1528: "vertices_load_mvp",
        0x15D0: "vertices_transform", 0x1614: "vertices_project", 0x18B0: "triangle_draw",
        0x18EC: "triangle_flat_shade", 0x1918: "triangle_edges", 0x1A38: "triangle_gradients",
        0x1BB4: "triangle_second", 0x1C20: "culldl_next_vertex"},
    "ovl0": OVL0,
    "ovl1": F3D_OVL1}

L3DEX2 = {
    "start": {**F3D_START, 0x1130: None, 0x113C: "relocate_overlays"},
    "main": {
        **F3D_LOOP, **flush(0x1298, 0x12BC, 0x12CC, 0x12DC, 0x12F0), **DMA,
        0x122C: "segmented_to_physical", 0x1260: "store_scissor",
        0x1360: "vertices_load_mvp", 0x13B4: "vertices_transform", 0x13E8: "vertices_project",
        0x156C: "load_viewport", 0x15D8: "triangle_outline", 0x1638: "line_draw",
        0x1668: "clip_plane", 0x1694: "clip_intersect", 0x17B8: "clip_store_vertex",
        0x17D0: "clip_next_plane", 0x17D8: "line_sort", 0x1804: "line_shade",
        0x182C: "line_flat_shade", 0x1844: "line_slopes", 0x193C: "line_wide",
        0x19EC: "line_horizontal", 0x19F0: "line_near_horizontal", 0x1A2C: "line_write_edges",
        0x1A88: "line_write_texture", 0x1AB8: "line_write_depth", 0x1AF0: "line_start_values",
        0x1B3C: "culldl_next_vertex"},
    "ovl0": {0x1000: "leave", 0x106C: "yield", 0x1090: "task_done", 0x1094: "stop"},
    "ovl1": F3D_OVL1}

S2DEX2 = {
    "start": {0x10D0: "check_fifo", 0x1108: "reset_fifo", 0x1128: "store_fifo_pointer",
              0x113C: "relocate_overlays"},
    "main": {
        **flush(0x1654, 0x1678, 0x1688, 0x1698, 0x16AC), **DMA,
        0x1180: "load_ovl1", 0x1190: "load_display_list", 0x11A8: "wait_then_next_command",
        0x11AC: "next_command", 0x11E4: "store_scissor",
        0x1278: "bg_copy_check_visible", 0x1394: "bg_copy_limit_rows", 0x13A4: "bg_copy_load_type",
        0x13C4: "bg_copy_build_commands", 0x1400: "bg_copy_strip_load_size", 0x143C: "bg_copy_short_block",
        0x161C: "loadtxtr_write_load", 0x1CC8: "rectangle_next_tile",
        0x1318: "bg_copy_image_address", 0x13E8: "bg_copy_part", 0x1404: "bg_copy_strip",
        0x144C: "bg_copy_draw_strip", 0x149C: "bg_copy_seam", 0x1544: "bg_copy_after_seam",
        0x15C4: "loadtxtr_load", 0x1640: "loadtxtr_second_command",
        0x1818: "sprite_set_tile", 0x18C8: "sprite_triangle", 0x1BBC: "rectangle_clip",
        0x1CE8: "rectangle_write", 0x1D88: "rectangle_apply_matrix"},
    "ovl0": OVL0,
    "ovl1": {0x1000: "dma_io", 0x1074: "store_dl_depth", 0x1154: "segmented_to_physical"},
    "ovl3": {
        0x16C8: "reload_for_sprite", 0x16E8: "reload_for_loadtxtr_sprite", 0x16F4: "bg_1cyc",
        0x1784: "bg_1cyc_clip", 0x17D4: "bg_1cyc_start_position", 0x1A80: "bg_1cyc_seam_load_top",
        0x1A90: "bg_1cyc_seam_split_row", 0x1AD0: "bg_1cyc_seam_load_split_row",
        0x1B08: "bg_1cyc_seam_bottom", 0x1B24: "bg_1cyc_seam_load_bottom",
        0x1D4C: "bg_1cyc_limit_strip", 0x1D90: "bg_1cyc_load_and_draw",
        0x1800: "bg_1cyc_wrap_x", 0x181C: "bg_1cyc_wrap_y", 0x1834: "bg_1cyc_scale",
        0x19CC: "bg_1cyc_load_at", 0x19E4: "bg_1cyc_write_load", 0x1A18: "bg_1cyc_load_strip",
        0x1A4C: "bg_1cyc_load_seam", 0x1B38: "bg_1cyc_wrap_image", 0x1B78: "bg_1cyc_entry",
        0x1B88: "reload_for_rectangle", 0x1BA8: "reload_for_loadtxtr_rectangle",
        0x1BB4: "bg_1cyc_image_address", 0x1C4C: "bg_1cyc_set_tiles", 0x1CF8: "bg_1cyc_strip",
        0x1D98: "bg_1cyc_draw_strip", 0x1DD8: "bg_1cyc_next_strip"}}

# recursive_filter has no command: slot 14 of the jump table, unused, holds no code address.
ASPMAIN = {"text": {
    0x1138: "load_commands_start", 0x1544: "adpcm_predict", 0x1670: "recursive_filter_prepare",
    0x18E8: "resample_first_positions",
    0x10A0: "start_wait_rdp", 0x10AC: "load_first_commands", 0x10BC: "load_commands_wait",
    0x10C8: "run_command", 0x10EC: "next_command", 0x110C: "task_done", 0x1118: "halt",
    0x1120: "load_commands", 0x114C: "dma_read", 0x1150: "dma_read_wait_semaphore",
    0x115C: "dma_read_wait_full", 0x1174: "dma_write", 0x1178: "dma_write_wait_semaphore",
    0x1184: "dma_write_wait_full", 0x11AC: "clearbuff_loop", 0x11F8: "loadbuff_wait",
    0x1238: "savebuff_wait", 0x1268: "loadadpcm_wait", 0x12A8: "setvol_right", 0x12BC: "setvol_left",
    0x12E4: "interleave_loop", 0x135C: "dmemmove_loop", 0x140C: "adpcm_load_state",
    0x1410: "adpcm_load_wait_semaphore", 0x141C: "adpcm_load_wait_full", 0x144C: "adpcm_load_wait",
    0x1460: "adpcm_clear_state", 0x1484: "adpcm_decode", 0x1510: "adpcm_decode_frame",
    0x1634: "adpcm_save_state", 0x1648: "adpcm_save_wait", 0x1658: "recursive_filter",
    0x16D0: "recursive_filter_load_wait_semaphore", 0x16DC: "recursive_filter_load_wait_full",
    0x172C: "recursive_filter_load_wait", 0x1740: "recursive_filter_clear_state",
    0x177C: "recursive_filter_run", 0x1780: "recursive_filter_loop",
    0x17DC: "recursive_filter_save_wait", 0x1810: "resample_load_wait_semaphore",
    0x181C: "resample_load_wait_full", 0x1848: "resample_load_wait", 0x1860: "resample_clear_state",
    0x187C: "resample_prepare", 0x193C: "resample_loop", 0x1A3C: "resample_save_state",
    0x1A54: "resample_save_wait", 0x1A9C: "envmixer_load_wait", 0x1AB8: "envmixer_prepare",
    0x1B28: "envmixer_first_left_rising", 0x1B2C: "envmixer_first_right",
    0x1B5C: "envmixer_first_right_rising", 0x1B60: "envmixer_first_mix", 0x1BA8: "envmixer_continue",
    0x1BB0: "envmixer_loop", 0x1BCC: "envmixer_left_rising", 0x1BD0: "envmixer_right",
    0x1BE0: "envmixer_right_rising", 0x1BE4: "envmixer_mix", 0x1C5C: "envmixer_save_state",
    0x1C70: "envmixer_save_wait", 0x1CA8: "mixer_loop"}}

RSPBOOT = {"text": {
    0x1008: "load_program", 0x1020: "load_program_wait", 0x103C: "check_yield", 0x1050: "yield",
    0x1064: "start", 0x108C: "load_data", 0x1098: "load_data_wait_full", 0x10B0: "load_data_wait"}}

NAMES = {"rspboot": RSPBOOT, "f3dex2": F3DEX2, "f3dex2_non": F3DEX2, "f3dlx2_rej": F3DLX2_REJ,
         "s2dex2": S2DEX2, "l3dex2": L3DEX2, "aspmain": ASPMAIN}

# Branches that count on another segment being loaded: (program, segment, address) -> segment.
# With lighting on, F3DEX2 has put ovl2 over this part of main before it transforms vertices.
CROSS = {("f3dex2", "main", 0x15D8): "ovl2", ("f3dex2_non", "main", 0x15D8): "ovl2"}
