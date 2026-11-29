# Designing your own MKR1000-class board: a self-guided course

A fourth course for the same journey. In the bare-metal course you wrote
software for a board that someone else designed. In this course you
design and build that board yourself: a PCB (printed circuit board) that does what the Arduino
MKR1000 does (USB (Universal Serial Bus), LiPo (lithium polymer: a light, rechargeable cell type) battery, WiFi, crypto chip, headers) and runs the
firmware you already wrote.

Prerequisite: the bare-metal course (`guide/mkr1000-baremetal-course.md`)
up to Module 12 (you need a working SWD (Serial Wire Debug: the two-wire debug interface of ARM chips) probe), and its Appendix D, which
covers KiCad, the project layout and the git workflow for PCB files. This
course does not repeat Appendix D; it points to it.

The philosophy is the same as in the other courses: Socratic. Every
concept is explained in full -- why a block is needed and what goes
wrong without it -- but **you** pick the part values, **you** do the
calculations, and **you** look the numbers up in the datasheets. Where a
value is your exercise, the course gives the formula, the datasheet
section and a hint, not the answer.

All prices, stock levels and lifecycle states in this course were
**checked on 2026-11-29**. They change often. Check them again before you
order.

---

## Target facts you'll keep referring to

- **The board you build**: a bare **ATSAMD21G18A** (the same MCU (microcontroller unit: processor, memory and peripherals on one chip) as on the
  MKR1000) plus a **separate WiFi module**, an **ATECC608B** crypto chip, a
  **USB-C** receptacle, a single-cell **LiPo charger**, a **3.3 V
  regulator**, a **32.768 kHz crystal**, reset, an **SWD header**, headers
  and LEDs (light-emitting diodes).
- **Why not the MKR1000's module**: the MKR1000 uses an ATSAMW25 module
  (SAMD21 + ATWINC1500 + ATECC508A in one can). That module is end of
  life, so you build the same function from separate parts.
- **Recommended WiFi module**: **ATWINC1500-MR210PB**. Digi-Key CH lists it
  as "Active" with stock. It is the same WiFi chip as on the MKR1000, so
  your WINC1500 driver work carries over. The alternative is an
  **ESP32-C3-MINI-1** (variant -N4X) with Espressif's AT (from "attention": it takes text commands that start with "AT") firmware over UART (universal asynchronous receiver-transmitter: a simple serial interface)
  (Module 5.3 explains the trade-off).
- **Who solders what**: the PCB fab assembles the fine-pitch parts (PCBA: printed circuit board assembly).
  You hand-solder the connectors and through-hole parts.
- **Main documents** (most are already in `docs/`):
  1. **SAM D21/DA1 Family Data Sheet** DS40001882 (local copy: revision L).
     **Chapter 45 "Schematic Checklist"** is the backbone of the MCU
     circuit. Chapter 37 ("Electrical Characteristics at 85 °C") has the
     numbers. Section 8.2 has the power pins.
  2. **ATWINC15x0-MR210xB Data Sheet** DS70005304 (local copy: revision F):
     pins (Table 2-1), supply and current (Tables 3-2, 3-4), power-up
     sequence (section 7.4), application schematic (Figure 9-1), placement
     and antenna keep-out (section 11.1).
  3. **MCP73830/L Data Sheet** DS20005049E (`docs/MCP73830/`): the LiPo
     charger the MKR1000 uses.
  4. **MKR1000 schematic** (`docs/ABX00004/`, two sheets): a working
     reference design to compare with. Sheet 2 is the power path.
  5. Documents you download (links in Appendix B): ATECC608B summary data
     sheet DS40002239A, MCP73831/2 data sheet DS20001984H, AP7215 and
     AP7361C LDO (low-dropout regulator: makes a lower, stable voltage) data sheets, Microchip AN1914 (AN: application note; USB-C device port), Microchip
     AN2648 (32.768 kHz crystals), the ESP32-C3-MINI-1 data sheet, the USB
     2.0 specification, the USB Type-C specification Release 2.0, and the TI (Texas Instruments)
     BQ297xx data sheet SLUSBU9I (cell protection).
- **Tools** (all local, all text files in git): **KiCad 10** (10.0.8 is the
  current stable release and the Void package version), `kicad-cli` for
  ERC (electrical rules check: KiCad's automatic schematic check), DRC (design rules check: KiCad's automatic layout check) and all exports, **KiBot** or the **Fabrication Toolkit** for fab
  outputs, **build123d** or **CadQuery** for the enclosure, **Bambu Studio**
  or **OrcaSlicer** for your Bambu Lab **P2S**.

> Action 0: download the documents of point 5 into `docs/` (see
> Appendix B for the links). Then open the SAMD21 data sheet at chapter 45
> and read it once from start to end (it is about ten pages). Do not try
> to understand everything yet. Write down every part the chapter asks you
> to add around the chip. That list is your first draft of the MCU
> schematic, and Modules 3 and 4 explain each item on it.

---

## Course map

| Part | Module | Topic |
|---|---|---|
| **0. The goal** | 0 | What you build, and what changes compared to the MKR1000 |
|  | 1 | The board as subsystems, and why each one exists |
| **I. Electronics you need** | 2 | Power: USB, power path, regulator, LiPo charging and protection, heat |
|  | 3 | Decoupling, bulk capacitors, ground planes and return paths |
|  | 4 | Signals: pull-ups, reset, crystal, LEDs, ESD (electrostatic discharge: a static shock spark), USB pair, antenna |
| **II. Parts** | 5 | Choosing and checking the parts |
| **III. On the bench** | 6 | Test equipment and a phased shopping list |
|  | 7 | Bench experiments before the PCB |
| **IV. Design** | 8 | Schematic and ERC in KiCad |
|  | 9 | Layout and DRC |
|  | 10 | Fab outputs, BOM (bill of materials: the parts list)/CPL (component placement list: where each part sits), ordering, import to Switzerland |
| **V. Build** | 11 | Hand-soldering the connectors and through-hole parts |
|  | 12 | Bring-up: first power-on, SWD, bootloader, tests |
| **VI. Mechanics** | 13 | An enclosure as code for the Bambu Lab P2S |
| **Appendices** | A | Glossary |
|  | B | Resources: documents, application notes, books, videos |
|  | C | Where to look things up (data sheet index) |
|  | D | Open points: things this course could not verify |

![The way through this course](diagrams/pcb-design-flow.svg){width=36%}

---

## Module 0 -- What you build, and what changes

### 0.1 The goal

At the end of this course you hold a board that:

