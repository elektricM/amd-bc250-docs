# Power Supply Requirements

Comprehensive guide to powering your BC-250 board safely and reliably.

## Power Requirements Overview

The BC-250 is a high-performance board that requires proper power delivery for stable operation.

### Basic Requirements

- **Voltage:** 12V DC
- **Connector:** PCIe 8-pin (6+2 pin)
- **TDP:** 220W (rated)
- **Actual Power Draw:** 70-235W depending on workload
- **Minimum PSU Recommendation:** 300W on 12V rail

!!!warning "Check Your PSU"
    Verify your PSU can deliver sufficient wattage on the 12V rail. Budget PSUs may not sustain rated output under load.

## Measured Power Consumption { #measured-power-consumption }

Real-world power measurements from community testing:

| Workload | Power Draw (Watts) | Notes |
|----------|-------------------|-------|
| Idle (no governor) | 85-105W | GPU locked at 1500 MHz |
| Idle (with governor) | 65-85W | GPU at 1000 MHz minimum |
| Desktop / Light Use | 70-90W | Web browsing, media playback |
| Gaming (Medium) | 120-150W | 1080p gaming, non-RT |
| Gaming (Heavy) | 160-200W | Demanding AAA titles |
| Cyberpunk 2077 (RT) | **235W** | Maximum observed (stock) |
| Gaming (with GPU freq patch) | **250W+** | Can exceed 235W with kernel patch |
| Sustained 40 CU compute @ 2 GHz | **220-230W** | `llama-bench` 10 min, see [40 CU Unlock](../system/40cu-unlock.md) |
| Furmark (Stock) | 250W | Stress test (unrealistic) |
| Furmark (OC to 2230 MHz) | **320W** | Extreme stress test |

!!!info "Power Savings with Governor"
    Installing the GPU governor can reduce idle power consumption by 20-30W by dynamically scaling GPU frequency.

[See GPU Governor Guide](../system/governor.md)

### PSU Headroom Under Sustained Load

The peak board draws in the table above translate to roughly 280-300 W at the wall once you account for PSU efficiency. For some common supplies, this means:

| PSU | Continuous rating | Load with a 220 W board |
|-----|-------------------|----------------------------------------|
| Mean Well LOP-300-12 | 300 W (25 A) with about 11 CFM of air over it, **180 W (15 A) without a fan** | 73% with a fan, **over its rating without one** |
| FSP FSP500-30AS (FlexATX 500W) | 500 W (12 V rail ~40 A) | 44%, comfortable |
| Dell D220P / D250AD | 220-250 W | 88 to 100%, no margin: do not use |

A 300 W PSU works for stock 24 CU gaming and for capped 40 CU (1500 MHz) compute, but it's borderline for sustained 40 CU at 2 GHz. If you plan to run sustained full-CU compute loads (LLM serving, long stable-diffusion batches), a 500 W FlexATX or a 400 W+ ATX is the safer floor.

## Recommended PSU Options

Data sheet values, sizes and reports for each model are in the [power supply table](power-supplies.md).

!!!danger "Avoid Low-Wattage PSUs"
    Dell D220P-01 and D250AD-00 PSUs are **NOT RECOMMENDED** despite appearing cheap. At 220W/250W, they are insufficient for the BC-250's peak loads and have been reported to "cut out or even break" under gaming loads. 300W or more on the 12V rail is recommended for reliable operation (250W is the absolute minimum).

### Option 1: Mean Well LOP-300-12

