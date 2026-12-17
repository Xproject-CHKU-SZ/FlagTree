	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp32-0-0" "input.py"
	.loc	1 10 0                          # input.py:10:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -1608
	addli r30, sp, 1480
	load_param_i r19, 0
	loadli.w r1,  68(r30)
	loadli.w r2,  72(r30)
	loadli.w r3,  76(r30)
	mul.s r1, r2, r1
	mul.s r1, r1, r3
	storeli.w r1, -1440(r30)                # 4-byte Folded Spill
	ble.s r1, r19, .LBB0_391
# %bb.1:                                # %.lr.ph
	core_id r8
	loadli.w r9,  8(r30)
	loadli.w r12,  12(r30)
	loadli.w r5,  40(r30)
	load_param_i r15, 1
	addli r18, zero, 128
	load.d r[1:2], 48(r30)
	load.d r[10:11], 16(r30)
	loadli.w r4,  44(r30)
	load.d r[6:7], 32(r30)
	load.d r[13:14], 0(r30)
	loadli.w r3,  64(r30)
	andi r8, r8, 63
	storeli.w r15, -1444(r30)               # 4-byte Folded Spill
	setlti r17, r12, 1
	setle.s r9, r9, r8
	setle.s r5, r5, r8
	zext_int2long r[15:16], r8
	mul.sl r[10:11], r[10:11], r[15:16]
	mul.sl r[1:2], r[1:2], r[15:16]
	or r9, r9, r17
	storeli.w r9, -1448(r30)                # 4-byte Folded Spill
	min.u r9, r12, r18
	addli r12, zero, 2
	slli r8, r9, 2
	sll.d r[1:2], r[1:2], r12
	storeli.w r8, -1456(r30)                # 4-byte Folded Spill
	sll.d r[8:9], r[10:11], r12
	setlti r10, r4, 1
	min.u r4, r4, r18
	add.ul r[1:2], r[6:7], r[1:2]
	add.ul r[8:9], r[13:14], r[8:9]
	or r5, r5, r10
	slli r4, r4, 2
	store.d r[1:2], -1480(r30)              # 8-byte Folded Spill
	store.d r[8:9], -1464(r30)              # 8-byte Folded Spill
	storeli.w r5, -1452(r30)                # 4-byte Folded Spill
	storeli.w r4, -1468(r30)                # 4-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -1444(r30)                # 4-byte Folded Reload
	addli r19, r5, 0
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	add.s r19, r19, r1
	loadli.w r1,  -1440(r30)                # 4-byte Folded Reload
	blt.s r19, r1, .LBB0_3
	j .LBB0_391
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r1,  -1448(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1456(r30)                # 4-byte Folded Reload
	lui r1, 983040
	load.d r[4:5], -1464(r30)               # 8-byte Folded Reload
	or r1, r2, r1
	addli r2, r30, -512
	l_gm2lm r1, r2, 0(r[4:5])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	mfence { lm }
	.loc	1 23 33                         # input.py:23:33
	blt.s zero, r3, .LBB0_7
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r1, 790016
	j .LBB0_8
.LBB0_7:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -512(r30)
.LBB0_8:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1028(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 1
	blt.s r1, r3, .LBB0_10
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_11
.LBB0_10:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -508(r30)
.LBB0_11:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1032(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 2
	blt.s r1, r3, .LBB0_13
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_14
.LBB0_13:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -504(r30)
.LBB0_14:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1036(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 3
	blt.s r1, r3, .LBB0_16
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_17
.LBB0_16:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -500(r30)
.LBB0_17:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1040(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 4
	blt.s r1, r3, .LBB0_19
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_20
.LBB0_19:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -496(r30)
.LBB0_20:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1044(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 5
	blt.s r1, r3, .LBB0_22
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_23
.LBB0_22:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -492(r30)
.LBB0_23:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1048(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 6
	blt.s r1, r3, .LBB0_25
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_26
.LBB0_25:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -488(r30)
.LBB0_26:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1052(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 7
	blt.s r1, r3, .LBB0_28
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_29
.LBB0_28:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -484(r30)
.LBB0_29:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1056(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 8
	blt.s r1, r3, .LBB0_31
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_32
.LBB0_31:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -480(r30)
.LBB0_32:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1060(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 9
	blt.s r1, r3, .LBB0_34
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_35
.LBB0_34:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -476(r30)
.LBB0_35:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1064(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 10
	blt.s r1, r3, .LBB0_37
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_38
.LBB0_37:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -472(r30)
.LBB0_38:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1068(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 11
	blt.s r1, r3, .LBB0_40
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_41
.LBB0_40:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -468(r30)
.LBB0_41:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1072(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 12
	blt.s r1, r3, .LBB0_43
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_44
.LBB0_43:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -464(r30)
.LBB0_44:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1076(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 13
	blt.s r1, r3, .LBB0_46
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_47
.LBB0_46:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -460(r30)
.LBB0_47:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1080(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 14
	blt.s r1, r3, .LBB0_49
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_50
.LBB0_49:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -456(r30)
.LBB0_50:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1084(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 15
	blt.s r1, r3, .LBB0_52
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_53
.LBB0_52:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -452(r30)
.LBB0_53:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 16
	blt.s r1, r3, .LBB0_55
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_56
.LBB0_55:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -448(r30)
.LBB0_56:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 17
	blt.s r1, r3, .LBB0_58
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_59
.LBB0_58:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -444(r30)
.LBB0_59:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 18
	blt.s r1, r3, .LBB0_61
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_62
.LBB0_61:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -440(r30)
.LBB0_62:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 19
	blt.s r1, r3, .LBB0_64
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_65
.LBB0_64:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -436(r30)
.LBB0_65:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 20
	blt.s r1, r3, .LBB0_67
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_68
.LBB0_67:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -432(r30)
.LBB0_68:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 21
	blt.s r1, r3, .LBB0_70
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -428(r30)
.LBB0_71:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 22
	blt.s r1, r3, .LBB0_73
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_74
.LBB0_73:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -424(r30)
.LBB0_74:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 23
	blt.s r1, r3, .LBB0_76
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_77
.LBB0_76:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -420(r30)
.LBB0_77:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 24
	blt.s r1, r3, .LBB0_79
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_80
.LBB0_79:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -416(r30)
.LBB0_80:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 25
	blt.s r1, r3, .LBB0_82
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_83
.LBB0_82:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -412(r30)
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 26
	blt.s r1, r3, .LBB0_85
# %bb.84:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_86
.LBB0_85:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -408(r30)
.LBB0_86:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 27
	blt.s r1, r3, .LBB0_88
# %bb.87:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_89
.LBB0_88:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -404(r30)
.LBB0_89:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 28
	blt.s r1, r3, .LBB0_91
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_92
.LBB0_91:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -400(r30)
.LBB0_92:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 29
	blt.s r1, r3, .LBB0_94
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_95
.LBB0_94:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -396(r30)
.LBB0_95:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 30
	blt.s r1, r3, .LBB0_97
# %bb.96:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_98
.LBB0_97:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -392(r30)
.LBB0_98:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 31
	blt.s r1, r3, .LBB0_100
# %bb.99:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_101
.LBB0_100:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -388(r30)
.LBB0_101:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 32
	blt.s r1, r3, .LBB0_103
# %bb.102:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_104
.LBB0_103:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -384(r30)
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 33
	blt.s r1, r3, .LBB0_106
# %bb.105:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_107
.LBB0_106:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -380(r30)
.LBB0_107:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 34
	blt.s r1, r3, .LBB0_109
# %bb.108:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_110
.LBB0_109:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -376(r30)
.LBB0_110:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 35
	blt.s r1, r3, .LBB0_112
# %bb.111:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_113
.LBB0_112:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -372(r30)
.LBB0_113:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 36
	blt.s r1, r3, .LBB0_115
# %bb.114:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_116
.LBB0_115:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -368(r30)
.LBB0_116:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 37
	blt.s r1, r3, .LBB0_118
# %bb.117:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_119
.LBB0_118:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -364(r30)
.LBB0_119:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 38
	blt.s r1, r3, .LBB0_121
# %bb.120:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_122
.LBB0_121:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -360(r30)
.LBB0_122:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1180(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 39
	blt.s r1, r3, .LBB0_124
# %bb.123:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_125
.LBB0_124:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -356(r30)
.LBB0_125:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1184(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 40
	blt.s r1, r3, .LBB0_127
# %bb.126:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_128
.LBB0_127:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -352(r30)
.LBB0_128:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1188(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 41
	blt.s r1, r3, .LBB0_130
# %bb.129:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_131
.LBB0_130:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -348(r30)
.LBB0_131:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1192(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 42
	blt.s r1, r3, .LBB0_133
# %bb.132:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_134
.LBB0_133:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -344(r30)
.LBB0_134:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1196(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 43
	blt.s r1, r3, .LBB0_136
# %bb.135:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_137
.LBB0_136:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -340(r30)
.LBB0_137:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1200(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 44
	blt.s r1, r3, .LBB0_139
# %bb.138:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_140
.LBB0_139:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -336(r30)
.LBB0_140:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1204(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 45
	blt.s r1, r3, .LBB0_142
# %bb.141:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_143
.LBB0_142:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -332(r30)
.LBB0_143:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1208(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 46
	blt.s r1, r3, .LBB0_145
# %bb.144:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_146
.LBB0_145:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -328(r30)
.LBB0_146:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1212(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 47
	blt.s r1, r3, .LBB0_148
# %bb.147:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_149
.LBB0_148:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -324(r30)
.LBB0_149:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1216(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 48
	blt.s r1, r3, .LBB0_151
# %bb.150:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_152
.LBB0_151:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -320(r30)
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1220(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 49
	blt.s r1, r3, .LBB0_154
# %bb.153:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_155
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -316(r30)
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1224(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 50
	blt.s r1, r3, .LBB0_157
# %bb.156:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_158
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -312(r30)
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1228(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 51
	blt.s r1, r3, .LBB0_160
# %bb.159:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_161
.LBB0_160:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -308(r30)
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1232(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 52
	blt.s r1, r3, .LBB0_163
# %bb.162:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_164
.LBB0_163:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -304(r30)
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1236(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 53
	blt.s r1, r3, .LBB0_166
# %bb.165:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_167
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -300(r30)
.LBB0_167:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1240(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 54
	blt.s r1, r3, .LBB0_169
# %bb.168:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_170
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -296(r30)
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1244(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 55
	blt.s r1, r3, .LBB0_172
# %bb.171:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_173
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -292(r30)
.LBB0_173:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1248(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 56
	blt.s r1, r3, .LBB0_175
# %bb.174:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_176
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -288(r30)
.LBB0_176:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1252(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 57
	blt.s r1, r3, .LBB0_178
# %bb.177:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_179
.LBB0_178:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -284(r30)
.LBB0_179:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1256(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 58
	blt.s r1, r3, .LBB0_181
# %bb.180:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_182
.LBB0_181:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -280(r30)
.LBB0_182:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1260(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 59
	blt.s r1, r3, .LBB0_184
# %bb.183:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_185
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -276(r30)
.LBB0_185:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1264(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 60
	blt.s r1, r3, .LBB0_187
# %bb.186:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_188
.LBB0_187:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -272(r30)
.LBB0_188:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1268(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 61
	blt.s r1, r3, .LBB0_190
# %bb.189:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_191
.LBB0_190:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -268(r30)
.LBB0_191:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1272(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 62
	blt.s r1, r3, .LBB0_193
# %bb.192:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_194
.LBB0_193:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -264(r30)
.LBB0_194:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1276(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 63
	blt.s r1, r3, .LBB0_196
# %bb.195:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_197
.LBB0_196:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -260(r30)
.LBB0_197:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1280(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 64
	blt.s r1, r3, .LBB0_199
# %bb.198:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_200
.LBB0_199:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -256(r30)
.LBB0_200:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1284(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 65
	blt.s r1, r3, .LBB0_202
# %bb.201:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_203
.LBB0_202:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -252(r30)
.LBB0_203:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1288(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 66
	blt.s r1, r3, .LBB0_205
# %bb.204:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_206
.LBB0_205:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -248(r30)
.LBB0_206:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1292(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 67
	blt.s r1, r3, .LBB0_208
# %bb.207:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_209
.LBB0_208:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -244(r30)
.LBB0_209:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1296(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 68
	blt.s r1, r3, .LBB0_211
# %bb.210:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_212
.LBB0_211:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -240(r30)
.LBB0_212:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1300(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 69
	blt.s r1, r3, .LBB0_214
# %bb.213:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_215
.LBB0_214:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -236(r30)
.LBB0_215:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1304(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 70
	blt.s r1, r3, .LBB0_217
# %bb.216:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_218
.LBB0_217:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -232(r30)
.LBB0_218:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1308(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 71
	blt.s r1, r3, .LBB0_220
# %bb.219:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_221
.LBB0_220:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -228(r30)
.LBB0_221:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1312(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 72
	blt.s r1, r3, .LBB0_223
# %bb.222:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_224
.LBB0_223:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -224(r30)
.LBB0_224:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1316(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 73
	blt.s r1, r3, .LBB0_226
# %bb.225:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_227
.LBB0_226:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -220(r30)
.LBB0_227:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1320(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 74
	blt.s r1, r3, .LBB0_229
# %bb.228:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_230
.LBB0_229:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -216(r30)
.LBB0_230:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1324(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 75
	blt.s r1, r3, .LBB0_232
# %bb.231:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_233
.LBB0_232:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -212(r30)
.LBB0_233:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1328(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 76
	blt.s r1, r3, .LBB0_235
# %bb.234:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_236
.LBB0_235:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -208(r30)
.LBB0_236:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1332(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 77
	blt.s r1, r3, .LBB0_238
# %bb.237:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_239
.LBB0_238:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -204(r30)
.LBB0_239:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1336(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 78
	blt.s r1, r3, .LBB0_241
# %bb.240:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_242
.LBB0_241:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -200(r30)
.LBB0_242:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1340(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 79
	blt.s r1, r3, .LBB0_244
# %bb.243:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_245
.LBB0_244:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -196(r30)
.LBB0_245:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1344(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 80
	blt.s r1, r3, .LBB0_247
# %bb.246:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_248
.LBB0_247:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -192(r30)
.LBB0_248:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1348(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 81
	blt.s r1, r3, .LBB0_250
# %bb.249:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_251
.LBB0_250:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -188(r30)
.LBB0_251:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1352(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 82
	blt.s r1, r3, .LBB0_253
# %bb.252:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_254
.LBB0_253:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -184(r30)
.LBB0_254:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1356(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 83
	blt.s r1, r3, .LBB0_256
# %bb.255:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_257
.LBB0_256:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -180(r30)
.LBB0_257:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1360(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 84
	blt.s r1, r3, .LBB0_259
# %bb.258:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_260
.LBB0_259:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -176(r30)
.LBB0_260:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1364(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 85
	blt.s r1, r3, .LBB0_262
# %bb.261:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_263
.LBB0_262:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -172(r30)
.LBB0_263:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1368(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 86
	blt.s r1, r3, .LBB0_265
# %bb.264:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_266
.LBB0_265:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -168(r30)
.LBB0_266:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1372(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 87
	blt.s r1, r3, .LBB0_268
# %bb.267:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_269
.LBB0_268:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -164(r30)
.LBB0_269:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1376(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 88
	blt.s r1, r3, .LBB0_271
# %bb.270:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_272
.LBB0_271:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -160(r30)
.LBB0_272:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1380(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 89
	blt.s r1, r3, .LBB0_274
# %bb.273:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_275
.LBB0_274:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -156(r30)
.LBB0_275:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1384(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 90
	blt.s r1, r3, .LBB0_277
# %bb.276:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_278
.LBB0_277:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -152(r30)
.LBB0_278:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1388(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 91
	blt.s r1, r3, .LBB0_280
# %bb.279:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_281
.LBB0_280:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -148(r30)
.LBB0_281:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1392(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 92
	blt.s r1, r3, .LBB0_283
# %bb.282:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_284
.LBB0_283:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -144(r30)
.LBB0_284:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1396(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 93
	blt.s r1, r3, .LBB0_286
# %bb.285:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_287
.LBB0_286:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -140(r30)
.LBB0_287:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1400(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 94
	blt.s r1, r3, .LBB0_289
# %bb.288:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_290
.LBB0_289:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -136(r30)
.LBB0_290:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1404(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 95
	blt.s r1, r3, .LBB0_292
# %bb.291:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_293
.LBB0_292:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -132(r30)
.LBB0_293:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1408(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 96
	blt.s r1, r3, .LBB0_295
# %bb.294:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_296
.LBB0_295:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -128(r30)
.LBB0_296:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1412(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 97
	blt.s r1, r3, .LBB0_298
# %bb.297:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_299
.LBB0_298:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -124(r30)
.LBB0_299:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1416(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 98
	blt.s r1, r3, .LBB0_301
# %bb.300:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_302
.LBB0_301:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -120(r30)
.LBB0_302:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1420(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 99
	blt.s r1, r3, .LBB0_304
# %bb.303:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_305
.LBB0_304:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -116(r30)
.LBB0_305:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1424(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 100
	blt.s r1, r3, .LBB0_307
# %bb.306:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_308
.LBB0_307:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -112(r30)
.LBB0_308:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1428(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 101
	blt.s r1, r3, .LBB0_310
# %bb.309:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_311
.LBB0_310:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -108(r30)
.LBB0_311:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1432(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 102
	blt.s r1, r3, .LBB0_313
# %bb.312:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_314
.LBB0_313:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -104(r30)
.LBB0_314:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1436(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 103
	blt.s r1, r3, .LBB0_316
# %bb.315:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r11, 790016
	j .LBB0_317
.LBB0_316:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r11,  -100(r30)
.LBB0_317:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 104
	blt.s r1, r3, .LBB0_319
# %bb.318:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r28, 790016
	j .LBB0_320
.LBB0_319:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r28,  -96(r30)
.LBB0_320:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 105
	blt.s r1, r3, .LBB0_322
# %bb.321:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r12, 790016
	j .LBB0_323
.LBB0_322:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r12,  -92(r30)
.LBB0_323:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 106
	blt.s r1, r3, .LBB0_325
# %bb.324:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r13, 790016
	j .LBB0_326
.LBB0_325:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r13,  -88(r30)
.LBB0_326:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 107
	blt.s r1, r3, .LBB0_328
# %bb.327:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r14, 790016
	j .LBB0_329
.LBB0_328:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r14,  -84(r30)
.LBB0_329:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 108
	blt.s r1, r3, .LBB0_331
# %bb.330:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r15, 790016
	j .LBB0_332
.LBB0_331:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r15,  -80(r30)
.LBB0_332:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 109
	blt.s r1, r3, .LBB0_334
# %bb.333:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r16, 790016
	j .LBB0_335
.LBB0_334:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r16,  -76(r30)
.LBB0_335:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 110
	blt.s r1, r3, .LBB0_337
# %bb.336:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r17, 790016
	j .LBB0_338
.LBB0_337:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r17,  -72(r30)
.LBB0_338:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 111
	blt.s r1, r3, .LBB0_340
# %bb.339:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r18, 790016
	j .LBB0_341
.LBB0_340:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r18,  -68(r30)
.LBB0_341:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 112
	blt.s r1, r3, .LBB0_343
# %bb.342:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r7, 790016
	j .LBB0_344
.LBB0_343:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r7,  -64(r30)
.LBB0_344:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	addli r5, r19, 0
	.loc	1 23 33                         # input.py:23:33
	addli r1, zero, 113
	blt.s r1, r3, .LBB0_346
# %bb.345:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r19, 790016
	j .LBB0_347
.LBB0_346:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r19,  -60(r30)
.LBB0_347:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 114
	blt.s r1, r3, .LBB0_349
# %bb.348:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r20, 790016
	j .LBB0_350
.LBB0_349:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r20,  -56(r30)
.LBB0_350:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 115
	blt.s r1, r3, .LBB0_352
# %bb.351:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r8, 790016
	j .LBB0_353
.LBB0_352:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r8,  -52(r30)
.LBB0_353:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 116
	blt.s r1, r3, .LBB0_355
# %bb.354:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r9, 790016
	j .LBB0_356
.LBB0_355:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r9,  -48(r30)
.LBB0_356:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 117
	blt.s r1, r3, .LBB0_358
# %bb.357:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r21, 790016
	j .LBB0_359
.LBB0_358:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r21,  -44(r30)
.LBB0_359:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 118
	blt.s r1, r3, .LBB0_361
# %bb.360:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r22, 790016
	j .LBB0_362
.LBB0_361:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r22,  -40(r30)
.LBB0_362:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 119
	blt.s r1, r3, .LBB0_364
# %bb.363:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r6, 790016
	j .LBB0_365
.LBB0_364:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r6,  -36(r30)
.LBB0_365:                              #   in Loop: Header=BB0_3 Depth=1
	addli r1, zero, 120
	blt.s r1, r3, .LBB0_367
# %bb.366:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_368
.LBB0_367:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -32(r30)
.LBB0_368:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 121
	blt.s r4, r3, .LBB0_370
# %bb.369:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r23, 790016
	j .LBB0_371
.LBB0_370:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r23,  -28(r30)
.LBB0_371:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 122
	blt.s r4, r3, .LBB0_373
# %bb.372:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r27, 790016
	j .LBB0_374
.LBB0_373:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r27,  -24(r30)
.LBB0_374:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 123
	blt.s r4, r3, .LBB0_376
# %bb.375:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r24, 790016
	j .LBB0_377
.LBB0_376:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r24,  -20(r30)
.LBB0_377:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 124
	blt.s r4, r3, .LBB0_379
# %bb.378:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r25, 790016
	j .LBB0_380
.LBB0_379:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r25,  -16(r30)
.LBB0_380:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 125
	blt.s r4, r3, .LBB0_382
# %bb.381:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r26, 790016
	j .LBB0_383
.LBB0_382:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r26,  -12(r30)
.LBB0_383:                              #   in Loop: Header=BB0_3 Depth=1
	addli r4, zero, 126
	blt.s r4, r3, .LBB0_385
# %bb.384:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r4, 790016
	j .LBB0_386
.LBB0_385:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r4,  -8(r30)
.LBB0_386:                              #   in Loop: Header=BB0_3 Depth=1
	addli r10, zero, 127
	blt.s r10, r3, .LBB0_388
# %bb.387:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r10, 790016
	j .LBB0_389
.LBB0_388:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r10,  -4(r30)
.LBB0_389:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25 is_stmt 1               # input.py:24:25
	loadli.w r2,  -1028(r30)                # 4-byte Folded Reload
	storeli.w r11, -612(r30)
	storeli.w r28, -608(r30)
	storeli.w r12, -604(r30)
	storeli.w r13, -600(r30)
	storeli.w r14, -596(r30)
	storeli.w r15, -592(r30)
	storeli.w r16, -588(r30)
	storeli.w r17, -584(r30)
	storeli.w r18, -580(r30)
	storeli.w r7, -576(r30)
	storeli.w r19, -572(r30)
	storeli.w r20, -568(r30)
	storeli.w r8, -564(r30)
	storeli.w r9, -560(r30)
	storeli.w r21, -556(r30)
	storeli.w r22, -552(r30)
	storeli.w r6, -548(r30)
	storeli.w r1, -544(r30)
	storeli.w r23, -540(r30)
	storeli.w r27, -536(r30)
	storeli.w r24, -532(r30)
	storeli.w r25, -528(r30)
	storeli.w r26, -524(r30)
	storeli.w r4, -520(r30)
	storeli.w r10, -516(r30)
	storeli.w r2, -1024(r30)
	loadli.w r2,  -1032(r30)                # 4-byte Folded Reload
	storeli.w r2, -1020(r30)
	loadli.w r2,  -1036(r30)                # 4-byte Folded Reload
	storeli.w r2, -1016(r30)
	loadli.w r2,  -1040(r30)                # 4-byte Folded Reload
	storeli.w r2, -1012(r30)
	loadli.w r2,  -1044(r30)                # 4-byte Folded Reload
	storeli.w r2, -1008(r30)
	loadli.w r2,  -1048(r30)                # 4-byte Folded Reload
	storeli.w r2, -1004(r30)
	loadli.w r2,  -1052(r30)                # 4-byte Folded Reload
	storeli.w r2, -1000(r30)
	loadli.w r2,  -1056(r30)                # 4-byte Folded Reload
	storeli.w r2, -996(r30)
	loadli.w r2,  -1060(r30)                # 4-byte Folded Reload
	storeli.w r2, -992(r30)
	loadli.w r2,  -1064(r30)                # 4-byte Folded Reload
	storeli.w r2, -988(r30)
	loadli.w r2,  -1068(r30)                # 4-byte Folded Reload
	storeli.w r2, -984(r30)
	loadli.w r2,  -1072(r30)                # 4-byte Folded Reload
	storeli.w r2, -980(r30)
	loadli.w r2,  -1076(r30)                # 4-byte Folded Reload
	storeli.w r2, -976(r30)
	loadli.w r2,  -1080(r30)                # 4-byte Folded Reload
	storeli.w r2, -972(r30)
	loadli.w r2,  -1084(r30)                # 4-byte Folded Reload
	storeli.w r2, -968(r30)
	loadli.w r2,  -1088(r30)                # 4-byte Folded Reload
	storeli.w r2, -964(r30)
	loadli.w r2,  -1092(r30)                # 4-byte Folded Reload
	storeli.w r2, -960(r30)
	loadli.w r2,  -1096(r30)                # 4-byte Folded Reload
	storeli.w r2, -956(r30)
	loadli.w r2,  -1100(r30)                # 4-byte Folded Reload
	storeli.w r2, -952(r30)
	loadli.w r2,  -1104(r30)                # 4-byte Folded Reload
	storeli.w r2, -948(r30)
	loadli.w r2,  -1108(r30)                # 4-byte Folded Reload
	storeli.w r2, -944(r30)
	loadli.w r2,  -1112(r30)                # 4-byte Folded Reload
	storeli.w r2, -940(r30)
	loadli.w r2,  -1116(r30)                # 4-byte Folded Reload
	storeli.w r2, -936(r30)
	loadli.w r2,  -1120(r30)                # 4-byte Folded Reload
	storeli.w r2, -932(r30)
	loadli.w r2,  -1124(r30)                # 4-byte Folded Reload
	storeli.w r2, -928(r30)
	loadli.w r2,  -1128(r30)                # 4-byte Folded Reload
	storeli.w r2, -924(r30)
	loadli.w r2,  -1132(r30)                # 4-byte Folded Reload
	storeli.w r2, -920(r30)
	loadli.w r2,  -1136(r30)                # 4-byte Folded Reload
	storeli.w r2, -916(r30)
	loadli.w r2,  -1140(r30)                # 4-byte Folded Reload
	storeli.w r2, -912(r30)
	loadli.w r2,  -1144(r30)                # 4-byte Folded Reload
	storeli.w r2, -908(r30)
	loadli.w r2,  -1148(r30)                # 4-byte Folded Reload
	storeli.w r2, -904(r30)
	loadli.w r2,  -1152(r30)                # 4-byte Folded Reload
	storeli.w r2, -900(r30)
	loadli.w r2,  -1156(r30)                # 4-byte Folded Reload
	storeli.w r2, -896(r30)
	loadli.w r2,  -1160(r30)                # 4-byte Folded Reload
	storeli.w r2, -892(r30)
	loadli.w r2,  -1164(r30)                # 4-byte Folded Reload
	storeli.w r2, -888(r30)
	loadli.w r2,  -1168(r30)                # 4-byte Folded Reload
	storeli.w r2, -884(r30)
	loadli.w r2,  -1172(r30)                # 4-byte Folded Reload
	storeli.w r2, -880(r30)
	loadli.w r2,  -1176(r30)                # 4-byte Folded Reload
	storeli.w r2, -876(r30)
	loadli.w r2,  -1180(r30)                # 4-byte Folded Reload
	storeli.w r2, -872(r30)
	loadli.w r2,  -1184(r30)                # 4-byte Folded Reload
	storeli.w r2, -868(r30)
	loadli.w r2,  -1188(r30)                # 4-byte Folded Reload
	storeli.w r2, -864(r30)
	loadli.w r2,  -1192(r30)                # 4-byte Folded Reload
	storeli.w r2, -860(r30)
	loadli.w r2,  -1196(r30)                # 4-byte Folded Reload
	storeli.w r2, -856(r30)
	loadli.w r2,  -1200(r30)                # 4-byte Folded Reload
	storeli.w r2, -852(r30)
	loadli.w r2,  -1204(r30)                # 4-byte Folded Reload
	storeli.w r2, -848(r30)
	loadli.w r2,  -1208(r30)                # 4-byte Folded Reload
	storeli.w r2, -844(r30)
	loadli.w r2,  -1212(r30)                # 4-byte Folded Reload
	storeli.w r2, -840(r30)
	loadli.w r2,  -1216(r30)                # 4-byte Folded Reload
	storeli.w r2, -836(r30)
	loadli.w r2,  -1220(r30)                # 4-byte Folded Reload
	storeli.w r2, -832(r30)
	loadli.w r2,  -1224(r30)                # 4-byte Folded Reload
	storeli.w r2, -828(r30)
	loadli.w r2,  -1228(r30)                # 4-byte Folded Reload
	storeli.w r2, -824(r30)
	loadli.w r2,  -1232(r30)                # 4-byte Folded Reload
	storeli.w r2, -820(r30)
	loadli.w r2,  -1236(r30)                # 4-byte Folded Reload
	storeli.w r2, -816(r30)
	loadli.w r2,  -1240(r30)                # 4-byte Folded Reload
	storeli.w r2, -812(r30)
	loadli.w r2,  -1244(r30)                # 4-byte Folded Reload
	storeli.w r2, -808(r30)
	loadli.w r2,  -1248(r30)                # 4-byte Folded Reload
	storeli.w r2, -804(r30)
	loadli.w r2,  -1252(r30)                # 4-byte Folded Reload
	storeli.w r2, -800(r30)
	loadli.w r2,  -1256(r30)                # 4-byte Folded Reload
	storeli.w r2, -796(r30)
	loadli.w r2,  -1260(r30)                # 4-byte Folded Reload
	storeli.w r2, -792(r30)
	loadli.w r2,  -1264(r30)                # 4-byte Folded Reload
	storeli.w r2, -788(r30)
	loadli.w r2,  -1268(r30)                # 4-byte Folded Reload
	storeli.w r2, -784(r30)
	loadli.w r2,  -1272(r30)                # 4-byte Folded Reload
	storeli.w r2, -780(r30)
	loadli.w r2,  -1276(r30)                # 4-byte Folded Reload
	storeli.w r2, -776(r30)
	loadli.w r2,  -1280(r30)                # 4-byte Folded Reload
	storeli.w r2, -772(r30)
	loadli.w r2,  -1284(r30)                # 4-byte Folded Reload
	storeli.w r2, -768(r30)
	loadli.w r2,  -1288(r30)                # 4-byte Folded Reload
	storeli.w r2, -764(r30)
	loadli.w r2,  -1292(r30)                # 4-byte Folded Reload
	storeli.w r2, -760(r30)
	loadli.w r2,  -1296(r30)                # 4-byte Folded Reload
	storeli.w r2, -756(r30)
	loadli.w r2,  -1300(r30)                # 4-byte Folded Reload
	storeli.w r2, -752(r30)
	loadli.w r2,  -1304(r30)                # 4-byte Folded Reload
	storeli.w r2, -748(r30)
	loadli.w r2,  -1308(r30)                # 4-byte Folded Reload
	storeli.w r2, -744(r30)
	loadli.w r2,  -1312(r30)                # 4-byte Folded Reload
	storeli.w r2, -740(r30)
	loadli.w r2,  -1316(r30)                # 4-byte Folded Reload
	storeli.w r2, -736(r30)
	loadli.w r2,  -1320(r30)                # 4-byte Folded Reload
	storeli.w r2, -732(r30)
	loadli.w r2,  -1324(r30)                # 4-byte Folded Reload
	storeli.w r2, -728(r30)
	loadli.w r2,  -1328(r30)                # 4-byte Folded Reload
	storeli.w r2, -724(r30)
	loadli.w r2,  -1332(r30)                # 4-byte Folded Reload
	storeli.w r2, -720(r30)
	loadli.w r2,  -1336(r30)                # 4-byte Folded Reload
	storeli.w r2, -716(r30)
	loadli.w r2,  -1340(r30)                # 4-byte Folded Reload
	storeli.w r2, -712(r30)
	loadli.w r2,  -1344(r30)                # 4-byte Folded Reload
	storeli.w r2, -708(r30)
	loadli.w r2,  -1348(r30)                # 4-byte Folded Reload
	storeli.w r2, -704(r30)
	loadli.w r2,  -1352(r30)                # 4-byte Folded Reload
	storeli.w r2, -700(r30)
	loadli.w r2,  -1356(r30)                # 4-byte Folded Reload
	storeli.w r2, -696(r30)
	loadli.w r2,  -1360(r30)                # 4-byte Folded Reload
	storeli.w r2, -692(r30)
	loadli.w r2,  -1364(r30)                # 4-byte Folded Reload
	storeli.w r2, -688(r30)
	loadli.w r2,  -1368(r30)                # 4-byte Folded Reload
	storeli.w r2, -684(r30)
	loadli.w r2,  -1372(r30)                # 4-byte Folded Reload
	storeli.w r2, -680(r30)
	loadli.w r2,  -1376(r30)                # 4-byte Folded Reload
	storeli.w r2, -676(r30)
	loadli.w r2,  -1380(r30)                # 4-byte Folded Reload
	storeli.w r2, -672(r30)
	loadli.w r2,  -1384(r30)                # 4-byte Folded Reload
	storeli.w r2, -668(r30)
	loadli.w r2,  -1388(r30)                # 4-byte Folded Reload
	storeli.w r2, -664(r30)
	loadli.w r2,  -1392(r30)                # 4-byte Folded Reload
	storeli.w r2, -660(r30)
	loadli.w r2,  -1396(r30)                # 4-byte Folded Reload
	storeli.w r2, -656(r30)
	loadli.w r2,  -1400(r30)                # 4-byte Folded Reload
	storeli.w r2, -652(r30)
	loadli.w r2,  -1404(r30)                # 4-byte Folded Reload
	storeli.w r2, -648(r30)
	loadli.w r2,  -1408(r30)                # 4-byte Folded Reload
	storeli.w r2, -644(r30)
	loadli.w r2,  -1412(r30)                # 4-byte Folded Reload
	storeli.w r2, -640(r30)
	loadli.w r2,  -1416(r30)                # 4-byte Folded Reload
	storeli.w r2, -636(r30)
	loadli.w r2,  -1420(r30)                # 4-byte Folded Reload
	storeli.w r2, -632(r30)
	loadli.w r2,  -1424(r30)                # 4-byte Folded Reload
	storeli.w r2, -628(r30)
	loadli.w r2,  -1428(r30)                # 4-byte Folded Reload
	storeli.w r2, -624(r30)
	loadli.w r2,  -1432(r30)                # 4-byte Folded Reload
	storeli.w r2, -620(r30)
	loadli.w r2,  -1436(r30)                # 4-byte Folded Reload
	storeli.w r2, -616(r30)
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	loadli.w r1,  -1452(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_2
# %bb.390:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1468(r30)                # 4-byte Folded Reload
	lui r1, 983040
	load.d r[6:7], -1480(r30)               # 8-byte Folded Reload
	or r1, r2, r1
	addli r2, r30, -1024
	s_lm2gm r1, r2, 0(r[6:7])
	j .LBB0_2
.LBB0_391:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin           # input.py:25:4
	addli sp, sp, 1480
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
	.long	1608                            # 0x648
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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp32-0-0" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
