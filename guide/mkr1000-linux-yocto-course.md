# Embedded Linux and Yocto: a self-guided course

A third course for the same starting point. Where the bare-metal and RTOS
(real-time operating system: one with strict timing) courses lived
on the MKR1000 itself, this one is mostly about a **different machine**
that sits next to it: a Linux-capable SoC (system on chip: processor and
peripherals on one chip) running an OS (operating system) you build.

Same Socratic style. Modules 1-3 answer one question first: *can I run
Linux on my MKR1000?*

---

## Target facts you'll keep referring to

- **MKR1000 hardware**: ATSAMD21G18A, Cortex-M0+ (ARMv6-M), 48 MHz max,
  256 KiB flash, 32 KiB SRAM (static random-access memory: the chip's
  working memory), no MMU (memory management unit: hardware that maps
  virtual to physical addresses), no MPU (memory protection unit:
  hardware that blocks access to memory regions). I/O (input/output) is
  3.3 V and **no pin is 5 V tolerant**.
- **MKR1000 pins you will wire to the Linux board** (source:
  `docs/ABX00004/ABX00004-full-pinout.pdf`):
  - UART (universal asynchronous receiver-transmitter: a simple serial
    link) on Serial1, SERCOM5 (serial communication interface: the
    SAMD21's configurable serial block): TX (transmit) = PB22 (D14),
    RX (receive) = PB23 (D13).
  - I2C (inter-integrated circuit: a two-wire bus between chips) on
    SERCOM2: SDA (serial data) = PA08 (D11), SCL (serial clock) = PA09
    (D12). The board has 4.7 kOhm pull-ups, and the ATECC508A crypto
    chip sits on this bus at address 0x60.
  - SPI (serial peripheral interface: a fast four-wire bus) on SERCOM1:
    COPI (controller out, peripheral in) = PA16 (D8), SCK (serial clock)
    = PA17 (D9), CIPO (controller in, peripheral out) = PA19 (D10).
- **Linux's bare-minimum hardware needs** (Module 1) -- you'll write these
  down as your first exercise.
- **Reference SBC** (single-board computer: a complete computer on one
  board) for this course: Raspberry Pi 4 (BCM2711, 4x Cortex-A72) or
  Pi 5 (BCM2712, 4x Cortex-A76). Pi GPIO (general-purpose input/output:
  pins that software controls) is also 3.3 V and not 5 V tolerant. The
  BeagleBone Black (AM3358, Cortex-A8, 512 MB of RAM, random-access
  memory: the main working memory) is an alternative target. Build your Yocto
  images on a desktop PC (personal computer), not on the board (Module
  11 says why).
- **Documents you will use heavily**:
  1. **Yocto Project documentation** at <https://docs.yoctoproject.org/>,
     including the all-in-one "Mega" Manual (all core manuals on one
     page, good for Ctrl-F) and the separate BitBake User Manual.
  2. **Linux kernel "Documentation/" tree** for the architectures and
     subsystems you touch.
  3. **Raspberry Pi documentation** at
     <https://www.raspberrypi.com/documentation/>, especially
     "Configuration" (UARTs, device tree, `config.txt`).
  4. **The SoC datasheet** of whatever Linux-capable chip you pick. Look
     at its page count and compare it with the SAMD21 datasheet.

> Action 0: open the Yocto documentation start page and look at the list
> of manuals in the left menu: Overview and Concepts, Reference Manual,
> BSP Developer's Guide, Development Tasks Manual, Linux Kernel
> Development Manual, the SDK (software development kit: tools to build
> programs for the target) manual, and the BitBake User Manual. Don't
> read them; just note what exists. Use the version menu at the top to
> select the release you will use (Module 10.3).

---

## Course map

| Part | Module | Topic |
|---|---|---|
| **I. Concepts** | 1 | What Linux needs from hardware (MMU, RAM, storage) |
|                | 2 | Can the MKR1000 run Linux? (the honest answer) |
|                | 3 | Architectures and SoCs for embedded Linux |
| **II. Adding Linux next to the MKR1000** | 4 | Pairing the MKR1000 with a Linux SBC |
|                                          | 5 | Heterogeneous SoCs and Linux remoteproc (loading firmware onto a sibling core) |
|                                          | 6 | Device tree and overlays: how Linux finds your hardware |
|                                          | 7 | Communication channels: UART, SPI, I2C, USB-CDC (universal serial bus, communications device class: a serial port over USB), Ethernet/WiFi |
|                                          | 8 | Worked example: MKR1000 as smart sensor + Pi as host |
| **III. Building an embedded Linux distribution** | 9  | Distribution choices: Yocto, Buildroot, Debian, OpenWrt |
|                                                  | 10 | Yocto concepts: BitBake, layers, recipes, machines, distros, metadata syntax |
|                                                  | 11 | Your first image on a Raspberry Pi (or in QEMU) |
|                                                  | 12 | Custom layers, recipes, devshell, and adding your own software |
| **IV. Going further** | 13 | SoMs (systems on module: small boards with SoC, RAM and flash), custom carrier boards, and when to leave the SBC |
|                       | 14 | Real-time Linux: PREEMPT_RT, Xenomai, and the boundary with the MCU (microcontroller unit: a small chip with processor, memory and I/O) |
| **Appendices** | A | Glossary |
|                | B | Yocto / BitBake cheat-sheet |
|                | C | Reading list and primary sources |

---

## Module 1 -- What Linux needs from hardware

### 1.1 The non-negotiables

1. **A memory management unit (MMU)**, in practice. Normal Linux is
   built around virtual memory. It uses the MMU to give each process
   its own address space, to separate kernel and user memory, and to
   load pages on demand.
   - The mainline kernel *can* be built without an MMU
     (`CONFIG_MMU=n`; such systems used to be called "uClinux"). But
     a no-MMU system has no memory protection between processes and no
     `fork()`, and much ordinary Linux software does not run on it
     unchanged. Read the first page of the kernel's
     `Documentation/admin-guide/mm/nommu-mmap.rst` to see what changes.
     For learning Linux, use a CPU (central processing unit: the
     processor) with an MMU.
2. **Enough RAM.** How much is "enough" depends on the kernel config and
   on what runs in user space, so measure instead of guessing: run
   `free -h` on your Pi after boot, and later compare it with your own
   Yocto image from Module 11.
3. **Enough storage for the kernel and the root filesystem.** For scale:
   the Alpine Linux project says a minimal installation to disk needs
   around 130 MB. You will measure your own Yocto image in Module 11.
4. **A CPU architecture the kernel supports** -- ARMv7-A, ARMv8-A
   (AArch64), x86_64, RISC-V (an open CPU architecture, as RV32 and
   RV64; RISC: reduced instruction set computer), MIPS, PowerPC, others.
   The ARM no-MMU port (Arm: the company and CPU architecture
   behind the Cortex cores; the name once stood for Advanced RISC Machines) supports only ARMv7-M cores
   (Cortex-M3/M4/M7);
   there is no ARMv6-M (Cortex-M0/M0+) support. You can check this
   yourself: look for `ARM_SINGLE_ARMV7M` and `CPU_V7M` in the kernel's
   `arch/arm/Kconfig` and `arch/arm/mm/Kconfig`.
5. **Drivers for the chip's peripherals** -- a boot loader (often
   **U-Boot**) and kernel drivers for the SoC's UART/MMC (MultiMediaCard:
   the interface for memory cards and similar storage)/USB/Ethernet/etc.
   This is what an SoC vendor's **BSP** (Board Support Package)
   provides.

### 1.2 The boot chain

A typical Linux SoC boots in stages, each more capable than the last:

![A typical embedded Linux boot chain](diagrams/linux-boot-chain.svg){width=100%}

Compare with the MKR1000's "reset vector -> Reset_Handler -> main": the
same idea (each stage hands control to the next), but each stage is much
bigger.

The Raspberry Pi does not follow this example exactly. On Pi 4 and Pi 5
the second stage is a bootloader stored in an SPI EEPROM (electrically
erasable programmable read-only memory: a small memory chip that keeps
data without power) on the board,
and by default no U-Boot is involved.

> Action: read "EEPROM boot flow" in the Raspberry Pi documentation
> ("Raspberry Pi hardware" section) and draw the Pi 4 boot chain in the
> same style as above. Which file on the SD (Secure Digital: the memory
> card format) card does the firmware read
> before the kernel starts?

> Action: write down the five-item "needs" list above on paper and
> annotate, next to each, what your MKR1000 hardware has. That answers
> Module 2.

---

## Module 2 -- Can the MKR1000 run Linux?

**No.** The reasons matter more than the answer.

### 2.1 Concrete reasons

- **No MMU.** The Cortex-M0+ has no MMU. ARM allows an optional MPU
  (much simpler than an MMU) on the M0+, but the SAMD21 does
  not have one. Even an MPU would not give Linux its process model.
- **No kernel support for the core.** As Module 1.1 showed, the ARM
  no-MMU port covers ARMv7-M, not the ARMv6-M Cortex-M0+.
- **32 KiB SRAM.** Compare this with the `free -h` result from your Pi.
- **256 KiB flash.** On a Raspberry Pi 4 with Raspberry Pi OS, run
  `ls -l /boot/firmware/kernel8.img` and compare the kernel size with
  the MKR1000's flash.
- **Single core, 48 MHz max.** Linux on this would be very slow even if
  it fit.

### 2.2 What about no-MMU Linux on other microcontrollers?

The mainline kernel supports no-MMU systems on several architectures.
For example, `arch/arm/configs/stm32_defconfig` builds a kernel without
an MMU for STM32 Cortex-M parts with external RAM, and RISC-V has a
no-MMU option too. This is a specialist niche; for learning Linux, still
use a target with an MMU (Module 1.1).

### 2.3 What about putting an "OS-like" thing on the MCU?

That is what the RTOS course does. FreeRTOS, with tasks, queues and
semaphores, is the right-sized "operating system" for this hardware.

### 2.4 So how do you actually "add Linux"?

Two architectural choices:

1. **Replace** the MKR1000 with a Linux-capable board for the
   higher-level work, and either drop the MKR1000 or keep it as a
   peripheral.
2. **Pair** the MKR1000 with a small Linux SBC sitting next to it on
   the same PCB (printed circuit board) or breadboard. The MCU handles
   real-time I/O; the Linux side handles networking, storage, UI (user
   interface), and anything that
   benefits from a full OS.

The rest of this course assumes pairing.

---

## Module 3 -- Architectures and SoCs for embedded Linux

A non-exhaustive map, aimed at hobby to light-industrial use. The core
types below are taken from the CPU nodes in the mainline kernel's
device trees (`arch/arm/boot/dts/` and `arch/arm64/boot/dts/`), which
is also a good place for you to check any chip you consider.

### 3.1 ARM Cortex-A (the dominant choice)

| Class | Examples | Where they show up |
|---|---|---|
| **Cortex-A7 / A8 / A9** | Allwinner H3 (A7), TI AM335x (A8), NXP i.MX6 (A9) | older SBCs (BeagleBone Black uses the AM3358) |
| **Cortex-A53 / A55** | Broadcom BCM2837 (A53), Rockchip RK3328 (A53), NXP i.MX 8M Mini (A53) | Raspberry Pi 3, many mid-range SBCs |
| **Cortex-A72 / A76** | Broadcom BCM2711 (A72), BCM2712 (A76), Rockchip RK3588 (4x A76 + 4x A55) | Raspberry Pi 4 and Compute Module 4, Raspberry Pi 5 and Compute Module 5, RK3588 boards |
| **Cortex-A + Cortex-M on one die** | ST STM32MP15 (A7 + M4), NXP i.MX 8M Mini (A53 + M4), NXP i.MX 8M Plus (A53 + M7), TI AM62x (A53 + M4F) | "heterogeneous" SoCs: A-cores run Linux, the M-core runs an RTOS or bare-metal code |

