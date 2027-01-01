# Hardware Pinouts

Detailed connector pinouts and chip identification for the BC-250 board.

!!!info "Source"
    This information is based on documentation from [mothenjoyer69's bc250-documentation](https://github.com/mothenjoyer69/bc250-documentation) repository. Credit to mothenjoyer69, Segfault, neggles, and yeyus for the reverse engineering work.

## Connector Overview

Connectors are listed clockwise from the M.2 header. Pin 1 is generally indicated on the PCB by a white silkscreen triangle (shown as `>` or `^` below).

## Storage

### M2_1

M-keyed M.2 slot supporting:

- Two lanes of PCIe 2.0
- SATA III connection

## Jumpers

### AUTO_PWRON1

```
> [ 1 2 3 ]
```

| Jumper Position | Behavior |
|-----------------|----------|
| Pins 1-2 | Auto power-on when 12V applied (default) |
| Pins 2-3 | Wait for power button press |

### CLRCMOS1

```
> [ 1 2 3 ]
```

| Jumper Position | Behavior |
|-----------------|----------|
| Pins 1-2 | Power CMOS from CR2032 battery (default) |
| Pins 2-3 | Clear CMOS settings |

## I2C and Debug Headers

### I2C_HEADER1

```
> [ SCL SDA GND ]
```

The SCL pin is on the "lower" side of the board, closer to the power connectors. [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry/blob/main/hardware.md) reports the opposite order, `SDA SCL GND`, with SDA on that side. Measure yours before you connect something.

This exposes an I2C interface which hosts PMBUS communications to the Intersil PMICs. You do not need it to read the voltage converters: [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) 1.1.0 and newer works without wires.

### TPMS1 (LPC Header)

18-pin 2.0mm pitch header for boot-time monitoring:

```
 PCICLK -- [  1   2 ] -- GND
  FRAME -- [  3   4 ] -- SMB_CLK_MAIN
PCIRST# -- [  5   6 ] -- SMB_DATA_MAIN
   LAD3 -- [  7   8 ] -- LAD2
     3V -- [  9  10 ] -- LAD1
   LAD0 -- [ 11  12 ] -- GND
           [     14 ] -- S_PWRDWN#
   3VSB -- [ 15  16 ] -- SERIRQ#
    GND -- [ 17  18 ] -- GND
```

LPC is clocked relative to `PCICLK` at 33MHz.

**Minimal connections for LPC monitoring:**

```
  [ GND    -     - LAD2 LAD1 -    - - - ]
> [ PCICLK FRAME - LAD3 -    LAD0   - - ]
```

### J2 (JTAG Debug)

Unpopulated 20-pin 1.27mm pitch footprint (J2) on the bottom of the board. This is the AMD HDT+ debug connector, used for JTAG debugging.

```
 VDDIO -- [  1   2 ] -- TCK
   GND -- [  3   4 ] -- TMS
   GND -- [  5   6 ] -- TDI
   GND -- [  7   8 ] -- TDO
TRST_L -- [  9  10 ] -- PWROK_BUF
DBRDY3 -- [ 11  12 ] -- RESET_L
DBRDY2 -- [ 13  14 ] -- DBRDY0
DBRDY1 -- [ 15  16 ] -- DBREQ_L
   GND -- [ 17  18 ] -- TEST19
 VDDIO -- [ 19  20 ] -- TEST18
```

Note: Pins `TEST18`, `TEST19`, `DBRDY0` are left floating on this PCB.

## Fan Headers

### CPU_FAN1

Standard 4-pin PWM-capable fan header, called J1 in some guides:

```
[ PWM Tach 12V GND ]
                ^
```

### J4003 (Multi-Fan Header)

2.54mm-pitch connector for controlling five 80mm fans (designed for rack chassis). It has signals and ground only, [no 12V](https://github.com/mothenjoyer69/bc250-documentation#fans): take 12V and ground for these fans from the power supply.

```
[ GND F1T F2T F3T F4T F5T DET     ]
[ GND F1P F2P F3P F4P F5P GND GND ]
   ^
```

| Pin | Purpose |
|-----|---------|
| `F1T` | Fan 1 (`CPU_FAN1`) Tachometer signal |
| `F1P` | Fan 1 PWM control input |
| `FnT` | Fan `n` Tachometer |
| `FnP` | Fan `n` PWM control |
| `DET` | Grounded if connected to power distribution board |
| `GND` | Ground |

Fan 1 signals correspond to `CPU_FAN1` tachometer and PWM pins.

**Fan Numbering (BIOS vs Linux):**

| BIOS Fan | Linux Fan (NCT6686) |
|----------|---------------------|
| 1 | 2 |
| 2 | 3 |
| 3 | 4 |
| 4 | 5 |
| 5 | 1 |

### What each header can supply { #header-limits }

ASRock has published no limit for any header.

| Header | What is known |
|---|---|
| `CPU_FAN1` | No rated limit. One owner drew [4.32 A, and the port died when that fan stalled](https://github.com/mkukuruza/awesome-bc250/blob/194f3e3515170f8e2e3e55ff24263699d91b6f00/knowledge/cooling.md?plain=1#L352). Another board lost the 12V line to [too many fans or a short](https://github.com/katzzero/bc250-unofficial-community-guide/blob/718aadf5682d341f27c4798c0750178f3b340d9e/04-cooling-guide.md?plain=1#L273). The designer of the NexGen3D cases saw the fans [slow down under FurMark](https://github.com/mkukuruza/awesome-bc250/blob/194f3e3515170f8e2e3e55ff24263699d91b6f00/knowledge/cooling.md?plain=1#L2233) and [advises against](https://github.com/NexGen-3D-Printing/SteamMachine/discussions/72) a pump and its radiator fans together on it |
| `J4003` | Signals only, no 12V |
| `TPMS1` pin 9 (3.3V) | Not known. Use it only to sense that the board is on |
| USB ports | Not known. One board fell from 5.1 V to [4.3 V with a keyboard, and to 2.3 to 3.2 V with a mouse as well](https://github.com/mkukuruza/awesome-bc250/blob/194f3e3515170f8e2e3e55ff24263699d91b6f00/docs/en/16-usb-peripherals.md) |
| `J2000`, `J2001` | Inputs, see [below](#j2000-and-j2001) |

!!!warning "Add up the rated currents"
    An Arctic P12 Pro PST is rated [0.33 A](https://www.arctic.de/media/2c/de/c6/1750758983/Spec_Sheet_P12_Pro_PST_EN.pdf), the pump of a Thermaltake TH240 V2 [5.16 W](https://manuals.plus/asin/B0CCXG57HT), about 0.43 A. That pump and two such fans add up to about 1.1 A. For a pump with fans, or for three fans, use a fan hub that takes 12V from the power supply and only the PWM signal from `CPU_FAN1`.

## Power Connectors

## Power Supply Control

!!!danger "No Native ATX Power Control"
    The BC-250 does not include native ATX 24-pin or PS_ON control circuitry. Standard ATX power supplies require manual activation.

### Manual PS_ON Control

To use a standard ATX PSU, you must manually bridge the PS_ON signal (green wire, typically pin 16 on 24-pin ATX) to ground (black wire). This can be accomplished with:

- A momentary push button
- A latching button
- A relay circuit

Without this bridge, the PSU will not power on.

### PSU Fan Control Issue

Standard ATX PSUs without motherboard control will run fans at 100% speed continuously because the BC-250 cannot provide tachometer feedback. Solutions include:

- Use a PSU with dedicated control board (e.g., relay circuit tied to 3.3V or 12V rail)
- Accept full-speed fan operation

**Recommended BIOS Setting:** Set AUTO_PWRON1 to pins 1-2 (auto power-on) when using any external PSU control solution.

### TPMS1 3.3V Power Rail

The 3.3V pin on TPMS1 (pin 9) is active only when the board is powered on, making it suitable for relay or control circuit applications that need to detect system power state.

### J1000 (PCIe 8-pin)

Standard 8-pin PCIe power connector:

```
[ GND GND GND GND ]
[ GND 12V 12V 12V ]
```

**Recommended wire gauge:** 16AWG minimum for reliable power delivery.

**Current capacity:** Each MiniFit Jr contact can handle 9A (up to 13A for industrial-grade contacts). With three 12V pins, this connector can safely supply up to 324W (9A × 3 × 12V), or up to 468W with industrial-grade contacts.

For overclocking or high-power applications, consider supplementing J1000 with power from J2000/J2001 or soldering directly to the board.

### J2000 and J2001

Alternative power connectors compatible with Molex Micro-Fit BMI [444280801](https://www.molex.com/en-us/products/part-detail/444280801):

```
        J2000                J2001
   v                     v
[ LED1 12V 12V 12V ]  [ 12V 12V 12V PGD ]
[ LED2 GND GND GND ]  [ GND GND GND GND ]
```

!!!note "J2001 pin positions are not measured"
    The J2001 pin positions follow the ASRock BC-250 boardview (r1.00), read twice independently, and have not been confirmed with a meter. If you measure them, please report it in an [issue](https://github.com/elektricM/amd-bc250-docs/issues).

| Pin | Purpose |
|-----|---------|
| `PGD` | Control pin; what it does has not been measured. The original docs called it `PGOOD` (5 V when PSU2 is connected in the rack chassis); the ASRock boardview names this net `PWR_SW`, which points to a power-enable input. Leave it unconnected until it is measured. |
| `LED1` | Status output - high (about 3 V) while the backplane LED is red |
| `LED2` | Status output - high while the backplane LED is green, about 0 V while it is red |

!!!note "How to read LED1 and LED2"
    This table used to say "active-low, `LED1` mirrors green, `LED2` mirrors red", with no source behind it, and that was questioned in [#42](https://github.com/elektricM/amd-bc250-docs/issues/42). The rows above describe the pins by what they read instead, from @tfabris's measurements and the front-panel circuit built on them: about 3 V on `LED1` and about 0 V on `LED2` while the backplane LED is red, and `LED2` going high when it turns green. While only one colour is lit, the old wording predicts the same voltages (a pin that pulls one colour's LED low is high whenever the other colour is showing), but it is easy to read backwards, and "high while red" or "high while green" is what matters when the pin drives a transistor.

    Tested by: @tfabris, one board. The red-state levels are multimeter readings; the green state comes from the working circuit rather than a meter.

!!!danger "Do not hang an LED directly on LED1 or LED2"
    These are logic-level status outputs, not LED supplies. Connecting a bare LED to `LED1` dimmed the red backplane LED to orange on the board in #42: the external LED draws its current through the green half of the onboard LED (circuit below). Buffer them: let the pin switch a small transistor or MOSFET, and run the front-panel LED with its series resistor from the 5 V or 12 V rail through that. @tfabris's [LED controller](https://github.com/tfabris/BC-250/tree/master/LED%20Controller) is a worked example: each pin drives a BC548 through a 10 kΩ base resistor, and the LEDs run from the PSU's 5 V.

#### How LED1 and LED2 are driven

Traced in the ASRock BC-250 boardview (r1.00) by @Promlg1104. The part values have not been measured. Both pins sit on the cathode side of the onboard red/green LED (`LED16`), and a 2N7002 MOSFET pulls a pin to ground to light that colour:

```
+5V ──┬── LED16 green ── 100 Ω ──┬── LED1 (J2000 pin 1)
      │                          └── 2N7002 ── GND
      └── LED16 red ──── 150 Ω ──┬── LED2 (J2000 pin 5)
                                 └── 2N7002 ── GND
```

When its MOSFET is off, a pin sits at about 3 V: 5 V minus the forward voltage of the onboard LED. That matches the 3 V measured in #42.

Use both J2000 and J2001 for redundancy when powering from these connectors.

## SPI Flash Header

### J4004

2.54mm header for reflashing the BIOS SPI flash chip:

```
[ GND SCLK MOSI UNK ]
[ VCC  CS  MISO     ]
   ^
```

| Pin | Function |
|-----|----------|
| VCC | 3.3V |
| GND | Ground |
| CS | Chip Select |
| SCLK | Serial Clock |
| MOSI | Master Out, Slave In |
| MISO | Master In, Slave Out |
| UNK | Unknown (tied to ground via 10kOhm resistor) |

## Auxiliary Chip Identification

| # | Designator | Chip | Description |
|---|------------|------|-------------|
| 1 | `M2U2` | NXP CBTL04083B | 2:1 PCIe x4 Multiplexer |
| 2 | `PUIO1` | [Intersil ISL95712](https://www.renesas.com/en/products/isl95712) | Core supply PMIC |
| 3 | `PUA11`, etc | [Intersil ISL99360](https://www.renesas.com/en/products/isl99360) | Smart Power Stage, rated 60 A each |
| 4 | `PUA1` | Intersil ISL69247 | Main PMIC |
| 5 | `U30` | Realtek RTL8111H | Ethernet NIC (PCIe x1) |
| 6 | `BIOS_A1` | Winbond W25Q128JVSQ (varies by board, see [SPI flash chips](#spi-flash-chips)) | 16MiB SPI flash (BIOS) |
| 7 | `SU1` | AMD 218-0844029 | A68H Bolton-D2H FCH chipset |
| 8 | `UIO1` | Nuvoton NCT6686D | SuperIO controller |
| 9 | `SIO1_R` | Macronix MX25L4006E | 512KiB SPI flash (SuperIO program) |

!!!danger "Two Flash Chips"
    The board has two SPI flash chips. When flashing BIOS:

    - **Target:** `BIOS_A1` (16MB) - Winbond or Macronix
    - **Avoid:** `SIO1_R` (512KB) - Flashing this will brick the SuperIO controller

### SPI Flash Chips { #spi-flash-chips }

The BIOS flash `BIOS_A1` is a 16MiB (128Mbit) 8-pin SPI NOR chip. The part varies by board, so read the marking on your chip instead of assuming a model. Parts reported so far:

- Winbond W25Q128JVSQ (named on the board map and confirmed by a user report, issue #62)
- Macronix MX25L12835F / MX25L12873F (flashrom uses one definition for both: `-c "MX25L12835F/MX25L12873F"`)
- Macronix MX25L12872F ([one report](https://github.com/Expired-Pasta/AMD_BC250_BIOS_Reprogramming_MX25L12872F))
- Macronix MX25L12805D (one flashrom log in issue #69 listed it among several matching definitions, so it is not a confirmed identification)

The SuperIO flash `SIO1_R` is a 512KiB Macronix MX25L4006E (flashrom reports it as the MX25L4005 family; same chip).

### Memory Chips

Eight GDDR6 chips of 2 GB on the back of the board. Most boards have [Micron](https://github.com/katzzero/bc250-unofficial-community-guide/blob/718aadf5682d341f27c4798c0750178f3b340d9e/02-bios-and-firmware.md?plain=1#L88) chips. One owner read [MT61K512M32KPA-14:C](https://github.com/mkukuruza/awesome-bc250/blob/194f3e3515170f8e2e3e55ff24263699d91b6f00/knowledge/hardware.md?plain=1#L1102) on theirs, a 14 Gbps part. We found no confirmed board with another make.

### Board Revisions

Only revision [1.0](https://github.com/mkukuruza/awesome-bc250/blob/194f3e3515170f8e2e3e55ff24263699d91b6f00/knowledge/hardware.md?plain=1#L830) has been reported. Boards differ in the heatsink, the BIOS version and the make of the BIOS chip.

## See Also

- [Hardware Specifications](specifications.md)
- [Power Requirements](power.md)
- [BIOS Flashing Guide](../bios/flashing.md)
- [Sensors & Monitoring](../system/sensors.md)
