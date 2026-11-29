# Adding an RTOS to your MKR1000: a self-guided course

A second course for the same board. Prerequisite: the bare-metal course
(`guide/mkr1000-baremetal-course.md`) up to Module 11 -- you must already have your own
linker script, startup, working blink, SysTick (system tick timer: the
timer built into the Cortex-M core), and UART (universal asynchronous
receiver/transmitter: a simple serial port). An RTOS (real-time operating
system: schedules tasks with timing guarantees) is built
*on top of* exactly the things you wrote there.

The philosophy is unchanged: Socratic, hint-driven, you write the code, you
verify against datasheets and the RTOS source.

---

## Target facts you'll keep referring to

- **MCU** (microcontroller unit: processor, memory and peripherals on one
  chip): ATSAMD21G18A, Cortex-M0+ (r0p1), 256 KiB flash, 32 KiB SRAM
  (static random-access memory, RAM: the working memory).
  The app starts at 0x2000 (the Arduino bootloader uses the first 8 KiB)
  and runs at **1 MHz** until your clock code switches to 48 MHz.
- **What this Cortex-M0+ does not have** (SAMD21 datasheet, Table 11-1
  "Cortex M0+ Configuration"): **no MPU** (Memory Protection Unit: hardware
  that limits which memory code may access) and **no unprivileged mode** --
  all software, every task included, runs privileged. Many RTOS texts
  talk about MPU regions and unprivileged tasks; none of that applies here.
  The two stack pointers, MSP (Main Stack Pointer) and PSP (Process Stack
  Pointer), do exist, and that is what an RTOS needs.