> Action: bookmark the vendor pages for the STM32MP15 and the
> i.MX 8M Mini. Both put Linux and an RTOS on the same chip: the
> pairing from Module 2.4 on one die instead of two boards.

### 3.2 RISC-V

Linux runs on RISC-V. Some boards with device trees in the mainline
kernel (`arch/riscv/boot/dts/`):

- **SiFive HiFive Unleashed / Unmatched**.
- **StarFive VisionFive 2** (JH7110 SoC).
- **BeagleV-Ahead** (T-Head TH1520 SoC).
- Boards with the **Allwinner D1** SoC.

The RISC-V ecosystem (drivers, BSPs, support for the GPU, the graphics
processing unit) is younger than
ARM's. Pick ARM for productivity; pick RISC-V for learning the
architecture. Check a board's current availability on the vendor page
before you buy.

### 3.3 x86_64

Embedded x86 still exists -- Intel Atom, AMD Ryzen Embedded -- but the
hobby/SBC market is mostly ARM. Choose x86 if you need PC-compatible
hardware (existing PCIe (Peripheral Component Interconnect Express: a
fast bus for add-in cards) peripherals, Windows compatibility, mature
graphics drivers).

### 3.4 Hobby-friendly SBCs to consider

| Board | SoC | RAM | Strengths | Weaknesses |
|---|---|---|---|---|
| **Raspberry Pi 4** | BCM2711 (4x A72) | 1, 2, 3, 4 or 8 GB | Large community, supported by Yocto (`meta-raspberrypi`) and Buildroot | Boot firmware is closed source |
| **Raspberry Pi 5** | BCM2712 (4x A76) | 1, 2, 4, 8 or 16 GB | Faster; same software support | UART and boot details differ from Pi 4 (Module 6.4) |
| **Raspberry Pi Zero 2 W** | RP3A0 (4x A53, 1 GHz) | 512 MB | Tiny form factor; runs full Pi OS | Limited RAM |
| **BeagleBone Black** | AM3358 (A8) | 512 MB | Good for Yocto learning, TI BSP layer (`meta-ti-bsp`), two PRU (programmable real-time unit: a small real-time core in TI chips) cores on-chip | Old and slow |
| **BeagleV-Ahead / BeagleV-Fire** | TH1520 / Microchip PolarFire SoC | check vendor page | RISC-V learning | Fewer guides |
| **RK3588 boards** (Radxa, Orange Pi, others) | RK3588 / RK3588S | varies by board | Powerful, AArch64 | Vendor BSP quality varies; closed "blob" drivers |
| **NXP i.MX 8M Mini EVK** (evaluation kit) | i.MX 8M Mini | check vendor page | Industrial chip; vendor Yocto BSP | Costlier than hobby SBCs |
| **ST STM32MP157F-DK2** | STM32MP157 (2x A7 + M4) | check vendor page | A-core + M-core on one die; ST Yocto layer (`meta-st-stm32mp`) | ST-specific; smaller community |

### Recommendation for this course

**Raspberry Pi 4** (or Pi 5) as your Linux target. Reasons:

- Easy to get.
- Yocto, Buildroot, Debian, and Pi OS all support it.
- Lots of documentation from the vendor.
- Use it as the **target**. Use a desktop PC as the Yocto **build
  host** (Module 11.1 lists what a build host needs).

If you want a more "industrial Linux + MCU" feel, **BeagleBone Black**
is a good alternative target because the AM3358 has two on-die PRUs
(small real-time cores) and TI provides a Yocto BSP layer for it.

---

## Module 4 -- Pairing the MKR1000 with a Linux SBC

Your physical setup, conceptually:

![Pairing a Linux board with the MKR1000](diagrams/linux-pi-mkr1000.svg){width=70%}

Why this split is interesting:

- **MCU**: deterministic timing, low-latency interrupt handling,
  low-power, owns the hardware peripherals it's wired to.
- **Linux side**: full networking stack, large storage, a process
  model, your favourite language ecosystem.

Where each task belongs (rough guidance, not hard limits):

| Task | MCU | Linux |
|---|---|---|
| 50 kHz motor control loop | yes | no -- scheduling jitter |
| HTTPS (Hypertext Transfer Protocol Secure: encrypted web traffic) to a cloud service | no (too little RAM for comfort) | yes |
| Reading an SPI ADC (analog-to-digital converter: measures a voltage as a number) at 10 kHz with exact timing | yes | possible, but timing is hard to guarantee |
| Storing 6 months of telemetry | no | yes |
| Driving a colour display over HDMI (High-Definition Multimedia Interface: digital video connector) | no | yes |

### Physical interfaces

- **UART**: simplest. Pi GPIO 14 (TXD, transmit data; header pin 8) ->
  MKR1000 RX (PB23, D13); Pi GPIO 15 (RXD, receive data; header pin 10)
  <- MKR1000 TX (PB22,
  D14). Both sides are 3.3 V, so **no level shifter is needed**.

  ![UART wiring between the Pi header and the MKR1000](diagrams/sch-pi-mkr-uart.svg){width=80%}

- **SPI** with the Pi as host (master) and the MKR1000 as client
  (slave): faster than UART, useful when the MCU is a sensor frontend.
  The SAMD21 SERCOM supports client operation. Question: in SPI client
  mode, which SERCOM pad must carry SS (slave select: the line that
  selects the client)? Which MKR1000 pin is that pad
  for SERCOM1, and is it on the header? (Pinout PDF.) What does your
  answer mean for this option?
- **I2C** with the Pi as host and the MKR1000 as client: medium speed,
  several devices on two wires. Two questions before you wire it:
  which address may your MKR1000 client *not* use, and what total
  pull-up resistance do you get when the Pi's 1.8 kOhm pull-ups and the
  MKR1000's 4.7 kOhm pull-ups are both on the bus? Is that still within
  what the I2C specification and the SAMD21 pins allow?
- **USB**: a cable between a Pi USB host port and the MKR1000's USB
  port. The SAMD21 has a native USB device controller and no USB-UART
  bridge chip. So the MKR1000 appears as a serial device
  (`/dev/ttyACM*`) only while the bootloader or an Arduino sketch is
  running. Your own bare-metal firmware shows nothing on USB until you
  write (or port) a USB device stack with the CDC class. Start with the
  UART on the pins.
- **Ethernet / WiFi**: high speed, fully decoupled. The MCU runs a
  small TCP (Transmission Control Protocol: reliable byte stream over a
  network) server (Module 14 of the bare-metal course); the Pi is
  just another network client.

### Voltage and grounding

- Pi GPIO is **3.3 V and not 5 V tolerant** (Raspberry Pi
  documentation, "GPIO"). MKR1000 I/O is **3.3 V and not 5 V tolerant**
  either. The two boards can be connected directly. Never connect a
  5 V signal to either one.
- **Tie the grounds together** -- always. A missing ground connection
  can appear to work and then fail at random.

> Action: pick one channel (start with UART) and prove a "ping" round
> trip. Pi sends `"hello\n"`, MCU answers `"world\n"`. (Module 6.4 shows
> how to free the Pi's UART first.)

---

## Module 5 -- Heterogeneous SoCs and Linux remoteproc

Module 4 paired **two boards** over UART/SPI/I2C. The second
architecture is **one chip with two kinds of CPU on the same die**. The Linux side runs on Cortex-A cores;
an MCU-class sibling (Cortex-M, Cortex-R, or a smaller core) sits on
the same SoC and runs your real-time firmware. Linux loads, starts,
stops, and talks to that sibling through a kernel subsystem called
**remoteproc**.

**remoteproc cannot flash the MKR1000 from a Pi** (5.6 says why). But
the *idea* of the MKR1000's blink translates directly to "blink firmware
running on the M4 core of an STM32MP15" -- and *that* is what
remoteproc loads.

You can read this module without the hardware; running the example
needs it.

### 5.1 What remoteproc is, and what it isn't

**Remoteproc** = "remote processor framework" in the mainline Linux
kernel (`drivers/remoteproc/`, documented in
`Documentation/staging/remoteproc.rst`). It provides:

1. **Loading** a firmware image (an ELF file, usually with a *resource
   table*; ELF: Executable and Linkable Format, the standard file format
   for programs) onto a non-Linux sibling core.
2. **Starting and stopping** that core from user space through sysfs
   (`/sys/class/remoteproc/.../state`).
3. **Shared-memory communication** with it through a companion
   subsystem called **rpmsg** (remote processor messaging; virtio rings
   in shared memory), set up
   when the firmware declares a virtio device (`vdev`) in its resource
   table.

![remoteproc and rpmsg on a heterogeneous SoC](diagrams/linux-remoteproc.svg){width=100%}

What remoteproc *is not*:

- Not a way to talk to an **external** chip over a cable. For that
  you use bossac (USB), OpenOCD (SWD, Serial Wire Debug: the two-wire
  debug interface of ARM chips), or a custom flasher.
- Not a hypervisor. The sibling core runs on its own after start;
  Linux doesn't share its CPU.
- Not available for every chip that *has* a coprocessor. Each SoC needs
  its own remoteproc *driver*. Many are in the mainline kernel; some
  exist only in a vendor kernel.

### 5.2 SoCs where this applies

| SoC | Linux cores | Sibling core(s) |
|---|---|---|
| **ST STM32MP15** | 1 or 2x Cortex-A7 | 1x Cortex-M4 |
| **NXP i.MX 8M Mini / 8M Nano / 8M Plus** | Cortex-A53 | Cortex-M4 (Mini) or Cortex-M7 (Nano, Plus) |
| **TI AM62x** | Cortex-A53 | Cortex-M4F, plus a Cortex-R5F |
| **TI AM335x** (BeagleBone Black) | 1x Cortex-A8 | 2x PRU (TI's own real-time core with its own instruction set) |

Note: the ST **STM32MP13** has only a Cortex-A7 and no M-core, so it is
not a remoteproc target.

> Action: open the list of files in the kernel's `drivers/remoteproc/`
> and find the driver for each row of the table. (Hint: search the
> drivers for the SoC name or for the `compatible` strings in the SoC's
> device tree.)

The Raspberry Pi 4/5 has **no remoteproc sibling you can use**: there
is no remoteproc driver for it in the kernel, and Raspberry Pi does not
document a core for your own firmware. If you want to play with this on
hardware, the **STM32MP157F-DK2** and the **BeagleBone Black** (PRUs)
are two common dev boards.

### 5.3 What a firmware image for remoteproc looks like

Almost the same as your bare-metal blink, with three additions:

1. **Built for the sibling core's ISA** (instruction set architecture:
   the instructions a CPU understands), not the Linux side. If the
   sibling is a Cortex-M4, you compile with `-mcpu=cortex-m4 -mthumb`
   (most of your bare-metal toolchain knowledge carries over).
2. **Linked against the sibling core's memory map**, which is typically
   on-chip SRAM plus a few **carveouts** in the SoC's main DDR (double
   data rate memory: the external main RAM) that
   Linux reserves for the M-core. The device tree describes these.