- enumerates as a USB device through a USB-C receptacle,
- runs from USB or from a single LiPo cell, and charges the cell from USB,
- connects to WiFi,
- has a crypto chip on I2C (Inter-Integrated Circuit: a two-wire bus between chips),
- brings the SAMD21's pins out to headers,
- runs your bare-metal firmware from the other courses, and the Arduino
  SAM-BA (SAM Boot Assistant: Microchip's bootloader for SAM chips) bootloader, with no or very small changes.

The last point is a design rule, not a wish. Every pin you assign
differently from the MKR1000 is a change in your linker script, your
startup, your drivers or the bootloader. So the default for every signal
is: **use the same SAMD21 pin as the MKR1000**, and change it only with a
reason you can write down.

### 0.2 Why you cannot just copy the MKR1000

Copying the MKR1000 schematic is a good first idea, and a large part of
your design will look like it. But four things force you to change it:

1. **The ATSAMW25 module is end of life.** Inside it are three chips
   (SAMD21, ATWINC1500, ATECC508A). You place them as separate parts, so
   you now design the connections that were inside the module: the SPI (Serial Peripheral Interface: a fast four-wire bus between chips)
   bus to the WiFi chip, its enable and reset lines, the I2C bus to the
   crypto chip, and the MCU's own support circuit.
2. **Parts went out of stock.** The MKR1000's USB ESD protection, the
   Nexperia PRTR5V0U2X, shows 0 in stock at Digi-Key CH with the next
   delivery expected in December 2027. You need a different part.
3. **The MKR1000 has no over-discharge protection for the battery**
   (Module 2.6). A LiPo cell that is drained too far is damaged. You must
   solve this.
4. **The 3.3 V regulator on battery power works at its limit** (Module
   2.4). You will check whether that is good enough for you.

You also change the connector from micro-USB to USB-C, which brings a
new circuit (the CC (configuration channel: USB-C pins that detect a connection) resistors, Module 2.2).

### 0.3 Keep the firmware compatible

> Action: make a pin table in a text file in your repository (Markdown or
> CSV (comma-separated values: a plain-text table)). One row per SAMD21 pin you use: pin name (e.g. PA20), function
> (LED, UART TX (transmit), WiFi SPI MOSI (master out, slave in: data from the MCU to the chip), ...), where it goes on the MKR1000, where
> it goes on your board. Sources:
>
> - the MKR1000 schematic sheet 1 (`docs/ABX00004/`): crystal, USB, SWD,
>   reset, LEDs, header pins;
> - the module data sheet DS70005460A
>   (`docs/ATSAMW25-MR210PB/`): which SAMD21 pins go to the WINC1500 and
>   the ATECC508A **inside** the module;
> - your own WiFi driver code from the bare-metal course (Module 14):
>   which pins does it use for SPI, chip select, IRQ (interrupt request: the chip signals the MCU), CHIP_EN and RESET_N?
>
> Do the data sheet and your code agree? If not, find out why before you
> go on.

The Arduino SAM-BA bootloader adds its own pin needs. Look at its source
in your Arduino installation:
`~/.arduino15/packages/arduino/hardware/samd/1.8.14/bootloaders/zero/board_definitions_arduino_mkr1000.h`.

> Action: in that file, find (a) which pin drives the bootloader's LED,
> (b) which SERCOM (serial communication interface: the SAMD21's configurable serial block) and pins it uses for its UART, (c) which USB VID/PID (vendor ID / product ID: numbers that identify a USB device)
> it reports. Then read `board_init.c` in the same folder: which clock
> source does the MKR1000 build use (the `CRYSTALLESS` macro is not set
> for the MKR1000)? What happens in that code if the 32.768 kHz crystal
> does not oscillate? Keep the answer in mind for Module 4.3 and Module 12.

The VID/PID pair in that file belongs to Arduino. Your board then
identifies itself to your PC (personal computer) as an MKR1000. For a board that stays on
your desk that is practical (the host tools recognise it). Decide for
yourself whether that is what you want.

---

## Module 1 -- The board as subsystems

A board is a set of subsystems. Each one exists because without it
something specific goes wrong. Learn the "something specific" for each
block; it is what lets you judge a schematic, including your own.

![Your target board: shaded blocks handle power, white blocks run at 3.3 V](diagrams/pcb-board-blocks.svg){width=100%}

### 1.1 USB-C receptacle

**What it does**: brings in 5 V power (VBUS, bus voltage: the 5 V supply wire of USB) and the USB data pair (D+/D-)
from your PC or a charger.

**Why the extra parts**: a USB-C source keeps VBUS switched off until it
detects a device on the CC pins. Your board tells the source "a device is
here" with a resistor **Rd** (pull-down resistor) from each CC pin to GND (ground: the 0 V reference). Without the Rd
resistors, a USB-C-to-C cable gives your board **no power at all**. The
receptacle also has two D+ and two D- pins (for the two plug
orientations); you connect them together. ESD protection sits right at
the connector (Module 4.5). Module 2.2 explains all of this with sources.

### 1.2 VIN pin (optional)

**What it does**: a second 5 V input, for a board that is built into a
larger device. The MKR1000 has one. You decide if yours needs one. If it
has one, the power path must decide what happens when VIN and USB are
present at the same time (Module 2.3).

### 1.3 Power path

**What it does**: chooses where the board takes its power from: USB (or
VIN) when present, otherwise the battery.

**Without it**: if you just connect USB 5 V and the battery together, the
5 V source drives current straight into the cell (uncontrolled charging,
dangerous), or the cell back-feeds the USB port.

### 1.4 LiPo charger

**What it does**: charges the cell with the constant-current /
constant-voltage method a lithium cell needs, stops at the right voltage
(4.2 V for the MCP73830), and reports the state on a STAT pin.

**Without it**: a lithium cell that is charged above its maximum voltage
or with too much current can overheat and catch fire. There is no "simple"
way to charge a LiPo without a charger chip.

### 1.5 Cell protection

**What it does**: disconnects the cell when its voltage falls too low
(over-discharge), and usually also on over-voltage and over-current.

**Without it**: when the battery is empty, the board keeps drawing a
small current until the cell is far below its safe minimum. A deeply
discharged LiPo cell can be damaged for good. The MKR1000 has **no**
over-discharge protection on the board (Module 2.6).

### 1.6 3.3 V regulator

**What it does**: makes a stable 3.3 V rail from 5 V (USB) or from the
cell (3.0 V to 4.2 V).

**Without it**: the SAMD21 accepts at most 3.63 V on its supply pins
(data sheet Table 37-3), so 5 V or a full cell at 4.2 V would damage it.

### 1.7 The MCU and its support circuit

**What it does**: the ATSAMD21G18A runs your firmware. Around it sit one
decoupling capacitor per supply pin, bulk capacitors, a filter for the
analog supply (VDDANA), and a capacitor on the output of its internal
1.2 V regulator (VDDCORE).

**Without the support circuit**: random resets, wrong ADC (analog-to-digital converter: measures a voltage) readings, USB
that fails "sometimes", a chip that does not start at all (no VDDCORE
capacitor). Module 3 explains why.

### 1.8 32.768 kHz crystal

**What it does**: a precise time reference. Your clock code locks the
48 MHz DFLL (digital frequency-locked loop: makes 48 MHz from a slow reference) to it (bare-metal course Module 11), and the RTC (real-time counter: keeps time) counts with
it.

**Without it**: the clock is less accurate; USB in device mode needs a
48 MHz clock within +/-0.25 % (data sheet section 37.15). And for your
board in particular: the MKR1000 build of the bootloader **waits for the
crystal** before it starts (Action in 0.3).

### 1.9 Reset

**What it does**: a button and an RC (resistor-capacitor) filter on the RESET pin.

**Without the RC filter**: noise on the reset line can reset the chip at
random. The data sheet calls the RC filter "critical for reliable
operation" in noisy environments (section 45.1.1). Without the button, you
lose the double-tap that starts the bootloader.

### 1.10 SWD header

**What it does**: connects your debug probe (SWDIO, SWCLK, RESET, GND,
target voltage).

**Without it**: a new SAMD21 has **empty flash**. There is no bootloader,
so there is no way to program it over USB. SWD is the only way in. Your
board must have an SWD connector, and it must work the first time.

### 1.11 WiFi module

**What it does**: a complete WiFi radio with its own processor and
antenna. The SAMD21 talks to it over SPI (WINC1500) or UART (ESP32-C3
with AT firmware).

**Without care in the layout**: bad range or no connection at all. The
antenna needs a copper-free area on all layers (Module 4.7), and the
module draws current peaks of several hundred mA when it transmits
(Module 2.4).

### 1.12 Crypto chip

**What it does**: the ATECC608B stores private keys that cannot be read
out, and signs with them. It talks I2C.

**Without it**: the board works, but you lose the hardware key store
that the MKR1000 has (bare-metal course Appendix C.2).

### 1.13 Headers

**What they do**: bring the MCU's pins out. If you keep the MKR1000's
header layout, MKR shields fit. Decide early: the headers set the board's
size and shape, and so the enclosure.

### 1.14 LEDs

**What they do**: a power LED, a charge LED (driven by the charger's STAT
pin) and a user LED (the bootloader's LED pin). They cost almost
nothing and save hours during bring-up: a dark power LED tells you at
once where to look.

> Action: for each block above, find the matching part on the MKR1000
> schematic (`docs/ABX00004/ABX00004-schematics.pdf`, both sheets). Write the reference designator next to the
> block name in your notes (for example "charger: U1 MCP73830"). Which
> blocks of the list have **no** part on the MKR1000?

---

## Module 2 -- Power

Power is where most first boards fail. This module explains the power
side from the USB connector to the 3.3 V rail.

### 2.1 Five equations you use all the time

You need only a few relations for this course. Learn them by heart:

| Relation | Formula | Used for |
|---|---|---|
| Ohm's law | V = R * I | resistor values, voltage drops on traces and cables |
| Power | P = V * I = I * I * R | heat in regulators, resistors, chargers |
| Capacitor | I = C * dV/dt | inrush current, decoupling, how fast a rail can change |
| Inductor (and every wire) | V = L * dI/dt | why fast current steps make voltage spikes |
| RC time constant | tau = R * C | reset filter, pull-up rise time |

Two units to keep straight: a **unit of charge** is coulomb (C = A * s), a
**capacitance** is farad (F = C/V). A capacitor of 10 uF charged to 5 V
holds 50 uC.

#### Reading a data sheet's electrical tables

Almost every exercise in this course asks for a number from a data
sheet's electrical tables. These tables have the same structure in
every maker's data sheet:

- **Absolute maximum ratings**: the limits beyond which the part may be
  damaged. They are not operating values. The MCP73830 data sheet
  (`docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`, section 1.0)
  says so directly: "This is a stress rating only and functional
  operation of the device at those or any other conditions above those
  indicated in the operational listings of this specification is not
  implied."
- **Operating conditions / DC characteristics**: the range in which the
  part works as specified. Only these numbers are design values.
- **The header above the table** sets the conditions for every row:
  supply range, temperature range, and at which conditions the "Typ."
  column was measured.
- **Columns Min. / Typ. / Max.**: design with Min. and Max. "Typ." is a
  typical part at room temperature; your part may be anywhere between
  Min. and Max.
- **Conditions column**: a row is valid only under its conditions. The
  same parameter often has several rows for different conditions.
- **Footnotes**: a small number after a value points to a note that can
  change its meaning.

**Worked example (not one of your exercises).** Question: may the
MCP73830 charger be fed directly from USB VBUS? Open the MCP73830 data
sheet, section 1.0:

1. Header of the "DC CHARACTERISTICS" table: "all limits apply for VDD =
   [VREG(Typical) + 0.3V] to 6V, TA = -40°C to +85°C. Typical values are
   at +25°C". So the limits are valid for room and outdoor temperatures.
2. Row "Input Voltage Range", symbol VDD: Min. 3.75 V, Max. 6 V.
3. USB VBUS is 4.75 V to 5.25 V (Module 2.2). Both ends are inside
   3.75 V to 6 V, so the charger is specified over the whole USB range.
4. "Absolute Maximum Ratings": VDD, VBAT 7.0 V. This is the margin left
   for a voltage spike when a cable is plugged in, not a range to use.
5. Row "Supply Current" ISS has three lines: 0.6/2 uA (Shutdown), 500/900
   uA (Charging), 25/50 uA (Standby; CE = VDD; CE: charge enable pin). Which line you use
   depends on what the charger is doing.
6. Note 1 under the table: "Not production tested. Ensured by design."
   Rows that point to this note are not measured on every part.

Common mistakes when reading these tables:

| Mistake | Result |
|---|---|
| Using the absolute maximum as the operating limit | the part runs outside its specification, or is damaged by the next spike |
| Using "Typ." as a limit | the design works on your bench and fails on another part or at another temperature |
| Taking a row without reading its condition | the number is for another mode, load or temperature |
| Ignoring the footnote marker | the value is only valid under the note's condition (example: SAMD21 Table 37-3, the "(1)" after 1.62 V) |

> Check: open the SAMD21 data sheet
> (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`), Table 37-2
> "Absolute Maximum Ratings" and Table 37-3 "General Operating
> Conditions". Which table gives the 3.63 V that Module 1.6 quotes, and
> which gives a higher value? Read footnote 1 of Table 37-3: which other
> table does it send you to, and when?

### 2.2 USB as a power source: what you may draw, and how USB-C turns on

**How much current?** The USB 2.0 specification, Table 7-7 "DC Electrical
Characteristics", gives the limits a device must keep:

- before the host has configured the device: at most **100 mA**
  ("Unconfigured Function/Hub (in)", ICCINIT);
- after configuration as a high-power device: at most **500 mA**;
- the voltage VBUS at a high-power port: **4.75 V to 5.25 V**.

The USB Type-C specification Release 2.0, section 2.3.4, gives the same
500 mA as the "Default" current for a USB 2.0 port. A USB-C source can
also advertise 1.5 A or 3.0 A on the CC line, and your device may read
that (Microchip AN1914, Table 2, gives the CC voltage ranges). Whether a
given PC port or charger enforces these limits is not something you can
rely on in either direction: design for the limits.

> Question: your charger charges at IREG, the WiFi module transmits at
> up to about 290 mA (Module 2.4), the MCU needs a few mA. Can all of
> this happen at the same time within 500 mA? What happens to your design
> if the host only gives 100 mA until your firmware has enumerated? Which
> of your loads can you switch off until then?

**How USB-C turns VBUS on.** The USB Type-C specification Release 2.0,
section 4.4.2 "VBUS", says: the source's VBUS pin "shall remain unpowered
... until a Sink is attached", and returns to unpowered when the sink is
removed. The source detects a sink through the CC pins: it has a pull-up
(Rp), the sink has a pull-down (Rd), and the source measures the voltage
of the divider. AN1914, section 2.3.1: "A UFP is required to connect both
CC pins to GND through a Rd resistor" (UFP: upstream facing port, the device side); Table 1 gives Rd = **5.1 kOhm**.
With a +/-10 % resistor the device can also read the source's current
capability; with +/-20 % it cannot.

So you need **two** resistors, one on CC1 and one on CC2. Why two and not
one shared resistor? Because the cable connects only one CC wire, and
which pin it lands on depends on how the plug is turned (AN1914, Figure 2,
shows the two resistors).

The same section 4.4.2 makes an exception: "Legacy hosts/chargers that by
default source VBUS when connected using any legacy USB connector
(Standard-A, Micro-B, etc.) to USB Type-C cable or adapter are exempted".
That is why a board with missing Rd resistors still works with an A-to-C
cable, and then fails with a C-to-C cable. This mistake is common; you
will test it on the bench (Module 7, Experiment 6).

AN1914 section 1.1.1: the receptacle has two D+/D- pairs (A6/A7 and
B6/B7); "In a typical design, the D+ and D- pins are simply shorted on
the PCB".

![USB-C receptacle as a USB 2.0 device: two Rd resistors, ESD array at the connector, shield through an RC (values marked ? are yours to choose)](diagrams/pcb-sch-usbc.svg){width=85%}

**Inrush current.** When you plug in the cable, every capacitor on the
VBUS side is empty. From I = C * dV/dt, a large capacitance charged in a
short time draws a large current. The USB 2.0 specification, section
7.2.4.1 "Inrush Current Limiting", sets the limit as an equivalent load:
"The maximum load (CRPB) that can be placed at the downstream end of a
cable is 10 uF in parallel with 44 Ohm." If you need more capacitance,
"the device must incorporate some form of VBUS surge current limiting".

> Action: as you draw the schematic (Module 8), keep a running sum of all
> capacitance that is connected to VBUS when the cable goes in. Count also
> the capacitance "visible through" the power path and the regulator (USB 2.0
> specification, section 7.2.4.1, says this explicitly; download, Appendix B). Is your sum below 10 uF? If not, what are
> your options?

### 2.3 The power path

#### How the MKR1000 does it

![MKR1000 power path, simplified from the schematic (sheet 2); values left out](diagrams/mkr1000-power.svg){width=100%}

Open sheet 2 of the MKR1000 schematic and follow this description with
your finger on the drawing:

1. **USB switch.** Q2A and Q2B (DMP2160UFDB, a dual P-channel MOSFET; MOSFET: metal-oxide-semiconductor field-effect transistor, a transistor switched by a voltage) are
   in series between VUSB and the 5 V node, **back to back**: their
   sources are joined, their gates are joined, and R8 (10 k) goes from
   sources to gates. Every MOSFET has a body diode between drain and source
   (look at the symbol in the schematic). Back to back, the two body diodes point in opposite directions, so the
   switch blocks current in **both** directions when it is off. The gate
   node (net "USB ID") is pulled to GND by the N-channel MOSFET Q1B to
   turn the switch on. Q1B's gate gets VUSB through the divider R6/R1
   (100 k/100 k) with C1 (100 nF).
2. **VIN switch.** Q5A/Q5B are the same back-to-back pair from VIN, turned
   on by Q4B, whose gate gets VIN through R11/R12 with C6.
3. **Priority.** VIN, through the divider R7/R2, drives Q1A. Q1A pulls
   Q1B's gate low and so turns the USB path **off** when VIN is present.
   VIN has priority over USB. There is no diode-OR.
4. **5 V node.** It feeds the charger MCP73830 (VDD), the LEDs and the 5 V
   header pin.
5. **Battery.** The JST connector J2 goes through F1 (MF-FSMF050X-2, a
   resettable PTC fuse; PTC: positive temperature coefficient, its resistance rises when hot) to the VBAT node, which is the charger's output.
6. **Load switch to the LDO.** Q3A (P-channel MOSFET in an SIA817EDJ)
   connects the battery to the LDO input. Its gate is tied to the 5 V node,
   with R10 (100 k) to GND. With 5 V present the gate is high, so Q3A is
   off. With no 5 V, R10 pulls the gate low, Q3A turns on, and the battery
   feeds the LDO. Q3B, a Schottky diode in the same package, goes from the
   5 V node to the LDO input: with 5 V present, the LDO is fed from 5 V
   through the diode.
7. Q4A is unused (gate and source tied to GND).
8. The "USB ID" node also goes to the micro-USB ID pin and through R9 to
   PA18. With an OTG (On-The-Go: lets a USB device act as host) cable (ID pin grounded), Q2 turns on regardless of
   Q1B, so the 5 V node can feed the USB port (USB host mode). This
   reading of the circuit is an interpretation, not a statement from
   Arduino: check it yourself.

Note two things. First, the charger is **not** between the battery and
the load: the 3.3 V regulator is fed from 5 V or from the battery, never
"through" the charger. Second, with USB present, the regulator input is
5 V minus a Schottky diode drop. Keep that in mind for the heat
calculation in 2.4.

> Action: for each of these four cases, write down which transistors are
> on and which path feeds the LDO: (a) USB only, (b) battery only, (c) USB
> and battery, (d) VIN and USB. Then: in case (c), where does the charge
> current for the battery flow, and where does the current for the board
> flow?

#### Your power path

You now have to decide what your board needs:

- Do you need VIN? If not, the VIN switch and the priority circuit go
  away.
- Do you need USB host mode (OTG)? USB-C has no ID pin; host mode on USB-C
  is a different topic (a source needs Rp instead of Rd). If you do not
  need host mode, you can drop that part of the circuit.
- What is the simplest circuit that does case (a) to (c) above safely?

A **diode-OR** (one diode from 5 V, one from the battery, both into the
LDO input) is the simplest power path. Its cost is the diode's forward
voltage, which you lose on the battery side, and the battery is only
separated from the 5 V side by a diode. A **MOSFET switch** like the
MKR1000's Q3A loses much less voltage, because a fully-on MOSFET behaves
like a small resistor.

> Question: with a diode-OR, at what cell voltage does your 3.3 V rail
> start to drop? (You need the diode's forward voltage at your load
> current from its data sheet, and the LDO dropout from 2.4; diode and
> MOSFET data sheets are not in `docs/`, download them for your parts.) Compare
> with a P-MOSFET switch: what number from the MOSFET's data sheet do you
> need instead? Pick the topology. If you copy the MKR1000's circuit,
> check the lifecycle and stock of each transistor first (Module 5.1).

### 2.4 The 3.3 V regulator: load, dropout and heat

A **linear regulator** such as an LDO makes a lower output
voltage by "burning" the difference as heat in a transistor. Three
numbers decide if an LDO fits.

![The regulator with its input and output capacitors](diagrams/pcb-sch-ldo.svg){width=70%}

**1. Load current, including peaks.** Add up what the 3.3 V rail must
deliver:

- the WiFi module: ATWINC1500 data sheet Table 3-4: in ON_Transmit up to
  **269 mA** on VBATT plus **22 mA** on VDDIO (at 3.3 V, 25 °C). For the
  ESP32-C3-MINI-1: data sheet Table 6-4, TX peak **350 mA**, and section 6.2
  asks for a supply that delivers at least **0.5 A**;
- the SAMD21: Table 37-8 (device variant A, see Module 4.3 for how to
  find your variant) lists the active current;
- the ATECC608B: summary data sheet, "Active Power Supply Current";
- LEDs and anything on the headers.

The MKR1000's regulator is the Diodes **AP7215-33** (SOT89-3; SOT: small outline transistor, a small package). Its data
sheet (Rev. 1) gives 600 mA maximum output current (at VIN = 5.3 V) and a
750 mA current limit.

**2. Dropout.** An LDO needs its input to be higher than its output by at
least the **dropout voltage**. Below that, the output simply follows the
input minus the dropout. The AP7215 data sheet gives a dropout of 100 mV
maximum at 30 mA and **250 mV maximum at 100 mA**. It gives **no value at
higher current**. Its recommended input range starts at 3.3 V.

Now combine this with the battery. A single LiPo cell is at 4.2 V when
full (the MCP73830's charge voltage) and falls during discharge towards
3.0 V or lower.

> Exercise: (a) With 250 mV dropout, at what cell voltage does the 3.3 V
> rail start to fall, at 100 mA load? (b) The WiFi module transmits at
> almost 300 mA, where the AP7215 data sheet (download, Appendix B) gives
> no dropout value at all. What
> does that mean for your design: what can you say, and what can you not
> say? (c) Find the lowest supply voltage at which each chip still works:
> SAMD21 (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`: Table 37-3; and for USB,
> section 37.15), ATWINC1500 (`docs/ATWINC15x0-MR210xB-Wi-Fi-Module-Data-Sheet-DS70005304.pdf`: Table 3-2,
> both VBATT and VDDIO), ATECC608B (summary data sheet). Which chip sets
> the limit? (d) Below that limit the board must not run. How does the
> SAMD21's brown-out detector BOD33 (data sheet section 8.4 and the
> SYSCTRL (system controller) chapter) help here?

This is a real limit of the MKR1000 design, not an exam trick: on battery,
for a large part of the discharge, the "3.3 V" rail is not 3.3 V.

An alternative LDO is the Diodes **AP7361C-33** (1 A, SOT-223). Its data
sheet (DS37274 Rev. 5-2) gives a dropout of 140 mV maximum at 300 mA and
340 mV typical at 1 A for outputs from 2.6 V to 3.3 V. But Digi-Key CH
showed **0 in stock** with 44 weeks lead time; JLCPCB lists it as part
C500795 (Extended), stock not readable. A part you cannot buy is not an
option, so check again before you decide.

> Question: the ATWINC1500 VBATT pin accepts 3.0 V to 4.2 V
> (`docs/ATWINC15x0-MR210xB-Wi-Fi-Module-Data-Sheet-DS70005304.pdf`, Table 3-2).
> That is the voltage range of a LiPo cell. What would change if you fed
> VBATT from the power-path output (battery or 5 V) instead of the 3.3 V
> rail? Look at the maximum rating of VBATT (Table 3-1) and at what the
> power-path output is when USB is plugged in. Look also at the power-up
> rule in section 7.4 (Table 7-2): VDDIO must not rise before VBATT. Is
> this a good idea for your board, or not?

**3. Heat.** All current through an LDO is drawn from the input. The power
lost in the LDO is

P = (VIN - VOUT) * IOUT

and its junction temperature is

TJ = TA + P * thetaJA

where TA is the ambient temperature and thetaJA is the thermal resistance from junction to ambient air in
°C/W (the same formula as in SAMD21 data sheet section 37.2.2).

> Exercise: on USB, the MKR1000 feeds the AP7215 from 5 V through a
> Schottky diode. Take VIN = 4.7 V (look up the real forward voltage of
> your diode). Compute P at 50 mA (idle) and at 300 mA (WiFi transmitting).
> The AP7215 data sheet (download, Appendix B) gives thetaJA = 173 °C/W for SOT89-3, measured on
> a single-sided board with "minimum recommended pad layout". What TJ do
> you get at 25 °C ambient? Compare with the maximum junction temperature
> in the data sheet. WiFi transmits in short bursts, so the average power
> is lower; but what does this calculation tell you about the copper area
> around the regulator?

### 2.5 LiPo charging

A lithium cell is charged in phases. The MCP73830 data sheet describes
them in section 5:

1. **Preconditioning** (section 5.3): a deeply discharged cell gets only a
   small current (10 % of the set current, or none, depending on the
   variant) until its voltage passes a threshold.
2. **Constant current** (section 5.4): the set current IREG.
3. **Constant voltage** (section 5.5): the voltage is held at 4.20 V and
   the current falls.
4. **Termination** (section 5.6): when the current has fallen to a set
   fraction of IREG, charging stops.

The charge current is set with one resistor on the PROG pin. MCP73830,
section 5.4, Equation 5-2:

IREG [mA] = 1000 / RPROG [kOhm], with RPROG from 1 to 10 kOhm.

The MCP73831 (DS20001984H, section 5.1.2) uses the same form of equation.

![The MCP73830 with its programming resistor, capacitors and charge LED (pin numbers from the data sheet)](diagrams/pcb-sch-charger.svg){width=85%}

> Exercise: on the MKR1000 schematic (`docs/ABX00004/ABX00004-schematics.pdf`) sheet 2, read the
> value of R3 on the PROG pin. Which charge current does the MKR1000 use?
> Then: the MCP73830 data sheet (`docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`),
> section 6.1.1.1, says the preferred fast-charge current is below
> the "1C rate" (C = the cell's capacity in mAh, so 1C for a 1000 mAh cell
> is 1000 mA), and asks you to use the cell maker's value. Pick the cell
> you want to use, find its data sheet (from the cell maker), and choose
> RPROG.

The charger is also a linear device: it burns (VDD - VBAT) * I as heat.
The worst case, section 6.1.1.3, Equation 6-1, is the moment the charger
switches from preconditioning to constant current, when the cell voltage
is lowest.

> Exercise: compute the worst-case power for your IREG with VDD = 5.25 V
> (USB maximum) and the preconditioning threshold of your variant (MCP73830 data sheet, `docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`,
> section 1.0, DC (direct current) characteristics table, "Precondition Voltage Threshold Ratio" times
> 4.2 V). The data sheet says that 0.55 W in the 2x2 TDFN (thin dual flat no-lead: pads under the edges, no legs) package gives
> about +10.45 °C with an infinite heat sink, but +50.1 °C "in the worst
> case (minimum PCB copper, natural convection)". What do you learn for
> the layout (section 6.2 shows a layout with vias in the thermal pad)?

Other details from the data sheet to check in your design:

- **STAT** (section 5.10, Table 5-1) is an open-drain output: it pulls low
  while charging and is high-impedance when done or when no battery is
  present. It can drive an LED directly (sink current: 16 mA typical, 30 mA
  maximum).
- **CE**: connect it so the charger is enabled. Could the
  MCU control it instead? What would that give you (Question in 2.2)?
- **Input capacitor, output capacitor**: section 6.1.1.3 recommends at
  least 1 uF on VBAT and gives voltage ratings for both capacitors.
- **Input over-voltage**: section 6.1.1.2 asks for transient protection on
  a hot-pluggable input such as USB, and shows a TVS (transient voltage suppressor: a diode that absorbs voltage spikes) diode in Figure 6-3.
- **No temperature input.** Neither the MCP73830 nor the MCP73831 has a
  pin for a thermistor in the cell (check their pin tables). The charger
  cannot know if the cell is too cold or too hot to charge. This is one
  of the reasons for the safety rules in 2.7.

### 2.6 Over-discharge: the problem the MKR1000 leaves to you

On both sheets of the MKR1000 schematic there is **no under-voltage
cut-off and no protection IC** (integrated circuit: a chip). The battery side has only:

- **F1**, a resettable PTC fuse, against over-current;
- the MCP73830's "Integrated Reverse Discharge Protection" (data sheet
  feature list and section 6.1.1.4). This stops the battery from
  discharging back into VDD when the input is shorted or removed. It is
  **not** an under-voltage cut-off.

There is also no voltage divider from the battery to an ADC pin on the
schematic, so the firmware cannot measure the battery voltage either.

So when the cell is empty, the board keeps drawing current: the LDO's
quiescent current (AP7215: 50 uA typical, 80 uA maximum), the SAMD21 in
whatever state it is in, the WiFi module, leakage. The cell discharges
further and further. Whether Arduino expects a cell with its own
protection circuit could not be verified.

> Exercise: estimate how long it takes until a 1000 mAh cell that has
> "just reached empty" (say 3.0 V) is drained by another 5 % of its
> capacity, if the board draws (a) 50 uA, (b) 5 mA, (c) 60 mA. What do
> these numbers tell you about leaving a board with a flat battery in a
> drawer?

You have three ways to solve it. Pick one (or combine them):

1. **A protected cell.** Many LiPo cells are sold with a small protection
   circuit board (PCM: protection circuit module) welded to the cell, under the tape. Check the cell's
   data sheet: does it state a protection circuit, and at what voltage
   does it cut off? If the shop cannot tell you, assume there is none.
2. **A protection IC on your board.** Example: the TI **BQ2970** family
   (data sheet SLUSBU9I, revised August 2024; product page status
   "Active" on ti.com). It watches the cell voltage and switches two
   external N-channel MOSFETs in the cell's negative line. The variants
   differ in thresholds; section 4, "Device Comparison Table", lists for
   example the **BQ29700**: over-charge detection 4.275 V, over-discharge
   detection 2.800 V. Section 9.2 shows the typical application. The
   package is a 1.5 mm x 1.5 mm WSON-6 (a tiny package with pads underneath, no legs), so the fab must assemble it.
   Whether JLCPCB stocks it was not checked.
3. **Firmware.** Measure the battery voltage (a divider to an ADC pin) and
   put the board into its deepest sleep below a threshold. This helps, but
   it is **not** a protection: the board still draws its sleep current,
   and a firmware bug or a hang means no protection at all. Use it in
   addition to 1 or 2, not instead.

> Question: for option 3, a resistor divider from the cell to the ADC
> draws current all the time. With two 1 MOhm resistors, how much? Is that
> a problem? What does the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`, chapter 33 "ADC"
> and Table 37-25 onwards) say about the source impedance the ADC can handle? How could a
> MOSFET switch the divider on only for a measurement?

> Question: for option 2, the protection IC sits between the cell and
> everything else, including the charger. Draw where it goes. Where does
> the PTC fuse go now, and do you still need it?

### 2.7 LiPo safety

A lithium cell stores a lot of energy in a small volume. Treat it with
care, at your desk and in your design:

- **Never charge above the charge voltage** set by the charger (4.2 V
  for the MCP73830 variants), and never above the cell maker's charge
  current.
- **Never short the cell.** Its internal resistance is small, so a short
  gives a very large current and heats the cell fast. Insulate the
  connector while you work.
- **Check the connector polarity before every first connection.** Cells
  from different shops come with different wire order in the same JST
  housing. Compare the cell's red wire with the "+" pin of **your**
  footprint, with a multimeter, before you plug it in.
- **Do not bend, dent or puncture a pouch cell**, and do not use a cell
  that has swollen.
- **Charge only where you can see it** while you test a new design, on a
  surface that does not burn.
- **In the enclosure** (Module 13): leave room so the cell is not
  pressed, and keep it away from the regulator and the charger, which get
  warm.

### 2.8 Thermal basics, once more

You have now used the same formula three times:

TJ = TA + P * thetaJA

What makes thetaJA smaller in practice: copper area connected to the
part's thermal pad or tab, vias from that copper to an inner or bottom
layer, and air movement. What makes it larger: a small pad, no vias,
a closed enclosure. The data sheet values are measured on a specific test
board (read the notes under the table); your board is different.

> Question: which three parts on your board get warm? For each, find the
> package, the thermal resistance in its data sheet, and the board it was
> measured on. (MCP73830: `docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`, section 6.1.1.3;
> the others are not in `docs/`, see Appendix B.)

---

## Module 3 -- Decoupling, bulk capacitors and ground

### 3.1 Why a chip needs a capacitor at each supply pin

A digital chip does not draw a smooth current. Every clock edge switches
thousands of transistors at once, and the chip draws a short current
spike. The supply current comes from the regulator through traces and
vias. Every trace has inductance, and from V = L * dI/dt, a fast current
change across that inductance gives a voltage drop. The result: at the
chip's pin, the supply voltage dips at every clock edge.

A **decoupling capacitor** next to the pin is a small local charge store.
It delivers the spike current over a very short path, and is recharged
slowly through the longer path from the regulator. The shorter the path
from the capacitor to the pin and back to ground, the smaller the
inductance of that path, and the better the capacitor works.

What goes wrong without it, or with a capacitor that is too far away:

- the chip resets at random, or the brown-out detector trips;
- the ADC readings are noisy (the analog supply carries the digital
  noise);
- fast signals (USB, SPI) see noise on their reference and give errors;
- the board radiates more (EMC: electromagnetic compatibility, about noise a device sends out and picks up) and is more sensitive to noise from
  outside.

### 3.2 A real capacitor is not just a capacitor

A real capacitor behaves like three parts in series: the capacitance C,
a small resistance **ESR** (equivalent series resistance) and a small
inductance **ESL** (equivalent series inductance, from the part's body,
its pads and the vias). Its impedance is:

- at low frequency, dominated by C: Z = 1 / (2 * pi * f * C), which falls
  as frequency rises;
- at high frequency, dominated by ESL: Z = 2 * pi * f * L, which rises
  with frequency;
- in between, at the **self-resonant frequency**
  f0 = 1 / (2 * pi * sqrt(L * C)), the impedance is lowest (about ESR).

So a capacitor works well only in a band of frequencies around f0. A
large capacitor (10 uF) is good at low frequencies (slow load changes,
WiFi bursts); a small one (100 nF) placed right at the pin covers higher
frequencies. That is why the SAMD21 checklist asks for both.

> Action: find the impedance-versus-frequency curve of a 100 nF and of a
> 10 uF ceramic capacitor in the size you plan to use (0402 or 0603), on a
> capacitor maker's product page (Murata, Samsung Electro-Mechanics, TDK
> and others publish them). Where is the minimum of each curve? Now look
> at the "DC bias" curve of the same 10 uF part: how much capacitance is
> left at 3.3 V and at 5 V? Ceramic capacitors of type X5R and X7R lose a
> large part of their capacitance under DC voltage, and more so in small
> packages. Write down the real value you will get, not the printed one.

### 3.3 The SAMD21 power pins and the checklist

The SAMD21 has four kinds of supply pins (data sheet section 8.2.1):

- **VDDIO**: I/O (input/output) lines, OSC8M (the internal 8 MHz oscillator) and XOSC (external multipurpose crystal oscillator);
- **VDDIN**: I/O lines and the internal regulator;
- **VDDANA**: I/O lines and the analog parts (ADC, AC (analog comparators), DAC (digital-to-analog converter), PTC (Peripheral Touch Controller: touch sensing, not the PTC fuse), the
  32 kHz oscillators);
- **VDDCORE**: the **output** of the internal regulator (about 1.2 V). It
  gets a capacitor and nothing else. Table 37-18 note: "Supplying any
  external components using the VDDCORE pin is not allowed".

VDDIN, VDDIO and VDDANA must all get the **same** voltage. GND is common
for VDDCORE, VDDIO and VDDIN; VDDANA has its own ground pin GNDANA.

Section 45.2, Figure 45-1 and Table 45-1 give the recommended circuit:

- one small ceramic capacitor per supply pin, "close to device (for every
  pin)";
- bulk capacitors;
- a capacitor on VDDCORE. Table 37-19 "Decoupling requirements" gives its
  range and an ESR limit of 1 Ohm;
- note 3: "An inductor should be added between the external power and
  the VDD for power filtering";
- note 4: a **ferrite bead between VDD and VDDANA** "for preventing
  digital noise from entering the analog power domain", with impedance
  targets (50 Ohm at 20 MHz and 220 Ohm at 100 MHz) and a warning to pick a
  bead with low DC resistance.

The values in Table 45-1 are marked "typical examples".

![SAMD21 supply pins: one capacitor per pin, a filter for VDDANA, and a capacitor on VDDCORE (the TQFP48 has more than one VDDIO and GND pin; the drawing shows the structure, not the pin count)](diagrams/pcb-sch-mcu-power.svg){width=100%}

> Action: from the pinout in the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`),
> section 5.2/5.3 (SAM D21G, 48 pins), list
> every supply and ground pin with its number. For each supply pin,
> decide its capacitor (value, size, voltage rating, dielectric) and write
> it into your pin table. Then decide: do you use the ferrite bead on
> VDDANA? Pick a real bead part and check its impedance curve against
> note 4, and its DC resistance against the VDDANA current. Compare your
> result with what the MKR1000 does (sheet 1 and 2; parts of it are inside
> the ATSAMW25 module, so not everything is visible).

