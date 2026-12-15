	.text
	.file	"LLVMDialectModule"
	.section	.text.local_tile,"ax",@progbits
	.globl	local_tile                      # -- Begin function local_tile
	.type	local_tile,@function
local_tile:                             # @local_tile
.Lfunc_begin0:
	.file	1 "/home/f/Documents/FlagTree/work/2026-12-15/issue-pr-summary/independent/builds/r3tle/tests/r3cmp" "kernels.py"
	.loc	1 51 0                          # kernels.py:51:0
	.cfi_sections .debug_frame
	.cfi_startproc
# %bb.0:
	addli sp, sp, -256
	addli r30, sp, 192
.Ltmp0:
	.file	2 "/home/f/Documents/FlagTree/work/2026-12-15/issue-pr-summary/independent/builds/r3tle/site/triton/language" "standard.py"
	.loc	2 296 36 prologue_end           # standard.py:296:36
	lui r13, :hi20:global_smem
	core_id r11
	lui r5, 15
	loadli.w r2,  40(r30)
	loadli.w r4,  44(r30)
	slli r1, r11, 2
	addli r13, r13, :lo12:global_smem
	loadli.w r3,  48(r30)
	ori r6, r5, 4095
	add.s r1, r1, r13
	mul.s r4, r4, r2
	load_param_i r2, 0
	stores.w zero, 0(r1)
	mul.s r3, r4, r3
	mfence { lm, sm, gm }
	csr_set csr3, r6
	sync_group
	ble.s r3, r2, .LBB0_9
.Ltmp1:
# %bb.1:                                # %.lr.ph
	.loc	2 0 36 is_stmt 0                # standard.py:0:36
	andi r4, r11, 7
	srli r8, r11, 3
	loadli.w r7,  8(r30)
	load.d r[19:20], 24(r30)
	load.d r[21:22], 16(r30)
	loadli.w r5,  12(r30)
	load.d r[14:15], 32(r30)
	load.d r[9:10], 0(r30)
	slli r12, r4, 5
	andi r16, r8, 7
	zext_int2long r[17:18], r16
	zext_int2long r[24:25], r12
	setle.s r7, r7, r16
	sub.s r23, r5, r12
	addli r5, zero, 32
	addli r16, zero, 1
	mul.sl r[21:22], r[21:22], r[17:18]
	mul.sl r[19:20], r[19:20], r[24:25]
	setlti r8, r23, 1
	min.u r12, r23, r5
	add.ul r[19:20], r[21:22], r[19:20]
	addli r22, zero, 7
	addli r21, zero, 2047
	sll.d r[19:20], r[19:20], r16
	beq r4, r22, .LBB0_3
# %bb.2:                                # %.lr.ph
	addli r21, r6, 0
.LBB0_3:                                # %.lr.ph
	vmmov mr0, r21
	or r7, r7, r8
	slli r8, r12, 1
	lui r12, 262143
	add.ul r[9:10], r[9:10], r[19:20]
	vxor.u.mz vr0{mr1}, vr0, vr0
	load_param_i r6, 1
	#APP
	vxor.s.mz vr3{mr1}, vr3, vr3
	#NO_APP
	vmmov zero, mr0
	storeli.w zero, -132(r30)               # 4-byte Folded Spill
	xor zero, zero, zero
	ori r12, r12, 4088
	addli r19, zero, 2
	addli r20, zero, 4
	sll.d r[17:18], r[17:18], r19
	and r19, r11, r12
	add.ul r[11:12], r[14:15], r[17:18]
	lui r15, 265728
	slli r14, r19, 2
	lui r17, 7
	lui r18, 15
	addli r19, r30, -4
	vor.u.mz vr1{mr1}, r15, vr0
	add.s r13, r14, r13
	ori r14, r17, 4095
	#APP
	vand.u.mz vr2{mr1}, r16, vr1
	#NO_APP
	lui r16, 699050
	addli r17, zero, 256
	ori r18, r18, 4095
	#APP
	vadd.u.mz vr1{mr1}, r14, vr2
	#NO_APP
	addli r14, r30, -128
	vadd.s.mz vr1{mr1}, r15, vr1
	addli r15, zero, 16
	addli r16, r16, 2730
	vmmov mr2, r16
	addli r16, zero, 128
	vsrl.p vr2, r15, vr1
	lui r15, 349525
	addli r15, r15, 1365
	vmmov mr3, r15
	addli r15, zero, 64
	j .LBB0_6