- **Documents for this course**:
  1. **Cortex-M0+ Devices Generic User Guide** (`docs/Cortex-M0/dui0662b_...pdf`,
     already used in the bare-metal course) -- this time you read the
     exception model in detail: PendSV (pendable service: an exception that
     software can request), SVCall (supervisor call: the exception raised by
     the `SVC` instruction) and SysTick.
  2. **FreeRTOS Kernel source tree** (you'll vendor it; not in `docs/`) --
     the code is the final reference. Repo: `FreeRTOS/FreeRTOS-Kernel` on
     GitHub. This guide was checked against release **V11.3.3**. Port
     details changed in V11.1.0 (see Module 7.5), so note which version
     you use.
  3. **"Mastering the FreeRTOS Real Time Kernel"** -- the official free
     book (Richard Barry and the FreeRTOS team). The source is on GitHub:
     `FreeRTOS/FreeRTOS-Kernel-Book`. Chapter numbers in this guide refer
     to that version.
  4. **AAPCS** (Procedure Call Standard for the Arm Architecture; GitHub:
     `ARM-software/abi-aa`, file `aapcs32`) -- tells you which registers a
     function must preserve, so you know what a context switch has to save.

> Action 0: in `dui0662b` (`docs/Cortex-M0/dui0662b_cortex_m0p_dgug.pdf`), read Chapter 2: section 2.1 ("Programmers
> model": the stacks and the CONTROL register) and section 2.3 ("Exception
> model"). Find the descriptions of **SVCall** and **PendSV**, the
> **MSP** vs **PSP**, and what
> happens **automatically** when an exception is taken on Cortex-M0+ (the
> "stack frame"). Write down which registers the hardware pushes and which
> it does not. This is the foundation of context switching.

---

## Course map

| Part | Module | Topic |
|---|---|---|
| **I. Concepts** | 1 | What an RTOS is, and what changes vs. the super-loop |
|                | 2 | Choosing an RTOS for Cortex-M0+ (FreeRTOS, ChibiOS, NuttX, Zephyr, ThreadX, others) |
| **II. How it works** | 3 | Tasks, stacks, and context switching on Cortex-M |
|                      | 4 | The scheduler: priorities, preemption, cooperative vs. preemptive |
|                      | 5 | Synchronisation primitives: semaphores, mutexes, queues, event groups |
| **III. A minimal scheduler from scratch (optional)** | 6 | Write a 200-line cooperative scheduler yourself |
| **IV. FreeRTOS on the MKR1000** | 7 | Project layout, vendoring the kernel, `FreeRTOSConfig.h` |
|                                 | 8 | First two tasks: blink + heartbeat |
|                                 | 9 | A producer/consumer with a queue |
|                                 | 10 | A UART driver that plays nicely with the scheduler |
| **V. Going further** | 11 | Common pitfalls, idle hook, low power |
|                      | 12 | What to integrate next: CMSIS-RTOS API (CMSIS: Common Microcontroller Software Interface Standard, from Arm; API: application programming interface, the functions a library offers), WiFi, tickless idle |
| **Appendices** | A | Glossary |
|                | B | `FreeRTOSConfig.h` field reference |
|                | C | Practical comparison: the same program in five RTOSes |

---

## Module 1 -- What an RTOS is, and what changes

You've been writing **super-loop** firmware: `while(1) { do_stuff(); }`
with interrupts handling things that can't wait. This is simple and fast,
and often the right answer. An RTOS adds what the super-loop cannot:
**multiple independent control flows that
appear to run in parallel, each blocking on its own conditions, without
interfering with the others' timing.**

### 1.1 Mental model

An RTOS turns one CPU (central processing unit: the processor core) into
the *illusion* of many CPUs, each running one
"task" (a.k.a. thread). At any instant only one task is actually executing;
the **scheduler** decides which. A task that is waiting on a timer, a
queue, a semaphore, or an I/O (input/output) event is *blocked* and consumes no CPU until
the event happens.

### 1.2 What you give up

- **Determinism becomes harder to reason about**, because where you used to
  have one code path you now have N. Worst-case latency now depends on
  every task in the system and on the scheduler.
- **Memory**: each task needs its own stack. With 32 KiB total RAM on the
  SAMD21, every task's stack budget matters.
- **Complexity in shared resources**: as soon as two tasks touch the same
  variable or peripheral, you have to think about mutual exclusion.

### 1.3 What you gain

- **Blocking I/O reads naturally**: `xQueueReceive(q, &item, portMAX_DELAY)`
  is a one-line replacement for hand-rolled state machines.
- **Time as a first-class concept**: `vTaskDelay(pdMS_TO_TICKS(100))` is
  not a busy-wait; the scheduler runs other tasks during the 100 ms.
- **Priority-based response**: when the event of a high-priority task
  arrives, it preempts a low-priority task at once. It does not wait until
  the low-priority task gives up the CPU.
- **Modularity**: each task is self-contained and locally reasonable.

### 1.4 When you do *not* want an RTOS

- Single-purpose hard-real-time control loops where one timer ISR
  (interrupt service routine: the function that handles an interrupt) is
  the whole program.
- Very small RAM (a few KiB), where each task stack takes a large part of
  the memory.
- Code where every cycle is accounted for and the scheduler overhead is
  too much. (How many cycles is a FreeRTOS context switch on M0+? Find out
  in Module 7: count the instructions in `PendSV_Handler` in
  `portable/GCC/ARM_CM0/portasm.c`, and look at `vTaskSwitchContext` in
  your disassembly.)

> Action: write a one-paragraph honest answer to "Does my MKR1000 project
> actually need an RTOS?" before you continue. If your blink + WiFi server
> from the bare-metal course is the goal, the answer might be "no, but
> learning it is worth doing anyway."

---

## Module 2 -- Choosing an RTOS for Cortex-M0+

The realistic candidates for this class of part:

| RTOS | License | SAMD21 / MKR1000 support | Notes |
|---|---|---|---|
| **FreeRTOS** | MIT (the MIT License, a short permissive licence; since V10.0.0) | CPU port `portable/GCC/ARM_CM0` (for Cortex-M0 and M0+); no board files, you bring your own | The default choice. Large community, the free book, vendor backing (AWS). What this course uses. |
| **ChibiOS/RT** | GPL 3 (GNU General Public License: if you ship firmware built with it, you must also give out its source code under the GPL; check the project site for other licence terms) | No SAMD21 port in the main repo; a community SAMD21 HAL (hardware abstraction layer: drivers that hide chip details) port is in `ChibiOS-Contrib` (`os/hal/ports/SAM/SAMD21A`) | Kernel and HAL come together. |
| **Zephyr** | Apache 2.0 | Board `samd21_xpro`; Arduino `zero` and `mkrzero`, but no MKR1000 board | Huge scope: drivers, networking, BLE (Bluetooth Low Energy). Uses Kconfig and devicetree. Large for 32 KiB SRAM, but worth knowing. |
| **NuttX** | Apache 2.0 | `arch/arm/src/samd2l2`, boards such as `samd21-xplained` and `arduino-m0` | POSIX-style API (POSIX: Portable Operating System Interface, the Unix standard API; looks like Linux). PX4 autopilot runs on it. Good if you want your `pthread_create` habits to carry over. |
| **RIOT OS** | LGPL 2.1 (GNU Lesser General Public License: a weaker form of the GPL) | Has an `arduino-mkr1000` board in-tree | Focused on IoT (Internet of Things: small networked devices). |
| **Eclipse ThreadX** (formerly Azure RTOS ThreadX) | MIT | CPU port `ports/cortex_m0`; no SAMD21 board files | Small, regular API. Community smaller than FreeRTOS's. |
| **Mbed OS** | Apache 2.0 | -- | Arm has announced end of life for Mbed (see the `ARMmbed/mbed-os` README). Skip for new projects. |
| **embOS** (SEGGER) | commercial | Check SEGGER's list of ports | Proprietary. Check SEGGER's licence terms for free use. |
| **Apache Mynewt** | Apache 2.0 | `hw/mcu/atmel/samd21xx` and an `arduino_zero` BSP (board support package: the code for one board) | Apache Software Foundation project. |

The support column was checked in each project's GitHub repository.

Flash size: the Module 8 program of this course (two tasks, FreeRTOS
V11.3.3, GCC (GNU Compiler Collection) 15.2, `-O2`, `--gc-sections`, `heap_4`) is about 6 KiB of
`.text` in a test build. For the other kernels, do not trust numbers from
marketing pages: measure (see the action at the end of Appendix C).

### 2.1 What "support" really means here

For any of these on a non-tier-1 board, you'll do some work:

1. The kernel itself is **CPU-portable** -- it has a port for ARMv6-M
   (Cortex-M0/M0+), so the scheduler, context switch, and tick interrupt
   are already written for you.
2. The **board/chip-specific glue** (clock setup, GPIO [general-purpose
   input/output: pins that software reads or drives], UART driver,
   `FreeRTOSConfig.h` tuning) is what you provide. **You already wrote most
   of this in the bare-metal course.**

So "MKR1000 not officially supported" is *not* a blocker for FreeRTOS or
ThreadX: the CPU port is what matters, and that exists.

### 2.2 Recommendation for this course: FreeRTOS

- The ARMv6-M port is part of the official kernel repo.
- The free book ("Mastering the FreeRTOS Real Time Kernel") explains the
  concepts and the API with examples.
- Plain C, no special build system, drop-in source tree.
- Small enough to walk through end to end.

After this course, try a second kernel (Appendix C); the concepts
transfer.

---

## Module 3 -- Tasks, stacks, and context switching on Cortex-M

What an RTOS has to do at the machine level. This module is reading the
Cortex-M0+ user guide and drawing diagrams; no code yet.

### 3.1 What "a task" actually is

A task is, at the hardware level:

1. A **stack** in RAM, owned by that task.
2. A **set of saved register values** representing what the task's CPU
   state will be when it resumes -- stored on that task's own stack, at
   the address its stack pointer had when it was switched out.
3. A **Task Control Block (TCB)** holding metadata: priority, state
   (ready/blocked/running), the saved stack pointer, what it's waiting
   for.

The scheduler is the code that switches which stack is "the active one"
and reloads its saved registers into the CPU.

### 3.2 What Cortex-M0+ hands you for free

On exception entry (any interrupt, including SysTick and PendSV), the
hardware **automatically pushes 8 words** onto the current stack (the
"stack frame", `dui0662b` section 2.3.6). Listed from the highest address
to the lowest:

```
SP+0x1C  xPSR  (program status)
SP+0x18  PC    (return address)
SP+0x14  LR    (link register)
SP+0x10  R12
SP+0x0C  R3
SP+0x08  R2
SP+0x04  R1
SP+0x00  R0    <- SP points here after the push
```

The currently-active stack pointer (MSP or PSP) is used. The hardware
loads `LR` with a special `EXC_RETURN` value. When the handler later puts
that value into the PC (program counter: the register with the address of
the code being run), with `BX LR` or a `POP {..., PC}`, the core
knows it is an exception return, and the value tells it which stack to
pop the frame from and whether to use MSP or PSP afterwards.

> Action: in `dui0662b`, find the table of `EXC_RETURN` values for M0+.
> There are only a few. Write down what each one means (handler vs.
> thread mode, MSP vs. PSP).

The hardware **does not** save R4--R11 on exception entry. A handler
written in C is still safe, because the compiler saves the registers the
AAPCS asks it to save. But a context switch must save **all** of R4--R11
of the old task and load those of the new task. This is the half the
scheduler has to do by hand, in assembly.

### 3.3 MSP and PSP

Cortex-M0+ has two stack pointers:

- **MSP** (Main Stack Pointer): used at reset and inside exception
  handlers.
- **PSP** (Process Stack Pointer): an alternate stack pointer, available
  to thread mode (non-handler code).

The standard RTOS convention: **the kernel and ISRs use MSP; each task
uses PSP**. When the scheduler switches tasks, it changes which task's
stack the PSP points to.

On the SAMD21 the CONTROL register's privilege bit (nPRIV) does not exist
(no unprivileged mode, Table 11-1), but the stack-select bit does. So
tasks run privileged on PSP. That is all FreeRTOS needs on this chip.

> Action: in `dui0662b` (`docs/Cortex-M0/dui0662b_cortex_m0p_dgug.pdf`), find the
> instruction(s) that read/write MSP and PSP. (Hint: `MRS` and `MSR`,
> sections 3.7.6 and 3.7.7, with special-register names.) Also find how to switch
> the active stack pointer for thread mode (a bit in the CONTROL register,
> section 2.1.3), and read the note below the CONTROL register table
> (Table 2-8): which instruction
> must follow the write?

### 3.4 PendSV: the context-switch trampoline

Why context switches happen in PendSV specifically:

- It's a software-triggered exception. The scheduler sets a bit in
  the Interrupt Control and State Register (ICSR, `dui0662b` 4.3.3) and
  the core takes the PendSV exception as soon as its priority allows.
- It's set to the **lowest priority** in the system. That means PendSV
  runs only when no other exception handler is running or waiting.
  **You never context-switch in the middle of someone else's ISR** -- you
  wait for it to finish.
- The actual context switch is therefore: ISR finishes -> PendSV runs ->
  PendSV saves the outgoing task's R4--R11, switches PSP to the incoming
  task's stack, restores R4--R11, returns -> hardware pops the incoming
  task's exception frame -> incoming task is now running.
- Every source of a task switch uses this same path: the tick, an ISR
  (`portYIELD_FROM_ISR`), and a task that yields or blocks. All of them
  only set the PendSV bit.

![How a task switch happens on Cortex-M0+ (FreeRTOS ARM_CM0 port)](diagrams/rtos-context-switch.svg){width=60%}

### 3.5 SysTick: the heartbeat

The OS (operating system) tick is exactly the SysTick you already met in bare-metal
Module 10. Each tick:

1. SysTick ISR fires (preempting whatever task is running).
2. Increments a tick counter.
3. Checks: did the delay or timeout of any blocked task just expire? Is a
   task of higher priority (or, with time slicing, of equal priority) now
   ready?
4. If a switch is needed, the SysTick ISR sets the PendSV-pending bit.
5. Returns. PendSV is now pending. If no other interrupt is waiting,
   the core goes straight from SysTick into PendSV (tail-chaining,
   `dui0662b` 2.3.6), and PendSV does the actual switch.

Two-stage design: SysTick only decides, PendSV switches. (In the FreeRTOS
ARM_CM0 port, SysTick also gets the lowest priority. Find the lines in
`xPortStartScheduler()` in `port.c` that set the priorities of PendSV,
SysTick and SVCall.)

### 3.6 SVCall: the "start the scheduler" trampoline

`SVC` raises an exception right at that instruction, so code in thread
mode can enter handler mode exactly when it wants. The current ARM_CM0
port (V11.1.0 and later, with the MPU disabled) uses `SVC` exactly once:
`vTaskStartScheduler()` ends in `vStartFirstTask()`, which executes
`svc`. The first task's stack already holds a prepared frame: when a task
is created, `pxPortInitialiseStack()` in `port.c` writes a fake stack
frame (and fake saved R4--R11) as if the task had been switched out. The
SVC (supervisor call) handler loads that task's stack pointer into PSP, switches thread
mode to PSP, and does `BX` with the `EXC_RETURN` value "thread mode,
PSP". The hardware pops the fake frame, and the first task starts.
After that, the kernel never needs SVC again on M0+ -- all switching is
PendSV. (Older ports, such as V11.0.1, started the first task without
SVC. If you are curious, compare the two.)

> Question: `vStartFirstTask()` runs `cpsie i` just before `svc`. Why?
> Read the `SVC` instruction description in `dui0662b`
> (`docs/Cortex-M0/dui0662b_cortex_m0p_dgug.pdf`, section 3.7.10):
> what happens if `SVC` executes while PRIMASK (Priority Mask Register) is
> set?

> Output of this module on paper:
>
> - A diagram of one task's stack with the saved frame at top.
> - A flowchart of "SysTick fires while Task A is running, and Task B is
>   now higher-priority-ready" -- list every step from SysTick entry to
>   Task B's first instruction executing.
> - The exact contents of an exception stack frame on M0+.

---

## Module 4 -- The scheduler

Three flavours; an RTOS usually does all three at once depending on
configuration.

### 4.1 Cooperative

Tasks run until they explicitly **yield** (`taskYIELD()`) or block.

- Pro: no race conditions between tasks on shared data -- no other task
  can run until this one yields. (ISRs can still interrupt it.)
- Con: one bad task hangs the whole system.
- FreeRTOS supports this mode (`configUSE_PREEMPTION = 0`).

### 4.2 Preemptive priority-based

Every task has a priority. The scheduler always runs the
**highest-priority ready task**. When a higher-priority task becomes
ready (e.g. its semaphore was given by an ISR), the current task is
preempted immediately.

- This is FreeRTOS's default and what you'll use.
- Tasks at the **same priority** time-slice on the tick if
  `configUSE_TIME_SLICING = 1`.

### 4.3 Round-robin (time-sliced) at equal priority

Within one priority level, tasks share the CPU in fixed time slices
(one tick by default). Useful for "background" tasks that should run
fairly but don't need priority ordering.

### 4.4 Idle task

When no task is ready to run, the scheduler runs a special **idle task**
at priority 0. Its job is to (a) free the memory of tasks that deleted
themselves, and (b) call an **idle hook** function you supply -- the
natural place to put `wfi` to save power (see bare-metal Module 10, and
11.1 below). The idle hook must never block.

### 4.5 Why priorities go wrong: priority inversion

High-priority task H blocks on a mutex held by
low-priority task L; a medium-priority task M (that doesn't touch the
mutex) preempts L and runs indefinitely; H is now effectively waiting
on M. Result: H runs at M's priority, defeating the priority system.

Fix: **priority inheritance** -- while L holds a mutex H is waiting on,
L temporarily inherits H's priority. FreeRTOS mutexes support this
(plain semaphores do not -- use mutexes for resource protection).

> Action: read FreeRTOS book Chapter 8 ("Resource Management"),
> especially 8.3 "Mutexes (and Binary Semaphores)" with its sections on
> priority inversion, priority inheritance and deadlock.

---

## Module 5 -- Synchronisation primitives

| Primitive | Use case | Notable property |
|---|---|---|
| **Binary semaphore** | "Event happened, wake the waiter." | ISR-safe `xSemaphoreGiveFromISR`. No priority inheritance. |
| **Counting semaphore** | Pool of N resources; gate N concurrent users. | Increment up to a max. |
| **Mutex** | Mutual exclusion on a shared resource. | Priority inheritance. **Not** ISR-safe. |
| **Recursive mutex** | Same task can take the mutex multiple times. | Must be given back as often as it was taken. |
| **Queue** | Pass data between tasks/ISRs, FIFO (first in, first out). | Copy-by-value. ISR-safe variants. |
| **Stream buffer** | Variable-length byte streams (e.g. UART RX, receive). | Only one writer and one reader (task or ISR) at a time. |
| **Message buffer** | Like stream buffer but message-delimited. | Same one-writer, one-reader rule. |
| **Event group** | 24 boolean flags (with 32-bit ticks); tasks wait on combinations. | "Wait for flags 1 AND 3" or "1 OR 3". |
| **Task notification** | Lightweight per-task signalling. | Faster and uses less RAM than a semaphore (book, Chapter 10); usually the right tool. |

> Rule of thumb: **task notifications first, queues second, semaphores
> third, mutexes only for shared resources.** This minimises overhead
> and bug surface.

### 5.1 ISR safety

Every primitive has two API forms: one for tasks, one for ISRs
(suffixed `FromISR`). ISR variants do not block -- they return
"higher-priority task woken?" through a parameter. At the end of your
ISR you call `portYIELD_FROM_ISR(woken)` to request a context switch
on the way out if needed.

> Action: in FreeRTOS source, open `queue.c` and find
> `xQueueGenericSendFromISR`. Read it end to end; most of its length
> is comments, the logic is short. Find where it masks interrupts and
> where it sets the "higher-priority task woken" flag.

---

## Module 6 -- (Optional) Write a 200-line cooperative scheduler from scratch

Optional, but the module that teaches the most. Plan for a weekend.

### 6.1 Spec for your toy RTOS

- Up to N tasks (`#define MAX_TASKS 4`), each with a fixed-size stack
  (e.g. 256 bytes).
- Cooperative only: tasks call `yield()` to give up the CPU.
- One-tick delay: `delay(ticks)` that yields until ticks have elapsed,
  driven by your existing SysTick.
- No priorities (round-robin).

### 6.2 What you have to write

1. A **TCB struct** holding stack pointer and "wake at tick" value.
2. A **scheduler function** that picks the next runnable task.
3. **`task_create(fn, stack, size)`** that initialises a TCB and writes
   a fake exception-stack-frame onto the task's stack (so the first
   time PendSV "restores" the task, the CPU pops into your task
   function).
4. **`yield()`** that triggers PendSV.
5. The **PendSV handler in assembly** that saves R4--R11 onto the
   outgoing PSP, switches PSP to the incoming task's saved SP, restores
   R4--R11, returns.
6. **`scheduler_start()`** that uses SVCall (or equivalent) to switch
   into PSP and execute the first task.

### 6.3 What you need beyond the startup file -- a primer

Bare-metal Module 7.1 gave you the line grammar, the low/high register
split, `ldr`/`str`/`adds`/`cmp`/`b`/`bl`/`bx`, and the directives. This
section adds what a context switch needs. The reference is again
`dui0662b` (`docs/Cortex-M0/dui0662b_cortex_m0p_dgug.pdf`), chapter 3.

#### What goes in C and what goes in assembly

Write everything in C except two handlers: `PendSV_Handler` and
`SVC_Handler`. Put those in their own file, `switch.S`, with the same
three header lines as your `startup.S`. The reason: a C function changes
the stack before your first line runs. A C handler that calls a function
starts with `push {r7, lr}` at `-O0` and with `push {r4, lr}` at `-O2`
(checked with the 15.2 toolchain, `arm-none-eabi-gcc -S`). In a context
switch you must know exactly which registers are where, so you write
these two handlers yourself.

`task_create()`, the scheduler function, `yield()` and
`scheduler_start()` stay in C.

#### Sharing data between C and assembly

- A C variable is visible to assembly only if it is **not** `static`.
  Declare for example `struct tcb *current;` in C. In assembly,
  `ldr r1, =current` loads its address and `ldr r1, [r1]` its value (the
  pointer). If the saved stack pointer is the **first** member of the
  struct, `ldr r0, [r1]` reads it and `str r0, [r1]` writes it.
- A C function can be called from assembly with `bl name`. The AAPCS
  (`docs/Cortex-M0/aapcs32-2026Q3.pdf`, 6.1.1 "Core registers") lets that
  function overwrite r0--r3 and r12. Any value you still need after the
  `bl` must be in r4--r11 or on the stack.
- `bl` writes the return address into LR (link register). In an
  exception handler, LR holds the `EXC_RETURN` value (3.2) that you need
  for the return at the end.

#### The instructions you need

In addition to the table in bare-metal Module 7.1:

| Instruction | What it does | `dui0662b` section |
|---|---|---|
| `mrs r0, psp` | copy a special register (here PSP) into a general register | 3.7.6 |
| `msr psp, r0` | copy a general register into a special register | 3.7.7 |
| `push {r4-r7, lr}` / `pop {r4-r7, pc}` | save registers on the current stack / load them back; `pop` into PC also returns | 3.4.6 |
| `stmia r0!, {r4-r7}` / `ldmia r0!, {r4-r7}` | store / load several registers at **increasing** addresses, starting at the address in r0. The `!` writes the end address back into r0 | 3.4.5 |
| `mov r4, r8` | copy any register into any other, high ones included; flags unchanged | 3.5.5 (see its examples) |
| `subs r0, r0, #32` | subtract a constant (0--255 in this form) | 3.5.1 |
| `isb` | instruction synchronization barrier: the instructions after it see the effect of the instructions before it | 3.7.5 |
| `svc #0` | raise the SVCall exception | 3.7.10 |
| `cpsid i` / `cpsie i` | disable / enable interrupts (set / clear PRIMASK) | 3.7.2 |
| `bx r0` with an `EXC_RETURN` value in r0 | exception return; the value selects the stack and mode | 2.3.6, Table 2-12 |

Things to notice (the last two checked with the 15.2 toolchain):

- Read the "Restrictions" paragraphs of 3.4.5 and 3.4.6: which registers
  may be in the list? This is the reason for the `push {r4-r11}`
  question in 6.4.
- There is no `stmdb` ("decrement before") on the M0+: `stmia` always
  counts **up**. A stack grows **down**. Think about what this means for
  where you start storing.
- `mov` works with high registers, `movs` does not.

#### Core registers you write from C

Two registers in the System Control Block. Find their addresses in
`dui0662b` Table 4-9 and use them like any other register in the
bare-metal course (`*(volatile uint32_t *)address`):

- **ICSR** (4.3.3, Table 4-11): bit 28, PENDSVSET. Writing 1 makes PendSV
  pending. Writing 0 to the other bits has no effect, so you write
  only this bit, no read-modify-write.
- **SHPR3** (System Handler Priority Register 3, 4.3.8, Table 4-18):
  the PendSV priority is in bits 23:16.

To *read* a special register from C, for a check, use this one line of
inline assembly (GCC "extended asm" syntax; `%0` is the C variable):

```c
uint32_t control;
__asm volatile ("mrs %0, control" : "=r"(control));
```

#### Worked example: moving 8 words with `ldmia`/`stmia`

This is not part of your scheduler, but it uses the same instructions and
the same AAPCS rule. It copies 8 words from `src` to `dst`:

```asm
    .thumb_func
    .global copy8_words
copy8_words:                  @ r0 = dst, r1 = src (AAPCS: first two arguments)
    push  {r4-r7}             @ r4-r7 belong to the caller: save them
    ldmia r1!, {r4-r7}        @ r4..r7 = src[0..3], then r1 = r1 + 16
    stmia r0!, {r4-r7}        @ dst[0..3] = r4..r7, then r0 = r0 + 16
    ldmia r1!, {r4-r7}        @ src[4..7]
    stmia r0!, {r4-r7}        @ dst[4..7]
    pop   {r4-r7}             @ give the caller its r4-r7 back
    bx    lr
```

(Tested on Cortex-M0 in QEMU (an emulator that runs Arm programs on
your computer; `qemu-system-arm -M microbit -semihosting`): it copies all 8 words
and does not touch the word after the end.) Questions for you: after the first `stmia`, where does r0
point? Which address would the first `stmia` write to if you first did
`subs r0, r0, #16`?

#### An annotated skeleton

Only the structure. The numbered comments are what you fill in:

```asm
    .syntax unified
    .cpu cortex-m0plus
    .thumb
    .text

    .thumb_func
    .global PendSV_Handler
PendSV_Handler:
    @ 1. get the outgoing task's stack pointer (which register holds it?)
    @ 2. make room for 8 words below it and store r4-r7, then r8-r11
    @ 3. save the new stack pointer in the outgoing task's TCB
    @ 4. call your C scheduler function (what happens to LR?)
    @ 5. load the incoming task's saved stack pointer from its TCB
    @ 6. load r8-r11 and r4-r7 back, in the order you stored them
    @ 7. set PSP to the incoming task's hardware frame
    @ 8. return with the EXC_RETURN value

    .thumb_func
    .global SVC_Handler
SVC_Handler:
    @ 1. load the first task's saved stack pointer
    @ 2. skip (or load) the 8 software-saved words
    @ 3. set PSP
    @ 4. return with the EXC_RETURN value for "thread mode, PSP"
```

#### Common error symptoms and what they mean

Reproduced with the 15.2 toolchain; the run-time ones in QEMU (Cortex-M0,
the same ARMv6-M architecture). Without a debugger you only see a hang
until you define `void HardFault_Handler(void)` in C that switches the
LED (light-emitting diode) on and loops (your weak alias from bare-metal
Module 7.2 makes this work). Do that first.

- **`Error: cannot honor width suffix -- 'stmia r0,{r4-r7}'`** -- the `!`
  is missing. On the M0+, `stmia` must write back (3.4.5).
- **`Error: selected processor does not support 'stmdb r0!,{r4-r7}' in
  Thumb mode`** -- no "decrement before" form on ARMv6-M.
- **`Error: cannot honor width suffix -- 'movs r8,r4'`** -- use `mov`
  for high registers.
- **`undefined reference to 'current'`** at link time -- the C variable
  is `static`.
- **HardFault at the first switch into a task** -- the Thumb bit in the
  fake frame is 0 (see 6.4), or `.thumb_func` is missing before a handler
  label.
- **`scheduler_start()` returns and `main` goes on** -- the SVC handler
  returned with `EXC_RETURN` "thread mode, MSP". The core popped the
  frame that the `svc` instruction itself pushed on MSP, and went back to
  the code after `svc`.
- **The first task runs, HardFault at the first `yield()`** -- LR was
  overwritten by the `bl` in PendSV, and the handler returned with that
  value instead of `EXC_RETURN`.

### 6.4 Hints for the tricky parts

- Faking a stack frame: at task creation, write onto the task's stack
  the values `{ xPSR=0x01000000, PC=task_fn, LR=task_exit_stub, R12=0,
  R3=0, R2=0, R1=0, R0=arg }` in the layout of the stack frame from 3.2
  (xPSR, the combined Program Status Register, at the highest address, R0
  at the lowest). Below them, write 8
  more words for R4--R11, in the order your PendSV handler pops them.
  Save the resulting SP (stack pointer) in the TCB. Keep the frame 8-byte aligned (the
  hardware aligns its own frames to a double-word address).
- `xPSR=0x01000000` sets the Thumb bit (bit 24 of EPSR, the Execution
  Program Status Register; `dui0662b` 2.1.3); without it, you'll fault on the first instruction.
- `task_exit_stub` is a function that loops forever -- "what to do if a
  task returns" -- because pop-into-task is a one-way trip.
- ARMv6-M limits for the PendSV handler: try to assemble
  `push {r4-r11}` or `stmia r0!, {r8-r11}` for `-mcpu=cortex-m0plus`.
  What does the assembler say? Which registers can `stmia`/`ldmia` use on
  M0+, and how do you get R8--R11 into them? (FreeRTOS's
  `PendSV_Handler` in `portasm.c` shows one way, after you tried.)
- If your PendSV handler calls a C function with `bl`, LR is overwritten,
  but LR holds the `EXC_RETURN` value you need at the end. Save it first.

### 6.5 Do it in four steps

Check each step before you go on. The checks use the LED and your polled
`uart_puts` from the bare-metal course.

**Step A -- PendSV fires.** No tasks yet. Write `yield()` (one write to
ICSR) and a `PendSV_Handler` **in C** that only counts. In `main`, set
the PendSV priority to the lowest level, call `yield()` three times and
print the counter.

> Check: the counter is 3. Also print SHPR3 after your write: which bits
> stayed set, and why (4.3.8)? You need this answer again in 7.6.

**Step B -- one task starts.** Write `task_create()` with the fake frame
(6.4) and an `SVC_Handler` in `switch.S`. `scheduler_start()` sets
`current` to the first task and executes `svc #0`. The task prints a line
and then loops.

> Check: the task's line appears, and a line you print in `main` after
> `scheduler_start()` never appears. In the task, read CONTROL with the
> inline-assembly line from 6.3: bit 1 (SPSEL, the stack-select bit,
> `dui0662b` 2.1.3) must be 1, so the task runs on PSP. Print the address
> of a local variable of the task: it must lie inside that task's stack
> array.

**Step C -- two tasks switch.** Replace the C `PendSV_Handler` from step
A with the assembly one. Two tasks each print their name and a local
counter, then call `yield()`.

> Check: the output alternates (`A 1`, `B 1`, `A 2`, `B 2`, ...), and each
> task's counter goes up by exactly 1. A counter that jumps or resets
> means a register or the stack pointer was not restored correctly.

**Step D -- `delay()`.** Your SysTick handler counts ticks. `delay(n)`
stores the wake-up tick in the TCB and yields; the scheduler skips tasks
whose wake-up tick has not come yet. Question before you write it: what
must the scheduler do when *every* task is waiting? (Module 4.4.)

> Check: two LEDs, or the LED and a UART line, at two different rates
> from two tasks. Check one rate with a stopwatch: at 1 ms per tick, a
> task that toggles the LED and calls `delay(500)` toggles it 20 times in
> 10 s.

After it works, compare your `PendSV_Handler` with FreeRTOS's in
`portable/GCC/ARM_CM0/portasm.c`.

---

## Module 7 -- FreeRTOS on the MKR1000: project layout

### 7.1 Get the kernel source

```
git clone --branch V11.3.3 https://github.com/FreeRTOS/FreeRTOS-Kernel
```

Use a release tag, not `main`, so your build does not change under you.
(V11.3.3 is the release this guide was checked against; a newer tag is
fine, but then check the port file names in 7.3 and 7.5 yourself.)

You only need this repo, not the large "FreeRTOS" repo with demos and
add-on libraries.

### 7.2 Vendor it into your project

```
mkr1000/
|-- ...your bare-metal files from the first course...
|-- freertos/
|   |-- kernel/           <- git submodule or vendored copy of FreeRTOS-Kernel
|   |   |-- include/
|   |   |-- portable/GCC/ARM_CM0/   <- the port you'll compile
|   |   `-- ...
|   `-- FreeRTOSConfig.h  <- YOUR config, lives in YOUR project, not the kernel
```

The kernel is a frozen dependency; your `FreeRTOSConfig.h` is project
code.

### 7.3 What to compile

From the kernel tree, add to your Makefile:

- `tasks.c`, `queue.c`, `list.c`, `timers.c`, `event_groups.c`,
  `stream_buffer.c` (in the kernel root).
- `portable/GCC/ARM_CM0/port.c` **and** `portable/GCC/ARM_CM0/portasm.c`
  (since V11.1.0 the assembly parts, including the PendSV and SVC
  handlers, are in `portasm.c`). Skip `mpu_wrappers_v2_asm.c` in the same
  directory: it is only for MPU builds, and the SAMD21 has no MPU.
- Either `portable/MemMang/heap_1.c` (simplest, can never free) or
  `heap_4.c` (can free, and joins free neighbour blocks again). Pick
  `heap_4` for this course.

Include paths (`-I`): the kernel `include/` directory,
`portable/GCC/ARM_CM0/` (for `portmacro.h`), and the directory that holds
your `FreeRTOSConfig.h`.

The kernel calls `memcpy` and `memset`. With `-nostdlib` you must provide
them, exactly as in the bare-metal course (Module 8).

**Step A -- the include paths.** Add only `tasks.c` to your Makefile, with
the kernel `include/` directory as the only `-I`, and build. It fails.
Read the message: which file is missing, and which file includes it?
Create an **empty** `FreeRTOSConfig.h` in your config directory, add that
directory to `-I`, and build again. Now the messages tell you two things:
which other include directory is missing (add it), and what the kernel
expects from your config.

> Check: with the empty config and both kernel directories in `-I`, no
> message says `No such file or directory` any more. What is left are
> lines such as `#error Missing definition: configMINIMAL_STACK_SIZE must
> be defined in FreeRTOSConfig.h` and `#error configENABLE_MPU must be
> defined`. Keep this list: 7.4 answers it. Step B is at the end of 7.4.

### 7.4 `FreeRTOSConfig.h` essentials

This is your tuning file. Copy a template from
`FreeRTOS-Kernel/examples/template_configuration/FreeRTOSConfig.h` and
adapt. The template is written for a generic chip, so some of its
values are wrong for the SAMD21:

- `configENABLE_MPU` = **`0`**. The template sets it to 1, but the SAMD21
  has no MPU (Table 11-1). The ARM_CM0 port stops the build with an
  `#error` if this macro is not defined at all.
- `configCPU_CLOCK_HZ` = your real CPU frequency: **1 MHz** if you have
  not changed the clocks (the app starts at the reset clock, see
  bare-metal Module 9.2), 48 MHz after Module 11 of the bare-metal course.
  The port computes the SysTick reload value from it.
- `configTICK_RATE_HZ` = `1000` (1 ms ticks is common; the template uses
  100).
- `configTICK_TYPE_WIDTH_IN_BITS` = `TICK_TYPE_WIDTH_32_BITS`. (Older
  configs use `configUSE_16_BIT_TICKS` instead; define exactly one of the
  two, or `FreeRTOS.h` stops with an `#error`.)
- `configMINIMAL_STACK_SIZE` = `128` words (512 bytes); tune later.
- `configTOTAL_HEAP_SIZE` = some fraction of your 32 KiB SRAM, e.g.
  `(8 * 1024)`. **With dynamic allocation, task stacks and TCBs come out
  of this heap.**
- `configMAX_PRIORITIES` = `5` to start.
- `configUSE_PREEMPTION` = `1`.
- `configUSE_IDLE_HOOK` = `1` (we'll use it for `wfi`).
- `configCHECK_FOR_STACK_OVERFLOW` = `2` (method 2: also checks a fill
  pattern at the end of each stack).
- `configUSE_MALLOC_FAILED_HOOK` = `1`.
- `configASSERT(x)` = keep the template's definition (disable interrupts
  and loop). Without it, every kernel check is compiled out, including
  the handler check in 7.5.

The last three options each make you write a hook function
(`vApplicationIdleHook`, `vApplicationStackOverflowHook`,
`vApplicationMallocFailedHook`); without them the link fails with
"undefined reference". Find their exact signatures in `task.h` and
`portable.h`.

Appendix B lists more fields with notes.

**Step B -- the whole kernel compiles.** Copy the template, make the
changes above, and add all files from 7.3 to your Makefile. You do not
call any FreeRTOS function yet, so nothing kernel-related needs to link
yet: build only the object files.

> Check: you get nine object files (six from the kernel root, `port.o`,
> `portasm.o`, `heap_4.o`) without errors. `arm-none-eabi-nm` on
> `port.o` and `portasm.o` lists `SVC_Handler`, `PendSV_Handler` and
> `SysTick_Handler` with type `T` (defined). `port.o` also lists two of
> them with type `U` (used, defined elsewhere): which code in `port.c`
> uses them? (7.5 has the answer.)

Common error symptoms in 7.3 to 7.5 (reproduced with V11.3.3 and the
15.2 toolchain):

- **`fatal error: portmacro.h: No such file or directory`** -- the
  port directory is not in `-I`.
- **`#error configKERNEL_PROVIDED_STATIC_MEMORY cannot be set to 1 when
  using an MPU port`** (from `tasks.c`) -- the template still has
  `configENABLE_MPU` set to 1.
- **`#error configENABLE_MPU must be defined in FreeRTOSConfig.h`** (from
  `portmacro.h`) -- you deleted the line instead of setting it to 0.
- **`undefined reference to 'memset'`** or **`'memcpy'`** at link time --
  see 7.3. If you write them yourself, compile that file with
  `-fno-builtin` (bare-metal Module 8.2). Without it, GCC can turn the
  loop in your `memset` into a call to `memset`: the function calls
  itself until the stack overflows, and you get a HardFault in the first
  `xTaskCreate` (seen in QEMU).
- **`undefined reference to '__aeabi_uidiv'`** -- a division in the
  kernel needs libgcc: add `-lgcc` (bare-metal Module 8.2). In the test
  build this came only without `--gc-sections`.
- **`undefined reference to 'vApplicationStackOverflowHook'`** (or
  another `vApplication...` name) -- a hook that your config switches on
  is missing (see above).
- **`multiple definition of 'SysTick_Handler'`** and **`undefined
  reference to 'vPortSVCHandler'`** -- see 7.5.

### 7.5 The three handlers FreeRTOS needs from your vector table

In your `startup.S` vector table, the slots for **SVCall**, **PendSV**,
and **SysTick** must point to FreeRTOS's handlers, not your
`Default_Handler`.

Since V11.1.0, the ARM_CM0 port defines these handlers under the usual
CMSIS names itself (look for them in `port.c` and `portasm.c`):

```
SVC_Handler
PendSV_Handler
SysTick_Handler
```

If you followed bare-metal Module 7.2, your vector table already uses
these names, as weak aliases of `Default_Handler`. The port's normal
(strong) definitions replace the weak ones at link time, so you need no
change in `startup.S`. Two things to check:

- **Remove your own `SysTick_Handler`** from bare-metal Module 10. The
  port now owns SysTick (it also configures it in
  `vPortSetupTimerInterrupt()`). Two strong definitions give a
  "multiple definition of `SysTick_Handler`" link error. Your old
  `delay_ms()` that counts SysTick ticks stops working too; use
  `vTaskDelay()` in tasks.
- Older kernels (up to V11.0.x) named the handlers `vPortSVCHandler`,
  `xPortPendSVHandler` and `xPortSysTickHandler`, and code written for
  those versions maps them with `.thumb_set` aliases. With V11.1.0 or
  later these symbols do not exist, and such aliases give "undefined
  reference" errors.

`xPortStartScheduler()` also checks, with `configASSERT`, that the SVCall
and PendSV entries of the vector table really point to `SVC_Handler` and
`PendSV_Handler` (option `configCHECK_HANDLER_INSTALLATION`, on by
default). It finds the table through VTOR (Vector Table Offset Register:
holds the address of the vector table). So VTOR must point to *your*
table at 0x2000. This is the question from bare-metal Module 7.3: does
the bootloader set VTOR before it jumps to your app, or must you?

> Action: build and link. The link should succeed. Then check with
> `arm-none-eabi-nm` and `arm-none-eabi-objdump -s -j .isr_vector` that
> the SVCall, PendSV and SysTick slots hold the addresses of the port's
> handlers (with bit 0 set), not the address of `Default_Handler`.

### 7.6 Priorities and interrupts

Cortex-M0+ has only 4 priority levels (2 bits per priority field,
`dui0662b` 4.2.5; the SAMD21 datasheet, 11.2 "Nested Vector Interrupt
Controller", says the same). What this means for FreeRTOS:

1. **PendSV must be lowest priority.** The port code does this for you
   in `xPortStartScheduler()`: it writes 255 into the PendSV and SysTick
   priority fields. Question: with only 2 implemented bits, what value
   reads back? (Read the System Handler Priority Registers, `dui0662b`
   4.3.8.)
2. On Cortex-M3 and larger, an ISR that calls `*FromISR` APIs must have a
   priority numerically greater than or equal to
   `configMAX_SYSCALL_INTERRUPT_PRIORITY`, because the port masks only
   part of the interrupts with BASEPRI (Base Priority Mask Register:
   blocks interrupts from a set priority down). ARMv6-M has no BASEPRI. The
   ARM_CM0 port masks **all** interrupts (PRIMASK, `cpsid i`) in its
   critical sections and does not use `configMAX_SYSCALL_INTERRUPT_PRIORITY`
   at all. **So on M0+, an ISR of any priority may call FromISR APIs.**
   The cost: during every kernel critical section, all interrupts wait.

### 7.7 Static vs dynamic allocation

FreeRTOS can allocate every object (task TCBs and stacks, queues, mutexes,
semaphores, timers, the idle task, the timer task) **dynamically** from
`heap_4.c` (what Modules 7-10 use), or **statically** at compile/link time
(no heap involved). Pick one model on purpose; many production projects
choose the static one.

#### Why care

- **Determinism**: no `malloc` failures at runtime. All memory accounted for
  at link time; the linker map tells you exactly how much RAM the kernel
  consumes. `configTOTAL_HEAP_SIZE` stops being a guessing game because the
  heap can be zero.
- **No heap code**: `heap_4.c` is left out. That is not much flash (about
  0.8 KiB of `.text` at `-O2` in a test build); the bigger gain is that
  you no longer reserve a heap array "just in case".
- **Coding standards**: standards for safety-related software often
  restrict dynamic memory. Look up what MISRA C (rules for safe C from the
  Motor Industry Software Reliability Association) says about `malloc` and
  `free` if this matters to you.
- **No fragmentation**: irrelevant for create-once-at-startup patterns but
  matters if you ever delete/recreate tasks.

Trade-off: you write a bit more boilerplate per object (a static stack
buffer, a static TCB), and the idle task and timer task need memory too
(see below).

#### Enabling it

In `FreeRTOSConfig.h`:

```c
#define configSUPPORT_STATIC_ALLOCATION   1
#define configSUPPORT_DYNAMIC_ALLOCATION  0   /* optional; saves a bit more */
```

The idle task and the timer task then need static memory too. There are
two ways:

- `configKERNEL_PROVIDED_STATIC_MEMORY = 1`: the kernel defines the
  buffers itself (the template config does this).
- `configKERNEL_PROVIDED_STATIC_MEMORY = 0` (the default if you do not
  define it): you supply two callbacks anywhere in your firmware:

```c
#include "FreeRTOS.h"
#include "task.h"
#include "timers.h"

/* Idle task storage. */
static StaticTask_t   idle_tcb;
static StackType_t    idle_stack[configMINIMAL_STACK_SIZE];

void vApplicationGetIdleTaskMemory(StaticTask_t **ppxIdleTaskTCBBuffer,
                                   StackType_t **ppxIdleTaskStackBuffer,
                                   configSTACK_DEPTH_TYPE *puxIdleTaskStackSize)
{
    *ppxIdleTaskTCBBuffer   = &idle_tcb;
    *ppxIdleTaskStackBuffer = idle_stack;
    *puxIdleTaskStackSize   = configMINIMAL_STACK_SIZE;
}

/* Timer task storage (only needed if configUSE_TIMERS = 1). */
static StaticTask_t   timer_tcb;
static StackType_t    timer_stack[configTIMER_TASK_STACK_DEPTH];

void vApplicationGetTimerTaskMemory(StaticTask_t **ppxTimerTaskTCBBuffer,
                                    StackType_t **ppxTimerTaskStackBuffer,
                                    configSTACK_DEPTH_TYPE *puxTimerTaskStackSize)
{
    *ppxTimerTaskTCBBuffer   = &timer_tcb;
    *ppxTimerTaskStackBuffer = timer_stack;
    *puxTimerTaskStackSize   = configTIMER_TASK_STACK_DEPTH;
}
```

With `configSUPPORT_STATIC_ALLOCATION = 1` and neither of the two ways,
the link fails with "undefined reference to
`vApplicationGetIdleTaskMemory`". (The parameter types are from
`task.h` and `timers.h` in V11.3.3; older versions used `uint32_t *` for
the size.)

#### Creating tasks and queues statically

For each task and kernel object, declare its storage and use the
`*Static` variant of the create call.

```c
static StaticTask_t blink_tcb;
static StackType_t  blink_stack[256];

static StaticQueue_t led_queue_storage;
static uint8_t       led_queue_buffer[8 * sizeof(led_cmd_t)];

int main(void)
{
    /* ...inits... */

    QueueHandle_t led_queue =
        xQueueCreateStatic(8, sizeof(led_cmd_t),
                           led_queue_buffer, &led_queue_storage);

    TaskHandle_t blink_h =
        xTaskCreateStatic(blink_task, "blink", 256, NULL, 1,
                          blink_stack, &blink_tcb);

    /* ... other tasks ... */

    vTaskStartScheduler();
    for (;;);
}
```

These calls cannot fail for lack of heap memory -- the storage exists
because it is declared. (They still return NULL if you pass a NULL
buffer, so the return value is worth an assert.) If you run out of RAM,
the linker tells you at build time instead.

#### When to use which

- **Dynamic (`xTaskCreate`, `heap_4.c`)**: learning, prototyping,
  hobby projects, when you genuinely create/delete tasks at runtime. This
  guide's Modules 8-10 use it for brevity.
- **Static (`xTaskCreateStatic`)**: production firmware, safety-critical
  code, anything where you want the RAM use fixed at link time.

Mixed-mode is supported (both flags = 1); use it during migration if
needed.

> Action: take your two-task blink from Module 8 and convert it to fully
> static allocation. Compare flash and RAM usage in the linker map file
> before and after.

---

## Module 8 -- Your first two tasks

Replace your bare-metal `main()` with:

```c
#include "FreeRTOS.h"
#include "task.h"

static void blink_task(void *arg) {
    (void)arg;
    for (;;) {
        gpio_toggle(LED_PIN);
        vTaskDelay(pdMS_TO_TICKS(500));
    }
}

static void heartbeat_task(void *arg) {
    (void)arg;
    for (;;) {
        uart_puts("alive\r\n");
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

int main(void) {
    clocks_init_48mhz();   // from your bare-metal Module 11
    uart_init(115200);
    gpio_init();

    xTaskCreate(blink_task,     "blink", 128, NULL, 1, NULL);
    xTaskCreate(heartbeat_task, "hb",    256, NULL, 1, NULL);

    vTaskStartScheduler();
    for (;;);  // unreachable
}

void vApplicationIdleHook(void) { __asm volatile ("wfi"); }
```

Two tasks at the same priority. Both spend almost all their time blocked
in `vTaskDelay`, so they rarely compete for the CPU; when both are ready
at the same tick, time slicing takes turns. Both outputs should appear
independently of each other.

Note the units: the third argument of `xTaskCreate` is the stack depth
in **words** (4 bytes each on this port), not bytes. 128 words = 512
bytes.

Do it in three steps:

**Step A -- one task.** Create only `blink_task`.

> Check: the LED changes every 500 ms, so 10 on-off periods take 10 s.
> If they take a constant factor longer or shorter, see 8.1.

**Step B -- the second task.** Add `heartbeat_task`.

> Check: `alive` appears once per second while the LED keeps its rate.

**Step C -- measure.** How much flash does the kernel add
(`arm-none-eabi-size` before and after, and the map file)? How much of
`configTOTAL_HEAP_SIZE` do the two tasks, the idle task and the timer
task use? `xPortGetFreeHeapSize()` (declared in `portable.h`) tells you.
Note that `vTaskStartScheduler()` creates the idle task and the timer
task itself (read its first lines in `tasks.c`), so print the value
from inside a task, not only from `main`.

> If something does not work: if the LED blinks but the UART stays
> silent, first check that the UART still works without the kernel. If
> the system stops after a while, suspect a stack overflow: with
> `configCHECK_FOR_STACK_OVERFLOW = 2` your
> `vApplicationStackOverflowHook` is called and tells you which task.
> Make that task's stack bigger (for example 512 words) and try again.

### 8.1 Common first-time failures

- **Hang or HardFault in `vTaskStartScheduler`**: SVCall or PendSV vector
  not pointing at the port's `SVC_Handler` / `PendSV_Handler`, or VTOR
  not pointing at your vector table. With `configASSERT` defined, the
  check in `xPortStartScheduler()` stops there; look at it with the
  debugger. Check the vector table (7.5).
- **First task starts, then everything stops at the first tick**:
  SysTick vector wrong. If it is still `Default_Handler`, the CPU sits in
  that loop; if your old handler from bare-metal Module 10 is linked in
  some other way, `vTaskDelay` never returns.
- **Delays are too long or too short by a constant factor**:
  `configCPU_CLOCK_HZ` doesn't match the real CPU frequency (1 MHz at
  start, 48 MHz after your clock init), or your clock init runs at a
  different place than you think.