A detail worth knowing: Table 7-6 "GPIO Clusters" (GPIO: general-purpose input/output, a normal digital pin) shows which I/O pins
take their current through which supply pin pair. Table 37-2 limits the
current per cluster (46 mA source, 65 mA sink). If you drive LEDs or
other loads from pins, this is where you check that one supply pin is
not overloaded.

### 3.4 Bulk capacitors

Bulk capacitors (several uF and more) handle the slow, large current
changes, and keep the regulator stable. Where your board needs them:

- **LDO input and output.** The regulator data sheet states what it needs
  for stability (AP7215: "Application Note" section, at least 1 uF
  ceramic on the output; AP7361C: at least 2.2 uF). Too little output
  capacitance, or the wrong ESR, and an LDO can oscillate.
- **At the WiFi module.** A step of almost 300 mA when the module starts
  to transmit. The ATWINC1500 data sheet, Figure 9-1, shows the module's
  own required capacitors (10 uF and 0.01 uF at pin 24, 1P3V_TP). For the
  supply pins themselves, the section 11.1 guideline asks for wide traces
  "for handling the peak TX current consumption".
- **Charger input and output** (Module 2.5).
- And remember the limit of 10 uF on VBUS (Module 2.2).

> Question: from I = C * dV/dt: the regulator needs some microseconds to
> react to a load step. Assume the WiFi module's current rises by 270 mA
> and the regulator needs 10 us to follow. If the rail may dip by at most
> 100 mV, how much capacitance must deliver the current meanwhile? (This
> is a rough model; Experiment 2 in Module 7 shows you the real answer on
> your MKR1000.)

### 3.5 Ground planes and return paths

Every current flows in a loop. The current that goes to a chip through a
supply trace or a signal trace comes back through ground. This return
current is not "gone" when it reaches a ground symbol on the schematic; it
flows through real copper on the board.

At low frequencies, the return current takes the path of lowest
resistance. At high frequencies (fast edges), it takes the path of lowest
**inductance**, which is the path directly **under the signal trace**,
in the nearest plane. If that plane is solid, the loop is small: little
radiation, little noise picked up, little crosstalk. If the plane has a
gap under the trace (a split, a slot, a row of vias that cut the copper),
the return current has to go around the gap. The loop becomes large, and
it works like an antenna.

Practical rules that follow from this:

- Use one **solid ground plane**. The usual advice for a board like this
  (Hartley's talk and TI SZZA009, Appendix B) is not to split it into
  "digital ground" and "analog ground", but to connect GNDANA to the same
  plane close to the pin and keep noisy currents away from the analog
  pins by placement. Read both sources and decide.
- **Never route a signal across a gap** in its reference plane.
- **Every decoupling capacitor gets its own short path to the plane**
  (a via right at its ground pad), and the supply pin gets its own short
  path to the capacitor.
- When a signal changes layer, its return current changes plane too.
  Put a ground via next to the signal via.
- The WiFi module wants an unbroken ground under it (ATWINC1500 section
  11.1: "There must not be any breaks in this GND plane", and a 3x3 grid
  of vias under the module's ground paddle).

These rules are easier on a 4-layer board, where one full inner layer is
ground (Module 9.2).

> Action: watch Rick Hartley's talk "How to Achieve Proper Grounding"
> (link in Appendix B). Then read Texas Instruments SZZA009 "PCB Design
> Guidelines For Reduced EMI" (EMI: electromagnetic interference, unwanted electrical noise). After that, look at the MKR1000 (the real
> board, with a magnifier): can you see where the ground copper is?

---

## Module 4 -- Signals and protection

### 4.1 Pull-up and pull-down resistors

A CMOS (complementary metal-oxide-semiconductor: the transistor technology of most chips) input that is connected to nothing **floats**: its voltage is not
defined, it picks up noise, and it can sit half-way between low and high,
where the input stage draws extra current. A **pull-up** (resistor to the
supply) or **pull-down** (resistor to ground) gives the line a defined
level when nobody drives it. A driver can still override it, because the
resistor is weak compared with the driver.

Where your board needs them, and why:

- **WiFi module enable and reset.** ATWINC1500 Table 2-1: CHIP_EN and
  RESET_N should connect "to a host output that defaults low at power
  up. If the host output is tri-stated, add a 1 MOhm pull-down resistor to
  ensure a low level at power-up." After a reset, the SAMD21's pins are
  inputs (tri-stated), so this applies to you. Section 7.4 (Table 7-2)
  also says CHIP_EN and RESETN "must be driven high or low, not left
  floating", and RESETN must go high at least 5 ms after CHIP_EN. That
  delay is your firmware's job; the pull-downs make sure the module stays
  off until the firmware is ready.
- **WiFi SPI configuration.** Table 2-1, SPI_CFG: "Tie to VDDIO through a
  1 MOhm resistor to enable the SPI interface."
- **I2C.** SDA (serial data) and SCL (serial clock) are open-drain: devices only pull low, a resistor
  pulls high. The bare-metal course, Appendix C.2, explains the trade-off
  (too weak: slow edges; too strong: too much current). Choose the value
  from the rise time: the bus capacitance C (pins plus traces) and the
  pull-up R form an RC circuit, so the rising edge takes about R * C to get
  most of the way up.

  ![I2C bus with its two pull-up resistors](diagrams/pcb-sch-i2c.svg){width=75%}

- **SWCLK.** Section 45.7: "a pull-up resistor on the SWCLK pin is critical
  for reliable operations."

> Exercise: in the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`, section
> 45.7), Table 45-8 recommends one value for the SWCLK pull-up, and
> Table 45-9 (Cortex Debug Connector, a page later) gives a different
> value for the same pin. Find both. Which do you use, and why? (There is
> no single right answer: think about what the pull-up must do when no
> probe is connected, and what load it is for the probe when one is.)

![SWD header: the 10-pin Cortex Debug Connector of data sheet Figure 45-11](diagrams/pcb-sch-swd.svg){width=80%}

The SAMD21 has internal pull-ups too (Table 37-15: RPULL 20 to 60 kOhm),
but they only work once firmware has enabled them, which does not help a
line that must be defined at power-up.

### 4.2 The reset circuit

The RESET pin resets the chip when it is low. Section 45.4 shows the
standard circuit (Figure 45-4):

- a **pull-up** to VDD (optional, because the pin has an internal
  pull-up; but it makes the level more robust against noise);
- a **capacitor** from RESET to GND: with the pull-up it forms a low-pass
  filter, so a short noise spike cannot pull the pin low long enough to
  reset the chip;
- a **resistor in series with the button**: without it, pressing the
  button would short the charged capacitor directly. The data sheet: this
  prevents "a current surge when shorting the filtering capacitor, which
  again can cause a noise spike".

![Reset circuit after data sheet Figure 45-4, with the SWD header's reset line](diagrams/pcb-sch-reset.svg){width=70%}

Figure 45-5 shows a second variant for "EFT immunity" (EFT: electrical fast transient, short fast voltage spikes),
with a note that it "does not filter low-frequency glitches, which makes
it not suitable ... for applications requiring debouncing on a reset
button".

> Exercise: compare the values in Figure 45-4 with the values in Table
> 45-3 of the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`, section 45.4). To which figure does the table belong? (Data sheets are written by
> people; tables and figures do not always agree. When they disagree, you
> find out which one fits your case, and note it.) Then compute the time
> constant tau = R * C of your chosen circuit. The RESET threshold is in
> Table 45-3 ("Below 0.36 * VDDIO" for VDDIO 2.7 V to 3.6 V). How long after
> the button is released does RESET pass the threshold? Is that a problem
> for the bootloader's double-tap, which needs two presses in a short time
> (bare-metal course Module 13.3)?

Your SWD probe also drives RESET (Module 12). The MKR1000 puts a small
series resistor between the SWD header's reset pin and the RESET node
(R15 on sheet 1). Why could that be useful?

### 4.3 The 32.768 kHz crystal and its load capacitance

A quartz crystal oscillates at its specified frequency only if it sees
the right capacitance across it, the **load capacitance CL**, which the
crystal maker states (for example 12.5 pF). That capacitance is made of
the chip's pin capacitance, the PCB traces, and two external capacitors
CLEXT (one from each crystal pin to ground). If the total is wrong, the
crystal runs slightly off-frequency (your clock is wrong by some ppm, parts per million);
if it is far off, or the crystal's ESR is too high, it may not start at
all.

The SAMD21 data sheet, section 37.13.1.2 "Crystal Oscillator
Characteristics", gives the **Load Capacitance Equation**:

CLOAD = ((CXIN + CLEXT) * (CXOUT + CLEXT)) / (CXIN + CLEXT + CLEXT + CXOUT) + CSTRAY

- CLOAD: the crystal maker's CL;
- CXIN, CXOUT: the chip's pin capacitances. For the 32 kHz oscillator,
  section 37.13.2.1.1 says the same equation applies, and the values are
  CXIN32 and CXOUT32 in **Table 37-50** (device variant A) or **Table
  37-51** (variants B, C, D, L);
- CSTRAY: the PCB capacitance, which the data sheet estimates as "1.5 pf
  per 12.5 mm" of trace;
- CLEXT: the value you solve for.

Read the equation as two capacitors in series (each pin's capacitance in
parallel with its CLEXT), plus the stray capacitance.

![The 32.768 kHz crystal with its two load capacitors (data sheet Figure 45-9)](diagrams/pcb-sch-crystal.svg){width=50%}

Microchip AN2648 (section 3.3, Equations 3-4 and 3-5) gives the same idea
in a more detailed form, with internal and parasitic capacitances listed
separately, and explains how to **measure** the effective load
capacitance on a real board.

> Exercise:
>
> 1. Which device variant is an ATSAMD21G18A? Read the ordering code in
>    the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`), section 3 ("SAM D21 Ordering Information"): the letter after the
>    flash size is the variant.
> 2. From the right table, take CXIN32, CXOUT32, the maximum CL and the
>    maximum ESR.
> 3. Candidate crystal: the Epson FC-135 (JLCPCB part C32346, a "Basic"
>    part). The JLCPCB part page lists CL = 12.5 pF and ESR = 70 kOhm.
>    Confirm these in the Epson data sheet (not in `docs/`; download
>    it from Epson). Does the ESR fit the table?
> 4. Solve the equation for CLEXT, with a stray capacitance for your
>    estimated trace length. Round to a standard capacitor value.
> 5. The MKR1000 uses 20 pF capacitors on its crystal (sheet 1, C9 and
>    C11). With your numbers, what load does a 12.5 pF crystal see with
>    20 pF? Do you know which crystal the MKR1000 uses, and its CL? (The
>    schematic does not say.) What does this teach you about copying
>    values from a reference design?

The data sheet is not consistent here, and you should know it:

- section 45.5.3 refers to "Table 41-40" for the internal load
  capacitance. Chapter 41 is the 125 °C chapter. For the -AU/-MU parts
  (85 °C), use chapter 37;
- Table 45-6 gives a maximum ESR of 313 kOhm at CL = 12.5 pF, while Table
  37-50 gives 141 kOhm (variant A, "Safety Factor = 3"). Use the stricter
  value.

Layout rules from section 45.5.2 and 45.5.3: the crystal "must be located
as close as possible to the device", because long lines add load and
pick up crosstalk; and "keep the neighboring pins as steady as possible"
(see Table 7-3 "Oscillator Pinout": XIN32 is PA00, XOUT32 is PA01). No
other traces under or between the crystal lines.

And for your board in particular: the MKR1000 build of the SAM-BA
bootloader enables XOSC32K and then waits in a loop until the oscillator
reports "ready" (`board_init.c`, the loop on `SYSCTRL_PCLKSR_XOSC32KRDY`).
If your crystal does not start, the bootloader hangs before it enables
USB. Your board then looks "dead" on USB, while SWD still works.

### 4.4 LED current resistors

An LED needs a fixed current, not a fixed voltage. Its forward voltage Vf
is almost constant (it depends on the colour; the LED data sheet gives
it), so the resistor sets the current:

R = (Vsupply - Vf) / I

![Two ways to drive an LED: (a) directly from a pin, (b) through an N-channel MOSFET](diagrams/pcb-sch-led.svg){width=60%}

> Exercise: pick a green LED and find its Vf at your chosen current in its
> data sheet. Compute R for 3.3 V supply. Then check the pin: Table 37-15 of the SAMD21 data sheet
> (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`) gives the maximum IOH/IOL (output current when the pin is high / low) of a SAMD21 pin (it depends on the DRVSTR (drive strength)
> setting). Can a pin drive your LED directly? The MKR1000 drives its two
> LEDs on sheet 1 through 2N7002 MOSFETs (Q6A/Q6B). Why might they have
> done that? What does R21/R19 (100 k from the gate to GND) do at power-up?

