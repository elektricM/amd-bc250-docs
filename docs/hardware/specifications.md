---
description: "AMD BC-250 specifications: cut-down PS5 APU (Cyan Skillfish) CPU, GPU, GDDR6 memory, power and board details."
---

# Hardware Specifications

Complete technical specifications for the AMD BC-250 board.

## APU Overview

The BC-250 features a cut-down PS5 APU (codenamed "Oberon" / "Cyan Skillfish"):

### CPU Specifications

- **Cores:** 6x Zen 2 cores active out of 8 — the two disabled cores are **not fused off** and can be re-enabled, see [8 Core CPU Unlock](../system/8core-unlock.md)
- **Base Clock:** ~3.5 GHz
- **Architecture:** Zen 2 microarchitecture
- **Instruction Set:** x86-64
- **Cache:** 8 MB L3 as two 4 MB slices, one per core complex (confirmed on one board, 2026-12)
- **FPU:** [Reduced FPU throughput](https://chipsandcheese.com/p/the-nerfed-fpu-in-ps5s-zen-2-cores) versus desktop Zen 2. The instruction set is complete, AVX2 included; the 256-bit datapath is halved

!!!info "CPU Performance"
    The CPU is intentionally cut down for mining purposes. While adequate for gaming and general computing, it's not the board's primary strength.

### GPU Specifications

- **Architecture:** RDNA 2 (same generation as RX 6000 series)
- **Compute Units:** 24 CUs (down from 36 CUs in the full PS5 APU). Up to 40 CU can be [unlocked](../system/40cu-unlock.md), board-dependent and only if stable
- **Codename:** Cyan Skillfish (gfx1013)
- **Base Frequency:** 1500 MHz (locked without governor)
- **Frequency range:** 1000-2000 MHz through the stock kernel's own interface. `cyan-skillfish-governor-smu` goes outside it without a kernel patch: one board ran at 350 and at 2200 MHz on an unpatched range. What is stable depends on the board, see [Governor](../system/governor.md#overclocking-with-governor)
- **Performance:** Comparable to RX 6600 / GTX 1660 Ti in gaming workloads

!!!success "GPU Features"
    - Hardware ray tracing support (RDNA 2 RT cores)
    - FSR (FidelityFX Super Resolution) compatible
    - Vulkan 1.4 support (1.4.328 with Mesa 25.3 or newer, see [Mesa versions](../linux/mesa.md#version-requirements))
    - No video encoding/decoding (VCN disabled)

### Memory Configuration

- **Total Memory:** 16GB GDDR6
- **Memory Type:** GDDR6 (PS5 specification)
- **Memory Speed:** 14 Gbps
- **Memory Bus:** 256-bit
- **Memory Bandwidth:** ~448 GB/s

!!!warning "Memory Split Required"
    The 16GB is shared between CPU and GPU. You must configure the split in BIOS:

    - **512MB (Dynamic):** Recommended for most users - GPU can access about 8.25GB by default, and up to about 14.4GiB with the `ttm.pages_limit` override (see [VRAM Configuration](../bios/vram.md#raising-the-dynamic-vram-limit))
    - **6GB GPU / 10GB CPU:** Best for AAA gaming if ZRAM conflicts occur
    - **8GB GPU / 8GB CPU:** Balanced split for compute workloads

[See VRAM Configuration Guide](../bios/vram.md) for detailed setup instructions.

## Physical Specifications

### Board Dimensions

- **Form Factor:** Custom mining board (non-standard)
- **Length:** 340mm / 310mm (depending on measurement method)
- **Width:** Approximately 115mm
- **PCB Thickness:** Standard
- **Weight:** ~400g (with heatsink)

### Connectors and Headers

#### Power Connectors

- **Main Power:** 1x PCIe 8-pin (6+2 pin)
- **Power Delivery:** Direct 12V input
- **Maximum Draw:** 220W TDP (measured up to 235W in extreme cases)

!!!danger "Power Requirements"
    Use a quality PSU with 300W or more on the 12V rail (250W absolute minimum). See [PSU requirements](power.md#psu-requirements). Poor quality power supplies can cause instability and system crashes.

#### Display Output

- **DisplayPort:** 1x full-size DisplayPort 1.4
- **Resolution Support:** Up to 4K @120Hz
- **Audio:** Audio over DisplayPort (compatibility varies)
- **HDMI:** None (requires DP to HDMI adapter)

#### Storage

- **M.2 Slot:** 1x M.2 2280 slot (PCIe 2.0 x2 or SATA III)
- **Speed:** ~1 GB/s maximum (NVMe) or ~550 MB/s (SATA)
- **USB:** 2x USB 3.0 + 2x USB 2.0 (4 ports total)
- **Ethernet:** 1x Gigabit Ethernet (Realtek RTL8111H)

#### Fan Headers

- **Primary Fan:** 1x 4-pin PWM header (J1)
- **More Fans:** J4003 carries the PWM and speed signals for five fans, without 12V (see [Pinouts](pinouts.md#j4003-multi-fan-header))
- **Voltage:** 12V on J1 only. Its current limit is not published, see [what each header can supply](pinouts.md#header-limits)
- **Control:** PWM (Pulse Width Modulation)

!!!tip "Fan Control"
    For **read-only** sensor monitoring: use the `nct6683` kernel module (with `force=true`).
    For **read+write PWM fan control**: use the `nct6687` module ([Fred78290/nct6687d](https://github.com/Fred78290/nct6687d)) with `force=true`. The in-kernel `nct6683` driver cannot write PWM values up to Linux 7.4; [Linux 7.5 adds it](../system/sensors.md#fan-control-in-the-kernel).

#### Other Headers

- **Power Button:** Onboard button only (no header - soldering required for external switch)
- **Debug Header:** AMD HDT+ 20-pin debug connector (J2 footprint, unpopulated, 1.27mm pitch)
- **SPI Flash:** Header for BIOS flashing
- **Super I/O:** NCT6686D chip for sensors and fan control (sensor module: `nct6683`, PWM control module: `nct6687`, see [Sensors](../system/sensors.md#superio-driver-setup) for `force=true`)

## Heatsink and Cooling

### Stock Heatsink

- **Type:** Passive aluminum fin stack
- **Fin Count:** High-density vertical fins
- **Orientation:** Fins run front-to-back
- **Mounting:** Screwed directly to PCB
- **Base:** Direct contact with APU die

!!!warning "Stock Cooling Inadequate"
    The stock heatsink is designed for passive or low-airflow rack cooling. For desktop gaming use, active cooling is **required**.

### Thermal Interface

- **APU Thermal Compound:** May be dried out on used boards
- **Memory Thermal Pads:** On underside of board
- **Recommended Refresh:** Replace thermal paste and pads for optimal performance

[See Cooling Guide](cooling.md) for recommended solutions.

## Power Consumption

### Measured Power Draw

| State | Power Consumption |
|-------|-------------------|
| Idle (no governor) | 85-105W |
| Idle (with governor) | 65-85W |
| Desktop use | 70-90W |
| Light gaming | 120-150W |
| AAA gaming | 160-200W |
| Maximum (Cyberpunk RT) | 235W |

!!!info "Power Optimization"
    Installing the GPU governor can save 20-30W at idle by reducing GPU frequency to 1000 MHz.

### Power Efficiency

- **Efficiency:** Moderate (mining-optimized, not efficiency-optimized)
- **Idle Power:** Higher than typical desktop due to GDDR6 memory
- **Comparison:** Less efficient than modern desktop components but acceptable for the performance level

## Limitations and Notes

### Known Hardware Limitations

#### No Video Encode/Decode

- **VCN (Video Core Next):** Firmware blocked by Sony — hardware exists but cannot be used
- **Hardware Encoding:** Not available
- **Hardware Decoding:** Not available
- **Software Fallback:** CPU decoding works but is power-hungry

!!!failure "No VCN Support"
    Hardware video encode/decode will not work because the required VCN firmware is missing. This is unlikely to change any time soon, as Sony are the ones blocking its release. Software decoding via CPU is the only option.

#### IOMMU Issues

- **IOMMU:** keep it **disabled** in the BIOS. There is no picture when the IOMMU translates the GPU's memory accesses
- **Impact:** Causes display failures, black screens, and system crashes
- **Virtualization:** GPU passthrough not possible
- **Linux 7.4 and newer:** the kernel leaves the GPU out of the translation by itself, see [IOMMU conflicts](../troubleshooting/boot.md#iommu-conflicts). You still do not need the IOMMU for games or desktop use

#### Memory Architecture

- **Unified Memory:** CPU and GPU share the same 16GB pool
- **Dynamic Allocation:** Can cause issues with some games
- **Static Split:** More reliable but less flexible

### Unsupported Features

- **Windows:** not supported here, these docs cover Linux only
- **Secure Boot:** Not in the stock BIOS. Two modded P3.00 builds add it, see [BIOS builds with TPM 2.0](../bios/flashing.md#bios-tpm)
- **TPM:** Not available with the stock BIOS. The same two builds turn on the TPM 2.0 inside the APU
- **Thunderbolt:** Not available

## Comparison to Similar Hardware

### vs. PlayStation 5

| Feature | BC-250 | PlayStation 5 |
|---------|--------|---------------|
| CPU Cores | 6 cores (8 [unlockable](../system/8core-unlock.md)) | 8 cores |
| CPU Clock | ~3.5 GHz fixed | Up to 3.5 GHz (variable) |
| GPU CUs | 24 CUs (up to 40 CU, [unlock](../system/40cu-unlock.md) is board-dependent / if stable) | 36 CUs |
| GPU Clock | 2000 MHz (stock kernel limit, higher with the SMU governor) | 2230 MHz (variable) |
| Memory | 16GB GDDR6 | 16GB GDDR6 |
| VCN | Disabled | Enabled |
| Form Factor | Mining board | Console |

### vs. Desktop GPUs

**Approximate Performance Equivalents:**

- **Rasterization:** Between RX 6600 and RX 6600 XT
- **Ray Tracing:** Similar to RX 6600 (entry-level RT performance)
- **Compute:** Similar to RX 6600 (RDNA 2 architecture)
- **Memory:** 16GB total (configurable split) vs 8GB dedicated VRAM

!!!success "Gaming Performance"
    For 1080p gaming, the BC-250 performs reasonably, achieving 60+ FPS in most modern games at high settings.

## Verification Commands

Check your hardware specifications with these commands:

```bash
# Check CPU information
lscpu | grep -E "Model name|CPU\(s\)|Thread|Core|L3"

# Check GPU information
lspci | grep VGA
vulkaninfo | grep deviceName

# Check memory information
free -h
vulkaninfo | grep -i memory

# Check Mesa version
glxinfo | grep "OpenGL version"

# Check kernel version
uname -r

# Check sensors
sensors
```

## See Also

- [Power Requirements](power.md)
- [Cooling Solutions](cooling.md)
- [Display Connectivity](display.md)
- [BIOS Configuration](../bios/flashing.md)
