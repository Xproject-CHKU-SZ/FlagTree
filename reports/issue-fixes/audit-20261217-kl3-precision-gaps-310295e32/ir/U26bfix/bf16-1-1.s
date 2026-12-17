	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/bf16-1-1" "input.py"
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
	storeli.w r2, -1016(r30)                # 4-byte Folded Spill
	ble.s r2, r1, .LBB0_262
# %bb.1:                                # %.lr.ph
	core_id r9
	loadli.w r10,  8(r30)
	loadli.w r13,  12(r30)
	loadli.w r6,  40(r30)
	load_param_i r16, 1
	addli r19, zero, 128
	load.d r[11:12], 16(r30)
	loadli.w r2,  44(r30)
	load.d r[4:5], 48(r30)
	load.d r[7:8], 32(r30)
	load.d r[14:15], 0(r30)
	loadli.w r3,  64(r30)
	andi r9, r9, 63
	storeli.w r16, -1020(r30)               # 4-byte Folded Spill
	setlti r18, r13, 1
	setle.s r10, r10, r9
	setle.s r6, r6, r9
	zext_int2long r[16:17], r9
	addli r9, zero, 1
	mul.sl r[11:12], r[11:12], r[16:17]
	mul.sl r[4:5], r[4:5], r[16:17]
	or r10, r10, r18
	storeli.w r10, -1024(r30)               # 4-byte Folded Spill
	min.u r10, r13, r19
	slli r10, r10, 1
	storeli.w r10, -1032(r30)               # 4-byte Folded Spill
	sll.d r[9:10], r[11:12], r9
	setlti r11, r2, 1
	min.u r2, r2, r19
	or r6, r6, r11
	add.ul r[9:10], r[14:15], r[9:10]
	slli r2, r2, 2
	storeli.w r6, -1028(r30)                # 4-byte Folded Spill
	addli r6, zero, 2
	store.d r[9:10], -1040(r30)             # 8-byte Folded Spill
	storeli.w r2, -1044(r30)                # 4-byte Folded Spill
	sll.d r[4:5], r[4:5], r6
	lui r6, 790016
	add.ul r[4:5], r[7:8], r[4:5]
	store.d r[4:5], -1056(r30)              # 8-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1020(r30)                # 4-byte Folded Reload
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	add.s r1, r1, r2
	loadli.w r2,  -1016(r30)                # 4-byte Folded Reload
	blt.s r1, r2, .LBB0_3
	j .LBB0_262
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r2,  -1024(r30)                # 4-byte Folded Reload
	bneq r2, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r4,  -1032(r30)                # 4-byte Folded Reload
	lui r2, 983040
	addli r7, r30, -256
	or r2, r4, r2
	load.d r[4:5], -1040(r30)               # 8-byte Folded Reload
	l_gm2lm r2, r7, 0(r[4:5])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	mfence { lm }
	.loc	1 23 33                         # input.py:23:33
	blt.s zero, r3, .LBB0_7
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r2, 790016
	j .LBB0_8
.LBB0_7:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -256(r30)
	bfloat2float.rn r2, r2