.LBB0_4:                                #   in Loop: Header=BB0_6 Depth=1
	.loc	1 51 0 is_stmt 1                # kernels.py:51:0
	mfence { lm }
	.loc	1 60 33                         # kernels.py:60:33
	lui r21, 15
	vadd.s.mz vr6{mr1}, zero, vr0
	.loc	1 59 20                         # kernels.py:59:20
	vload.mz vr4{mr3}, 0(r14)
	vload.mz vr5{mr2}, 0(r14)
	.loc	1 60 33                         # kernels.py:60:33
	addli r21, r21, 4095
	vmmov mr0, r21
	vor.f.mh vr6{mr0}, vr3, vr5
	vadd.s.mz vr5{mr1}, zero, vr0
	loadli.w zero,  -132(r30)               # 4-byte Folded Reload
	.loc	1 59 20                         # kernels.py:59:20
	vshuffle2.hf vr4, vr4
	.loc	1 60 33                         # kernels.py:60:33
	vmmov mr0, zero
	xor zero, zero, zero
	vor.f.mh vr5{mr0}, vr3, vr4
.Ltmp2:
	.loc	2 296 36                        # standard.py:296:36
	vadd.f.mz.rn vr4{mr1}, vr6, vr5
	vsll.p vr5, r5, vr4
	vadd.f.mz.rn vr4{mr1}, vr4, vr5
	vsll.p vr5, r15, vr4
	vadd.f.mz.rn vr4{mr1}, vr5, vr4
	vsll.p vr5, r16, vr4
	vadd.f.mz.rn vr4{mr1}, vr5, vr4
	vsll.p vr5, r17, vr4
	vadd.f.mz.rn vr4{mr1}, vr5, vr4
	vextracti.f r21, 15(vr4)
	stores.w r21, 0(r1)
	mfence { lm, sm, gm }
	csr_set csr3, r18
	sync_group
	beq r4, zero, .LBB0_8
.LBB0_5:                                #   in Loop: Header=BB0_6 Depth=1
	mfence { lm, sm, gm }
	csr_set csr3, r18
	sync_group
	loads.w r21, 0(r13)
.Ltmp3:
	.loc	1 62 38                         # kernels.py:62:38
	lui r22, 983040
	add.s r2, r2, r6
	or r22, r20, r22
	storeli.w r21, -4(r30)
	s_lm2gm r22, r19, 0(r[11:12])
	mfence { lm, gm }
	blt.s r2, r3, .LBB0_6
	j .LBB0_9
.LBB0_6:                                # =>This Inner Loop Header: Depth=1
	.loc	1 56 15                         # kernels.py:56:15
	vstore.mh vr1{mr2}, 0(r14)
	vstore.mh vr2{mr3}, 0(r14)
	.loc	1 51 0                          # kernels.py:51:0
	bneq r7, zero, .LBB0_4
# %bb.7:                                #   in Loop: Header=BB0_6 Depth=1
	lui r21, 983040
	or r21, r8, r21
	l_gm2lm r21, r14, 0(r[9:10])
	j .LBB0_4
.LBB0_8:                                #   in Loop: Header=BB0_6 Depth=1
.Ltmp4:
	.loc	2 296 36                        # standard.py:296:36
	loads.w r21, 0(r13)
	loads.w r22, 4(r13)
	loads.w r23, 8(r13)
	add.f.rn r21, r21, r22
	loads.w r22, 12(r13)
	add.f.rn r21, r21, r23
	loads.w r23, 16(r13)
	add.f.rn r21, r21, r22
	loads.w r22, 20(r13)
	add.f.rn r21, r21, r23
	loads.w r23, 24(r13)
	add.f.rn r21, r21, r22
	loads.w r22, 28(r13)
	add.f.rn r21, r21, r23
	add.f.rn r21, r21, r22
	stores.w r21, 0(r13)
	j .LBB0_5
.Ltmp5:
.LBB0_9:                                # %._crit_edge
	.loc	1 61 4 epilogue_begin           # kernels.py:61:4
	addli sp, r30, -192
	addli sp, sp, 192
	mfence { lm, sm, gm }
	exit
