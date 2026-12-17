	.text
	.file	"LLVMDialectModule"
	.section	.text._row_softmax,"ax",@progbits
	.globl	_row_softmax                    # -- Begin function _row_softmax
	.type	_row_softmax,@function
_row_softmax:                           # @_row_softmax
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/M124checked" "test_row_window.py"
	.loc	1 13 0                          # test_row_window.py:13:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -256
	addli r30, sp, 192
	load_param_i r5, 0
	loadli.w r3,  12(r30)
	loadli.w r1,  8(r30)
	loadli.w r4,  16(r30)
	mul.s r1, r3, r1
	mul.s r6, r1, r4
	ble.s r6, r5, .LBB0_26
# %bb.1:                                # %.lr.ph
	core_id r1
	load.d r[7:8], 0(r30)
	load_param_i r10, 1
	addli r27, r30, -128
	addli r11, zero, 143
	addli r12, zero, 128
	addli r14, zero, 1
	addli r15, zero, 56
	storeli.w r6, -172(r30)                 # 4-byte Folded Spill
	slli r9, r1, 1
	storeli.w r10, -180(r30)                # 4-byte Folded Spill
	ori r1, r9, 1
	storeli.w r9, -176(r30)                 # 4-byte Folded Spill
	storeli.w r1, -184(r30)                 # 4-byte Folded Spill
	lui r1, 15
	ori r26, r1, 3072
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	add.s r5, r5, r10
	blt.s r5, r6, .LBB0_3
	j .LBB0_26
.LBB0_3:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #     Child Loop BB0_7 Depth 2
                                        #     Child Loop BB0_14 Depth 2
                                        #     Child Loop BB0_24 Depth 2
	div.s r1, r5, r4
	div.s r1, r1, r3
.Ltmp0:
	.loc	1 14 29 prologue_end            # test_row_window.py:14:29
	slli r2, r1, 7
	.loc	1 14 37 is_stmt 0               # test_row_window.py:14:37
	add.s r1, r2, r9
	blt.s r11, r1, .LBB0_2
# %bb.4:                                # %.preheader.preheader
                                        #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 37                          # test_row_window.py:0:37
	loadli.w r3,  -184(r30)                 # 4-byte Folded Reload
	addli r6, r27, 64
	storeli.w r5, -132(r30)                 # 4-byte Folded Spill
	add.s r4, r2, r3
	addli r2, zero, 0
.LBB0_5:                                # %.preheader
                                        #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 18 29 is_stmt 1               # test_row_window.py:18:29
	add.s r3, r27, r2
	addli r2, r2, 4
	store.h r26, 0(r3)
	store.h r26, 2(r3)
	mfence { lm }
	bneq r2, r12, .LBB0_5
# %bb.6:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 29 is_stmt 0                # test_row_window.py:0:29
	addli r2, zero, 28
	storeli.w r4, -152(r30)                 # 4-byte Folded Spill
	storeli.w r6, -136(r30)                 # 4-byte Folded Spill
	addli r28, zero, 0
	.loc	1 17 20 is_stmt 1               # test_row_window.py:17:20
	mul.s r3, r1, r2
	mul.s r1, r4, r2
	storeli.w r3, -148(r30)                 # 4-byte Folded Spill
	.loc	1 18 20                         # test_row_window.py:18:20
	sext_int2long r[2:3], r3
	sext_int2long r[4:5], r1
	sll.d r[1:2], r[2:3], r14
	sll.d r[3:4], r[4:5], r14
	add.ul r[9:10], r[7:8], r[1:2]
	add.ul r[1:2], r[7:8], r[3:4]
	.loc	1 18 29 is_stmt 0               # test_row_window.py:18:29
	lui r3, 983040
	lui r4, 983040
	or r3, r15, r3
	or r4, r15, r4
	store.d r[9:10], -144(r30)              # 8-byte Folded Spill
	l_gm2lm r3, r27, 0(r[9:10])
	l_gm2lm r4, r6, 0(r[1:2])
	mfence { lm }
	load.hu r1, -128(r30)
	load.hu r2, -126(r30)
	load.hu r3, -64(r30)
	load.hu r4, -62(r30)
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r22, r1
	hfloat2float.rn r19, r2
	hfloat2float.rn r20, r3
	hfloat2float.rn r21, r4
	storeli.w r21, -168(r30)                # 4-byte Folded Spill
	storeli.w r20, -164(r30)                # 4-byte Folded Spill
	storeli.w r19, -160(r30)                # 4-byte Folded Spill
	storeli.w r22, -156(r30)                # 4-byte Folded Spill