- **`malloc failed` immediately**: `configTOTAL_HEAP_SIZE` is too
  small -- task stacks come out of the heap when allocated dynamically.
- **Random crashes after running a while**: stack overflow. Enable
  `configCHECK_FOR_STACK_OVERFLOW = 2` and supply
  `vApplicationStackOverflowHook`.

---

## Module 9 -- A producer/consumer with a queue

Blink + heartbeat does not really need a kernel. Two tasks that
communicate do.

### 9.1 Spec

- Task A reads a button (PORT input, optionally with an EIC (External
  Interrupt Controller: SAMD21 peripheral for pin interrupts) interrupt
  on edge). Look at the schematic: is there a user button on the board
  besides reset? If not, wire one from a free pin to GND (ground, 0 V) and
  enable the
  pin's internal pull-up (a press then reads as 0).
- Task B drives the LED in patterns depending on what Task A sends.
- A FreeRTOS queue carries enum messages from A to B.

![An external button on a GPIO pin, using the pin's internal pull-up](diagrams/sch-button-pullup.svg){width=60%}

### 9.2 Sketch

```c
#include <stdbool.h>
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"

typedef enum { CMD_BLINK_FAST, CMD_BLINK_SLOW, CMD_OFF } led_cmd_t;

static QueueHandle_t led_queue;

static void button_task(void *arg) {
    (void)arg;
    bool prev = false;
    for (;;) {
        bool now = gpio_read(BUTTON_PIN);
        if (now && !prev) {
            led_cmd_t c = CMD_BLINK_FAST;
            xQueueSend(led_queue, &c, portMAX_DELAY);
        }
        prev = now;
        vTaskDelay(pdMS_TO_TICKS(20));  // simple debounce
    }
}

static void led_task(void *arg) {
    (void)arg;
    led_cmd_t cmd = CMD_OFF;
    TickType_t period = pdMS_TO_TICKS(1000);
    for (;;) {
        if (xQueueReceive(led_queue, &cmd, period) == pdTRUE) {
            switch (cmd) {
                case CMD_BLINK_FAST: period = pdMS_TO_TICKS(100); break;
                case CMD_BLINK_SLOW: period = pdMS_TO_TICKS(500); break;
                case CMD_OFF:        period = portMAX_DELAY;      break;
            }
        }
        gpio_toggle(LED_PIN);
    }
}

int main(void) {
    /* ...inits... */
    led_queue = xQueueCreate(4, sizeof(led_cmd_t));
    xTaskCreate(button_task, "btn", 256, NULL, 2, NULL);
    xTaskCreate(led_task,    "led", 256, NULL, 1, NULL);
    vTaskStartScheduler();
    for (;;);
}
```

Notice: `xQueueReceive` blocks with a timeout that doubles as the LED's
toggle period. The task sleeps when nothing happens.

> Questions on the sketch: the button task only ever sends
> `CMD_BLINK_FAST` -- make it cycle through the three commands. And in
> which state is the LED after `CMD_OFF`? (Follow the loop: what happens
> right after the `switch`?) Fix it. One more: with the internal pull-up
> from 9.1, what does `gpio_read` return while the button is pressed?
> Does the sketch then react to the press or to the release?

### 9.3 Peripheral interrupts on the SAMD21 -- a primer

In the bare-metal course you used only one exception, SysTick, and that
one is part of the core. A SAMD21 peripheral, such as the EIC, reaches
the core through the NVIC (Nested Vectored Interrupt Controller: the
Cortex-M interrupt controller). The SAMD21 datasheet
(`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`, 11.2.2 "Interrupt
Line Mapping") describes the chain. For a handler to run, three things
must be true:

1. **The peripheral asks.** Its flag in INTFLAG (Interrupt Flag Status
   and Clear register) is set *and* the same bit is set in its INTENSET
   (Interrupt Enable Set) register. INTENCLR (Interrupt Enable Clear)
   clears the enable bit.
2. **The NVIC lets it through.** The bit for the peripheral's line is set
   in NVIC_ISER (`dui0662b` 4.2.1; address in Table 4-2). Without this,
   the interrupt becomes pending but is never taken (4.2.1). The line
   numbers are in the datasheet, Table 11-3.
3. **Interrupts are enabled globally** (PRIMASK clear). After
   `vTaskStartScheduler()` the port does this for you (3.6).

**The handler name.** Line *n* uses the vector at offset `0x40 + 4n`
(`dui0662b` 2.3.4, Figure 2-1). If your startup file from bare-metal
Module 7.2 has one weak alias per line, you only define a C function
with that name.

**Clearing the flag.** The request stays active until the flag is
cleared (datasheet, for example 21.6.6 for the EIC). If your handler
returns with the flag still set, the core takes the interrupt again at
once (`dui0662b` 4.2.6), forever. How a flag is cleared differs per
flag: read the bit description in the INTFLAG register of the
peripheral. Some are cleared by writing 1, some only by reading or
writing another register.

#### Worked example: a software interrupt wakes a task

You can test the NVIC part without any peripheral: writing a bit to
NVIC_ISPR makes that line pending, as if the peripheral had asked
(`dui0662b` 4.2.3 and 4.2.6). This example uses the line of the RTC
(Real-Time Counter: a SAMD21 timer that can run in standby), 3 in Table
11-3. The RTC itself stays off, so its flag never asks, and each write
runs the handler once. It wakes a task with a task notification, not a
queue, but the structure is the one you need for the button:

```c
#define NVIC_ISER (*(volatile uint32_t *)0xE000E100)  /* dui0662b Table 4-2 */
#define NVIC_ISPR (*(volatile uint32_t *)0xE000E200)
#define RTC_LINE  3                                    /* datasheet Table 11-3 */

static TaskHandle_t waiter;           /* set by xTaskCreate in main */

void RTC_Handler(void) {              /* the weak alias name in your startup */
    BaseType_t woken = pdFALSE;
    vTaskNotifyGiveFromISR(waiter, &woken);
    portYIELD_FROM_ISR(woken);        /* switch on exit if the waiter has a higher priority */
}

static void waiter_task(void *arg) {  /* priority 2 */
    (void)arg;
    for (;;) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
        uart_puts("woken by interrupt\r\n");
    }
}

static void trigger_task(void *arg) { /* priority 1 */
    (void)arg;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(100));
        NVIC_ISPR = 1u << RTC_LINE;   /* "the peripheral asks" */
    }
}

/* in main, before vTaskStartScheduler(): NVIC_ISER = 1u << RTC_LINE; */
```

(Tested with V11.3.3 in QEMU, Cortex-M0, with the handler on line 3:
the line appears once for each trigger.) Remove the `NVIC_ISER` line and run it again: what
happens, and which sentence in 4.2.1 says so?

#### Common error symptoms

- **The handler never runs.** The NVIC bit is not set, or the function
  name does not match the name in your vector table. Check with
  `arm-none-eabi-nm`: if your handler's name shows type `W` and the
  address of `Default_Handler`, your C function has another name.
- **Everything stops as soon as the first interrupt comes.** Either the
  vector is still `Default_Handler` (it loops), or your handler does not
  clear the flag and is entered again and again. In both cases the
  tasks never run again; an LED toggle in the handler shows which one.

### 9.4 Variation: the button by interrupt

Do the button with the EIC (9.1) and let the ISR send the command with
`xQueueSendFromISR`. This is the usual
"ISR talks to task" pattern. Sources: the datasheet, chapter 21 "EIC";
21.6.2.1 "Initialization" gives the order of the setup, and 21.5.3
"Clocks" says which clocks the EIC needs. Which EIC line (EXTINT number)
your pin has is in Table 7-1 "PORT Function Multiplexing", column A.

**Step A -- the EIC sets its flag.** Configure the pin for function A,
the EIC clocks and CONFIG (21.8.10: which SENSE value detects a press with
your pull-up?), and enable the EIC. No interrupt yet: in a task, poll
INTFLAG and print it when it changes.

> Check: your EXTINT bit in INTFLAG becomes 1 when you press the button,
> and 0 again after you clear it (21.8.8 says how).

**Step B -- the handler runs.** Set INTENSET, the NVIC bit (EIC line from
Table 11-3) and write the handler: clear the flag, count presses.

> Check: the count (printed by a task) goes up when you press. Does it go
> up by exactly 1 per press? If not, why? (Think about what a mechanical
> contact does, and what your polled version in 9.2 did against it.)

**Step C -- the handler talks to the task.** Replace the counter with
`xQueueSendFromISR` and `portYIELD_FROM_ISR` (5.1), and remove the polling
from `button_task`.

> Check: the LED pattern changes on each press, as in the polled version.

---

## Module 10 -- A UART driver that plays nicely with the scheduler

Your bare-metal UART driver probably busy-waits on the TX (transmit)
"data register empty" flag. Inside an RTOS this wastes the CPU --
during the ~87 us it takes to send one byte at 115200 baud (10 bits per
byte with 8N1: 8 data bits, no parity bit, 1 stop bit), *some other task could be running*.

### 10.1 The pattern

- Hold a **stream buffer** (or queue) of bytes pending TX.
- `uart_puts(str)` writes into the stream buffer; if it's full, blocks.
- A **UART TX interrupt** fires when the data register is empty; the
  ISR pulls one byte from the stream buffer and writes it; if the
  buffer is empty, disables the TX interrupt.
- `uart_puts` enables the TX interrupt to kick off the chain.

- Find in the SERCOM (Serial Communication Interface: the SAMD21's
  configurable serial peripheral) USART (universal synchronous and
  asynchronous receiver/transmitter: the UART mode of a SERCOM) chapter
  (datasheet, 26.6.4.2 "Interrupts" and 26.8.7 "INTFLAG") which flag
  means "data register empty" and which one "a byte was received".
  Serial1 is SERCOM5: find its NVIC line in Table 11-3. The three
  conditions from 9.3 apply here too.
- Read in 26.8.7 how each of these two flags is cleared. One of them
  cannot be cleared by the ISR when there is nothing more to send. What
  must the TX ISR do then, so that it is not entered again at once?

For RX, symmetrically:

- A **UART RX interrupt** fires when a byte arrives; the ISR pushes it
  into a stream buffer.
- `uart_getc()` (a task-context call) blocks on `xStreamBufferReceive`.

![Interrupt-driven UART with stream buffers](diagrams/rtos-uart.svg){width=100%}

### 10.2 Why a stream buffer

The FreeRTOS **stream buffer** is designed for byte streams with one
writer and one reader -- the UART case: for TX, the writer is
`uart_puts` and the reader is the ISR. A queue would also work, but it
copies item by item; a stream buffer takes a whole string in one call.

The "one writer" rule matters as soon as two tasks print (for example,
if `blink_task` in Module 8 also calls `uart_puts`). Read the note at
the top of `stream_buffer.h`: what must you do when more than one task
writes? (Other ways: a mutex around the write, or one logging task that
owns the UART -- see 10.3.)

### 10.3 What to be careful about

- The TX ISR runs at *some* hardware priority. On M0+ any priority may
  call FreeRTOS (7.6); just write the ISR using `*FromISR` APIs
  (`xStreamBufferReceiveFromISR`, `xStreamBufferSendFromISR`) and call
  `portYIELD_FROM_ISR` at the end.
- Don't call `uart_puts` from an ISR. If you must log from an ISR, use
  a separate "log queue" and have a dedicated task drain it via the
  UART. ISRs should be short.

Rewrite your bare-metal UART driver in four steps. Keep the old polled
`uart_puts` until step C replaces it.

**Step A -- RX interrupt, no kernel objects.** Enable the receive
interrupt (INTENSET and the NVIC line). The handler reads DATA and
toggles the LED.

> Check: each key you type in `picocom` toggles the LED once. If the LED
> stays on or the tasks stop, the flag is not cleared (9.3).

**Step B -- RX into a stream buffer.** Create it with
`xStreamBufferCreate()` (look up both arguments in `stream_buffer.h`; a
trigger level of 1 wakes the reader for every byte). The handler sends
the byte with `xStreamBufferSendFromISR()` and ends with
`portYIELD_FROM_ISR()`. A task blocks in `xStreamBufferReceive()` and
echoes each byte with the old polled `uart_puts`.

> Check: what you type comes back. Paste a line of about 50 characters:
> it must come back complete.

**Step C -- TX through a stream buffer.** The new `uart_puts` writes the
string into a TX stream buffer and then enables the "data register empty"
interrupt. The handler takes one byte with
`xStreamBufferReceiveFromISR()` and writes it to DATA, or switches the
interrupt off when the buffer is empty. RX and TX now share one handler:
the requests of one peripheral are ORed together into one NVIC line
(datasheet 11.2.2). Question: the "data register empty" flag is 1
whenever DATA is empty, also while that interrupt is switched off. What
must the handler test, besides INTFLAG, before it sends a byte?

> Check: send a 100-character string and read `xTaskGetTickCount()`
> before and after the `uart_puts` call. At 115200 baud, 100 bytes of 10
> bits take 1000 / 115200 s = 8.7 ms. With the polled version the
> difference is about 8 to 9 ticks (at 1 kHz). With the new version and
> a TX buffer of at least 100 bytes it is 0 or 1: the bytes go out in the
> background. All 100 characters must still arrive.

**Step D -- two writers.** Let `blink_task` from Module 8 also print.
Read the note at the top of `stream_buffer.h` again (10.2) and protect
the writer side.

> Check: the lines of the two tasks never mix inside a line.

---

## Module 11 -- Common pitfalls and patterns

In rough order of how often you'll trip on them:

1. **Stack too small.** FreeRTOS task stacks are small
   (`configMINIMAL_STACK_SIZE` words, often 128 = 512 bytes). The
   `printf` family needs much more stack than simple code. Fix: enable
   `configCHECK_FOR_STACK_OVERFLOW = 2`, supply
   `vApplicationStackOverflowHook`, and grow stacks until the hook
   stops firing. Then measure the real need with
   `uxTaskGetStackHighWaterMark()` (needs
   `INCLUDE_uxTaskGetStackHighWaterMark = 1`).

2. **`vTaskDelay(1)` is not "1 ms".** It means "block until the next
   tick interrupt", which can come almost at once or after a full tick.
   In general `vTaskDelay(N)` blocks between N-1 and N tick periods.
   Write `vTaskDelay(pdMS_TO_TICKS(N))` so the code does not depend on
   `configTICK_RATE_HZ`, and use `xTaskDelayUntil()` (needs
   `INCLUDE_xTaskDelayUntil = 1`) for a fixed period.

3. **Forgetting `portYIELD_FROM_ISR`.** Your ISR woke a task but the
   scheduler doesn't know to run it until the next tick. Always:
   ```c
   BaseType_t woken = pdFALSE;
   xSomethingFromISR(..., &woken);
   portYIELD_FROM_ISR(woken);
   ```

4. **Calling task APIs from an ISR.** `vTaskDelay`, `xQueueSend`
   (non-`FromISR`) and friends must not be called from an ISR. The
   ARM_CM0 port does not check for it, so there is no clear error: the
   kernel's lists get corrupted and the crash comes later. Use
   `*FromISR` variants.

5. **Heap fragmentation.** Avoid creating/deleting tasks at runtime.
   Prefer to create all tasks at startup. With `heap_4` and stable
   allocation patterns, fragmentation is rarely an issue; with many
   create/delete cycles of different sizes, it can become one.

6. **Priority assignment as "1 is best".** In FreeRTOS, **higher
   number = higher priority**. Idle is 0. Zephyr and ThreadX use the
   opposite direction (Appendix C).

7. **Using a mutex from an ISR.** Mutexes are not ISR-safe (no
   priority inheritance possible from a non-task context). Use a
   binary semaphore if an ISR needs to signal a task.

8. **Two-tier interrupt mistake**: on M0+, *all* interrupts may call
   `*FromISR` APIs (7.6). The M3+ rule with
   `configMAX_SYSCALL_INTERRUPT_PRIORITY` does not apply here.

### 11.1 Idle hook + low power

Set `configUSE_IDLE_HOOK = 1` and provide:

```c
void vApplicationIdleHook(void) {
    __asm volatile ("wfi");
}
```

The CPU sleeps whenever no task is ready. With `SCR.SLEEPDEEP = 0`,
`wfi` puts the SAMD21 into IDLE sleep (datasheet, PM (Power Manager)
chapter, 16.6.2.8
"Sleep Mode Controller"; the level comes from `PM.SLEEP.IDLE`).

> Check before you rely on it: the SAMD21 datasheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`)
> says SysTick is clocked by CLK_CPU (section 11.1.2), and Table 16-4 "Sleep Mode Overview" says
> the CPU clock stops in every IDLE level. So does the SysTick interrupt
> still wake the core from `wfi`? The datasheet does not say it directly.
> A test on a MKR1000 (die revision D) says yes: SysTick kept counting
> and woke the core in IDLE 0, 1 and 2 (20 `wfi`s took 19-20 ms with a
> 1 ms tick). Confirm on your board: the Module 8 blink must keep its
> rate with this idle hook. Measure the board current with and without
> the hook.

A slower tick rate (e.g. 100 Hz instead of 1 kHz) wakes the CPU less
often. For *real* low power, look into FreeRTOS's **tickless idle**
(Module 12).

---

## Module 12 -- What to integrate next

- **CMSIS-RTOS v2 API**: an RTOS API defined by Arm; Arm's
  `CMSIS-FreeRTOS` project implements it on top of FreeRTOS. Worth
  knowing because some vendor sample code uses it, but the FreeRTOS
  native API is more direct.
- **Tickless idle** (`configUSE_TICKLESS_IDLE = 1`, book Chapter 11):
  the kernel stops the periodic tick while all tasks are blocked and
  sleeps until the next task must wake. The ARM_CM0 port has a built-in
  version (`vPortSuppressTicksAndSleep()` in `port.c`) that reprograms
  SysTick for the long sleep. So the sleep length is limited by the
  24-bit SysTick, and SysTick must keep running while the CPU sleeps
  (it does in IDLE, see 11.1). In STANDBY all clocks stop except those set to
  run in standby (datasheet, 16.6.2.8.2), so for STANDBY you would write
  your own version with a timer that can run there, such as the RTC.
  Before that, read the errata for STANDBY entry with the SysTick
  interrupt enabled (errata document, section 1.5.7) and for wake-up
  (1.5.8, 1.14.2).
- **The WiFi side from the bare-metal course (Module 14)**: the WINC1500
  host driver is event-driven: you register callbacks
  (`registerSocketCallback`) and call `m2m_wifi_handle_events()` in a
  loop (examples in the SAM W25 software programming guide in `docs/`).
  Find in the driver source from which function your callbacks are
  called. Then run that loop in one task, and let the WINC's interrupt
  output (IRQN, the module's interrupt request pin) wake the task (a task notification from the EIC ISR)
  instead of polling.
- **A web server task**: let the socket callbacks post events (accept,
  data received) into a queue, and let a server task block on that
  queue. The single-task HTTP (Hypertext Transfer Protocol: the web
protocol) server from the bare-metal course becomes
  a clean producer/consumer that can handle several sockets.
- **Software timers**: `xTimerCreate` for periodic and one-shot
  callbacks that don't justify a whole task.

Also add now: a **logging framework** (a task that drains a stream
buffer to UART, with severity levels and timestamps) and a
**command-line interface** task that reads UART RX and dispatches
commands.

---

## Appendix A -- Glossary

- **AAPCS** -- Procedure Call Standard for the Arm Architecture. Defines
  which registers a called function may change (r0--r3, r12) and which
  it must preserve (r4--r8, r10, r11, and r9 in some variants). A context
  switch saves all of r4--r11, because it cannot know which variant the
  task code uses.
- **Context switch** -- saving one task's registers and restoring
  another's so the CPU appears to switch threads.
- **EXC_RETURN** -- the special LR value loaded by hardware on
  exception entry; on return, encodes which mode/stack to pop to.
- **Hook** -- a callback function the RTOS calls at well-defined
  points (idle, tick, stack overflow, malloc failure) that you provide.
- **Idle task** -- the always-runnable task at priority 0, runs when
  nothing else can.
- **ISR-safe** -- of an API: callable from interrupt context.
- **MPU** -- Memory Protection Unit. Optional on Cortex-M0+; the SAMD21
  does not have one.
- **MSP** -- Main Stack Pointer. The default SP, used by handler mode.
- **PendSV** -- Pendable Service exception. Software-triggered,
  lowest-priority, used as the context-switch trampoline.
- **Priority inheritance** -- temporary priority boost given to a
  mutex-holding task to prevent priority inversion.
- **Priority inversion** -- bug where a high-priority task is
  effectively delayed by a medium-priority task because a low-priority
  task holds a needed resource.
- **PSP** -- Process Stack Pointer. The alternate SP, used by tasks in
  thread mode under an RTOS.
- **RTOS** -- Real-Time Operating System. An OS whose primary design
  goal is bounded, predictable timing.
- **Scheduler** -- the code that picks the next task to run.
- **SVCall (SVC)** -- supervisor-call exception, used by the current
  ARM_CM0 port to start the first task.
- **Task** -- a thread of execution with its own stack and saved
  context. The unit the scheduler operates on.
- **Task notification** -- lightweight per-task signal; lower
  overhead than a semaphore.
- **TCB** -- Task Control Block. The struct holding one task's
  metadata.
- **Tick** -- the periodic SysTick interrupt that gives the kernel its
  time base.
- **Tickless idle** -- mode where the tick is suppressed during long
  idle periods to save power.
- **Yield** -- voluntary scheduler invocation (`taskYIELD()`); the
  current task lets others run.

---

## Appendix B -- `FreeRTOSConfig.h` field reference

Not exhaustive -- the FreeRTOS documentation has the full list. These
are the fields you'll touch on the MKR1000.

| Field | Meaning | Suggested value here |
|---|---|---|
| `configUSE_PREEMPTION` | Preemptive scheduler | `1` |
| `configCPU_CLOCK_HZ` | Actual CPU clock in Hz | match your clock init |
| `configTICK_RATE_HZ` | Tick frequency | `1000` |
| `configMAX_PRIORITIES` | Number of priority levels | `5` |
| `configMINIMAL_STACK_SIZE` | Idle task stack in **words** (not bytes) | `128` |
| `configTOTAL_HEAP_SIZE` | Heap for tasks/queues/etc. | `(8 * 1024)` to start |
| `configMAX_TASK_NAME_LEN` | Bytes for task names, including the terminating 0 | `10` |
| `configTICK_TYPE_WIDTH_IN_BITS` | Width of `TickType_t` (replaces the older `configUSE_16_BIT_TICKS`; define only one) | `TICK_TYPE_WIDTH_32_BITS` |
| `configENABLE_MPU` | Use the MPU (ARM_CM0 port requires this macro) | `0` (SAMD21 has no MPU) |
| `configASSERT(x)` | What to do when a kernel check fails | keep the template's definition |
| `configCHECK_HANDLER_INSTALLATION` | Check the SVCall/PendSV vectors at scheduler start | `1` (default) |
| `configSUPPORT_DYNAMIC_ALLOCATION` / `configSUPPORT_STATIC_ALLOCATION` | Which create functions exist (7.7) | `1` / `0` to start |
| `configKERNEL_PROVIDED_STATIC_MEMORY` | Kernel provides idle/timer task memory for static allocation | `1` if static allocation is on |
| `configIDLE_SHOULD_YIELD` | Idle yields to equal-priority tasks | `1` |
| `configUSE_TASK_NOTIFICATIONS` | Enable notification API | `1` |
| `configUSE_MUTEXES` | Enable mutex APIs | `1` |
| `configUSE_RECURSIVE_MUTEXES` | Enable recursive mutexes | `0` (rarely needed) |
| `configUSE_COUNTING_SEMAPHORES` | Enable counting semaphores | `1` |
| `configQUEUE_REGISTRY_SIZE` | Number of named queues for debugger | `8` |
| `configUSE_TIME_SLICING` | Round-robin at equal priority | `1` |
| `configUSE_IDLE_HOOK` | Call `vApplicationIdleHook` | `1` |
| `configUSE_TICK_HOOK` | Call `vApplicationTickHook` every tick | `0` initially |
| `configCHECK_FOR_STACK_OVERFLOW` | 0 = off; 1 = check the stack pointer at each switch; 2 = also check a fill pattern at the stack end | `2` |
| `configUSE_MALLOC_FAILED_HOOK` | Call hook on heap exhaustion | `1` |
| `configRECORD_STACK_HIGH_ADDRESS` | Helps with stack inspection | `1` |
| `configUSE_TRACE_FACILITY` | Adds trace info per task | `1` (small cost) |
| `configGENERATE_RUN_TIME_STATS` | Per-task CPU usage | `0` until you need it |
| `configUSE_TIMERS` | Software timer task | `1` |
| `configTIMER_TASK_PRIORITY` | Priority of timer task | one above idle to start |
| `configTIMER_QUEUE_LENGTH` | Outstanding timer commands | `5` |
| `configTIMER_TASK_STACK_DEPTH` | Stack for timer task in words | `configMINIMAL_STACK_SIZE * 2` |
| `INCLUDE_vTaskDelay` | API-inclusion macros (one per func) | enable what you call |
| `INCLUDE_xTaskGetSchedulerState` | Includes `xTaskGetSchedulerState()` | `1` |
| `INCLUDE_uxTaskGetStackHighWaterMark` | Includes the stack measurement function | `1` |
| `configKERNEL_INTERRUPT_PRIORITY` | Not used by the ARM_CM0 port (it sets PendSV and SysTick to the lowest priority itself) | -- |
| `configMAX_SYSCALL_INTERRUPT_PRIORITY` | Not used by the ARM_CM0 port (no BASEPRI on ARMv6-M); used on M3 and larger | -- |

> Action: once your two-task blink works, drop `configTOTAL_HEAP_SIZE`
> from 8 KiB to 4 KiB and see whether anything breaks. Then raise it
> back.

---

## Appendix C -- Practical comparison: the same program in five RTOSes

The same small program -- two threads, one queue -- written in each
kernel's native API (Module 2 has the feature table).

### The program

> Two threads. Thread A wakes every 500 ms and posts a 32-bit counter
> value onto a queue. Thread B blocks on the queue and toggles an LED
> each time a value arrives. (Equivalent in spirit to Module 9 of this
> course -- the producer/consumer.)

The thread bodies are identical in pseudocode:

```
producer():
    n = 0
    forever:
        sleep_ms(500)
        n += 1
        queue_send(q, n)

consumer():
    forever:
        v = queue_receive(q)
        led_toggle()
```

Assume your bare-metal `led_toggle()` exists and works.

### C.1 FreeRTOS (what this course uses)

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"

static QueueHandle_t q;

static void producer(void *arg) {
    uint32_t n = 0;
    (void)arg;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(500));
        n++;
        xQueueSend(q, &n, portMAX_DELAY);
    }
}

static void consumer(void *arg) {
    uint32_t v;
    (void)arg;
    for (;;) {
        xQueueReceive(q, &v, portMAX_DELAY);
        led_toggle();
    }
}

int main(void) {
    board_init();
    q = xQueueCreate(8, sizeof(uint32_t));
    xTaskCreate(producer, "p", 256, NULL, 1, NULL);
    xTaskCreate(consumer, "c", 256, NULL, 1, NULL);
    vTaskStartScheduler();
    for (;;);
}
```

- Dynamic allocation from a heap (`heap_4.c`).
- Tasks are `void(void*)`, never return.
- `pdMS_TO_TICKS` converts ms to scheduler ticks.
- Naming convention (book, section 2.5): a function name starts with its
  return type and the file it lives in. `v` = void, `x` = `BaseType_t`
  or a non-standard type such as a handle, `p` = pointer; so
  `vTaskDelay` returns void and is in `tasks.c`.

### C.2 ChibiOS/RT

```c
#include "ch.h"
#include "hal.h"

static THD_WORKING_AREA(wa_producer, 256);
static THD_WORKING_AREA(wa_consumer, 256);

static mailbox_t mb;
static msg_t mb_buffer[8];

static THD_FUNCTION(producer, arg) {
    uint32_t n = 0;
    (void)arg;
    while (true) {
        chThdSleepMilliseconds(500);
        n++;
        chMBPostTimeout(&mb, (msg_t)n, TIME_INFINITE);
    }
}

static THD_FUNCTION(consumer, arg) {
    msg_t v;
    (void)arg;
    while (true) {
        chMBFetchTimeout(&mb, &v, TIME_INFINITE);
        led_toggle();
    }
}

int main(void) {
    halInit();
    chSysInit();
    chMBObjectInit(&mb, mb_buffer, 8);
    chThdCreateStatic(wa_producer, sizeof(wa_producer),
                      NORMALPRIO, producer, NULL);
    chThdCreateStatic(wa_consumer, sizeof(wa_consumer),
                      NORMALPRIO, consumer, NULL);
    chThdSleep(TIME_INFINITE);
}
```

- **Static** allocation by default: `THD_WORKING_AREA` reserves a
  stack at compile time.
- "Mailbox" instead of "queue"; carries `msg_t` (machine word).
- HAL is bundled with the kernel -- you typically use ChibiOS's HAL
  too, not your own.
- More macros, more compile-time configuration.

### C.3 Zephyr RTOS

```c
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>

K_MSGQ_DEFINE(q, sizeof(uint32_t), 8, 4);

static void producer(void *a, void *b, void *c) {
    uint32_t n = 0;
    while (1) {
        k_msleep(500);
        n++;
        k_msgq_put(&q, &n, K_FOREVER);
    }
}

static void consumer(void *a, void *b, void *c) {
    uint32_t v;
    while (1) {
        k_msgq_get(&q, &v, K_FOREVER);
        led_toggle();
    }
}

K_THREAD_DEFINE(p_id, 512, producer, NULL, NULL, NULL, 5, 0, 0);
K_THREAD_DEFINE(c_id, 512, consumer, NULL, NULL, NULL, 5, 0, 0);

int main(void) { return 0; /* threads start by themselves */ }
```

- Threads and queues defined at **build time** with macros that emit
  static objects. No create calls.
- Three opaque `void*` args per thread (Zephyr's calling convention).
- Priorities: **lower number = higher priority** (opposite of
  FreeRTOS).
- Threads defined with `K_THREAD_DEFINE` start automatically at boot,
  after the delay given in the last argument (here 0).

### C.4 Azure RTOS ThreadX

```c
#include "tx_api.h"

#define STACK_BYTES 1024

static TX_THREAD producer_thread;
static TX_THREAD consumer_thread;
static uint8_t producer_stack[STACK_BYTES];
static uint8_t consumer_stack[STACK_BYTES];

static TX_QUEUE q;
static uint32_t q_storage[8];

static void producer_entry(ULONG arg) {
    uint32_t n = 0;
    (void)arg;
    while (1) {
        tx_thread_sleep(50);  /* 50 ticks; at the default 100 ticks/s => 500 ms */
        n++;
        tx_queue_send(&q, &n, TX_WAIT_FOREVER);
    }
}

static void consumer_entry(ULONG arg) {
    uint32_t v;
    (void)arg;
    while (1) {
        tx_queue_receive(&q, &v, TX_WAIT_FOREVER);
        led_toggle();
    }
}

void tx_application_define(void *first_unused_memory) {
    tx_queue_create(&q, "q", TX_1_ULONG, q_storage, sizeof(q_storage));
    tx_thread_create(&producer_thread, "p", producer_entry, 0,
                     producer_stack, STACK_BYTES, 10, 10,
                     TX_NO_TIME_SLICE, TX_AUTO_START);
    tx_thread_create(&consumer_thread, "c", consumer_entry, 0,
                     consumer_stack, STACK_BYTES, 10, 10,
                     TX_NO_TIME_SLICE, TX_AUTO_START);
}

int main(void) {
    board_init();
    tx_kernel_enter();  /* never returns */
}
```

- Queue items are sized in 32-bit words (`TX_1_ULONG` means each
  message is 1 word).
- Static stacks; you allocate them.
- All kernel objects created from `tx_application_define`, a callback
  invoked once by `tx_kernel_enter`.
- API verbs are very regular: `tx_<object>_<action>`.
- Priorities: 0 is the highest.

### C.5 NuttX (POSIX-style)

```c
#include <stdint.h>
#include <fcntl.h>
#include <pthread.h>
#include <mqueue.h>
#include <unistd.h>

static mqd_t mq;

static void *producer(void *arg) {
    uint32_t n = 0;
    (void)arg;
    for (;;) {
        usleep(500000);
        n++;
        mq_send(mq, (const char *)&n, sizeof(n), 0);
    }
}

static void *consumer(void *arg) {
    uint32_t v;
    (void)arg;
    for (;;) {
        mq_receive(mq, (char *)&v, sizeof(v), NULL);
        led_toggle();
    }
}

int main(int argc, char *argv[]) {
    struct mq_attr a = { .mq_maxmsg = 8, .mq_msgsize = sizeof(uint32_t) };
    mq = mq_open("/q", O_RDWR | O_CREAT, 0666, &a);

    pthread_t pt, ct;
    pthread_create(&pt, NULL, producer, NULL);
    pthread_create(&ct, NULL, consumer, NULL);

    pthread_join(pt, NULL);  /* never returns */
    return 0;
}
```

- POSIX threads + POSIX message queues. **Looks like user-space Linux
  code.**
- If you know Linux, NuttX needs no new vocabulary. The cost: the
  POSIX layer hides where each byte goes, which the other kernels show.

### C.6 Side-by-side observations

| Aspect | FreeRTOS | ChibiOS | Zephyr | ThreadX | NuttX |
|---|---|---|---|---|---|
| Default allocation | Dynamic (heap) | Static | Static | Static (you provide stacks) | Dynamic |
| Priority direction | Higher num = higher prio | Higher num = higher prio | Lower num = higher prio | Lower num = higher prio | Higher num = higher prio (1-255) |
| Thread "starting" | Explicit `xTaskCreate` | Explicit `chThdCreateStatic` | Defined at build time by macros, start at boot | Explicit `tx_thread_create` with `TX_AUTO_START` | Explicit `pthread_create` |
| Queue/mailbox carries | Arbitrary item size | Single `msg_t` (word) | Arbitrary item size | Multiples of `ULONG` | Arbitrary byte buffer |
| API verb style | `xQueueSend`, `vTaskDelay` | `chMBPost`, `chThdSleep` | `k_msgq_put`, `k_msleep` | `tx_queue_send`, `tx_thread_sleep` | `mq_send`, `usleep` |
| HAL bundled? | No -- bring your own | Yes -- ChibiOS HAL | Yes -- device drivers + DT (devicetree) | No | Yes -- POSIX drivers |
| First-class config | `FreeRTOSConfig.h` | `chconf.h` + `halconf.h` | Kconfig | `tx_user.h` | Kconfig |
| Non-blank lines in the listing above | 29 | 33 | 21 | 38 | 32 |

### C.7 Which to pick when -- a take

- **FreeRTOS** if community size and book/docs matter most. Probably
  the right default if you don't have other constraints.
- **ChibiOS** if you want a static resource model and a HAL that comes
  with the kernel. (For the SAMD21, the HAL port is only in the community
  `ChibiOS-Contrib` repo.)
- **Zephyr** if your project will grow into networking/BLE/USB (Universal Serial Bus) at
  some point and you want one ecosystem to bring you there.
  Expect to learn Kconfig and devicetree (devicetree is explained in
  Module 6 of the Linux course).
- **ThreadX** if you appreciate small, regular APIs and don't need a
  huge community.
- **NuttX** if your team has Linux/POSIX experience and the
  project genuinely needs that API surface (mqueues, pthreads,
  /dev nodes).

> Action: pick one alternative (ThreadX has a `cortex_m0` port; RIOT
> already has an `arduino-mkr1000` board), port this same
> producer-consumer to it, and compare:
>  - Binary size (`size -A` on the .elf).
>  - RAM usage (your linker map file).
>  - Worst-case latency from queue post to consumer LED toggle (use
>    a GPIO toggle in the producer right before `*Send` and measure
>    with a logic analyser).