.LBB0_8:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -772(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 2
	blt.s r2, r3, .LBB0_10
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_11
.LBB0_10:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -252(r30)
	bfloat2float.rn r2, r2
.LBB0_11:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -776(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 3
	blt.s r2, r3, .LBB0_13
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_14
.LBB0_13:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -250(r30)
	bfloat2float.rn r2, r2
.LBB0_14:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -780(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 5
	blt.s r2, r3, .LBB0_16
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_17
.LBB0_16:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -246(r30)
	bfloat2float.rn r2, r2
.LBB0_17:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -784(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 6
	blt.s r2, r3, .LBB0_19
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_20
.LBB0_19:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -244(r30)
	bfloat2float.rn r2, r2
.LBB0_20:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -788(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 8
	blt.s r2, r3, .LBB0_22
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_23
.LBB0_22:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -240(r30)
	bfloat2float.rn r2, r2
.LBB0_23:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -792(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 9
	blt.s r2, r3, .LBB0_25
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_26
.LBB0_25:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -238(r30)
	bfloat2float.rn r2, r2
.LBB0_26:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -796(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 11
	blt.s r2, r3, .LBB0_28
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_29
.LBB0_28:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -234(r30)
	bfloat2float.rn r2, r2
.LBB0_29:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -800(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 12
	blt.s r2, r3, .LBB0_31
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_32
.LBB0_31:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -232(r30)
	bfloat2float.rn r2, r2
.LBB0_32:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -804(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 14
	blt.s r2, r3, .LBB0_34
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_35
.LBB0_34:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -228(r30)
	bfloat2float.rn r2, r2
.LBB0_35:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -808(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 15
	blt.s r2, r3, .LBB0_37
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_38
.LBB0_37:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -226(r30)
	bfloat2float.rn r2, r2
.LBB0_38:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -812(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 17
	blt.s r2, r3, .LBB0_40
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_41
.LBB0_40:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -222(r30)
	bfloat2float.rn r2, r2
.LBB0_41:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -816(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 18
	blt.s r2, r3, .LBB0_43
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_44
.LBB0_43:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -220(r30)
	bfloat2float.rn r2, r2
.LBB0_44:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -820(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 20
	blt.s r2, r3, .LBB0_46
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_47
.LBB0_46:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -216(r30)
	bfloat2float.rn r2, r2
.LBB0_47:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -824(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 21
	blt.s r2, r3, .LBB0_49
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_50
.LBB0_49:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -214(r30)
	bfloat2float.rn r2, r2
.LBB0_50:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -828(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 23
	blt.s r2, r3, .LBB0_52
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_53
.LBB0_52:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -210(r30)
	bfloat2float.rn r2, r2
.LBB0_53:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -832(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 24
	blt.s r2, r3, .LBB0_55
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_56
.LBB0_55:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -208(r30)
	bfloat2float.rn r2, r2
.LBB0_56:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -836(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 26
	blt.s r2, r3, .LBB0_58
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_59
.LBB0_58:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -204(r30)
	bfloat2float.rn r2, r2
.LBB0_59:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -840(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 27
	blt.s r2, r3, .LBB0_61
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_62
.LBB0_61:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -202(r30)
	bfloat2float.rn r2, r2
.LBB0_62:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -844(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 29
	blt.s r2, r3, .LBB0_64
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_65
.LBB0_64:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -198(r30)
	bfloat2float.rn r2, r2
.LBB0_65:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -848(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 30
	blt.s r2, r3, .LBB0_67
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_68
.LBB0_67:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -196(r30)
	bfloat2float.rn r2, r2
.LBB0_68:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -852(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 32
	blt.s r2, r3, .LBB0_70
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -192(r30)
	bfloat2float.rn r2, r2
.LBB0_71:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -856(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 33
	blt.s r2, r3, .LBB0_73
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_74
.LBB0_73:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -190(r30)
	bfloat2float.rn r2, r2
.LBB0_74:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -860(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 35
	blt.s r2, r3, .LBB0_76
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_77
.LBB0_76:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -186(r30)
	bfloat2float.rn r2, r2
.LBB0_77:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -864(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 36
	blt.s r2, r3, .LBB0_79
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_80
.LBB0_79:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -184(r30)
	bfloat2float.rn r2, r2
.LBB0_80:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -868(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 38
	blt.s r2, r3, .LBB0_82
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_83
.LBB0_82:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -180(r30)
	bfloat2float.rn r2, r2
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -872(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 39
	blt.s r2, r3, .LBB0_85
# %bb.84:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_86
.LBB0_85:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -178(r30)
	bfloat2float.rn r2, r2
.LBB0_86:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -876(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 41
	blt.s r2, r3, .LBB0_88
# %bb.87:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_89
.LBB0_88:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -174(r30)
	bfloat2float.rn r2, r2
.LBB0_89:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -880(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 42
	blt.s r2, r3, .LBB0_91
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_92
.LBB0_91:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -172(r30)
	bfloat2float.rn r2, r2
.LBB0_92:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -884(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 44
	blt.s r2, r3, .LBB0_94
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_95
.LBB0_94:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -168(r30)
	bfloat2float.rn r2, r2
.LBB0_95:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -888(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 45
	blt.s r2, r3, .LBB0_97
# %bb.96:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_98
.LBB0_97:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -166(r30)
	bfloat2float.rn r2, r2
.LBB0_98:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -892(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 47
	blt.s r2, r3, .LBB0_100
# %bb.99:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_101
.LBB0_100:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -162(r30)
	bfloat2float.rn r2, r2
.LBB0_101:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -896(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 48
	blt.s r2, r3, .LBB0_103
# %bb.102:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_104
.LBB0_103:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -160(r30)
	bfloat2float.rn r2, r2
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -900(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 50
	blt.s r2, r3, .LBB0_106
# %bb.105:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_107
.LBB0_106:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -156(r30)
	bfloat2float.rn r2, r2
.LBB0_107:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -904(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 51
	blt.s r2, r3, .LBB0_109
# %bb.108:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_110
.LBB0_109:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -154(r30)
	bfloat2float.rn r2, r2
.LBB0_110:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -908(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 53
	blt.s r2, r3, .LBB0_112
# %bb.111:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_113
.LBB0_112:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -150(r30)
	bfloat2float.rn r2, r2
.LBB0_113:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -912(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 54
	blt.s r2, r3, .LBB0_115
# %bb.114:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_116
.LBB0_115:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -148(r30)
	bfloat2float.rn r2, r2
.LBB0_116:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -916(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 56
	blt.s r2, r3, .LBB0_118
# %bb.117:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_119
.LBB0_118:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -144(r30)
	bfloat2float.rn r2, r2
.LBB0_119:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -920(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 57
	blt.s r2, r3, .LBB0_121
# %bb.120:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_122
.LBB0_121:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -142(r30)
	bfloat2float.rn r2, r2
.LBB0_122:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -924(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 59
	blt.s r2, r3, .LBB0_124
# %bb.123:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_125
.LBB0_124:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -138(r30)
	bfloat2float.rn r2, r2
.LBB0_125:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -928(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 60
	blt.s r2, r3, .LBB0_127
# %bb.126:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_128
.LBB0_127:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -136(r30)
	bfloat2float.rn r2, r2
.LBB0_128:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -932(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 62
	blt.s r2, r3, .LBB0_130
# %bb.129:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_131
.LBB0_130:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -132(r30)
	bfloat2float.rn r2, r2
.LBB0_131:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -936(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 63
	blt.s r2, r3, .LBB0_133
# %bb.132:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_134
.LBB0_133:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -130(r30)
	bfloat2float.rn r2, r2
.LBB0_134:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -940(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 65
	blt.s r2, r3, .LBB0_136
# %bb.135:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_137
.LBB0_136:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -126(r30)
	bfloat2float.rn r2, r2
.LBB0_137:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -944(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 66
	blt.s r2, r3, .LBB0_139
# %bb.138:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_140
.LBB0_139:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -124(r30)
	bfloat2float.rn r2, r2
.LBB0_140:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -948(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 68
	blt.s r2, r3, .LBB0_142
# %bb.141:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_143
.LBB0_142:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -120(r30)
	bfloat2float.rn r2, r2
.LBB0_143:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -952(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 69
	blt.s r2, r3, .LBB0_145
# %bb.144:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_146
.LBB0_145:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -118(r30)
	bfloat2float.rn r2, r2
.LBB0_146:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -956(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 71
	blt.s r2, r3, .LBB0_148
# %bb.147:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_149
.LBB0_148:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -114(r30)
	bfloat2float.rn r2, r2
.LBB0_149:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -960(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 72
	blt.s r2, r3, .LBB0_151
# %bb.150:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_152
.LBB0_151:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -112(r30)
	bfloat2float.rn r2, r2
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -964(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 74
	blt.s r2, r3, .LBB0_154
# %bb.153:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_155
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -108(r30)
	bfloat2float.rn r2, r2
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -972(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 75
	blt.s r2, r3, .LBB0_157
# %bb.156:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_158
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -106(r30)
	bfloat2float.rn r2, r2
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -980(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 77
	blt.s r2, r3, .LBB0_160
# %bb.159:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_161
.LBB0_160:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -102(r30)
	bfloat2float.rn r2, r2
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -988(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 78
	blt.s r2, r3, .LBB0_163
# %bb.162:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_164
.LBB0_163:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -100(r30)
	bfloat2float.rn r2, r2
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -996(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 80
	blt.s r2, r3, .LBB0_166
# %bb.165:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_167
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -96(r30)
	bfloat2float.rn r2, r2
.LBB0_167:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -1004(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 81
	blt.s r2, r3, .LBB0_169
# %bb.168:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_170
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -94(r30)
	bfloat2float.rn r2, r2
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -1012(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 83
	blt.s r2, r3, .LBB0_172
# %bb.171:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r18, 790016
	j .LBB0_173
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -90(r30)
	bfloat2float.rn r18, r2
.LBB0_173:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 84
	blt.s r2, r3, .LBB0_175
# %bb.174:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r12, 790016
	j .LBB0_176
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -88(r30)
	bfloat2float.rn r12, r2
.LBB0_176:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 86
	blt.s r2, r3, .LBB0_178
# %bb.177:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_179
.LBB0_178:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -84(r30)
	bfloat2float.rn r2, r2
.LBB0_179:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -968(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 87
	blt.s r2, r3, .LBB0_181
# %bb.180:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_182
.LBB0_181:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -82(r30)
	bfloat2float.rn r2, r2
.LBB0_182:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -976(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 89
	blt.s r2, r3, .LBB0_184
# %bb.183:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_185
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -78(r30)
	bfloat2float.rn r2, r2
.LBB0_185:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -984(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 90
	blt.s r2, r3, .LBB0_187
# %bb.186:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_188
.LBB0_187:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -76(r30)
	bfloat2float.rn r2, r2
.LBB0_188:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -992(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 92
	blt.s r2, r3, .LBB0_190
# %bb.189:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_191
.LBB0_190:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -72(r30)
	bfloat2float.rn r2, r2
.LBB0_191:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -1000(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 93
	blt.s r2, r3, .LBB0_193
# %bb.192:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_194
.LBB0_193:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -70(r30)
	bfloat2float.rn r2, r2
.LBB0_194:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r2, -1008(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r2, zero, 95
	blt.s r2, r3, .LBB0_196
# %bb.195:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r17, 790016
	j .LBB0_197
.LBB0_196:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -66(r30)
	bfloat2float.rn r17, r2
.LBB0_197:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 96
	blt.s r2, r3, .LBB0_199
# %bb.198:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r11, 790016
	j .LBB0_200
.LBB0_199:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -64(r30)
	bfloat2float.rn r11, r2
.LBB0_200:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 98
	blt.s r2, r3, .LBB0_202
# %bb.201:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r13, 790016
	j .LBB0_203
.LBB0_202:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -60(r30)
	bfloat2float.rn r13, r2
.LBB0_203:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 99
	blt.s r2, r3, .LBB0_205
# %bb.204:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r19, 790016
	j .LBB0_206
.LBB0_205:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -58(r30)
	bfloat2float.rn r19, r2
.LBB0_206:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 101
	blt.s r2, r3, .LBB0_208
# %bb.207:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r20, 790016
	j .LBB0_209
.LBB0_208:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -54(r30)
	bfloat2float.rn r20, r2
.LBB0_209:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 102
	blt.s r2, r3, .LBB0_211
# %bb.210:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r21, 790016
	j .LBB0_212
.LBB0_211:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -52(r30)
	bfloat2float.rn r21, r2
.LBB0_212:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 104
	blt.s r2, r3, .LBB0_214
# %bb.213:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r22, 790016
	j .LBB0_215
.LBB0_214:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -48(r30)
	bfloat2float.rn r22, r2
.LBB0_215:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 105
	blt.s r2, r3, .LBB0_217
# %bb.216:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r4, 790016
	j .LBB0_218
.LBB0_217:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -46(r30)
	bfloat2float.rn r4, r2
.LBB0_218:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 107
	blt.s r2, r3, .LBB0_220
# %bb.219:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r5, 790016
	j .LBB0_221
.LBB0_220:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -42(r30)
	bfloat2float.rn r5, r2
.LBB0_221:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 108
	blt.s r2, r3, .LBB0_223
# %bb.222:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r9, 790016
	j .LBB0_224
.LBB0_223:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -40(r30)
	bfloat2float.rn r9, r2
.LBB0_224:                              #   in Loop: Header=BB0_3 Depth=1
	addli r2, zero, 110
	blt.s r2, r3, .LBB0_226
# %bb.225:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	j .LBB0_227
.LBB0_226:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r2, -36(r30)
	bfloat2float.rn r2, r2
.LBB0_227:                              #   in Loop: Header=BB0_3 Depth=1
	addli r7, zero, 111
	blt.s r7, r3, .LBB0_229
# %bb.228:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r24, 790016
	j .LBB0_230
.LBB0_229:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r7, -34(r30)
	bfloat2float.rn r24, r7
.LBB0_230:                              #   in Loop: Header=BB0_3 Depth=1
	addli r7, zero, 113
	blt.s r7, r3, .LBB0_232
# %bb.231:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r25, 790016
	j .LBB0_233
.LBB0_232:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r7, -30(r30)
	bfloat2float.rn r25, r7
.LBB0_233:                              #   in Loop: Header=BB0_3 Depth=1
	addli r7, zero, 114
	blt.s r7, r3, .LBB0_235
# %bb.234:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r7, 790016
	j .LBB0_236
.LBB0_235:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r7, -28(r30)
	bfloat2float.rn r7, r7
.LBB0_236:                              #   in Loop: Header=BB0_3 Depth=1
	addli r8, zero, 116
	blt.s r8, r3, .LBB0_238
# %bb.237:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r8, 790016
	j .LBB0_239
.LBB0_238:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r8, -24(r30)
	bfloat2float.rn r8, r8
.LBB0_239:                              #   in Loop: Header=BB0_3 Depth=1
	addli r14, zero, 117
	blt.s r14, r3, .LBB0_241
# %bb.240:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r26, 790016
	j .LBB0_242
.LBB0_241:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r14, -22(r30)
	bfloat2float.rn r26, r14
.LBB0_242:                              #   in Loop: Header=BB0_3 Depth=1
	addli r14, zero, 119
	blt.s r14, r3, .LBB0_244
# %bb.243:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r23, 790016
	j .LBB0_245
.LBB0_244:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r14, -18(r30)
	bfloat2float.rn r23, r14
.LBB0_245:                              #   in Loop: Header=BB0_3 Depth=1
	addli r14, zero, 120
	blt.s r14, r3, .LBB0_247
# %bb.246:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r27, 790016
	j .LBB0_248
.LBB0_247:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r14, -16(r30)
	bfloat2float.rn r27, r14
.LBB0_248:                              #   in Loop: Header=BB0_3 Depth=1
	addli r14, zero, 122
	blt.s r14, r3, .LBB0_250
# %bb.249:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r28, 790016
	j .LBB0_251
.LBB0_250:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r14, -12(r30)
	bfloat2float.rn r28, r14
.LBB0_251:                              #   in Loop: Header=BB0_3 Depth=1
	addli r14, zero, 123
	blt.s r14, r3, .LBB0_253
# %bb.252:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r14, 790016
	j .LBB0_254
.LBB0_253:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r14, -10(r30)
	bfloat2float.rn r14, r14
.LBB0_254:                              #   in Loop: Header=BB0_3 Depth=1
	addli r15, zero, 125
	blt.s r15, r3, .LBB0_256
# %bb.255:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r15, 790016
	j .LBB0_257
.LBB0_256:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r15, -6(r30)
	bfloat2float.rn r15, r15
.LBB0_257:                              #   in Loop: Header=BB0_3 Depth=1
	addli r16, zero, 126
	blt.s r16, r3, .LBB0_259
# %bb.258:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r10, 790016
	j .LBB0_260
.LBB0_259:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r10, -4(r30)
	bfloat2float.rn r10, r10
.LBB0_260:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25 is_stmt 1               # input.py:24:25
	loadli.w r16,  -772(r30)                # 4-byte Folded Reload
	storeli.w r12, -432(r30)
	loadli.w r12,  -968(r30)                # 4-byte Folded Reload
	storeli.w r18, -436(r30)
	storeli.w r6, -764(r30)
	storeli.w r6, -752(r30)
	storeli.w r6, -740(r30)
	storeli.w r6, -728(r30)
	storeli.w r6, -716(r30)
	storeli.w r6, -704(r30)
	storeli.w r6, -692(r30)
	storeli.w r6, -680(r30)
	storeli.w r6, -668(r30)
	storeli.w r6, -656(r30)
	storeli.w r6, -644(r30)
	storeli.w r6, -632(r30)
	storeli.w r6, -620(r30)
	storeli.w r6, -608(r30)
	storeli.w r6, -596(r30)
	storeli.w r6, -584(r30)
	storeli.w r6, -572(r30)
	storeli.w r6, -560(r30)
	storeli.w r6, -548(r30)
	storeli.w r6, -536(r30)
	storeli.w r6, -524(r30)
	storeli.w r6, -512(r30)
	storeli.w r6, -500(r30)
	storeli.w r6, -488(r30)
	storeli.w r6, -476(r30)
	storeli.w r6, -464(r30)
	storeli.w r6, -452(r30)
	storeli.w r6, -440(r30)
	storeli.w r6, -428(r30)
	storeli.w r6, -416(r30)
	storeli.w r6, -404(r30)
	storeli.w r6, -392(r30)
	storeli.w r17, -388(r30)
	storeli.w r11, -384(r30)
	storeli.w r6, -380(r30)
	storeli.w r13, -376(r30)
	storeli.w r19, -372(r30)
	storeli.w r6, -368(r30)
	storeli.w r20, -364(r30)
	storeli.w r21, -360(r30)
	storeli.w r6, -356(r30)
	storeli.w r22, -352(r30)
	storeli.w r4, -348(r30)
	storeli.w r6, -344(r30)
	storeli.w r5, -340(r30)
	storeli.w r9, -336(r30)
	storeli.w r6, -332(r30)
	storeli.w r2, -328(r30)
	storeli.w r24, -324(r30)
	storeli.w r6, -320(r30)
	storeli.w r25, -316(r30)
	storeli.w r7, -312(r30)
	storeli.w r6, -308(r30)
	storeli.w r8, -304(r30)
	storeli.w r26, -300(r30)
	storeli.w r6, -296(r30)
	storeli.w r23, -292(r30)
	storeli.w r27, -288(r30)
	storeli.w r6, -284(r30)
	storeli.w r28, -280(r30)
	storeli.w r14, -276(r30)
	storeli.w r6, -272(r30)
	storeli.w r15, -268(r30)
	storeli.w r10, -264(r30)
	storeli.w r6, -260(r30)
	storeli.w r16, -768(r30)
	loadli.w r16,  -776(r30)                # 4-byte Folded Reload
	storeli.w r12, -424(r30)
	loadli.w r12,  -976(r30)                # 4-byte Folded Reload
	storeli.w r16, -760(r30)
	loadli.w r16,  -780(r30)                # 4-byte Folded Reload
	storeli.w r12, -420(r30)
	loadli.w r12,  -984(r30)                # 4-byte Folded Reload
	storeli.w r16, -756(r30)
	loadli.w r16,  -784(r30)                # 4-byte Folded Reload
	storeli.w r12, -412(r30)
	loadli.w r12,  -992(r30)                # 4-byte Folded Reload
	storeli.w r16, -748(r30)
	loadli.w r16,  -788(r30)                # 4-byte Folded Reload
	storeli.w r12, -408(r30)
	loadli.w r12,  -1000(r30)               # 4-byte Folded Reload
	storeli.w r16, -744(r30)
	loadli.w r16,  -792(r30)                # 4-byte Folded Reload
	storeli.w r12, -400(r30)
	loadli.w r12,  -1008(r30)               # 4-byte Folded Reload
	storeli.w r16, -736(r30)
	loadli.w r16,  -796(r30)                # 4-byte Folded Reload
	storeli.w r12, -396(r30)
	storeli.w r16, -732(r30)
	loadli.w r16,  -800(r30)                # 4-byte Folded Reload
	storeli.w r16, -724(r30)
	loadli.w r16,  -804(r30)                # 4-byte Folded Reload
	storeli.w r16, -720(r30)
	loadli.w r16,  -808(r30)                # 4-byte Folded Reload
	storeli.w r16, -712(r30)
	loadli.w r16,  -812(r30)                # 4-byte Folded Reload
	storeli.w r16, -708(r30)
	loadli.w r16,  -816(r30)                # 4-byte Folded Reload
	storeli.w r16, -700(r30)
	loadli.w r16,  -820(r30)                # 4-byte Folded Reload
	storeli.w r16, -696(r30)
	loadli.w r16,  -824(r30)                # 4-byte Folded Reload
	storeli.w r16, -688(r30)
	loadli.w r16,  -828(r30)                # 4-byte Folded Reload
	storeli.w r16, -684(r30)
	loadli.w r16,  -832(r30)                # 4-byte Folded Reload
	storeli.w r16, -676(r30)
	loadli.w r16,  -836(r30)                # 4-byte Folded Reload
	storeli.w r16, -672(r30)
	loadli.w r16,  -840(r30)                # 4-byte Folded Reload
	storeli.w r16, -664(r30)
	loadli.w r16,  -844(r30)                # 4-byte Folded Reload
	storeli.w r16, -660(r30)
	loadli.w r16,  -848(r30)                # 4-byte Folded Reload
	storeli.w r16, -652(r30)
	loadli.w r16,  -852(r30)                # 4-byte Folded Reload
	storeli.w r16, -648(r30)
	loadli.w r16,  -856(r30)                # 4-byte Folded Reload
	storeli.w r16, -640(r30)
	loadli.w r16,  -860(r30)                # 4-byte Folded Reload
	storeli.w r16, -636(r30)
	loadli.w r16,  -864(r30)                # 4-byte Folded Reload
	storeli.w r16, -628(r30)
	loadli.w r16,  -868(r30)                # 4-byte Folded Reload
	storeli.w r16, -624(r30)
	loadli.w r16,  -872(r30)                # 4-byte Folded Reload
	storeli.w r16, -616(r30)
	loadli.w r16,  -876(r30)                # 4-byte Folded Reload
	storeli.w r16, -612(r30)
	loadli.w r16,  -880(r30)                # 4-byte Folded Reload
	storeli.w r16, -604(r30)
	loadli.w r16,  -884(r30)                # 4-byte Folded Reload
	storeli.w r16, -600(r30)
	loadli.w r16,  -888(r30)                # 4-byte Folded Reload
	storeli.w r16, -592(r30)
	loadli.w r16,  -892(r30)                # 4-byte Folded Reload
	storeli.w r16, -588(r30)
	loadli.w r16,  -896(r30)                # 4-byte Folded Reload
	storeli.w r16, -580(r30)
	loadli.w r16,  -900(r30)                # 4-byte Folded Reload
	storeli.w r16, -576(r30)
	loadli.w r16,  -904(r30)                # 4-byte Folded Reload
	storeli.w r16, -568(r30)
	loadli.w r16,  -908(r30)                # 4-byte Folded Reload
	storeli.w r16, -564(r30)
	loadli.w r16,  -912(r30)                # 4-byte Folded Reload
	storeli.w r16, -556(r30)
	loadli.w r16,  -916(r30)                # 4-byte Folded Reload
	storeli.w r16, -552(r30)
	loadli.w r16,  -920(r30)                # 4-byte Folded Reload
	storeli.w r16, -544(r30)
	loadli.w r16,  -924(r30)                # 4-byte Folded Reload
	storeli.w r16, -540(r30)
	loadli.w r16,  -928(r30)                # 4-byte Folded Reload
	storeli.w r16, -532(r30)
	loadli.w r16,  -932(r30)                # 4-byte Folded Reload
	storeli.w r16, -528(r30)
	loadli.w r16,  -936(r30)                # 4-byte Folded Reload
	storeli.w r16, -520(r30)
	loadli.w r16,  -940(r30)                # 4-byte Folded Reload
	storeli.w r16, -516(r30)
	loadli.w r16,  -944(r30)                # 4-byte Folded Reload
	storeli.w r16, -508(r30)
	loadli.w r16,  -948(r30)                # 4-byte Folded Reload
	storeli.w r16, -504(r30)
	loadli.w r16,  -952(r30)                # 4-byte Folded Reload
	storeli.w r16, -496(r30)
	loadli.w r16,  -956(r30)                # 4-byte Folded Reload
	storeli.w r16, -492(r30)
	loadli.w r16,  -960(r30)                # 4-byte Folded Reload
	storeli.w r16, -484(r30)
	loadli.w r16,  -964(r30)                # 4-byte Folded Reload
	storeli.w r16, -480(r30)
	loadli.w r16,  -972(r30)                # 4-byte Folded Reload
	storeli.w r16, -472(r30)
	loadli.w r16,  -980(r30)                # 4-byte Folded Reload
	storeli.w r16, -468(r30)
	loadli.w r16,  -988(r30)                # 4-byte Folded Reload
	storeli.w r16, -460(r30)
	loadli.w r16,  -996(r30)                # 4-byte Folded Reload
	storeli.w r16, -456(r30)
	loadli.w r16,  -1004(r30)               # 4-byte Folded Reload
	storeli.w r16, -448(r30)
	loadli.w r16,  -1012(r30)               # 4-byte Folded Reload
	storeli.w r16, -444(r30)
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	loadli.w r2,  -1028(r30)                # 4-byte Folded Reload
	bneq r2, zero, .LBB0_2
# %bb.261:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r4,  -1044(r30)                # 4-byte Folded Reload
	lui r2, 983040
	addli r7, r30, -768
	or r2, r4, r2
	load.d r[4:5], -1056(r30)               # 8-byte Folded Reload
	s_lm2gm r2, r7, 0(r[4:5])
	j .LBB0_2
.LBB0_262:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin           # input.py:25:4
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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/bf16-1-1" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
