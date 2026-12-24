# RSP instructions for GNU as, which has no support for the vector unit.
#
#   vadd  v1, v2, v3.h0       vector operation; the element of the last operand
#                             is part of its name: v3 whole, v3.q0-q1 quarters,
#                             v3.h0-h3 halves, v3.e0-e7 one lane
#   vrcp  v1, 5, v3.e2        single-lane operation: v1[5] from v3[2]
#   lqv   v31, 0, 0x1B0, $0   register, first byte, offset, base register
#   mtc2  $5, v3, 6           scalar register, vector register, byte
#   cfc2  $5, VCC             flag register VCO, VCC or VCE
#   j     label               the label needs rsp_label, which also stores the
#                             address in instruction memory as "label.imem"
.set noreorder
.set noat
.set nomacro

.irp n, 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31
.set v\n, \n
.set v\n\().x1, \n | 1 << 5
.set v\n\().q0, \n | 2 << 5
.set v\n\().q1, \n | 3 << 5
.irp e, 0,1,2,3
.set v\n\().h\e, \n | (4 + \e) << 5
.endr
.irp e, 0,1,2,3,4,5,6,7
.set v\n\().e\e, \n | (8 + \e) << 5
.endr
.endr
.set VCO, 0
.set VCC, 1
.set VCE, 2

# Sets _gpr to the number of a register such as $31.
.macro _find_gpr reg
.irp n, 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31
.ifc \reg, $\n
.set _gpr, \n
.endif
.endr
.endm

# A block of code that runs at one address in instruction memory.
.macro rsp_segment name, imem
.global \name
\name:
.set \name\().imem, \imem
.endm
.macro rsp_label name, segment
\name:
.set \name\().imem, . - \segment + \segment\().imem
.endm

.macro j target
.word 0x08000000 | ((\target\().imem & 0xFFFFFFF) >> 2)
.endm
.macro jal target
.word 0x0C000000 | ((\target\().imem & 0xFFFFFFF) >> 2)
.endm

.macro _vector name, function
.macro \name vd, vs, vt
.word 0x4A000000 | (\vt >> 5) << 21 | (\vt & 31) << 16 | \vs << 11 | \vd << 6 | \function
.endm
.endm
_vector vmulf, 0x00
_vector vmulu, 0x01
_vector vmudl, 0x04
_vector vmudm, 0x05
_vector vmudn, 0x06
_vector vmudh, 0x07
_vector vmacf, 0x08
_vector vmacu, 0x09
_vector vmadl, 0x0C
_vector vmadm, 0x0D
_vector vmadn, 0x0E
_vector vmadh, 0x0F
_vector vadd, 0x10
_vector vsub, 0x11
_vector vabs, 0x13
_vector vaddc, 0x14
_vector vsubc, 0x15
_vector vsar, 0x1D
_vector vlt, 0x20
_vector veq, 0x21
_vector vne, 0x22
_vector vge, 0x23
_vector vcl, 0x24
_vector vch, 0x25
_vector vcr, 0x26
_vector vmrg, 0x27
_vector vand, 0x28
_vector vnand, 0x29
_vector vor, 0x2A
_vector vnor, 0x2B
_vector vxor, 0x2C
_vector vnxor, 0x2D
_vector vrcp, 0x30
_vector vrcpl, 0x31
_vector vrcph, 0x32
_vector vmov, 0x33
_vector vrsq, 0x34
_vector vrsql, 0x35
_vector vrsqh, 0x36

.macro _vector_memory name, code, shift
.macro \name vt, element, offset, base
_find_gpr \base
.word 0xC8000000 | _gpr << 21 | \vt << 16 | \code << 11 | \element << 7 | (\offset >> \shift & 0x7F)
.endm
.endm
.irp op, "bv,0,0", "sv,1,1", "lv,2,2", "dv,3,3", "qv,4,4", "rv,5,4", "pv,6,3", "uv,7,3", "hv,8,4", "fv,9,4", "tv,11,4"
_vector_memory l\op
.endr
.purgem _vector_memory
.macro _vector_memory name, code, shift
.macro \name vt, element, offset, base
_find_gpr \base
.word 0xE8000000 | _gpr << 21 | \vt << 16 | \code << 11 | \element << 7 | (\offset >> \shift & 0x7F)
.endm
.endm
.irp op, "bv,0,0", "sv,1,1", "lv,2,2", "dv,3,3", "qv,4,4", "rv,5,4", "pv,6,3", "uv,7,3", "hv,8,4", "fv,9,4", "tv,11,4"
_vector_memory s\op
.endr

.macro _move2 op, reg, vs, element
_find_gpr \reg
.word 0x48000000 | \op << 21 | _gpr << 16 | \vs << 11 | \element << 7
.endm
.macro mfc2 reg, vs, element
_move2 0, \reg, \vs, \element
.endm
.macro cfc2 reg, flags
_move2 2, \reg, \flags, 0
.endm
.macro mtc2 reg, vs, element
_move2 4, \reg, \vs, \element
.endm
.macro ctc2 reg, flags
_move2 6, \reg, \flags, 0
.endm