For the charge LED on the charger's STAT pin, compute the resistor the
same way, but with the supply of the LED's anode (5 V or the cell?) and
the STAT pin's sink current. Look at the MKR1000: where do DL1 and DL2
on sheet 2 get their supply?

### 4.5 ESD protection

**Electrostatic discharge** (ESD) is the spark when you touch something
after walking on a carpet: several kilovolts, for a few nanoseconds. A
USB connector is touched by people and by cables, and its pins go
straight to the MCU. The chip's own protection diodes are small (the
SAMD21 data sheet has an explicit ESD warning next to Table 37-2).

An **ESD protection device** (TVS array) sits between the connector pins
and ground. In normal operation it does nothing. When the voltage on a
line goes far above or below the normal range, it conducts and diverts
the discharge current to ground, before it reaches the chip.

SAMD21 section 45.8 (after Figure 45-14): add transient suppressors on
D+, D- and VBUS, "as close as possible to the USB connector". The reason:
the discharge current should go to ground over the shortest path, not run
along the traces through the board first.

Section 45.8 also says: do not connect the cable **shield** straight to
ground ("turning the USB cable into an antenna"), but through an RC
filter (Figure 45-15 shows the values).

The MCP73830 data sheet, section 6.1.1.2, adds a reason for protection on
VBUS: plugging a cable in creates voltage transients, because the cable
"acts as an inductor".

> Action: the MKR1000's PRTR5V0U2X is not available until December 2027
> (Digi-Key CH, expected date). The candidate is the ST (STMicroelectronics) **USBLC6-2SC6**
> (SOT-23-6; Digi-Key CH: Active, in stock; JLCPCB C7519). Download its
> data sheet. Which pins go to D+ and D-? What is the pin that goes to
> VBUS for, and does the part also protect VBUS? Which capacitance does it
> add to D+/D-, and does that matter at USB full speed? Is the MCP73830's
> TVS recommendation (`docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`, section
> 6.1.1.2) still needed?

Caution with JLCPCB: other makers sell parts with the same name
"USBLC6-2SC6" (for example C5250994, C2687116). C7519 is the ST part.
Always check the maker, not only the part name.

### 4.6 USB D+/D- as a differential pair

USB sends data as the **difference** between two lines, D+ and D-. Noise
that hits both lines equally cancels out. This only works if both lines
are treated the same: same length, same width, same number of vias,
routed side by side.

The SAMD21 is a **full-speed** USB device (12 Mbit/s). What the standards
say:

- USB 2.0 specification, section 7.1.1.1: a full-speed cable has a
  differential impedance of **90 Ohm +/-15 %**;
- section 7.1.1.3 (for high speed): the PCB traces between transceiver and
  connector "should also have a nominal differential impedance of 90
  Ohm";
- SAMD21 Table 45-12: "The impedance of the pair should be matched on the
  PCB", same characteristics (length, width, vias), "as parallel as
  possible, with a minimum number of angles and vias".

The **characteristic impedance** of a trace is set by its width, the
gap to its partner, the copper thickness, and the distance and dielectric
to the reference plane below. It is not something you measure with an
ohmmeter; it is the ratio of voltage to current of a fast edge travelling
along the line. Where the impedance changes, part of the edge is
reflected.

> Exercise: is impedance control critical at full speed on a small board?
> Reason it out:
>
> 1. USB 2.0 specification (not in `docs/`, download, Appendix B), Table 7-9: the full-speed rise time TFR is 4 ns to 20 ns.
> 2. A signal on FR4 (flame retardant 4: the standard glass-fibre board material) travels at about c / sqrt(epsilon_r_eff). Find
>    epsilon_r for your fab's material in its stackup document (Module
>    9.2 shows where JLCPCB publishes it), and
>    compute how far an edge travels in 4 ns.
> 3. A common rule says reflections matter when the trace is longer than
>    about 1/6 of the distance the rise time covers. (This is a rule of
>    thumb, not a standard: find its derivation in a signal-integrity
>    source in Appendix B before you trust it.) How long is your D+/D-
>    trace?
>
> Even if the answer is "not critical", route the pair as a pair, with a
> solid ground plane under it. It costs nothing, and you practise for
> faster interfaces.

KiCad's **PCB Calculator** (a tool that ships with KiCad) has a
"TransLine" tool with a "Coupled microstrip line" type. Use it with the
stackup of your fab to find the trace width and gap for 90 Ohm (Module
9.2 has a worked example for a single trace). KiCad's
PCB editor can then route the pair together (differential pair routing)
and tune the lengths.

### 4.7 The antenna keep-out

A PCB antenna radiates into the space around it. Copper near the antenna
(a ground plane, a trace, a component, a metal screw) changes its tuning
and blocks the field. The module maker designed the antenna for a
specific surrounding, and states it in the data sheet.

**ATWINC1500-MR210PB**, data sheet section 11.1:

- the module goes **at the board edge**; the antenna part "must overlap
  with the carrier board" (it must not stick out over the edge);
- "a minimum 22 mm by 5 mm area directly under the antenna must be clear
  of all metal on all layers";
- in the "electrical keep-out" area "there must not be any copper in any
  of the layers", and no mechanical parts either;
- a solid ground pour under the module, without breaks, with a 3x3 grid
  of ground vias (hole at least 0.3 mm) under the module's paddle;
- "Do not place the module in the middle of the host board";
- the antenna is matched for a 1.5 mm thick host board. Section 11.2: a
  thickness deviation of +/-1 mm changes RX (receive)/TX performance by up to
  +/-1 dB.

**ESP32-C3-MINI-1**: the module data sheet (section 11.2) points to the
Espressif "ESP32-C3 Hardware Design Guidelines". These ask you to put the
PCB antenna **outside** the base board, with the feed point near the
board edge, or to cut the base board away around and below the antenna,
and to keep **at least 15 mm** of clearance around the antenna inside the
housing.

Note how different the two rules are: the WINC1500 antenna sits **on**
the board (over a keep-out), the ESP32-C3 antenna ideally **beyond** the
board edge. The rule of one module never applies to another.

> Action: open Figure 11-1 and 11-2 of the ATWINC1500 data sheet
> (`docs/ATWINC15x0-MR210xB-Wi-Fi-Module-Data-Sheet-DS70005304.pdf`, section 11.1) and draw
> the keep-out on paper, to scale, together with the module footprint
> (section 10.1). Then decide which edge of your board the antenna goes
> to, and what the enclosure must look like there (Module 13).

---

## Module 5 -- Choosing and checking the parts

### 5.1 How to check a part before you use it

For every part, check:

1. **Lifecycle.** Is it "Active", or "Not For New Designs" (NRND), "Last
   Time Buy", "Obsolete"? The maker's product page is the primary source.
   During the research for this course, the Microchip, Nexperia and ST
   product pages could not be read by a script (they block automated
   access), so the lifecycle states below come from the **Digi-Key "Product
   Status"** field, which reports the maker's state. Check the maker's
   page in a browser.
2. **Stock** at more than one distributor, and the lead time.
3. **Availability at your assembler.** For JLCPCB PCBA, look the part up
   in the JLCPCB/LCSC parts library. JLCPCB divides its parts into
   **Basic** and **Extended**. An Extended part has a per-part loading fee
   in assembly; a Basic part does not (the fee amount was not checked for
   this course; it is shown in the quote). Some parts are only available
   for "Standard" PCBA, not for "Economic" PCBA.
4. **Package.** Can the fab assemble it? Can you rework it by hand if
   needed?
5. **Moisture sensitivity (MSL: moisture sensitivity level).** Some parts (for example the
   ATWINC1500-MR210PB, MSL 3 on its JLCPCB page) must be dry when they are
   soldered. The fab handles this; for you it matters if you ever solder
   one by hand.

> Action: make a BOM file in your repository (CSV is fine) with columns
> for: reference, value, maker, maker part number, package, lifecycle,
> date checked, Digi-Key stock, JLCPCB part number, Basic/Extended. Fill
> it as you go through this module.

### 5.2 The MCU: ATSAMD21G18A

- Packages (data sheet section 44): **TQFP48** (thin quad flat package: legs on all four sides; `-AU`, `-AUT` on tape and
  reel), 7 x 7 mm, 0.5 mm pitch, and **QFN48** (quad flat no-lead: pads underneath instead of legs; `-MU`, `-MUT`), 7 x 7 mm,
  0.5 mm pitch, with an exposed pad.
- Digi-Key CH: ATSAMD21G18A-AUT **Active**, CHF 3.52 (1 pc), 6371 in
  stock, 4 weeks lead time; -MU CHF 3.37.
- JLCPCB: **C78624** (ATSAMD21G18A-AU, TQFP48), Extended.