3. **Contains a resource table**: a special ELF section,
   `.resource_table`, holding a C struct that tells remoteproc what the
   firmware needs, for example:
   - memory carveouts (size, device address, physical address),
   - an rpmsg virtio device (and its ring sizes),
   - a trace buffer for log text that Linux can read.

The resource table is the only really "new" concept compared with your
bare-metal build. Whether firmware *without* a resource table is
accepted depends on the SoC driver: the STM32 driver only prints a
warning. Read `stm32_rproc_parse_fw()` in `drivers/remoteproc/stm32_rproc.c`
to see this.

A minimal resource table with one trace buffer (tested: compiles with
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb` against the header of
OpenAMP, Open Asymmetric Multi-Processing):

```c
/* resource_table.c */
#include <stddef.h>
#include <stdint.h>
#include <openamp/remoteproc.h>   /* from OpenAMP */

#define TRACE_BUF_SIZE 1024
char trace_buf[TRACE_BUF_SIZE];   /* your firmware writes log text here */

struct my_resource_table {
    struct resource_table base;
    uint32_t offset[1];           /* one entry per resource */
    struct fw_rsc_trace trace;
} __attribute__((packed));

__attribute__((section(".resource_table"), used))
struct my_resource_table resource_table = {
    .base = {
        .ver      = 1,
        .num      = 1,            /* one resource follows */
        .reserved = {0, 0},
    },
    .offset = { offsetof(struct my_resource_table, trace) },
    .trace = {
        .type     = RSC_TRACE,
        .da       = (uint32_t)trace_buf,  /* address as the M4 sees it */
        .len      = TRACE_BUF_SIZE,
        .reserved = 0,
        .name     = "trace",
    },
};
```

The table format is defined by the kernel (`include/linux/rsc_table.h`
in current kernels; older kernels have it in
`include/linux/remoteproc.h`). In the kernel's version, each entry
starts with a separate header struct that holds `type`; OpenAMP's
`remoteproc.h` puts `type` directly into each entry struct, as above.
The bytes in memory are the same. Don't write a real table from
scratch -- start from your SoC vendor's example. For the STM32MP157
DK2, ST's `STM32CubeMP1` package has one in
`Projects/STM32MP157C-DK2/Applications/OpenAMP/OpenAMP_TTY_echo/`
(`Src/rsc_table.c`).

> Question: after the firmware runs, where does Linux show the text in
> the trace buffer? (Hint: look for `trace%d` in
> `drivers/remoteproc/remoteproc_core.c` and for debugfs in
> `remoteproc_debugfs.c`.)

### 5.4 The blink-on-an-M4-via-remoteproc walkthrough

The STM32MP15 counterpart of "flash blink onto the MKR1000 with
bossac".

#### a. Build the M4 firmware

Cross-compile your blink for the M4. The toolchain is the same
`arm-none-eabi-gcc` you've been using:

```bash
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfloat-abi=hard \
    -ffreestanding -nostdlib -nostartfiles \
    -T m4.ld \
    startup.S main.c resource_table.c \
    -o blink-m4.elf
```

`m4.ld` is the M4 side's linker script. ST's OpenAMP example above
contains one (`STM32CubeIDE/CM4/STM32MP157CAAX_RAM.ld`); read where it
places code and data, and how it keeps the resource table.

Question: with `-mcpu=cortex-m4 -mfloat-abi=hard`, which FPU
(floating-point unit) does GCC (GNU Compiler Collection) assume? (Compile any file and run `arm-none-eabi-readelf -A` on the
object.)

#### b. Copy the ELF to the Linux side

Either by including it in your Yocto image (Module 12) at
`/lib/firmware/blink-m4.elf`, or by copying it after the fact:

```bash
scp blink-m4.elf root@stm32mp1:/lib/firmware/
```

`/lib/firmware/` is one of the directories the kernel's firmware loader
searches (`Documentation/driver-api/firmware/fw_search_path.rst`).

#### c. Tell remoteproc which firmware to load

```bash
# On the STM32MP15, find your remoteproc and check its name:
ls /sys/class/remoteproc/
cat /sys/class/remoteproc/remoteproc0/name

# Point it at the firmware (the core must be stopped):
echo blink-m4.elf > /sys/class/remoteproc/remoteproc0/firmware

# Start it:
echo start > /sys/class/remoteproc/remoteproc0/state

# Stop it:
echo stop > /sys/class/remoteproc/remoteproc0/state
```

These files are documented in the kernel's
`Documentation/ABI/testing/sysfs-class-remoteproc`. If the M4
firmware is allowed to use the GPIO of the LED (light-emitting diode),
the LED blinks, and the
Linux side keeps running normally. Question: on the STM32MP15, which
side decides whether a peripheral belongs to Linux or to the M4? Look
it up in ST's documentation for the board.

#### d. (Optional) Add rpmsg so Linux and M4 can talk

Declare an `RSC_VDEV` virtio device in the resource table -- the rings
live in memory shared by both sides. After `start`, Linux creates rpmsg
devices, depending on the kernel config: for example `/dev/ttyRPMSG0`
(the `rpmsg_tty` driver) or `/dev/rpmsg_ctrl0` (the `rpmsg_ctrl`
driver). On the M4 side, the OpenAMP library provides the matching API
(application programming interface: the functions your code calls).
ST's `OpenAMP_TTY_echo` example shows both halves.

Mental model:

- **remoteproc** = loader and lifecycle control.
- **rpmsg** = messages between Linux and the sibling, on top of a
  shared-memory virtio queue.
- **OpenAMP** = the C library on the sibling side that implements
  the other half of rpmsg.

### 5.5 Why this matters for your MKR1000 journey

The patterns transfer to a Pi-plus-MKR1000 setup:

- **Same firmware mental model**: vector table, linker script,
  startup, register pokes. The bare-metal course's Modules 5-11 are
  the skill set.
- **Same "MCU runs real-time, Linux handles everything else" split.**
  The boundary just moves from "two boards over UART" to "two cores
  over shared memory."
- **When to move from MKR1000 + Pi to a single STM32MP15 / i.MX 8M
  Mini**: when the latency, pin count, or cost of two chips becomes
  worse than the complexity of one heterogeneous chip.

> Action (after Module 11): ST's Yocto layer is `meta-st-stm32mp`
> (on GitHub, under STMicroelectronics). Read its README and the
> machine file `conf/machine/stm32mp15-disco.conf` (the STM32MP157F-DK2
> board). Which other layers does it need? Which of its branches matches
> your Yocto release? Building an image for this machine without owning
> the board is a good exercise in reading a vendor BSP.

### 5.6 Common confusions

- **"Why can't I remoteproc-load my MKR1000?"** Because remoteproc
  works over the SoC's internal buses and memory -- the MCU has to be a
  sibling core of the Linux CPU on the same chip. An external chip on
  USB is a peripheral, not a sibling. Use bossac instead.
- **"Why is my resource table missing in the loaded ELF?"** The linker
  script does not place the section, or `--gc-sections` discarded it.
  Use `KEEP(*(.resource_table))` in the linker script, and check the
  result with `arm-none-eabi-objdump -h`.

---

## Module 6 -- Device tree and overlays: how Linux finds your hardware

You wired the Pi's TXD to the MKR1000's RXD in Module 4. You boot the Pi.
You type `ls /dev/tty*` and ... the UART you expect isn't there, or it is
but `picocom` shows nothing. The cause is usually the **device tree**.
On Arduino, peripherals just "exist"; on Linux they do not.

### 6.1 Why device tree exists

On an MCU your firmware *knows* the SoC's register addresses from a
header file.

A Linux kernel has the opposite problem: one compiled kernel binary
should boot on many boards. For example, the mainline arm64 `defconfig`
enables the Raspberry Pi's Broadcom SoCs, NXP i.MX chips and ST chips
in the same kernel image. So the kernel cannot have one board's
hardware hard-coded. It needs a **description of the hardware at boot
time**: "this board has a UART at address X with IRQ (interrupt
request: the number of its interrupt line) Y connected to
pins A and B; an I2C controller at address Z with these devices at
addresses N, M; ..."

That description is the **device tree**. It's a structured text file
(`.dts`, "device tree source"), compiled by `dtc` (device tree compiler)
into a binary blob (`.dtb`, "device tree blob") that the boot loader
hands to the kernel on every boot. The kernel walks the tree, finds
drivers matching each `compatible` string, and binds them to the
hardware described.

You can read your running Pi's device tree. On a Pi 4:

```
ls /proc/device-tree/
cat /proc/device-tree/soc/serial@7e201000/compatible
```

`/proc/device-tree` shows the live tree the kernel booted with. Each
directory is a node; each file is a property. (The node names differ
on a Pi 5: find its UART nodes yourself.)

### 6.2 What an overlay is

A **device tree overlay** (`.dts` source that compiles to a `.dtbo`
blob) is a small fragment that **patches** the base device tree at boot.
Overlays let you switch on and configure hardware **without rebuilding
the kernel or the base DT (device tree)**:

- "Enable the I2C bus on GPIO 2/3." (Off by default on the Pi.)
- "Disable Bluetooth so the PL011 UART is free for your use."
- "Add an SPI display connected on bus 0, chip-select 0, with this
  reset pin."
- "Add an EEPROM at I2C address 0x50."

The base DT describes the SoC and PCB; overlays describe the optional
peripherals. Without them you'd need a different base DT for every
peripheral combination. You can stack several overlays on one boot.

### 6.3 The Raspberry Pi's overlay system: the easiest case

The Raspberry Pi firmware reads `config.txt` from the boot partition
(mounted at `/boot/firmware/` in current Raspberry Pi OS) before Linux
starts. It loads the base DT for the model, then applies any overlays
you've listed. Many pre-built overlays ship with Raspberry Pi OS in
`/boot/firmware/overlays/`, and `/boot/firmware/overlays/README`
describes each one and its parameters.

Typical lines you'd add to `config.txt` (each checked against the
overlay README):

```
# Disable Bluetooth so UART0 (PL011) is on GPIO 14/15 (Pi 3/4)
dtoverlay=disable-bt

# Enable the I2C bus on GPIO 2/3 (a base-DT parameter)
dtparam=i2c_arm=on

# Enable SPI bus 0
dtparam=spi=on

# Add a 1-Wire bus (e.g. for a DS18B20 sensor) on GPIO 4
dtoverlay=w1-gpio,gpiopin=4

# An overlay with a parameter: SPI1 with its chip select on GPIO 18
dtoverlay=spi1-1cs,cs0_pin=18
```

Reboot, and the kernel sees the new hardware.

### 6.4 Practical example: free the Pi's UART to talk to the MKR1000

The scenario from Module 4: Pi GPIO 14/15 to MKR1000 RX/TX.

The details depend on the Pi model. Read "Configure UARTs" in the
Raspberry Pi documentation ("Configuration" -> "Interfaces") first.
The short version, from that page:

- The Pi has two kinds of UART: the full-featured **PL011** and the
  simpler **mini UART**. The mini UART's baud rate is derived from the
  VPU (the processor of the Pi's VideoCore graphics block) core clock,
  so it changes when the core clock changes.
- On **Pi 3 and Pi 4** (and Zero W / Zero 2 W) the PL011 (`UART0`) is
  connected to the on-board Bluetooth chip by default, and the mini
  UART is on GPIO 14/15.
- On **Pi 5** there is no mini UART. The Linux console is on a separate
  3-pin debug header (`UART10`), and `UART0` on GPIO 14/15 is enabled
  with an overlay. Question for Pi 5 owners: which overlay in
  `overlays/README` enables UART0 on GPIO 14/15?

For a **Pi 4**, you want the PL011 on GPIO 14/15. Two options:

**Option A: keep Bluetooth, move it to the mini UART.**
```
# /boot/firmware/config.txt
dtoverlay=miniuart-bt
```
The Pi documentation says you must also fix the VPU core clock for
this. Look up which setting it names, and why.

**Option B: disable Bluetooth, give the PL011 to GPIO 14/15.**
```
# /boot/firmware/config.txt
dtoverlay=disable-bt
```
The documentation also tells you to disable the `hciuart` service in
this case (`sudo systemctl disable hciuart`).

Next, the **serial console**: by default the primary UART carries the
Linux console (kernel messages and a login shell). Your MKR1000 must
not receive that. Use `sudo raspi-config` -> Interface Options ->
Serial Port: answer **No** to "login shell over serial" and **Yes** to
"serial port hardware enabled". (Only disabling the getty service is
not enough, because the kernel also sends its boot messages to the
console.)

Reboot. Now `/dev/ttyAMA0` is the PL011 on GPIO 14/15, and
`/dev/serial0` (a link that Raspberry Pi OS creates for the primary
UART) points to it. `picocom -b 115200 /dev/serial0` talks directly to
your MKR1000.

The serial console also works the other way round: if
you connect the Pi's GPIO 14/15 to a PC through a 3.3 V USB-UART
adapter and leave the console enabled, you see the Pi's boot messages
and get a login shell even when the network or HDMI does not work.
This is the Pi's debug UART. You will want it in Module 11, when your
first Yocto image boots.

> Action: do this on your Pi. Run your polled UART driver from bare-metal
> Module 11 on the MKR1000 and make it send back every byte it receives.
> On the Pi, open `picocom -b 115200 /dev/serial0` and type. When your
> typing comes back, the two boards *talk*. If you see garbage, check
> the baud rate on both sides first.

### 6.5 Writing your own overlay

For a peripheral without a shipped overlay, write your own. The
minimum useful file (tested: compiles with `dtc`
1.8.1):

```
// my-eeprom.dts
/dts-v1/;
/plugin/;

/ {
    compatible = "brcm,bcm2835";  // works for all Raspberry Pi models

    fragment@0 {
        target = <&i2c_arm>;      // the Pi's I2C bus on GPIO 2/3
        __overlay__ {
            #address-cells = <1>;
            #size-cells = <0>;
            status = "okay";

            eeprom@50 {
                compatible = "atmel,24c32";
                reg = <0x50>;
                pagesize = <32>;
            };
        };
    };
};
```

Read this top-down:

- `/dts-v1/; /plugin/;` -- header tags saying "this is device-tree
  source, version 1, meant as a plugin/overlay."
- `compatible` at the top -- which platform the overlay is for. The Pi
  documentation says `brcm,bcm2835` works for all Pi models;
  `brcm,bcm2711` is for overlays that need Pi 4 features.
- `fragment@N` -- one patch to apply. Number fragments from 0 without
  gaps; one overlay can have several.
- `target = <&i2c_arm>` -- "patch the node with the label `i2c_arm` in
  the base tree." The label must exist in the base DT. `i2c_arm` is a
  label the Pi firmware provides for the I2C bus that belongs to the
  Arm CPU (Pi documentation, "Board-specific labels and parameters").
  On other boards you find labels in the SoC's `.dtsi` files in the
  kernel tree (`arch/arm/boot/dts/<vendor>/` or
  `arch/arm64/boot/dts/<vendor>/`).
- `__overlay__` -- the contents to merge into the target node.
- `compatible = "atmel,24c32"` -- the string the kernel matches
  against driver tables. Every kernel driver registers a list of
  these. The device tree bindings in the kernel
  (`Documentation/devicetree/bindings/`) list the allowed strings and
  properties; this one is in `eeprom/at24.yaml`.
- `reg = <0x50>` -- the device's address on the parent bus (here the
  7-bit I2C address).

The grammar behind this, from the Devicetree Specification v0.4
(<https://www.devicetree.org/specifications/>), chapter 6 "Devicetree
Source (DTS) Format":

| Construct | Form | Spec section |
|---|---|---|
| Node | `[label:] node-name[@unit-address] { properties, then child nodes };` | 6.3 |
| Property | `name = value;`, or `name;` for an empty value | 6.3 |
| String value | `"atmel,24c32"` (in double quotes) | 6.3 |
| Cell value | `<0x50>`, `<17 0xc>`: 32-bit numbers in angle brackets | 6.3 |
| Reference | `<&label>`: the node that carries `label:` | 6.2, 6.3 |
| Several values | `compatible = "ns16550", "ns8250";` | 6.3 |

Two rules that trip people up: every node and every property ends with
`;`, also after the closing `}`. And the unit address in the node name
must match the first address in its `reg` property (2.2.1 "Node
Names"): `eeprom@50` goes with `reg = <0x50>`.

Compile and install:

```
dtc -@ -I dts -O dtb -o my-eeprom.dtbo my-eeprom.dts
sudo cp my-eeprom.dtbo /boot/firmware/overlays/
echo "dtoverlay=my-eeprom" | sudo tee -a /boot/firmware/config.txt
sudo reboot
```

Question: run `fdtdump my-eeprom.dtbo` and look for the
`__fixups__` node. What is it for, given that `i2c_arm` is not defined
in your file?

After boot, the `at24` driver should bind to the device, and
`ls /sys/bus/i2c/devices/` lists it as `1-0050`. Run `i2cdetect -y 1`:
it shows `UU` at 0x50 instead of `50`. Read `man i2cdetect` to find out
why.

#### Common dtc error symptoms and what they mean

All of these were reproduced with dtc 1.8.1 on `my-eeprom.dts`:

- **`Error: my-eeprom.dts:18.17-25 syntax error`** (often with
  `Lexical error: ... Unexpected 'pagesize'`) -- a `;` is missing. dtc
  reports the line *after* the mistake: here the `;` after
  `reg = <0x50>` on line 17 was removed.
- **`Lexical error: ... Unexpected 'okay'`** -- a string without double
  quotes (`status = okay;`).
- **`ERROR (phandle_references): /fragment@0: Reference to non-existent
  node or label "i2c_arm"`** -- `/plugin/;` is missing, so dtc treats
  the file as a complete tree and wants every label defined in it.
- **`Warning (unit_address_vs_reg): ... node has a unit name, but no reg
  or ranges property`** -- a misspelled `__overlay__`: dtc sees an
  ordinary node called `fragment@0` with nothing that matches the `@0`.
- **No message at all, but the device never appears** -- dtc accepts a
  misspelled target label (`<&i2c_armm>`) and a unit address that does
  not match `reg`. Look at `fdtdump` output for the first case: why can
  dtc not know that the label is wrong?

> Action: pick any I2C device you have lying around (a real EEPROM, a
> temperature sensor, a tiny OLED (organic LED) display) and write an
> overlay for it, in four steps. No C code is needed.

**Step A -- find the driver.** Find the `compatible` string of the
device's driver: search `Documentation/devicetree/bindings/` in the
kernel source for the chip name. Read the binding file: which
properties are `required`?

> Check: `grep -rn '"<your compatible string>"' drivers/` in the kernel
> source finds the driver's match table.

**Step B -- write and compile.** Copy `my-eeprom.dts`, then change the
node name, `compatible`, `reg` and the required properties.

> Check: `dtc -@ -I dts -O dtb` exits without a message, and `fdtdump`
> of the `.dtbo` shows your node inside `__overlay__` and `i2c_arm` in
> `__fixups__`.

**Step C -- load it.** Install it on the Pi as shown above and reboot.

> Check: `find /proc/device-tree -name '<node-name>@<address>'` finds
> your node in the live tree. If not, the overlay was not applied:
> check the `dtoverlay=` line and the file name in `overlays/`.

**Step D -- driver bound.**

> Check: `ls /sys/bus/i2c/devices/` lists `1-00<address>`, and the
> driver's directory under `/sys/bus/i2c/drivers/` lists it too. If the
> node is in the tree (step C) but no driver took it, compare the
> `compatible` string with the driver's match table again, and check
> that the driver is built into your kernel or loaded as a module.

### 6.6 Where overlays appear in Yocto (forward reference to Modules 10-12)

When you build a Yocto image (Module 11), the kernel's device-tree
sources, the BSP-provided overlays, and any *project-specific*
overlays from your layer get compiled and copied to the boot
partition. In general:

- the machine config lists the DTBs (and overlays) to build in
  `KERNEL_DEVICETREE`,
- you ship your own overlay sources in your own layer,
- the boot-loader configuration loads them: `config.txt` on a Pi,
  `extlinux.conf` or a `boot.scr` script with U-Boot.

For the Pi, `meta-raspberrypi` has its own variables. Read
`docs/extra-build-config.md` in that layer and find out: which variables
enable I2C, SPI and the UART, and which one adds a free-form line such
as `dtoverlay=disable-bt` to the generated `config.txt`?

### 6.7 Common confusions, briefly

- **"I edited the device tree, why isn't it taking effect?"** -- the
  base DTBs are files in the boot partition (`bcm2711-rpi-4-b.dtb`
  etc.). Overlays are separate files under `overlays/`. Make sure you
  edited the right one and that `config.txt` actually references it.
- **"Why is there a `status = "disabled";` node I have to enable?"**
  -- the SoC's DT describes *every* peripheral the silicon has, but
  most are disabled because not every board uses them. Enabling one is
  a status change in an overlay.
- **"What's the difference between `dtparam` and `dtoverlay`?"**
  -- on the Pi, `dtparam=name=value` sets a parameter of the base DT
  (e.g. `dtparam=i2c_arm=on`). `dtoverlay=name` loads a whole overlay
  file. Both end up changing the same tree.
- **"On my non-Pi board the boot loader is U-Boot, where do overlays
  go?"** -- U-Boot can apply overlay blobs with its `fdt apply`
  command, and its `extlinux.conf` support has an `fdtoverlays`
  keyword (U-Boot documentation, "PXE / extlinux"). Same idea,
  different glue.

---

## Module 7 -- Communication channels in depth

Which channel to pick:

| Channel | Complexity | When to pick |
|---|---|---|
| UART | trivial | First prototype; simple command/response; logging |
| SPI | moderate (host/client roles, framing, SS pin) | High-bandwidth sensor streams; binary protocols |
| I2C | moderate (addresses, pull-ups) | Several devices on two wires; registers-on-a-bus style |
| USB-CDC | high on the MKR1000 side (you need a USB device stack) | When you also want to power the MCU from the Pi over the same cable |
| Network (HTTP, MQTT (a small publish/subscribe message protocol for devices), ...) | high (you write protocol logic) | Production architectures; decoupled deployment |

Bare-metal Appendix C.4 has typical speeds for UART, I2C and SPI. In a
Pi-to-MKR1000 link, the slower side sets the limit. Question: what are
the highest UART baud rate and the highest SPI clock (in client mode)
that the SAMD21 datasheet allows at 48 MHz? Look in the SERCOM USART
(universal synchronous/asynchronous receiver-transmitter)
and SERCOM SPI chapters and in the electrical characteristics.

### Protocol on top of the wire

The wire moves bytes. You still have to design a protocol:

1. **Framing**: how does the receiver know where one message ends and
   the next begins? Common: length prefix; sentinel byte (`\n`, or a
   zero byte with COBS (Consistent Overhead Byte Stuffing: removes zero
   bytes from the data) encoding); time gap.
2. **Encoding**: text (CSV (comma-separated values), JSON (JavaScript
   Object Notation: a common text format for data)), binary (raw
   struct, **Protocol Buffers**, **CBOR** (Concise Binary Object
   Representation: a compact binary form of JSON-like data),
   **MessagePack**).
3. **Integrity**: a CRC-16 or CRC-32 (cyclic redundancy check: a
   checksum that detects errors) on each frame. Cheap to compute,
   and it detects most transmission errors.
4. **Acknowledgement**: ACK/NAK (acknowledge / negative acknowledge)
   per frame? Sliding window? Or
   fire-and-forget?
5. **Versioning**: include a protocol version byte from day one.

For learning, **newline-delimited JSON over UART** is a good
starter: human-readable, easy to debug with `picocom`, bad for high
bandwidth -- which makes its limits visible.

### A note on serial terminal programs

On the Linux side, your first debug tool will be a serial terminal:

```
picocom -b 115200 /dev/serial0
```

`minicom` and `screen` do the same job. Second use (Module 6.4): the
same tool, on your PC with a USB-UART adapter, shows the Pi's own
serial console.

---

## Module 8 -- Worked example: MKR1000 as smart sensor, Pi as host

A project to do alongside this course. By Module 12 you run the same
stack on a Yocto-built image.

### Concept

- **MKR1000** reads a temperature sensor once per second and sends
  `{ "t_c": 21.4, "seq": 12345 }\n` lines over UART to the Pi. The
  sensor can be a 1-Wire DS18B20 (bit-banged on a GPIO pin) or an I2C
  sensor on the header I2C bus (SERCOM2). For I2C, check first that the
  sensor's address does not clash with the ATECC508A at 0x60.
- **Pi** runs a Python (or Rust, Go, your pick) daemon that:
  - reads lines from `/dev/serial0`,
  - stores them in a small SQLite database,
  - exposes an HTTP endpoint `GET /latest` returning the most recent
    reading,
  - exposes a Prometheus-style `/metrics` endpoint.
- A browser on your laptop talks to the Pi over WiFi.

### Why this split

The MKR1000 owns the sensor's timing-critical bit-banging and a 1 Hz
sample loop. The Pi owns the network and the database. Neither side
does both, and the wire between them carries about 30 bytes per second. This is
the typical embedded Linux + MCU pattern.

> Action: do this exact project in plain Raspberry Pi OS first.
> Modules 9-12 will then take you through rebuilding the same Pi
> with a custom Yocto image so you can ship it.

---

## Module 9 -- Distribution choices

A "distribution" is a kernel + C library + user space + tooling,
packaged for installation. For embedded, the options fall into a few
groups:

### 9.1 Ready-made distributions

- **Raspberry Pi OS** (based on Debian): easy to start; comfortable
  for hobby work; not what you'd ship as a tightly controlled
  product.
- **Debian / Ubuntu**: same idea, broader hardware support, larger
  images.
- **Armbian**: Debian/Ubuntu-based, focused on ARM SBCs that
  upstream Debian doesn't support well.
- **Alpine Linux**: musl + BusyBox, very small (the project says a
  minimal installation to disk needs around 130 MB). Good for headless
  embedded.

Use these when you want a working Linux right now and don't care about
custom packaging. **Stop here if Module 8's project is your endpoint.**

### 9.2 Build-it-yourself distribution generators

- **Buildroot**: configured with `make menuconfig` (Kconfig), built
  with `make`. One config -> one image. Simple mental model, fast
  first build. It builds a root filesystem image, not binary packages
  (see the FAQ (frequently asked questions) in the Buildroot manual).
  Good for solo developers.
- **Yocto Project / OpenEmbedded**: a layered, recipe-driven build
  system. Per-layer reuse, multi-machine support, steep learning
  curve, widely used in industry. **This is what Modules 10-12 use.**
- **OpenWrt**: specialised for routers and networking devices; its
  build system is based on Buildroot (OpenWrt developer
  documentation). Good if your product looks like an access point.
- **Buildroot vs Yocto**: same goal, very different style. Buildroot
  is often the better fit for "one engineer, one board, one product."
  Yocto fits better for "BSP from a vendor, multiple boards, several
  teams."

### 9.3 Image-based updates

- **balenaOS** is built with Yocto. **RAUC** and **Mender** are update
  frameworks that come with Yocto layers (`meta-rauc`, `meta-mender`)
  for image-based, atomic updates. Worth knowing once you have a real
  product to update.

### Recommendation for this course

Build the same Pi image first with **Buildroot**, then again with
**Yocto**. Yocto is easier to learn after Buildroot has shown you the
basic steps.

---

## Module 10 -- Yocto concepts

Learn the terms first; the docs assume you know them.

### 10.1 The pieces

- **OpenEmbedded** -- the underlying build framework and recipe
  collection. Its core layer is **OpenEmbedded-Core** (`meta` in the
  `openembedded-core` repository).
- **Poky** -- the Yocto Project's reference distribution, built from
  OpenEmbedded-Core plus the `meta-yocto` layers.
- **BitBake** -- the build tool. Reads recipes, runs tasks, manages
  the dependency graph. (Written in Python; recipes use their own
  syntax with Python and shell parts.)
- **Recipe** (`.bb` files): "how to fetch, configure, compile, and
  install one piece of software." One recipe per piece of software; a
  recipe can produce several packages.
- **Layer**: a directory of recipes and configuration. Layers are
  *the* unit of reuse. Vendor BSPs are layers (`meta-raspberrypi`,
  `meta-ti-bsp`, `meta-st-stm32mp`).
- **Machine**: the target hardware. Defined by a `.conf` file in a BSP
  layer (for example `conf/machine/raspberrypi4-64.conf` in
  `meta-raspberrypi`).
- **Distro**: the user-space flavour (init system, C library, default
  features). OpenEmbedded-Core's default is `nodistro`; the Yocto
  Quick Build sets `poky`.
- **Image**: the final root filesystem. Defined by an image recipe
  (`core-image-minimal.bb`).
- **Task**: one step BitBake runs for a recipe
  (`do_fetch`, `do_compile`, `do_install`, `do_package`, ...).
- **`bblayers.conf`** and **`local.conf`**: per-project configuration
  files in `conf/` of your build directory.

### 10.2 Mental model of a build

You point BitBake at an image recipe (e.g. `core-image-minimal`).
BitBake walks the dependency tree and finds every recipe needed, runs
the same chain of tasks for each recipe, and finally assembles a root
filesystem and the image files for your machine (for the Pi: a
`.wic.bz2` SD card image, among others).

![What BitBake does for one image](diagrams/yocto-build.svg){width=75%}

The first build downloads and compiles everything, including the
cross-toolchain, and takes hours. Later builds reuse the
**shared state cache (sstate-cache)** and only rebuild what changed.

### 10.3 The version question

Yocto releases have a version number and a code name (for example 5.0
"scarthgap" and 6.0 "wrynose"). Each layer you use must have a branch
for the same release. **Pick the current Long Term Support (LTS)
release** unless you have a specific reason. The release list and the
support status of each release are on
<https://wiki.yoctoproject.org/wiki/Releases>, and the matching
manuals are on <https://docs.yoctoproject.org/releases.html>. At the
time of writing (late 2026), the wiki lists 6.0 "wrynose" as LTS until
April 2030 and 5.0 "scarthgap" as LTS until April 2028. Check again
when you start.

How you set up a build also changed: since 5.3 "whinlatter" the old
combined `poky` git repository is no longer updated for new releases
(migration notes for 5.3). New releases use the `bitbake-setup` tool,
or separate clones of `bitbake`, `openembedded-core` and `meta-yocto`.
Many tutorials on the web still show `git clone .../poky` and
`source poky/oe-init-build-env`. That still works for 5.0 scarthgap,
but not for 6.0.

### 10.4 Filesystem layout of a Yocto setup

With `bitbake-setup` (the Quick Build method for 6.0), you get roughly
this:

```
<top directory>/
|-- site.conf                 <- written by bitbake-setup (shared DL_DIR, ...)
`-- poky-wrynose/             <- one "setup"; the name depends on your choices
    |-- layers/               <- bitbake, openembedded-core, meta-yocto,
    |                            and the BSP layers you add
    |-- config/               <- the configuration this setup was made from
    `-- build/
        |-- conf/local.conf   <- your local settings
        |-- conf/bblayers.conf<- which layers are active
        `-- tmp/              <- build output (very large)
```