.Ltmp6:
.Lfunc_end0:
	.size	local_tile, .Lfunc_end0-local_tile
	.cfi_endproc
                                        # -- End function
	.section	.text._ZN3xpu10xtransLockEv,"ax",@progbits
	.type	_ZN3xpu10xtransLockEv,@function # -- Begin function _ZN3xpu10xtransLockEv
_ZN3xpu10xtransLockEv:                  # @_ZN3xpu10xtransLockEv
.Lfunc_begin1:
	.cfi_startproc
# %bb.0:                                # %entry
	addli sp, sp, -8
	lui r5, :hi20:_ZN3xpu14XTransSpinLockE
	load_param_i r1, 6
	addli r2, zero, 32
	storeli.w r30, 4(sp)                    # 4-byte Folded Spill
	storeli.w r31, 0(sp)                    # 4-byte Folded Spill
	addli r30, sp, 8
	zext_int2long r[3:4], r1
	load_param_i r1, 5
	addli r5, r5, :lo12:_ZN3xpu14XTransSpinLockE
	add.s r1, r1, r5
	sll.d r[2:3], r[3:4], r2
	zext_int2long r[4:5], r1
	or.d r[1:2], r[4:5], r[2:3]
	addli r3, zero, 1
	amoadd r4, r3, r[1:2]
	beq r4, zero, .LBB1_5
# %bb.1:                                # %for.cond.preheader.preheader
	addli r4, zero, 5
.LBB1_2:                                # %for.cond.preheader
                                        # =>This Loop Header: Depth=1
                                        #     Child Loop BB1_3 Depth 2
	addli r5, r4, 0
.LBB1_3:                                # %for.body
                                        #   Parent Loop BB1_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	addli r5, r5, -1
	#APP
	nop
	#NO_APP
	bneq r5, zero, .LBB1_3
# %bb.4:                                # %for.cond.cleanup
                                        #   in Loop: Header=BB1_2 Depth=1
	amoadd r5, r3, r[1:2]
	addli r4, r4, 5
	bneq r5, zero, .LBB1_2
.LBB1_5:                                # %while.end
	loadli.w r31,  0(sp)                    # 4-byte Folded Reload
	loadli.w r30,  4(sp)                    # 4-byte Folded Reload
	addli sp, sp, 8
	jr r31, 0
.Lfunc_end1:
	.size	_ZN3xpu10xtransLockEv, .Lfunc_end1-_ZN3xpu10xtransLockEv
	.cfi_endproc
                                        # -- End function
	.section	.text._ZN3xpu12xtransUnlockEv,"ax",@progbits
	.type	_ZN3xpu12xtransUnlockEv,@function # -- Begin function _ZN3xpu12xtransUnlockEv
_ZN3xpu12xtransUnlockEv:                # @_ZN3xpu12xtransUnlockEv
.Lfunc_begin2:
	.cfi_startproc
# %bb.0:                                # %entry
	addli sp, sp, -8
	lui r5, :hi20:_ZN3xpu14XTransSpinLockE
	load_param_i r1, 6
	addli r2, zero, 32
	storeli.w r30, 4(sp)                    # 4-byte Folded Spill
	storeli.w r31, 0(sp)                    # 4-byte Folded Spill
	addli r30, sp, 8
	zext_int2long r[3:4], r1
	load_param_i r1, 5
	addli r5, r5, :lo12:_ZN3xpu14XTransSpinLockE
	add.s r1, r1, r5
	sll.d r[2:3], r[3:4], r2
	zext_int2long r[4:5], r1
	or.d r[1:2], r[4:5], r[2:3]
	amoswap r1, zero, r[1:2]
	loadli.w r31,  0(sp)                    # 4-byte Folded Reload
	loadli.w r30,  4(sp)                    # 4-byte Folded Reload
	addli sp, sp, 8
	jr r31, 0
.Lfunc_end2:
	.size	_ZN3xpu12xtransUnlockEv, .Lfunc_end2-_ZN3xpu12xtransUnlockEv
	.cfi_endproc
                                        # -- End function
	.type	global_smem,@object             # @global_smem
	.section	".sm.LLVMDialectModule;global_smem","a",@nobits
	.p2align	3, 0x0
global_smem:
	.size	global_smem, 0

	.hidden	_ZN3xpu14XTransSpinLockE        # @_ZN3xpu14XTransSpinLockE
	.type	_ZN3xpu14XTransSpinLockE,@object
	.section	.gm._ZN3xpu14XTransSpinLockE,"a",@progbits
	.weak	_ZN3xpu14XTransSpinLockE
	.p2align	2, 0x0
