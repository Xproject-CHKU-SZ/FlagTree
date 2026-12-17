	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp16-0-0" "input.py"
	.loc	1 10 0                          # input.py:10:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -1448
	addli r30, sp, 1320
	load_param_i r12, 0
	loadli.w r1,  68(r30)
	loadli.w r2,  72(r30)
	loadli.w r3,  76(r30)
	mul.s r1, r2, r1
	mul.s r1, r1, r3
	storeli.w r1, -1180(r30)                # 4-byte Folded Spill
	ble.s r1, r12, .LBB0_316
# %bb.1:                                # %.lr.ph
	core_id r7
	loadli.w r8,  8(r30)
	loadli.w r11,  12(r30)
	loadli.w r4,  40(r30)
	load_param_i r14, 1
	addli r19, zero, 128
	load.d r[9:10], 16(r30)
	loadli.w r3,  44(r30)
	load.d r[1:2], 48(r30)
	addli r17, r12, 0
	load.d r[5:6], 32(r30)
	load.d r[12:13], 0(r30)
	loadli.w r18,  64(r30)
	andi r7, r7, 63
	storeli.w r14, -1184(r30)               # 4-byte Folded Spill
	setlti r16, r11, 1
	setle.s r8, r8, r7
	setle.s r4, r4, r7
	zext_int2long r[14:15], r7
	addli r7, zero, 1
	mul.sl r[9:10], r[9:10], r[14:15]
	mul.sl r[1:2], r[1:2], r[14:15]
	or r8, r8, r16
	storeli.w r8, -1188(r30)                # 4-byte Folded Spill
	min.u r8, r11, r19
	slli r8, r8, 1
	storeli.w r8, -1200(r30)                # 4-byte Folded Spill
	sll.d r[7:8], r[9:10], r7
	setlti r9, r3, 1
	min.u r3, r3, r19
	or r4, r4, r9
	add.ul r[7:8], r[12:13], r[7:8]
	addli r13, r17, 0
	slli r3, r3, 2
	storeli.w r4, -1192(r30)                # 4-byte Folded Spill
	addli r4, zero, 2
	store.d r[7:8], -1208(r30)              # 8-byte Folded Spill
	storeli.w r3, -1212(r30)                # 4-byte Folded Spill
	sll.d r[1:2], r[1:2], r4
	add.ul r[1:2], r[5:6], r[1:2]
	store.d r[1:2], -1224(r30)              # 8-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -1184(r30)                # 4-byte Folded Reload
	loadli.w r13,  -984(r30)                # 4-byte Folded Reload
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	loadli.w r18,  64(r30)
	add.s r13, r13, r1
	loadli.w r1,  -1180(r30)                # 4-byte Folded Reload
	blt.s r13, r1, .LBB0_3
	j .LBB0_316
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r1,  -1188(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1200(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -256
	or r1, r2, r1
	load.d r[2:3], -1208(r30)               # 8-byte Folded Reload
	l_gm2lm r1, r4, 0(r[2:3])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 0 is_stmt 0                 # input.py:0:0
	lui r1, 790016
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	lui r4, 790016
	lui r9, 790016
	lui r19, 790016
	lui r21, 790016
	lui r24, 790016
	lui r26, 790016
	lui r3, 790016
	lui r2, 790016
	lui r28, 790016
	lui r25, 790016
	lui r23, 790016
	lui r20, 790016
	lui r17, 790016
	lui r15, 790016
	lui r12, 790016
	lui r11, 790016
	lui r8, 790016
	lui r6, 790016
	lui r5, 790016
	lui r7, 790016
	lui r10, 790016
	lui r14, 790016
	lui r16, 790016
	lui r22, 790016
	lui r27, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	storeli.w r1, -776(r30)                 # 4-byte Folded Spill
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	addli r1, zero, 1
	blt.s r18, r1, .LBB0_88
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -256(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r5, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 2
	blt.s r18, r1, .LBB0_84
# %bb.7:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -254(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r6, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 3
	blt.s r18, r1, .LBB0_84
# %bb.8:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -252(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r7, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 4
	blt.s r18, r1, .LBB0_84
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -250(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r8, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 5
	blt.s r18, r1, .LBB0_84
# %bb.10:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -248(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r10, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 6
	blt.s r18, r1, .LBB0_84
# %bb.11:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -246(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r11, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 7
	blt.s r18, r1, .LBB0_84
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -244(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r14, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 8
	blt.s r18, r1, .LBB0_84
# %bb.13:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -242(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r12, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 9
	blt.s r18, r1, .LBB0_84
# %bb.14:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -240(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r16, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 10
	blt.s r18, r1, .LBB0_84
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -238(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r15, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 11
	blt.s r18, r1, .LBB0_84
# %bb.16:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -236(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r22, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 12
	blt.s r18, r1, .LBB0_84
# %bb.17:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -234(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r17, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 13
	blt.s r18, r1, .LBB0_84
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -232(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r27, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 14
	blt.s r18, r1, .LBB0_84
# %bb.19:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -230(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r20, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 15
	blt.s r18, r1, .LBB0_84
# %bb.20:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -228(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -776(r30)                 # 4-byte Folded Spill
	addli r1, zero, 16
	blt.s r18, r1, .LBB0_164
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -226(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r23, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 17
	blt.s r18, r1, .LBB0_164
# %bb.22:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -224(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
	addli r1, zero, 18
	blt.s r18, r1, .LBB0_168
# %bb.23:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -222(r30)
	addli r2, r13, 0
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r25, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 19
	blt.s r18, r1, .LBB0_170
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -220(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
	addli r1, zero, 20
	blt.s r18, r1, .LBB0_175
# %bb.25:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -218(r30)
	addli r4, zero, 21
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r28, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_177
# %bb.26:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -216(r30)
	addli r4, zero, 22
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_180
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -214(r30)
	addli r4, zero, 23
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -980(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_183
# %bb.28:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -212(r30)
	addli r4, zero, 24
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_189
# %bb.29:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -210(r30)
	addli r4, zero, 25
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_191
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -208(r30)
	addli r4, zero, 26
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_201
# %bb.31:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -206(r30)
	addli r4, zero, 27
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_203
# %bb.32:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -204(r30)
	addli r4, zero, 28
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_206
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -202(r30)
	addli r4, zero, 29
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_208
# %bb.34:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -200(r30)
	addli r4, zero, 30
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_211
# %bb.35:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -198(r30)
	addli r4, zero, 31
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_213
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -196(r30)
	addli r4, zero, 32
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_216
# %bb.37:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -194(r30)
	addli r4, zero, 33
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_218
# %bb.38:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -192(r30)
	addli r4, zero, 34
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_228
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -190(r30)
	addli r4, zero, 35
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_230
# %bb.40:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -188(r30)
	addli r4, zero, 36
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_232
# %bb.41:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -186(r30)
	addli r4, zero, 37
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	lui r1, 790016
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_234
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -184(r30)
	addli r4, zero, 38
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_236
# %bb.43:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -182(r30)
	addli r4, zero, 39
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_238
# %bb.44:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -180(r30)
	addli r4, zero, 40
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_254
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -178(r30)
	addli r4, zero, 41
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_256
# %bb.46:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -176(r30)
	addli r4, zero, 42
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_258
# %bb.47:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -174(r30)
	addli r4, zero, 43
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_260
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -172(r30)
	addli r4, zero, 44
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_262
# %bb.49:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -170(r30)
	addli r4, zero, 45
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_264
# %bb.50:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -168(r30)
	addli r4, zero, 46
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_268
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -166(r30)
	addli r4, zero, 47
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_270
# %bb.52:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -164(r30)
	addli r4, zero, 48
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_272
# %bb.53:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -162(r30)
	addli r4, zero, 49
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_274
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -160(r30)
	addli r4, zero, 50
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_276
# %bb.55:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -158(r30)
	addli r4, zero, 51
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_278
# %bb.56:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -156(r30)
	addli r4, zero, 52
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_279
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -154(r30)
	addli r4, zero, 53
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_280
# %bb.58:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -152(r30)
	addli r4, zero, 54
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_281
# %bb.59:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -150(r30)
	addli r4, zero, 55
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_282
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -148(r30)
	addli r4, zero, 56
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_283
# %bb.61:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -146(r30)
	addli r4, zero, 57
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_284
# %bb.62:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -144(r30)
	addli r4, zero, 58
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_285
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -142(r30)
	addli r4, zero, 59
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_286
# %bb.64:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -140(r30)
	addli r4, zero, 60
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_287
# %bb.65:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -138(r30)
	addli r4, zero, 61
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_288
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -136(r30)
	addli r4, zero, 62
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_289
# %bb.67:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -134(r30)
	addli r4, zero, 63
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_290
# %bb.68:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -132(r30)
	addli r4, zero, 64
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_291
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -130(r30)
	addli r4, zero, 65
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1084(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_292
# %bb.70:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -128(r30)
	addli r4, zero, 66
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_293
# %bb.71:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -126(r30)
	addli r4, zero, 67
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1080(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_295
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -124(r30)
	addli r4, zero, 68
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_296
# %bb.73:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -122(r30)
	addli r4, zero, 69
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r26, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_298
# %bb.74:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -120(r30)
	addli r4, zero, 70
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_299
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -118(r30)
	addli r4, zero, 71
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r24, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_301
# %bb.76:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -116(r30)
	addli r4, zero, 72
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_302
# %bb.77:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -114(r30)
	addli r4, zero, 73
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r21, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_304
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -112(r30)
	addli r4, zero, 74
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_305
# %bb.79:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -110(r30)
	addli r4, zero, 75
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r19, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_307
# %bb.80:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -108(r30)
	addli r4, zero, 76
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_308
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -106(r30)
	addli r4, zero, 77
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r9, r1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r4, .LBB0_83
# %bb.82:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -104(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
.LBB0_83:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 35 is_stmt 0                # input.py:0:35
	loadli.w r18,  64(r30)
	addli r13, r2, 0
	addli r4, r9, 0
	j .LBB0_310
.LBB0_84:                               #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	storeli.w r1, -776(r30)                 # 4-byte Folded Spill
.LBB0_85:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
.LBB0_86:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
.LBB0_87:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
.LBB0_88:                               # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	addli r1, zero, 78
	storeli.w r13, -984(r30)                # 4-byte Folded Spill
	storeli.w r5, -992(r30)                 # 4-byte Folded Spill
	storeli.w r6, -996(r30)                 # 4-byte Folded Spill
	storeli.w r7, -1000(r30)                # 4-byte Folded Spill
	storeli.w r8, -1004(r30)                # 4-byte Folded Spill
	storeli.w r4, -1008(r30)                # 4-byte Folded Spill
	storeli.w r10, -1012(r30)               # 4-byte Folded Spill
	storeli.w r11, -1016(r30)               # 4-byte Folded Spill
	storeli.w r12, -1020(r30)               # 4-byte Folded Spill
	storeli.w r14, -1024(r30)               # 4-byte Folded Spill
	storeli.w r15, -1028(r30)               # 4-byte Folded Spill
	storeli.w r16, -1032(r30)               # 4-byte Folded Spill
	storeli.w r17, -1036(r30)               # 4-byte Folded Spill
	storeli.w r9, -1040(r30)                # 4-byte Folded Spill
	storeli.w r20, -1044(r30)               # 4-byte Folded Spill
	storeli.w r19, -1048(r30)               # 4-byte Folded Spill
	storeli.w r22, -1052(r30)               # 4-byte Folded Spill
	storeli.w r23, -1056(r30)               # 4-byte Folded Spill
	storeli.w r21, -1060(r30)               # 4-byte Folded Spill
	storeli.w r25, -1064(r30)               # 4-byte Folded Spill
	storeli.w r24, -1068(r30)               # 4-byte Folded Spill
	storeli.w r27, -1072(r30)               # 4-byte Folded Spill
	storeli.w r28, -1076(r30)               # 4-byte Folded Spill
	storeli.w r26, -1080(r30)               # 4-byte Folded Spill
	storeli.w r2, -980(r30)                 # 4-byte Folded Spill
	storeli.w r3, -1084(r30)                # 4-byte Folded Spill
	blt.s r18, r1, .LBB0_140
# %bb.89:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -102(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1196(r30)                # 4-byte Folded Spill
	addli r1, zero, 79
	blt.s r18, r1, .LBB0_141
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -100(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1228(r30)                # 4-byte Folded Spill
	addli r1, zero, 80
	blt.s r18, r1, .LBB0_142
# %bb.91:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -98(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1232(r30)                # 4-byte Folded Spill
	addli r1, zero, 81
	blt.s r18, r1, .LBB0_146
# %bb.92:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -96(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1236(r30)                # 4-byte Folded Spill
	addli r1, zero, 82
	blt.s r18, r1, .LBB0_147
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -94(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1240(r30)                # 4-byte Folded Spill
	addli r1, zero, 83
	blt.s r18, r1, .LBB0_152
# %bb.94:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -92(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1244(r30)                # 4-byte Folded Spill
	addli r1, zero, 84
	blt.s r18, r1, .LBB0_153
# %bb.95:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -90(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1248(r30)                # 4-byte Folded Spill
	addli r1, zero, 85
	blt.s r18, r1, .LBB0_154
# %bb.96:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -88(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1252(r30)                # 4-byte Folded Spill
	addli r1, zero, 86
	blt.s r18, r1, .LBB0_155
# %bb.97:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -86(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1256(r30)                # 4-byte Folded Spill
	addli r1, zero, 87
	blt.s r18, r1, .LBB0_156
# %bb.98:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -84(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1260(r30)                # 4-byte Folded Spill
	addli r1, zero, 88
	blt.s r18, r1, .LBB0_157
# %bb.99:                               #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -82(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1264(r30)                # 4-byte Folded Spill
	addli r1, zero, 89
	blt.s r18, r1, .LBB0_158
# %bb.100:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -80(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r19, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 90
	blt.s r18, r1, .LBB0_159
# %bb.101:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -78(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1268(r30)                # 4-byte Folded Spill
	addli r1, zero, 91
	blt.s r18, r1, .LBB0_161
# %bb.102:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -76(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r4, r1
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 92
	blt.s r18, r1, .LBB0_162
# %bb.103:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -74(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1272(r30)                # 4-byte Folded Spill
	addli r1, zero, 93
	blt.s r18, r1, .LBB0_165
# %bb.104:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -72(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1276(r30)                # 4-byte Folded Spill
	addli r1, zero, 94
	blt.s r18, r1, .LBB0_166
# %bb.105:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -70(r30)
	storeli.w r4, -1284(r30)                # 4-byte Folded Spill
	storeli.w r19, -1280(r30)               # 4-byte Folded Spill
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1288(r30)                # 4-byte Folded Spill
	addli r1, zero, 95
	blt.s r18, r1, .LBB0_169
# %bb.106:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -68(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	addli r1, zero, 96
	blt.s r18, r1, .LBB0_172
# %bb.107:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -66(r30)
	addli r2, zero, 97
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1292(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_176
# %bb.108:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -64(r30)
	addli r2, zero, 98
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_178
# %bb.109:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -62(r30)
	addli r2, zero, 99
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1296(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_182
# %bb.110:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -60(r30)
	addli r2, zero, 100
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_184
# %bb.111:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -58(r30)
	addli r2, zero, 101
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1300(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_190
# %bb.112:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -56(r30)
	addli r2, zero, 102
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_199
# %bb.113:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -54(r30)
	addli r2, zero, 103
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1304(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_202
# %bb.114:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -52(r30)
	addli r2, zero, 104
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_204
# %bb.115:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -50(r30)
	addli r2, zero, 105
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1308(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_207
# %bb.116:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -48(r30)
	addli r2, zero, 106
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_209
# %bb.117:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -46(r30)
	addli r2, zero, 107
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1312(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_212
# %bb.118:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -44(r30)
	addli r2, zero, 108
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_214
# %bb.119:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -42(r30)
	addli r2, zero, 109
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1316(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_217
# %bb.120:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -40(r30)
	addli r2, zero, 110
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	loadli.w r1,  64(r30)
	blt.s r1, r2, .LBB0_219
# %bb.121:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -38(r30)
	loadli.w r2,  64(r30)
	addli r7, zero, 111
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r1
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	blt.s r2, r7, .LBB0_229
# %bb.122:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r2, -36(r30)
	loadli.w r7,  64(r30)
	addli r8, zero, 112
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r2
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_231
# %bb.123:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -34(r30)
	addli r8, zero, 113
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_233
# %bb.124:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -32(r30)
	addli r8, zero, 114
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_235
# %bb.125:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -30(r30)
	addli r8, zero, 115
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_237
# %bb.126:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -28(r30)
	addli r8, zero, 116
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r2, -1120(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_253
# %bb.127:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -26(r30)
	addli r8, zero, 117
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_255
# %bb.128:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -24(r30)
	addli r8, zero, 118
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r2, -1112(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_257
# %bb.129:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -22(r30)
	addli r8, zero, 119
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_259
# %bb.130:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -20(r30)
	addli r8, zero, 120
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r7
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  64(r30)
	storeli.w r2, -1104(r30)                # 4-byte Folded Spill
	blt.s r7, r8, .LBB0_261
# %bb.131:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r7, -18(r30)
	loadli.w r8,  64(r30)
	addli r9, zero, 121
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r7
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	blt.s r8, r9, .LBB0_263
# %bb.132:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r8, -16(r30)
	addli r9, zero, 122
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r8
	.loc	1 23 33                         # input.py:23:33
	loadli.w r8,  64(r30)
	storeli.w r2, -1096(r30)                # 4-byte Folded Spill
	blt.s r8, r9, .LBB0_265
# %bb.133:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r8, -14(r30)
	loadli.w r9,  64(r30)
	addli r10, zero, 123
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r1, r8
	.loc	1 23 33                         # input.py:23:33
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	blt.s r9, r10, .LBB0_269
# %bb.134:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r9, -12(r30)
	addli r10, zero, 124
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r9
	.loc	1 23 33                         # input.py:23:33
	loadli.w r9,  64(r30)
	storeli.w r2, -1092(r30)                # 4-byte Folded Spill
	blt.s r9, r10, .LBB0_271
# %bb.135:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r9, -10(r30)
	loadli.w r10,  64(r30)
	addli r13, zero, 125
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r9, r9
	.loc	1 23 33                         # input.py:23:33
	blt.s r10, r13, .LBB0_273
# %bb.136:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r10, -8(r30)
	addli r13, zero, 126
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r2, r10
	.loc	1 23 33                         # input.py:23:33
	loadli.w r10,  64(r30)
	storeli.w r2, -1088(r30)                # 4-byte Folded Spill
	blt.s r10, r13, .LBB0_275
# %bb.137:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r10, -6(r30)
	loadli.w r13,  64(r30)
	addli r14, zero, 127
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r10, r10
	.loc	1 23 33                         # input.py:23:33
	blt.s r13, r14, .LBB0_277
# %bb.138:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r13, -4(r30)
	addli r14, zero, 128
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r13, r13
	.loc	1 23 33                         # input.py:23:33
	storeli.w r13, -988(r30)                # 4-byte Folded Spill
	loadli.w r13,  64(r30)
	blt.s r13, r14, .LBB0_226
# %bb.139:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r13, -2(r30)
	.loc	1 24 35                         # input.py:24:35
	hfloat2float.rn r8, r13
	j .LBB0_267
.LBB0_140:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 35 is_stmt 0                # input.py:0:35
	lui r1, 790016
	lui r8, 790016
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
	lui r20, 790016
	lui r11, 790016
	lui r15, 790016
	j .LBB0_143
.LBB0_141:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r8, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
	lui r20, 790016
	lui r11, 790016
	j .LBB0_143
.LBB0_142:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r8, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
	lui r20, 790016
.LBB0_143:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r3, 790016
	lui r4, 790016
	lui r18, 790016
	lui r16, 790016
	lui r21, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	storeli.w r8, -1152(r30)                # 4-byte Folded Spill
	storeli.w r8, -1156(r30)                # 4-byte Folded Spill
	storeli.w r8, -1160(r30)                # 4-byte Folded Spill
	storeli.w r8, -1164(r30)                # 4-byte Folded Spill
	storeli.w r8, -1168(r30)                # 4-byte Folded Spill
	storeli.w r8, -1172(r30)                # 4-byte Folded Spill
	storeli.w r8, -1176(r30)                # 4-byte Folded Spill
.LBB0_144:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25                         # input.py:24:25
	loadli.w r14,  -992(r30)                # 4-byte Folded Reload
	storeli.w r1, -380(r30)
	loadli.w r1,  -1116(r30)                # 4-byte Folded Reload
	storeli.w r2, -452(r30)
	loadli.w r2,  -1100(r30)                # 4-byte Folded Reload
	storeli.w r15, -460(r30)
	storeli.w r11, -456(r30)
	storeli.w r20, -448(r30)
	storeli.w r3, -444(r30)
	storeli.w r23, -440(r30)
	storeli.w r4, -436(r30)
	storeli.w r19, -432(r30)
	storeli.w r18, -428(r30)
	storeli.w r5, -424(r30)
	storeli.w r16, -420(r30)
	storeli.w r24, -416(r30)
	storeli.w r21, -412(r30)
	storeli.w r25, -408(r30)
	storeli.w r22, -404(r30)
	storeli.w r17, -400(r30)
	storeli.w r12, -396(r30)
	storeli.w r27, -388(r30)
	storeli.w r6, -372(r30)
	storeli.w r7, -364(r30)
	storeli.w r13, -356(r30)
	storeli.w r28, -348(r30)
	storeli.w r26, -340(r30)
	storeli.w r9, -276(r30)
	storeli.w r10, -268(r30)
	storeli.w r8, -260(r30)
	storeli.w r14, -768(r30)
	loadli.w r14,  -996(r30)                # 4-byte Folded Reload
	storeli.w r1, -376(r30)
	loadli.w r1,  -1124(r30)                # 4-byte Folded Reload
	storeli.w r2, -392(r30)
	loadli.w r2,  -1108(r30)                # 4-byte Folded Reload
	storeli.w r14, -764(r30)
	loadli.w r14,  -1000(r30)               # 4-byte Folded Reload
	storeli.w r1, -368(r30)
	loadli.w r1,  -1136(r30)                # 4-byte Folded Reload
	storeli.w r2, -384(r30)
	storeli.w r14, -760(r30)
	loadli.w r14,  -1004(r30)               # 4-byte Folded Reload
	storeli.w r1, -360(r30)
	loadli.w r1,  -1140(r30)                # 4-byte Folded Reload
	storeli.w r14, -756(r30)
	loadli.w r14,  -1012(r30)               # 4-byte Folded Reload
	storeli.w r1, -352(r30)
	loadli.w r1,  -1128(r30)                # 4-byte Folded Reload
	storeli.w r14, -752(r30)
	loadli.w r14,  -1016(r30)               # 4-byte Folded Reload
	storeli.w r1, -344(r30)
	loadli.w r1,  -1132(r30)                # 4-byte Folded Reload
	storeli.w r14, -748(r30)
	loadli.w r14,  -1024(r30)               # 4-byte Folded Reload
	storeli.w r1, -336(r30)
	loadli.w r1,  -1152(r30)                # 4-byte Folded Reload
	storeli.w r14, -744(r30)
	loadli.w r14,  -1020(r30)               # 4-byte Folded Reload
	storeli.w r1, -332(r30)
	loadli.w r1,  -1144(r30)                # 4-byte Folded Reload
	storeli.w r14, -740(r30)
	loadli.w r14,  -1032(r30)               # 4-byte Folded Reload
	storeli.w r1, -328(r30)
	loadli.w r1,  -1156(r30)                # 4-byte Folded Reload
	storeli.w r14, -736(r30)
	loadli.w r14,  -1028(r30)               # 4-byte Folded Reload
	storeli.w r1, -324(r30)
	loadli.w r1,  -1148(r30)                # 4-byte Folded Reload
	storeli.w r14, -732(r30)
	loadli.w r14,  -1052(r30)               # 4-byte Folded Reload
	storeli.w r1, -320(r30)
	loadli.w r1,  -1160(r30)                # 4-byte Folded Reload
	storeli.w r14, -728(r30)
	loadli.w r14,  -1036(r30)               # 4-byte Folded Reload
	storeli.w r1, -316(r30)
	loadli.w r1,  -1120(r30)                # 4-byte Folded Reload
	storeli.w r14, -724(r30)
	loadli.w r14,  -1072(r30)               # 4-byte Folded Reload
	storeli.w r1, -312(r30)
	loadli.w r1,  -1164(r30)                # 4-byte Folded Reload
	storeli.w r14, -720(r30)
	loadli.w r14,  -1044(r30)               # 4-byte Folded Reload
	storeli.w r1, -308(r30)
	loadli.w r1,  -1112(r30)                # 4-byte Folded Reload
	storeli.w r14, -716(r30)
	loadli.w r14,  -776(r30)                # 4-byte Folded Reload
	storeli.w r1, -304(r30)
	loadli.w r1,  -1168(r30)                # 4-byte Folded Reload
	storeli.w r14, -712(r30)
	loadli.w r14,  -1056(r30)               # 4-byte Folded Reload
	storeli.w r1, -300(r30)
	loadli.w r1,  -1104(r30)                # 4-byte Folded Reload
	storeli.w r14, -708(r30)
	loadli.w r14,  -812(r30)                # 4-byte Folded Reload
	storeli.w r1, -296(r30)
	loadli.w r1,  -1172(r30)                # 4-byte Folded Reload
	storeli.w r14, -704(r30)
	loadli.w r14,  -1064(r30)               # 4-byte Folded Reload
	storeli.w r1, -292(r30)
	loadli.w r1,  -1096(r30)                # 4-byte Folded Reload
	storeli.w r14, -700(r30)
	loadli.w r14,  -860(r30)                # 4-byte Folded Reload
	storeli.w r1, -288(r30)
	loadli.w r1,  -1176(r30)                # 4-byte Folded Reload
	storeli.w r14, -696(r30)
	loadli.w r14,  -1076(r30)               # 4-byte Folded Reload
	storeli.w r1, -284(r30)
	loadli.w r1,  -1092(r30)                # 4-byte Folded Reload
	storeli.w r14, -692(r30)
	loadli.w r14,  -864(r30)                # 4-byte Folded Reload
	storeli.w r1, -280(r30)
	loadli.w r1,  -1088(r30)                # 4-byte Folded Reload
	storeli.w r14, -688(r30)
	loadli.w r14,  -980(r30)                # 4-byte Folded Reload
	storeli.w r1, -272(r30)
	loadli.w r1,  -988(r30)                 # 4-byte Folded Reload
	storeli.w r14, -684(r30)
	loadli.w r14,  -868(r30)                # 4-byte Folded Reload
	storeli.w r1, -264(r30)
	storeli.w r14, -680(r30)
	loadli.w r14,  -772(r30)                # 4-byte Folded Reload
	storeli.w r14, -676(r30)
	loadli.w r14,  -872(r30)                # 4-byte Folded Reload
	storeli.w r14, -672(r30)
	loadli.w r14,  -784(r30)                # 4-byte Folded Reload
	storeli.w r14, -668(r30)
	loadli.w r14,  -876(r30)                # 4-byte Folded Reload
	storeli.w r14, -664(r30)
	loadli.w r14,  -792(r30)                # 4-byte Folded Reload
	storeli.w r14, -660(r30)
	loadli.w r14,  -880(r30)                # 4-byte Folded Reload
	storeli.w r14, -656(r30)
	loadli.w r14,  -800(r30)                # 4-byte Folded Reload
	storeli.w r14, -652(r30)
	loadli.w r14,  -884(r30)                # 4-byte Folded Reload
	storeli.w r14, -648(r30)
	loadli.w r14,  -808(r30)                # 4-byte Folded Reload
	storeli.w r14, -644(r30)
	loadli.w r14,  -888(r30)                # 4-byte Folded Reload
	storeli.w r14, -640(r30)
	loadli.w r14,  -820(r30)                # 4-byte Folded Reload
	storeli.w r14, -636(r30)
	loadli.w r14,  -892(r30)                # 4-byte Folded Reload
	storeli.w r14, -632(r30)
	loadli.w r14,  -828(r30)                # 4-byte Folded Reload
	storeli.w r14, -628(r30)
	loadli.w r14,  -896(r30)                # 4-byte Folded Reload
	storeli.w r14, -624(r30)
	loadli.w r14,  -836(r30)                # 4-byte Folded Reload
	storeli.w r14, -620(r30)
	loadli.w r14,  -900(r30)                # 4-byte Folded Reload
	storeli.w r14, -616(r30)
	loadli.w r14,  -844(r30)                # 4-byte Folded Reload
	storeli.w r14, -612(r30)
	loadli.w r14,  -904(r30)                # 4-byte Folded Reload
	storeli.w r14, -608(r30)
	loadli.w r14,  -852(r30)                # 4-byte Folded Reload
	storeli.w r14, -604(r30)
	loadli.w r14,  -908(r30)                # 4-byte Folded Reload
	storeli.w r14, -600(r30)
	loadli.w r14,  -856(r30)                # 4-byte Folded Reload
	storeli.w r14, -596(r30)
	loadli.w r14,  -916(r30)                # 4-byte Folded Reload
	storeli.w r14, -592(r30)
	loadli.w r14,  -848(r30)                # 4-byte Folded Reload
	storeli.w r14, -588(r30)
	loadli.w r14,  -920(r30)                # 4-byte Folded Reload
	storeli.w r14, -584(r30)
	loadli.w r14,  -840(r30)                # 4-byte Folded Reload
	storeli.w r14, -580(r30)
	loadli.w r14,  -924(r30)                # 4-byte Folded Reload
	storeli.w r14, -576(r30)
	loadli.w r14,  -832(r30)                # 4-byte Folded Reload
	storeli.w r14, -572(r30)
	loadli.w r14,  -928(r30)                # 4-byte Folded Reload
	storeli.w r14, -568(r30)
	loadli.w r14,  -824(r30)                # 4-byte Folded Reload
	storeli.w r14, -564(r30)
	loadli.w r14,  -932(r30)                # 4-byte Folded Reload
	storeli.w r14, -560(r30)
	loadli.w r14,  -816(r30)                # 4-byte Folded Reload
	storeli.w r14, -556(r30)
	loadli.w r14,  -936(r30)                # 4-byte Folded Reload
	storeli.w r14, -552(r30)
	loadli.w r14,  -804(r30)                # 4-byte Folded Reload
	storeli.w r14, -548(r30)
	loadli.w r14,  -940(r30)                # 4-byte Folded Reload
	storeli.w r14, -544(r30)
	loadli.w r14,  -796(r30)                # 4-byte Folded Reload
	storeli.w r14, -540(r30)
	loadli.w r14,  -944(r30)                # 4-byte Folded Reload
	storeli.w r14, -536(r30)
	loadli.w r14,  -788(r30)                # 4-byte Folded Reload
	storeli.w r14, -532(r30)
	loadli.w r14,  -948(r30)                # 4-byte Folded Reload
	storeli.w r14, -528(r30)
	loadli.w r14,  -780(r30)                # 4-byte Folded Reload
	storeli.w r14, -524(r30)
	loadli.w r14,  -952(r30)                # 4-byte Folded Reload
	storeli.w r14, -520(r30)
	loadli.w r14,  -1084(r30)               # 4-byte Folded Reload
	storeli.w r14, -516(r30)
	loadli.w r14,  -956(r30)                # 4-byte Folded Reload
	storeli.w r14, -512(r30)
	loadli.w r14,  -1080(r30)               # 4-byte Folded Reload
	storeli.w r14, -508(r30)
	loadli.w r14,  -960(r30)                # 4-byte Folded Reload
	storeli.w r14, -504(r30)
	loadli.w r14,  -1068(r30)               # 4-byte Folded Reload
	storeli.w r14, -500(r30)
	loadli.w r14,  -964(r30)                # 4-byte Folded Reload
	storeli.w r14, -496(r30)
	loadli.w r14,  -1060(r30)               # 4-byte Folded Reload
	storeli.w r14, -492(r30)
	loadli.w r14,  -968(r30)                # 4-byte Folded Reload
	storeli.w r14, -488(r30)
	loadli.w r14,  -1048(r30)               # 4-byte Folded Reload
	storeli.w r14, -484(r30)
	loadli.w r14,  -972(r30)                # 4-byte Folded Reload
	storeli.w r14, -480(r30)
	loadli.w r14,  -1040(r30)               # 4-byte Folded Reload
	storeli.w r14, -476(r30)
	loadli.w r14,  -976(r30)                # 4-byte Folded Reload
	storeli.w r14, -472(r30)
	loadli.w r14,  -1008(r30)               # 4-byte Folded Reload
	storeli.w r14, -468(r30)
	loadli.w r14,  -912(r30)                # 4-byte Folded Reload
	storeli.w r14, -464(r30)
	.loc	1 10 0 is_stmt 1                # input.py:10:0
	mfence { lm }
	loadli.w r1,  -1192(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_2
# %bb.145:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1212(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -768
	or r1, r2, r1
	load.d r[2:3], -1224(r30)               # 8-byte Folded Reload
	s_lm2gm r1, r4, 0(r[2:3])
	j .LBB0_2
.LBB0_146:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 0 is_stmt 0                 # input.py:0:0
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
	lui r20, 790016
	j .LBB0_148
.LBB0_147:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
.LBB0_148:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r3, 790016
.LBB0_149:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
.LBB0_150:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r18, 790016
.LBB0_151:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r16, 790016
	lui r21, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	storeli.w r2, -1152(r30)                # 4-byte Folded Spill
	storeli.w r2, -1156(r30)                # 4-byte Folded Spill
	storeli.w r2, -1160(r30)                # 4-byte Folded Spill
	storeli.w r2, -1164(r30)                # 4-byte Folded Spill
	storeli.w r2, -1168(r30)                # 4-byte Folded Spill
	storeli.w r2, -1172(r30)                # 4-byte Folded Spill
	storeli.w r2, -1176(r30)                # 4-byte Folded Spill
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	.loc	1 23 33 is_stmt 1               # input.py:23:33
	j .LBB0_144
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	lui r23, 790016
	j .LBB0_149
.LBB0_153:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	j .LBB0_149
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	lui r19, 790016
	j .LBB0_150
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	j .LBB0_150
.LBB0_156:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r5, 790016
	j .LBB0_151
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	j .LBB0_151
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	lui r1, 790016
	lui r17, 790016
	lui r25, 790016
	lui r24, 790016
	lui r21, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	j .LBB0_160
.LBB0_159:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r25, 790016
	lui r21, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	addli r24, r19, 0
.LBB0_160:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -1152(r30)                # 4-byte Folded Spill
	storeli.w r2, -1156(r30)                # 4-byte Folded Spill
	storeli.w r2, -1160(r30)                # 4-byte Folded Spill
	storeli.w r2, -1164(r30)                # 4-byte Folded Spill
	storeli.w r2, -1168(r30)                # 4-byte Folded Spill
	storeli.w r2, -1172(r30)                # 4-byte Folded Spill
	storeli.w r2, -1176(r30)                # 4-byte Folded Spill
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	j .LBB0_144
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	addli r24, r19, 0
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	lui r1, 790016
	lui r17, 790016
	lui r25, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	j .LBB0_163
.LBB0_162:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	addli r24, r19, 0
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	lui r17, 790016
	lui r22, 790016
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	addli r25, r4, 0
.LBB0_163:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r2, -1152(r30)                # 4-byte Folded Spill
	storeli.w r2, -1156(r30)                # 4-byte Folded Spill
	storeli.w r2, -1160(r30)                # 4-byte Folded Spill
	storeli.w r2, -1164(r30)                # 4-byte Folded Spill
	storeli.w r2, -1168(r30)                # 4-byte Folded Spill
	storeli.w r2, -1172(r30)                # 4-byte Folded Spill
	storeli.w r2, -1176(r30)                # 4-byte Folded Spill
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_144
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_85
.LBB0_165:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	addli r24, r19, 0
	addli r25, r4, 0
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	lui r1, 790016
	lui r17, 790016
	j .LBB0_167
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	lui r1, 790016
	addli r24, r19, 0
	addli r25, r4, 0
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
.LBB0_167:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r12, 790016
	lui r27, 790016
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	storeli.w r2, -1152(r30)                # 4-byte Folded Spill
	storeli.w r2, -1156(r30)                # 4-byte Folded Spill
	storeli.w r2, -1160(r30)                # 4-byte Folded Spill
	storeli.w r2, -1164(r30)                # 4-byte Folded Spill
	storeli.w r2, -1168(r30)                # 4-byte Folded Spill
	storeli.w r2, -1172(r30)                # 4-byte Folded Spill
	storeli.w r2, -1176(r30)                # 4-byte Folded Spill
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_144
.LBB0_168:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_171
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	j .LBB0_173
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	addli r13, r2, 0
	lui r2, 790016
.LBB0_171:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_86
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
.LBB0_173:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	lui r27, 790016
.LBB0_174:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r6, 790016
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	storeli.w r2, -1152(r30)                # 4-byte Folded Spill
	storeli.w r2, -1156(r30)                # 4-byte Folded Spill
	storeli.w r2, -1160(r30)                # 4-byte Folded Spill
	storeli.w r2, -1164(r30)                # 4-byte Folded Spill
	storeli.w r2, -1168(r30)                # 4-byte Folded Spill
	storeli.w r2, -1172(r30)                # 4-byte Folded Spill
	storeli.w r2, -1176(r30)                # 4-byte Folded Spill
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_144
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	loadli.w r18,  64(r30)
	addli r13, r2, 0
	lui r2, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_87
.LBB0_176:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	j .LBB0_179
.LBB0_177:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	j .LBB0_181
.LBB0_178:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
.LBB0_179:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r2, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	j .LBB0_174
.LBB0_180:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
.LBB0_181:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	addli r13, r2, 0
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	lui r2, 790016
	lui r4, 790016
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_88
.LBB0_182:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	j .LBB0_185
.LBB0_183:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	j .LBB0_192
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
.LBB0_185:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	lui r6, 790016
	lui r7, 790016
.LBB0_186:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r13, 790016
.LBB0_187:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r28, 790016
.LBB0_188:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_144
.LBB0_189:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	storeli.w r1, -772(r30)                 # 4-byte Folded Spill
	j .LBB0_192
.LBB0_190:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	j .LBB0_200
.LBB0_191:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
.LBB0_192:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
.LBB0_193:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
.LBB0_194:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
.LBB0_195:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
.LBB0_196:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
.LBB0_197:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
.LBB0_198:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r13, r2, 0
	loadli.w r18,  64(r30)
	loadli.w r2,  -980(r30)                 # 4-byte Folded Reload
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	lui r4, 790016
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_88
.LBB0_199:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	lui r7, 790016
	lui r13, 790016
	lui r28, 790016
	lui r26, 790016
	lui r9, 790016
	lui r10, 790016
	lui r8, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
.LBB0_200:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_144
.LBB0_201:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	j .LBB0_193
.LBB0_202:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	j .LBB0_205
.LBB0_203:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	j .LBB0_193
.LBB0_204:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
.LBB0_205:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	loadli.w r7,  -1304(r30)                # 4-byte Folded Reload
	j .LBB0_186
.LBB0_206:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	j .LBB0_194
.LBB0_207:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	j .LBB0_210
.LBB0_208:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	j .LBB0_194
.LBB0_209:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
.LBB0_210:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	loadli.w r7,  -1304(r30)                # 4-byte Folded Reload
	loadli.w r13,  -1308(r30)               # 4-byte Folded Reload
	j .LBB0_187
.LBB0_211:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	j .LBB0_195
.LBB0_212:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	j .LBB0_215
.LBB0_213:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	j .LBB0_195
.LBB0_214:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
.LBB0_215:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	loadli.w r7,  -1304(r30)                # 4-byte Folded Reload
	loadli.w r13,  -1308(r30)               # 4-byte Folded Reload
	loadli.w r28,  -1312(r30)               # 4-byte Folded Reload
	j .LBB0_188
.LBB0_216:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	j .LBB0_196
.LBB0_217:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	j .LBB0_220
.LBB0_218:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	j .LBB0_196
.LBB0_219:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
.LBB0_220:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
.LBB0_221:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
.LBB0_222:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
.LBB0_223:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
.LBB0_224:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
.LBB0_225:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	lui r9, 790016
	lui r10, 790016
.LBB0_226:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	loadli.w r7,  -1304(r30)                # 4-byte Folded Reload
	loadli.w r13,  -1308(r30)               # 4-byte Folded Reload
	loadli.w r28,  -1312(r30)               # 4-byte Folded Reload
	lui r8, 790016
.LBB0_227:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r26,  -1316(r30)               # 4-byte Folded Reload
	j .LBB0_144
.LBB0_228:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	j .LBB0_197
.LBB0_229:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r2, 790016
	storeli.w r2, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	j .LBB0_221
.LBB0_230:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	j .LBB0_197
.LBB0_231:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	j .LBB0_221
.LBB0_232:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	j .LBB0_198
.LBB0_233:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	j .LBB0_222
.LBB0_234:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	j .LBB0_239
.LBB0_235:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	j .LBB0_222
.LBB0_236:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	j .LBB0_239
.LBB0_237:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	j .LBB0_223
.LBB0_238:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
.LBB0_239:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
.LBB0_240:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
.LBB0_241:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
.LBB0_242:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
.LBB0_243:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
.LBB0_244:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
.LBB0_245:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
.LBB0_246:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
.LBB0_247:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
.LBB0_248:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
.LBB0_249:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
.LBB0_250:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
.LBB0_251:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
.LBB0_252:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r13, r2, 0
	loadli.w r18,  64(r30)
	loadli.w r2,  -980(r30)                 # 4-byte Folded Reload
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	j .LBB0_88
.LBB0_253:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	j .LBB0_223
.LBB0_254:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	j .LBB0_240
.LBB0_255:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	j .LBB0_224
.LBB0_256:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	j .LBB0_240
.LBB0_257:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	j .LBB0_224
.LBB0_258:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	j .LBB0_241
.LBB0_259:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	j .LBB0_225
.LBB0_260:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	j .LBB0_241
.LBB0_261:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r7, 790016
	storeli.w r7, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	j .LBB0_225
.LBB0_262:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	j .LBB0_242
.LBB0_263:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r8, 790016
	storeli.w r8, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	j .LBB0_266
.LBB0_264:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	j .LBB0_242
.LBB0_265:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r8, 790016
	storeli.w r8, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
.LBB0_266:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	lui r9, 790016
	lui r10, 790016
.LBB0_267:                              # %.thread4327
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r15,  -1196(r30)               # 4-byte Folded Reload
	loadli.w r11,  -1228(r30)               # 4-byte Folded Reload
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	loadli.w r20,  -1236(r30)               # 4-byte Folded Reload
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	loadli.w r23,  -1244(r30)               # 4-byte Folded Reload
	loadli.w r19,  -1252(r30)               # 4-byte Folded Reload
	loadli.w r4,  -1248(r30)                # 4-byte Folded Reload
	loadli.w r5,  -1260(r30)                # 4-byte Folded Reload
	loadli.w r24,  -1280(r30)               # 4-byte Folded Reload
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	loadli.w r25,  -1284(r30)               # 4-byte Folded Reload
	loadli.w r17,  -1276(r30)               # 4-byte Folded Reload
	loadli.w r16,  -1264(r30)               # 4-byte Folded Reload
	loadli.w r21,  -1268(r30)               # 4-byte Folded Reload
	loadli.w r22,  -1272(r30)               # 4-byte Folded Reload
	loadli.w r12,  -1288(r30)               # 4-byte Folded Reload
	loadli.w r27,  -1292(r30)               # 4-byte Folded Reload
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	loadli.w r6,  -1300(r30)                # 4-byte Folded Reload
	loadli.w r7,  -1304(r30)                # 4-byte Folded Reload
	loadli.w r13,  -1308(r30)               # 4-byte Folded Reload
	loadli.w r28,  -1312(r30)               # 4-byte Folded Reload
	j .LBB0_227
.LBB0_268:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	j .LBB0_243
.LBB0_269:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r9, 790016
	lui r10, 790016
	storeli.w r9, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	j .LBB0_226
.LBB0_270:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	j .LBB0_243
.LBB0_271:                              #   in Loop: Header=BB0_3 Depth=1
	lui r9, 790016
	lui r1, 790016
	lui r10, 790016
	storeli.w r9, -988(r30)                 # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	j .LBB0_226
.LBB0_272:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	j .LBB0_244
.LBB0_273:                              #   in Loop: Header=BB0_3 Depth=1
	lui r10, 790016
	lui r1, 790016
	storeli.w r10, -988(r30)                # 4-byte Folded Spill
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	j .LBB0_226
.LBB0_274:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	j .LBB0_244
.LBB0_275:                              #   in Loop: Header=BB0_3 Depth=1
	lui r10, 790016
	storeli.w r10, -988(r30)                # 4-byte Folded Spill
	j .LBB0_226
.LBB0_276:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	j .LBB0_245
.LBB0_277:                              #   in Loop: Header=BB0_3 Depth=1
	lui r13, 790016
	storeli.w r13, -988(r30)                # 4-byte Folded Spill
	j .LBB0_226
.LBB0_278:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	j .LBB0_245
.LBB0_279:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	j .LBB0_246
.LBB0_280:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	j .LBB0_246
.LBB0_281:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	j .LBB0_247
.LBB0_282:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	j .LBB0_247
.LBB0_283:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	j .LBB0_248
.LBB0_284:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	j .LBB0_248
.LBB0_285:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	j .LBB0_249
.LBB0_286:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	j .LBB0_249
.LBB0_287:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	j .LBB0_250
.LBB0_288:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	j .LBB0_250
.LBB0_289:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -780(r30)                 # 4-byte Folded Spill
	j .LBB0_251
.LBB0_290:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
	j .LBB0_251
.LBB0_291:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
	j .LBB0_252
.LBB0_292:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	j .LBB0_294
.LBB0_293:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
.LBB0_294:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r13, r2, 0
	j .LBB0_315
.LBB0_295:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	j .LBB0_297
.LBB0_296:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
.LBB0_297:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r13, r2, 0
	j .LBB0_314
.LBB0_298:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	j .LBB0_300
.LBB0_299:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
.LBB0_300:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r13, r2, 0
	j .LBB0_313
.LBB0_301:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	j .LBB0_303
.LBB0_302:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
.LBB0_303:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r13, r2, 0
	j .LBB0_312
.LBB0_304:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	j .LBB0_306
.LBB0_305:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
	lui r1, 790016
.LBB0_306:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r13, r2, 0
	j .LBB0_311
.LBB0_307:                              #   in Loop: Header=BB0_3 Depth=1
	lui r1, 790016
	lui r4, 790016
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	j .LBB0_309
.LBB0_308:                              #   in Loop: Header=BB0_3 Depth=1
	lui r4, 790016
.LBB0_309:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r18,  64(r30)
	addli r13, r2, 0
.LBB0_310:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r9, r19, 0
.LBB0_311:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r19, r21, 0
.LBB0_312:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r21, r24, 0
.LBB0_313:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r24, r26, 0
.LBB0_314:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r26,  -1080(r30)               # 4-byte Folded Reload
.LBB0_315:                              # %.thread3003
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -980(r30)                 # 4-byte Folded Reload
	loadli.w r3,  -1084(r30)                # 4-byte Folded Reload
	j .LBB0_88
.LBB0_316:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin is_stmt 1 # input.py:25:4
	addli sp, sp, 1320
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
	.long	1448                            # 0x5a8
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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp16-0-0" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
