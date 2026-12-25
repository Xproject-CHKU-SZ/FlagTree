	.text
	.file	"LLVMDialectModule"
	.section	.text.triton_unk__1,"ax",@progbits
	.globl	triton_unk__1                   # -- Begin function triton_unk__1
	.type	triton_unk__1,@function
triton_unk__1:                          # @triton_unk__1
.Lfunc_begin0:
	.file	1 "/data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798104225719888009/torchinductor_cache_dir/we" "cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py"
	.loc	1 21 0                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:21:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -784
	addli r30, sp, 720
	load_param_i r4, 0
	loadli.w r2,  36(r30)
	loadli.w r1,  32(r30)
	loadli.w r3,  40(r30)
	mul.s r1, r2, r1
	mul.s r1, r1, r3
	storeli.w r1, -616(r30)                 # 4-byte Folded Spill
	ble.s r1, r4, .LBB0_110
# %bb.1:                                # %.lr.ph
	core_id r1
	load.d r[5:6], 8(r30)
	load_param_i r2, 1
	load.d r[17:18], 0(r30)
	addli r20, r30, -128
	addli r21, r30, -256
	addli r23, r30, -384
	addli r28, zero, 12
	addli r24, zero, 2
	addli r25, zero, 143
	addli r26, zero, 4
	lui r13, 260096
	addli r27, zero, 144
	slli r1, r1, 1
	storeli.w r2, -624(r30)                 # 4-byte Folded Spill
	addli.d r[7:8], r[5:6], 40
	storeli.w r1, -620(r30)                 # 4-byte Folded Spill
	ori r1, r1, 1
	store.d r[7:8], -672(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[5:6], 48
	storeli.w r1, -628(r30)                 # 4-byte Folded Spill
	addli.d r[1:2], r[5:6], 8
	store.d r[7:8], -680(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[5:6], 56
	store.d r[1:2], -640(r30)               # 8-byte Folded Spill
	addli.d r[1:2], r[5:6], 16
	store.d r[7:8], -688(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[5:6], 64
	store.d r[1:2], -648(r30)               # 8-byte Folded Spill
	addli.d r[1:2], r[5:6], 24
	store.d r[7:8], -696(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[5:6], 72
	store.d r[1:2], -656(r30)               # 8-byte Folded Spill
	addli.d r[1:2], r[5:6], 32
	store.d r[7:8], -704(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[5:6], 80
	addli.d r[5:6], r[5:6], 88
	store.d r[1:2], -664(r30)               # 8-byte Folded Spill
	lui r1, 254800
	store.d r[7:8], -712(r30)               # 8-byte Folded Spill
	store.d r[5:6], -720(r30)               # 8-byte Folded Spill
	ori r2, r1, 1267
	lui r1, 1046527
	ori r22, r1, 4095
	j .LBB0_3
.LBB0_2:                                # %.critedge90
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r4,  -396(r30)                 # 4-byte Folded Reload
	loadli.w r1,  -624(r30)                 # 4-byte Folded Reload
.Ltmp0:
	.loc	1 63 50 prologue_end            # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	mfence { lm }
	add.s r4, r4, r1
	loadli.w r1,  -616(r30)                 # 4-byte Folded Reload
	blt.s r4, r1, .LBB0_3
	j .LBB0_110
.LBB0_3:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_17 Depth 2
                                        #     Child Loop BB0_94 Depth 2
                                        #     Child Loop BB0_105 Depth 2
	.loc	1 0 50 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:50
	loadli.w r1,  40(r30)
	loadli.w r3,  36(r30)
	storeli.w r4, -396(r30)                 # 4-byte Folded Spill
	.loc	1 39 49 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	storeli.w zero, -384(r30)
	storeli.w zero, -380(r30)
	storeli.w zero, -376(r30)
	storeli.w zero, -372(r30)
	storeli.w zero, -368(r30)
	storeli.w zero, -364(r30)
	storeli.w zero, -360(r30)
	storeli.w zero, -356(r30)
	storeli.w zero, -352(r30)
	storeli.w zero, -348(r30)
	storeli.w zero, -344(r30)
	storeli.w zero, -340(r30)
	storeli.w zero, -336(r30)
	storeli.w zero, -332(r30)
	storeli.w zero, -328(r30)
	storeli.w zero, -324(r30)
	storeli.w zero, -320(r30)
	storeli.w zero, -316(r30)
	storeli.w zero, -312(r30)
	storeli.w zero, -308(r30)
	storeli.w zero, -304(r30)
	storeli.w zero, -300(r30)
	storeli.w zero, -296(r30)
	storeli.w zero, -292(r30)
	storeli.w zero, -288(r30)
	storeli.w zero, -284(r30)
	storeli.w zero, -280(r30)
	storeli.w zero, -276(r30)
	storeli.w zero, -272(r30)
	storeli.w zero, -268(r30)
	storeli.w zero, -264(r30)
	storeli.w zero, -260(r30)
	div.s r1, r4, r1
	div.s r1, r1, r3
	.loc	1 27 33                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:27:33
	slli r3, r1, 7
	.loc	1 28 23                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:28:23
	loadli.w r1,  -620(r30)                 # 4-byte Folded Reload
	add.s r6, r3, r1
	.loc	1 39 44                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:44
	mul.s r1, r6, r28
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[4:5], r1
	storeli.w r1, -412(r30)                 # 4-byte Folded Spill
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	mfence { lm }
	storeli.w r6, -388(r30)                 # 4-byte Folded Spill
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[4:5], r[4:5], r24
	add.ul r[4:5], r[17:18], r[4:5]
	addli.d r[7:8], r[4:5], 4
	store.d r[4:5], -408(r30)               # 8-byte Folded Spill
	store.d r[7:8], -464(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[4:5], 8
	store.d r[7:8], -472(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[4:5], 12
	store.d r[7:8], -448(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[4:5], 16
	store.d r[7:8], -456(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[4:5], 20
	store.d r[7:8], -432(r30)               # 8-byte Folded Spill
	addli.d r[7:8], r[4:5], 24
	addli.d r[4:5], r[4:5], 28
	store.d r[7:8], -440(r30)               # 8-byte Folded Spill
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	store.d r[4:5], -424(r30)               # 8-byte Folded Spill
	blt.s r25, r6, .LBB0_5
# %bb.4:                                # %.critedge
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 49                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:49
	loadli.w r12,  -412(r30)                # 4-byte Folded Reload
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r8, 983040
	addli r7, r23, 32
	addli r4, r23, 44
	or r8, r26, r8
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r12, 8
	addli r9, r12, 9
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[5:6], r1
	sext_int2long r[9:10], r9
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	addli r1, r23, 40
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[5:6], r24
	add.ul r[5:6], r[17:18], r[5:6]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r8, r7, 0(r[5:6])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[9:10], r24
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r8, r12, 10
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r9, 983040
	addli r7, r23, 36
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[10:11], r8
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r8, r26, r9
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[5:6], r[17:18], r[5:6]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r8, r7, 0(r[5:6])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[9:10], r[10:11], r24
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r7, r12, 11
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r8, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[5:6], r[17:18], r[9:10]
	sext_int2long r[9:10], r7
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r7, r26, r8
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[8:9], r[9:10], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r10, 983040
	l_gm2lm r7, r1, 0(r[5:6])
	addli r1, r23, 4
	lui r6, 983040
	addli r5, r23, 8
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[8:9], r[17:18], r[8:9]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r10, r26, r10
	l_gm2lm r10, r4, 0(r[8:9])
	lui r4, 983040
	load.d r[7:8], -464(r30)                # 8-byte Folded Reload
	or r4, r26, r4
	l_gm2lm r4, r1, 0(r[7:8])
	or r1, r26, r6
	load.d r[6:7], -472(r30)                # 8-byte Folded Reload
	addli r4, r23, 20
	l_gm2lm r1, r5, 0(r[6:7])
	lui r1, 983040
	load.d r[7:8], -448(r30)                # 8-byte Folded Reload
	addli r5, r23, 12
	addli r6, r23, 16
	or r1, r26, r1
	l_gm2lm r1, r5, 0(r[7:8])
	lui r1, 983040
	load.d r[7:8], -456(r30)                # 8-byte Folded Reload
	lui r5, 983040
	or r1, r26, r1
	or r5, r26, r5
	l_gm2lm r1, r6, 0(r[7:8])
	load.d r[6:7], -432(r30)                # 8-byte Folded Reload
	lui r1, 983040
	or r1, r26, r1
	l_gm2lm r5, r4, 0(r[6:7])
	load.d r[6:7], -440(r30)                # 8-byte Folded Reload
	addli r4, r23, 24
	addli r5, r23, 28
	l_gm2lm r1, r4, 0(r[6:7])
	lui r1, 983040
	load.d r[6:7], -424(r30)                # 8-byte Folded Reload
	lui r4, 983040
	or r1, r26, r1
	or r4, r26, r4
	l_gm2lm r1, r5, 0(r[6:7])
	load.d r[5:6], -408(r30)                # 8-byte Folded Reload
	l_gm2lm r4, r23, 0(r[5:6])
.LBB0_5:                                # %.critedge30
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 49                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:49
	loadli.w r1,  -628(r30)                 # 4-byte Folded Reload
	add.s r7, r3, r1
	mul.s r1, r7, r28
	storeli.w r7, -392(r30)                 # 4-byte Folded Spill
	sext_int2long r[3:4], r1
	storeli.w r1, -416(r30)                 # 4-byte Folded Spill
	sll.d r[3:4], r[3:4], r24
	add.ul r[5:6], r[17:18], r[3:4]
	addli.d r[3:4], r[5:6], 4
	store.d r[5:6], -504(r30)               # 8-byte Folded Spill
	store.d r[3:4], -488(r30)               # 8-byte Folded Spill
	addli.d r[3:4], r[5:6], 8
	store.d r[3:4], -496(r30)               # 8-byte Folded Spill
	addli.d r[3:4], r[5:6], 12
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	store.d r[3:4], -480(r30)               # 8-byte Folded Spill
	blt.s r25, r7, .LBB0_7
# %bb.6:                                # %.critedge32
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 49                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:49
	loadli.w r28,  -416(r30)                # 4-byte Folded Reload
	addli r1, r23, 80
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	load.d r[3:4], -504(r30)                # 8-byte Folded Reload
	addli r5, r23, 64
	addli r8, r23, 84
	addli r7, r23, 68
	addli r9, r23, 88
	addli r10, r23, 92
	addli r14, r23, 96
	addli r19, r23, 72
	addli r27, r23, 76
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r6, r28, 4
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[11:12], r6
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r6, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[11:12], r[11:12], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r15, r26, r6
	addli r6, r23, 100
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[11:12], r[17:18], r[11:12]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r15, r1, 0(r[11:12])
	lui r11, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r12, r28, 5
	addli r1, r23, 104
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r11, r26, r11
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[15:16], r12
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r11, r5, 0(r[3:4])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[11:12], r[15:16], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r5, 983040
	lui r4, 983040
	or r15, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[11:12], r[17:18], r[11:12]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r4, r26, r4
	addli r5, r23, 108
	l_gm2lm r15, r8, 0(r[11:12])
	lui r8, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r11, r28, 6
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	load.d r[15:16], -488(r30)              # 8-byte Folded Reload
	or r8, r26, r8
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[11:12], r11
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r8, r7, 0(r[15:16])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[7:8], r[11:12], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r11, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r12, r28, 7
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[7:8], r[17:18], r[7:8]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r11, r26, r11
	l_gm2lm r11, r9, 0(r[7:8])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[7:8], r12
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r11, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r12, r28, 8
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r9, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[7:8], r[7:8], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r11, r26, r11
	or r9, r26, r9
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[7:8], r[17:18], r[7:8]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r11, r10, 0(r[7:8])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[7:8], r12
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r10, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r11, r28, 9
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[7:8], r[7:8], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r10, r26, r10
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[7:8], r[17:18], r[7:8]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r10, r14, 0(r[7:8])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[7:8], r11
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	load.d r[10:11], -496(r30)              # 8-byte Folded Reload
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[7:8], r[7:8], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r9, r19, 0(r[10:11])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r9, r28, 10
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[7:8], r[17:18], r[7:8]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r4, r6, 0(r[7:8])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r9
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r8, 983040
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r9, r28, 11
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	lui r4, 983040
	addli r28, zero, 12
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[6:7], r[6:7], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	or r8, r26, r8
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[6:7], r[17:18], r[6:7]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r8, r1, 0(r[6:7])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r9
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	load.d r[8:9], -480(r30)                # 8-byte Folded Reload
	or r1, r26, r4
	or r4, r26, r4
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[6:7], r[6:7], r24
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r1, r27, 0(r[8:9])
	addli r27, zero, 144
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[6:7], r[17:18], r[6:7]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	l_gm2lm r4, r5, 0(r[6:7])
.LBB0_7:                                # %.critedge42
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 49                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:49
	zext_int2long r[3:4], zero
	addli r8, zero, 8
	addli r1, r21, 8
	.loc	1 40 37 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	lui r5, 983040
	addli r17, r20, 4
	addli r18, r20, 8
	addli r15, r20, 12
	addli r16, r20, 16
	addli r12, r20, 20
	addli r14, r20, 24
	addli r11, r20, 28
	addli r19, r20, 44
	store.d r[3:4], -256(r30)
	store.d r[3:4], -248(r30)
	store.d r[3:4], -240(r30)
	store.d r[3:4], -232(r30)
	store.d r[3:4], -224(r30)
	store.d r[3:4], -216(r30)
	store.d r[3:4], -208(r30)
	store.d r[3:4], -200(r30)
	store.d r[3:4], -192(r30)
	store.d r[3:4], -184(r30)
	store.d r[3:4], -176(r30)
	store.d r[3:4], -168(r30)
	store.d r[3:4], -160(r30)
	store.d r[3:4], -152(r30)
	store.d r[3:4], -144(r30)
	store.d r[3:4], -136(r30)
	lui r4, 983040
	addli r3, r21, 16
	mfence { lm }
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	storeli.w zero, -128(r30)
	storeli.w zero, -124(r30)
	storeli.w zero, -120(r30)
	storeli.w zero, -116(r30)
	storeli.w zero, -112(r30)
	storeli.w zero, -108(r30)
	storeli.w zero, -104(r30)
	storeli.w zero, -100(r30)
	storeli.w zero, -96(r30)
	storeli.w zero, -92(r30)
	storeli.w zero, -88(r30)
	storeli.w zero, -84(r30)
	storeli.w zero, -80(r30)
	storeli.w zero, -76(r30)
	storeli.w zero, -72(r30)
	storeli.w zero, -68(r30)
	storeli.w zero, -64(r30)
	storeli.w zero, -60(r30)
	storeli.w zero, -56(r30)
	storeli.w zero, -52(r30)
	storeli.w zero, -48(r30)
	storeli.w zero, -44(r30)
	storeli.w zero, -40(r30)
	storeli.w zero, -36(r30)
	storeli.w zero, -32(r30)
	storeli.w zero, -28(r30)
	storeli.w zero, -24(r30)
	storeli.w zero, -20(r30)
	storeli.w zero, -16(r30)
	storeli.w zero, -12(r30)
	storeli.w zero, -8(r30)
	storeli.w zero, -4(r30)
	.loc	1 40 37                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[6:7], -640(r30)                # 8-byte Folded Reload
	or r4, r8, r4
	l_gm2lm r4, r1, 0(r[6:7])
	or r1, r8, r5
	load.d r[5:6], -648(r30)                # 8-byte Folded Reload
	addli r4, r21, 24
	l_gm2lm r1, r3, 0(r[5:6])
	lui r1, 983040
	load.d r[6:7], -656(r30)                # 8-byte Folded Reload
	lui r5, 983040
	addli r3, r21, 32
	or r1, r8, r1
	l_gm2lm r1, r4, 0(r[6:7])
	or r1, r8, r5
	load.d r[5:6], -664(r30)                # 8-byte Folded Reload
	addli r4, r21, 40
	l_gm2lm r1, r3, 0(r[5:6])
	lui r1, 983040
	load.d r[6:7], -672(r30)                # 8-byte Folded Reload
	lui r5, 983040
	addli r3, r21, 48
	or r1, r8, r1
	l_gm2lm r1, r4, 0(r[6:7])
	or r1, r8, r5
	load.d r[5:6], -680(r30)                # 8-byte Folded Reload
	addli r4, r21, 56
	l_gm2lm r1, r3, 0(r[5:6])
	lui r1, 983040
	load.d r[6:7], -688(r30)                # 8-byte Folded Reload
	lui r5, 983040
	addli r3, r21, 64
	or r1, r8, r1
	l_gm2lm r1, r4, 0(r[6:7])
	or r1, r8, r5
	load.d r[5:6], -696(r30)                # 8-byte Folded Reload
	addli r4, r21, 72
	l_gm2lm r1, r3, 0(r[5:6])
	lui r1, 983040
	load.d r[6:7], -704(r30)                # 8-byte Folded Reload
	lui r5, 983040
	addli r3, r21, 80
	or r1, r8, r1
	l_gm2lm r1, r4, 0(r[6:7])
	addli r4, r20, 32
	or r1, r8, r5
	storeli.w r4, -516(r30)                 # 4-byte Folded Spill
	load.d r[4:5], -712(r30)                # 8-byte Folded Reload
	l_gm2lm r1, r3, 0(r[4:5])
	lui r1, 983040
	load.d r[5:6], -720(r30)                # 8-byte Folded Reload
	addli r3, r21, 88
	lui r4, 983040
	or r1, r8, r1
	l_gm2lm r1, r3, 0(r[5:6])
	addli r1, r20, 36
	addli r3, r20, 40
	storeli.w r1, -512(r30)                 # 4-byte Folded Spill
	or r1, r8, r4
	storeli.w r3, -508(r30)                 # 4-byte Folded Spill
	load.d r[3:4], 8(r30)
	l_gm2lm r1, r21, 0(r[3:4])
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	mfence { lm }
	loadli.w r1,  -388(r30)                 # 4-byte Folded Reload
	blt.s r25, r1, .LBB0_9
# %bb.8:                                # %.critedge44
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 62 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:62
	loadli.w r3,  -388(r30)                 # 4-byte Folded Reload
	load.d r[9:10], 16(r30)
	mod.s r1, r3, r28
	div.s r3, r3, r28
	.loc	1 41 43                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:43
	slli r1, r1, 13
	.loc	1 41 57                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:57
	slli r3, r3, 26
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	add.s r3, r1, r3
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r1, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[4:5], r3
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r6, r3, 1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r1
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[4:5], r[4:5], r24
	sext_int2long r[6:7], r6
	add.ul r[4:5], r[9:10], r[4:5]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r20, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[4:5], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r1, 983040
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r6, r3, 2
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r6
	add.ul r[4:5], r[9:10], r[4:5]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r1
	l_gm2lm r1, r17, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[6:7], r24
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 3
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r18, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 4
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	l_gm2lm r1, r15, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 5
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r16, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 6
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	l_gm2lm r1, r12, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 7
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -512(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r14, 0(r[4:5])
	lui r1, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r6, r3, 8
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r1
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r6
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r11, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[4:5], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r1, 983040
	loadli.w r7,  -516(r30)                 # 4-byte Folded Reload
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r6, r3, 9
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[4:5]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r1
	l_gm2lm r1, r7, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[4:5], r6
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 10
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r1
	sll.d r[4:5], r[4:5], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r1, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[4:5]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r1
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	ori r1, r3, 11
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r3, 983040
	loadli.w r8,  -508(r30)                 # 4-byte Folded Reload
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r3
	or r3, r26, r3
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[6:7], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r3, r19, 0(r[6:7])
.LBB0_9:                                # %.critedge54
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 62                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:62
	addli r1, r20, 64
	storeli.w r15, -580(r30)                # 4-byte Folded Spill
	storeli.w r14, -576(r30)                # 4-byte Folded Spill
	storeli.w r1, -564(r30)                 # 4-byte Folded Spill
	addli r1, r20, 68
	storeli.w r1, -556(r30)                 # 4-byte Folded Spill
	addli r1, r20, 72
	storeli.w r1, -560(r30)                 # 4-byte Folded Spill
	addli r1, r20, 76
	storeli.w r1, -552(r30)                 # 4-byte Folded Spill
	addli r1, r20, 80
	storeli.w r1, -548(r30)                 # 4-byte Folded Spill
	addli r1, r20, 84
	storeli.w r1, -544(r30)                 # 4-byte Folded Spill
	addli r1, r20, 88
	storeli.w r1, -540(r30)                 # 4-byte Folded Spill
	addli r1, r20, 92
	storeli.w r1, -536(r30)                 # 4-byte Folded Spill
	addli r1, r20, 96
	storeli.w r1, -532(r30)                 # 4-byte Folded Spill
	addli r1, r20, 100
	storeli.w r1, -528(r30)                 # 4-byte Folded Spill
	addli r1, r20, 104
	storeli.w r1, -520(r30)                 # 4-byte Folded Spill
	addli r1, r20, 108
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	storeli.w r1, -524(r30)                 # 4-byte Folded Spill
	loadli.w r1,  -392(r30)                 # 4-byte Folded Reload
	blt.s r25, r1, .LBB0_11
# %bb.10:                               # %.critedge56
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 62                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:62
	loadli.w r3,  -392(r30)                 # 4-byte Folded Reload
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r4, 983040
	load.d r[9:10], 16(r30)
	loadli.w r8,  -564(r30)                 # 4-byte Folded Reload
	mod.s r1, r3, r28
	div.s r3, r3, r28
	.loc	1 41 0                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:0
	slli r1, r1, 13
	slli r3, r3, 26
	add.s r5, r1, r3
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	add.s r3, r3, r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r4
	.loc	1 41 0                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:0
	sext_int2long r[4:5], r5
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r6, r3, 1
	.loc	1 41 0                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:0
	sll.d r[4:5], r[4:5], r24
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r6
	.loc	1 41 0                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:0
	add.ul r[4:5], r[9:10], r[4:5]
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 2
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -556(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 3
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -560(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 4
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -552(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 5
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -548(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -544(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 7
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -540(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 8
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -536(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 9
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -532(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 10
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r6, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[7:8], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r6
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[7:8], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -528(r30)                 # 4-byte Folded Reload
	l_gm2lm r1, r8, 0(r[4:5])
	.loc	1 41 48                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:48
	addli r1, r3, 11
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	lui r3, 983040
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[4:5], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  -520(r30)                 # 4-byte Folded Reload
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sext_int2long r[6:7], r1
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	or r1, r26, r3
	or r3, r26, r3
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	sll.d r[6:7], r[6:7], r24
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r1, r8, 0(r[4:5])
	loadli.w r1,  -524(r30)                 # 4-byte Folded Reload
	.loc	1 41 31                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:31
	add.ul r[6:7], r[9:10], r[6:7]
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	l_gm2lm r3, r1, 0(r[6:7])
.LBB0_11:                               # %.critedge66
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 62                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:62
	storeli.w r12, -572(r30)                # 4-byte Folded Spill
	.loc	1 39 49 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	mfence { lm }
	.loc	1 40 37                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[3:4], -256(r30)
	load.d r[5:6], -248(r30)
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r7,  -124(r30)
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r8,  -316(r30)
	.loc	1 53 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	loadli.w r9,  -388(r30)                 # 4-byte Folded Reload
	.loc	1 44 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:44:19
	long2float.rn r1, r[3:4]
	long2float.rn r3, r[5:6]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r5,  -380(r30)
	loadli.w r4,  -384(r30)
	.loc	1 43 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:43:18
	mul.f.rn r6, r4, r2
	mul.f.rn r5, r5, r2
	.loc	1 46 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:46:18
	sub.f.rn r1, r13, r1
	sub.f.rn r3, r13, r3
	.loc	1 48 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:48:18
	mul.f.rn r4, r3, r22
	mul.f.rn r1, r1, r22
	.loc	1 49 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:49:18
	add.f.rn r3, r6, r1
	add.f.rn r5, r5, r4
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r6,  -128(r30)
	.loc	1 50 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:50:19
	add.f.rn r15, r6, r3
	add.f.rn r3, r7, r5
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r7,  -320(r30)
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r5,  -64(r30)
	loadli.w r6,  -60(r30)
	storeli.w r15, -600(r30)                # 4-byte Folded Spill
	storeli.w r3, -604(r30)                 # 4-byte Folded Spill
	.loc	1 53 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	blt.s r9, r27, .LBB0_13
# %bb.12:                               # %.critedge66
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	lui r15, 1046528
	lui r3, 1046528
.LBB0_13:                               # %.critedge66
                                        #   in Loop: Header=BB0_3 Depth=1
	mul.f.rn r7, r7, r2
	mul.f.rn r8, r8, r2
	storeli.w r19, -596(r30)                # 4-byte Folded Spill
	storeli.w r18, -592(r30)                # 4-byte Folded Spill
	storeli.w r17, -588(r30)                # 4-byte Folded Spill
	storeli.w r16, -584(r30)                # 4-byte Folded Spill
	storeli.w r11, -568(r30)                # 4-byte Folded Spill
	add.f.rn r1, r7, r1
	add.f.rn r4, r8, r4
	add.f.rn r1, r1, r5
	add.f.rn r12, r4, r6
	storeli.w r1, -608(r30)                 # 4-byte Folded Spill
	addli r6, r1, 0
	.loc	1 53 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	loadli.w r1,  -392(r30)                 # 4-byte Folded Reload
	storeli.w r12, -612(r30)                # 4-byte Folded Spill
	blt.s r1, r27, .LBB0_15
# %bb.14:                               # %.critedge66
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 45                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	lui r6, 1046528
	lui r12, 1046528
.LBB0_15:                               # %.critedge66
                                        #   in Loop: Header=BB0_3 Depth=1
	addli r27, r21, 24
	addli r9, zero, 0
	addli r10, r23, 196
	addli r5, zero, 1
	addli r4, r27, 0
	j .LBB0_17
.LBB0_16:                               #   in Loop: Header=BB0_17 Depth=2
	addli r5, r5, 1
	addli r9, r9, 4
	addli r4, r4, 16
	addli r12, r11, 0
	addli r6, r23, 0
	addli r3, r19, 0
	addli r15, r17, 0
	addli r1, zero, 8
	beq r5, r1, .LBB0_65
.LBB0_17:                               #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 40 37 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[7:8], -8(r4)
	load.d r[24:25], 0(r4)
	.loc	1 44 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:44:19
	long2float.rn r1, r[7:8]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	add.s r7, r10, r9
	loadli.w r8,  -192(r7)
	loadli.w r19,  -128(r7)
	loadli.w r23,  -64(r7)
	.loc	1 43 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:43:18
	mul.f.rn r8, r8, r2
	.loc	1 46 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:46:18
	sub.f.rn r1, r13, r1
	.loc	1 48 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:48:18
	mul.f.rn r21, r1, r22
	.loc	1 49 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:49:18
	add.f.rn r1, r8, r21
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	add.s r8, r20, r9
	loadli.w r11,  4(r8)
	loadli.w r28,  68(r8)
	loadli.w r26,  132(r8)
	loadli.w r18,  196(r8)
	.loc	1 50 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:50:19
	add.f.rn r17, r11, r1
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r11,  0(r7)
	addli r1, r15, 0
.Ltmp1:
	.file	2 "/root/miniconda/envs/python310_torch29_cuda/lib/python3.10/site-packages/torch/_inductor/runtime" "triton_helpers.py"
	.loc	2 113 29                        # triton_helpers.py:113:29
	setlt.f r14, r17, r15
	bneq r14, zero, .LBB0_19
# %bb.18:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r1, r17, 0
.LBB0_19:                               #   in Loop: Header=BB0_17 Depth=2
	slli r7, r17, 9
	.loc	2 113 29                        # triton_helpers.py:113:29
	slli r8, r15, 9
.Ltmp2:
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	srli r14, r17, 23
.Ltmp3:
	.loc	2 113 29                        # triton_helpers.py:113:29
	srli r16, r15, 23
.Ltmp4:
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	seteq r7, r7, zero
.Ltmp5:
	.loc	2 113 29                        # triton_helpers.py:113:29
	seteq r8, r8, zero
.Ltmp6:
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	andi r14, r14, 255
.Ltmp7:
	.loc	2 113 29                        # triton_helpers.py:113:29
	andi r16, r16, 255
.Ltmp8:
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	setlti r14, r14, 255
.Ltmp9:
	.loc	2 113 29                        # triton_helpers.py:113:29
	setlti r16, r16, 255
.Ltmp10:
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	or r7, r14, r7
.Ltmp11:
	.loc	2 113 29                        # triton_helpers.py:113:29
	or r8, r16, r8
	and r7, r8, r7
	beq r7, zero, .LBB0_59
# %bb.20:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r7, r15, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r15, zero, .LBB0_60
.LBB0_21:                               #   in Loop: Header=BB0_17 Depth=2
	beq r17, zero, .LBB0_23
.LBB0_22:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r17, r7, 0
.LBB0_23:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r7, zero, r1
	setle.f r8, r1, zero
	and r7, r8, r7
	bneq r7, zero, .LBB0_25
.Ltmp12:
# %bb.24:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r17, r1, 0
.LBB0_25:                               #   in Loop: Header=BB0_17 Depth=2
	addli r1, zero, 6
	setlt.u r14, r5, r1
	loadli.w r1,  -388(r30)                 # 4-byte Folded Reload
	setlti r16, r1, 144
	and r1, r16, r14
	.loc	1 53 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	bneq r1, zero, .LBB0_27
# %bb.26:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r17, r15, 0
.LBB0_27:                               #   in Loop: Header=BB0_17 Depth=2
	long2float.rn r7, r[24:25]
	mul.f.rn r8, r19, r2
	addli r24, r3, 0
	sub.f.rn r7, r13, r7
	mul.f.rn r15, r7, r22
	add.f.rn r7, r8, r15
	add.f.rn r19, r28, r7
.Ltmp13:
	.loc	2 113 29 is_stmt 1              # triton_helpers.py:113:29
	setlt.f r7, r19, r3
	bneq r7, zero, .LBB0_29
# %bb.28:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r24, r19, 0
.LBB0_29:                               #   in Loop: Header=BB0_17 Depth=2
	slli r7, r19, 9
	.loc	2 113 29                        # triton_helpers.py:113:29
	slli r8, r3, 9
	srli r20, r19, 23
	srli r25, r3, 23
	seteq r7, r7, zero
	seteq r8, r8, zero
	andi r20, r20, 255
	andi r25, r25, 255
	setlti r20, r20, 255
	setlti r25, r25, 255
	or r7, r20, r7
	or r8, r25, r8
	and r7, r8, r7
	beq r7, zero, .LBB0_61
# %bb.30:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r7, r3, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r3, zero, .LBB0_62
.LBB0_31:                               #   in Loop: Header=BB0_17 Depth=2
	beq r19, zero, .LBB0_33
.LBB0_32:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r19, r7, 0
.LBB0_33:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r7, zero, r24
	setle.f r8, r24, zero
	and r7, r8, r7
	bneq r7, zero, .LBB0_35
.Ltmp14:
# %bb.34:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r19, r24, 0
.LBB0_35:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 53 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	bneq r1, zero, .LBB0_37
# %bb.36:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r19, r3, 0
.LBB0_37:                               #   in Loop: Header=BB0_17 Depth=2
	mul.f.rn r1, r23, r2
	add.f.rn r1, r1, r21
	add.f.rn r23, r1, r26
	addli r1, r6, 0
.Ltmp15:
	.loc	2 113 29 is_stmt 1              # triton_helpers.py:113:29
	setlt.f r3, r23, r6
	bneq r3, zero, .LBB0_39
# %bb.38:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r1, r23, 0
.LBB0_39:                               #   in Loop: Header=BB0_17 Depth=2
	slli r3, r23, 9
	.loc	2 113 29                        # triton_helpers.py:113:29
	slli r7, r6, 9
	srli r8, r23, 23
	srli r20, r6, 23
	seteq r3, r3, zero
	seteq r7, r7, zero
	andi r8, r8, 255
	andi r20, r20, 255
	setlti r8, r8, 255
	setlti r20, r20, 255
	or r3, r8, r3
	or r7, r20, r7
	and r3, r7, r3
	bneq r3, zero, .LBB0_41
# %bb.40:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	lui r1, 523264
.LBB0_41:                               #   in Loop: Header=BB0_17 Depth=2
	addli r3, r6, 0
	addli r20, r30, -128
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r6, zero, .LBB0_43
# %bb.42:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r3, r1, 0
.LBB0_43:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r23, zero, .LBB0_45
# %bb.44:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r23, r3, 0
.LBB0_45:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r3, zero, r1
	setle.f r7, r1, zero
	and r3, r7, r3
	bneq r3, zero, .LBB0_47
.Ltmp16:
# %bb.46:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r23, r1, 0
.LBB0_47:                               #   in Loop: Header=BB0_17 Depth=2
	loadli.w r1,  -392(r30)                 # 4-byte Folded Reload
	setlti r21, r1, 144
	and r1, r21, r14
	.loc	1 53 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	bneq r1, zero, .LBB0_49
# %bb.48:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r23, r6, 0
.LBB0_49:                               #   in Loop: Header=BB0_17 Depth=2
	mul.f.rn r3, r11, r2
	add.f.rn r3, r3, r15
	add.f.rn r11, r3, r18
	addli r3, r12, 0
.Ltmp17:
	.loc	2 113 29 is_stmt 1              # triton_helpers.py:113:29
	setlt.f r6, r11, r12
	bneq r6, zero, .LBB0_51
# %bb.50:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r3, r11, 0
.LBB0_51:                               #   in Loop: Header=BB0_17 Depth=2
	slli r6, r11, 9
	.loc	2 113 29                        # triton_helpers.py:113:29
	slli r7, r12, 9
	srli r8, r11, 23
	srli r14, r12, 23
	seteq r6, r6, zero
	seteq r7, r7, zero
	andi r8, r8, 255
	andi r14, r14, 255
	setlti r8, r8, 255
	setlti r14, r14, 255
	or r6, r8, r6
	or r7, r14, r7
	and r6, r7, r6
	beq r6, zero, .LBB0_63
# %bb.52:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r6, r12, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r12, zero, .LBB0_64
.LBB0_53:                               #   in Loop: Header=BB0_17 Depth=2
	beq r11, zero, .LBB0_55
.LBB0_54:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r11, r6, 0
.LBB0_55:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r6, zero, r3
	setle.f r7, r3, zero
	and r6, r7, r6
	bneq r6, zero, .LBB0_57
.Ltmp18:
# %bb.56:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r11, r3, 0
.LBB0_57:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 53 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:53:45
	bneq r1, zero, .LBB0_16
# %bb.58:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r11, r12, 0
	j .LBB0_16
.LBB0_59:                               #   in Loop: Header=BB0_17 Depth=2
	lui r1, 523264
	addli r7, r15, 0
.Ltmp19:
	.loc	2 113 29 is_stmt 1              # triton_helpers.py:113:29
	beq r15, zero, .LBB0_21
.LBB0_60:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r7, r1, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r17, zero, .LBB0_22
	j .LBB0_23
.LBB0_61:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	lui r24, 523264
	addli r7, r3, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r3, zero, .LBB0_31
.LBB0_62:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r7, r24, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r19, zero, .LBB0_32
	j .LBB0_33
.LBB0_63:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	lui r3, 523264
	addli r6, r12, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r12, zero, .LBB0_53
.LBB0_64:                               #   in Loop: Header=BB0_17 Depth=2
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r6, r3, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r11, zero, .LBB0_54
	j .LBB0_55
.LBB0_65:                               #   in Loop: Header=BB0_3 Depth=1
	setlt.f r3, r19, r17
	addli r1, r17, 0
	bneq r3, zero, .LBB0_67
# %bb.66:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r1, r19, 0
.LBB0_67:                               #   in Loop: Header=BB0_3 Depth=1
	slli r3, r19, 9
	slli r4, r17, 9
	srli r5, r19, 23
	srli r6, r17, 23
	seteq r3, r3, zero
	seteq r4, r4, zero
	andi r5, r5, 255
	andi r6, r6, 255
	setlti r5, r5, 255
	setlti r6, r6, 255
	or r3, r5, r3
	or r4, r6, r4
	and r3, r4, r3
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r3, zero, .LBB0_83
# %bb.68:                               #   in Loop: Header=BB0_3 Depth=1
	bneq r17, zero, .LBB0_84
.LBB0_69:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r7, zero, 144
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r19, zero, .LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r19, r17, 0
.LBB0_71:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r3, zero, r1
	setle.f r4, r1, zero
	and r3, r4, r3
	bneq r3, zero, .LBB0_73
# %bb.72:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r19, r1, 0
.LBB0_73:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 113 29                        # triton_helpers.py:113:29
	setlt.f r3, r11, r23
	addli r1, r23, 0
	bneq r3, zero, .LBB0_75
# %bb.74:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r1, r11, 0
.LBB0_75:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 113 29                        # triton_helpers.py:113:29
	slli r3, r11, 9
	slli r4, r23, 9
	srli r5, r11, 23
	srli r6, r23, 23
	seteq r3, r3, zero
	seteq r4, r4, zero
	andi r5, r5, 255
	andi r6, r6, 255
	setlti r5, r5, 255
	setlti r6, r6, 255
	or r3, r5, r3
	or r4, r6, r4
	and r3, r4, r3
	beq r3, zero, .LBB0_85
# %bb.76:                               #   in Loop: Header=BB0_3 Depth=1
	bneq r23, zero, .LBB0_86
.LBB0_77:                               #   in Loop: Header=BB0_3 Depth=1
	beq r11, zero, .LBB0_79
.LBB0_78:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r11, r23, 0
.LBB0_79:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 113 29                        # triton_helpers.py:113:29
	setle.f r3, zero, r1
	setle.f r4, r1, zero
	and r3, r4, r3
	bneq r3, zero, .LBB0_81
.Ltmp20:
# %bb.80:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r11, r1, 0
.LBB0_81:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 58 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	loadli.w r1,  -388(r30)                 # 4-byte Folded Reload
	blt.s r1, r7, .LBB0_87
# %bb.82:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r3, zero, 0
	addli r4, zero, 0
	j .LBB0_88
.LBB0_83:                               #   in Loop: Header=BB0_3 Depth=1
	lui r1, 523264
.Ltmp21:
	.loc	2 113 29 is_stmt 1              # triton_helpers.py:113:29
	beq r17, zero, .LBB0_69
.LBB0_84:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29 is_stmt 0                # triton_helpers.py:0:29
	addli r17, r1, 0
	addli r7, zero, 144
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r19, zero, .LBB0_70
	j .LBB0_71
.LBB0_85:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	lui r1, 523264
	.loc	2 113 29                        # triton_helpers.py:113:29
	beq r23, zero, .LBB0_77
.LBB0_86:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	2 0 29                          # triton_helpers.py:0:29
	addli r23, r1, 0
	.loc	2 113 29                        # triton_helpers.py:113:29
	bneq r11, zero, .LBB0_78
	j .LBB0_79
.Ltmp22:
.LBB0_87:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	loadli.w r1,  -600(r30)                 # 4-byte Folded Reload
	loadli.w r3,  -604(r30)                 # 4-byte Folded Reload
	sub.f.rn r4, r3, r19
	sub.f.rn r1, r1, r19
	exp.f.rn r3, r1
	exp.f.rn r4, r4
.LBB0_88:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 58 45 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	loadli.w r1,  -392(r30)                 # 4-byte Folded Reload
	blt.s r1, r7, .LBB0_90
# %bb.89:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r5, zero, 0
	addli r6, zero, 0
	j .LBB0_91
.LBB0_90:                               #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -608(r30)                 # 4-byte Folded Reload
	loadli.w r5,  -612(r30)                 # 4-byte Folded Reload
	sub.f.rn r6, r5, r11
	sub.f.rn r1, r1, r11
	exp.f.rn r5, r1
	exp.f.rn r6, r6
.LBB0_91:                               #   in Loop: Header=BB0_3 Depth=1
	addli r1, r30, -384
	addli r10, zero, 1
	addli r12, zero, 0
	addli r9, r1, 196
	j .LBB0_94
.LBB0_92:                               #   in Loop: Header=BB0_94 Depth=2
	addli r1, zero, 0
.LBB0_93:                               #   in Loop: Header=BB0_94 Depth=2
.Ltmp23:
	.file	3 "/data2/zhaoweiming/f06-all-models-20261119/validation/resume-v64-c7011af2ad01e236/runtime/triton/language" "standard.py"
	.loc	3 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r6, r6, r1
	add.f.rn r3, r3, r15
	add.f.rn r4, r4, r25
	add.f.rn r5, r5, r7
	addli r10, r10, 1
	addli r12, r12, 4
	addli r27, r27, 16
	addli r1, zero, 8
	beq r10, r1, .LBB0_104
.Ltmp24:
.LBB0_94:                               #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 40 37                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[7:8], -8(r27)
	.loc	1 32 25                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:32:25
	addli r1, zero, 6
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	add.s r28, r20, r12
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	add.s r15, r9, r12
	.loc	1 32 25                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:32:25
	setlt.u r17, r10, r1
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r26,  -128(r15)
	loadli.w r18,  -64(r15)
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r20,  68(r28)
	loadli.w r24,  132(r28)
	.loc	1 44 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:44:19
	long2float.rn r1, r[7:8]
	.loc	1 40 37                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[7:8], 0(r27)
	.loc	1 39 59                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:59
	and r25, r16, r17
	.loc	1 46 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:46:18
	sub.f.rn r14, r13, r1
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r1,  0(r15)
	.loc	1 48 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:48:18
	mul.f.rn r23, r14, r22
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r14,  196(r28)
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	bneq r25, zero, .LBB0_96
# %bb.95:                               #   in Loop: Header=BB0_94 Depth=2
	.loc	1 0 45 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r15, zero, 0
	j .LBB0_97
.LBB0_96:                               #   in Loop: Header=BB0_94 Depth=2
	loadli.w r15,  -192(r15)
	loadli.w r28,  4(r28)
	mul.f.rn r15, r15, r2
	add.f.rn r15, r15, r23
	add.f.rn r15, r28, r15
	sub.f.rn r15, r15, r19
	exp.f.rn r15, r15
.LBB0_97:                               #   in Loop: Header=BB0_94 Depth=2
	long2float.rn r7, r[7:8]
	sub.f.rn r7, r13, r7
	mul.f.rn r28, r7, r22
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	bneq r25, zero, .LBB0_99
# %bb.98:                               #   in Loop: Header=BB0_94 Depth=2
	.loc	1 0 45                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r25, zero, 0
	j .LBB0_100
.LBB0_99:                               #   in Loop: Header=BB0_94 Depth=2
	mul.f.rn r7, r26, r2
	add.f.rn r7, r7, r28
	add.f.rn r7, r20, r7
	sub.f.rn r7, r7, r19
	exp.f.rn r25, r7
.LBB0_100:                              #   in Loop: Header=BB0_94 Depth=2
	addli r20, r30, -128
	and r8, r21, r17
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	bneq r8, zero, .LBB0_102
# %bb.101:                              #   in Loop: Header=BB0_94 Depth=2
	.loc	1 0 45                          # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:45
	addli r7, zero, 0
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	beq r8, zero, .LBB0_92
	j .LBB0_103
.LBB0_102:                              #   in Loop: Header=BB0_94 Depth=2
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	mul.f.rn r7, r18, r2
	add.f.rn r7, r7, r23
	add.f.rn r7, r7, r24
	sub.f.rn r7, r7, r11
	exp.f.rn r7, r7
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	beq r8, zero, .LBB0_92
.LBB0_103:                              #   in Loop: Header=BB0_94 Depth=2
	.loc	1 0 0                           # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:0
	mul.f.rn r1, r1, r2
	add.f.rn r1, r1, r28
	add.f.rn r1, r1, r14
	sub.f.rn r1, r1, r11
	exp.f.rn r1, r1
	.loc	1 58 45                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:58:45
	j .LBB0_93
.LBB0_104:                              #   in Loop: Header=BB0_3 Depth=1
.Ltmp25:
	.loc	3 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r3, r3, r4
	add.f.rn r4, r5, r6
	addli r23, r30, -384
	addli r21, r30, -256
	addli r9, zero, 0
	addli r18, zero, 32
.Ltmp26:
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	addli r5, r23, 192
	addli r6, r21, 8
.LBB0_105:                              #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 40 37                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:40:37
	load.d r[7:8], -8(r6)
	load.d r[14:15], 0(r6)
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	add.s r10, r23, r9
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	add.s r12, r20, r9
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	addli r6, r6, 16
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r10,  0(r10)
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r16,  0(r12)
	loadli.w r17,  64(r12)
	.loc	1 44 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:44:19
	long2float.rn r1, r[7:8]
	long2float.rn r7, r[14:15]
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	add.s r8, r5, r9
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	addli r9, r9, 4
	.loc	1 39 49                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:49
	loadli.w r14,  -128(r8)
	loadli.w r15,  -64(r8)
	loadli.w r8,  0(r8)
	.loc	1 43 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:43:18
	mul.f.rn r10, r10, r2
	mul.f.rn r14, r14, r2
	mul.f.rn r15, r15, r2
	mul.f.rn r8, r8, r2
	.loc	1 46 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:46:18
	sub.f.rn r1, r13, r1
	sub.f.rn r7, r13, r7
	.loc	1 48 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:48:18
	mul.f.rn r1, r1, r22
	mul.f.rn r7, r7, r22
	.loc	1 49 18                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:49:18
	add.f.rn r10, r10, r1
	add.f.rn r14, r14, r7
	add.f.rn r1, r15, r1
	add.f.rn r7, r8, r7
	.loc	1 41 62                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:41:62
	loadli.w r8,  128(r12)
	loadli.w r15,  192(r12)
	.loc	1 50 19                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:50:19
	add.f.rn r1, r1, r8
	add.f.rn r7, r7, r15
	add.f.rn r10, r16, r10
	add.f.rn r14, r17, r14
	.loc	1 55 20                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:55:20
	sub.f.rn r8, r10, r19
	sub.f.rn r10, r14, r19
	sub.f.rn r1, r1, r11
	sub.f.rn r7, r7, r11
	.loc	1 56 26                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:56:26
	exp.f.rn r8, r8
	exp.f.rn r10, r10
	exp.f.rn r1, r1
	exp.f.rn r7, r7
	.loc	1 62 21                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:62:21
	div.f.rn r8, r8, r3
	div.f.rn r10, r10, r3
	div.f.rn r1, r1, r4
	div.f.rn r7, r7, r4
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	storeli.w r8, 0(r12)
	storeli.w r10, 64(r12)
	storeli.w r1, 128(r12)
	storeli.w r7, 192(r12)
	mfence { lm }
	bneq r9, r18, .LBB0_105
# %bb.106:                              #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 50 is_stmt 0                # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:0:50
	load.d r[17:18], 0(r30)
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r1,  -388(r30)                 # 4-byte Folded Reload
	addli r24, zero, 2
	addli r25, zero, 143
	addli r26, zero, 4
	addli r27, zero, 144
	blt.s r25, r1, .LBB0_108
# %bb.107:                              # %.critedge68
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r1, 983040
	load.d r[4:5], -464(r30)                # 8-byte Folded Reload
	loadli.w r6,  -588(r30)                 # 4-byte Folded Reload
	lui r3, 983040
	loadli.w r8,  -412(r30)                 # 4-byte Folded Reload
	loadli.w r7,  -568(r30)                 # 4-byte Folded Reload
	or r1, r26, r1
	or r3, r26, r3
	s_lm2gm r1, r6, 0(r[4:5])
	load.d r[4:5], -472(r30)                # 8-byte Folded Reload
	loadli.w r1,  -592(r30)                 # 4-byte Folded Reload
	loadli.w r6,  -580(r30)                 # 4-byte Folded Reload
	s_lm2gm r3, r1, 0(r[4:5])
	lui r1, 983040
	load.d r[4:5], -448(r30)                # 8-byte Folded Reload
	lui r3, 983040
	or r1, r26, r1
	or r3, r26, r3
	s_lm2gm r1, r6, 0(r[4:5])
	load.d r[4:5], -456(r30)                # 8-byte Folded Reload
	loadli.w r1,  -584(r30)                 # 4-byte Folded Reload
	loadli.w r6,  -572(r30)                 # 4-byte Folded Reload
	s_lm2gm r3, r1, 0(r[4:5])
	lui r1, 983040
	load.d r[4:5], -432(r30)                # 8-byte Folded Reload
	lui r3, 983040
	or r1, r26, r1
	or r3, r26, r3
	s_lm2gm r1, r6, 0(r[4:5])
	load.d r[4:5], -440(r30)                # 8-byte Folded Reload
	loadli.w r1,  -576(r30)                 # 4-byte Folded Reload
	s_lm2gm r3, r1, 0(r[4:5])
	.loc	1 39 41 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 8
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r3, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[4:5], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r3
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[3:4], r[4:5], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	load.d r[5:6], -424(r30)                # 8-byte Folded Reload
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[3:4]
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	s_lm2gm r1, r7, 0(r[5:6])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 9
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -516(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	lui r1, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 39 41 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r5, r8, 10
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -512(r30)                 # 4-byte Folded Reload
	or r1, r26, r1
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[5:6], r5
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[3:4], r[5:6], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r1, 983040
	loadli.w r6,  -508(r30)                 # 4-byte Folded Reload
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r5, r8, 11
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[3:4]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r1
	s_lm2gm r1, r6, 0(r[3:4])
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[3:4], r5
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	loadli.w r6,  -596(r30)                 # 4-byte Folded Reload
	lui r1, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[3:4], r[3:4], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r5, r26, r5
	or r1, r26, r1
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[3:4]
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	s_lm2gm r5, r6, 0(r[3:4])
	load.d r[3:4], -408(r30)                # 8-byte Folded Reload
	s_lm2gm r1, r20, 0(r[3:4])
.LBB0_108:                              # %.critedge78
                                        #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -392(r30)                 # 4-byte Folded Reload
	addli r28, zero, 12
	blt.s r25, r1, .LBB0_2
# %bb.109:                              # %.critedge80
                                        #   in Loop: Header=BB0_3 Depth=1
	lui r1, 983040
	load.d r[3:4], -504(r30)                # 8-byte Folded Reload
	loadli.w r5,  -564(r30)                 # 4-byte Folded Reload
	loadli.w r6,  -556(r30)                 # 4-byte Folded Reload
	loadli.w r8,  -416(r30)                 # 4-byte Folded Reload
	loadli.w r7,  -552(r30)                 # 4-byte Folded Reload
	or r1, r26, r1
	s_lm2gm r1, r5, 0(r[3:4])
	lui r1, 983040
	load.d r[4:5], -488(r30)                # 8-byte Folded Reload
	lui r3, 983040
	or r1, r26, r1
	or r3, r26, r3
	s_lm2gm r1, r6, 0(r[4:5])
	load.d r[4:5], -496(r30)                # 8-byte Folded Reload
	loadli.w r1,  -560(r30)                 # 4-byte Folded Reload
	s_lm2gm r3, r1, 0(r[4:5])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 4
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r3, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[4:5], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r3
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[3:4], r[4:5], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	load.d r[5:6], -480(r30)                # 8-byte Folded Reload
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[3:4]
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	s_lm2gm r1, r7, 0(r[5:6])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 5
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -548(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 6
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -544(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 7
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -540(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 8
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -536(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 9
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -532(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 10
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	loadli.w r7,  -528(r30)                 # 4-byte Folded Reload
	s_lm2gm r1, r7, 0(r[3:4])
	.loc	1 39 41                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:41
	addli r1, r8, 11
	.loc	1 39 34 is_stmt 0               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[3:4], r[17:18], r[5:6]
	.loc	1 63 50 is_stmt 1               # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r5, 983040
	loadli.w r8,  -520(r30)                 # 4-byte Folded Reload
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sext_int2long r[6:7], r1
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r1, r26, r5
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	sll.d r[5:6], r[6:7], r24
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	lui r7, 983040
	s_lm2gm r1, r8, 0(r[3:4])
	loadli.w r1,  -524(r30)                 # 4-byte Folded Reload
	.loc	1 39 34                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:39:34
	add.ul r[5:6], r[17:18], r[5:6]
	.loc	1 63 50                         # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:50
	or r7, r26, r7
	s_lm2gm r7, r1, 0(r[5:6])
	j .LBB0_2
.LBB0_110:                              # %._crit_edge
	.loc	1 63 4 epilogue_begin is_stmt 0 # cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py:63:4
	addli sp, sp, 720
	mfence { lm, sm, gm }
	exit
.Ltmp27:
.Lfunc_end0:
	.size	triton_unk__1, .Lfunc_end0-triton_unk__1
	.cfi_endproc
                                        # -- End function
	.type	XPU_KERNEL_PARAM_SIZE_triton_unk__1,@object # @XPU_KERNEL_PARAM_SIZE_triton_unk__1
	.section	.XPU.KERNEL_PARAM_SIZE.triton_unk__1,"a",@progbits
	.globl	XPU_KERNEL_PARAM_SIZE_triton_unk__1
	.p2align	2, 0x0
XPU_KERNEL_PARAM_SIZE_triton_unk__1:
	.long	44                              # 0x2c
	.size	XPU_KERNEL_PARAM_SIZE_triton_unk__1, 4

	.type	XPU_KERNEL_STACK_SIZE_triton_unk__1,@object # @XPU_KERNEL_STACK_SIZE_triton_unk__1
	.section	.XPU.KERNEL_STACK_SIZE.triton_unk__1,"a",@progbits
	.globl	XPU_KERNEL_STACK_SIZE_triton_unk__1
	.p2align	2, 0x0
XPU_KERNEL_STACK_SIZE_triton_unk__1:
	.long	784                             # 0x310
	.size	XPU_KERNEL_STACK_SIZE_triton_unk__1, 4

	.type	XPU_KERNEL_DYNAMIC_LM_triton_unk__1,@object # @XPU_KERNEL_DYNAMIC_LM_triton_unk__1
	.section	.XPU.KERNEL_DYNAMIC_LM.triton_unk__1,"a",@progbits
	.globl	XPU_KERNEL_DYNAMIC_LM_triton_unk__1
	.p2align	2, 0x0
XPU_KERNEL_DYNAMIC_LM_triton_unk__1:
	.long	0                               # 0x0
	.size	XPU_KERNEL_DYNAMIC_LM_triton_unk__1, 4

	.section	.debug_abbrev,"",@progbits
	.byte	1                               # Abbreviation Code
	.byte	17                              # DW_TAG_compile_unit
	.byte	1                               # DW_CHILDREN_yes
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
	.byte	2                               # Abbreviation Code
	.byte	46                              # DW_TAG_subprogram
	.byte	0                               # DW_CHILDREN_no
	.byte	3                               # DW_AT_name
	.byte	14                              # DW_FORM_strp
	.byte	32                              # DW_AT_inline
	.byte	11                              # DW_FORM_data1
	.byte	0                               # EOM(1)
	.byte	0                               # EOM(2)
	.byte	3                               # Abbreviation Code
	.byte	46                              # DW_TAG_subprogram
	.byte	1                               # DW_CHILDREN_yes
	.byte	17                              # DW_AT_low_pc
	.byte	1                               # DW_FORM_addr
	.byte	18                              # DW_AT_high_pc
	.byte	6                               # DW_FORM_data4
	.byte	49                              # DW_AT_abstract_origin
	.byte	19                              # DW_FORM_ref4
	.byte	0                               # EOM(1)
	.byte	0                               # EOM(2)
	.byte	4                               # Abbreviation Code
	.byte	29                              # DW_TAG_inlined_subroutine
	.byte	1                               # DW_CHILDREN_yes
	.byte	49                              # DW_AT_abstract_origin
	.byte	19                              # DW_FORM_ref4
	.byte	85                              # DW_AT_ranges
	.byte	23                              # DW_FORM_sec_offset
	.byte	88                              # DW_AT_call_file
	.byte	11                              # DW_FORM_data1
	.byte	89                              # DW_AT_call_line
	.byte	11                              # DW_FORM_data1
	.byte	87                              # DW_AT_call_column
	.byte	11                              # DW_FORM_data1
	.byte	0                               # EOM(1)
	.byte	0                               # EOM(2)
	.byte	5                               # Abbreviation Code
	.byte	29                              # DW_TAG_inlined_subroutine
	.byte	0                               # DW_CHILDREN_no
	.byte	49                              # DW_AT_abstract_origin
	.byte	19                              # DW_FORM_ref4
	.byte	85                              # DW_AT_ranges
	.byte	23                              # DW_FORM_sec_offset
	.byte	88                              # DW_AT_call_file
	.byte	11                              # DW_FORM_data1
	.byte	89                              # DW_AT_call_line
	.byte	11                              # DW_FORM_data1
	.byte	87                              # DW_AT_call_column
	.byte	11                              # DW_FORM_data1
	.byte	0                               # EOM(1)
	.byte	0                               # EOM(2)
	.byte	6                               # Abbreviation Code
	.byte	29                              # DW_TAG_inlined_subroutine
	.byte	0                               # DW_CHILDREN_no
	.byte	49                              # DW_AT_abstract_origin
	.byte	19                              # DW_FORM_ref4
	.byte	85                              # DW_AT_ranges
	.byte	23                              # DW_FORM_sec_offset
	.byte	88                              # DW_AT_call_file
	.byte	11                              # DW_FORM_data1
	.byte	89                              # DW_AT_call_line
	.byte	5                               # DW_FORM_data2
	.byte	87                              # DW_AT_call_column
	.byte	11                              # DW_FORM_data1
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
	.byte	1                               # Abbrev [1] 0xb:0x63 DW_TAG_compile_unit
	.long	.Linfo_string0                  # DW_AT_producer
	.short	2                               # DW_AT_language
	.long	.Linfo_string1                  # DW_AT_name
	.long	.Lline_table_start0             # DW_AT_stmt_list
	.long	.Linfo_string2                  # DW_AT_comp_dir
	.long	.Lfunc_begin0                   # DW_AT_low_pc
	.long	.Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
	.byte	2                               # Abbrev [2] 0x26:0x6 DW_TAG_subprogram
	.long	.Linfo_string3                  # DW_AT_name
	.byte	1                               # DW_AT_inline
	.byte	3                               # Abbrev [3] 0x2c:0x41 DW_TAG_subprogram
	.long	.Lfunc_begin0                   # DW_AT_low_pc
	.long	.Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
	.long	38                              # DW_AT_abstract_origin
	.byte	4                               # Abbrev [4] 0x39:0x19 DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges0                 # DW_AT_ranges
	.byte	1                               # DW_AT_call_file
	.byte	54                              # DW_AT_call_line
	.byte	39                              # DW_AT_call_column
	.byte	5                               # Abbrev [5] 0x45:0xc DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges1                 # DW_AT_ranges
	.byte	2                               # DW_AT_call_file
	.byte	123                             # DW_AT_call_line
	.byte	29                              # DW_AT_call_column
	.byte	0                               # End Of Children Mark
	.byte	4                               # Abbrev [4] 0x52:0x1a DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges2                 # DW_AT_ranges
	.byte	1                               # DW_AT_call_file
	.byte	59                              # DW_AT_call_line
	.byte	26                              # DW_AT_call_column
	.byte	6                               # Abbrev [6] 0x5e:0xd DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges3                 # DW_AT_ranges
	.byte	3                               # DW_AT_call_file
	.short	296                             # DW_AT_call_line
	.byte	36                              # DW_AT_call_column
	.byte	0                               # End Of Children Mark
	.byte	0                               # End Of Children Mark
	.byte	0                               # End Of Children Mark
.Ldebug_info_end0:
	.section	.debug_ranges,"",@progbits
.Ldebug_ranges0:
	.long	.Ltmp1-.Lfunc_begin0
	.long	.Ltmp2-.Lfunc_begin0
	.long	.Ltmp3-.Lfunc_begin0
	.long	.Ltmp4-.Lfunc_begin0
	.long	.Ltmp5-.Lfunc_begin0
	.long	.Ltmp6-.Lfunc_begin0
	.long	.Ltmp7-.Lfunc_begin0
	.long	.Ltmp8-.Lfunc_begin0
	.long	.Ltmp9-.Lfunc_begin0
	.long	.Ltmp10-.Lfunc_begin0
	.long	.Ltmp11-.Lfunc_begin0
	.long	.Ltmp12-.Lfunc_begin0
	.long	.Ltmp13-.Lfunc_begin0
	.long	.Ltmp14-.Lfunc_begin0
	.long	.Ltmp15-.Lfunc_begin0
	.long	.Ltmp16-.Lfunc_begin0
	.long	.Ltmp17-.Lfunc_begin0
	.long	.Ltmp18-.Lfunc_begin0
	.long	.Ltmp19-.Lfunc_begin0
	.long	.Ltmp20-.Lfunc_begin0
	.long	.Ltmp21-.Lfunc_begin0
	.long	.Ltmp22-.Lfunc_begin0
	.long	0
	.long	0
.Ldebug_ranges1:
	.long	.Ltmp1-.Lfunc_begin0
	.long	.Ltmp2-.Lfunc_begin0
	.long	.Ltmp3-.Lfunc_begin0
	.long	.Ltmp4-.Lfunc_begin0
	.long	.Ltmp5-.Lfunc_begin0
	.long	.Ltmp6-.Lfunc_begin0
	.long	.Ltmp7-.Lfunc_begin0
	.long	.Ltmp8-.Lfunc_begin0
	.long	.Ltmp9-.Lfunc_begin0
	.long	.Ltmp10-.Lfunc_begin0
	.long	.Ltmp11-.Lfunc_begin0
	.long	.Ltmp12-.Lfunc_begin0
	.long	.Ltmp13-.Lfunc_begin0
	.long	.Ltmp14-.Lfunc_begin0
	.long	.Ltmp15-.Lfunc_begin0
	.long	.Ltmp16-.Lfunc_begin0
	.long	.Ltmp17-.Lfunc_begin0
	.long	.Ltmp18-.Lfunc_begin0
	.long	.Ltmp19-.Lfunc_begin0
	.long	.Ltmp20-.Lfunc_begin0
	.long	.Ltmp21-.Lfunc_begin0
	.long	.Ltmp22-.Lfunc_begin0
	.long	0
	.long	0
.Ldebug_ranges2:
	.long	.Ltmp23-.Lfunc_begin0
	.long	.Ltmp24-.Lfunc_begin0
	.long	.Ltmp25-.Lfunc_begin0
	.long	.Ltmp26-.Lfunc_begin0
	.long	0
	.long	0
.Ldebug_ranges3:
	.long	.Ltmp23-.Lfunc_begin0
	.long	.Ltmp24-.Lfunc_begin0
	.long	.Ltmp25-.Lfunc_begin0
	.long	.Ltmp26-.Lfunc_begin0
	.long	0
	.long	0
	.section	.debug_str,"MS",@progbits,1
.Linfo_string0:
.asciz	"triton"                        # string offset=0
.Linfo_string1:
.asciz	"cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py" # string offset=7
.Linfo_string2:
.asciz	"/data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798104225719888009/torchinductor_cache_dir/we" # string offset=63
.Linfo_string3:
.asciz	"triton_unk__1"                 # string offset=187
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
