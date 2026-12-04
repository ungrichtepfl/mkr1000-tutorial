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
    ldr r0, =_start_flash
    ldr r1, =_address_vtor
    str r0, [r1]        @ Set VTOR to the correct offset (does not start at address 0)
    dsb
    ldr r0, =_end_flash
    msr msp, r0         @ Set the main stack pointer (MSP)
    isb
	bl system_init
	bl main
	b  .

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