> Question: the fab assembles the MCU, so you can choose either package.
> Compare thetaJA in Table 37-1 "Thermal Resistance Data" of the SAMD21
> data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`; 48-pin TQFP vs. 48-pin VQFN, very thin QFN). Does the
> SAMD21 get warm enough on your board to matter? Which package can you
> inspect and repair with a soldering iron if a pin is not soldered well?

### 5.3 The WiFi module: ATWINC1500-MR210PB or ESP32-C3-MINI-1

| | ATWINC1500-MR210PB | ESP32-C3-MINI-1-N4X (ESP-AT) |
|---|---|---|
| Host interface | SPI (DS70005304F) | UART with AT commands (UART1: GPIO6 RX, GPIO7 TX, optional GPIO5 CTS (clear to send), GPIO4 RTS (request to send)) |
| Supply | VBATT 3.0-4.2 V, VDDIO 2.7-3.6 V (Table 3-2) | 3.0-3.6 V, supply >= 0.5 A (section 6.2) |
| TX peak current | 269 mA VBATT + 22 mA VDDIO (Table 3-4) | 350 mA (Table 6-4) |
| Antenna rule | on the board, over a keep-out (section 11.1) | beyond the board edge or a cut-out, 15 mm clearance (HW (hardware) design guidelines) |
| Lifecycle | Digi-Key CH: Active, in stock, CHF 6.67 | data sheet v2.2 marks -N4X "Recommended", -N4 "NRND" |
| JLCPCB | C1526199, Extended | C2838502 is the **-N4** (NRND); an entry for -N4X was not found |
| Your software | your WINC1500 driver from the bare-metal course works | new: an AT-command client over UART |

**Recommendation: the ATWINC1500-MR210PB.** It is still active and in
stock, it is the same chip as on your MKR1000, and your driver work
carries over. The local data sheet is copyright 2015-2025, so Microchip
still updated it in 2025.

**What could not be verified**: a search-engine summary of the Microchip
product page says the ATWINC1500 is marked as a "legacy offering" that
"will no longer get firmware enhancements", while still "In Production".
The page itself could not be opened (HTTP (Hypertext Transfer Protocol) error 403, "forbidden"). If that is true, the chip
will still be sold, but it will not get new features, and you depend on
the firmware that is on it.

> Action: open https://www.microchip.com/en-us/product/atwinc1500 in your
> browser. What is the status? Is there a note about "legacy" or a
> recommended replacement? Also: which firmware version do new modules
> ship with (it is part of the ordering code, see the data sheet section
> 1, note 1), and how do you update it from the host? (Your MKR1000 reports
> firmware 19.4.4; look at what version the Digi-Key variant you would buy
> carries.)

**The alternative, ESP32-C3-MINI-1 with ESP-AT**: Espressif's AT firmware
(latest v4.2.0.0 "Recommended" on the ESP-AT "AT Binary Lists" page) turns
the module into a WiFi modem that you control with text commands over a
UART. Advantages: an actively developed chip family, Bluetooth LE (Low Energy) as well,
a large community. Costs: a new driver (an AT client instead of your
WINC1500 code), a higher current peak, an antenna rule that wants the
antenna beyond the board edge, and an extra step for production use
(Espressif asks for an "AT Firmware Application form", same page). SPI AT
exists, but only if you compile the AT firmware yourself.

Two more modules came up in the research, for completeness: the
**ATWINC3400-MR210CA** (WiFi and Bluetooth LE, SPI, Digi-Key CH Active,
CHF 11.75; it uses a different host driver than the WINC1500) and the
Microchip **RNWF02** (UART with AT commands, Digi-Key CH Active, CHF 3.44;
a search snippet calls the RNWF02PC a "legacy offering", not verified;
not found at JLCPCB).

> Question: what do you want to learn with this board? If the answer is
> "PCB design", the WINC1500 lets you reuse working software and isolate
> hardware problems. If the answer is also "a newer WiFi chip", the
> ESP32-C3 is the better choice, but you debug a new board and a new
> driver at the same time. Write down your choice and the reason.

### 5.4 The crypto chip: ATECC608B

- Digi-Key CH: ATECC608B-SSHDA-T (SOIC-8; SOIC: small outline integrated circuit, legs on two sides) **Active**, CHF 0.75, 2489 in
  stock. Packages (summary data sheet DS40002239A): 8-pad UDFN (ultra-thin dual flat no-lead: pads underneath), 8-lead
  SOIC, 3-lead contact. The UDFN paddle goes to GND.
- Supply: 2.0 V to 5.5 V; I/O levels 1.8 V to 5.5 V (summary data sheet,
  features).
- Software: the Arduino library ArduinoECCX08 (v1.4.1) supports "ECC508
  and ECC608" and accepts both revisions. It uses the 7-bit I2C address
  **0x60** (`ECCX08Class ECCX08(Wire, 0x60)`).
- The default I2C address is **not stated** in the public summary data
  sheet (it lists "Programmable I2C address after data (secret) zone
  lock"). Pre-provisioned variants (such as Trust&GO) may use a different
  address: not verified. Buy the plain variant, and check the address
  on the bench (Module 7, Experiment 8).
- Is the ATECC508A still an option? Digi-Key CH shows it "Active" (CHF
  0.84), while another note says Microchip lists it as NRND. That could
  not be verified. Use the 608B.

### 5.5 The charger: MCP73830 or MCP73831

| | MCP73830 | MCP73831 |
|---|---|---|
| Package | 6-pin TDFN 2 x 2 mm with thermal pad | SOT-23-5 (also DFN, dual flat no-lead) |
| Charge current | 100-1000 mA (MCP73830L: 20-200 mA) | set by RPROG (section 5.1.2) |
| Equation | IREG = 1000 / RPROG (Eq. 5-2) | IREG = 1000 V / RPROG |
| Digi-Key CH | MCP73830T-2AAI/MYY Active, CHF 0.99 | MCP73831T-2ACI/OT Active, CHF 0.63 |

Both have variants with different preconditioning, termination and
recharge settings; the letters in the part number select them (see
"Product Identification System" at the end of each data sheet).

> Action: decode the part number MCP73830T-2AAI/MYY with the Product
> Identification System of the MCP73830 data sheet (`docs/MCP73830/MCP73830-L-Data-Sheet-DS20005049E.pdf`,
> last pages). Which preconditioning
> and termination do you get? Do the same for the MCP73831 variant you
> would use. Check JLCPCB stock and part type for both.

### 5.6 The 3.3 V regulator

You did the analysis in Module 2.4. Now write down your requirements as a
list and compare candidates against it: input range, output current with
margin for the WiFi peak, dropout at that current (a number in the data
sheet, not a curve you guess from), quiescent current (it drains the
battery in sleep), stable output capacitor range, package and thermal
resistance, lifecycle and stock.

- AP7215-33YG-13: Digi-Key CH Active, 40456 in stock, CHF 0.39.
- AP7361C-33E-13: Digi-Key CH Active but **0 in stock**, 44 weeks; JLCPCB
  C500795 Extended, stock not readable.

If no LDO meets your battery-side requirement, the other route is a
switching regulator that can step down and step up (a buck-boost
converter). It needs an inductor and careful layout. No such part was
checked for this course; if you go that way, apply the same checks.

### 5.7 USB-C receptacle and ESD

- **GCT USB4105-GF-A** (USB 2.0, 16 pins, SMD; SMD: surface-mount device, soldered onto pads without holes): Digi-Key CH CHF 0.66;
  lifecycle and stock were not shown.
- **HRO TYPE-C-31-M-12** (16 pins, SMD): JLCPCB C165948, Extended.
  Whether it has through-hole shell pegs was not checked: read its
  drawing. Pegs make the connector much stronger against cable forces.
- ESD: USBLC6-2SC6 (Module 4.5), JLCPCB C7519.

> Question: who solders the USB-C receptacle: the fab or you? Its signal
> pins have a fine pitch. Look at the drawing of your candidate.

### 5.8 The rest

- **Crystal**: Module 4.3.
- **Protection**: Module 2.6. If you use the BQ2970 family, its data sheet
  (section 9.2) names the MOSFET it was tested with; check that part's
  lifecycle too.
- **Passives** (resistors and capacitors): choose sizes the fab assembles
  as Basic parts where possible. 0402 saves space; 0603 is easier to
  rework by hand. (That trade-off is a judgement, not a measured fact.)
- **Connectors**: pin headers (2.54 mm), the JST connector for the cell
  (the MKR1000 uses a 2-pin JST PH, S2B-PH-SM4-TB on sheet 2), the SWD
  header (the MKR1000 has a 10-pin 1.27 mm header J3). You hand-solder
  these, so through-hole or large SMD pads are an advantage.
- **Button and LEDs**: any parts the fab has as Basic parts.

---

## Module 6 -- Test equipment and a phased shopping list

Your budget is about CHF 300 to 500. You do not need everything at once.
Buy in phases, in the order you need the tools.

About the prices below: Swiss shop prices were read on bastelgarage.ch
and digikey.ch. Galaxus, Conrad, Distrelec, Mouser and Farnell block
automated access, so **no prices from those shops were read**. Where the
table says "compare prices", check Galaxus, Distrelec, Conrad, Digi-Key
CH, Mouser CH and bastelgarage.ch yourself. All prices: as checked on
2026-11-29.

### 6.1 Phase 1: before the first bench experiment

| Item | Why | Where, price (CHF) |
|---|---|---|
| Multimeter (e.g. UNI-T UT61E+ or Brymen BM235) | voltages, currents, resistance checks at bring-up | CH price not verified: compare prices. See the note below. |
| Bench power supply: Riden RD6006-W module + Riden S-400-65 supply + RD6006 S06A case + X25A cable set | adjustable voltage with current limit; acts as a "battery" in experiments | bastelgarage: 49.90 + 22.90 + 19.90 + 12.90 = 105.60 |
| USB-C power meter (Waveshare, 4-30 V, 0-12 A) | current a board draws from USB | bastelgarage: 12.90 |
| Logic analyser, FX2 "24 MHz 8 channel" | I2C, SPI, UART timing with PulseView | bastelgarage: 17.90 |
| Raspberry Pi Pico (as SWD probe, if you do not have one yet) | bare-metal course Module 12 | bastelgarage: 4.90 |
| Breakouts (Module 7) | test subsystems before the PCB | see 6.4 |
| Breadboard, jumper wires, assorted resistors and capacitors, a few LEDs | experiments | compare prices |

Notes:

- **Multimeter**: the Brymen BM230-series manual lists DC current ranges
  down to 600.0 uA, but the manual covers the BM231/233/235 and it was not
  checked which of them has the uA ranges. The UT61E+'s uA ranges were not
  verified on the official page. For the bench experiments and bring-up
  you need a uA or mA range (sleep current), so check this before you
  buy. A meter with a USB link is a plus, but neither the UT61E+ nor the
  BM235 is listed as supported by sigrok.
- **Riden RD6006-W**: supported by sigrok ("RDTech RD series"). It needs
  the separate DC input supply and case listed above.
- **FX2 logic analyser**: sigrok supports this board type as "Noname
  Saleae Logic clone" with the open firmware fx2lafw. The Void packages
  (`pulseview` 0.4.2, `sigrok-cli` 0.7.2, `sigrok-firmware-fx2lafw`) work
  with it. A Raspberry Pi Pico can also be a logic analyser (sigrok-pico,
  merged into libsigrok), but only with a newer build than the Void
  packages (sigrok's nightly AppImages).

### 6.2 Phase 2: the oscilloscope

You need a scope for Experiments 2, 3, 7, 8, 9 and 10 in Module 7, and for
bring-up. It is the largest single item.

| | Siglent SDS804X HD | Rigol DHO804 |
|---|---|---|
| Bandwidth | 70 MHz | 70 MHz |
| Channels, ADC | 4, 12 bit | 4, 12 bit |
| Max sample rate | 2 GSa/s (1 ch), 500 MSa/s (4 ch) | 1.25 GSa/s (1 ch), 312.5 MSa/s (4 ch) |
| Memory | 50 Mpts (1 ch), 10 Mpts/ch (4 ch) | 25 Mpts (1 ch), 5 Mpts (4 ch) |
| Serial decode (standard) | I2C, SPI, UART, CAN (Controller Area Network: a bus used in cars), LIN (Local Interconnect Network: a simple car bus); 2 decoders | Parallel, UART, I2C, SPI, CAN; 4 decoders |
| Remote control | LAN (local area network) and USB, SCPI (Standard Commands for Programmable Instruments: text commands for lab devices) | LAN and USB, SCPI |
| Open software | ngscopeclient (scopehal) | ngscopeclient (scopehal) |
| Price | EU (European Union) list price EUR 409 (Siglent EU site); CH price not verified | CH price not verified |

**Recommendation: the Siglent SDS804X HD** (more sample rate and memory,
decode included). The Rigol DHO804 is a close alternative (four decoders
at the same time, USB-C power input, 3 years warranty on the main unit).
Neither scope is supported by sigrok/PulseView; both are supported by
ngscopeclient, and both speak SCPI over LAN, so you can script them, for
example with PyVISA and pyvisa-py (both MIT: the MIT License, a permissive open-source licence).

> Action: find the current Swiss prices of both scopes (Galaxus,
> Distrelec, Conrad). A search snippet suggested the DHO804 at CHF 430-450
> on Galaxus; that page could not be opened, so treat it as a hint only.

### 6.3 Phase 3: when the boards arrive

| Item | Why | Where, price |
|---|---|---|
| Soldering iron: Pine64 Pinecil V2 (USB-C PD (Power Delivery: USB-C protocol for higher voltage and power), open firmware IronOS) | connectors, through-hole parts, rework | Pine64 store USD 25.99 (ships from China); EU affiliates exist; no Swiss reseller found |
| Flux (Atten AT-H20, 10 g) | every solder joint | bastelgarage: 9.90 |
| Lead-free solder, Sn96.5Ag3Cu0.5 | see 6.5 | bastelgarage: Atten 0.5 mm 50 g 14.90, or Engineer SWF-08 0.8 mm 14 g 15.90 |
| Tweezers (Vetus ESD-10, or a YiHUA ESD set of 5) | placing and holding small parts | bastelgarage: 5.90 or 25.90 |
| Fume extractor (Yihua 948DQ-I, activated carbon) | flux fumes | bastelgarage: 59.90 |
| Optional: hot plate YIHUA 946D-IV (100 x 50 mm) | rework of SMD parts | bastelgarage: 49.90 |
| Optional: hot air station Atten ST-862D | rework | bastelgarage: 179.00 |
| Optional: microscope BeaverLAB Darwin M2C | inspection | bastelgarage: 119.00 (suitability for soldering not checked) |
| Optional: Nordic Power Profiler Kit II | sleep current from 200 nA to 1 A, with a source mode | Digi-Key CH: 88.84 (96.04 incl. VAT: value-added tax) |

The Pinecil needs a USB-C PD supply that gives at least 3 A at 12 V
(Pine64 wiki), which your laptop charger may or may not do. Check its
label.

### 6.4 Breakouts for Module 7

| Breakout | Use | Where, price (CHF) |
|---|---|---|
| Adafruit USB Type C Breakout (4090) | Experiments 6 and 7 | Digi-Key CH 2.44, in stock |
| Adafruit Micro-Lipo Charger with USB-C (4410) | Experiment 4 (optional) | Digi-Key CH 4.93, in stock |
| Adafruit ATECC608 Breakout STEMMA QT (4314) | Experiment 8 | Digi-Key CH 4.10, in stock (Digi-Key lists it as ATECC608**A**) |
| Espressif ESP32-C3-DevKitM-1 | Experiment 11, only if you consider the ESP32-C3 | Digi-Key CH 6.62 (stock not shown) |
| Adafruit ATWINC1500 Breakout (2999) | not needed: your MKR1000 has the same chip | Digi-Key CH out of stock; Adafruit USD 24.95 |
| A LiPo cell with JST PH connector | Experiments 4 and 5 | compare prices; read Module 2.6 and 2.7 first |

There is **no TQFP48-to-DIP adapter** (DIP: dual in-line package, two rows of legs for a breadboard) for the SAMD21 that could be found
in Swiss shops (Digi-Key CH only has programming sockets for CHF 157-265).
You do not need one: your **MKR1000 is your SAMD21 test board**.

### 6.5 Leaded or lead-free solder?

**Use lead-free solder** (Sn96.5Ag3Cu0.5). Set the iron's temperature
from the solder maker's data sheet, and use flux.

The legal situation of leaded solder wire for private buyers in
Switzerland is **unclear**. The Federal Office of Public Health (BAG),
in its factsheet "Blei", lists lead as a "Bestandteil in Loetzinn zur
Verbesserung der Fliesseigenschaften (verboten seit 2018 mit wenigen
Ausnahmen)", and says that the Chemical Risk Reduction Ordinance (ChemRRV,
SR 814.81; SR: the number in the Swiss federal law collection) "verbietet die Abgabe bleihaltiger Stoffe oder Zubereitungen an
die breite Oeffentlichkeit" (umlauts written as oe here). The factsheet does not say whether the
solder sentence means solder inside devices or solder wire as a product,
and the exact ChemRRV text and its exceptions could not be read for this
course. At the same time, bastelgarage.ch lists a leaded solder wire
(sold out). Lead-free solder avoids the question.

### 6.6 Ordering from abroad: Swiss import VAT

The Federal Office for Customs and Border Security (BAZG) rules for
parcels:

- import VAT is **8.1 %** (2.6 % for some goods such as books);
- tax amounts **up to CHF 5 are not collected**. At 8.1 % that is a value
  of about CHF 62 (the BAZG page gives this example);
- the post or courier makes the customs declaration and charges **its own
  clearance fee** ("Verzollungskosten"); the BAZG has no influence on it.

A guideline (BAZG R-69-01, seen only as a search snippet, not verified)
says that the courier's clearance fees are part of the tax base when the
CHF 5 limit is checked. For small orders, the clearance fee can be larger
than the VAT itself.

### 6.7 Budget

Add it up with the numbers above:

- Phase 1 without multimeter: 105.60 + 12.90 + 17.90 + 4.90 + breakouts
  (2.44 + 4.93 + 4.10 + 6.62 = 18.09) = **CHF 159.39**, plus breadboard
  and parts, plus the multimeter.
- Phase 3 basic set (flux, solder 0.5 mm, tweezers set, fume extractor):
  9.90 + 14.90 + 25.90 + 59.90 = **CHF 110.60**, plus the Pinecil (USD 25.99
  plus shipping and import costs).
- The scope: about EUR 409 list price.

All three together are above CHF 500.

> Decision: which items can you borrow, skip or delay? Options: a cheaper
> multimeter now and a better one later; the fume extractor replaced by an
> open window and a fan for the few joints you solder (your health, your
> decision); the scope bought last, after the bench experiments that do
> not need it. Write down your plan.

---

## Module 7 -- Bench experiments before the PCB

Before you draw a schematic, test each subsystem on the bench. A wrong
idea costs an evening here, and a board revision later.

Rules for every experiment:

- **Predict first, then measure.** Write down what you expect, with a
  number and a reason. Then measure. When the result differs, find out
  why before you go on. That is where you learn.
- **Current limit on.** Set the bench supply's current limit to a little
  more than what you expect the circuit to draw.
- **One change at a time.**
- Keep a lab notebook (a Markdown file in your repository) with the
  setup, the prediction, the measurement and a scope screenshot.

A word on the scope: keep the probe's ground lead short (use the small
spring tip if the probe came with one), because the long ground clip is an
inductor and shows ringing that is not on your board. Use AC (alternating current) coupling (the scope shows only the changing part) to
look at small ripple on a DC rail.

### Experiment 1: LDO dropout on battery (MKR1000, no scope needed)

**Setup**: no USB cable. Connect the bench supply, set to 4.2 V with a
current limit of a few hundred mA, to the MKR1000's battery connector
(JST). Check the polarity (Module 2.7). Measure the 3.3 V pin (VCC) with
the multimeter. Run firmware that keeps the board busy, but without WiFi.

**Measure**: lower the supply in 0.1 V steps from 4.2 V to 3.0 V. Note the
rail voltage at each step.

> Before you start: at what supply voltage do you expect the rail to
> leave 3.3 V? (Use your answer from Module 2.4, and note that the battery
> path on the MKR1000 has a P-MOSFET in series. What does it add?) Then:
> repeat with WiFi connected and transmitting (your WiFi code from the
> bare-metal course). Does the rail drop earlier? Why?

### Experiment 2: load step: the WiFi burst on the scope (MKR1000)

**Setup**: MKR1000 from USB. Scope channel 1 on the 3.3 V pin, AC
coupled, 50 mV/div or less. Trigger on a falling edge of the rail.

**Measure**: the dip on the rail when the WiFi module starts to transmit.
How deep is it, and how long does it last?

> Predict: the module's current steps by about 270 mA (Module 2.4). From
> I = C * dV/dt, what dip would you expect if only the output capacitor
> of the LDO delivered the current for the first microseconds? (You need
> the capacitance on the MKR1000's 3.3 V rail: sheet 2, C10, plus what
> is inside the module.) Is the real dip smaller or larger? What else
> delivers current?

### Experiment 3: decoupling made visible (breadboard)

**Setup**: bench supply at 3.3 V, then 20-30 cm of jumper wire to a
breadboard. On the breadboard a load that you switch on and off fast:
for example a resistor of about 33 Ohm (100 mA at 3.3 V) switched by a
logic-level N-MOSFET, whose gate is driven by a GPIO of the MKR1000
toggling at a few kHz. Pick a MOSFET that is fully on at 3.3 V gate
voltage (check "RDS(on) at VGS = 2.5 V", the on-resistance at 2.5 V between gate and source, or similar in its data sheet).
Connect the MKR1000's GND to the breadboard GND.

**Measure**: the supply voltage at the load, on the scope, in three
cases: (a) no capacitor, (b) 100 nF right at the load, (c) 100 nF plus
10 uF at the load. Then move the capacitors 10 cm away from the load along
the wire, and measure again.

> What does the long wire do in case (a)? Why does the 100 nF alone help
> with the fast edge but not with the longer dip? What changes when the
> capacitors are far away? Relate each answer to Module 3.1 and 3.2.

### Experiment 4: the charger (MKR1000 with a real cell)

**Setup**: a LiPo cell on the MKR1000, multimeter (mA range) in series
with the cell (you need an adapter cable with JST plug and socket, or
break the red wire out). USB connected.

**Measure**: the charge current over time; the cell voltage; the charge
LED.

> Predict: the charge current from R3 on the MKR1000 schematic
> (`docs/ABX00004/ABX00004-schematics.pdf`, sheet 2; Module 2.5). Then: with
> a partly charged cell, the charger is in constant-current mode. When
> does it switch to constant voltage, and what happens to the current?
> When does the LED go off (Table 5-1)? Measure the charger's temperature
> with your finger (carefully) or a thermometer at the beginning of the
> charge: does it match your calculation from Module 2.5?

Do **not** use the bench supply as a "battery" here: the charger wants to
push current into the cell, and most lab supplies can only deliver
current, not absorb it (check the manual of yours).

Optional: the Adafruit 4410 charger breakout. Its product page does not
name the charger chip; find it in Adafruit's schematic and compare its
data sheet with the MCP73830.

### Experiment 5: no over-discharge protection (MKR1000, bench supply)

**Setup**: as in Experiment 1 (supply on the JST connector, no USB), with
the bench supply's current display or a multimeter in series.

**Measure**: the current the board draws at 3.5 V, 3.0 V, 2.8 V and 2.5 V
supply. (Do not go lower than the minimum you found for the chips in
Module 2.4, exercise (c), minus a margin: you are testing the board, not
destroying it.)

> Predict: does the board stop drawing current below some voltage? Look
> at sheet 2 for a part that would make it stop. What does your result
> mean for a real cell left connected to a board for weeks? This is the
> experiment that motivates Module 2.6.

### Experiment 6: USB-C CC resistors (Adafruit 4090 breakout)

**Setup**: the USB-C breakout. First read its schematic on the Adafruit
product page: does it have Rd resistors on CC1 and CC2, or only the
pins? Connect a voltmeter between CC1 and GND, then CC2 and GND.

**Measure**: (a) with an A-to-C cable from your PC, (b) with a C-to-C
cable from your PC, (c) with a USB-C charger. Measure VBUS and both CC
voltages in each case.

> Predict, with AN1914 Table 2 and the Type-C specification section 4.4.2
> (both not in `docs/`, download, Appendix B; Module 2.2): in which cases is VBUS present? What CC voltage do you
> expect, and what does it tell you about the source's current
> capability? Why is one of CC1/CC2 at 0 V? Turn the plug over: what
> changes? If the breakout has no Rd resistors: add two 5.1 kOhm
> resistors and compare case (b) with and without them.

### Experiment 7: inrush current (USB-C breakout, scope)

**Setup**: a small resistor (for example 1 Ohm) in series with VBUS
between the breakout and your MKR1000 (or another board). Scope across
the resistor: the voltage divided by the resistance is the current.

**Measure**: the current pulse when you plug in the cable.

> Predict with Module 2.2: how large and how long is the pulse for the
> capacitance on the MKR1000's VBUS side? The area under the current
> curve (current times time) is the charge Q = C * V. Does your
> measurement match? (A 1 Ohm resistor itself limits the current: take it
> into account.)

### Experiment 8: I2C to the ATECC608 breakout

**Setup**: connect the Adafruit 4314 breakout to your MKR1000 over I2C.

Stop before you wire it: the MKR1000 already has an ATECC508A at address
**0x60** on the I2C bus of its header pins (bare-metal course Appendix
C.2). The breakout's chip also answers at **0x60**, and Adafruit calls
that address "fixed". What happens if both are on the same bus?

> Solve it: the SAMD21 has six SERCOMs. Which other SERCOM can be an I2C
> master on pins that the MKR1000 brings to its headers? Use the SAMD21 data sheet (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`)
> Table 7-1 (I2C needs PAD[0] = SDA and PAD[1] = SCL; SERCOM I2C chapter,
> section 28.4) and the MKR1000 pinout (`docs/ABX00004/ABX00004-full-pinout.pdf`). Then run your I2C driver on that
> SERCOM and read the chip's serial number.

**Measure**: on the scope, the rising edge of SCL. Which pull-up does
the breakout have (its schematic)? Do the rise time and the pull-up value
fit tau = R * C? Estimate the bus capacitance from your measurement. Use
this to choose the pull-ups for your own board.

On your own board, the ATECC608B will be on the header I2C bus at 0x60,
like on the MKR1000.

### Experiment 9: the reset RC (MKR1000)

**Setup**: scope on the RESET pin of the MKR1000 (it is on the header).

**Measure**: the voltage when you press and release the button. Measure
the rise time after release.

> Predict from sheet 1 (R16, C7, R13): what is tau? How long until the
> pin passes 0.36 * VDDIO? Does the measurement match? What do you see at
> the moment you press the button, and what would you see without R13?

### Experiment 10: the 32.768 kHz crystal, measured the right way

Do not put a scope probe on the crystal pins. Look up the input
capacitance of your probe (it is printed on the probe or in its manual)
and compare it with the crystal's load capacitance: the probe would
change what it measures, and can stop the oscillator.

**Setup**: in firmware, route the XOSC32K through a GCLK (generic clock controller) generator to a
GCLK_IO pin (data sheet Table 7-1 lists the GCLK_IO pins; the GCLK
chapter explains the output enable). You did the GCLK setup in the
bare-metal course, Module 11.

**Measure**: the frequency with the scope's frequency counter (or better,
over a long time with a timer capture against a known reference).

> How many ppm does your MKR1000's crystal deviate? What is the
> crystal's specified tolerance (for the Epson FC-135 candidate: +/-20 ppm
> per JLCPCB)? How many seconds per day is 20 ppm?

### Experiment 11: ESP32-C3 with AT firmware (only if you consider it)

**Setup**: the ESP32-C3-DevKitM-1. Flash the ESP-AT firmware for the
ESP32-C3-MINI-1 (Espressif's "AT Binary Lists" page and "Get Started"
guide). Connect its UART1 (GPIO6 RX, GPIO7 TX) to a SERCOM UART of the
MKR1000 (cross TX and RX, common GND).

