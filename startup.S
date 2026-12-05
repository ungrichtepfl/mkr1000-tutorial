.syntax unified
.cpu    cortex-m0plus
.thumb

// ---- vector table ----------------------------------------------------
.section .isr_vector, "a", %progbits
.word    _end_flash          @ SP
.word    Reset_Handler       @ EN 1
.word    NMI_Handler         @ EN 2
.word    HardFault_Handler   @ EN 3
.word    0                   @ EN 4
.word    0                   @ EN 5
.word    0                   @ EN 6
.word    0                   @ EN 7
.word    0                   @ EN 8
.word    0                   @ EN 9
.word    0                   @ EN 10
.word    SVCall_Handler      @ EN 11
.word    0                   @ EN 12
.word    0                   @ EN 13
.word    PendSV_Handler      @ EN 14
.word    SysTick_Handler     @ EN 15

// ---- code ------------------------------------------------------------
.text
.thumb_func
.global Reset_Handler
Reset_Handler:
    bl Set_Vtor
    bl Set_Msp
    bl Copy_Data
    bl Set_Bss
	bl system_init
	bl main
	b  .

.text
.thumb_func
Set_Bss:
    ldr r0, =_start_bss
    ldr r1, =_end_bss
    movs r2, #0
bss_loop:
    cmp r0, r1
    bhs bss_done
    str r2, [r0]
    adds r0, r0, #4  @ Incrementing by 4 moves by 1 word
    b bss_loop
bss_done:
    bx lr

.text
.thumb_func
Copy_Data:
    ldr r0, =_start_data
    ldr r1, =_end_data
    ldr r2, =_start_data_flash
data_loop:
    cmp  r0, r1
    bhs  data_done
    ldr r3, [r2]
    str r3, [r0]
    adds r0, r0, #4
    adds r2, r2, #4
    b data_loop
data_done:
    bx lr

.text
.thumb_func
Set_Msp:
    ldr r0, =_end_flash
    msr msp, r0         @ Set the main stack pointer (MSP)
    isb
    bx lr

.text
.thumb_func
Set_Vtor:
    ldr r0, =_start_flash
    ldr r1, =_address_vtor
    str r0, [r1]        @ Set VTOR to the correct offset (does not start at address 0)
    dsb
    bx lr

.thumb_func
.weak system_init
system_init:
	@  Will be replaced by a C function
	bx lr


Default_Handler:
    b  .

.weak NMI_Handler
.thumb_set NMI_Handler, Default_Handler

.weak HardFault_Handler
.thumb_set HardFault_Handler, Default_Handler

.weak SVCall_Handler
.thumb_set SVCall_Handler, Default_Handler

.weak PendSV_Handler
.thumb_set PendSV_Handler, Default_Handler

.weak SysTick_Handler
.thumb_set SysTick_Handler, Default_Handler