_ZN3xpu14XTransSpinLockE:
	.long	0                               # 0x0
	.size	_ZN3xpu14XTransSpinLockE, 4

	.type	XPU_KERNEL_PARAM_SIZE_local_tile,@object # @XPU_KERNEL_PARAM_SIZE_local_tile
	.section	.XPU.KERNEL_PARAM_SIZE.local_tile,"a",@progbits
	.globl	XPU_KERNEL_PARAM_SIZE_local_tile
	.p2align	2, 0x0
XPU_KERNEL_PARAM_SIZE_local_tile:
	.long	52                              # 0x34
	.size	XPU_KERNEL_PARAM_SIZE_local_tile, 4

	.type	XPU_KERNEL_STACK_SIZE_local_tile,@object # @XPU_KERNEL_STACK_SIZE_local_tile
	.section	.XPU.KERNEL_STACK_SIZE.local_tile,"a",@progbits
	.globl	XPU_KERNEL_STACK_SIZE_local_tile
	.p2align	2, 0x0
XPU_KERNEL_STACK_SIZE_local_tile:
	.long	256                             # 0x100
	.size	XPU_KERNEL_STACK_SIZE_local_tile, 4

	.type	XPU_KERNEL_DYNAMIC_LM_local_tile,@object # @XPU_KERNEL_DYNAMIC_LM_local_tile
	.section	.XPU.KERNEL_DYNAMIC_LM.local_tile,"a",@progbits
	.globl	XPU_KERNEL_DYNAMIC_LM_local_tile
	.p2align	2, 0x0
XPU_KERNEL_DYNAMIC_LM_local_tile:
	.long	0                               # 0x0
	.size	XPU_KERNEL_DYNAMIC_LM_local_tile, 4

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
	.byte	0                               # EOM(3)
	.section	.debug_info,"",@progbits
.Lcu_begin0:
	.long	.Ldebug_info_end0-.Ldebug_info_start0 # Length of Unit
.Ldebug_info_start0:
	.short	4                               # DWARF version number
	.long	.debug_abbrev                   # Offset Into Abbrev. Section
	.byte	4                               # Address Size (in bytes)
	.byte	1                               # Abbrev [1] 0xb:0x3c DW_TAG_compile_unit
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
	.byte	3                               # Abbrev [3] 0x2c:0x1a DW_TAG_subprogram
	.long	.Lfunc_begin0                   # DW_AT_low_pc
	.long	.Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
	.long	38                              # DW_AT_abstract_origin
	.byte	4                               # Abbrev [4] 0x39:0xc DW_TAG_inlined_subroutine
	.long	38                              # DW_AT_abstract_origin
	.long	.Ldebug_ranges0                 # DW_AT_ranges
	.byte	1                               # DW_AT_call_file
	.byte	62                              # DW_AT_call_line
	.byte	62                              # DW_AT_call_column
	.byte	0                               # End Of Children Mark
	.byte	0                               # End Of Children Mark
.Ldebug_info_end0:
	.section	.debug_ranges,"",@progbits
.Ldebug_ranges0:
	.long	.Ltmp0-.Lfunc_begin0
	.long	.Ltmp1-.Lfunc_begin0
	.long	.Ltmp2-.Lfunc_begin0
	.long	.Ltmp3-.Lfunc_begin0
	.long	.Ltmp4-.Lfunc_begin0
	.long	.Ltmp5-.Lfunc_begin0
	.long	0
	.long	0
	.section	.debug_str,"MS",@progbits,1
.Linfo_string0:
.asciz	"triton"                        # string offset=0
.Linfo_string1:
.asciz	"kernels.py"                    # string offset=7
.Linfo_string2:
.asciz	"/home/f/Documents/FlagTree/work/2026-12-15/issue-pr-summary/independent/builds/r3tle/tests/r3cmp" # string offset=18
.Linfo_string3:
.asciz	"local_tile"                    # string offset=115
	.ident	"KUNLUNXIN XPU C/C++ Compiler Version 4.0.0, based on clang version 19.1.7 (bdb544dfaf36eaf72cf23af662770754ad34f181)"
	.section	".note.GNU-stack","",@progbits
	.eabi_attribute	5, 1	# TAG_SIMD_Inst_Is_Used
	.section	.debug_line,"",@progbits
.Lline_table_start0:
