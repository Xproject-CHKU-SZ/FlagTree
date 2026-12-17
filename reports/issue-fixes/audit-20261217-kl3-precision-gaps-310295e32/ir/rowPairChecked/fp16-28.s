	.text
	.file	"LLVMDialectModule"
	.section	.text._row_softmax,"ax",@progbits
	.globl	_row_softmax                    # -- Begin function _row_softmax
	.type	_row_softmax,@function
_row_softmax:                           # @_row_softmax
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/rowPairChecked" "test_row_window.py"
	.loc	1 13 0                          # test_row_window.py:13:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -192
	addli r30, sp, 128
	loadli.w r2,  12(r30)
	loadli.w r1,  8(r30)
	loadli.w r3,  16(r30)
	mul.s r1, r2, r1
	load_param_i r2, 0
	mul.s r1, r1, r3
	storeli.w r1, -104(r30)                 # 4-byte Folded Spill
	ble.s r1, r2, .LBB0_20
# %bb.1:                                # %.lr.ph.preheader
	load_param_i r1, 1
	addli r28, r30, -64
	addli r3, zero, 143
	addli r23, zero, 64
	addli r5, zero, 56
	addli r26, zero, 60
	addli r25, zero, 14
	addli r27, zero, 16
	storeli.w r1, -108(r30)                 # 4-byte Folded Spill
	lui r1, 15
	ori r22, r1, 3072
	j .LBB0_3
.LBB0_2:                                #   in Loop: Header=BB0_3 Depth=1
	loadli.w r2,  -100(r30)                 # 4-byte Folded Reload
	loadli.w r1,  -108(r30)                 # 4-byte Folded Reload
	add.s r2, r2, r1
	loadli.w r1,  -104(r30)                 # 4-byte Folded Reload
	blt.s r2, r1, .LBB0_3
	j .LBB0_20
.LBB0_3:                                # %.lr.ph
                                        # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #       Child Loop BB0_7 Depth 3
                                        #       Child Loop BB0_9 Depth 3
                                        #       Child Loop BB0_13 Depth 3
                                        #       Child Loop BB0_18 Depth 3
	loadli.w r1,  16(r30)
	storeli.w r2, -100(r30)                 # 4-byte Folded Spill
	addli r6, zero, 1
	div.s r1, r2, r1
	loadli.w r2,  12(r30)
	div.s r1, r1, r2
.Ltmp0:
	.loc	1 22 46 prologue_end            # test_row_window.py:22:46
	addli r2, r28, 6
	storeli.w r2, -92(r30)                  # 4-byte Folded Spill
	core_id r2
	.loc	1 14 29                         # test_row_window.py:14:29
	slli r1, r1, 7
	add.s r4, r1, r2
	addli r1, zero, 0
	storeli.w r4, -96(r30)                  # 4-byte Folded Spill
	j .LBB0_5
.LBB0_4:                                #   in Loop: Header=BB0_5 Depth=2
	.loc	1 22 46                         # test_row_window.py:22:46
	andi r2, r6, 1
	addli r1, zero, 64
	addli r6, zero, 0
	beq r2, zero, .LBB0_2
.LBB0_5:                                #   Parent Loop BB0_3 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_7 Depth 3
                                        #       Child Loop BB0_9 Depth 3
                                        #       Child Loop BB0_13 Depth 3
                                        #       Child Loop BB0_18 Depth 3
	.loc	1 14 37                         # test_row_window.py:14:37
	add.s r1, r4, r1
	blt.s r3, r1, .LBB0_4
# %bb.6:                                # %.preheader.preheader
                                        #   in Loop: Header=BB0_5 Depth=2
	.loc	1 0 37 is_stmt 0                # test_row_window.py:0:37
	addli r2, zero, 0
	storeli.w r6, -68(r30)                  # 4-byte Folded Spill
.LBB0_7:                                # %.preheader
                                        #   Parent Loop BB0_3 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	.loc	1 18 29 is_stmt 1               # test_row_window.py:18:29
	add.s r3, r28, r2
	addli r2, r2, 4
	store.h r22, 0(r3)
	store.h r22, 2(r3)
	mfence { lm }
	bneq r2, r23, .LBB0_7