.LBB0_7:                                #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 18 29                         # test_row_window.py:18:29
	add.s r1, r27, r28
	load.hu r2, 4(r1)
	load.hu r4, 6(r1)
	load.hu r5, 68(r1)
	load.hu r1, 70(r1)
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r3, r2
.Ltmp1:
	.file	2 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/builds/M124checked/site/triton/language" "standard.py"
	.loc	2 170 27 is_stmt 1              # standard.py:170:27
	addli r2, r22, 0
.Ltmp2:
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r23, r4
	hfloat2float.rn r24, r5
	hfloat2float.rn r25, r1
.Ltmp3:
	.loc	2 170 27                        # standard.py:170:27
	jal fmaxf
	addli r22, r2, 0
	addli r3, r23, 0
	addli r2, r19, 0
	addli r23, zero, 60
	jal fmaxf
	addli r19, r2, 0
	addli r2, r20, 0
	addli r3, r24, 0
	jal fmaxf
	addli r20, r2, 0
	addli r2, r21, 0
	addli r3, r25, 0
	jal fmaxf
.Ltmp4:
	.loc	2 191 40                        # standard.py:191:40
	addli r28, r28, 4
.Ltmp5:
	.loc	2 170 27                        # standard.py:170:27
	addli r21, r2, 0
.Ltmp6:
	.loc	2 191 40                        # standard.py:191:40
	bneq r28, r23, .LBB0_7
# %bb.8:                                #   in Loop: Header=BB0_3 Depth=1
.Ltmp7:
	.loc	2 170 27                        # standard.py:170:27
	addli r2, r22, 0
	addli r3, r19, 0
	jal fmaxf
	addli r19, r2, 0
	addli r2, r20, 0
	addli r3, r21, 0
	jal fmaxf
	loadli.w r18,  -152(r30)                # 4-byte Folded Reload
.Ltmp8:
	.loc	1 21 38                         # test_row_window.py:21:38
	addli r1, zero, 144
	blt.s r18, r1, .LBB0_10
# %bb.9:                                #   in Loop: Header=BB0_3 Depth=1
	.loc	1 0 38 is_stmt 0                # test_row_window.py:0:38
	addli r1, zero, 0
	addli r3, zero, 0
	j .LBB0_11
.LBB0_10:                               #   in Loop: Header=BB0_3 Depth=1
	loadli.w r1,  -164(r30)                 # 4-byte Folded Reload
	loadli.w r3,  -168(r30)                 # 4-byte Folded Reload
	sub.f.rn r1, r1, r2
	sub.f.rn r3, r3, r2
	exp.f.rn r1, r1
	exp.f.rn r3, r3
.LBB0_11:                               #   in Loop: Header=BB0_3 Depth=1
	loadli.w r4,  -156(r30)                 # 4-byte Folded Reload
	loadli.w r5,  -160(r30)                 # 4-byte Folded Reload
	addli r16, zero, 14
	addli r17, zero, 16
.Ltmp9:
	.loc	2 296 36 is_stmt 1              # standard.py:296:36
	addli r6, r27, 68
	addli r7, zero, 1
	addli r14, zero, 1
	addli r15, zero, 56
.Ltmp10:
	.loc	1 0 0 is_stmt 0                 # test_row_window.py:0:0
	sub.f.rn r4, r4, r19
	sub.f.rn r5, r5, r19
	exp.f.rn r4, r4
	exp.f.rn r5, r5
	j .LBB0_14
.LBB0_12:                               #   in Loop: Header=BB0_14 Depth=2
	addli r9, zero, 0
.LBB0_13:                               #   in Loop: Header=BB0_14 Depth=2
.Ltmp11:
	.loc	2 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r4, r4, r8
	add.f.rn r5, r5, r10
	add.f.rn r1, r1, r11
	add.f.rn r3, r3, r9
.Ltmp12:
	.loc	2 296 36                        # standard.py:296:36
	addli r7, r7, 1
	addli r6, r6, 4
	beq r7, r17, .LBB0_23
.Ltmp13:
.LBB0_14:                               #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 16 34                         # test_row_window.py:16:34
	setlt.u r12, r7, r16
	.loc	1 18 29                         # test_row_window.py:18:29
	load.hu r10, -62(r6)
	load.hu r11, 0(r6)
	load.hu r9, 2(r6)
	.loc	1 21 38                         # test_row_window.py:21:38
	bneq r12, zero, .LBB0_17
# %bb.15:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 38 is_stmt 0                # test_row_window.py:0:38
	addli r8, zero, 0
	.loc	1 21 38                         # test_row_window.py:21:38
	beq r12, zero, .LBB0_18
.LBB0_16:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 0                           # test_row_window.py:0:0
	hfloat2float.rn r10, r10
	sub.f.rn r10, r10, r19
	exp.f.rn r10, r10
	.loc	1 21 38                         # test_row_window.py:21:38
	j .LBB0_19
.LBB0_17:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 0                           # test_row_window.py:0:0
	load.hu r8, -64(r6)
	hfloat2float.rn r8, r8
	sub.f.rn r8, r8, r19
	exp.f.rn r8, r8
	.loc	1 21 38                         # test_row_window.py:21:38
	bneq r12, zero, .LBB0_16
.LBB0_18:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 38                          # test_row_window.py:0:38
	addli r10, zero, 0
.LBB0_19:                               #   in Loop: Header=BB0_14 Depth=2
	setlti r13, r18, 144
	and r12, r12, r13
	.loc	1 21 38                         # test_row_window.py:21:38
	bneq r12, zero, .LBB0_21
# %bb.20:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 38                          # test_row_window.py:0:38
	addli r11, zero, 0
	.loc	1 21 38                         # test_row_window.py:21:38
	beq r12, zero, .LBB0_12
	j .LBB0_22
.LBB0_21:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 0                           # test_row_window.py:0:0
	hfloat2float.rn r11, r11
	sub.f.rn r11, r11, r2
	exp.f.rn r11, r11
	.loc	1 21 38                         # test_row_window.py:21:38
	beq r12, zero, .LBB0_12
.LBB0_22:                               #   in Loop: Header=BB0_14 Depth=2
	.loc	1 0 0                           # test_row_window.py:0:0
	hfloat2float.rn r9, r9
	sub.f.rn r9, r9, r2
	exp.f.rn r9, r9
	.loc	1 21 38                         # test_row_window.py:21:38
	j .LBB0_13
.LBB0_23:                               #   in Loop: Header=BB0_3 Depth=1
.Ltmp14:
	.loc	2 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r1, r1, r3
	add.f.rn r4, r4, r5
	addli r3, zero, 0
	addli r10, zero, 64
.Ltmp15:
.LBB0_24:                               #   Parent Loop BB0_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	.loc	1 18 29                         # test_row_window.py:18:29
	add.s r5, r27, r3
	.loc	1 22 46                         # test_row_window.py:22:46
	addli r3, r3, 4
	.loc	1 18 29                         # test_row_window.py:18:29
	load.hu r6, 0(r5)
	load.hu r7, 2(r5)
	load.hu r8, 64(r5)
	load.hu r9, 66(r5)
	.loc	1 18 60 is_stmt 0               # test_row_window.py:18:60
	hfloat2float.rn r6, r6
	hfloat2float.rn r7, r7
	hfloat2float.rn r8, r8
	hfloat2float.rn r9, r9
	.loc	1 20 21 is_stmt 1               # test_row_window.py:20:21
	sub.f.rn r6, r6, r19
	sub.f.rn r7, r7, r19
	sub.f.rn r8, r8, r2
	sub.f.rn r9, r9, r2
	.loc	1 20 17 is_stmt 0               # test_row_window.py:20:17
	exp.f.rn r6, r6
	exp.f.rn r7, r7
	exp.f.rn r8, r8
	exp.f.rn r9, r9
	.loc	1 22 32 is_stmt 1               # test_row_window.py:22:32
	div.f.rn r6, r6, r4
	div.f.rn r7, r7, r4
	div.f.rn r8, r8, r1
	div.f.rn r9, r9, r1
	.loc	1 22 46 is_stmt 0               # test_row_window.py:22:46
	float2hfloat.rn r6, r6
	float2hfloat.rn r7, r7
	float2hfloat.rn r8, r8
	float2hfloat.rn r9, r9
	store.h r6, 0(r5)
	store.h r7, 2(r5)
	store.h r8, 64(r5)
	store.h r9, 66(r5)
	mfence { lm }
	bneq r3, r10, .LBB0_24
# %bb.25:                               #   in Loop: Header=BB0_3 Depth=1
	.loc	1 17 28 is_stmt 1               # test_row_window.py:17:28
	loadli.w r1,  -148(r30)                 # 4-byte Folded Reload
	.loc	1 22 46                         # test_row_window.py:22:46
	lui r2, 983040
	load.d r[5:6], -144(r30)                # 8-byte Folded Reload
	load.d r[7:8], 0(r30)
	addli r11, zero, 143
	addli r12, zero, 128
	or r2, r15, r2
	.loc	1 17 28                         # test_row_window.py:17:28
	addli r1, r1, 28
	.loc	1 22 46                         # test_row_window.py:22:46
	s_lm2gm r2, r27, 0(r[5:6])
	loadli.w r2,  -136(r30)                 # 4-byte Folded Reload
	.loc	1 18 20                         # test_row_window.py:18:20
	sext_int2long r[3:4], r1
	.loc	1 22 46                         # test_row_window.py:22:46
	lui r1, 983040
	.loc	1 18 20                         # test_row_window.py:18:20
	sll.d r[3:4], r[3:4], r14
	.loc	1 22 46                         # test_row_window.py:22:46
	or r1, r15, r1
	.loc	1 18 20                         # test_row_window.py:18:20
	add.ul r[3:4], r[7:8], r[3:4]
	.loc	1 22 46                         # test_row_window.py:22:46
	s_lm2gm r1, r2, 0(r[3:4])
	mfence { lm }
	loadli.w r3,  12(r30)
	loadli.w r4,  16(r30)
	loadli.w r5,  -132(r30)                 # 4-byte Folded Reload
	loadli.w r6,  -172(r30)                 # 4-byte Folded Reload
	loadli.w r9,  -176(r30)                 # 4-byte Folded Reload
	loadli.w r10,  -180(r30)                # 4-byte Folded Reload
	j .LBB0_2
