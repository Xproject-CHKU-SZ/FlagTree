	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp16-1-1" "input.py"
	.loc	1 10 0                          # input.py:10:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -1184
	addli r30, sp, 1056
	loadli.w r1,  68(r30)
	loadli.w r2,  72(r30)
	loadli.w r3,  76(r30)
	mul.s r2, r2, r1
	load_param_i r1, 0
	mul.s r2, r2, r3
	storeli.w r2, -1008(r30)                # 4-byte Folded Spill
	ble.s r2, r1, .LBB0_193
# %bb.1:                                # %.lr.ph
	core_id r8
	loadli.w r9,  8(r30)
	loadli.w r12,  12(r30)
	loadli.w r5,  40(r30)
	addli r18, zero, 128
	load.d r[10:11], 16(r30)
	loadli.w r4,  44(r30)
	load.d r[2:3], 48(r30)
	load.d r[6:7], 32(r30)
	load.d r[13:14], 0(r30)
	load_param_i r27, 1
	andi r8, r8, 63
	setlti r17, r12, 1
	setle.s r9, r9, r8
	setle.s r5, r5, r8
	zext_int2long r[15:16], r8
	addli r8, zero, 1
	mul.sl r[10:11], r[10:11], r[15:16]
	mul.sl r[2:3], r[2:3], r[15:16]
	or r9, r9, r17
	storeli.w r9, -1012(r30)                # 4-byte Folded Spill
	min.u r9, r12, r18
	slli r9, r9, 1
	storeli.w r9, -1020(r30)                # 4-byte Folded Spill
	sll.d r[8:9], r[10:11], r8
	setlti r10, r4, 1
	min.u r4, r4, r18
	or r5, r5, r10
	add.ul r[8:9], r[13:14], r[8:9]
	slli r4, r4, 2
	storeli.w r5, -1016(r30)                # 4-byte Folded Spill
	addli r5, zero, 2
	store.d r[8:9], -1032(r30)              # 8-byte Folded Spill
	storeli.w r4, -1036(r30)                # 4-byte Folded Spill
	sll.d r[2:3], r[2:3], r5
	add.ul r[2:3], r[6:7], r[2:3]
	store.d r[2:3], -1048(r30)              # 8-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -984(r30)                 # 4-byte Folded Reload
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	loadli.w r2,  -1008(r30)                # 4-byte Folded Reload
	add.s r1, r1, r27
	blt.s r1, r2, .LBB0_3
	j .LBB0_193
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r2,  -1012(r30)                # 4-byte Folded Reload
	storeli.w r1, -984(r30)                 # 4-byte Folded Spill
	bneq r2, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r3,  -1020(r30)                # 4-byte Folded Reload
	lui r2, 983040
	addli r5, r30, -256
	or r2, r3, r2
	load.d r[3:4], -1032(r30)               # 8-byte Folded Reload
	l_gm2lm r2, r5, 0(r[3:4])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 0 is_stmt 0                 # input.py:0:0
	lui r3, 790016
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	loadli.w r17,  64(r30)
	lui r2, 790016
	lui r14, 790016
	lui r1, 790016
	lui r11, 790016
	lui r4, 790016
	lui r26, 790016
	lui r18, 790016
	lui r15, 790016
	lui r21, 790016
	lui r28, 790016
	lui r19, 790016
	lui r5, 790016
	lui r13, 790016
	lui r9, 790016
	lui r7, 790016
	lui r6, 790016
	lui r22, 790016
	lui r24, 790016
	lui r23, 790016
	lui r20, 790016
	lui r25, 790016
	lui r8, 790016
	lui r12, 790016
	lui r10, 790016
	lui r16, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	storeli.w r3, -788(r30)                 # 4-byte Folded Spill
	storeli.w r3, -812(r30)                 # 4-byte Folded Spill
	storeli.w r3, -860(r30)                 # 4-byte Folded Spill
	storeli.w r3, -864(r30)                 # 4-byte Folded Spill
	storeli.w r3, -868(r30)                 # 4-byte Folded Spill
	storeli.w r3, -872(r30)                 # 4-byte Folded Spill
	storeli.w r3, -876(r30)                 # 4-byte Folded Spill
	storeli.w r3, -880(r30)                 # 4-byte Folded Spill
	storeli.w r3, -884(r30)                 # 4-byte Folded Spill
	storeli.w r3, -888(r30)                 # 4-byte Folded Spill
	storeli.w r3, -892(r30)                 # 4-byte Folded Spill
	storeli.w r3, -896(r30)                 # 4-byte Folded Spill
	storeli.w r3, -900(r30)                 # 4-byte Folded Spill
	storeli.w r3, -904(r30)                 # 4-byte Folded Spill
	storeli.w r3, -912(r30)                 # 4-byte Folded Spill
	storeli.w r3, -916(r30)                 # 4-byte Folded Spill
	storeli.w r3, -920(r30)                 # 4-byte Folded Spill
	storeli.w r3, -924(r30)                 # 4-byte Folded Spill
	storeli.w r3, -928(r30)                 # 4-byte Folded Spill
	storeli.w r3, -932(r30)                 # 4-byte Folded Spill
	storeli.w r3, -936(r30)                 # 4-byte Folded Spill
	storeli.w r3, -940(r30)                 # 4-byte Folded Spill
	storeli.w r3, -944(r30)                 # 4-byte Folded Spill
	storeli.w r3, -948(r30)                 # 4-byte Folded Spill
	storeli.w r3, -952(r30)                 # 4-byte Folded Spill
	storeli.w r3, -956(r30)                 # 4-byte Folded Spill
	storeli.w r3, -960(r30)                 # 4-byte Folded Spill
	storeli.w r3, -964(r30)                 # 4-byte Folded Spill
	storeli.w r3, -968(r30)                 # 4-byte Folded Spill
	storeli.w r3, -972(r30)                 # 4-byte Folded Spill
	storeli.w r3, -976(r30)                 # 4-byte Folded Spill
	storeli.w r3, -908(r30)                 # 4-byte Folded Spill
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	addli r3, zero, 1
	storeli.w r2, -980(r30)                 # 4-byte Folded Spill
	blt.s r17, r3, .LBB0_87
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -256(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r23, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 3
	blt.s r17, r2, .LBB0_83
# %bb.7:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -252(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r24, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 4
	blt.s r17, r2, .LBB0_83
# %bb.8:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -250(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r20, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 6
	blt.s r17, r2, .LBB0_83
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -246(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r22, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 7
	blt.s r17, r2, .LBB0_83
# %bb.10:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -244(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r25, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 9
	blt.s r17, r2, .LBB0_83
# %bb.11:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -240(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r6, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 10
	blt.s r17, r2, .LBB0_83
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -238(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r8, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 12
	blt.s r17, r2, .LBB0_83
# %bb.13:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -234(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r7, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 13
	blt.s r17, r2, .LBB0_83
# %bb.14:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -232(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r12, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 15
	blt.s r17, r2, .LBB0_83
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -228(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r9, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 16
	blt.s r17, r2, .LBB0_83
# %bb.16:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -226(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r10, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 18
	blt.s r17, r2, .LBB0_83
# %bb.17:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -222(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r13, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 19
	blt.s r17, r2, .LBB0_83
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -220(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r16, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 21
	blt.s r17, r2, .LBB0_83
# %bb.19:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -216(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r5, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 22
	blt.s r17, r2, .LBB0_83
# %bb.20:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -214(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 24
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	blt.s r17, r2, .LBB0_109
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -210(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r19, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 25
	blt.s r17, r2, .LBB0_109
# %bb.22:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -208(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 27
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
	blt.s r17, r2, .LBB0_110
# %bb.23:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -204(r30)
	storeli.w r16, -988(r30)                # 4-byte Folded Spill
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r28, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 28
	blt.s r17, r2, .LBB0_111
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -202(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 30
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
	blt.s r17, r2, .LBB0_112
# %bb.25:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -198(r30)
	addli r3, zero, 31
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r21, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	blt.s r2, r3, .LBB0_112
# %bb.26:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -196(r30)
	addli r3, zero, 33
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_121
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -192(r30)
	addli r3, zero, 34
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -776(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_122
# %bb.28:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -190(r30)
	addli r3, zero, 36
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_123
# %bb.29:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -186(r30)
	addli r3, zero, 37
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_124
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -184(r30)
	addli r3, zero, 39
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_125
# %bb.31:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -180(r30)
	addli r3, zero, 40
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_126
# %bb.32:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -178(r30)
	addli r3, zero, 42
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_127
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -174(r30)
	addli r3, zero, 43
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_128
# %bb.34:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -172(r30)
	addli r3, zero, 45
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_129
# %bb.35:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -168(r30)
	addli r3, zero, 46
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_130
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -166(r30)
	addli r3, zero, 48
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_131
# %bb.37:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -162(r30)
	addli r3, zero, 49
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_132
# %bb.38:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -160(r30)
	addli r3, zero, 51
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_133
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -156(r30)
	addli r3, zero, 52
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_134
# %bb.40:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -154(r30)
	addli r3, zero, 54
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	lui r1, 790016
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_135
# %bb.41:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -150(r30)
	addli r3, zero, 55
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_136
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -148(r30)
	addli r3, zero, 57
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_151
# %bb.43:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -144(r30)
	addli r3, zero, 58
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_152
# %bb.44:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -142(r30)
	addli r3, zero, 60
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_153
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -138(r30)
	addli r3, zero, 61
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_154
# %bb.46:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -136(r30)
	addli r3, zero, 63
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_155
# %bb.47:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -132(r30)
	addli r3, zero, 64
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_156
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -130(r30)
	addli r3, zero, 66
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_157
# %bb.49:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -126(r30)
	addli r3, zero, 67
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_158
# %bb.50:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -124(r30)
	addli r3, zero, 69
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_159
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -120(r30)
	addli r3, zero, 70
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_160
# %bb.52:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -118(r30)
	addli r3, zero, 72
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_161
# %bb.53:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -114(r30)
	addli r3, zero, 73
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_162
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -112(r30)
	addli r3, zero, 75
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_163
# %bb.55:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -108(r30)
	addli r3, zero, 76
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_164
# %bb.56:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -106(r30)
	addli r3, zero, 78
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_165
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -102(r30)
	addli r3, zero, 79
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_166
# %bb.58:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -100(r30)
	addli r3, zero, 81
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_167
# %bb.59:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -96(r30)
	addli r3, zero, 82
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_168
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -94(r30)
	addli r3, zero, 84
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_169
# %bb.61:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -90(r30)
	addli r3, zero, 85
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_170
# %bb.62:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -88(r30)
	addli r3, zero, 87
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_171
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -84(r30)
	addli r3, zero, 88
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_172
# %bb.64:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -82(r30)
	addli r3, zero, 90
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_173
# %bb.65:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -78(r30)
	addli r3, zero, 91
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_174
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -76(r30)
	addli r3, zero, 93
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_175
# %bb.67:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -72(r30)
	addli r3, zero, 94
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -1004(r30)                # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_176
# %bb.68:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -70(r30)
	addli r3, zero, 96
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_177
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -66(r30)
	addli r3, zero, 97
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -996(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_179
# %bb.70:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -64(r30)
	addli r3, zero, 99
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_180
# %bb.71:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -60(r30)
	addli r3, zero, 100
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r18, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	blt.s r2, r3, .LBB0_180
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -58(r30)
	addli r3, zero, 102
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_182
# %bb.73:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -54(r30)
	addli r3, zero, 103
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r26, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	blt.s r2, r3, .LBB0_182
# %bb.74:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -52(r30)
	addli r3, zero, 105
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_184
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -48(r30)
	addli r3, zero, 106
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r4, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	blt.s r2, r3, .LBB0_184
# %bb.76:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -46(r30)
	addli r3, zero, 108
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	blt.s r2, r3, .LBB0_186
# %bb.77:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -42(r30)
	addli r3, zero, 109
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r11, r2
	.loc	1 23 33                         # input.py:23:33
	loadli.w r2,  64(r30)
	blt.s r2, r3, .LBB0_186
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -40(r30)
	loadli.w r3,  64(r30)
	addli r17, zero, 111
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	blt.s r3, r17, .LBB0_188
# %bb.79:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r3, -36(r30)
	addli r17, zero, 112
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r3
	.loc	1 23 33                         # input.py:23:33
	loadli.w r3,  64(r30)
	blt.s r3, r17, .LBB0_189
# %bb.80:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r3, -34(r30)
	addli r17, zero, 114
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r3
	.loc	1 23 33                         # input.py:23:33
	loadli.w r3,  64(r30)
	storeli.w r2, -976(r30)                 # 4-byte Folded Spill
	blt.s r3, r17, .LBB0_190
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r3, -30(r30)
	addli r17, zero, 115
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r14, r3
	.loc	1 23 33                         # input.py:23:33
	loadli.w r3,  64(r30)
	blt.s r3, r17, .LBB0_190
# %bb.82:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r3, -28(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r3
	storeli.w r2, -908(r30)                 # 4-byte Folded Spill
	j .LBB0_190
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 35 is_stmt 0                # input.py:0:35
	lui r3, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	storeli.w r3, -788(r30)                 # 4-byte Folded Spill
.LBB0_84:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -812(r30)                 # 4-byte Folded Spill
.LBB0_85:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -860(r30)                 # 4-byte Folded Spill
	storeli.w r3, -864(r30)                 # 4-byte Folded Spill
	storeli.w r3, -868(r30)                 # 4-byte Folded Spill
	storeli.w r3, -872(r30)                 # 4-byte Folded Spill
	storeli.w r3, -876(r30)                 # 4-byte Folded Spill
	storeli.w r3, -880(r30)                 # 4-byte Folded Spill
	storeli.w r3, -884(r30)                 # 4-byte Folded Spill
	storeli.w r3, -888(r30)                 # 4-byte Folded Spill
.LBB0_86:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -892(r30)                 # 4-byte Folded Spill
	storeli.w r3, -896(r30)                 # 4-byte Folded Spill
	storeli.w r3, -900(r30)                 # 4-byte Folded Spill
	storeli.w r3, -904(r30)                 # 4-byte Folded Spill
	storeli.w r3, -912(r30)                 # 4-byte Folded Spill
	storeli.w r3, -916(r30)                 # 4-byte Folded Spill
	storeli.w r3, -920(r30)                 # 4-byte Folded Spill
	storeli.w r3, -924(r30)                 # 4-byte Folded Spill
	storeli.w r3, -928(r30)                 # 4-byte Folded Spill
	storeli.w r3, -932(r30)                 # 4-byte Folded Spill
	storeli.w r3, -936(r30)                 # 4-byte Folded Spill
	storeli.w r3, -940(r30)                 # 4-byte Folded Spill
	storeli.w r3, -944(r30)                 # 4-byte Folded Spill
	storeli.w r3, -948(r30)                 # 4-byte Folded Spill
	storeli.w r3, -952(r30)                 # 4-byte Folded Spill
	storeli.w r3, -956(r30)                 # 4-byte Folded Spill
	storeli.w r3, -960(r30)                 # 4-byte Folded Spill
	storeli.w r3, -964(r30)                 # 4-byte Folded Spill
	storeli.w r3, -968(r30)                 # 4-byte Folded Spill
	storeli.w r3, -972(r30)                 # 4-byte Folded Spill
	storeli.w r3, -976(r30)                 # 4-byte Folded Spill
	storeli.w r3, -908(r30)                 # 4-byte Folded Spill
.LBB0_87:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -1004(r30)                # 4-byte Folded Spill
	addli r2, r21, 0
	addli r21, r16, 0
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	addli r3, zero, 117
	storeli.w r15, -996(r30)                # 4-byte Folded Spill
	storeli.w r18, -992(r30)                # 4-byte Folded Spill
	storeli.w r26, -988(r30)                # 4-byte Folded Spill
	storeli.w r4, -1000(r30)                # 4-byte Folded Spill
	blt.s r17, r3, .LBB0_97
# %bb.88:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r3, -24(r30)
	addli r4, r11, 0
	addli r16, zero, 118
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r15, r3
	.loc	1 23 33                         # input.py:23:33
	blt.s r17, r16, .LBB0_98
# %bb.89:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -22(r30)
	addli r11, r1, 0
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r3, r16
	.loc	1 23 33                         # input.py:23:33
	addli r16, zero, 120
	blt.s r17, r16, .LBB0_104
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -18(r30)
	addli r26, r14, 0
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r18, r16
	.loc	1 23 33                         # input.py:23:33
	addli r16, zero, 121
	blt.s r17, r16, .LBB0_105
# %bb.91:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -16(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r16
	.loc	1 23 33                         # input.py:23:33
	addli r16, zero, 123
	blt.s r17, r16, .LBB0_106
# %bb.92:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -12(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r14, r16
	.loc	1 23 33                         # input.py:23:33
	addli r16, zero, 124
	blt.s r17, r16, .LBB0_107
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -10(r30)
	storeli.w r27, -1052(r30)               # 4-byte Folded Spill
	addli r27, r17, 0
	addli r17, zero, 126
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r16, r16
	.loc	1 23 33                         # input.py:23:33
	blt.s r27, r17, .LBB0_108
# %bb.94:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r17, -6(r30)
	storeli.w r15, -1056(r30)               # 4-byte Folded Spill
	addli r15, zero, 127
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r17, r17
	.loc	1 23 33                         # input.py:23:33
	blt.s r27, r15, .LBB0_96
# %bb.95:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r27, -4(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r15, r27
	storeli.w r15, -980(r30)                # 4-byte Folded Spill
.LBB0_96:                               # %.thread3037
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 35 is_stmt 0                # input.py:0:35
	loadli.w r27,  -1052(r30)               # 4-byte Folded Reload
	loadli.w r15,  -1056(r30)               # 4-byte Folded Reload
	j .LBB0_102
.LBB0_97:                               #   in Loop: Header=BB0_3 Depth=1
	addli r4, r11, 0
	addli r26, r14, 0
	addli r11, r1, 0
	lui r17, 790016
	lui r14, 790016
	lui r18, 790016
	lui r15, 790016
	j .LBB0_99
.LBB0_98:                               #   in Loop: Header=BB0_3 Depth=1
	addli r26, r14, 0
	addli r11, r1, 0
	lui r17, 790016
	lui r14, 790016
	lui r18, 790016
.LBB0_99:                               # %.thread3037
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
.LBB0_100:                              # %.thread3037
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
.LBB0_101:                              # %.thread3037
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r16, 790016
.LBB0_102:                              # %.thread3037
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25                         # input.py:24:25
	storeli.w r2, -652(r30)
	loadli.w r2,  -864(r30)                 # 4-byte Folded Reload
	storeli.w r5, -688(r30)
	loadli.w r5,  -788(r30)                 # 4-byte Folded Reload
	storeli.w r6, -736(r30)
	loadli.w r6,  -996(r30)                 # 4-byte Folded Reload
	storeli.w r23, -768(r30)
	storeli.w r24, -760(r30)
	storeli.w r20, -756(r30)
	storeli.w r22, -748(r30)
	storeli.w r25, -744(r30)
	storeli.w r8, -732(r30)
	storeli.w r7, -724(r30)
	storeli.w r12, -720(r30)
	storeli.w r9, -712(r30)
	storeli.w r10, -708(r30)
	storeli.w r13, -700(r30)
	storeli.w r21, -696(r30)
	storeli.w r19, -676(r30)
	storeli.w r28, -664(r30)
	storeli.w r4, -340(r30)
	storeli.w r11, -328(r30)
	storeli.w r26, -316(r30)
	storeli.w r15, -304(r30)
	storeli.w r3, -300(r30)
	storeli.w r18, -292(r30)
	storeli.w r1, -288(r30)
	storeli.w r14, -280(r30)
	storeli.w r16, -276(r30)
	storeli.w r17, -268(r30)
	storeli.w r2, -648(r30)
	loadli.w r2,  -776(r30)                 # 4-byte Folded Reload
	storeli.w r5, -684(r30)
	loadli.w r5,  -812(r30)                 # 4-byte Folded Reload
	storeli.w r6, -388(r30)
	loadli.w r6,  -992(r30)                 # 4-byte Folded Reload
	storeli.w r2, -640(r30)
	loadli.w r2,  -868(r30)                 # 4-byte Folded Reload
	storeli.w r5, -672(r30)
	loadli.w r5,  -860(r30)                 # 4-byte Folded Reload
	storeli.w r6, -376(r30)
	loadli.w r6,  -988(r30)                 # 4-byte Folded Reload
	storeli.w r2, -636(r30)
	loadli.w r2,  -784(r30)                 # 4-byte Folded Reload
	storeli.w r5, -660(r30)
	lui r5, 790016
	storeli.w r6, -364(r30)
	storeli.w r5, -764(r30)
	storeli.w r5, -752(r30)
	storeli.w r5, -740(r30)
	storeli.w r5, -728(r30)
	storeli.w r5, -716(r30)
	storeli.w r5, -704(r30)
	storeli.w r5, -692(r30)
	storeli.w r5, -680(r30)
	storeli.w r5, -668(r30)
	storeli.w r5, -656(r30)
	storeli.w r5, -644(r30)
	storeli.w r5, -632(r30)
	storeli.w r5, -620(r30)
	storeli.w r5, -608(r30)
	storeli.w r5, -596(r30)
	storeli.w r5, -584(r30)
	storeli.w r5, -572(r30)
	storeli.w r5, -560(r30)
	storeli.w r5, -548(r30)
	storeli.w r5, -536(r30)
	storeli.w r5, -524(r30)
	storeli.w r5, -512(r30)
	storeli.w r5, -500(r30)
	storeli.w r5, -488(r30)
	storeli.w r5, -476(r30)
	storeli.w r5, -464(r30)
	storeli.w r5, -452(r30)
	storeli.w r5, -440(r30)
	storeli.w r5, -428(r30)
	storeli.w r5, -416(r30)
	storeli.w r5, -404(r30)
	storeli.w r5, -392(r30)
	storeli.w r5, -380(r30)
	storeli.w r5, -368(r30)
	storeli.w r5, -356(r30)
	storeli.w r5, -344(r30)
	storeli.w r5, -332(r30)
	storeli.w r5, -320(r30)
	storeli.w r5, -308(r30)
	storeli.w r5, -296(r30)
	storeli.w r5, -284(r30)
	storeli.w r5, -272(r30)
	storeli.w r5, -260(r30)
	storeli.w r2, -628(r30)
	loadli.w r2,  -872(r30)                 # 4-byte Folded Reload
	storeli.w r2, -624(r30)
	loadli.w r2,  -792(r30)                 # 4-byte Folded Reload
	storeli.w r2, -616(r30)
	loadli.w r2,  -876(r30)                 # 4-byte Folded Reload
	storeli.w r2, -612(r30)
	loadli.w r2,  -796(r30)                 # 4-byte Folded Reload
	storeli.w r2, -604(r30)
	loadli.w r2,  -880(r30)                 # 4-byte Folded Reload
	storeli.w r2, -600(r30)
	loadli.w r2,  -800(r30)                 # 4-byte Folded Reload
	storeli.w r2, -592(r30)
	loadli.w r2,  -884(r30)                 # 4-byte Folded Reload
	storeli.w r2, -588(r30)
	loadli.w r2,  -808(r30)                 # 4-byte Folded Reload
	storeli.w r2, -580(r30)
	loadli.w r2,  -888(r30)                 # 4-byte Folded Reload
	storeli.w r2, -576(r30)
	loadli.w r2,  -820(r30)                 # 4-byte Folded Reload
	storeli.w r2, -568(r30)
	loadli.w r2,  -892(r30)                 # 4-byte Folded Reload
	storeli.w r2, -564(r30)
	loadli.w r2,  -828(r30)                 # 4-byte Folded Reload
	storeli.w r2, -556(r30)
	loadli.w r2,  -896(r30)                 # 4-byte Folded Reload
	storeli.w r2, -552(r30)
	loadli.w r2,  -836(r30)                 # 4-byte Folded Reload
	storeli.w r2, -544(r30)
	loadli.w r2,  -900(r30)                 # 4-byte Folded Reload
	storeli.w r2, -540(r30)
	loadli.w r2,  -844(r30)                 # 4-byte Folded Reload
	storeli.w r2, -532(r30)
	loadli.w r2,  -904(r30)                 # 4-byte Folded Reload
	storeli.w r2, -528(r30)
	loadli.w r2,  -852(r30)                 # 4-byte Folded Reload
	storeli.w r2, -520(r30)
	loadli.w r2,  -912(r30)                 # 4-byte Folded Reload
	storeli.w r2, -516(r30)
	loadli.w r2,  -856(r30)                 # 4-byte Folded Reload
	storeli.w r2, -508(r30)
	loadli.w r2,  -916(r30)                 # 4-byte Folded Reload
	storeli.w r2, -504(r30)
	loadli.w r2,  -848(r30)                 # 4-byte Folded Reload
	storeli.w r2, -496(r30)
	loadli.w r2,  -920(r30)                 # 4-byte Folded Reload
	storeli.w r2, -492(r30)
	loadli.w r2,  -840(r30)                 # 4-byte Folded Reload
	storeli.w r2, -484(r30)
	loadli.w r2,  -924(r30)                 # 4-byte Folded Reload
	storeli.w r2, -480(r30)
	loadli.w r2,  -832(r30)                 # 4-byte Folded Reload
	storeli.w r2, -472(r30)
	loadli.w r2,  -928(r30)                 # 4-byte Folded Reload
	storeli.w r2, -468(r30)
	loadli.w r2,  -824(r30)                 # 4-byte Folded Reload
	storeli.w r2, -460(r30)
	loadli.w r2,  -932(r30)                 # 4-byte Folded Reload
	storeli.w r2, -456(r30)
	loadli.w r2,  -816(r30)                 # 4-byte Folded Reload
	storeli.w r2, -448(r30)
	loadli.w r2,  -936(r30)                 # 4-byte Folded Reload
	storeli.w r2, -444(r30)
	loadli.w r2,  -804(r30)                 # 4-byte Folded Reload
	storeli.w r2, -436(r30)
	loadli.w r2,  -940(r30)                 # 4-byte Folded Reload
	storeli.w r2, -432(r30)
	loadli.w r2,  -780(r30)                 # 4-byte Folded Reload
	storeli.w r2, -424(r30)
	loadli.w r2,  -944(r30)                 # 4-byte Folded Reload
	storeli.w r2, -420(r30)
	loadli.w r2,  -772(r30)                 # 4-byte Folded Reload
	storeli.w r2, -412(r30)
	loadli.w r2,  -948(r30)                 # 4-byte Folded Reload
	storeli.w r2, -408(r30)
	loadli.w r2,  -1004(r30)                # 4-byte Folded Reload
	storeli.w r2, -400(r30)
	loadli.w r2,  -952(r30)                 # 4-byte Folded Reload
	storeli.w r2, -396(r30)
	loadli.w r2,  -956(r30)                 # 4-byte Folded Reload
	storeli.w r2, -384(r30)
	loadli.w r2,  -960(r30)                 # 4-byte Folded Reload
	storeli.w r2, -372(r30)
	loadli.w r2,  -964(r30)                 # 4-byte Folded Reload
	storeli.w r2, -360(r30)
	loadli.w r2,  -1000(r30)                # 4-byte Folded Reload
	storeli.w r2, -352(r30)
	loadli.w r2,  -968(r30)                 # 4-byte Folded Reload
	storeli.w r2, -348(r30)
	loadli.w r2,  -972(r30)                 # 4-byte Folded Reload
	storeli.w r2, -336(r30)
	loadli.w r2,  -976(r30)                 # 4-byte Folded Reload
	storeli.w r2, -324(r30)
	loadli.w r2,  -908(r30)                 # 4-byte Folded Reload
	storeli.w r2, -312(r30)
	loadli.w r2,  -980(r30)                 # 4-byte Folded Reload
	storeli.w r2, -264(r30)
	.loc	1 10 0 is_stmt 1                # input.py:10:0
	mfence { lm }
	loadli.w r2,  -1016(r30)                # 4-byte Folded Reload
	bneq r2, zero, .LBB0_2
# %bb.103:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r3,  -1036(r30)                # 4-byte Folded Reload
	lui r2, 983040
	addli r1, r30, -768
	or r2, r3, r2
	load.d r[3:4], -1048(r30)               # 8-byte Folded Reload
	s_lm2gm r2, r1, 0(r[3:4])
	j .LBB0_2
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 0 is_stmt 0                 # input.py:0:0
	addli r26, r14, 0
	lui r17, 790016
	lui r14, 790016
	lui r18, 790016
	j .LBB0_100
.LBB0_105:                              #   in Loop: Header=BB0_3 Depth=1
	lui r17, 790016
	lui r14, 790016
	j .LBB0_100
.LBB0_106:                              #   in Loop: Header=BB0_3 Depth=1
	lui r17, 790016
	lui r14, 790016
	j .LBB0_101
.LBB0_107:                              #   in Loop: Header=BB0_3 Depth=1
	lui r17, 790016
	j .LBB0_101
.LBB0_108:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r27,  -1052(r30)               # 4-byte Folded Reload
	lui r17, 790016
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	j .LBB0_102
.LBB0_109:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	j .LBB0_84
.LBB0_110:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	j .LBB0_85
.LBB0_111:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	storeli.w r3, -860(r30)                 # 4-byte Folded Spill
	j .LBB0_113
.LBB0_112:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
.LBB0_113:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -864(r30)                 # 4-byte Folded Spill
.LBB0_114:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -868(r30)                 # 4-byte Folded Spill
.LBB0_115:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -872(r30)                 # 4-byte Folded Spill
.LBB0_116:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -876(r30)                 # 4-byte Folded Spill
.LBB0_117:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -880(r30)                 # 4-byte Folded Spill
.LBB0_118:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -884(r30)                 # 4-byte Folded Spill
.LBB0_119:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -888(r30)                 # 4-byte Folded Spill
.LBB0_120:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r16,  -988(r30)                # 4-byte Folded Reload
	j .LBB0_86
.LBB0_121:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	storeli.w r3, -776(r30)                 # 4-byte Folded Spill
	j .LBB0_114
.LBB0_122:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	j .LBB0_114
.LBB0_123:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	storeli.w r3, -784(r30)                 # 4-byte Folded Spill
	j .LBB0_115
.LBB0_124:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	j .LBB0_115
.LBB0_125:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	storeli.w r3, -792(r30)                 # 4-byte Folded Spill
	j .LBB0_116
.LBB0_126:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	j .LBB0_116
.LBB0_127:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	storeli.w r3, -796(r30)                 # 4-byte Folded Spill
	j .LBB0_117
.LBB0_128:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	j .LBB0_117
.LBB0_129:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	storeli.w r3, -800(r30)                 # 4-byte Folded Spill
	j .LBB0_118
.LBB0_130:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	j .LBB0_118
.LBB0_131:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	storeli.w r3, -808(r30)                 # 4-byte Folded Spill
	j .LBB0_119
.LBB0_132:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	j .LBB0_119
.LBB0_133:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	storeli.w r3, -820(r30)                 # 4-byte Folded Spill
	j .LBB0_120
.LBB0_134:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	j .LBB0_120
.LBB0_135:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	storeli.w r3, -828(r30)                 # 4-byte Folded Spill
	j .LBB0_137
.LBB0_136:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
.LBB0_137:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -896(r30)                 # 4-byte Folded Spill
.LBB0_138:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -900(r30)                 # 4-byte Folded Spill
.LBB0_139:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -904(r30)                 # 4-byte Folded Spill
.LBB0_140:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -912(r30)                 # 4-byte Folded Spill
.LBB0_141:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -916(r30)                 # 4-byte Folded Spill
.LBB0_142:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -920(r30)                 # 4-byte Folded Spill
.LBB0_143:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -924(r30)                 # 4-byte Folded Spill
.LBB0_144:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -928(r30)                 # 4-byte Folded Spill
.LBB0_145:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -932(r30)                 # 4-byte Folded Spill
.LBB0_146:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -936(r30)                 # 4-byte Folded Spill
.LBB0_147:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -940(r30)                 # 4-byte Folded Spill
.LBB0_148:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -944(r30)                 # 4-byte Folded Spill
.LBB0_149:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r3, -948(r30)                 # 4-byte Folded Spill
.LBB0_150:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r16,  -988(r30)                # 4-byte Folded Reload
	storeli.w r3, -952(r30)                 # 4-byte Folded Spill
	storeli.w r3, -956(r30)                 # 4-byte Folded Spill
	storeli.w r3, -960(r30)                 # 4-byte Folded Spill
	storeli.w r3, -964(r30)                 # 4-byte Folded Spill
	storeli.w r3, -968(r30)                 # 4-byte Folded Spill
	storeli.w r3, -972(r30)                 # 4-byte Folded Spill
	storeli.w r3, -976(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_87
.LBB0_151:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	storeli.w r3, -836(r30)                 # 4-byte Folded Spill
	j .LBB0_138
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	j .LBB0_138
.LBB0_153:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	storeli.w r3, -844(r30)                 # 4-byte Folded Spill
	j .LBB0_139
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	j .LBB0_139
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	storeli.w r3, -852(r30)                 # 4-byte Folded Spill
	j .LBB0_140
.LBB0_156:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	j .LBB0_140
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	storeli.w r3, -856(r30)                 # 4-byte Folded Spill
	j .LBB0_141
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	j .LBB0_141
.LBB0_159:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	storeli.w r3, -848(r30)                 # 4-byte Folded Spill
	j .LBB0_142
.LBB0_160:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	j .LBB0_142
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	storeli.w r3, -840(r30)                 # 4-byte Folded Spill
	j .LBB0_143
.LBB0_162:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	j .LBB0_143
.LBB0_163:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	storeli.w r3, -832(r30)                 # 4-byte Folded Spill
	j .LBB0_144
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	j .LBB0_144
.LBB0_165:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	storeli.w r3, -824(r30)                 # 4-byte Folded Spill
	j .LBB0_145
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	j .LBB0_145
.LBB0_167:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	storeli.w r3, -816(r30)                 # 4-byte Folded Spill
	j .LBB0_146
.LBB0_168:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	j .LBB0_146
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	storeli.w r3, -804(r30)                 # 4-byte Folded Spill
	j .LBB0_147
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	j .LBB0_147
.LBB0_171:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	storeli.w r3, -780(r30)                 # 4-byte Folded Spill
	j .LBB0_148
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_148
.LBB0_173:                              #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
	lui r1, 790016
	lui r2, 790016
	storeli.w r3, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_149
.LBB0_174:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
	lui r3, 790016
	j .LBB0_149
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
	lui r3, 790016
	j .LBB0_150
.LBB0_176:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	storeli.w r2, -952(r30)                 # 4-byte Folded Spill
	j .LBB0_178
.LBB0_177:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
.LBB0_178:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -956(r30)                 # 4-byte Folded Spill
	storeli.w r2, -960(r30)                 # 4-byte Folded Spill
	storeli.w r2, -964(r30)                 # 4-byte Folded Spill
	storeli.w r2, -968(r30)                 # 4-byte Folded Spill
	storeli.w r2, -972(r30)                 # 4-byte Folded Spill
	storeli.w r2, -976(r30)                 # 4-byte Folded Spill
	j .LBB0_192
.LBB0_179:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	storeli.w r2, -956(r30)                 # 4-byte Folded Spill
	j .LBB0_181
.LBB0_180:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
.LBB0_181:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -960(r30)                 # 4-byte Folded Spill
	j .LBB0_183
.LBB0_182:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
.LBB0_183:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -964(r30)                 # 4-byte Folded Spill
	j .LBB0_185
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
.LBB0_185:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -968(r30)                 # 4-byte Folded Spill
	j .LBB0_187
.LBB0_186:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
.LBB0_187:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -972(r30)                 # 4-byte Folded Spill
	storeli.w r2, -976(r30)                 # 4-byte Folded Spill
	j .LBB0_191
.LBB0_188:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
.LBB0_189:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	storeli.w r2, -976(r30)                 # 4-byte Folded Spill
.LBB0_190:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r17,  64(r30)
.LBB0_191:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r15,  -996(r30)                # 4-byte Folded Reload
.LBB0_192:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r16,  -988(r30)                # 4-byte Folded Reload
	loadli.w r2,  -1004(r30)                # 4-byte Folded Reload
	j .LBB0_87
.LBB0_193:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin is_stmt 1 # input.py:25:4
	addli sp, sp, 1056
	mfence { lm, sm, gm }
	exit
.Ltmp1:
.Lfunc_end0:
	.size	_masked_tile, .Lfunc_end0-_masked_tile
	.cfi_endproc
                                        # -- End function
	.type	XPU_KERNEL_PARAM_SIZE__masked_tile,@object # @XPU_KERNEL_PARAM_SIZE__masked_tile
	.section	.XPU.KERNEL_PARAM_SIZE._masked_tile,"a",@progbits
	.globl	XPU_KERNEL_PARAM_SIZE__masked_tile
	.p2align	2, 0x0
XPU_KERNEL_PARAM_SIZE__masked_tile:
	.long	80                              # 0x50
	.size	XPU_KERNEL_PARAM_SIZE__masked_tile, 4

	.type	XPU_KERNEL_STACK_SIZE__masked_tile,@object # @XPU_KERNEL_STACK_SIZE__masked_tile
	.section	.XPU.KERNEL_STACK_SIZE._masked_tile,"a",@progbits
	.globl	XPU_KERNEL_STACK_SIZE__masked_tile
	.p2align	2, 0x0
XPU_KERNEL_STACK_SIZE__masked_tile:
	.long	1184                            # 0x4a0
	.size	XPU_KERNEL_STACK_SIZE__masked_tile, 4

	.type	XPU_KERNEL_DYNAMIC_LM__masked_tile,@object # @XPU_KERNEL_DYNAMIC_LM__masked_tile
	.section	.XPU.KERNEL_DYNAMIC_LM._masked_tile,"a",@progbits
	.globl	XPU_KERNEL_DYNAMIC_LM__masked_tile
	.p2align	2, 0x0
XPU_KERNEL_DYNAMIC_LM__masked_tile:
	.long	0                               # 0x0
	.size	XPU_KERNEL_DYNAMIC_LM__masked_tile, 4

	.section	.debug_abbrev,"",@progbits
	.byte	1                               # Abbreviation Code
	.byte	17                              # DW_TAG_compile_unit
	.byte	0                               # DW_CHILDREN_no
	.byte	37                              # DW_AT_producer
	.byte	14                              # DW_FORM_strp
	.byte	19                              # DW_AT_language
	.byte	5                               # DW_FORM_data2
	.byte	3                               # DW_AT_name
	.byte	14                              # DW_FORM_strp
	.byte	16                              # DW_AT_stmt_list
	.byte	23                              # DW_FORM_sec_offset
	.byte	27                              # DW_AT_comp_dir
	.byte	14                              # DW_FORM_strp
	.byte	17                              # DW_AT_low_pc
	.byte	1                               # DW_FORM_addr
	.byte	18                              # DW_AT_high_pc
	.byte	6                               # DW_FORM_data4
	.byte	0                               # EOM(1)
	.byte	0                               # EOM(2)
	.byte	0                               # EOM(3)
	.section	.debug_info,"",@progbits
.Lcu_begin0:
	.long	.Ldebug_info_end0-.Ldebug_info_start0 # Length of Unit
.Ldebug_info_start0:
	.short	4                               # DWARF version number
	.long	.debug_abbrev                   # Offset Into Abbrev. Section
	.byte	4                               # Address Size (in bytes)
	.byte	1                               # Abbrev [1] 0xb:0x1b DW_TAG_compile_unit
	.long	.Linfo_string0                  # DW_AT_producer
	.short	2                               # DW_AT_language
	.long	.Linfo_string1                  # DW_AT_name
	.long	.Lline_table_start0             # DW_AT_stmt_list
	.long	.Linfo_string2                  # DW_AT_comp_dir
	.long	.Lfunc_begin0                   # DW_AT_low_pc
	.long	.Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
.Ldebug_info_end0:
	.section	.debug_str,"MS",@progbits,1
.Linfo_string0:
.asciz	"triton"                        # string offset=0
.Linfo_string1:
.asciz	"input.py"                      # string offset=7
.Linfo_string2:
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp16-1-1" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