Downloads (`DL_DIR`) and the sstate cache (`SSTATE_DIR`) can be shared
by all your setups, so they survive when you delete `tmp/`. Find out
where yours are: run `bitbake-getvar --value DL_DIR` and
`bitbake-getvar --value SSTATE_DIR` inside the build environment.

### 10.5 BitBake metadata syntax -- a primer

From Module 11 on you edit `local.conf`, write `layer.conf`, recipes and
append files. They all use one language. The reference is the BitBake
User Manual, chapter "Syntax and Operators"
(<https://docs.yoctoproject.org/bitbake/2.18/bitbake-user-manual/bitbake-user-manual-metadata.html>;
BitBake 2.18 belongs to Yocto 6.0, see the "BitBake" link in the 6.0
manual menu).

#### File types

| File | What it holds | Example |
|---|---|---|
| `.conf` | configuration: variable assignments and `include`/`require` lines, no tasks | `conf/local.conf`, `conf/layer.conf`, a machine file |
| `.bb` | a recipe: variables and tasks for one piece of software | `example_0.1.bb` |
| `.bbappend` | additions to a recipe of the same name in another layer | `linux-raspberrypi_%.bbappend` |
| `.bbclass` | shared code that recipes pull in with `inherit` | `cmake.bbclass` |
| `.inc` | shared text that recipes pull in with `require` or `include` | `linux-raspberrypi.inc` |

