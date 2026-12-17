	.text
	.file	"LLVMDialectModule"
	.section	.text._masked_tile,"ax",@progbits
	.globl	_masked_tile                    # -- Begin function _masked_tile
	.type	_masked_tile,@function
_masked_tile:                           # @_masked_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp32-2-0" "input.py"
	.loc	1 10 0                          # input.py:10:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -1776
	addli r30, sp, 1648
	loadli.w r1,  68(r30)
	loadli.w r2,  72(r30)
	loadli.w r3,  76(r30)
	mul.s r1, r2, r1
	load_param_i r2, 0
	mul.s r1, r1, r3
	storeli.w r2, -1028(r30)                # 4-byte Folded Spill
	storeli.w r1, -1268(r30)                # 4-byte Folded Spill
	ble.s r1, r2, .LBB0_237
# %bb.1:                                # %.lr.ph
	core_id r15
	loadli.w r1,  8(r30)
	loadli.w r7,  12(r30)
	loadli.w r2,  64(r30)
	addli r4, zero, 5
	addli r5, zero, 6
	addli r3, zero, 3
	addli r27, zero, 126
	andi r6, r15, 63
	setlti r7, r7, 1
	setlt.s r3, r3, r2
	setle.s r1, r1, r6
	storeli.w r3, -1032(r30)                # 4-byte Folded Spill
	addli r3, zero, 9
	or r1, r1, r7
	storeli.w r1, -1272(r30)                # 4-byte Folded Spill
	setlt.s r1, r4, r2
	storeli.w r1, -1036(r30)                # 4-byte Folded Spill
	setlt.s r1, r5, r2
	loadli.w r5,  40(r30)
	storeli.w r1, -1040(r30)                # 4-byte Folded Spill
	addli r1, zero, 8
	setlt.s r1, r1, r2
	storeli.w r1, -1044(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 12
	storeli.w r1, -1048(r30)                # 4-byte Folded Spill
	addli r1, zero, 11
	setlt.s r1, r1, r2
	storeli.w r1, -1052(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 15
	storeli.w r1, -1056(r30)                # 4-byte Folded Spill
	addli r1, zero, 14
	setlt.s r1, r1, r2
	storeli.w r1, -1060(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 18
	storeli.w r1, -1064(r30)                # 4-byte Folded Spill
	addli r1, zero, 17
	setlt.s r1, r1, r2
	storeli.w r1, -1068(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 21
	storeli.w r1, -1072(r30)                # 4-byte Folded Spill
	addli r1, zero, 20
	setlt.s r1, r1, r2
	storeli.w r1, -1076(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 24
	storeli.w r1, -1080(r30)                # 4-byte Folded Spill
	addli r1, zero, 23
	setlt.s r1, r1, r2
	storeli.w r1, -1084(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 27
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	addli r1, zero, 26
	setlt.s r1, r1, r2
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 30
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	addli r1, zero, 29
	setlt.s r1, r1, r2
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 33
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	addli r1, zero, 32
	setlt.s r1, r1, r2
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 36
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	addli r1, zero, 35
	setlt.s r1, r1, r2
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 39
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	addli r1, zero, 38
	setlt.s r1, r1, r2
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 42
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	addli r1, zero, 41
	setlt.s r1, r1, r2
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 45
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	addli r1, zero, 44
	setlt.s r1, r1, r2
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 48
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	addli r1, zero, 47
	setlt.s r1, r1, r2
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 51
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	addli r1, zero, 50
	setlt.s r1, r1, r2
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 54
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	addli r1, zero, 53
	setlt.s r1, r1, r2
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 57
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	addli r1, zero, 56
	setlt.s r1, r1, r2
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 60
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	addli r1, zero, 59
	setlt.s r1, r1, r2
	storeli.w r1, -1180(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 63
	storeli.w r1, -1184(r30)                # 4-byte Folded Spill
	addli r1, zero, 62
	setlt.s r1, r1, r2
	storeli.w r1, -1188(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 66
	storeli.w r1, -1192(r30)                # 4-byte Folded Spill
	addli r1, zero, 65
	setlt.s r1, r1, r2
	storeli.w r1, -1196(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 69
	storeli.w r1, -1200(r30)                # 4-byte Folded Spill
	addli r1, zero, 68
	setlt.s r1, r1, r2
	storeli.w r1, -1204(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 72
	storeli.w r1, -1208(r30)                # 4-byte Folded Spill
	addli r1, zero, 71
	setlt.s r1, r1, r2
	storeli.w r1, -1212(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 75
	storeli.w r1, -1216(r30)                # 4-byte Folded Spill
	addli r1, zero, 74
	setlt.s r1, r1, r2
	storeli.w r1, -1220(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 78
	storeli.w r1, -1224(r30)                # 4-byte Folded Spill
	addli r1, zero, 77
	setlt.s r1, r1, r2
	storeli.w r1, -1228(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 81
	storeli.w r1, -1232(r30)                # 4-byte Folded Spill
	addli r1, zero, 80
	setlt.s r1, r1, r2
	storeli.w r1, -1236(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 84
	storeli.w r1, -1240(r30)                # 4-byte Folded Spill
	addli r1, zero, 83
	setlt.s r1, r1, r2
	storeli.w r1, -1244(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 87
	storeli.w r1, -1248(r30)                # 4-byte Folded Spill
	addli r1, zero, 86
	setlt.s r1, r1, r2
	storeli.w r1, -1252(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 90
	storeli.w r1, -1256(r30)                # 4-byte Folded Spill
	addli r1, zero, 89
	setlt.s r1, r1, r2
	storeli.w r1, -1260(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 93
	storeli.w r1, -1264(r30)                # 4-byte Folded Spill
	addli r1, zero, 92
	setlt.s r1, r1, r2
	storeli.w r1, -1520(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 96
	storeli.w r1, -1524(r30)                # 4-byte Folded Spill
	addli r1, zero, 95
	setlt.s r1, r1, r2
	storeli.w r1, -1528(r30)                # 4-byte Folded Spill
	setlt.s r1, r3, r2
	addli r3, zero, 99
	setlt.s r26, r3, r2
	addli r3, zero, 102
	setlt.s r24, r3, r2
	addli r3, zero, 105
	setlt.s r22, r3, r2
	addli r3, zero, 108
	storeli.w r1, -1532(r30)                # 4-byte Folded Spill
	addli r1, zero, 98
	setlt.s r20, r3, r2
	addli r3, zero, 111
	setlt.s r25, r1, r2
	addli r1, zero, 101
	setlt.s r18, r3, r2
	addli r3, zero, 114
	setlt.s r23, r1, r2
	addli r1, zero, 104
	setlt.s r14, r3, r2
	addli r3, zero, 117
	setlt.s r21, r1, r2
	addli r1, zero, 107
	setlt.s r12, r3, r2
	addli r3, zero, 120
	setlt.s r19, r1, r2
	addli r1, zero, 110
	setlt.s r10, r3, r2
	addli r3, zero, 123
	setlt.s r17, r1, r2
	addli r1, zero, 113
	setlt.s r8, r3, r2
	andi r3, r15, 1
	addli r15, zero, 2
	setlt.s r16, r1, r2
	addli r1, zero, 116
	setlt.s r4, r15, r2
	setlt.s r13, r1, r2
	addli r1, zero, 119
	setlt.s r11, r1, r2
	addli r1, zero, 122
	setlt.s r9, r1, r2
	addli r1, zero, 125
	setlt.s r7, r1, r2
	seteq r1, r3, zero
	setlt.s r3, zero, r2
	setlt.s r2, r27, r2
	zext_int2long r[27:28], r6
	setle.s r6, r5, r6
	and r3, r3, r1
	storeli.w r3, -1276(r30)                # 4-byte Folded Spill
	and r3, r4, r1
	and r4, r7, r1
	storeli.w r3, -1280(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1032(r30)                # 4-byte Folded Reload
	storeli.w r4, -1608(r30)                # 4-byte Folded Spill
	load.d r[4:5], 16(r30)
	and r3, r3, r1
	storeli.w r3, -1284(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1036(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1288(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1040(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1292(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1044(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1296(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1048(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1300(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1052(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1304(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1056(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1308(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1060(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1312(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1064(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1316(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1068(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1320(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1072(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1324(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1076(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1328(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1080(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1332(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1084(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1336(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1088(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1340(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1092(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1344(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1096(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1348(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1100(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1352(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1104(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1356(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1108(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1360(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1112(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1364(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1116(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1368(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1120(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1372(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1124(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1376(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1128(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1380(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1132(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1384(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1136(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1388(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1140(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1392(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1144(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1396(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1148(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1400(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1152(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1404(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1156(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1408(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1160(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1412(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1164(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1416(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1168(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1420(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1172(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1424(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1176(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1428(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1180(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1432(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1184(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1436(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1188(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1440(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1192(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1444(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1196(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1448(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1200(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1452(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1204(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1456(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1208(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1460(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1212(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1464(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1216(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1468(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1220(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1472(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1224(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1476(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1228(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1480(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1232(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1484(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1236(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1488(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1240(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1492(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1244(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1496(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1248(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1500(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1252(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1504(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1256(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1508(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1260(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1512(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1264(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1516(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1520(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1520(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1524(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1524(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1528(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1528(r30)                # 4-byte Folded Spill
	loadli.w r3,  -1532(r30)                # 4-byte Folded Reload
	and r3, r3, r1
	storeli.w r3, -1532(r30)                # 4-byte Folded Spill
	and r3, r25, r1
	storeli.w r3, -1536(r30)                # 4-byte Folded Spill
	and r3, r26, r1
	storeli.w r3, -1540(r30)                # 4-byte Folded Spill
	and r3, r23, r1
	storeli.w r3, -1544(r30)                # 4-byte Folded Spill
	and r3, r24, r1
	storeli.w r3, -1548(r30)                # 4-byte Folded Spill
	and r3, r21, r1
	storeli.w r3, -1552(r30)                # 4-byte Folded Spill
	and r3, r22, r1
	storeli.w r3, -1556(r30)                # 4-byte Folded Spill
	and r3, r19, r1
	storeli.w r3, -1560(r30)                # 4-byte Folded Spill
	and r3, r20, r1
	storeli.w r3, -1564(r30)                # 4-byte Folded Spill
	and r3, r17, r1
	storeli.w r3, -1568(r30)                # 4-byte Folded Spill
	and r3, r18, r1
	storeli.w r3, -1572(r30)                # 4-byte Folded Spill
	and r3, r16, r1
	storeli.w r3, -1576(r30)                # 4-byte Folded Spill
	and r3, r14, r1
	storeli.w r3, -1580(r30)                # 4-byte Folded Spill
	and r3, r13, r1
	storeli.w r3, -1584(r30)                # 4-byte Folded Spill
	and r3, r12, r1
	storeli.w r3, -1588(r30)                # 4-byte Folded Spill
	and r3, r11, r1
	storeli.w r3, -1592(r30)                # 4-byte Folded Spill
	and r3, r10, r1
	storeli.w r3, -1596(r30)                # 4-byte Folded Spill
	and r3, r9, r1
	load.d r[9:10], 32(r30)
	storeli.w r3, -1600(r30)                # 4-byte Folded Spill
	and r3, r8, r1
	and r1, r2, r1
	addli r2, zero, 128
	storeli.w r3, -1604(r30)                # 4-byte Folded Spill
	loadli.w r3,  44(r30)
	storeli.w r1, -1612(r30)                # 4-byte Folded Spill
	setlti r1, r3, 1
	or r1, r6, r1
	load.d r[6:7], 48(r30)
	storeli.w r1, -1616(r30)                # 4-byte Folded Spill
	loadli.w r1,  12(r30)
	min.u r1, r1, r2
	min.u r2, r3, r2
	mul.sl r[3:4], r[4:5], r[27:28]
	mul.sl r[5:6], r[6:7], r[27:28]
	load.d r[7:8], 0(r30)
	sll.d r[3:4], r[3:4], r15
	slli r1, r1, 2
	sll.d r[5:6], r[5:6], r15
	add.ul r[3:4], r[7:8], r[3:4]
	storeli.w r1, -1644(r30)                # 4-byte Folded Spill
	slli r1, r2, 2
	store.d r[3:4], -1632(r30)              # 8-byte Folded Spill
	add.ul r[3:4], r[9:10], r[5:6]
	storeli.w r1, -1648(r30)                # 4-byte Folded Spill
	load_param_i r1, 1
	lui r10, 790016
	store.d r[3:4], -1640(r30)              # 8-byte Folded Spill
	storeli.w r1, -1620(r30)                # 4-byte Folded Spill
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -1028(r30)                # 4-byte Folded Reload
	loadli.w r2,  -1620(r30)                # 4-byte Folded Reload
.Ltmp0:
	.loc	1 10 0 prologue_end             # input.py:10:0
	mfence { lm }
	add.s r1, r1, r2
	loadli.w r2,  -1268(r30)                # 4-byte Folded Reload
	storeli.w r1, -1028(r30)                # 4-byte Folded Spill
	blt.s r1, r2, .LBB0_3
	j .LBB0_237
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	loadli.w r1,  -1272(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1644(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -512
	or r1, r2, r1
	load.d r[2:3], -1632(r30)               # 8-byte Folded Reload
	l_gm2lm r1, r4, 0(r[2:3])
.LBB0_5:                                #   in Loop: Header=BB0_3 Depth=1
	mfence { lm }
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1276(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_7
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33 is_stmt 0                # input.py:0:33
	lui r1, 790016
	j .LBB0_8
.LBB0_7:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -512(r30)
.LBB0_8:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1032(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1280(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_10
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_11
.LBB0_10:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -504(r30)
.LBB0_11:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1036(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1284(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_13
# %bb.12:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_14
.LBB0_13:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -500(r30)
.LBB0_14:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1040(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1288(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_16
# %bb.15:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_17
.LBB0_16:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -492(r30)
.LBB0_17:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1044(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1292(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_19
# %bb.18:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_20
.LBB0_19:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -488(r30)
.LBB0_20:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1048(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1296(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_22
# %bb.21:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_23
.LBB0_22:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -480(r30)
.LBB0_23:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1052(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1300(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_25
# %bb.24:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_26
.LBB0_25:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -476(r30)
.LBB0_26:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1056(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1304(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_28
# %bb.27:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_29
.LBB0_28:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -468(r30)
.LBB0_29:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1060(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1308(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_31
# %bb.30:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_32
.LBB0_31:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -464(r30)
.LBB0_32:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1064(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1312(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_34
# %bb.33:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_35
.LBB0_34:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -456(r30)
.LBB0_35:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1068(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1316(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_37
# %bb.36:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_38
.LBB0_37:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -452(r30)
.LBB0_38:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1072(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1320(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_40
# %bb.39:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_41
.LBB0_40:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -444(r30)
.LBB0_41:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1076(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1324(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_43
# %bb.42:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_44
.LBB0_43:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -440(r30)
.LBB0_44:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1080(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1328(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_46
# %bb.45:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_47
.LBB0_46:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -432(r30)
.LBB0_47:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1084(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1332(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_49
# %bb.48:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_50
.LBB0_49:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -428(r30)
.LBB0_50:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1088(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1336(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_52
# %bb.51:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_53
.LBB0_52:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -420(r30)
.LBB0_53:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1092(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1340(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_55
# %bb.54:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_56
.LBB0_55:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -416(r30)
.LBB0_56:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1096(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1344(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_58
# %bb.57:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_59
.LBB0_58:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -408(r30)
.LBB0_59:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1100(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1348(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_61
# %bb.60:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_62
.LBB0_61:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -404(r30)
.LBB0_62:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1104(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1352(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_64
# %bb.63:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_65
.LBB0_64:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -396(r30)
.LBB0_65:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1108(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1356(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_67
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_68
.LBB0_67:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -392(r30)
.LBB0_68:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1112(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1360(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_70
# %bb.69:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -384(r30)
.LBB0_71:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1116(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1364(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_73
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_74
.LBB0_73:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -380(r30)
.LBB0_74:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1120(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1368(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_76
# %bb.75:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_77
.LBB0_76:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -372(r30)
.LBB0_77:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1124(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1372(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_79
# %bb.78:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_80
.LBB0_79:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -368(r30)
.LBB0_80:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1128(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1376(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_82
# %bb.81:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_83
.LBB0_82:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -360(r30)
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1132(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1380(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_85
# %bb.84:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_86
.LBB0_85:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -356(r30)
.LBB0_86:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1136(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1384(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_88
# %bb.87:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_89
.LBB0_88:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -348(r30)
.LBB0_89:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1140(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1388(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_91
# %bb.90:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_92
.LBB0_91:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -344(r30)
.LBB0_92:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1144(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1392(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_94
# %bb.93:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_95
.LBB0_94:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -336(r30)
.LBB0_95:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1148(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1396(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_97
# %bb.96:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_98
.LBB0_97:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -332(r30)
.LBB0_98:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1152(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1400(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_100
# %bb.99:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_101
.LBB0_100:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -324(r30)
.LBB0_101:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1156(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1404(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_103
# %bb.102:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_104
.LBB0_103:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -320(r30)
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1160(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1408(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_106
# %bb.105:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_107
.LBB0_106:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -312(r30)
.LBB0_107:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1164(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1412(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_109
# %bb.108:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_110
.LBB0_109:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -308(r30)
.LBB0_110:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1168(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1416(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_112
# %bb.111:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_113
.LBB0_112:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -300(r30)
.LBB0_113:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1172(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1420(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_115
# %bb.114:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_116
.LBB0_115:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -296(r30)
.LBB0_116:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1176(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1424(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_118
# %bb.117:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_119
.LBB0_118:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -288(r30)
.LBB0_119:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1180(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1428(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_121
# %bb.120:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_122
.LBB0_121:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -284(r30)
.LBB0_122:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1184(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1432(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_124
# %bb.123:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_125
.LBB0_124:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -276(r30)
.LBB0_125:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1188(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1436(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_127
# %bb.126:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_128
.LBB0_127:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -272(r30)
.LBB0_128:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1192(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1440(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_130
# %bb.129:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_131
.LBB0_130:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -264(r30)
.LBB0_131:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1196(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1444(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_133
# %bb.132:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_134
.LBB0_133:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -260(r30)
.LBB0_134:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1200(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1448(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_136
# %bb.135:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_137
.LBB0_136:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -252(r30)
.LBB0_137:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1204(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1452(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_139
# %bb.138:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_140
.LBB0_139:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -248(r30)
.LBB0_140:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1208(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1456(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_142
# %bb.141:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_143
.LBB0_142:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -240(r30)
.LBB0_143:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1212(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1460(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_145
# %bb.144:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_146
.LBB0_145:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -236(r30)
.LBB0_146:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1216(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1464(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_148
# %bb.147:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_149
.LBB0_148:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -228(r30)
.LBB0_149:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1224(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1468(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_151
# %bb.150:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_152
.LBB0_151:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -224(r30)
.LBB0_152:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1232(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1472(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_154
# %bb.153:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_155
.LBB0_154:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -216(r30)
.LBB0_155:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1240(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1476(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_157
# %bb.156:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_158
.LBB0_157:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -212(r30)
.LBB0_158:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1248(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1480(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_160
# %bb.159:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_161
.LBB0_160:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -204(r30)
.LBB0_161:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1256(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1484(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_163
# %bb.162:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_164
.LBB0_163:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -200(r30)
.LBB0_164:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1264(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1488(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_170
# %bb.165:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r20, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1492(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_171
.LBB0_166:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r23,  -188(r30)
	loadli.w r1,  -1496(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_172
.LBB0_167:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r25,  -180(r30)
	loadli.w r1,  -1500(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_173
.LBB0_168:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r27,  -176(r30)
	loadli.w r1,  -1504(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_174
.LBB0_169:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -168(r30)
	j .LBB0_175
.LBB0_170:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r20,  -192(r30)
	loadli.w r1,  -1492(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_166
.LBB0_171:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r23, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1496(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_167
.LBB0_172:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r25, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1500(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_168
.LBB0_173:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r27, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1504(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_169
.LBB0_174:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
.LBB0_175:                              #   in Loop: Header=BB0_3 Depth=1
	storeli.w r1, -1220(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1508(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_177
# %bb.176:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_178
.LBB0_177:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -164(r30)
.LBB0_178:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1228(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1512(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_180
# %bb.179:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_181
.LBB0_180:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -156(r30)
.LBB0_181:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1236(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1516(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_183
# %bb.182:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_184
.LBB0_183:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -152(r30)
.LBB0_184:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1244(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1520(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_186
# %bb.185:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_187
.LBB0_186:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -144(r30)
.LBB0_187:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1252(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1524(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_189
# %bb.188:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	j .LBB0_190
.LBB0_189:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -140(r30)
.LBB0_190:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	storeli.w r1, -1260(r30)                # 4-byte Folded Spill
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1528(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_213
# %bb.191:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r19, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1532(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_214
.LBB0_192:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r21,  -128(r30)
	loadli.w r1,  -1536(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_215
.LBB0_193:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r22,  -120(r30)
	loadli.w r1,  -1540(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_216
.LBB0_194:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r24,  -116(r30)
	loadli.w r1,  -1544(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_217
.LBB0_195:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r26,  -108(r30)
	loadli.w r1,  -1548(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_218
.LBB0_196:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r28,  -104(r30)
	loadli.w r1,  -1552(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_219
.LBB0_197:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r3,  -96(r30)
	loadli.w r1,  -1556(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_220
.LBB0_198:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -92(r30)
	loadli.w r1,  -1560(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_221
.LBB0_199:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r4,  -84(r30)
	loadli.w r1,  -1564(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_222
.LBB0_200:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r5,  -80(r30)
	loadli.w r1,  -1568(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_223
.LBB0_201:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r6,  -72(r30)
	loadli.w r1,  -1572(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_224
.LBB0_202:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r7,  -68(r30)
	loadli.w r1,  -1576(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_225
.LBB0_203:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r8,  -60(r30)
	loadli.w r1,  -1580(r30)                # 4-byte Folded Reload
	beq r1, zero, .LBB0_226
.LBB0_204:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -56(r30)
	loadli.w r9,  -1584(r30)                # 4-byte Folded Reload
	beq r9, zero, .LBB0_227
.LBB0_205:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r9,  -48(r30)
	loadli.w r11,  -1588(r30)               # 4-byte Folded Reload
	beq r11, zero, .LBB0_228
.LBB0_206:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r12,  -44(r30)
	loadli.w r11,  -1592(r30)               # 4-byte Folded Reload
	beq r11, zero, .LBB0_229
.LBB0_207:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r13,  -36(r30)
	loadli.w r11,  -1596(r30)               # 4-byte Folded Reload
	beq r11, zero, .LBB0_230
.LBB0_208:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r11,  -32(r30)
	loadli.w r14,  -1600(r30)               # 4-byte Folded Reload
	beq r14, zero, .LBB0_231
.LBB0_209:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r14,  -24(r30)
	loadli.w r15,  -1604(r30)               # 4-byte Folded Reload
	beq r15, zero, .LBB0_232
.LBB0_210:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r15,  -20(r30)
	loadli.w r16,  -1608(r30)               # 4-byte Folded Reload
	beq r16, zero, .LBB0_233
.LBB0_211:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r16,  -12(r30)
	loadli.w r17,  -1612(r30)               # 4-byte Folded Reload
	beq r17, zero, .LBB0_234
.LBB0_212:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r17,  -8(r30)
	j .LBB0_235
.LBB0_213:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r19,  -132(r30)
	loadli.w r1,  -1532(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_192
.LBB0_214:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r21, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1536(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_193
.LBB0_215:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r22, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1540(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_194
.LBB0_216:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r24, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1544(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_195
.LBB0_217:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r26, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1548(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_196
.LBB0_218:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r28, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1552(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_197
.LBB0_219:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r3, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1556(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_198
.LBB0_220:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r2, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1560(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_199
.LBB0_221:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r4, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1564(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_200
.LBB0_222:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r5, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1568(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_201
.LBB0_223:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r6, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1572(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_202
.LBB0_224:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r7, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1576(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_203
.LBB0_225:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r8, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r1,  -1580(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_204
.LBB0_226:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r1, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r9,  -1584(r30)                # 4-byte Folded Reload
	bneq r9, zero, .LBB0_205
.LBB0_227:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r9, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r11,  -1588(r30)               # 4-byte Folded Reload
	bneq r11, zero, .LBB0_206
.LBB0_228:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r12, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r11,  -1592(r30)               # 4-byte Folded Reload
	bneq r11, zero, .LBB0_207
.LBB0_229:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r13, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r11,  -1596(r30)               # 4-byte Folded Reload
	bneq r11, zero, .LBB0_208
.LBB0_230:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r11, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r14,  -1600(r30)               # 4-byte Folded Reload
	bneq r14, zero, .LBB0_209
.LBB0_231:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r14, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r15,  -1604(r30)               # 4-byte Folded Reload
	bneq r15, zero, .LBB0_210
.LBB0_232:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r15, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r16,  -1608(r30)               # 4-byte Folded Reload
	bneq r16, zero, .LBB0_211
.LBB0_233:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r16, 790016
	.loc	1 23 33                         # input.py:23:33
	loadli.w r17,  -1612(r30)               # 4-byte Folded Reload
	bneq r17, zero, .LBB0_212
.LBB0_234:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 33                          # input.py:0:33
	lui r17, 790016
.LBB0_235:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 24 25 is_stmt 1               # input.py:24:25
	loadli.w r18,  -1032(r30)               # 4-byte Folded Reload
	storeli.w r20, -704(r30)
	storeli.w r23, -700(r30)
	storeli.w r25, -692(r30)
	storeli.w r27, -688(r30)
	storeli.w r10, -1020(r30)
	storeli.w r10, -1008(r30)
	storeli.w r10, -996(r30)
	storeli.w r10, -984(r30)
	storeli.w r10, -972(r30)
	storeli.w r10, -960(r30)
	storeli.w r10, -948(r30)
	storeli.w r10, -936(r30)
	storeli.w r10, -924(r30)
	storeli.w r10, -912(r30)
	storeli.w r10, -900(r30)
	storeli.w r10, -888(r30)
	storeli.w r10, -876(r30)
	storeli.w r10, -864(r30)
	storeli.w r10, -852(r30)
	storeli.w r10, -840(r30)
	storeli.w r10, -828(r30)
	storeli.w r10, -816(r30)
	storeli.w r10, -804(r30)
	storeli.w r10, -792(r30)
	storeli.w r10, -780(r30)
	storeli.w r10, -768(r30)
	storeli.w r10, -756(r30)
	storeli.w r10, -744(r30)
	storeli.w r10, -732(r30)
	storeli.w r10, -720(r30)
	storeli.w r10, -708(r30)
	storeli.w r10, -696(r30)
	storeli.w r10, -684(r30)
	storeli.w r10, -672(r30)
	storeli.w r10, -660(r30)
	storeli.w r10, -648(r30)
	storeli.w r19, -644(r30)
	storeli.w r21, -640(r30)
	storeli.w r10, -636(r30)
	storeli.w r22, -632(r30)
	storeli.w r24, -628(r30)
	storeli.w r10, -624(r30)
	storeli.w r26, -620(r30)
	storeli.w r28, -616(r30)
	storeli.w r10, -612(r30)
	storeli.w r3, -608(r30)
	storeli.w r2, -604(r30)
	storeli.w r10, -600(r30)
	storeli.w r4, -596(r30)
	storeli.w r5, -592(r30)
	storeli.w r10, -588(r30)
	storeli.w r6, -584(r30)
	storeli.w r7, -580(r30)
	storeli.w r10, -576(r30)
	storeli.w r8, -572(r30)
	storeli.w r1, -568(r30)
	storeli.w r10, -564(r30)
	storeli.w r9, -560(r30)
	storeli.w r12, -556(r30)
	storeli.w r10, -552(r30)
	storeli.w r13, -548(r30)
	storeli.w r11, -544(r30)
	storeli.w r10, -540(r30)
	storeli.w r14, -536(r30)
	storeli.w r15, -532(r30)
	storeli.w r10, -528(r30)
	storeli.w r16, -524(r30)
	storeli.w r17, -520(r30)
	storeli.w r10, -516(r30)
	storeli.w r18, -1024(r30)
	loadli.w r18,  -1036(r30)               # 4-byte Folded Reload
	storeli.w r18, -1016(r30)
	loadli.w r18,  -1040(r30)               # 4-byte Folded Reload
	storeli.w r18, -1012(r30)
	loadli.w r18,  -1044(r30)               # 4-byte Folded Reload
	storeli.w r18, -1004(r30)
	loadli.w r18,  -1048(r30)               # 4-byte Folded Reload
	storeli.w r18, -1000(r30)
	loadli.w r18,  -1052(r30)               # 4-byte Folded Reload
	storeli.w r18, -992(r30)
	loadli.w r18,  -1056(r30)               # 4-byte Folded Reload
	storeli.w r18, -988(r30)
	loadli.w r18,  -1060(r30)               # 4-byte Folded Reload
	storeli.w r18, -980(r30)
	loadli.w r18,  -1064(r30)               # 4-byte Folded Reload
	storeli.w r18, -976(r30)
	loadli.w r18,  -1068(r30)               # 4-byte Folded Reload
	storeli.w r18, -968(r30)
	loadli.w r18,  -1072(r30)               # 4-byte Folded Reload
	storeli.w r18, -964(r30)
	loadli.w r18,  -1076(r30)               # 4-byte Folded Reload
	storeli.w r18, -956(r30)
	loadli.w r18,  -1080(r30)               # 4-byte Folded Reload
	storeli.w r18, -952(r30)
	loadli.w r18,  -1084(r30)               # 4-byte Folded Reload
	storeli.w r18, -944(r30)
	loadli.w r18,  -1088(r30)               # 4-byte Folded Reload
	storeli.w r18, -940(r30)
	loadli.w r18,  -1092(r30)               # 4-byte Folded Reload
	storeli.w r18, -932(r30)
	loadli.w r18,  -1096(r30)               # 4-byte Folded Reload
	storeli.w r18, -928(r30)
	loadli.w r18,  -1100(r30)               # 4-byte Folded Reload
	storeli.w r18, -920(r30)
	loadli.w r18,  -1104(r30)               # 4-byte Folded Reload
	storeli.w r18, -916(r30)
	loadli.w r18,  -1108(r30)               # 4-byte Folded Reload
	storeli.w r18, -908(r30)
	loadli.w r18,  -1112(r30)               # 4-byte Folded Reload
	storeli.w r18, -904(r30)
	loadli.w r18,  -1116(r30)               # 4-byte Folded Reload
	storeli.w r18, -896(r30)
	loadli.w r18,  -1120(r30)               # 4-byte Folded Reload
	storeli.w r18, -892(r30)
	loadli.w r18,  -1124(r30)               # 4-byte Folded Reload
	storeli.w r18, -884(r30)
	loadli.w r18,  -1128(r30)               # 4-byte Folded Reload
	storeli.w r18, -880(r30)
	loadli.w r18,  -1132(r30)               # 4-byte Folded Reload
	storeli.w r18, -872(r30)
	loadli.w r18,  -1136(r30)               # 4-byte Folded Reload
	storeli.w r18, -868(r30)
	loadli.w r18,  -1140(r30)               # 4-byte Folded Reload
	storeli.w r18, -860(r30)
	loadli.w r18,  -1144(r30)               # 4-byte Folded Reload
	storeli.w r18, -856(r30)
	loadli.w r18,  -1148(r30)               # 4-byte Folded Reload
	storeli.w r18, -848(r30)
	loadli.w r18,  -1152(r30)               # 4-byte Folded Reload
	storeli.w r18, -844(r30)
	loadli.w r18,  -1156(r30)               # 4-byte Folded Reload
	storeli.w r18, -836(r30)
	loadli.w r18,  -1160(r30)               # 4-byte Folded Reload
	storeli.w r18, -832(r30)
	loadli.w r18,  -1164(r30)               # 4-byte Folded Reload
	storeli.w r18, -824(r30)
	loadli.w r18,  -1168(r30)               # 4-byte Folded Reload
	storeli.w r18, -820(r30)
	loadli.w r18,  -1172(r30)               # 4-byte Folded Reload
	storeli.w r18, -812(r30)
	loadli.w r18,  -1176(r30)               # 4-byte Folded Reload
	storeli.w r18, -808(r30)
	loadli.w r18,  -1180(r30)               # 4-byte Folded Reload
	storeli.w r18, -800(r30)
	loadli.w r18,  -1184(r30)               # 4-byte Folded Reload
	storeli.w r18, -796(r30)
	loadli.w r18,  -1188(r30)               # 4-byte Folded Reload
	storeli.w r18, -788(r30)
	loadli.w r18,  -1192(r30)               # 4-byte Folded Reload
	storeli.w r18, -784(r30)
	loadli.w r18,  -1196(r30)               # 4-byte Folded Reload
	storeli.w r18, -776(r30)
	loadli.w r18,  -1200(r30)               # 4-byte Folded Reload
	storeli.w r18, -772(r30)
	loadli.w r18,  -1204(r30)               # 4-byte Folded Reload
	storeli.w r18, -764(r30)
	loadli.w r18,  -1208(r30)               # 4-byte Folded Reload
	storeli.w r18, -760(r30)
	loadli.w r18,  -1212(r30)               # 4-byte Folded Reload
	storeli.w r18, -752(r30)
	loadli.w r18,  -1216(r30)               # 4-byte Folded Reload
	storeli.w r18, -748(r30)
	loadli.w r18,  -1224(r30)               # 4-byte Folded Reload
	storeli.w r18, -740(r30)
	loadli.w r18,  -1232(r30)               # 4-byte Folded Reload
	storeli.w r18, -736(r30)
	loadli.w r18,  -1240(r30)               # 4-byte Folded Reload
	storeli.w r18, -728(r30)
	loadli.w r18,  -1248(r30)               # 4-byte Folded Reload
	storeli.w r18, -724(r30)
	loadli.w r18,  -1256(r30)               # 4-byte Folded Reload
	storeli.w r18, -716(r30)
	loadli.w r18,  -1264(r30)               # 4-byte Folded Reload
	storeli.w r18, -712(r30)
	loadli.w r18,  -1220(r30)               # 4-byte Folded Reload
	storeli.w r18, -680(r30)
	loadli.w r18,  -1228(r30)               # 4-byte Folded Reload
	storeli.w r18, -676(r30)
	loadli.w r18,  -1236(r30)               # 4-byte Folded Reload
	storeli.w r18, -668(r30)
	loadli.w r18,  -1244(r30)               # 4-byte Folded Reload
	storeli.w r18, -664(r30)
	loadli.w r18,  -1252(r30)               # 4-byte Folded Reload
	storeli.w r18, -656(r30)
	loadli.w r18,  -1260(r30)               # 4-byte Folded Reload
	storeli.w r18, -652(r30)
	.loc	1 10 0                          # input.py:10:0
	mfence { lm }
	loadli.w r1,  -1616(r30)                # 4-byte Folded Reload
	bneq r1, zero, .LBB0_2
# %bb.236:                              #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -1648(r30)                # 4-byte Folded Reload
	lui r1, 983040
	addli r4, r30, -1024
	or r1, r2, r1
	load.d r[2:3], -1640(r30)               # 8-byte Folded Reload
	s_lm2gm r1, r4, 0(r[2:3])
	j .LBB0_2
.LBB0_237:                              # %._crit_edge
	.loc	1 25 4 epilogue_begin           # input.py:25:4
	addli sp, sp, 1648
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
	.long	1776                            # 0x6f0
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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/U26bfix/U26b/fp32-2-0" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
