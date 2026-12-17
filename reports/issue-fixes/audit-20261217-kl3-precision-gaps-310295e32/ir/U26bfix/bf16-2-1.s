	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/bf16-2-1" "input.py"
	.loc	1 10 0                          # input.py:10:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -1528
	addli r30, sp, 1400
	load_param_i r17, 0
	loadli.w r1,  68(r30)
	loadli.w r2,  72(r30)
	loadli.w r3,  76(r30)
	mul.s r1, r2, r1
	mul.s r1, r1, r3
	storeli.w r1, -1064(r30)                # 4-byte Folded Spill
	ble.s r1, r17, .LBB0_249
# %bb.1:                                # %.lr.ph
	core_id r28
	loadli.w r1,  8(r30)
	loadli.w r6,  12(r30)
	loadli.w r2,  64(r30)
	load.d r[3:4], 16(r30)
	addli r5, zero, 1
	andi r7, r28, 63
	setlti r6, r6, 1
	setle.s r1, r1, r7
	zext_int2long r[10:11], r7
	mul.sl r[3:4], r[3:4], r[10:11]
	store.d r[10:11], -784(r30)             # 8-byte Folded Spill
	sll.d r[3:4], r[3:4], r5
	addli r5, zero, 125
	store.d r[3:4], -776(r30)               # 8-byte Folded Spill
	addli r3, zero, 5
	setlt.s r5, r5, r2
	or r1, r1, r6
	setlt.s r6, zero, r2
	storeli.w r1, -1068(r30)                # 4-byte Folded Spill
	addli r1, zero, 3
	setlt.s r1, r1, r2
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 8
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	addli r1, zero, 6
	setlt.s r1, r1, r2
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 11
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	addli r1, zero, 9
	setlt.s r1, r1, r2
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 14
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	addli r1, zero, 12
	setlt.s r1, r1, r2
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 17
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	addli r1, zero, 15
	setlt.s r1, r1, r2
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 20
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	addli r1, zero, 18
	setlt.s r1, r1, r2
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 23
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	addli r1, zero, 21
	setlt.s r1, r1, r2
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 26
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	addli r1, zero, 24
	setlt.s r1, r1, r2
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 29
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	addli r1, zero, 27
	setlt.s r1, r1, r2
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 32
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	addli r1, zero, 30
	setlt.s r1, r1, r2
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 35
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	addli r1, zero, 33
	setlt.s r1, r1, r2
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 38
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	addli r1, zero, 36
	setlt.s r1, r1, r2
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 41
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	addli r1, zero, 39
	setlt.s r1, r1, r2
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 44
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	addli r1, zero, 42
	setlt.s r1, r1, r2
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 47
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	addli r1, zero, 45
	setlt.s r1, r1, r2
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 50
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	addli r1, zero, 48
	setlt.s r1, r1, r2
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 53
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	addli r1, zero, 51
	setlt.s r1, r1, r2
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 56
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	addli r1, zero, 54
	setlt.s r1, r1, r2
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 59
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	addli r1, zero, 57
	setlt.s r1, r1, r2
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 62
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	addli r1, zero, 60
	setlt.s r1, r1, r2
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 65
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	addli r1, zero, 63
	setlt.s r1, r1, r2
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 68
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	addli r1, zero, 66
	setlt.s r1, r1, r2
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 71
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	addli r1, zero, 69
	setlt.s r1, r1, r2
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 74
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	addli r1, zero, 72
	setlt.s r1, r1, r2
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 77
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	addli r1, zero, 75
	setlt.s r1, r1, r2
	storeli.w r1, -980(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 80
	storeli.w r1, -984(r30)                 # 4-byte Folded Spill
	addli r1, zero, 78
	setlt.s r1, r1, r2
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 83
	storeli.w r1, -992(r30)                 # 4-byte Folded Spill
	addli r1, zero, 81
	setlt.s r1, r1, r2
	storeli.w r1, -996(r30)                 # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 86
	storeli.w r1, -1000(r30)                # 4-byte Folded Spill
	addli r1, zero, 84
	setlt.s r1, r1, r2
	storeli.w r1, -1004(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 89
	storeli.w r1, -1008(r30)                # 4-byte Folded Spill
	addli r1, zero, 87
	setlt.s r1, r1, r2
	storeli.w r1, -1012(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 92
	storeli.w r1, -1016(r30)                # 4-byte Folded Spill
	addli r1, zero, 90
	setlt.s r1, r1, r2
	storeli.w r1, -1020(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 95
	storeli.w r1, -1024(r30)                # 4-byte Folded Spill
	addli r1, zero, 93
	setlt.s r1, r1, r2
	storeli.w r1, -1028(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 98
	setlt.s r26, r3, r2
	addli r3, zero, 101
	setlt.s r24, r3, r2
	addli r3, zero, 104
	setlt.s r22, r3, r2
	addli r3, zero, 107
	storeli.w r1, -1032(r30)                # 4-byte Folded Spill
	addli r1, zero, 96
	setlt.s r20, r3, r2
	addli r3, zero, 110
	setlt.s r27, r1, r2
	addli r1, zero, 99
	setlt.s r18, r3, r2
	addli r3, zero, 113
	setlt.s r25, r1, r2
	addli r1, zero, 102
	setlt.s r16, r3, r2
	addli r3, zero, 116
	setlt.s r23, r1, r2
	addli r1, zero, 105
	setlt.s r14, r3, r2
	addli r3, zero, 119
	setlt.s r21, r1, r2
	addli r1, zero, 108
	setlt.s r12, r3, r2
	addli r3, zero, 122
	setlt.s r19, r1, r2
	addli r1, zero, 111
	setlt.s r10, r3, r2
	andi r3, r28, 1
	loadli.w r28,  40(r30)
	setlt.s r15, r1, r2
	addli r1, zero, 114
	setlt.s r13, r1, r2
	addli r1, zero, 117
	setle.s r7, r28, r7
	setlt.s r11, r1, r2
	addli r1, zero, 120
	setlt.s r9, r1, r2
	addli r1, zero, 123
	setlt.s r8, r1, r2
	seteq r1, r3, zero
	addli r3, zero, 2
	setlt.s r4, r3, r2
	addli r3, zero, 126
	setlt.s r2, r3, r2
	and r3, r6, r1
	and r18, r18, r1
	and r28, r5, r1
	storeli.w r3, -1072(r30)                # 4-byte Folded Spill
	and r3, r4, r1
	storeli.w r3, -1076(r30)                # 4-byte Folded Spill
	loadli.w r3,  -788(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1080(r30)                # 4-byte Folded Spill
	loadli.w r3,  -792(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1084(r30)                # 4-byte Folded Spill
	loadli.w r3,  -796(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1088(r30)                # 4-byte Folded Spill
	loadli.w r3,  -800(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1092(r30)                # 4-byte Folded Spill
	loadli.w r3,  -804(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1096(r30)                # 4-byte Folded Spill
	loadli.w r3,  -808(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1100(r30)                # 4-byte Folded Spill
	loadli.w r3,  -812(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1104(r30)                # 4-byte Folded Spill
	loadli.w r3,  -816(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1108(r30)                # 4-byte Folded Spill
	loadli.w r3,  -820(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1112(r30)                # 4-byte Folded Spill
	loadli.w r3,  -824(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1116(r30)                # 4-byte Folded Spill
	loadli.w r3,  -828(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1120(r30)                # 4-byte Folded Spill
	loadli.w r3,  -832(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1124(r30)                # 4-byte Folded Spill
	loadli.w r3,  -836(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1128(r30)                # 4-byte Folded Spill
	loadli.w r3,  -840(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1132(r30)                # 4-byte Folded Spill
	loadli.w r3,  -844(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1136(r30)                # 4-byte Folded Spill
	loadli.w r3,  -848(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1140(r30)                # 4-byte Folded Spill
	loadli.w r3,  -852(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1144(r30)                # 4-byte Folded Spill
	loadli.w r3,  -856(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1148(r30)                # 4-byte Folded Spill
	loadli.w r3,  -860(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1152(r30)                # 4-byte Folded Spill
	loadli.w r3,  -864(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1156(r30)                # 4-byte Folded Spill
	loadli.w r3,  -868(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1160(r30)                # 4-byte Folded Spill
	loadli.w r3,  -872(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1164(r30)                # 4-byte Folded Spill
	loadli.w r3,  -876(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1168(r30)                # 4-byte Folded Spill
	loadli.w r3,  -880(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1172(r30)                # 4-byte Folded Spill
	loadli.w r3,  -884(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1176(r30)                # 4-byte Folded Spill
	loadli.w r3,  -888(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1180(r30)                # 4-byte Folded Spill
	loadli.w r3,  -892(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1184(r30)                # 4-byte Folded Spill
	loadli.w r3,  -896(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1188(r30)                # 4-byte Folded Spill
	loadli.w r3,  -900(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1192(r30)                # 4-byte Folded Spill
	loadli.w r3,  -904(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1196(r30)                # 4-byte Folded Spill
	loadli.w r3,  -908(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1200(r30)                # 4-byte Folded Spill
	loadli.w r3,  -912(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1204(r30)                # 4-byte Folded Spill
	loadli.w r3,  -916(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1208(r30)                # 4-byte Folded Spill
	loadli.w r3,  -920(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1212(r30)                # 4-byte Folded Spill
	loadli.w r3,  -924(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1216(r30)                # 4-byte Folded Spill
	loadli.w r3,  -928(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1220(r30)                # 4-byte Folded Spill
	loadli.w r3,  -932(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1224(r30)                # 4-byte Folded Spill
	loadli.w r3,  -936(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1228(r30)                # 4-byte Folded Spill
	loadli.w r3,  -940(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1232(r30)                # 4-byte Folded Spill
	loadli.w r3,  -944(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1236(r30)                # 4-byte Folded Spill
	loadli.w r3,  -948(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1240(r30)                # 4-byte Folded Spill
	loadli.w r3,  -952(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1244(r30)                # 4-byte Folded Spill
	loadli.w r3,  -956(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1248(r30)                # 4-byte Folded Spill
	loadli.w r3,  -960(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1252(r30)                # 4-byte Folded Spill
	loadli.w r3,  -964(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1256(r30)                # 4-byte Folded Spill
	loadli.w r3,  -968(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1260(r30)                # 4-byte Folded Spill
	loadli.w r3,  -972(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1264(r30)                # 4-byte Folded Spill
	loadli.w r3,  -976(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1268(r30)                # 4-byte Folded Spill
	loadli.w r3,  -980(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1272(r30)                # 4-byte Folded Spill
	loadli.w r3,  -984(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1276(r30)                # 4-byte Folded Spill
	loadli.w r3,  -988(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1280(r30)                # 4-byte Folded Spill
	loadli.w r3,  -992(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1284(r30)                # 4-byte Folded Spill
	loadli.w r3,  -996(r30)                 # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1288(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1000(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1292(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1004(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1296(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1008(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1300(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1012(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1304(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1016(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1308(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1020(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1312(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1024(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1316(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1028(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1320(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1032(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1324(r30)                # 4-byte Folded Spill
	and r3, r27, r1
	and r27, r8, r1
	storeli.w r3, -1328(r30)                # 4-byte Folded Spill
	and r3, r26, r1
	and r26, r10, r1
	storeli.w r3, -1332(r30)                # 4-byte Folded Spill
	and r3, r25, r1
	and r25, r9, r1
	addli r9, zero, 2
	storeli.w r3, -1336(r30)                # 4-byte Folded Spill
	and r3, r24, r1
	and r24, r12, r1
	storeli.w r3, -1340(r30)                # 4-byte Folded Spill
	and r3, r23, r1
	and r23, r11, r1
	storeli.w r3, -1344(r30)                # 4-byte Folded Spill
	and r3, r22, r1
	and r22, r14, r1
	storeli.w r3, -1348(r30)                # 4-byte Folded Spill
	and r3, r21, r1
	and r21, r13, r1
	storeli.w r3, -1352(r30)                # 4-byte Folded Spill
	and r3, r20, r1
	and r20, r16, r1
	storeli.w r3, -1356(r30)                # 4-byte Folded Spill
	and r3, r19, r1
	and r19, r15, r1
	and r1, r2, r1
	loadli.w r2,  12(r30)
	storeli.w r3, -1360(r30)                # 4-byte Folded Spill
	loadli.w r3,  44(r30)
	storeli.w r1, -1364(r30)                # 4-byte Folded Spill
	setlti r4, r3, 1
	or r1, r7, r4
	load.d r[4:5], 48(r30)
	load.d r[6:7], -784(r30)                # 8-byte Folded Reload
	storeli.w r1, -1368(r30)                # 4-byte Folded Spill
	addli r1, zero, 128
	min.u r2, r2, r1
	min.u r1, r3, r1
	mul.sl r[3:4], r[4:5], r[6:7]
	load.d r[5:6], 0(r30)
	load.d r[7:8], 32(r30)
	sll.d r[3:4], r[3:4], r9
	load.d r[9:10], -776(r30)               # 8-byte Folded Reload
	slli r1, r1, 2
	slli r2, r2, 1
	add.ul r[3:4], r[7:8], r[3:4]
	storeli.w r1, -1400(r30)                # 4-byte Folded Spill
	load_param_i r1, 1
	storeli.w r2, -1396(r30)                # 4-byte Folded Spill
	add.ul r[5:6], r[5:6], r[9:10]
	lui r10, 790016
	store.d r[3:4], -1392(r30)              # 8-byte Folded Spill
	storeli.w r1, -1372(r30)                # 4-byte Folded Spill
	store.d r[5:6], -1384(r30)              # 8-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -1372(r30)                # 4-byte Folded Reload
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	add.s r17, r17, r1
	loadli.w r1,  -1064(r30)                # 4-byte Folded Reload
	blt.s r17, r1, .LBB0_3
	j .LBB0_249
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r1,  -1068(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1396(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -256
	or r1, r2, r1
	load.d r[2:3], -1384(r30)               # 8-byte Folded Reload
	l_gm2lm r1, r4, 0(r[2:3])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	mfence { lm }
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1072(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_7
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r1, 790016
	j .LBB0_8
.LBB0_7:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -256(r30)
	bfloat2float.rn r1, r1
.LBB0_8:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -776(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1076(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_10
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_11
.LBB0_10:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -252(r30)
	bfloat2float.rn r1, r1
.LBB0_11:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -784(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1080(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_13
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_14
.LBB0_13:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -250(r30)
	bfloat2float.rn r1, r1
.LBB0_14:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -788(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1084(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_16
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_17
.LBB0_16:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -246(r30)
	bfloat2float.rn r1, r1
.LBB0_17:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -792(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1088(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_19
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_20
.LBB0_19:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -244(r30)
	bfloat2float.rn r1, r1
.LBB0_20:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -796(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1092(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_22
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_23
.LBB0_22:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -240(r30)
	bfloat2float.rn r1, r1
.LBB0_23:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -800(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1096(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_25
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_26
.LBB0_25:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -238(r30)
	bfloat2float.rn r1, r1
.LBB0_26:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -804(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1100(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_28
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_29
.LBB0_28:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -234(r30)
	bfloat2float.rn r1, r1
.LBB0_29:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -808(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1104(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_31
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_32
.LBB0_31:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -232(r30)
	bfloat2float.rn r1, r1
.LBB0_32:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -812(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1108(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_34
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_35
.LBB0_34:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -228(r30)
	bfloat2float.rn r1, r1
.LBB0_35:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -816(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1112(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_37
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_38
.LBB0_37:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -226(r30)
	bfloat2float.rn r1, r1
.LBB0_38:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -820(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1116(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_40
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_41
.LBB0_40:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -222(r30)
	bfloat2float.rn r1, r1
.LBB0_41:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -824(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1120(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_43
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_44
.LBB0_43:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -220(r30)
	bfloat2float.rn r1, r1
.LBB0_44:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -828(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1124(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_46
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_47
.LBB0_46:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -216(r30)
	bfloat2float.rn r1, r1
.LBB0_47:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -832(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1128(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_49
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_50
.LBB0_49:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -214(r30)
	bfloat2float.rn r1, r1
.LBB0_50:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -836(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1132(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_52
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_53
.LBB0_52:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -210(r30)
	bfloat2float.rn r1, r1
.LBB0_53:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -840(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1136(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_55
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_56
.LBB0_55:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -208(r30)
	bfloat2float.rn r1, r1
.LBB0_56:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -844(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1140(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_58
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_59
.LBB0_58:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -204(r30)
	bfloat2float.rn r1, r1
.LBB0_59:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -848(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1144(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_61
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_62
.LBB0_61:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -202(r30)
	bfloat2float.rn r1, r1
.LBB0_62:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -852(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1148(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_64
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_65
.LBB0_64:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -198(r30)
	bfloat2float.rn r1, r1
.LBB0_65:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -856(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1152(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_67
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_68
.LBB0_67:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -196(r30)
	bfloat2float.rn r1, r1
.LBB0_68:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -860(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1156(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_70
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -192(r30)
	bfloat2float.rn r1, r1
.LBB0_71:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -864(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1160(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_73
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_74
.LBB0_73:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -190(r30)
	bfloat2float.rn r1, r1
.LBB0_74:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -868(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1164(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_76
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_77
.LBB0_76:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -186(r30)
	bfloat2float.rn r1, r1
.LBB0_77:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -872(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1168(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_79
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_80
.LBB0_79:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -184(r30)
	bfloat2float.rn r1, r1
.LBB0_80:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -876(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1172(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_82
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_83
.LBB0_82:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -180(r30)
	bfloat2float.rn r1, r1
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -880(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1176(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_85
# %bb.84:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_86
.LBB0_85:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -178(r30)
	bfloat2float.rn r1, r1
.LBB0_86:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -884(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1180(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_88
# %bb.87:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_89
.LBB0_88:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -174(r30)
	bfloat2float.rn r1, r1
.LBB0_89:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -888(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1184(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_91
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_92
.LBB0_91:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -172(r30)
	bfloat2float.rn r1, r1
.LBB0_92:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -892(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1188(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_94
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_95
.LBB0_94:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -168(r30)
	bfloat2float.rn r1, r1
.LBB0_95:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -896(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1192(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_97
# %bb.96:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_98
.LBB0_97:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -166(r30)
	bfloat2float.rn r1, r1
.LBB0_98:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -900(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1196(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_100
# %bb.99:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_101
.LBB0_100:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -162(r30)
	bfloat2float.rn r1, r1
.LBB0_101:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -904(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1200(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_103
# %bb.102:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_104
.LBB0_103:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -160(r30)
	bfloat2float.rn r1, r1
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -908(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1204(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_106
# %bb.105:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_107
.LBB0_106:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -156(r30)
	bfloat2float.rn r1, r1
.LBB0_107:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -912(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1208(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_109
# %bb.108:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_110
.LBB0_109:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -154(r30)
	bfloat2float.rn r1, r1
.LBB0_110:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -916(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1212(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_112
# %bb.111:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_113
.LBB0_112:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -150(r30)
	bfloat2float.rn r1, r1
.LBB0_113:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -920(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1216(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_115
# %bb.114:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_116
.LBB0_115:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -148(r30)
	bfloat2float.rn r1, r1
.LBB0_116:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -924(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1220(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_118
# %bb.117:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_119
.LBB0_118:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -144(r30)
	bfloat2float.rn r1, r1
.LBB0_119:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -928(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1224(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_121
# %bb.120:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_122
.LBB0_121:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -142(r30)
	bfloat2float.rn r1, r1
.LBB0_122:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -932(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1228(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_124
# %bb.123:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_125
.LBB0_124:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -138(r30)
	bfloat2float.rn r1, r1
.LBB0_125:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -936(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1232(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_127
# %bb.126:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_128
.LBB0_127:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -136(r30)
	bfloat2float.rn r1, r1
.LBB0_128:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -940(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1236(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_130
# %bb.129:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_131
.LBB0_130:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -132(r30)
	bfloat2float.rn r1, r1
.LBB0_131:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -944(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1240(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_133
# %bb.132:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_134
.LBB0_133:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -130(r30)
	bfloat2float.rn r1, r1
.LBB0_134:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -948(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1244(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_136
# %bb.135:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_137
.LBB0_136:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -126(r30)
	bfloat2float.rn r1, r1
.LBB0_137:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -952(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1248(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_139
# %bb.138:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_140
.LBB0_139:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -124(r30)
	bfloat2float.rn r1, r1
.LBB0_140:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -956(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1252(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_142
# %bb.141:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_143
.LBB0_142:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -120(r30)
	bfloat2float.rn r1, r1
.LBB0_143:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -960(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1256(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_145
# %bb.144:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_146
.LBB0_145:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -118(r30)
	bfloat2float.rn r1, r1
.LBB0_146:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -964(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1260(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_148
# %bb.147:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_149
.LBB0_148:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -114(r30)
	bfloat2float.rn r1, r1
.LBB0_149:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -968(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1264(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_151
# %bb.150:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_152
.LBB0_151:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -112(r30)
	bfloat2float.rn r1, r1
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -976(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1268(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_154
# %bb.153:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_155
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -108(r30)
	bfloat2float.rn r1, r1
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -984(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1272(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_157
# %bb.156:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_158
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -106(r30)
	bfloat2float.rn r1, r1
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -992(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1276(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_160
# %bb.159:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_161
.LBB0_160:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -102(r30)
	bfloat2float.rn r1, r1
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1000(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1280(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_163
# %bb.162:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_164
.LBB0_163:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -100(r30)
	bfloat2float.rn r1, r1
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1008(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1284(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_166
# %bb.165:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_167
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -96(r30)
	bfloat2float.rn r1, r1
.LBB0_167:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1016(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1288(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_169
# %bb.168:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_170
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -94(r30)
	bfloat2float.rn r1, r1
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1024(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1292(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_172
# %bb.171:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_173
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -90(r30)
	bfloat2float.rn r1, r1
.LBB0_173:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1032(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_175
# %bb.174:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_176
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -88(r30)
	bfloat2float.rn r1, r1
.LBB0_176:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1040(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1300(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_178
# %bb.177:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_179
.LBB0_178:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -84(r30)
	bfloat2float.rn r1, r1
.LBB0_179:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -972(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1304(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_181
# %bb.180:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_182
.LBB0_181:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -82(r30)
	bfloat2float.rn r1, r1
.LBB0_182:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -980(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1308(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_184
# %bb.183:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_185
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -78(r30)
	bfloat2float.rn r1, r1
.LBB0_185:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -988(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1312(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_187
# %bb.186:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_188
.LBB0_187:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -76(r30)
	bfloat2float.rn r1, r1
.LBB0_188:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -996(r30)                 # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1316(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_190
# %bb.189:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_191
.LBB0_190:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -72(r30)
	bfloat2float.rn r1, r1
.LBB0_191:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1004(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1320(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_193
# %bb.192:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_194
.LBB0_193:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -70(r30)
	bfloat2float.rn r1, r1
.LBB0_194:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1012(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1324(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_196
# %bb.195:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_197
.LBB0_196:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -66(r30)
	bfloat2float.rn r1, r1
.LBB0_197:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1020(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1328(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_199
# %bb.198:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_200
.LBB0_199:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -64(r30)
	bfloat2float.rn r1, r1
.LBB0_200:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1028(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1332(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_202
# %bb.201:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_203
.LBB0_202:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -60(r30)
	bfloat2float.rn r1, r1
.LBB0_203:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1036(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1336(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_205
# %bb.204:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_206
.LBB0_205:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -58(r30)
	bfloat2float.rn r1, r1
.LBB0_206:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1044(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1340(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_208
# %bb.207:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_209
.LBB0_208:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -54(r30)
	bfloat2float.rn r1, r1
.LBB0_209:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1048(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1344(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_211
# %bb.210:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_212
.LBB0_211:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -52(r30)
	bfloat2float.rn r1, r1
.LBB0_212:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1052(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1348(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_214
# %bb.213:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_215
.LBB0_214:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -48(r30)
	bfloat2float.rn r1, r1
.LBB0_215:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1056(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1352(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_217
# %bb.216:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_218
.LBB0_217:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	load.hu r1, -46(r30)
	bfloat2float.rn r1, r1
.LBB0_218:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1060(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1356(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_233
# %bb.219:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r4, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1360(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_234
.LBB0_220:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -40(r30)
	bfloat2float.rn r5, r1
	beq r18, zero, .LBB0_235
.LBB0_221:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -36(r30)
	bfloat2float.rn r6, r1
	beq r19, zero, .LBB0_236
.LBB0_222:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -34(r30)
	bfloat2float.rn r7, r1
	beq r20, zero, .LBB0_237
.LBB0_223:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -30(r30)
	bfloat2float.rn r8, r1
	beq r21, zero, .LBB0_238
.LBB0_224:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -28(r30)
	bfloat2float.rn r9, r1
	beq r22, zero, .LBB0_239
.LBB0_225:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -24(r30)
	bfloat2float.rn r1, r1
	beq r23, zero, .LBB0_240
.LBB0_226:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r11, -22(r30)
	bfloat2float.rn r12, r11
	beq r24, zero, .LBB0_241
.LBB0_227:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r11, -18(r30)
	bfloat2float.rn r13, r11
	beq r25, zero, .LBB0_242
.LBB0_228:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r11, -16(r30)
	bfloat2float.rn r14, r11
	beq r26, zero, .LBB0_243
.LBB0_229:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r11, -12(r30)
	bfloat2float.rn r11, r11
	beq r27, zero, .LBB0_244
.LBB0_230:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r15, -10(r30)
	bfloat2float.rn r15, r15
	beq r28, zero, .LBB0_245
.LBB0_231:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r16, -6(r30)
	bfloat2float.rn r16, r16
	loadli.w r3,  -1364(r30)                # 4-byte Folded Reload
	beq r3, zero, .LBB0_246
.LBB0_232:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	addli r3, r28, 0
	addli r28, r27, 0
	addli r27, r26, 0
	addli r26, r25, 0
	addli r25, r24, 0
	addli r24, r23, 0
	addli r23, r22, 0
	addli r22, r21, 0
	addli r21, r20, 0
	addli r20, r19, 0
	addli r19, r18, 0
	addli r18, r17, 0
	.loc	1 23 33                         # input.py:23:33
	load.hu r17, -4(r30)
	bfloat2float.rn r2, r17
	addli r17, r18, 0
	addli r18, r19, 0
	addli r19, r20, 0
	addli r20, r21, 0
	addli r21, r22, 0
	addli r22, r23, 0
	addli r23, r24, 0
	addli r24, r25, 0
	addli r25, r26, 0
	addli r26, r27, 0
	addli r27, r28, 0
	addli r28, r3, 0
	j .LBB0_247
.LBB0_233:                              #   in Loop: Header=BB0_3 Depth=1
	load.hu r1, -42(r30)
	bfloat2float.rn r4, r1
	loadli.w r1,  -1360(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_220
.LBB0_234:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r5, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r18, zero, .LBB0_221
.LBB0_235:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r6, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r19, zero, .LBB0_222
.LBB0_236:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r7, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r20, zero, .LBB0_223
.LBB0_237:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r8, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r21, zero, .LBB0_224
.LBB0_238:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r9, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r22, zero, .LBB0_225
.LBB0_239:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r23, zero, .LBB0_226
.LBB0_240:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r12, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r24, zero, .LBB0_227
.LBB0_241:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r13, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r25, zero, .LBB0_228
.LBB0_242:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r14, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r26, zero, .LBB0_229
.LBB0_243:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r11, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r27, zero, .LBB0_230
.LBB0_244:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r15, 790016
	.loc	1 23 33                         # input.py:23:33
	bneq r28, zero, .LBB0_231
.LBB0_245:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r16, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r3,  -1364(r30)                # 4-byte Folded Reload
	bneq r3, zero, .LBB0_232
.LBB0_246:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
.LBB0_247:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25 is_stmt 1               # input.py:24:25
	loadli.w r3,  -776(r30)                 # 4-byte Folded Reload
	storeli.w r10, -764(r30)
	storeli.w r10, -752(r30)
	storeli.w r10, -740(r30)
	storeli.w r10, -728(r30)
	storeli.w r10, -716(r30)
	storeli.w r10, -704(r30)
	storeli.w r10, -692(r30)
	storeli.w r10, -680(r30)
	storeli.w r10, -668(r30)
	storeli.w r10, -656(r30)
	storeli.w r10, -644(r30)
	storeli.w r10, -632(r30)
	storeli.w r10, -620(r30)
	storeli.w r10, -608(r30)
	storeli.w r10, -596(r30)
	storeli.w r10, -584(r30)
	storeli.w r10, -572(r30)
	storeli.w r10, -560(r30)
	storeli.w r10, -548(r30)
	storeli.w r10, -536(r30)
	storeli.w r10, -524(r30)
	storeli.w r10, -512(r30)
	storeli.w r10, -500(r30)
	storeli.w r10, -488(r30)
	storeli.w r10, -476(r30)
	storeli.w r10, -464(r30)
	storeli.w r10, -452(r30)
	storeli.w r10, -440(r30)
	storeli.w r10, -428(r30)
	storeli.w r10, -416(r30)
	storeli.w r10, -404(r30)
	storeli.w r10, -392(r30)
	storeli.w r10, -380(r30)
	storeli.w r10, -368(r30)
	storeli.w r10, -356(r30)
	storeli.w r10, -344(r30)
	storeli.w r4, -340(r30)
	storeli.w r5, -336(r30)
	storeli.w r10, -332(r30)
	storeli.w r6, -328(r30)
	storeli.w r7, -324(r30)
	storeli.w r10, -320(r30)
	storeli.w r8, -316(r30)
	storeli.w r9, -312(r30)
	storeli.w r10, -308(r30)
	storeli.w r1, -304(r30)
	storeli.w r12, -300(r30)
	storeli.w r10, -296(r30)
	storeli.w r13, -292(r30)
	storeli.w r14, -288(r30)
	storeli.w r10, -284(r30)
	storeli.w r11, -280(r30)
	storeli.w r15, -276(r30)
	storeli.w r10, -272(r30)
	storeli.w r16, -268(r30)
	storeli.w r2, -264(r30)
	storeli.w r10, -260(r30)
	storeli.w r3, -768(r30)
	loadli.w r3,  -784(r30)                 # 4-byte Folded Reload
	storeli.w r3, -760(r30)
	loadli.w r3,  -788(r30)                 # 4-byte Folded Reload
	storeli.w r3, -756(r30)
	loadli.w r3,  -792(r30)                 # 4-byte Folded Reload
	storeli.w r3, -748(r30)
	loadli.w r3,  -796(r30)                 # 4-byte Folded Reload
	storeli.w r3, -744(r30)
	loadli.w r3,  -800(r30)                 # 4-byte Folded Reload
	storeli.w r3, -736(r30)
	loadli.w r3,  -804(r30)                 # 4-byte Folded Reload
	storeli.w r3, -732(r30)
	loadli.w r3,  -808(r30)                 # 4-byte Folded Reload
	storeli.w r3, -724(r30)
	loadli.w r3,  -812(r30)                 # 4-byte Folded Reload
	storeli.w r3, -720(r30)
	loadli.w r3,  -816(r30)                 # 4-byte Folded Reload
	storeli.w r3, -712(r30)
	loadli.w r3,  -820(r30)                 # 4-byte Folded Reload
	storeli.w r3, -708(r30)
	loadli.w r3,  -824(r30)                 # 4-byte Folded Reload
	storeli.w r3, -700(r30)
	loadli.w r3,  -828(r30)                 # 4-byte Folded Reload
	storeli.w r3, -696(r30)
	loadli.w r3,  -832(r30)                 # 4-byte Folded Reload
	storeli.w r3, -688(r30)
	loadli.w r3,  -836(r30)                 # 4-byte Folded Reload
	storeli.w r3, -684(r30)
	loadli.w r3,  -840(r30)                 # 4-byte Folded Reload
	storeli.w r3, -676(r30)
	loadli.w r3,  -844(r30)                 # 4-byte Folded Reload
	storeli.w r3, -672(r30)
	loadli.w r3,  -848(r30)                 # 4-byte Folded Reload
	storeli.w r3, -664(r30)
	loadli.w r3,  -852(r30)                 # 4-byte Folded Reload
	storeli.w r3, -660(r30)
	loadli.w r3,  -856(r30)                 # 4-byte Folded Reload
	storeli.w r3, -652(r30)
	loadli.w r3,  -860(r30)                 # 4-byte Folded Reload
	storeli.w r3, -648(r30)
	loadli.w r3,  -864(r30)                 # 4-byte Folded Reload
	storeli.w r3, -640(r30)
	loadli.w r3,  -868(r30)                 # 4-byte Folded Reload
	storeli.w r3, -636(r30)
	loadli.w r3,  -872(r30)                 # 4-byte Folded Reload
	storeli.w r3, -628(r30)
	loadli.w r3,  -876(r30)                 # 4-byte Folded Reload
	storeli.w r3, -624(r30)
	loadli.w r3,  -880(r30)                 # 4-byte Folded Reload
	storeli.w r3, -616(r30)
	loadli.w r3,  -884(r30)                 # 4-byte Folded Reload
	storeli.w r3, -612(r30)
	loadli.w r3,  -888(r30)                 # 4-byte Folded Reload
	storeli.w r3, -604(r30)
	loadli.w r3,  -892(r30)                 # 4-byte Folded Reload
	storeli.w r3, -600(r30)
	loadli.w r3,  -896(r30)                 # 4-byte Folded Reload
	storeli.w r3, -592(r30)
	loadli.w r3,  -900(r30)                 # 4-byte Folded Reload
	storeli.w r3, -588(r30)
	loadli.w r3,  -904(r30)                 # 4-byte Folded Reload
	storeli.w r3, -580(r30)
	loadli.w r3,  -908(r30)                 # 4-byte Folded Reload
	storeli.w r3, -576(r30)
	loadli.w r3,  -912(r30)                 # 4-byte Folded Reload
	storeli.w r3, -568(r30)
	loadli.w r3,  -916(r30)                 # 4-byte Folded Reload
	storeli.w r3, -564(r30)
	loadli.w r3,  -920(r30)                 # 4-byte Folded Reload
	storeli.w r3, -556(r30)
	loadli.w r3,  -924(r30)                 # 4-byte Folded Reload
	storeli.w r3, -552(r30)
	loadli.w r3,  -928(r30)                 # 4-byte Folded Reload
	storeli.w r3, -544(r30)
	loadli.w r3,  -932(r30)                 # 4-byte Folded Reload
	storeli.w r3, -540(r30)
	loadli.w r3,  -936(r30)                 # 4-byte Folded Reload
	storeli.w r3, -532(r30)
	loadli.w r3,  -940(r30)                 # 4-byte Folded Reload
	storeli.w r3, -528(r30)
	loadli.w r3,  -944(r30)                 # 4-byte Folded Reload
	storeli.w r3, -520(r30)
	loadli.w r3,  -948(r30)                 # 4-byte Folded Reload
	storeli.w r3, -516(r30)
	loadli.w r3,  -952(r30)                 # 4-byte Folded Reload
	storeli.w r3, -508(r30)
	loadli.w r3,  -956(r30)                 # 4-byte Folded Reload
	storeli.w r3, -504(r30)
	loadli.w r3,  -960(r30)                 # 4-byte Folded Reload
	storeli.w r3, -496(r30)
	loadli.w r3,  -964(r30)                 # 4-byte Folded Reload
	storeli.w r3, -492(r30)
	loadli.w r3,  -968(r30)                 # 4-byte Folded Reload
	storeli.w r3, -484(r30)
	loadli.w r3,  -976(r30)                 # 4-byte Folded Reload
	storeli.w r3, -480(r30)
	loadli.w r3,  -984(r30)                 # 4-byte Folded Reload
	storeli.w r3, -472(r30)
	loadli.w r3,  -992(r30)                 # 4-byte Folded Reload
	storeli.w r3, -468(r30)
	loadli.w r3,  -1000(r30)                # 4-byte Folded Reload
	storeli.w r3, -460(r30)
	loadli.w r3,  -1008(r30)                # 4-byte Folded Reload
	storeli.w r3, -456(r30)
	loadli.w r3,  -1016(r30)                # 4-byte Folded Reload
	storeli.w r3, -448(r30)
	loadli.w r3,  -1024(r30)                # 4-byte Folded Reload
	storeli.w r3, -444(r30)
	loadli.w r3,  -1032(r30)                # 4-byte Folded Reload
	storeli.w r3, -436(r30)
	loadli.w r3,  -1040(r30)                # 4-byte Folded Reload
	storeli.w r3, -432(r30)
	loadli.w r3,  -972(r30)                 # 4-byte Folded Reload
	storeli.w r3, -424(r30)
	loadli.w r3,  -980(r30)                 # 4-byte Folded Reload
	storeli.w r3, -420(r30)
	loadli.w r3,  -988(r30)                 # 4-byte Folded Reload
	storeli.w r3, -412(r30)
	loadli.w r3,  -996(r30)                 # 4-byte Folded Reload
	storeli.w r3, -408(r30)
	loadli.w r3,  -1004(r30)                # 4-byte Folded Reload
	storeli.w r3, -400(r30)
	loadli.w r3,  -1012(r30)                # 4-byte Folded Reload
	storeli.w r3, -396(r30)
	loadli.w r3,  -1020(r30)                # 4-byte Folded Reload
	storeli.w r3, -388(r30)
	loadli.w r3,  -1028(r30)                # 4-byte Folded Reload
	storeli.w r3, -384(r30)
	loadli.w r3,  -1036(r30)                # 4-byte Folded Reload
	storeli.w r3, -376(r30)
	loadli.w r3,  -1044(r30)                # 4-byte Folded Reload
	storeli.w r3, -372(r30)
	loadli.w r3,  -1048(r30)                # 4-byte Folded Reload
	storeli.w r3, -364(r30)
	loadli.w r3,  -1052(r30)                # 4-byte Folded Reload
	storeli.w r3, -360(r30)
	loadli.w r3,  -1056(r30)                # 4-byte Folded Reload
	storeli.w r3, -352(r30)
	loadli.w r3,  -1060(r30)                # 4-byte Folded Reload
	storeli.w r3, -348(r30)
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	loadli.w r1,  -1368(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_2
# %bb.248:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1400(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -768
	or r1, r2, r1
	load.d r[2:3], -1392(r30)               # 8-byte Folded Reload
	s_lm2gm r1, r4, 0(r[2:3])
	j .LBB0_2
.LBB0_249:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin           # input.py:25:4
	addli sp, sp, 1400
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
	.long	1528                            # 0x5f8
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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/bf16-2-1" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