A recipe's file name is `<name>_<version>.bb`. BitBake takes the
recipe name (`PN`) and version (`PV`) from it (Development Tasks
Manual, "Writing a New Recipe" -> "Storing and Naming the Recipe").

#### Assignments

Values are always in double (or single) quotes. The operators, with
the section of the BitBake manual in the last column:

| Line | Effect | Section |
|---|---|---|
| `A = "x"` | set; `${...}` inside is expanded only when `A` is used | "Basic Variable Setting", "Variable Expansion" |
| `A ?= "x"` | set only if `A` has no value yet | "Setting a default value (?=)" |
| `A ??= "x"` | weak default: used only if nothing else sets `A` | "Setting a weak default value (??=)" |
| `A := "${B}"` | expand `${B}` now, at this line | "Immediate variable expansion (:=)" |
| `A += "x"` / `A =+ "x"` | append / prepend **with** a space, now | "Appending (+=) and prepending (=+) With Spaces" |
| `A .= "x"` / `A =. "x"` | append / prepend **without** a space, now | "Appending (.=) and Prepending (=.) Without Spaces" |
| `A:append = " x"` | append **without** a space, applied at the end of parsing | "Appending and Prepending (Override Style Syntax)" |
| `A:remove = "x"` | remove every word `x`, applied at the end | "Removal (Override Style Syntax)" |