.LBB0_26:                               # %._crit_edge
	.loc	1 22 4 epilogue_begin is_stmt 0 # test_row_window.py:22:4
	addli sp, sp, 192
	mfence { lm, sm, gm }
	exit
.Ltmp16:
.Lfunc_end0:
	.size	_row_softmax, .Lfunc_end0-_row_softmax
	.cfi_endproc
                                        # -- End function
	.type	XPU_KERNEL_PARAM_SIZE__row_softmax,@object # @XPU_KERNEL_PARAM_SIZE__row_softmax
	.section	.XPU.KERNEL_PARAM_SIZE._row_softmax,"a",@progbits
	.globl	XPU_KERNEL_PARAM_SIZE__row_softmax
	.p2align	2, 0x0
XPU_KERNEL_PARAM_SIZE__row_softmax:
	.long	20                              # 0x14
	.size	XPU_KERNEL_PARAM_SIZE__row_softmax, 4

	.type	XPU_KERNEL_STACK_SIZE__row_softmax,@object # @XPU_KERNEL_STACK_SIZE__row_softmax
	.section	.XPU.KERNEL_STACK_SIZE._row_softmax,"a",@progbits
	.globl	XPU_KERNEL_STACK_SIZE__row_softmax
	.p2align	2, 0x0
XPU_KERNEL_STACK_SIZE__row_softmax:
	.long	256                             # 0x100
	.size	XPU_KERNEL_STACK_SIZE__row_softmax, 4

	.type	XPU_KERNEL_DYNAMIC_LM__row_softmax,@object # @XPU_KERNEL_DYNAMIC_LM__row_softmax
	.section	.XPU.KERNEL_DYNAMIC_LM._row_softmax,"a",@progbits
	.globl	XPU_KERNEL_DYNAMIC_LM__row_softmax
	.p2align	2, 0x0
XPU_KERNEL_DYNAMIC_LM__row_softmax:
	.long	0                               # 0x0
	.size	XPU_KERNEL_DYNAMIC_LM__row_softmax, 4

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
	.byte	19                              # DW_AT_call_line
	.byte	21                              # DW_AT_call_column
	.byte	5                               # Abbrev [5] 0x45:0xc DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges1                 # DW_AT_ranges
	.byte	2                               # DW_AT_call_file
	.byte	191                             # DW_AT_call_line
	.byte	40                              # DW_AT_call_column
	.byte	0                               # End Of Children Mark
	.byte	4                               # Abbrev [4] 0x52:0x1a DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges2                 # DW_AT_ranges
	.byte	1                               # DW_AT_call_file
	.byte	21                              # DW_AT_call_line
	.byte	43                              # DW_AT_call_column
	.byte	6                               # Abbrev [6] 0x5e:0xd DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges3                 # DW_AT_ranges
	.byte	2                               # DW_AT_call_file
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
	.long	.Ltmp8-.Lfunc_begin0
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
	.long	0
	.long	0
.Ldebug_ranges2:
	.long	.Ltmp9-.Lfunc_begin0
	.long	.Ltmp10-.Lfunc_begin0
	.long	.Ltmp11-.Lfunc_begin0
	.long	.Ltmp13-.Lfunc_begin0
	.long	.Ltmp14-.Lfunc_begin0
	.long	.Ltmp15-.Lfunc_begin0
	.long	0
	.long	0
.Ldebug_ranges3:
	.long	.Ltmp11-.Lfunc_begin0
	.long	.Ltmp12-.Lfunc_begin0
	.long	.Ltmp14-.Lfunc_begin0
	.long	.Ltmp15-.Lfunc_begin0
	.long	0
	.long	0
	.section	.debug_str,"MS",@progbits,1
.Linfo_string0:
.asciz	"triton"                        # string offset=0
.Linfo_string1:
.asciz	"test_row_window.py"            # string offset=7
.Linfo_string2:
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/M124checked" # string offset=26
.Linfo_string3:
.asciz	"_row_softmax"                  # string offset=184
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
