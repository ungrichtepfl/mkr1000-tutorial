# mk1000

SoC with Arm Cortex-M0 32-bit SAMD21 processor, with a ECC508 crypto-chip.

## Docs

- [MKR-1000 SoC](https://docs.arduino.cc/hardware/mkr-1000-wifi/)
- [ATSAMW25 Wifi Module](https://www.microchip.com/en-us/product/atsamw25): the board uses the MR510PB variant (with crypto chip); datasheet DS70005460A covers it
- [ATWINC1500 - Wi-Fi controller](https://www.microchip.com/en-us/product/atwinc1500): errata DS80000909A in `docs/ATWINC1500/` (lists chip ID 1503A1; this board's WINC reads 1503A0, firmware 19.4.4)
- [SAM D21 - MCU](https://www.microchip.com/en-us/product/atsamd21g18): family datasheet, silicon errata, SAM-BA bootloader app note (AT07175)
- [Cortex-M0+](https://www.arm.com/products/silicon-ip-cpu/cortex-m/cortex-m0-plus): Devices Generic User Guide (DUI0662B), Technical Reference Manual (DDI0484), Software Developers Errata Notice (ARM-EPM-018879)
- [Procedure Call Standard for the Arm Architecture (AAPCS32)](https://github.com/ARM-software/abi-aa/releases): calling convention, register use and stack rules (6.2.1: SP mod 8 = 0 at a function call); release 2026Q3 in `docs/Cortex-M0/`
- [MCP73830 - Charge Management Controller](https://www.microchip.com/en-us/product/mcp73830)
- [ATECC508A - Crypto Chip](https://www.microchip.com/en-us/product/atecc508a): only a summary datasheet is public (`docs/ATECC508A/`)
  - [CryptoAuthLib](https://github.com/MicrochipTech/cryptoauthlib): Microchip's driver library; reference for the command set and packet format
  - [ArduinoECCX08](https://github.com/arduino-libraries/ArduinoECCX08): small Arduino driver for the same chip on MKR boards
- [Compiling baremetal C program for Arm Cortex-M0+](https://gist.github.com/mohamed/ecda6ae2ea8430f7454e8e5279b6992c)
- [Hex cheat sheet](https://remcycles.net/blog/hex_address_cheatsheet.html)
- [Cortex M0+ Assembly Reference](https://users.ece.utexas.edu/~valvano/EE445L/ebook/CortexM0.htm)
- [Writing your own startup code for Cortex-M](https://developer.arm.com/community/arm-community-blogs/b/architectures-and-processors-blog/posts/writing-your-own-startup-code-for-cortex-m)
- [Programming of ARM Cortex-M microcontrollers](https://svenssonjoel.github.io/pages-2021/cortex-m-assembler-0/index.html)

## SDK

- [CMSIS](https://github.com/ARM-software/CMSIS_6)

## Programmer

- [bossac](https://github.com/shumatech/BOSSA): Compiled from source