`${A}` is replaced by the value of `A`. A long value can continue on
the next line after a `\`.

#### Overrides: the `:` in variable names

`VAR:something` is a version of `VAR` that applies only when
`something` is in the list `OVERRIDES` (manual, "Conditional Syntax
(Overrides)"). The machine name, the architecture and the package name
can be overrides. So `KBRANCH:qemuarm = "..."` applies only when you
build for `qemuarm`, and `RDEPENDS:${PN}` is the run-time dependency
list of the recipe's main package. Overrides can be combined:
`A:append:raspberrypi4 = " x"`. Before Yocto 3.4 (BitBake 1.52), the
separator was `_` instead of `:`, so old tutorials show `_append`;
current BitBake stops with an error when it sees this.

#### Tasks and shell functions

A task is a function whose name starts with `do_`. Most tasks are
shell code, run by `/bin/sh`, which may be `dash`, so no Bash-only syntax
such as `[[` (manual, "Shell Functions"):

```
do_install() {
    install -d ${D}${bindir}
}
do_install:append() {
    echo "runs after the do_install above"
}
```

`${D}`, `${bindir}` and the other `${...}` are expanded by BitBake
before the shell sees the code. `bitbake -e <recipe>` shows the final
function after all appends.

#### Directives

- `inherit cmake` -- pull in `classes/cmake.bbclass` (manual,
  "`inherit` Directive"). Only in recipes and classes.
- `require foo.inc` -- insert the file here; parse error if it does not
  exist. `include foo.inc` does the same, but silently skips a missing
  file (manual, "`require` Directive" and "`include` Directive").

#### Worked example: read, predict, check

```
# lines from a recipe
DEPENDS = "zlib"
DEPENDS += "openssl"
EXTRA_OECMAKE:append = " -DWITH_TESTS=OFF"
FILES:${PN} += "/opt/mytool"
```

Read it line by line: `DEPENDS` becomes `zlib openssl` at once.
`EXTRA_OECMAKE` gets ` -DWITH_TESTS=OFF` added at the end of parsing,
after any value that a class set. The leading space is yours to write.
The last line adds `/opt/mytool` to the files of the main package.

> Check (after Module 11.2, when you have a build directory): add these
> three lines to `conf/local.conf`, first predict the value, then run
> `bitbake-getvar MY_TEST`:
>
> ```
> MY_TEST = "a"
> MY_TEST:append = "b"
> MY_TEST += "c"
> ```
>
> The output also shows *where* each part was set. If your prediction
> was wrong, reread "Appending and Prepending (Override Style Syntax)".
> Remove the lines afterwards.

#### Common error symptoms and what they mean

These messages are taken from the BitBake 2.18 and OpenEmbedded-Core
sources (`lib/bb/parse/`, `lib/bb/data_smart.py`, `lib/bb/cooker.py`):

- **`ParseError at <file>:<line>: unparsed line: 'LICENSE = MIT'`** --
  the value has no quotes, or the line is not valid syntax at all.
- **`Could not inherit file classes/setuptool3.bbclass`** -- a typo in
  the class name after `inherit`, or the layer with the class is not
  in `bblayers.conf`.
- **`Variable IMAGE_INSTALL_append ... contains an operation using the
  old override syntax`** -- `_append` from an old tutorial. Write
  `:append`.
- **`No recipes in default available for:`** followed by a
  `.bbappend` path -- the append file has no recipe with a matching
  name and version. Compare it with the recipe's file name, or use `%`
  for the version (Development Tasks Manual, "Appending Other Layers
  Metadata With Your Layer").
- **`Layer <name> is not compatible with the core layer which only
  supports these series: ...`** -- the layer's `LAYERSERIES_COMPAT`
  does not name your release. Usually you cloned the wrong branch.

---

## Module 11 -- Your first image on a Raspberry Pi

This module follows the official **Yocto Project Quick Build** for the
release you picked in Module 10.3. Commands change between releases,
so the Quick Build of *your* release is the reference; the steps below
are from the 6.0 (wrynose) version.

### 11.1 Host requirements

You need a Linux *build host*. The Quick Build also describes how to
use WSL 2 (Windows Subsystem for Linux: runs Linux inside Windows) or
an OCI (Open Container Initiative: the standard container format)
container (Docker/Podman) if your PC
does not run Linux.

The 6.0 Quick Build asks for:

- at least 140 GB of free disk space,
- at least 32 GB of RAM (more RAM and more CPU cores help),
- a supported Linux distribution, plus minimum versions of Git, tar,
  Python, gcc and make (listed in the Quick Build),
- the build host packages: the Quick Build has the one-line
  `apt-get install` for Debian/Ubuntu; the Reference Manual lists them
  for other distributions.

This is why the Pi itself is not a practical build host.

> Action: read the Yocto Project Quick Build for your release
> end-to-end before typing commands.

#### First-build costs: measure them

The first build takes hours and uses a lot of disk. Plan to start it
at the end of a work session and check it the next morning. Write
down your own numbers for later projects:

- How long did the first build take? How long does a rebuild take
  after you change one line in `local.conf`?
- How large are your download directory, your sstate cache and
  `build/tmp/`? (`du -sh <dir>`)
- How much RAM did the build use at its peak? (Watch `free -h` or
  `htop` during the build.)

The Quick Build also describes an sstate mirror and hash equivalence,
which can save a lot of build time if your network is fast. Read that
part and decide whether to use it.

### 11.2 Bring up the setup

From the 6.0 Quick Build (read it for the interactive questions):

```bash
python3 -m venv --clear ./bitbake-setup-venv
. ./bitbake-setup-venv/bin/activate
pip install bitbake-setup

bitbake-setup init          # choose the poky-<release> configuration
source <setup-dir>/build/init-build-env
```

> Check: `bitbake-config-build list-fragments` shows the distro and
> machine fragments you chose in `bitbake-setup init` (Quick Build,
> "Examine Your Current Configuration").

Then add the Raspberry Pi BSP layer, as the Quick Build section
"Customizing Your Build for Specific Hardware" shows. Use the branch
that matches your release:

```bash
git clone -b wrynose https://git.yoctoproject.org/meta-raspberrypi \
    ../layers/meta-raspberrypi
bitbake-layers add-layer ../layers/meta-raspberrypi
bitbake-config-build enable-fragment machine/raspberrypi4-64
```

(For a Pi 5 the machine is `raspberrypi5`. The list of machines is in
`meta-raspberrypi/conf/machine/`.)

> Check: `bitbake-layers show-layers` lists `meta-raspberrypi`, and
> `bitbake-getvar --value MACHINE` prints `raspberrypi4-64`. If BitBake
> stops with "is not compatible with the core layer", the branch of
> `meta-raspberrypi` does not match your release (Module 10.5, last
> list).

Two more settings you will need:

- Some Pi machine configurations pull in WiFi/Bluetooth firmware
  with a non-free licence, and the build stops until you accept it in
  `LICENSE_FLAGS_ACCEPTED` in `conf/local.conf`. Read
  `docs/ipcompliance.md` in `meta-raspberrypi` to see what you accept
  and which value to set. Which operator from Module 10.5 keeps values
  that another file may already have put into this variable?
- The default configuration does not allow root to log in. The Quick
  Build names a configuration fragment that allows root login with an
  empty password, for development. Why must you never ship an image
  with that fragment enabled?

> Action: read `README.md` and `docs/extra-build-config.md` in
> `meta-raspberrypi`. How do you get a serial console on GPIO 14/15
> (Module 6.4) in your Yocto image?

### 11.3 Build

```bash
bitbake core-image-minimal
```

If it stops, the last lines name the recipe and the task that failed,
and the path of its log file (`log.do_<task>` in the recipe's `temp/`
directory; Development Tasks Manual, "Writing a New Recipe" -> "Running
a Build on the Recipe"). Read that log from the end.

> Check: the build ends with a summary line saying that all tasks
> succeeded, and `ls tmp/deploy/images/raspberrypi4-64/` shows a
> `.wic.bz2` file.

### 11.4 Flash and boot

The image is in `tmp/deploy/images/raspberrypi4-64/` (inside your build
directory). `meta-raspberrypi` creates a `.wic.bz2` SD card image and a
matching `.wic.bmap` file. Its README recommends `bmaptool` to write
the image to the SD card. Alternatively:

```bash
bzcat core-image-minimal-raspberrypi4-64.rootfs.wic.bz2 | \
    sudo dd of=/dev/sdX bs=4M conv=fsync
```

(Check the exact file name with `ls`. Replace `/dev/sdX` with your SD
card device. **Check it three times** -- this command destroys all data
on the target device. `lsblk` shows your devices.)

Boot the Pi. Watch the serial console (Module 6.4) or HDMI. Log in as
`root` if you enabled the root login fragment.

> Action: now measure what Module 1 asked for. How large is the image
> file? How much RAM is used after boot (`free -h`)? Compare both with
> Raspberry Pi OS.

### 11.5 The QEMU alternative

If you don't have a Pi to hand, use `machine/qemuarm64` as the machine
and boot the image with `runqemu` (Quick Build: "Simulate Your Image
Using QEMU"). Faster than re-flashing an SD card, but emulation hides
many real-world problems, so test on the Pi too.

---

## Module 12 -- Custom layers, recipes, and adding your own software

A real Yocto project is mostly *your own layer* plus a few imported
ones.

### 12.1 Create your layer

```bash
bitbake-layers create-layer ../layers/meta-mkr1000-host
bitbake-layers add-layer ../layers/meta-mkr1000-host
```

You now have:

```
meta-mkr1000-host/
|-- conf/layer.conf
|-- recipes-example/example/example_0.1.bb
|-- COPYING.MIT
`-- README
```

Open `conf/layer.conf`. Each variable in it is explained in the
Development Tasks Manual, "Understanding and Creating Layers" ->
"Creating Your Own Layer", and each has its own entry in the
Reference Manual's variable glossary:

- `BBPATH` -- where BitBake looks for classes, `.conf` and `.inc`
  files.
- `BBFILES` -- a file pattern (`*` matches any name) that says where
  recipes in this layer may be. Which directory depth does it expect?
  What happens to a recipe placed one level deeper or higher?
- `BBFILE_COLLECTIONS`, `BBFILE_PATTERN_<id>`, `BBFILE_PRIORITY_<id>` --
  the layer's short name and its priority when two layers have a
  recipe with the same name.
- `LAYERDEPENDS_<id>`, `LAYERSERIES_COMPAT_<id>` -- the layers it needs
  and the releases it works with.

> Check: `bitbake-layers show-layers` lists `meta-mkr1000-host` with
> priority 6. `bitbake -c display_banner example` prints the banner
> that `example_0.1.bb` defines: BitBake found the recipe through
> `BBFILES`.

### 12.2 Write a recipe for your daemon

The recipe for your daemon is a step up, so first write a recipe
for something simpler that has the same parts.

#### Worked example: a recipe for one local C file

This is the example from the Development Tasks Manual, "Writing a New
Recipe" -> "Examples" -> "Building a Single .c File Package", with the
file locations added:

```
meta-mkr1000-host/recipes-example/helloworld/
|-- helloworld_0.1.bb
`-- files/helloworld.c        <- any C "hello, world"
```

```
SUMMARY = "Simple helloworld application"
SECTION = "examples"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

SRC_URI = "file://helloworld.c"

S = "${UNPACKDIR}"

do_compile() {
    ${CC} ${LDFLAGS} helloworld.c -o helloworld
}

do_install() {
    install -d ${D}${bindir}
    install -m 0755 helloworld ${D}${bindir}
}
```

Line by line:

- `PN` = `helloworld` and `PV` = `0.1` come from the file name.
- `LICENSE` names the licence; `LIC_FILES_CHKSUM` points to a file
  that contains the licence text, with its checksum. This recipe has
  no licence file of its own, so it uses the copy of the MIT text that
  OpenEmbedded-Core keeps in `COMMON_LICENSE_DIR`.
- `file://helloworld.c` is looked up in a directory next to the recipe
  called `files/` (or named like the recipe; manual, "Patching Code").
- `S` is where the source is after `do_unpack`. A local file lands
  directly in `UNPACKDIR`, so `S` is set to that.
- `${CC}` is the command that runs the C compiler, `${LDFLAGS}` the
  linker flags (Reference Manual, variable glossary). Run
  `bitbake-getvar -r helloworld --value CC`: is that your PC's `gcc`?
- `do_install` copies files into `${D}`, a directory that mirrors the
  target's root filesystem. `${bindir}` is `/usr/bin` (set in
  OpenEmbedded-Core's `meta/conf/bitbake.conf`). `install -d` creates
  a directory; `install -m 0755` copies a file with these permissions
  (`man install`).

> Check: `bitbake helloworld` succeeds, and
> `oe-pkgdata-util list-pkg-files helloworld` lists
> `/usr/bin/helloworld`. Then look into
> `$(bitbake-getvar -q -r helloworld --value D)`: the same file is there.

#### Your daemon's recipe

Suppose your Python daemon from Module 8 lives in a git repo
`https://example.com/mkr1000-sensord.git`. A minimal recipe for 6.0:

```
# meta-mkr1000-host/recipes-mkr/mkr1000-sensord/mkr1000-sensord_0.1.bb
SUMMARY = "Bridge between MKR1000 UART and HTTP/metrics"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=<hash here>"

SRC_URI = "git://example.com/mkr1000-sensord.git;protocol=https;branch=main"
SRCREV = "${AUTOREV}"
PV = "0.1+git"

inherit setuptools3

RDEPENDS:${PN} += "python3-flask python3-pyserial"
```

This says: fetch the repo, build and install it as a `setuptools`
Python project, and pull in Flask and pyserial at run time. Compared
with the worked example, the class `setuptools3` brings its own
`do_compile` and `do_install`, and the licence file is the project's
own `LICENSE`.

Notes:

- `python3-flask` and `python3-pyserial` are in the `meta-python` layer
  of `meta-openembedded`. Clone `meta-openembedded` (same branch as
  your release) and add `meta-oe` and `meta-python` with
  `bitbake-layers add-layer`.
- The recipe has no `S = ...` line. Since 5.3, the git fetcher unpacks
  into the directory that the default `S` already points to, and the
  migration notes say to remove `S = "${WORKDIR}/git"`. On 5.0
  scarthgap you still need that line. Old tutorials show
  `PV = "0.1+git${SRCPV}"`; `SRCPV` is no longer needed since 4.3.
- `inherit setuptools3` fits a project with a `setup.py`. For a
  project with only `pyproject.toml`, look at the other
  `python_*.bbclass` classes in OpenEmbedded-Core.
- Who starts the daemon at boot? Poky uses SysV init (System V init:
  the classic init system with start scripts) by default
  (`poky-altcfg` uses systemd). Find the classes in
  OpenEmbedded-Core that install a start script or a systemd service,
  and add the right one.

Do steps A-C here and step D in 12.3:

**Step A -- the source.** Your daemon needs a git repo with a
`setup.py` and a `LICENSE` file, and at least one commit on `main`. It
does not have to be on a server: the BitBake git fetcher uses the
protocol "file" when the URL (uniform resource locator: an address
such as the one in `SRC_URI`) has no host name (BitBake User Manual,
"File Download Support" -> "Git Fetcher"). How does `SRC_URI` look for
a repo in your home directory then? For `LIC_FILES_CHKSUM`, run
`md5sum LICENSE` in the repo.

> Check: `bitbake -c unpack mkr1000-sensord` succeeds, and
> `ls $(bitbake-getvar -q -r mkr1000-sensord --value S)` shows your
> `setup.py`.

**Step B -- build and package.**

> Check: `bitbake mkr1000-sensord` succeeds, and
> `oe-pkgdata-util list-pkg-files mkr1000-sensord` lists your Python
> module in a `site-packages` directory and any script you declared in
> `setup.py`. A licence error here is explained in 12.6.

**Step C -- start at boot.** Read Development Tasks Manual, "Writing a
New Recipe" -> "Enabling System Services", and the entries for the
classes it names in the Reference Manual, chapter "Classes". Which
variables must you set, and which file must your `do_install:append`
put where?

> Check: `oe-pkgdata-util list-pkg-files mkr1000-sensord` now also
> lists your start script or service file. The boot test follows in
> 12.3.

### 12.3 Add it to your image

Create `recipes-core/images/my-image.bb` in your layer:

```
require recipes-core/images/core-image-minimal.bb

IMAGE_INSTALL:append = " mkr1000-sensord"

IMAGE_FEATURES += "ssh-server-openssh"
```

Build with `bitbake my-image`. The result is the Pi image plus your
daemon plus an SSH (Secure Shell: encrypted remote login) server.
(The image feature `ssh-server-openssh`
already pulls in OpenSSH; see the list of features in
`core-image.bbclass`.)

**Step D -- in the image.**

> Check: next to the image in
> `tmp/deploy/images/<machine>/` there is a `.manifest` file that lists
> every package in the image (Reference Manual, variable
> `IMAGE_MANIFEST`). `mkr1000-sensord` must be in it. Flash the image
> and boot: an SSH login works, `ps` lists the daemon although you did not
> start it, and
> `curl http://<pi-address>:<port>/latest` from your PC answers.

### 12.4 Devshell: a very useful tool

```
bitbake -c devshell mkr1000-sensord
```

Opens an interactive shell in the recipe's source tree with the
cross-compilation environment set up. Inside, run `./configure`,
`make`, or whatever the project needs *by hand*, to see why a recipe
fails.

### 12.5 The SDK

```
bitbake -c populate_sdk my-image
```

Produces an installer shell script in `tmp/deploy/sdk/` that, when run
on a developer machine, installs a self-contained cross-toolchain and
sysroot matching your image. Your daemon's developers then have a
fixed build environment without installing Yocto.

How to use it is in the Application Development and SDKs Manual,
"Using the Standard SDK" (install it, then "Running the SDK
Environment Setup Script") and "Using the SDK Toolchain Directly" ->
"Makefile-Based Projects". In short: run the installer, then in every
new shell `source` the `environment-setup-*` script from the install
directory. After that, `$CC` and the other variables point to the
cross-toolchain.

> Action: in three steps.
>
> 1. Run the installer on a different machine (or another directory).
>    Check: `ls` of the install directory shows an `environment-setup-*`
>    script whose name contains your target architecture.
> 2. `source` it and run `echo $CC`. Check: the compiler name starts with
>    the target triplet, and `--sysroot=` points into the SDK.
> 3. Compile a "hello, world" with `$CC hello.c -o hello`, not with
>    `gcc`. Check: `file hello` names the target's architecture (for
>    `raspberrypi4-64`: aarch64), not x86-64. Copy it with `scp` to the
>    Pi and run it.

### 12.6 Common Yocto recipe failure modes

Typical reasons a recipe fails:

- **Parse error: "This recipe does not have the LICENSE field set".**
  Every recipe needs `LICENSE` (an SPDX name, e.g. `MIT`; SPDX:
  Software Package Data Exchange, a standard list of licence names).
- **`do_populate_lic` fails with a `license-checksum` QA (quality
  assurance: automatic checks of the build output) error.**
  `LIC_FILES_CHKSUM` is missing or its md5 does not match. The md5 is a
  plain md5 sum of the licence file inside the source (or of the line
  range you give). It changes only when that file changes. The error
  message prints the md5 it found; check the licence text before you
  copy the value into your recipe.
- **`do_compile` cannot find the sources.** `S` points to the wrong
  directory. Check the unpacked tree under `WORKDIR` (in 5.1 and later,
  under `UNPACKDIR`) and compare it with `bitbake-getvar -r <recipe> S`.
- **`do_compile` does nothing useful.** The recipe is missing the right
  `inherit` (`autotools`, `cmake`, `meson`, `setuptools3`, ...).
  Without one, the default `do_compile` only runs `make` if it finds a
  Makefile.
- **`do_package` fails with "installed-vs-shipped".** Files were
  installed by `do_install` but are not in any package. Add the paths to
  `FILES:${PN}` (the default covers standard paths such as `/usr/bin`
  and `/usr/lib`, but not e.g. `/opt`), or, for files you don't need,
  don't install them or delete them in `do_install`. (The error message
  itself says this.)
- **Image build fails with "Nothing RPROVIDES 'mypkg'".** No recipe in
  your active layers provides that package name. Check for a typo in
  `IMAGE_INSTALL` or `RDEPENDS`, check that the layer is in
  `bblayers.conf`, and check that the recipe's path matches the
  layer's `BBFILES` pattern.
- **A clean build works, an incremental build is stale.** The sstate
  cache reused an old result. Force a rebuild with
  `bitbake -c cleansstate <recipe>`, then build again.

When stuck, use `bitbake -e <recipe> | less`, which dumps the recipe's
complete environment -- every variable, its final value, and where it
was set or appended. For one variable, `bitbake-getvar -r <recipe>
<VARIABLE>` is quicker.

---

## Module 13 -- SoMs and custom carrier boards

When your project outgrows an SBC:

- **System on Module (SoM)**: a small PCB containing SoC + RAM + flash
  + power management, with a board-to-board connector. Examples:
  Raspberry Pi Compute Module 4 and 5, and modules from vendors such
  as Variscite, Toradex and Phytec. A related option is a
  system-in-package (SiP), which puts the SoC, RAM and power parts into
  one chip package.
- **Carrier board**: your custom PCB exposing exactly the connectors
  your product needs, with the SoM plugged in.

Why SoMs are popular for products:

- The hard parts (DDR layout, BGA (ball grid array: a chip package with
  solder balls underneath) fanout, EMI (electromagnetic interference)
  of high-speed nets) are done by the SoM vendor.
- Your carrier board can be much simpler than a board with the SoC on
  it.
- Vendors provide Yocto BSP layers for their SoMs that you clone and
  base your project on.

> Combine with bare-metal Appendix D (`guide/mkr1000-baremetal-course.md`): you can
> design and order a custom carrier in KiCad. Most of the work is power
> supplies, connectors, and ESD (electrostatic discharge)/EMI -- the SoC
> itself is hidden inside
> the SoM. Question: read the datasheet of one SoM and find how many
> PCB layers and which connector the vendor recommends for the
> carrier.

---

## Module 14 -- Real-time Linux: PREEMPT_RT, Xenomai, and the MCU boundary

Linux is **not a real-time OS by default**. A normal kernel gives good
average latency, but no guaranteed worst case. This is fine for HTTP,
bad for closed-loop control.

Two ways to add real-time:

1. **PREEMPT_RT** -- now part of the mainline kernel as the
   configuration option `CONFIG_PREEMPT_RT` ("Fully Preemptible Kernel
   (Real-Time)" in `kernel/Kconfig.preempt`), on architectures that
   support it (including arm, arm64 and riscv). It replaces most kernel
   locks with preemptible ones and runs interrupt handlers in threads,
   so that the worst-case latency becomes much lower and more
   predictable. In Yocto, OpenEmbedded-Core has a `linux-yocto-rt`
   kernel recipe. `meta-raspberrypi` builds its own kernel
   (`linux-raspberrypi`) instead. How to switch on `CONFIG_PREEMPT_RT`
   for that kernel is the subject of the next section.
2. **Xenomai** -- a real-time framework that can run next to Linux
   as a co-kernel ("dual kernel", the Cobalt core) or on top of a
   normal or PREEMPT_RT kernel (the Mercury core), according to its
   installation guide. The dual-kernel setup is more deterministic,
   but it is a niche and more complex to set up.

### Kernel configuration fragments -- a primer

The kernel's build options (`CONFIG_...`) live in a file called
`.config`. A Yocto kernel recipe builds it from a default configuration
and then applies **configuration fragments**: small files with the
ending `.cfg` that use the same syntax as `.config`. The reference is
the Yocto Project Linux Kernel Development Manual, "Common Tasks":
"Changing the Configuration", "Creating Configuration Fragments" and
"Validating Configuration".

Syntax of a fragment, one option per line:

```
CONFIG_SUSPEND=y
CONFIG_PM_STD_PARTITION="/dev/mmcblk0p2"
# CONFIG_FPGA is not set
```

`=y` builds a feature in, `=m` builds it as a module, a string is in
quotes, and the comment form `# CONFIG_X is not set` switches an option
off.

You do not edit the kernel recipe of another layer. You add a
`.bbappend` in your own layer (Module 10.5) that adds your fragment to
`SRC_URI`. The pattern from "Changing the Configuration", for a
fragment `8250.cfg`:

```
your-layer/recipes-kernel/linux/
|-- linux-yocto_%.bbappend
`-- linux-yocto/8250.cfg
```

```
FILESEXTRAPATHS:prepend := "${THISDIR}/${PN}:"
SRC_URI += "file://8250.cfg"
```

`FILESEXTRAPATHS` adds the directory `linux-yocto/` next to the append
file to the places where BitBake looks for `file://` sources.
`meta-raspberrypi` does the same in its own kernel recipe: look at
`recipes-kernel/linux/linux-raspberrypi_<version>.bb` and the
`powersave.cfg` it adds.

Kconfig (the kernel's configuration system) does not set an option
whose `depends on` condition is false: dependencies reduce the values
an option can take (kernel `Documentation/kbuild/kconfig-language.rst`,
"Menu dependencies"). It does this without an error. The Yocto kernel
classes then warn during the build (task `do_kernel_configcheck`):

```
[kernel config]: specified values did not make it into the kernel's final configuration:
```

followed by the option, the fragment it came from, the requested and
the actual value. Treat this warning as an error.

Do it in four steps:

**Step A -- which recipe and version?** Run
`bitbake-getvar --value PREFERRED_PROVIDER_virtual/kernel` and
`bitbake-getvar --value PREFERRED_VERSION_linux-raspberrypi`.

> Check: you know the file name your `.bbappend` must match.

**Step B -- what does the option need?** Open `kernel/Kconfig.preempt`
in the kernel version from step A and read the `depends on` line of
`PREEMPT_RT`. Which of these options must your fragment set as well?

**Step C -- fragment and append file.** Write both in your layer and
build the image again.

> Check: no `did not make it into the kernel's final configuration`
> warning for your options. If you see one, the "Actual value" line
> tells you what Kconfig made of your request: go back to step B.

**Step D -- on the target.**

> Check: `uname -v` on the Pi contains `PREEMPT_RT`. (The kernel's
> `init/Makefile` puts the preemption model into this version string.)

> Action: measure, don't guess. The `rt-tests` package (recipe in
> OpenEmbedded-Core) contains `cyclictest` (options in its man page,
> `src/cyclictest/cyclictest.8` in the rt-tests repository on
> git.kernel.org). Run it on your Pi with a normal kernel and with a
> PREEMPT_RT kernel, with and without load, and compare the maximum
> latency. For load, the rt-tests source also has `hackbench`: use
> `oe-pkgdata-util list-pkg-files -p rt-tests` to find which package
> contains it, and add the packages to your image.

### When you actually still want an MCU instead

Compare your `cyclictest` maximum with the MKR1000's interrupt
latency. The Cortex-M0+ TRM (Technical Reference Manual, from Arm)
gives the worst case for a zero-wait-state
system in CPU cycles: look it up and convert it to microseconds at
48 MHz. (Does the SAMD21's flash have wait states at 48 MHz?)
**If your control loop needs microsecond-level, hard deterministic
timing**, you keep the MCU.

The boundary is also a software question: how much logic lives in
the MCU's firmware versus the Linux side? Push toward the MCU
anything timing-critical or that must keep running when the Linux
side reboots or crashes. Push toward Linux anything stateful,
networked, or user-facing.

---

## Appendix A -- Glossary

- **AArch64** -- the 64-bit ARM execution state. ARMv8-A and later.
- **BSP** -- Board Support Package. The chip- and board-specific code
  that adapts a generic kernel to a particular hardware.
- **BitBake** -- Yocto's build engine.
- **bitbake-setup** -- the tool that sets up a Yocto build (layers,
  configuration, build directory) in current releases.
- **Buildroot** -- a simpler alternative to Yocto for building
  embedded Linux systems.
- **Co-kernel** -- a small real-time kernel running next to Linux
  to provide hard real-time guarantees.
- **devicetree** -- a description of the hardware ("which UART
  is at which address, which IRQ") passed to the kernel at boot.
- **devshell** -- a BitBake task that opens a shell for a recipe with
  its build environment.
- **distro** (Yocto) -- the user-space flavour (init, C library,
  defaults).
- **image** (Yocto) -- a recipe that assembles a complete
  installable root filesystem.
- **initramfs** -- a small RAM-resident filesystem the kernel mounts
  before the real rootfs.
- **layer** -- a directory of Yocto recipes and config files; the
  unit of reuse.
- **machine** (Yocto) -- the target hardware definition.
- **MMU** -- Memory Management Unit; needed for normal (virtual-memory)
  Linux.
- **MPU** -- Memory Protection Unit; simpler, optional on Cortex-M
  cores. The SAMD21 has none.
- **OpenEmbedded** -- the underlying framework Yocto builds on.
- **Poky** -- Yocto's reference distribution.
- **PREEMPT_RT** -- the real-time preemption option of the mainline
  Linux kernel.
- **PRU** -- Programmable Real-time Unit; small co-processors on some
  TI SoCs (the BeagleBone Black's AM3358 has two).
- **remoteproc** -- the kernel framework that loads and starts firmware
  on a sibling core of the same SoC.
- **rootfs** -- the root filesystem; everything mounted under `/`.
- **recipe** -- a `.bb` file describing how to build one piece of
  software.
- **SBC** -- Single-Board Computer (e.g. Raspberry Pi).
- **SoC** -- System on Chip; one die containing CPU + peripherals.
- **SoM** -- System on Module; a small PCB with SoC + RAM + flash +
  power, ready to plug onto a carrier board.
- **sstate-cache** -- BitBake's shared-state cache; reuses build
  results across builds.
- **U-Boot** -- "Das U-Boot," a widely used bootloader for embedded
  Linux.
- **uClinux** -- the old name for Linux on MMU-less CPUs; the mainline
  kernel supports such CPUs with `CONFIG_MMU=n`.
- **wic** -- Yocto's tool for creating partitioned disk images;
  also the file extension (`.wic`, `.wic.bz2`).

---

## Appendix B -- Yocto / BitBake cheat-sheet

| Command | Effect |
|---|---|
| `bitbake-setup init` | Create a new setup (6.0 and later; see the Quick Build) |
| `source <setup>/build/init-build-env` | Set up the build environment (6.0 with bitbake-setup) |
| `source poky/oe-init-build-env build` | Set up the build environment (5.0 scarthgap with the old `poky` repository) |
| `bitbake-config-build enable-fragment <fragment>` | Enable a configuration fragment, e.g. `machine/raspberrypi4-64` |
| `bitbake <recipe>` | Build a recipe and its dependencies |
| `bitbake <image>` | Build a full image |
| `bitbake -c <task> <recipe>` | Run one task: `fetch`, `unpack`, `patch`, `configure`, `compile`, `install`, `package`, `cleansstate`, `devshell`, `populate_sdk` (images only) |
| `bitbake -e <recipe>` | Dump the full environment of a recipe (every variable and where it was set). Long, very useful when debugging. |
| `bitbake-getvar -r <recipe> <VAR>` | Show one variable and its history |
| `bitbake-layers show-layers` | List active layers |
| `bitbake-layers show-recipes` | List all known recipes |
| `bitbake-layers add-layer <path>` | Add a layer to `bblayers.conf` |
| `bitbake-layers create-layer <path>` | Create a new layer skeleton |
| `runqemu <machine>` | Boot an image in QEMU |
| `oe-pkgdata-util find-path <file>` | Which package contains this file? |
| `oe-pkgdata-util list-pkg-files <package>` | Which files does this package contain? (`-p <recipe>`: all packages of a recipe) |
| `bitbake-config-build list-fragments` | Show the enabled configuration fragments (6.0 and later) |

Recipe boilerplate cheats:

| Variable | Meaning |
|---|---|
| `SRC_URI` | Where to fetch source (git/http/file) |
| `SRCREV` | Specific git revision (`${AUTOREV}` = latest commit, for development only) |
| `S` | Source directory (default `${UNPACKDIR}/${BP}` in current releases) |
| `B` | Build directory (default: same as `S`; some classes change it) |
| `inherit <class>` | Use a `.bbclass`: `autotools`, `cmake`, `meson`, `setuptools3`, `systemd`, ... |
| `DEPENDS` | Build-time dependencies (other recipes) |
| `RDEPENDS:${PN}` | Run-time dependencies (other packages) |
| `IMAGE_INSTALL:append` | Add packages to an image |
| `FILES:${PN}` | Which files end up in the main binary package |
| `LICENSE` / `LIC_FILES_CHKSUM` | License metadata; `LICENSE` is checked at parse time, the checksums in `do_populate_lic` |

---

## Appendix C -- Reading list and primary sources

In priority order:

1. **Yocto Project documentation** -- <https://docs.yoctoproject.org/>.
   Select your release in the version menu. The "Mega" Manual has all
   core manuals on one page for searching.
2. **"Embedded Linux Systems with the Yocto Project"** by Rudolf J.
   Streif (Prentice Hall, 2016). A long-form tutorial; its commands are
   for old releases, so use it for concepts.
3. **Bootlin training materials** -- <https://bootlin.com/training/>.
   The materials of all courses are freely available. The "Embedded
   Linux system development" and "Yocto Project and OpenEmbedded system
   development" courses fit this course.
4. **"Linux Device Drivers, Third Edition"** (Corbet, Rubini,
   Kroah-Hartman). Free online at <https://lwn.net/Kernel/LDD3/>
   under a Creative Commons licence. Old (it covers a 2.6 kernel), but
   the concepts help when you have to write a driver.
5. **The Linux kernel's own `Documentation/` tree** -- read what
   matches the subsystems you touch.
6. **LWN.net** -- weekly Linux kernel news and in-depth articles.
7. **Devicetree Specification** -- <https://www.devicetree.org/specifications/>.
   The formal spec; useful when you have to read or write a `.dts`.
8. **Raspberry Pi documentation** --
   <https://www.raspberrypi.com/documentation/>.
9. **Vendor BSP documentation** for whatever SoC you actually use
   (TI, NXP, ST, Rockchip). Quality varies, but it is the primary
   source for the chip.

When you're stuck:

- **Yocto IRC** (Internet Relay Chat: text chat channels; `#yocto` on
  Libera Chat).
- **Yocto mailing list** -- <https://lists.yoctoproject.org/g/yocto>;
  archived and searchable.
- **`bitbake -e <recipe> | less`** -- the answer to "why does this
  variable have this value" is usually in there.