# %bb.8:                                #   in Loop: Header=BB0_5 Depth=2
	.loc	1 17 20                         # test_row_window.py:17:20
	addli r2, zero, 28
	.loc	1 18 29                         # test_row_window.py:18:29
	lui r3, 983040
	.loc	1 18 20 is_stmt 0               # test_row_window.py:18:20
	addli r4, zero, 1
	addli r24, zero, 0
	.loc	1 17 20 is_stmt 1               # test_row_window.py:17:20
	mul.s r1, r1, r2
	.loc	1 18 29                         # test_row_window.py:18:29
	or r3, r5, r3
	.loc	1 18 20 is_stmt 0               # test_row_window.py:18:20
	sext_int2long r[1:2], r1
	sll.d r[1:2], r[1:2], r4
	load.d r[4:5], 0(r30)
	add.ul r[1:2], r[4:5], r[1:2]
	store.d r[1:2], -80(r30)                # 8-byte Folded Spill
	.loc	1 18 29                         # test_row_window.py:18:29
	l_gm2lm r3, r28, 0(r[1:2])
	mfence { lm }
	load.hu r1, -64(r30)
	load.hu r2, -62(r30)
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r19, r1
	hfloat2float.rn r20, r2
	storeli.w r20, -88(r30)                 # 4-byte Folded Spill
	storeli.w r19, -84(r30)                 # 4-byte Folded Spill
.LBB0_9:                                #   Parent Loop BB0_3 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	.loc	1 18 29                         # test_row_window.py:18:29
	add.s r1, r28, r24
	load.hu r2, 4(r1)
	load.hu r1, 6(r1)
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r3, r2
.Ltmp1:
	.file	2 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/builds/rowPairChecked/site/triton/language" "standard.py"
	.loc	2 170 27 is_stmt 1              # standard.py:170:27
	addli r2, r19, 0
.Ltmp2:
	.loc	1 18 60                         # test_row_window.py:18:60
	hfloat2float.rn r21, r1
.Ltmp3:
	.loc	2 170 27                        # standard.py:170:27
	jal fmaxf
	addli r19, r2, 0
	addli r2, r20, 0
	addli r3, r21, 0
	jal fmaxf
.Ltmp4:
	.loc	2 191 40                        # standard.py:191:40
	addli r24, r24, 4
.Ltmp5:
	.loc	2 170 27                        # standard.py:170:27
	addli r20, r2, 0
.Ltmp6:
	.loc	2 191 40                        # standard.py:191:40
	bneq r24, r26, .LBB0_9
# %bb.10:                               #   in Loop: Header=BB0_5 Depth=2
.Ltmp7:
	.loc	2 170 27                        # standard.py:170:27
	addli r2, r19, 0
	addli r3, r20, 0
	jal fmaxf
.Ltmp8:
	.loc	1 20 21                         # test_row_window.py:20:21
	loadli.w r1,  -84(r30)                  # 4-byte Folded Reload
	loadli.w r3,  -88(r30)                  # 4-byte Folded Reload
	loadli.w r5,  -92(r30)                  # 4-byte Folded Reload
	addli r4, zero, 1
	sub.f.rn r1, r1, r2
	sub.f.rn r3, r3, r2
	.loc	1 20 17 is_stmt 0               # test_row_window.py:20:17
	exp.f.rn r1, r1
	exp.f.rn r3, r3
	j .LBB0_13
.LBB0_11:                               #   in Loop: Header=BB0_13 Depth=3
	.loc	1 0 17                          # test_row_window.py:0:17
	addli r7, zero, 0
.LBB0_12:                               #   in Loop: Header=BB0_13 Depth=3
.Ltmp9:
	.loc	2 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r1, r1, r6
	add.f.rn r3, r3, r7
.Ltmp10:
	.loc	2 296 36                        # standard.py:296:36
	addli r4, r4, 1
	addli r5, r5, 4
	beq r4, r27, .LBB0_17
.Ltmp11:
.LBB0_13:                               #   Parent Loop BB0_3 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	.loc	1 16 34                         # test_row_window.py:16:34
	setlt.u r8, r4, r25
	.loc	1 18 29                         # test_row_window.py:18:29
	load.hu r7, 0(r5)
	.loc	1 21 38                         # test_row_window.py:21:38
	bneq r8, zero, .LBB0_15