**Measure**: send AT commands, join your WiFi, open a TCP (Transmission Control Protocol) connection.
Measure the supply current with the USB-C power meter, and the current
pulse on the scope (with a shunt resistor as in Experiment 7).

> Compare with Experiment 2: how much higher is the peak? How much code
> would your AT client need compared with your WINC1500 driver? Use the
> answers for your decision in Module 5.3.

### Experiment 12: LED current

**Setup**: an LED and a resistor on a GPIO of the MKR1000, as in your
plan from Module 4.4.

**Measure**: the current (multimeter in series) and the pin voltage, with
DRVSTR = 0 and DRVSTR = 1.

> Does the pin voltage stay where Table 37-15 of the SAMD21 data sheet
> (`docs/SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf`) says (VOH, the output high voltage)? How bright is
> the LED at 1 mA, 2 mA, 5 mA? Most indicator LEDs are bright enough at a
> few mA. What current do you choose for your board, and does a pin
> drive it directly?

---

## Module 8 -- Schematic and ERC in KiCad

Set up the project as the bare-metal course, Appendix D, describes:
project layout, vendored libraries, `.gitignore`, and the pre-commit hook
with `kicad-cli sch erc` and `kicad-cli pcb drc`. That is not repeated
here.

### 8.0 The KiCad schematic editor: a primer

