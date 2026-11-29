.syntax unified
.cpu cortex-m0plus
.thumb

/* ---- vector table ---------------------------------------------------- */
.section .isr_vector, "a", %progbits
.word _estack