# %bb.14:                               #   in Loop: Header=BB0_13 Depth=3
	.loc	1 0 38 is_stmt 0                # test_row_window.py:0:38
	addli r6, zero, 0
	.loc	1 21 38                         # test_row_window.py:21:38
	beq r8, zero, .LBB0_11
	j .LBB0_16
.LBB0_15:                               #   in Loop: Header=BB0_13 Depth=3
	.loc	1 0 0                           # test_row_window.py:0:0
	load.hu r6, -2(r5)
	hfloat2float.rn r6, r6
	sub.f.rn r6, r6, r2
	exp.f.rn r6, r6
	.loc	1 21 38                         # test_row_window.py:21:38
	beq r8, zero, .LBB0_11
.LBB0_16:                               #   in Loop: Header=BB0_13 Depth=3
	.loc	1 0 0                           # test_row_window.py:0:0
	hfloat2float.rn r7, r7
	sub.f.rn r7, r7, r2
	exp.f.rn r7, r7
	.loc	1 21 38                         # test_row_window.py:21:38
	j .LBB0_12
.LBB0_17:                               #   in Loop: Header=BB0_5 Depth=2
.Ltmp12:
	.loc	2 263 15 is_stmt 1              # standard.py:263:15
	add.f.rn r1, r1, r3
	addli r3, zero, 0
.Ltmp13:
.LBB0_18:                               #   Parent Loop BB0_3 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	.loc	1 18 29                         # test_row_window.py:18:29
	add.s r4, r28, r3
	.loc	1 22 46                         # test_row_window.py:22:46
	addli r3, r3, 4
	.loc	1 18 29                         # test_row_window.py:18:29
	load.hu r5, 0(r4)
	load.hu r6, 2(r4)
	.loc	1 18 60 is_stmt 0               # test_row_window.py:18:60
	hfloat2float.rn r5, r5
	hfloat2float.rn r6, r6
	.loc	1 20 21 is_stmt 1               # test_row_window.py:20:21
	sub.f.rn r5, r5, r2
	sub.f.rn r6, r6, r2
	.loc	1 20 17 is_stmt 0               # test_row_window.py:20:17
	exp.f.rn r5, r5
	exp.f.rn r6, r6
	.loc	1 22 32 is_stmt 1               # test_row_window.py:22:32
	div.f.rn r5, r5, r1
	div.f.rn r6, r6, r1
	.loc	1 22 46 is_stmt 0               # test_row_window.py:22:46
	float2hfloat.rn r5, r5
	float2hfloat.rn r6, r6
	store.h r5, 0(r4)
	store.h r6, 2(r4)
	mfence { lm }
	bneq r3, r23, .LBB0_18
# %bb.19:                               #   in Loop: Header=BB0_5 Depth=2
	lui r1, 983040
	addli r5, zero, 56
	load.d r[2:3], -80(r30)                 # 8-byte Folded Reload
	or r1, r5, r1
	s_lm2gm r1, r28, 0(r[2:3])
	addli r3, zero, 143
	mfence { lm }
	loadli.w r4,  -96(r30)                  # 4-byte Folded Reload
	loadli.w r6,  -68(r30)                  # 4-byte Folded Reload
	j .LBB0_4
.LBB0_20:                               # %._crit_edge
	.loc	1 22 4 epilogue_begin           # test_row_window.py:22:4
	addli sp, sp, 128
	mfence { lm, sm, gm }
	exit
.Ltmp14:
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
	.long	192                             # 0xc0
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
	.long	.Ltmp11-.Lfunc_begin0
	.long	.Ltmp12-.Lfunc_begin0
	.long	.Ltmp13-.Lfunc_begin0
	.long	0
	.long	0
.Ldebug_ranges3:
	.long	.Ltmp9-.Lfunc_begin0
	.long	.Ltmp10-.Lfunc_begin0
	.long	.Ltmp12-.Lfunc_begin0
	.long	.Ltmp13-.Lfunc_begin0
	.long	0
	.long	0
	.section	.debug_str,"MS",@progbits,1
.Linfo_string0:
.asciz	"triton"                        # string offset=0
.Linfo_string1:
.asciz	"test_row_window.py"            # string offset=7
.Linfo_string2:
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/rowPairChecked" # string offset=26
.Linfo_string3:
.asciz	"_row_softmax"                  # string offset=187
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