The full reference is the **KiCad 10 Schematic Editor manual**
(https://docs.kicad.org/10.0/en/eeschema/eeschema.html). The short,
complete worked example is the **KiCad 10 "Getting Started" guide**
(https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html),
"Tutorial part 2: schematic": a coin cell, a resistor and an LED. It is
a different circuit, but it goes through every step you need here.

The words you need:

| Term | What it is |
|---|---|
| **symbol** | the drawing of a part on the schematic, with pins. Each pin has a number (it must match the footprint's pad number) and an **electrical type** (input, output, passive, power input, power output, ...). ERC only knows what the electrical types tell it |
| **net** | everything that is connected: wires, pins, labels |
| **label** | gives a net a name. A *local* label connects within one sheet, a *global* label everywhere, a *hierarchical* label connects a sub-sheet to its parent sheet (Schematic Editor manual, labels) |
| **power symbol** | a symbol such as `VCC` or `GND`. Power symbols with the same value connect to each other on all sheets; they are not parts on the PCB |
| **PWR_FLAG** | a symbol with one Output Power pin. It tells ERC "this net is powered" (see 8.4) |
| **no-connect flag** | an X on a pin: "unconnected on purpose" |
| **annotation** | giving each symbol a unique reference designator (R1, C2, U3). KiCad does it automatically when you place a symbol |
| **footprint field** | the name of the footprint (the copper pads on the board) for this symbol, in the form `library:footprint`, for example `LED_THT:LED_D5.0mm` from the Getting Started guide |

The order of work, from the Getting Started guide: place symbols, wire
them, set values, assign footprints (Footprint Assignment Tool), run
ERC, and only then go to the board with **Tools -> Update PCB from
Schematic** (F8). The board is not updated by itself: after every
schematic change you run F8 again.

> Step A: do "Tutorial part 2: schematic" of the Getting Started guide
> as written, in a throw-away project.
>
> Check: the first ERC run reports "Input Power pin not driven by any
> Output Power pins" for the VCC and GND nets, as the guide says. Add the
> PWR_FLAG symbols. The second run reports nothing, and
> `kicad-cli sch erc --exit-code-violations` on that file returns exit
> code 0 (`echo $?`); with a violation it returns 5 (KiCad 10 CLI (command-line interface)
> manual, "Schematic ERC").

### 8.1 Structure the schematic like the block diagram

Use one **hierarchical sheet per subsystem** of Module 1: power input and
USB-C, power path and charger and protection, regulator, MCU with clock,
reset and SWD, WiFi, crypto, connectors and LEDs. Each sheet fits on one
page and can be reviewed on its own. Connect sheets with hierarchical
labels or global labels for the rails (VBUS, VSYS, 3V3, GND) and buses.

### 8.2 Symbols, footprints and part numbers

- KiCad's official libraries are under CC-BY-SA 4.0 (Creative Commons Attribution-ShareAlike, a licence) with an exception:
  designs that use them are not "Adapted Material" (kicad.org/libraries/
  license). You can use them freely in your board.
- For every symbol, check the **pin numbers** against the data sheet.
  Library symbols are mostly right, but "mostly" is not enough for the
  MCU, the WiFi module and the USB-C receptacle.
- For every footprint, check the **land pattern** against the data
  sheet's recommended footprint (the WiFi module: data sheet section 10.1;
  the SAMD21: section 44).
- Put the maker part number and the JLCPCB part number into fields of each
  symbol. JLCPCB's KiCad article names the field for the JLCPCB part
  number `LCSC Part #`; use that name (Module 10.2 uses it). The tool **kicad-jlcpcb-tools** (MIT) assigns LCSC numbers
  from inside KiCad and writes the BOM and CPL files.

**How to check a footprint against a data sheet.** A data sheet shows
two drawings: the **package outline** (the part's body and leads) and,
often, a **recommended land pattern** (the pads on the PCB). You compare
the footprint with the land pattern, not with the body. Open the
footprint in the Footprint Editor, select a pad and press E (Pad
Properties, KiCad 10 PCB Editor manual) to read its number, size and
position; use the measuring tool for distances. Compare, in this order:

1. **pad count**, including an exposed pad under the body (it has its
   own pad number in the footprint);
2. **pad 1**: where is it on the drawing, and where in the footprint?
   The symbol's pin numbers must use the same numbering;
3. **pitch**: the distance from one pad centre to the next;
4. **pad size**, and the distance between the two rows (or the size of
   the exposed pad);
5. the **courtyard** (the area the part needs, layer F.Courtyard): DRC
   uses it to check that parts do not overlap (9.5).

Common error: the drawing's view. Find out if a drawing is a top view
or a bottom view before you compare (look for a label such as "TOP
VIEW" or "BOTTOM VIEW"). A footprint made from a bottom view without
mirroring it has its pads in mirror order, and the part does not fit.

> Step B: do this check for one simple part first, the LED of your own
> board (its data sheet, "recommended soldering pattern" or similar).
> Then for the SAMD21 (data sheet section 44, the TQFP48 or QFN48
> drawing) and the WiFi module (data sheet section 10.1).
>
> Check: for each part you have a line in your review file: drawing
> (document, page), the five points above, and "match" or the
> difference you found. For the SAMD21, the pitch must come out as the
> 0.5 mm in Module 5.2.

### 8.3 Use the SAMD21 checklist as your review list

Go through chapter 45 section by section and check off each item on your
schematic. Write the result into a review file in your repository:

| Section | What to check | Your answer |
|---|---|---|
| 45.2 | every supply pin has its capacitor; VDDCORE capacitor; VDDANA filter; bulk | |
| 45.3 | external analog reference: used or not? if yes, AREF capacitors | |
| 45.4 | reset: pull-up, capacitor, series resistor with button | |
| 45.5 | crystal: CLEXT from your calculation; placement note | |
| 45.6 | unused pins: left open (the section says no configuration is needed) | |
| 45.7 | SWD: connector pinout, SWCLK pull-up, VTref | |
| 45.8 | USB: ESD at the connector, shield RC, D+/D- pair | |

And for the other chips, the same with their data sheets: the WiFi
module's Figure 9-1 and Table 2-1 (pull-downs on CHIP_EN and RESET_N,
SPI_CFG to VDDIO, decoupling at pin 24, test point on UART_TXD for the
firmware's debug log), the charger's section 6, the regulator's
application section, AN1914 for USB-C.

### 8.4 ERC: electrical rules check

ERC checks the schematic for electrical mistakes: an output connected to
an output, an input that nothing drives, a pin left unconnected without a
"no connect" mark, a power input that no power output drives. The last
one is common: a supply that comes in through a connector is not a
"power output" for KiCad. You mark such nets with a **PWR_FLAG** symbol
to tell ERC that the net is powered.

```sh
kicad-cli sch erc --exit-code-violations board.kicad_sch
```

Without `--output`, the report goes to `board.rpt` next to the
schematic; `--format json` writes JSON (JavaScript Object Notation) instead (KiCad 10 CLI manual,
"Schematic ERC").

Do not silence ERC warnings you do not understand. Each one is either a
mistake or a missing statement of intent ("this pin is unconnected on
purpose").

**Common ERC violations on a board like this.** The names are as the
KiCad 10 Schematic Editor manual lists them ("List of ERC checks"); the
right column is what they usually mean here:

| Violation | Usual cause on your board |
|---|---|
| Input Power pin not driven by any Output Power pins | power comes in through a connector (passive pins), or through a part with passive pins in the path. The manual: "Power nets do not 'jump' across components", so a net *behind* a filter needs its own PWR_FLAG. Ground nets often need one too |
| Pin not connected | a pin you forgot, or one you leave open on purpose without a no-connect flag |
| Input pin not driven by any Output pins | an input whose only connection is another input, for example a module's enable pin on a net that you forgot to connect to the MCU |
| Conflict problem between pins | two pin types that the Pin Conflicts Map forbids together, for example two outputs on one net |
| Label not connected / Label connected to only one pin | a typo in a label name, or a label whose partner is on another sheet but is a local label |
| Global label only appears once in the schematic | ignored by default; turn it on if you use global labels for connections |
| Mismatch between hierarchical labels and sheet pins | a hierarchical label in a sub-sheet has no pin on the sheet symbol in the parent (or the other way round) |
| Symbol is not annotated / Duplicate reference designators | run the annotation again |
| Ground pin not connected to ground net | a pin named "GND" in a net whose name has no "GND" in it, while another power pin of the same symbol is on a GND net (think of GNDANA) |
| Footprint link issue | the footprint field names a library or footprint that does not exist in your library table (often after you vendor the libraries) |

> Question: on your board, the ferrite bead between VDD and VDDANA
> (Module 3.3) has passive pins. What does ERC say about the VDDANA net,
> and where does the PWR_FLAG go? The same question for the output of
> your power path (a diode or a MOSFET between the source and the LDO).

> Step C: draw one subsystem sheet first, the 3.3 V regulator with its
> capacitors (your values from Module 2.4 and 3.4), with a power symbol
> on its input and output. Run ERC.
>
> Check: you can explain every violation with the table above before
> you change anything. After your fixes, ERC exits with code 0.

> Step D: add the other sheets one at a time, and run ERC after each
> one.
>
> Check: after each sheet, ERC exits with code 0, and every exclusion
> you made has a comment ("Exclude with comment...", Schematic Editor
> manual, ERC) that says why.

### 8.5 Schematic as code (optional)

If you prefer to write the netlist as code, **SKiDL** (MIT, version 3.0.0)
is a Python library that describes circuits and produces a netlist for
KiCad's PCB editor, and can also produce KiCad schematic files or SVG (Scalable Vector Graphics: an image format)
(KiCad 6 to 10, per its README). It runs fully locally.

**atopile** (MIT) is a language for circuits with a CLI (`ato build`). The
bare-metal course's Appendix D lists it. Two things to know before you use
it: its automatic part picking calls an online service
(`components.atopileapi.com`), its packages come from
`packages.atopileapi.com`, and it sends **telemetry** to PostHog by
default (disabled when the environment variable `CI` is set; see
`src/atopile/telemetry.py` in its source).

For a first board, a normal KiCad schematic (a text file in git, checked
by `kicad-cli`) is the most proven path. Keep code-first tools for the
second board, when you can judge what they give you.

### 8.6 Simulation (optional)

KiCad's schematic editor runs **ngspice** for circuit simulation (the Void
package is `ngspice`). Useful targets on this board: the reset RC (does
your tau match your plan?), the I2C rise time, the inrush into your VBUS
capacitance. You need SPICE (Simulation Program with Integrated Circuit Emphasis: the standard circuit simulator) models for parts that are not simple R, L, C.

> Action: export your schematic as PDF (Portable Document Format)
> (`kicad-cli sch export pdf -o board.pdf board.kicad_sch`), print it,
> and review it on paper, one sheet per day, with a pen. Paper review
> finds different mistakes than screen review.

---

## Module 9 -- Layout and DRC

### 9.0 The KiCad PCB editor: a primer

Reference: the **KiCad 10 PCB Editor manual**
(https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). Worked example:
"Tutorial part 3: circuit board" of the Getting Started guide (8.0),
the same coin cell, resistor and LED, from F8 to the Gerber files.

The words and keys you need (all from those two documents):

| Term or key | What it is |
|---|---|
| **F8** (Update PCB from Schematic) | brings new and changed footprints and nets from the schematic to the board |
| **ratsnest** | thin lines between pads that the schematic connects but no copper connects yet |
| **Edge.Cuts** | the layer that holds the board outline: "a single closed shape that doesn't intersect itself" |
| **F.Cu / B.Cu** | front and back copper. All layers are seen from the front; parts on the back appear mirrored |
| **courtyard** | the area a part needs; courtyards of two parts should not overlap |
| **M, R, F** | move, rotate, flip a footprint to the other side |
| **X** | route a track; **V** while routing places a via |
| **6** | route a differential pair |
| **zone** | a copper area with a net (your ground plane). **B** fills all zones; zones are **not** refilled by themselves when you move things |
| **rule area** (Ctrl+Shift+K) | an area where tracks, vias, zones, pads or footprints are not allowed (formerly "keepout") |
| **net class** | a set of rules (track width, clearance, differential pair gap) for a group of nets |
| **File -> Board Setup** | Board Stackup -> Physical Stackup (layers and thicknesses), Design Rules -> Constraints (the fab's minimum values), Design Rules -> Net Classes |

A differential pair in KiCad is two nets with the same base name and the
suffix `+`/`-` or `P`/`N` (PCB Editor manual, "Routing differential
pairs"). `USB+` and `USB-` are a pair; `USB+` and `USB_N` are not. The
pair router only works if the schematic names follow this rule.

> Step A: do "Tutorial part 3: circuit board" of the Getting Started
> guide with the project from 8.0.
>
> Check: the tutorial itself causes a DRC error on purpose (a resistor
> moved onto the zone, zone not refilled): DRC reports the violations
> it describes. After **B** (refill) and a new DRC run, there are none.

> Question: which net names did you give the USB data lines in your
> schematic? Do they form a pair under the rule above? If not, rename
> them now, before the first F8.

### 9.1 Board outline and fixed positions

Start with what the outside world fixes: board size and outline (if you
want MKR shields to fit, measure your MKR1000 with a caliper), mounting
holes, the headers, the USB-C receptacle at an edge, the JST connector,
the button, the SWD header, and **the WiFi antenna at an edge with its
keep-out** (Module 4.7). Draw the keep-out as a rule area in KiCad that
forbids copper on all layers. In the Rule Area Properties dialog, the
layer list sets where the rule applies, and the Keepouts tab sets what
is not allowed: tracks, vias, pads, zone fills, footprints (PCB Editor
manual, "Rule areas (keepouts)").

> Check: draw a short test track and a via into the rule area, on the
> top and on the bottom layer, and run DRC. Each one must give an
> "Items not allowed" error. Refill the zones (B): does the ground pour
> stay out of the area on every layer? Then delete the test track.

### 9.2 Two layers or four?

JLCPCB facts (their capabilities page and advertising, as checked on
2026-11-29):

- the promotion "1-4 Layers, 5 pcs, 100 x 100 mm, from USD 2.00" applies to
  "selected standard PCB orders"; the final price depends on options,
  quantity and shipping. So for a small prototype, 4 layers may not cost
  more than 2 layers. Check the quote;
- minimum trace/space with 1 oz copper: 0.10/0.10 mm for 1-2 layers,
  0.09/0.09 mm for multilayer;
- minimum via drill 0.15 mm (0.2 mm recommended), minimum via diameter
  0.25 mm; holes of 0.1 or 0.15 mm cost extra;
- recommended annular ring: at least 0.25 mm (1-2 layer), at least 0.20 mm
  (multilayer).

What 4 layers give you: a full ground plane on layer 2, directly under
the top layer (Module 3.5), a power layer or a second ground on layer 3,
and short distances from decoupling capacitors to the planes. With a thin
dielectric between layer 1 and 2, the trace width for 90 Ohm differential
is smaller and easy to fit at the USB connector. What 2 layers give you:
lower cost if the promotion does not apply, and you learn to keep the
bottom layer as an almost unbroken ground plane by hand.

#### Reading a stackup, and computing an impedance

A **stackup** is the list of layers of the board from top to bottom:
copper, dielectric (prepreg or core: glass fibre and resin), copper, and
so on, each with its thickness, and the dielectric constant (epsilon_r)
of each dielectric. For a trace on the top layer, only three things
from it matter: the copper thickness, the thickness of the dielectric
between the trace and the plane below it, and that dielectric's
epsilon_r. The solder mask on top changes the result a little.

Where to find it: JLCPCB's "Controlled Impedance PCB Layer Stackup"
page (https://jlcpcb.com/impedance). It lists the stackups by name, the
prepreg dielectric constants (for example 7628: 4.4), the core
dielectric constant (4.6) and the solder mask parameters (epsilon_r
3.8). Their capabilities page
(https://jlcpcb.com/capabilities/pcb-capabilities, FAQ) offers impedance
control "for multi-layer boards", with a standard tolerance of +/-10 %.

**Worked example (single-ended 50 Ohm, not your USB pair).** Stackup
JLC04161H-7628 (4 layers, 1.6 mm), as shown on that page on
2026-11-29: top copper 0.035 mm, then prepreg "7628*1" 0.2104 mm, then
inner layer L2. A trace on the top layer over a ground plane on L2 is a
**microstrip**.

1. Open the PCB Calculator, tool **TransLine**, line type "Microstrip
   line" (KiCad 10 PCB Calculator manual, section "TransLine").
2. Enter the substrate: epsilon_r 4.4 (prepreg 7628), dielectric height
   0.2104 mm, copper thickness 0.035 mm.
3. Enter the target impedance 50 Ohm and let the tool compute the
   width from it.
4. Cross-check with a second tool: JLCPCB's Impedance Calculator (link
   on the same page), same stackup, same target.

> Check: do the two widths agree? If not, find the input that differs
> (the solder mask is in JLCPCB's parameter list; does your KiCad
> calculation include it?). Now enter a dielectric height of 1.065 mm
> and epsilon_r 4.6 (the core between L2 and L3 on this stackup) and
> compute again: does
> the width for 50 Ohm get larger or smaller, and by how much? What does
> that tell you about a 2-layer board, where the only plane is the
> bottom layer, under the whole board thickness?

For your USB pair you repeat this with the line type "Coupled microstrip
line" and 90 Ohm **differential**: there you choose width and gap
together. A second way: KiCad 10 can compute width and gap from the
Board Setup stackup itself, with a **tuning profile** (KiCad 10 PCB
Editor manual, section on tuning profiles: "The width and gap values are
calculated based on the target impedance and the stackup thickness
between the signal and reference layer(s)").

> Decision: choose 2 or 4 layers. Get JLCPCB's stackup for your choice
> (layer thickness, dielectric constant) and compute the 90 Ohm
> differential pair geometry with KiCad's PCB Calculator (Module 4.6).
> Also choose the board thickness: the WINC1500 antenna is tuned for a
> 1.5 mm board (Module 4.7); which thicknesses does your fab offer?
>
> Check: compute the same pair a second way (tuning profile or JLCPCB's
> calculator). Is the width at least the fab's minimum trace width
> (above), and does the pair fit between the USB-C receptacle's pads?

### 9.3 Placement order

1. Fixed parts (9.1).
2. The MCU, close to the USB connector and the WiFi module.
3. The crystal, as close to PA00/PA01 as possible, nothing else between.
4. Each decoupling capacitor right at its supply pin, with a via to ground
   at the capacitor's ground pad.
5. The power parts: USB-C, ESD, power path, charger, protection,
   regulator. Keep the high-current loops short (charger to cell, regulator
   to WiFi module).
6. Everything else.

### 9.4 Routing

- **Width of power traces**: KiCad's PCB Calculator, "Track Width" tool
  (IPC-2221 formulas; IPC is the electronics industry association that writes PCB standards), for the current and the temperature rise you
  accept. The WiFi module's supply and ground traces must carry the TX
  peak (data sheet section 11.1). The copper thickness you enter is the
  one of your stackup (9.2). Check: the track width of your power net
  class is at least the tool's result for the largest current on those
  nets, and you wrote down which current that is.
- **USB pair**: routed as a differential pair, with the computed width and
  gap, over solid ground, no stubs, both A6/B6 and A7/B7 joined close to
  the connector.
- **SPI to the WiFi module**: short, over ground.
- **Thermal pads**: the charger's exposed pad needs vias to the ground
  plane (MCP73830 section 6.2); the regulator needs copper for heat.
- **Under the WiFi module**: follow section 11.1 exactly (no traces on
  the top layer under the module, solid ground, 3x3 via grid).
- **Test points**: on every rail, on SWD, on the WiFi module's UART_TXD.
  They cost nothing and help at bring-up.

### 9.5 Design rules and DRC

Enter the fab's limits (9.2) in KiCad's Board Setup before you route, so
DRC checks against your real fab. Then:

```sh
kicad-cli pcb drc --schematic-parity --exit-code-violations board.kicad_pcb
```

`--schematic-parity` also checks that the layout matches the schematic.
As for ERC, the exit code is 0 without violations and 5 with violations.
`--refill-zones` refills all zones before the check, so DRC does not
check an old fill; the board file is not saved unless you add
`--save-board` (KiCad 10 CLI manual, "PCB DRC").

**Where the fab's limits go.** Board Setup -> Design Rules ->
Constraints takes the board-wide minimums (track width, clearance, via
hole and diameter, annular width, copper to edge). Net Classes take the
values the router uses for a group of nets, for example a wider track
for the power nets and the pair width and gap for USB. Note from the
manual: a net class track width "sets a track width for the interactive
router to use, but it does not set a minimum and maximum track width";
DRC only checks the minimum from Constraints (or a custom rule).

**Common DRC violations** (names from the KiCad 10 PCB Editor manual,
"List of DRC checks"):

| Violation | Usual cause |
|---|---|
| Clearance violation | two copper items of different nets closer than the rule; often a zone that was not refilled after a move |
| Items shorting two nets | copper of two nets touches |
| Missing connection between items | a ratsnest line is still open: two items of one net are not connected in copper |
| Track has unconnected end | a track stub that ends in nothing |
| Courtyards overlap | two parts too close; on a fab-assembled board this is a real problem for the machine |
| Board edge clearance violation | copper too close to the board outline (the USB-C receptacle at the edge is a typical case) |
| Hole size out of range / Annular width | via values outside the fab's limits from 9.2 |
| Solder mask aperture bridges items with different nets | one solder mask opening exposes two nets; solder can short them during assembly |
| Items not allowed | something inside a rule area, for example the antenna keep-out |
| Isolated copper fill | an island of zone copper with no connection to its net (warning) |
| Missing footprint / Extra footprint / Pad net doesn't match schematic / Footprint attributes don't match symbol | board and schematic differ: run F8 again (schematic parity checks) |

> Step B: enter JLCPCB's limits from 9.2 in Board Setup -> Constraints
> before you route anything. Then place a test track narrower than the
> minimum (for example 0.05 mm), or a test via with a smaller hole than
> the minimum, and run DRC.
>
> Check: DRC reports "Track width" or "Hole size out of range" for your
> test item. If it reports nothing, your constraint is not set. Delete
> the test item.

> Step C: route the board in the order of 9.3 and 9.4, and run DRC after
> each group of nets (power, USB, SPI, the rest).
>
> Check: at the end, `kicad-cli pcb drc --schematic-parity --refill-zones
> --exit-code-violations board.kicad_pcb` exits with code 0, and the
> status area at the bottom left of the PCB editor shows 0 unrouted
> nets.

> Action: look at the board in KiCad's 3D viewer, and render it from the
> command line (`kicad-cli pcb render`, options `--side`, `--zoom`,
> `--rotate`). Is every part there? Does every connector face the right
> way? Is the antenna area really free of copper on all layers?

---

## Module 10 -- Fab outputs, BOM/CPL, ordering

### 10.1 What the fab needs

- **Gerber files**: one per copper layer, solder mask, silkscreen, paste,
  outline.
- **Drill files**: holes and vias.
- For assembly (PCBA): a **BOM** (which part goes where,
  with the fab's part numbers) and a **CPL** (component placement
  list, also called pick-and-place or position file: X, Y, rotation and
  side of each part).

### 10.2 Making them, from the command line

Three options, all local:

- **kicad-cli** directly: `pcb export gerbers`, `pcb export drill`,
  `pcb export pos` (CPL), `sch export bom`. You must format BOM and CPL
  the way your fab wants them.
- **Fabrication Toolkit** (Apache-2.0, v5.3.1): makes Gerbers, BOM, CPL
  and an IPC netlist in JLCPCB's format. It installs from KiCad's Plugin
  and Content Manager, and has a CLI:
  `python3 -m plugins.cli -p board.kicad_pcb`.
- **KiBot** (AGPL-3.0: GNU Affero General Public License, a copyleft open-source licence; v1.9.1, with KiCad 10 support): generates all fab
  and documentation outputs from a configuration file, made for CI (continuous integration: automatic builds on each commit).

A part with the **"Do not populate"** attribute (DNP) is one the fab
does not place. You set it in the symbol's properties; in the Schematic
Editor manual's words, the part "should not be attached to the PCB,
although a corresponding footprint should still be added to the board".
That is what you want for the parts you hand-solder: the pads are on
the board, the fab leaves them empty. The BOM and CPL exports of
`kicad-cli` have `--exclude-dnp` to leave such parts out (CLI manual).

> Question: the Schematic Editor also has "Exclude from bill of
> materials" and "Exclude from board". Why is neither of them right for
> the pin headers you solder yourself?

**What JLCPCB expects in the BOM and CPL.** JLCPCB help pages "Bill of
Materials (BOM) File for PCB Assembly" and "Pick & Place File for PCB
Assembly" (jlcpcb.com/help, both updated Sep 09, 2026), and "How To
Export BOM and Pick & Place Files From KiCad 10" (Nov 10, 2026):

| File | Columns JLCPCB wants | KiCad writes by default |
|---|---|---|
| BOM | Comment, Designator, Footprint, and the LCSC part number ("LCSC Part #") | `kicad-cli sch export bom`: fields "Reference,Value,Footprint,QUANTITY,DNP" with labels "Refs,Value,Footprint,Qty,DNP" (CLI manual) |
| CPL | Designator, Mid X, Mid Y, Layer, Rotation; mm; positive rotation is counter-clockwise | `.pos` file with Ref, PosX, PosY, Rot, Side (JLCPCB's KiCad article) |

**Worked example: the BOM from the command line.** `sch export bom`
takes the fields to export and the column names to give them, so you
can write JLCPCB's columns directly (fields and options from the KiCad
10 CLI manual, "Schematic export: bill of materials"):

```sh
kicad-cli sch export bom \
  --fields 'Value,Reference,Footprint,LCSC Part #' \
  --labels 'Comment,Designator,Footprint,LCSC Part #' \
  --group-by 'Value,Footprint' \
  --exclude-dnp \
  -o fab/bom.csv board.kicad_sch
#  --fields:   which symbol fields, in this order ("LCSC Part #" is the
#              field you added to each symbol in 8.2)
#  --labels:   the column header for each field
#  --group-by: one line per part type; the designators are joined
#  --exclude-dnp: leave out the parts you solder yourself
```

This command was written from the manual and not run for this course:
check the result as in Step A.

Common error symptoms:

| Symptom | Cause |
|---|---|
| JLCPCB's BOM review shows many parts "not yet selected" (their KiCad article: "often because the LCSC Part # was blank") | the LCSC field is empty, or its name in `--fields` is not exactly the field name in your symbols |
| The X/Y values in the CPL are about 25 times smaller than your board's size in mm | the file is in inches: `pcb export pos` uses `--units in` by default; JLCPCB requires mm |
| A connector you solder yourself appears in the quote | its symbol has no DNP attribute, or the export did not use `--exclude-dnp` |

> Step A: export the BOM as above. Check: open `fab/bom.csv` in a text
> editor. The header line is exactly the four JLCPCB column names; the
> number of designators in all lines together equals the number of parts
> the fab places (your count from the schematic, without the DNP parts).

> Step B: export the CPL yourself: `kicad-cli pcb export pos` with the
> options for CSV, mm, both sides and DNP excluded (CLI manual, "pcb
> export pos"). Then rename the header to JLCPCB's names, with a small
> script in your repository (so it runs again on every revision), or
> use the Fabrication Toolkit instead.
>
> Check: the CPL has one line per placed part, the same designators as
> the BOM, coordinates in mm that fit inside your board outline (compare
> with the board size you drew in 9.1).

> Action: open your Gerbers in **gerbv** (bare-metal course Appendix D)
> before you upload them. Check every layer, the outline, the drill
> holes, and that the antenna keep-out has no copper on any layer.

### 10.3 Assembly at the fab

- **Basic vs. Extended** parts (Module 5.1): each Extended part type adds
  a loading fee. Count your Extended parts in the quote, and replace
  passives with Basic parts where possible.
- **Economic vs. Standard** PCBA: some parts are only offered for
  Standard (for example the ESP32-C6-MINI-1 module, C5736265, "Standard
  Only"). Check each of your parts.
- **Rotation**: the CPL rotation of a part in KiCad and in the fab's
  library are not always the same. The fab's online preview shows each
  part on your board. Check **every** polarised part (diodes, LEDs, ICs,
  the crystal if it has a pin 1) in that preview.
- **Parts you solder yourself**: mark them DNP, so they are not in the
  BOM/CPL (10.2).

### 10.4 Fabs that deliver to Switzerland

| Fab | Facts (as checked on 2026-11-29) |
|---|---|
| JLCPCB (China) | PCB and PCBA; ships with DHL, FedEx, UPS; options shown at checkout per address. Their table lists a Swiss import-tax threshold of CHF 5. Shipping terms CPT (Carriage Paid To) / DDP (Delivered Duty Paid: the seller pays import costs) / FCA (Free Carrier) are defined on the payment page; whether DDP is offered for Switzerland was not verified. |
| PCBWay (China) | per a search snippet: buyer pays import costs unless a duty-paid option is chosen at checkout (not verified) |
| Aisler (Netherlands) | "Manufactured and delivered from Europe", free worldwide shipping; for non-EU countries no taxes are charged at checkout, import costs may be charged on arrival |
| Eurocircuits (Belgium) | has a Swiss entity: Eurocircuits Sarl, Sion; VAT handling for Switzerland not verified |

No Swiss PCB fab with an online quote was found.

> Action: before you click "order", tag the commit (bare-metal course,
> Appendix D, "Versioning the manufactured artefacts") and archive the
> exact files you uploaded.

---

## Module 11 -- Hand-soldering the connectors and through-hole parts

The fab delivers the board with all SMD parts soldered. You add the
connectors and through-hole parts.

### 11.1 How a solder joint is made: a primer

Source for this section: the **Adafruit Guide To Excellent Soldering**
(https://learn.adafruit.com/adafruit-guide-excellent-soldering), pages
"Making a good solder joint" and "Common Soldering Problems" (with
photos of each problem). Read both pages before you start.

Solder only bonds to metal that is hot enough. So the iron heats the
**pad and the pin together**, and the solder is melted by the joint,
not carried on the iron. The steps from the guide:

1. **Heat the joint**: the tip touches both the pad and the pin. "A
   small drop of solder on the tip will help to transfer the heat to
   the joint quickly."
2. **Apply the solder** to the joint (not to the tip), so that it
   touches pad and pin. It should melt and flow onto both. If it does
   not flow, heat a second or two longer.
3. **Let it flow** until it fills the hole and covers pad and pin.
4. **Let it cool undisturbed**: remove the iron and do not move the part.
5. **Trim** wire leads close to the board (not needed for header pins).

Two notes from the guide's "Tools" page: lead-free solder "may require
more soldering iron heat than leaded solder and may need more flux",
and never use acid-core solder or acid flux (plumbing products) on
electronics.

**Common problems** (names and causes from the guide's "Common
Soldering Problems" page):

| What you see | Name | Cause | Repair |
|---|---|---|---|
| surface frosted, crystalline or rough | disturbed joint | the part moved while the solder solidified | reheat, let it cool without moving |
| rough or lumpy surface, solder not fully melted | cold joint | iron not hot enough or not long enough | reheat until the solder flows |
| solder on the pin, but not bonded to the pad | insufficient wetting (pad) | the pad was not heated, or is dirty | tip at the base of the joint until the solder covers the pad |
| solder on the pad, not on the pin | insufficient wetting (pin) | the pin was not heated | reheat with the tip on pin and pad, add solder |
| a ball of solder, you cannot see the shape | too much solder | too much wire fed | draw the excess off with the tip, or use wick |
| two joints joined | solder bridge | too much solder | drag the tip between them, or use wick |
| pad lifted from the board | lifted pad | most often when desoldering, or a joint worked on too long or too often | see the guide's repair; avoid working a joint again and again |

The guide's sign of a good joint: "a nice concave surface", with solder
wetting both the pin and the pad.

### 11.2 Practice first

> Step A: on a spare or old board, or a piece of perfboard, solder ten
> pins of a pin header.
>
> Check: look at each joint with a magnifier and compare it with the
> photos in "Common Soldering Problems". Then, with the multimeter in
> continuity or resistance mode: each pin connects to its own pad, and
> no two neighbouring pins connect to each other.

> Step B: make one joint wrong on purpose (move the pin while the
> solder cools, or too much solder), then repair it as the table says.
>
> Check: after the repair, the joint looks like the good ones, and the
> continuity test of Step A passes again.

### 11.3 Your board

1. **Prepare**: fume extractor or a ventilated place, tweezers, flux,
   lead-free solder, the board fixed so it does not move. Set the iron's
   temperature from the solder maker's data sheet.
2. **Order**: lowest parts first, highest last (the board then lies flat
   on the bench for each part).
3. **Pin headers**: put the headers into a breadboard, the board on top,
   and solder. The breadboard keeps the pins straight and parallel.
4. **Connectors with mechanical pegs** (USB-C if you solder it, JST):
   solder the pegs well; they carry the force when someone pulls a cable.
5. **The SWD header**: check pin 1 orientation against the silkscreen and
   against your probe cable **before** you solder.
6. **Clean** the flux residue if the flux maker says so (read its data
   sheet).

> Check after each connector: every joint passes the look test of 11.1 above.
> With no power on the board, the multimeter shows continuity from each
> header pin to its MCU pin or test point (your pin table from Module
> 0.3), and no short between neighbouring pins or from any pin to GND
> that the schematic does not have. Do this before Module 12.1.

---

## Module 12 -- Bring-up: first power-on, SWD, bootloader, tests

![Bring-up order: do not skip steps](diagrams/pcb-bringup.svg){width=38%}

Bring-up is debugging with a plan. You test one thing at a time, from
the bottom up, and you only power more of the board when the part below
works. **Before each step, write down what you expect to measure**, with
a number.

### 12.1 Before power

1. **Look** at the board under good light or a magnifier: solder bridges,
   missing parts, parts turned the wrong way (LEDs, diodes, ICs, the
   crystal).
2. **Measure resistance** from each rail to GND, with no power: VBUS, the
   power-path output, the cell node, 3.3 V. A short (a few Ohm or less) means
   stop. A low but not zero value on a rail with many capacitors charges up
   while you watch: that is normal.

### 12.2 First power

3. **Bench supply instead of USB**, no battery. Set the voltage to 5 V and
   the current limit low: a little above what you expect the board to
   draw in reset with an empty MCU (add up the idle currents: LDO
   quiescent current, SAMD21 in reset, WiFi module powered down because
   CHIP_EN is pulled low, LEDs). Feed the 5 V node or VBUS through a test
   point. The SAMD21 limits how fast its supply may rise (Table 37-5:
   0.1 V/us maximum); a bench supply that ramps up is fine.
4. **Measure the rails**: the 5 V node, the 3.3 V rail, and VDDCORE
   (Table 37-18: 1.1 V to 1.30 V, typical 1.23 V). Compare the current with
   your expectation. Is the power LED on?

If the current limit is reached: switch off and find the reason before
you raise the limit. A finger on the parts (carefully) finds the one that
gets hot.

### 12.3 SWD

5. **Connect the probe** (bare-metal course Module 12.7):

   ```sh
   openocd -f interface/cmsis-dap.cfg -f target/at91samdXX.cfg
   ```

   Then read the device ID: the DID (Device Identification) register of the DSU (Device Service Unit) is at 0x41002018
   (DSU base 0x41002000, offset 0x18). In the OpenOCD telnet console:
   `mdw 0x41002018`. Decode PROCESSOR, FAMILY, SERIES, DIE, REVISION and
   DEVSEL with the DSU chapter. Is it the chip you ordered?

If OpenOCD does not see the chip: check VTref, GND, SWDIO, SWCLK with the
multimeter (continuity from header to MCU pin), the RESET line level,
VDDCORE, and the SWCLK pull-up.

### 12.4 The bootloader

6. **Flash the SAM-BA bootloader** over SWD, as in the bare-metal course,
   Module 3.5, Path D: set `BOOTPROT` to 0, program
   `samd21_sam_ba_arduino_mkr1000.bin`, then set the protection again with
   `at91samd bootloader 8192` if you want it.

   Remember Module 4.3: this bootloader **waits for the 32.768 kHz crystal**
   before it does anything else. If the board does not appear on USB in
   the next step, halt the CPU (central processing unit: the processor core) with GDB and look at the program counter:
   is it in the loop that waits for `XOSC32KRDY`? Then your problem is the
   crystal (load capacitors, solder joints, the wrong part, a trace too
   long).

### 12.5 USB and peripherals

7. **USB**: connect USB (now from your PC, bench supply off). `lsusb`
   should show the VID/PID from the bootloader's board definition
   (Module 0.3). Then upload a program with `bossac` (bare-metal course
   Module 3.5, Path A). Your blink from the bare-metal course should run
   unchanged if you kept the LED on PA20.
8. **Peripherals**, one at a time:
   - **WiFi**: run your driver's power-up sequence (CHIP_EN, then at least
     5 ms, then RESET_N; Module 4.1) and read the chip ID (bare-metal
     course Appendix C.3). Then read the firmware version: is it the one
     your driver expects? Then connect to your WiFi.
   - **Crypto chip**: read its serial number at 0x60 (bare-metal course
     Appendix C.2).
   - **LEDs**, **headers**: a quick test program that toggles each header
     pin, measured with the logic analyser.

### 12.6 Battery

9. **Battery** (read Module 2.7 again first):
   - Charging: cell connected, USB connected. Charge current and LED as
     predicted (Experiment 4)?
   - Battery only: USB off. Does the board run? Measure the 3.3 V rail
     while WiFi transmits (scope, as in Experiment 2) with the cell
     nearly full and nearly empty.
   - Protection: replace the cell with the bench supply (current limit
     on), lower the voltage slowly, and check that the protection
     disconnects at the voltage you designed (Module 2.6). Then check how
     it reconnects (the BQ2970 data sheet describes the recovery
     conditions).
   - Sleep current: put the board into its deepest sleep and measure the
     current from the cell (multimeter uA range, or the PPK2, the Nordic Power Profiler Kit II from Module 6.3). Compare with
     your estimate from Module 2.6.

> Action: write a bring-up report in your repository: what worked, what
> did not, every fix you made with a wire or a cut trace. This report is
> your list of changes for revision B.

---

## Module 13 -- An enclosure as code for the Bambu Lab P2S

![From the KiCad board to a printed enclosure](diagrams/pcb-enclosure.svg){width=30%}

### 13.1 Why build123d or CadQuery, and not OpenSCAD

You want the enclosure to follow the board: when you move the USB
connector in KiCad, the opening in the enclosure should move too. For
that, the CAD (computer-aided design) tool must read the board's 3D model with its real
dimensions.

- KiCad exports the board as **STEP** (Standard for the Exchange of Product model data: a 3D model format): `kicad-cli pcb export step`
  (options include `--board-only`, `--no-components` and
  `--subst-models`).
- **OpenSCAD** (GPL-2.0: GNU General Public License, a copyleft licence) cannot import STEP: it imports STL (a mesh format, named after stereolithography), OFF, OBJ (two more mesh formats), 3MF (3D Manufacturing Format),
  DXF (Drawing Exchange Format: a 2D CAD format), SVG and JSON. You could export an STL from KiCad, but an STL is a
  mesh of triangles: you cannot ask it "where is the centre of the USB
  connector", so you would measure by hand. Its last stable release is
  from 2021 (2026.11 release candidates exist).
- **build123d** (Apache-2.0, v0.13.0) and **CadQuery** (Apache-2.0,
  v2.8.0) are Python libraries on the OpenCascade kernel. Both **import
  and export STEP** (build123d: `import_step()`, `export_step()`,
  `export_stl()`). Your enclosure is a Python script in git, next to the
  board. Neither is packaged in Void; install with pip in a venv.

### 13.2 The script

The enclosure is your design, so here is only the start:

```python
from build123d import import_step, export_step, export_stl

board = import_step("board.step")
bb = board.bounding_box()
print(bb.min, bb.max)   # board extents in mm, including parts
```

From there, build the box around the bounding box: wall thickness,
clearance around the board, standoffs at your mounting holes, openings
for USB-C, the button, the LEDs and the SWD header, and room for the cell.

Rules from earlier modules that apply here:

- **Antenna**: no metal near it (no metal screws or inserts in the
  antenna area). The WINC1500 data sheet: "Keep large metal objects away
  from the antenna" and "Do not enclose the antenna within a metal
  shield". For the ESP32-C3, Espressif asks for at least 15 mm of
  clearance around the antenna in the housing. (Another module, the
  RNWF02, even asks for 10 mm clearance to plastic. The WINC1500 data
  sheet states no plastic rule; you can test the range with and without
  the enclosure.)
- **Cell**: room so it is not pressed, away from the warm parts (Module
  2.7).
- **Heat**: the regulator and charger get warm in a closed box (Module
  2.8). Do you need vents?

> Action: print a small test piece first: one wall with a USB-C opening,
> one standoff and one snap or screw boss. Measure it, and adjust your
> clearances. The printer's real tolerances are found by printing, not by
> guessing.

### 13.3 Slicing from the command line

**Bambu Studio** and **OrcaSlicer** (both AGPL-3.0) include profiles for
the P2S (`Bambu Lab P2S 0.4 nozzle.json` and other nozzle sizes, in
`resources/profiles/BBL/machine`). The P2S has a build volume of
256 x 256 x 256 mm and a closed chamber. Both are on Flathub and as
AppImages; neither is packaged in Void.

Both slicers have a CLI. In Bambu Studio's source (`PrintConfig.cpp`) the
options include `--slice` ("0-all plates, i-plate i"), `--export-3mf`,
`--load-settings` (process and machine settings, a list of JSON files),
`--load-filaments`, `--arrange`, `--orient` and `--outputdir`. A Makefile
rule can then go from `enclosure.py` to a sliced 3MF. Run the program
with `--help` to see the exact usage of your version.

The Bambu networking plugin is "based on non-free libraries" and is
optional (both READMEs). Without it, you print from the SD (Secure Digital) card.

---

## Appendix A -- Glossary

- **1C rate**: a charge or discharge current equal to the cell's capacity
  per hour (1000 mA for a 1000 mAh cell).
- **BOM**: bill of materials, the list of parts.
- **Bulk capacitor**: a larger capacitor (several uF and up) for slow
  current changes and regulator stability.
- **CC pins**: configuration channel pins of USB-C; used to detect attach,
  orientation and current capability.
- **CL (load capacitance)**: the capacitance a crystal must see to run at
  its specified frequency.
- **CPL**: component placement list (pick-and-place file).
- **Decoupling capacitor**: a small capacitor right at a supply pin that
  delivers fast current pulses.
- **DFP / UFP**: downstream / upstream facing port (USB-C): the host side
  and the device side.
- **DNP**: do not populate (a part on the schematic that the fab does not
  place).
- **DRC / ERC**: design rules check (layout) / electrical rules check
  (schematic).
- **Dropout**: the minimum difference between input and output at which a
  linear regulator still regulates.
- **ESD**: electrostatic discharge.
- **ESR / ESL**: equivalent series resistance / inductance of a capacitor.
- **Extended / Basic part**: JLCPCB assembly part classes; Extended parts
  have a loading fee.
- **Ferrite bead**: a part that acts like a resistor at high frequencies
  and lets DC pass; used to filter noise from a supply.
- **Keep-out**: an area of the board where copper (or parts) are not
  allowed.
- **LDO**: low-dropout linear regulator.
- **MSL**: moisture sensitivity level.
- **NRND**: not recommended for new designs.
- **PCBA**: PCB assembly (the fab places and solders the parts).
- **PCM**: protection circuit module on a battery cell.
- **Power path**: the circuit that selects the board's supply source.
- **PTC fuse**: a resettable fuse whose resistance rises sharply when it
  gets hot from over-current.
- **Rd / Rp**: the pull-down (sink) and pull-up (source) resistors on the
  USB-C CC pins.
- **Return path**: the path of the current back to its source, through
  ground.
- **Self-resonant frequency**: the frequency at which a capacitor's
  capacitance and its ESL cancel; its impedance is lowest there.
- **Stackup**: the order and thickness of copper and dielectric layers of
  a PCB.
- **thetaJA**: thermal resistance from junction to ambient air, in °C/W.
- **THT**: through-hole technology (parts with leads through holes).
- **TVS**: transient voltage suppressor (an ESD protection diode).
- **VBUS**: the 5 V supply line of USB.

---

## Appendix B -- Resources

All links and facts as checked on 2026-11-29.

### Data sheets and specifications to download

- ATECC608B Summary Data Sheet DS40002239A:
  <https://ww1.microchip.com/downloads/en/DeviceDoc/ATECC608B-CryptoAuthentication-Device-Summary-Data-Sheet-DS40002239A.pdf>
- MCP73831/2 Data Sheet DS20001984H:
  <https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP73831-Family-Data-Sheet-DS20001984H.pdf>
- AP7215 Data Sheet: <https://www.diodes.com/assets/Datasheets/AP7215.pdf>
- AP7361C Data Sheet: <https://www.diodes.com/assets/Datasheets/AP7361C.pdf>
- ESP32-C3-MINI-1 Data Sheet (v2.2):
  <https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf>
- ESP32-C3 Hardware Design Guidelines, PCB layout:
  <https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html>
- ESP-AT binaries for ESP32-C3:
  <https://docs.espressif.com/projects/esp-at/en/latest/esp32c3/AT_Binary_Lists/esp_at_binaries.html>
- TI BQ297xx Data Sheet SLUSBU9I: <https://www.ti.com/lit/ds/symlink/bq2970.pdf>
- USB 2.0 Specification (zip, contains `usb_20.pdf`):
  <https://www.usb.org/document-library/usb-20-specification>
- USB Type-C Specification Release 2.0 (August 2019):
  <https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf>

### Application notes

- Microchip **AN1914** "Basic USB Type-C Upstream Facing Port
  Implementation" (DS00001914B): <https://ww1.microchip.com/downloads/en/AppNotes/00001914B.pdf>
- Microchip **AN2648** "Selecting and Testing 32.768 kHz Crystal
  Oscillators for AVR MCUs" (DS00002648D): the load capacitance
  measurement in section 3.3 applies to any MCU.
  <https://ww1.microchip.com/downloads/aemDocuments/documents/MCU08/ApplicationNotes/ApplicationNotes/AN2648-Selecting_Testing-32KHz-Crystal-Osc-for-AVR-MCUs-00002648.pdf>
- Microchip **AN2519** "AVR Microcontroller Hardware Design
  Considerations": written for AVR, but power, reset, decoupling and
  layout carry over.
  <https://ww1.microchip.com/downloads/en/Appnotes/AN2519-AVR-Microcontroller-Hardware-Design-Considerations-00002519B.pdf>
- For the SAMD21 itself, no separate hardware-design application note was
  found; chapter 45 of the data sheet is the reference.
- Analog Devices **MT-101** "Decoupling Techniques" (found by search;
  analog.com did not answer the direct request):
  <https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf>
- Texas Instruments **SZZA009** "PCB Design Guidelines For Reduced EMI":
  <https://www.ti.com/lit/an/szza009/szza009.pdf>

### KiCad and tools

- KiCad 10 "Getting Started in KiCad":
  <https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html>
- `kicad-cli` reference: <https://docs.kicad.org/10.0/en/cli/cli.html>
- KiCad 10 Schematic Editor manual (ERC list):
  <https://docs.kicad.org/10.0/en/eeschema/eeschema.html>
- KiCad 10 PCB Editor manual (DRC list, rule areas, differential pairs):
  <https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html>
- KiCad 10 PCB Calculator manual:
  <https://docs.kicad.org/10.0/en/pcb_calculator/pcb_calculator.html>
- JLCPCB impedance stackups: <https://jlcpcb.com/impedance>
- JLCPCB BOM and CPL formats:
  <https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly>,
  <https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly>,
  <https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad>
- Adafruit Guide To Excellent Soldering:
  <https://learn.adafruit.com/adafruit-guide-excellent-soldering>
- KiCad file formats (S-expressions):
  <https://dev-docs.kicad.org/en/file-formats/sexpr-intro/>
- Fabrication Toolkit: <https://github.com/bennymeg/Fabrication-Toolkit>
- kicad-jlcpcb-tools: <https://github.com/Bouni/kicad-jlcpcb-tools>
- KiBot: <https://github.com/INTI-CMNB/KiBot>
- SKiDL: <https://github.com/devbisme/skidl>
- build123d: <https://github.com/gumyr/build123d>
- ngscopeclient / scopehal: <https://github.com/ngscopeclient/scopehal>
- sigrok supported hardware: <https://sigrok.org/wiki/Supported_hardware>
- JLCPCB capabilities: <https://jlcpcb.com/capabilities/pcb-capabilities>

### Videos

- Rick Hartley, "How to Achieve Proper Grounding" (Altium channel,
  2019): <https://www.youtube.com/watch?v=ySuUZEjARPY>
- Phil's Lab, "KiCad 9 Hardware Design Tutorial (TI MSPM0) (1/2
  Schematic)" (#165): <https://www.youtube.com/watch?v=O-zNn5k5Bn4>, and
  "KiCad 6 STM32 PCB Design Full Tutorial" (#65):
  <https://www.youtube.com/watch?v=aVUqaB0IMh4> (found by search; the
  channel page itself was not opened).

### Books

- Paul Horowitz, Winfield Hill: **The Art of Electronics**, 3rd edition,
  Cambridge University Press 2015, ISBN (International Standard Book Number) 978-0-521-80926-9. The reference
  for "why" in analog and digital electronics. (Cambridge warns about
  counterfeit copies. A Swiss shop price could not be checked.)

### Swiss import rules

- BAZG, receiving letters and parcels:
  <https://www.bazg.admin.ch/bazg/de/home/information-private/interneteinkauf--post--und-kuriersendungen/einfuhr-in-die-schweiz/empfangen-von-briefen-und-paketen.html>
- BAG factsheet "Blei":
  <https://www.bag.admin.ch/dam/de/sd-web/fEQv5P-LdkKu/260521__Factsheet_Blei_DE_final.pdf>

---

## Appendix C -- Where to look things up

| Question | Document, section |
|---|---|
| Which SAMD21 pins are supply pins? | SAMD21 DS (data sheet), section 5.2/5.3 (pinout), 8.2.1 (supplies) |
| Decoupling values for the SAMD21 | SAMD21 DS, 45.2, Figure 45-1, Table 45-1; Table 37-19 (VDDCORE) |
| Supply voltage range, rise rate | SAMD21 DS, Table 37-3, Table 37-5 |
| Current per supply pin and per cluster | SAMD21 DS, Table 37-2, Table 7-6 |
| Active and sleep current | SAMD21 DS, Table 37-8 (variant A) |
| Pin drive strength, internal pull-ups | SAMD21 DS, Table 37-15 |
| Reset circuit | SAMD21 DS, 45.4, Figure 45-4/45-5, Table 45-3 |
| Crystal load capacitance | SAMD21 DS, 37.13.1.2 (equation), Table 37-50/37-51; AN2648 section 3.3 |
| SWD connector | SAMD21 DS, 45.7, Table 45-8, Figure 45-11, Table 45-9 |
| USB checklist | SAMD21 DS, 45.8, Table 45-12, Figure 45-15; 37.15 (USB clock and voltage) |
| Pin functions (SERCOM, GCLK_IO) | SAMD21 DS, Table 7-1 |
| Device ID | SAMD21 DS, DSU chapter, DID register (0x41002018) |
| WINC1500 pins | DS70005304, Table 2-1 |
| WINC1500 supply and current | DS70005304, Table 3-2, Table 3-4 |
| WINC1500 power-up sequence | DS70005304, section 7.4, Table 7-2 |
| WINC1500 application schematic | DS70005304, Figure 9-1 |
| WINC1500 antenna keep-out | DS70005304, section 11.1, Figures 11-1 and 11-2 |
| Charger current, thermal | MCP73830 DS, section 5.4 (Eq. 5-2), 6.1.1.3 (Eq. 6-1) |
| Charger status pin | MCP73830 DS, section 5.10, Table 5-1 |
| USB current limits | USB 2.0 spec, Table 7-7 |
| USB inrush | USB 2.0 spec, section 7.2.4.1 |
| USB-C VBUS switching | USB Type-C spec R2.0, section 4.4.2 |
| USB-C Rd value | AN1914, section 2.3.1, Table 1 |
| Cell protection thresholds | BQ297xx DS, section 4, Device Comparison Table |

---

## Appendix D -- Open points: what this course could not verify

Check these yourself before you rely on them:

1. **ATWINC1500 "legacy" status**: only a search-engine summary of the
   Microchip product page; the page could not be opened. Check in a
   browser.
2. **ATECC508A NRND status**: Digi-Key CH shows "Active"; the NRND
   statement could not be checked on microchip.com.
3. **Default I2C address of the ATECC608B**: not in the public summary
   data sheet; 0x60 comes from the Arduino library source. Check on the
   bench.
4. **Firmware version on new ATWINC1500 modules**: not verified.
5. **ESP32-C3-MINI-1-N4X at JLCPCB**: no part entry found; only the NRND
   -N4 variant (C2838502).
6. **Swiss prices** of the oscilloscopes and multimeters: not read (shop
   bot blocks). Compare prices yourself.
7. **Which Brymen BM23x model has the uA ranges**, and the UT61E+'s uA
   ranges: not verified.
8. **JLCPCB shipping options and DDP for Switzerland**: only visible at
   checkout.
9. **JLCPCB Extended part loading fee**: amount not checked.
10. **Leaded solder for private buyers in Switzerland**: the legal
    situation is unclear (Module 6.5).
11. **Lifecycle of the MKR1000 power-path transistors** (DMP2160UFDB,
    2N7002DW; the SIA817EDJ is "Active" at Digi-Key CH): not checked.
12. **USB4105-GF-A lifecycle and stock; whether the HRO TYPE-C-31-M-12 has
    through-hole pegs**: not checked.
13. **Availability of the BQ2970 family at JLCPCB**: not checked.
14. **Whether Arduino expects a protected cell for the MKR1000**: not
    verified.
15. **The "1/6 of the rise-time distance" rule** for when a trace needs
    impedance control (Module 4.6): a rule of thumb, not checked against a
    primary source.

Known inconsistencies inside the SAMD21 data sheet (revision L), which
the course points out where they matter:

- Table 45-6 (maximum crystal ESR 313 kOhm at 12.5 pF) and Table 37-50
  (141 kOhm, variant A) disagree.
- Section 45.5.3 refers to "Table 41-40" (the 125 °C chapter) for the
  85 °C parts.
- Table 45-8 and Table 45-9 give different SWCLK pull-up values.
- Figure 45-4 and Table 45-3 give different reset circuit values (the
  table matches Figure 45-5).
- The note under Figure 45-1 refers to "table 37-18" for the VDDCORE
  capacitor ESR; the ESR limit is in Table 37-19 "Decoupling
  requirements".