**Specifications:**
- **Model:** Mean Well LOP-300-12
- **Output:** 12V @ 25A (300W) with 10.98 CFM of air over it, 15A (180W) without a fan ([data sheet](https://www.meanwell.com/Upload/PDF/LOP-300/LOP-300-SPEC.PDF))
- **Peak:** 37.5A for 3 seconds
- **Form Factor:** Open frame, 101.6 x 50.8 x 25.4mm
- **Pros:** High quality, medical-grade, reliable
- **Cons:** Requires custom mounting and wiring

**Features:**
- Over-current protection
- Over-voltage protection
- Thermal shutdown
- Medical-grade safety certification

!!!warning "It needs its own airflow"
    A BC-250 draws more than 180 W in heavy games, so the LOP-300-12 needs a fan blowing over it. Its CN101 connector gives 12 V at up to 0.5 A for that fan. Overload protection starts between 105% and 180% of the rated power.

!!!warning "Wiring Required"
    This PSU has bare terminals. You'll need to crimp your own PCIe 8-pin connector.

### Option 2: FlexATX PSU (500W)

**Specifications:**
- **Form Factor:** FlexATX (150mm x 81.5mm x 40.5mm)
- **Output:** 500W total. Some units give nearly all of it on 12V (FSP500-30AS: 40A), others less, so read the label
- **Pros:** Standard ATX connectors, compact, modular options available
- **Cons:** Fan can be loud

**Recommended Models:**
- FSP FSP500-30AS (popular, 500W)
- Metalfish 500W FlexATX (new, modular)
- Enhance ENP-7660B (high quality, 600W)

!!!success "Plug and Play"
    FlexATX PSUs have standard PCIe 8-pin connectors, making installation straightforward.

### Option 3: Standard ATX PSU

**Specifications:**
- **Form Factor:** ATX (150mm x 140mm x 86mm)
- **Output:** 400W+ recommended
- **Pros:** Widely available, reliable, standard connectors
- **Cons:** Large, overkill for BC-250

**Minimum Recommendations:**
- 400W+ total output
- 20A+ on 12V rail (240W+)
- 80 Plus Bronze or better efficiency

!!!info "Using Existing PSU"
    If you have a spare ATX PSU, it will work fine. Use a standard PCIe 8-pin cable.

### Option 4: Server PSU

**Specifications:**
- **Form Factor:** Various (1U, 2U)
- **Output:** 700W-1200W typical
- **Pros:** Very cheap secondhand, high power, efficient
- **Cons:** **Extremely loud**, requires modifications

**Typical Models:**
- HP DPS-800GB
- Delta DPS-750RB
- Bitmain APW3++ (220W idle!)

!!!danger "Not Recommended for Desktop Use"
    Server PSUs use high-speed (10,000+ RPM) fans that sound like jet engines. Only suitable for rack-mounted or garage installations.

!!!danger "LED PSUs Not Recommended"
    12V LED/Industrial power supplies are **NOT RECOMMENDED** for the BC-250. They have unreliable ripple current and quality varies too widely to be safe. The risk of instability or component damage is too high.

## PSU Safety and Requirements { #psu-requirements }

### Calculating Required Wattage

**Formula:**
```
Required Wattage = Max Power Draw * Safety Margin
Required Wattage = 235W * 1.2 = 282W
```

**Minimum:** 250W on 12V rail
**Recommended:** 300W or more on 12V rail (also gives overclocking headroom)

!!!tip "Check the 12V Rail"
    Many PSUs split 12V output across multiple rails. Ensure a single rail can provide at least 220W, or use a PSU with a single 12V rail.

### Connector Requirements

**J1000 - PCIe 8-pin (6+2 pin) Pinout:**

```
[ GND GND GND GND ]
[ GND 12V 12V 12V ]
```

| Pin | Function |
|-----|----------|
| 1-4 (bottom) | Ground, 12V, 12V, 12V |
| 5-8 (top) | Ground x4 |

This is the standard power connector and is perfectly suitable for powering the BC-250.

!!!warning "6-pin connectors"
    Use the 8-pin connector the board is designed for. Community advice on 6-pin connectors or adapters differs, and these docs have no power measurements that settle it, so a 6-pin connector is not recommended here. The board's measured draw is listed under [Measured Power Consumption](#measured-power-consumption).

**J2000 and J2001 - Alternative Power Connectors:**

These connectors are compatible with 8-pin Molex Micro-Fit connectors ([444280801](https://www.molex.com/en-us/products/part-detail/444280801)):

```
        J2000                J2001
   v                     v
[ LED1 12V 12V 12V ]  [ 12V 12V 12V PGD ]
[ LED2 GND GND GND ]  [ GND GND GND GND ]
```

What the `LED1`, `LED2` and `PGD` pins do is described under [Pinouts: J2000 and J2001](pinouts.md#j2000-and-j2001).

If powering the BC-250 from these connectors, use both J2000 and J2001 for redundancy.

### Cable Quality

- **Use 16 AWG minimum** wire for high current capacity (18 AWG has caused melted cables)
- **Avoid adapters** (SATA-to-PCIe, Molex-to-PCIe) - these are fire hazards
- **Check cable temperature** under load - warm cables indicate resistance issues
- **Crimp properly** if making custom cables - poor crimps create hot spots

!!!danger "Adapter Fire Hazard"
    SATA connectors are rated for 54W. Using SATA-to-PCIe adapters with a 220W board is a **fire risk**. Two Molex connectors (156W combined) are also insufficient.

## Power-On Control

### Method 1: Auto Power-On

The BC-250 starts automatically when 12V power is applied.

**Setup:**
1. Connect PSU to BC-250
2. Turn on PSU
3. Board powers on immediately

**Use Case:** Simple setups where PSU has an on/off switch

### Method 2: Power Button (Soldering Required)

The BC-250 does **NOT have a power button header**. To add an external power button, you must solder directly to the existing onboard power button.

**Setup:**
1. Identify the onboard power button on the rear of the board
2. Solder wires to both sides of the power button
3. Connect to external momentary switch
4. Short to turn on, short again for soft shutdown
5. Hold for 5+ seconds for hard power-off

**Use Case:** Advanced builds with custom case integration

!!!warning "Soldering Required"
    This modification requires soldering skills. There is no power button header on the BC-250.

### Method 3: ATX PSU Control

For ATX PSUs, the 24-pin connector includes a power-on signal.

**Permanent On (Jumper Method):**
1. Short pin 16 (green, PS_ON) to any ground pin (black)
2. PSU runs whenever plugged in

**Soft Power Control:**
1. Leave PS_ON pin unconnected
2. Use external switch connected to PSU PS_ON signal
3. Switch bridges PS_ON to ground when pressed

!!!info "Remote Power On"
    Some users have successfully implemented Wake-on-LAN for remote power control.

## Power Supply Issues and Troubleshooting

### Board Powers On But Won't Boot { #board-powers-on-but-wont-boot }

**Symptoms:**

- Fan spins and the LED lights up
- No display, no boot activity
- No BIOS access

**Checks:**

1. **8-pin power:** firmly seated, no bent pins, and the PSU rail provides 12V (test with a multimeter if possible). PSU sizing is covered in [PSU Safety and Requirements](#psu-requirements). A Dell 220W brick is not sufficient under load.
2. **CMOS battery:** make sure the battery is installed and fresh (CR2032).
3. **Short circuit:** inspect the board for metal debris, mounting standoffs touching traces, and bent capacitors touching the heatsink.
4. **NVMe SSD with Windows partitions:** an SSD that previously had Windows installed can stop the board from booting completely (no BIOS, no display, nothing), and it works fine without the SSD installed.

**Fix for the NVMe case:**

1. Remove the SSD from the BC-250.
2. Connect it to another computer via a USB adapter.
3. Wipe all partitions, especially the Windows EFI and recovery partitions.
4. Reinstall it in the BC-250.

```bash
# On another Linux system, wipe the drive:
sudo wipefs -a /dev/sdX  # Replace sdX with your SSD
# Or use GParted to delete all partitions
```

### System Crashes Under Load

**Symptoms:**
- System shuts off during gaming or benchmarks
- Random reboots
- PSU makes clicking sound before shutdown

**Cause:** PSU over-current protection triggered

**Solutions:**
1. **Verify PSU wattage** - must meet the [PSU requirements](#psu-requirements) (300W or more recommended, 250W minimum, on the 12V rail)
2. **Check cable connections** - loose connections create resistance
3. **Reduce GPU voltage** - lower max voltage in governor config
4. **Upgrade PSU** - use higher wattage unit

!!!warning "Insufficient PSU Power"
    A 180W PSU **will not work** for gaming. A 220W PSU is marginal and may trip protection during demanding workloads.

### PSU Fan Noise

**Symptoms:**
- PSU fan makes rattling or buzzing sound
- Fan speed fluctuates
- High-pitched coil whine

**Causes:**
- Cheap bearing (sleeve bearing)
- Coil whine from transformers
- Fan hitting PSU housing

**Solutions:**
1. **Replace PSU fan** - upgrade to quality fan (Noctua, Arctic)
2. **Accept the noise** - some PSUs are just noisy
3. **Upgrade PSU** - higher quality units are quieter

### Coil Whine

**Symptoms:**
- High-pitched whine from PSU
- Worse at idle or low load
- Varies with GPU frequency

**Cause:** Transformer coils vibrating at audible frequencies

**Solutions:**
1. **Apply load** - some PSUs only whine at low loads
2. **Damping material** - hot glue on transformer (risky!)
3. **Replace PSU** - no reliable fix for coil whine

### PSU Overheating

**Symptoms:**
- PSU shuts down after 10-30 minutes
- PSU fan runs at max speed
- PSU housing is very hot to touch

**Causes:**
- Inadequate PSU cooling
- PSU loaded beyond rating
- High ambient temperature

**Solutions:**
1. **Improve PSU airflow** - ensure PSU fan intake is clear
2. **Add case fan** - exhaust hot air from PSU area
3. **Reduce load** - lower GPU max frequency/voltage
4. **Upgrade PSU** - use higher wattage unit with better cooling

## Recommended PSU Summary

| Use Case | Recommended PSU |
|----------|-----------------|
| **Budget Build** | FlexATX 500W (secondhand) |
| **Compact Build** | FlexATX 500W |
| **Quality Build** | Mean Well LOP-300-12 |
| **Reuse Existing** | ATX 400W+ |
| **Multi-Board** | Server PSU + breakout |

## Community PCBs and Adapters

The BC-250 has no native ATX `PS_ON` circuitry, so wiring it to a standard ATX PSU normally needs a jumper or a button on the green wire. A few community projects have built proper adapters that turn the board on and off cleanly when the BC-250 itself signals it wants power.

### ATX soft-power adapters

| Project | Best for | Approach | Notes |
|---------|----------|----------|-------|
| [mosfetparty/bc250-psu-adapter](https://github.com/mosfetparty/bc250-psu-adapter) | Plug-and-play install | Drop-in PCB, FSP500-30AS variant (24-pin ATX variant in progress, DIY universal mini version available) | Sold assembled at [mosfet.party](https://mosfet.party/), [install video](https://youtube.com/shorts/l6obiqGzoOI) |
| [suapapa/rusty-bc250-atx](https://github.com/suapapa/rusty-bc250-atx) | DIY / firmware tinkerers | CH32V003 microcontroller + Rust firmware, optocoupler-isolated PS_ON + HOST_ON sense, debounced button with long-press force-off | KiCad sources + 3D-printed PCB prototype, [demo video](https://www.youtube.com/watch?v=EkOmVfLqIu4) |

Both solutions detect when the BC-250 signals `HOST_ON` and drive ATX `PS_ON` accordingly, which means the PSU only delivers power when the board actually wants it (not the rough "PSU always on, green wire jumpered" workaround you see in a lot of early builds).

### Power distribution

[Needleroozer/bc250-power-board](https://github.com/Needleroozer/bc250-power-board) ships power distribution PCBs for multi-board setups. Useful if you're feeding several BC-250s from a single server PSU and want clean 12 V splits to each board.

## See Also

- [Hardware Specifications](specifications.md)
- [Cooling Solutions](cooling.md)
- [GPU Governor Setup](../system/governor.md)
- [Troubleshooting Display Issues](../troubleshooting/display.md)
