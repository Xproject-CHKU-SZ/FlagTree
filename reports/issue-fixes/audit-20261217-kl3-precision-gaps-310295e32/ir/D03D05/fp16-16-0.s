	.text
	.file	"LLVMDialectModule"
	.section	.text.add_one,"ax",@progbits
	.globl	add_one                         # -- Begin function add_one
	.type	add_one,@function
add_one:                                # @add_one
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/D03D05/D03/fp16-16-0" "input.py"
	.loc	1 16 0                          # input.py:16:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -128
	addli r30, sp, 64
	loadli.w r3,  20(r30)
	loadli.w r1,  16(r30)
	loadli.w r5,  24(r30)
	mul.s r2, r3, r1
	load_param_i r1, 0
	mul.s r2, r2, r5
	ble.s r2, r1, .LBB0_5
# %bb.1:                                # %.lr.ph
	core_id r6
	load_param_i r4, 1
	andi r7, r6, 48
	beq r7, zero, .LBB0_3
.LBB0_2:                                # %.critedge
                                        # =>This Inner Loop Header: Depth=1
.Ltmp0:
	.loc	1 18 30 prologue_end            # input.py:18:30
	mfence { lm }
	add.s r1, r1, r4
	.loc	1 18 22 is_stmt 0               # input.py:18:22
	mfence { lm }
	blt.s r1, r2, .LBB0_2
	j .LBB0_5
.LBB0_3:                                # %.lr.ph.split.us.preheader
	.loc	1 0 22                          # input.py:0:22
	load.d r[7:8], 8(r30)
	load.d r[9:10], 0(r30)
	addli r11, zero, 1
	addli r12, r30, -64
	addli r13, zero, 2
	addli r14, zero, 15360
.LBB0_4:                                # %.lr.ph.split.us
                                        # =>This Inner Loop Header: Depth=1
	div.s r15, r1, r5
	.loc	1 18 30                         # input.py:18:30
	lui r17, 983040
	add.s r1, r1, r4
	or r17, r13, r17
	div.s r15, r15, r3
	.loc	1 17 27 is_stmt 1               # input.py:17:27
	slli r15, r15, 4
	.loc	1 17 31 is_stmt 0               # input.py:17:31
	add.s r15, r15, r6
	.loc	1 18 34 is_stmt 1               # input.py:18:34
	sext_int2long r[15:16], r15
	sll.d r[15:16], r[15:16], r11
	add.ul r[18:19], r[9:10], r[15:16]
	.loc	1 18 19 is_stmt 0               # input.py:18:19
	add.ul r[15:16], r[7:8], r[15:16]
	.loc	1 18 30                         # input.py:18:30
	l_gm2lm r17, r12, 0(r[18:19])
	mfence { lm }
	load.hu r17, -64(r30)
	.loc	1 18 39                         # input.py:18:39
	add.hf.rn r17, r17, r14
	.loc	1 18 22                         # input.py:18:22
	store.h r17, -64(r30)
	lui r17, 983040
	mfence { lm }
	or r17, r13, r17
	s_lm2gm r17, r12, 0(r[15:16])
	mfence { lm }
	blt.s r1, r2, .LBB0_4
.LBB0_5:                                # %._crit_edge
	.loc	1 18 4 epilogue_begin           # input.py:18:4
	addli sp, sp, 64
	mfence { lm, sm, gm }
	exit
.Ltmp1:
.Lfunc_end0:
	.size	add_one, .Lfunc_end0-add_one
	.cfi_endproc
                                        # -- End function
	.type	XPU_KERNEL_PARAM_SIZE_add_one,@object # @XPU_KERNEL_PARAM_SIZE_add_one
	.section	.XPU.KERNEL_PARAM_SIZE.add_one,"a",@progbits
	.globl	XPU_KERNEL_PARAM_SIZE_add_one
	.p2align	2, 0x0
XPU_KERNEL_PARAM_SIZE_add_one:
	.long	28                              # 0x1c
	.size	XPU_KERNEL_PARAM_SIZE_add_one, 4

	.type	XPU_KERNEL_STACK_SIZE_add_one,@object # @XPU_KERNEL_STACK_SIZE_add_one
	.section	.XPU.KERNEL_STACK_SIZE.add_one,"a",@progbits
	.globl	XPU_KERNEL_STACK_SIZE_add_one
	.p2align	2, 0x0
XPU_KERNEL_STACK_SIZE_add_one:
	.long	128                             # 0x80
	.size	XPU_KERNEL_STACK_SIZE_add_one, 4

	.type	XPU_KERNEL_DYNAMIC_LM_add_one,@object # @XPU_KERNEL_DYNAMIC_LM_add_one
	.section	.XPU.KERNEL_DYNAMIC_LM.add_one,"a",@progbits
	.globl	XPU_KERNEL_DYNAMIC_LM_add_one
	.p2align	2, 0x0
XPU_KERNEL_DYNAMIC_LM_add_one:
	.long	0                               # 0x0
	.size	XPU_KERNEL_DYNAMIC_LM_add_one, 4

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
.asciz	"/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/inspect/D03D05/D03/fp16-16-0" # string offset=16
	.section	".note.GNU-stack","",@progbits
	.section	.debug_line,"",@progbits
.Lline_table_start0:
