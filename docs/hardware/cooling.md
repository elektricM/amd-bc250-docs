# Cooling Solutions

The BC-250 requires active cooling for gaming and desktop use. This guide covers tested cooling solutions and best practices.

## Stock Heatsink Limitations

### Stock Configuration

- **Type:** Passive aluminum fin stack heatsink
- **Fin Orientation:** Vertical, front-to-back
- **Design Purpose:** Rack-mounted passive or low-airflow cooling
- **Desktop Use:** Inadequate without active airflow
- **Variants:** Several heatsink variants exist (including 8-row and 9-row fins). Quick ID: a QR code next to the PCIe 8-pin connector indicates the 9-row variant. The variant with fewer, thicker-gauge aluminum fins may cool slightly better stock.

!!!warning "Active Cooling Required"
    The stock heatsink is designed for rack airflow, not desktop use. Add a fan for gaming workloads.

!!!info "Backplate VRAM Cooling Recommended"
    The BC-250 has VRAM chips on the backplate with no temperature sensor. Ensuring airflow over the backplate is recommended, especially for sustained gaming. Pixel artifacts during gaming can indicate VRAM overheating. Many community builds work fine with basic case airflow over the backplate — a dedicated backplate fan is ideal but not strictly required if your case has decent airflow.

## Temperature Targets

### Safe Operating Temperatures

| Component | Idle | Light Load | Gaming | Maximum |
|-----------|------|------------|--------|---------|
| GPU/APU Edge | 40-50°C | 50-60°C | 65-80°C | 90°C |
| CPU (Tctl) | 45-55°C | 55-65°C | 70-85°C | 95°C |
| Memory (underside) | 40-55°C | 50-65°C | 55-70°C | 80°C |

!!!success "Ideal Gaming Temps"
    Aim for GPU temperatures of 70-80°C during gaming for optimal performance and longevity.

!!!warning "Thermal Throttling"
    Above 85°C GPU temperature, the system may throttle performance. Above 90°C, instability and crashes can occur.

## Sustained Load Reality

The temperature targets above are for normal gaming, where load comes in bursts. Sustained compute (looped `llama-bench`, long stable-diffusion runs, anything that pegs the GPU for tens of minutes) is a different regime, especially after enabling the [40 CU unlock](../system/40cu-unlock.md).

Measured on a BC-250 with the stock heatsink and dual Arctic P12 Max in push-pull, 10-minute sustained `llama-bench` at 40 CU / 2 GHz:

| Metric | Average | Peak |
|--------|---------|------|
| GPU edge | 89.6 °C | 107 °C |
| Package power | 136 W | 223 W |
| CPU | 96.7 °C | 100 °C (TJmax) |
| VRM MOSFETs | 57 °C | 58.5 °C |
| Fan speed | ~2950 RPM | 2977 RPM (ceiling) |

Sustained throughput drops ~10% over the run as the package throttles. Stock heatsink plus dual P12 Max is **not enough headroom for sustained 40 CU at 2 GHz**. VRMs are nowhere near their limit; the bottleneck is the heatsink shedding the heat. Two practical options:

- Cap the governor at 1500 MHz (see [GPU Governor](../system/governor.md)). The 40 CU unlock still gives ~1.5x compute scaling at this frequency, with temps holding around 83 °C, which the dual P12 Max can sustain indefinitely.
- Upgrade cooling. The stock heatsink is the limiter, not the fans. Bigger fin area, better paste, and case airflow over the backplate all help.

For 24 CU stock at gaming workloads the dual P12 Max is comfortable. The thermal reality only bites under sustained full-CU compute load.

## Recommended Cooling Solutions

### Option 1: Arctic P12 Max / P12 Pro (Most Popular)

**Specifications:**
- **Model:** Arctic P12 Max or P12 Pro
- **Size:** 120mm x 25mm
- **Speed:** Up to 3300 RPM (Max), 2100 RPM (Pro)
- **Static Pressure:** 4.35 mm H2O (Max), 6.9 mm H2O (Pro)
- **Airflow:** 73.3 CFM (Max), 68.9 CFM (Pro)
- **Noise:** 52.5 dB(A) at max (Max), 37.8 dB(A) at max (Pro)

**Performance:**
- GPU temps: 65-75°C during gaming
- Excellent static pressure for fin arrays
- Good price/performance ratio

**Setup:**
- Mount directly over heatsink fins
- Use 3D printed shroud or zip ties
- Connect to PWM header for speed control

!!!tip "Community Favorite"
    Both Arctic P12 Max and P12 Pro are highly recommended by the community due to excellent static pressure at a low price. The P12 Pro is more readily available in most regions.

### Option 2: Arctic P14 PWM

**Specifications:**
- **Model:** Arctic P14 PWM
- **Size:** 140mm x 25mm
- **Speed:** Up to 1700 RPM
- **Static Pressure:** 2.40 mm H2O
- **Airflow:** 72.8 CFM
- **Noise:** 38 dB(A) at max

**Performance:**
- GPU temps: 70-80°C during gaming
- Quieter than P12 Max
- Requires larger mounting solution

**Setup:**
- Mount with adapter or custom shroud
- Covers more heatsink area than 120mm
- Better for low-noise builds

### Option 3: Noctua NF-A12x25

**Specifications:**
- **Model:** Noctua NF-A12x25 PWM
- **Size:** 120mm x 25mm
- **Speed:** Up to 2000 RPM
- **Static Pressure:** 2.34 mm H2O
- **Airflow:** 60.1 CFM
- **Noise:** 22.6 dB(A) at max

**Performance:**
- GPU temps: 70-85°C during gaming
- Exceptional build quality
- Very quiet operation
- Lower static pressure than Arctic P12 Max

**Setup:**
- Mount directly over heatsink
- Best for quiet builds
- May need higher fan speed than Arctic

!!!info "Premium Choice"
    Noctua fans are higher quality and quieter but cost 2-3x more than Arctic fans. Performance is similar with Arctic P12 Max.

### Option 4: Dual Fan Setup

**Configuration:**
- **Primary Fan:** 120mm over center of heatsink (main GPU/APU cooling)
- **Secondary Fan:** 80-120mm for backplate VRAM cooling

**Benefits:**
- Lower primary fan speeds = quieter
- Better backplate VRAM cooling
- Improved overall system cooling

**Recommended Combinations:**
- 2x Arctic P12 Max (one front, one rear)
- Arctic P14 + Arctic P12
- Noctua NF-A12x25 + 80mm rear fan

**Wiring:**
- Use fan splitter cable for single PWM control
- Or connect second fan to J4003 header

!!!tip "Best Practice"
    Dual fan setups give the best thermal results. Recommended for heavy gaming or overclocking.

### Option 5: Tower Cooler Conversion

Some users have successfully mounted AM4 tower coolers:

**Compatible Coolers:**
- Thermalright Peerless Assassin
- Various AM4/AM5 coolers with custom mounting

**Pros:**
- Excellent cooling performance
- Quiet operation
- Uses existing hardware

**Cons:**
- Requires custom mounting solution
- May block M.2 slot or other components
- More complex installation

!!!warning "Advanced Modification"
    Tower cooler conversions require fabricating custom mounting brackets. Not recommended for beginners.

## Backplate VRAM Cooling Solutions

The VRAM chips on the backplate benefit from active cooling, especially under sustained load. If you see pixel artifacts during gaming, VRAM temps may be the cause.

### Recommended Methods

**1. Thermal Pads on VRAM (Recommended):**
- Apply 2mm thermal pads directly on backplate VRAM chips
- Preferred over thermal adhesive (better conductivity, removable)
- Attach aluminum heatsink or plate if available
- Works well when combined with rear airflow

**2. Rear Case Airflow:**
- Install or open case vents behind backplate
- Use positive case pressure to force air over VRAM
- Position intake fans to direct airflow across backplate
- Ensure no obstructions blocking backplate area

**3. Secondary Fan (Most Effective):**
- Mount 80mm fan with spacers positioned to blow directly over backplate
- Fan can be mounted inside case pointed at backplate
- Ideal: 80mm fan at 50-100% speed continuously
- Can use J4003 header or fan splitter

!!!success "Best Practice"
    Combine thermal pads + rear airflow for optimal backplate temperatures. At minimum, ensure active airflow over the backplate surface.

!!!warning "Conductive Materials Caution"
    When working with backplate cooling, avoid conductive thermal paste or pads that could short components. Use only non-conductive materials rated for electronics.

## Heatsink Modifications

### Fin Straightening

The stock heatsink often has bent fins that impede airflow. Carefully straightening bent fins can improve airflow.

**Process:**
- Work systematically through fin stack
- Be gentle - aluminum is very soft and bends easily
- Avoid forcing fins apart with tools

**Benefit:** 5-10°C temperature improvement if many fins are bent

### Fin Removal (Optional)

Some users remove center fins to improve fan contact with the heatsink.

!!!danger "High Risk Modification"
    Fin removal is **IRREVERSIBLE** and can damage your board if done incorrectly. Only attempt if absolutely necessary.

**Recommended Method:**
- **Manual removal by pulling/tearing:** Fins can be cleanly pulled apart by hand
- **MUST remove heatsink from board first** - never modify while attached!
- Work slowly and carefully to avoid bending adjacent fins

**NOT Recommended:**
- Dremel cutting (creates dangerous metal shavings)
- Hacksaw cutting (imprecise, messy)
- Any method that creates metal debris near the board

**Alternative:** Use a 3D printed fan shroud instead - no heatsink modification needed.

**Temperature Impact:** 10-15°C improvement, but similar gains possible with proper fan shroud

### Thermal Paste Replacement

The thermal paste on used BC-250 boards is often dried out.

**Recommended Thermal Paste:**
- Arctic MX-4 (good value)
- Arctic MX-6 (newer formula)
- Thermal Grizzly Kryonaut (premium)
- Noctua NT-H1 (reliable)
- Thermalright TFX (budget option)

**Application Method:**
1. Remove heatsink (4 screws)
2. Clean old paste with isopropyl alcohol
3. Apply small dot (pea-sized) of new paste to APU die
4. Remount heatsink with even pressure
5. Tighten screws in X pattern

!!!warning "Keep the pad height the same"
    Taking the heatsink off also disturbs the pads (and on some boards thermal putty) between it and the board. Replace them with the same thickness you took off: a thicker pad holds the heatsink off the die, and the APU can then overheat and shut the board off shortly after power-on. See [Overheating Auto-Shutoff](../troubleshooting/stability.md#overheating-auto-shutoff).

**Temperature Impact:** 5-10°C improvement if old paste was dried

!!!tip "Use Quality Paste"
    Avoid cheap thermal paste. Quality paste lasts years. PTM7950 phase-change material is also popular.

### Memory Thermal Pad Replacement

All the GDDR6 sits on the underside of the board, opposite the APU. That side has no fixed heatsink and can run hot under sustained load.

**Symptoms of hot memory:**
- System crashes during extended gaming
- Instability after 30-60 minutes
- Pixel artifacts

**Solution:**
1. Remove board from case
2. Remove old thermal pads (if present)
3. Apply new **2mm** thermal pads on the underside memory chips (verify the gap on your board first)
4. Attach aluminum plate or heatsink to underside
5. Optional: Add fan for active cooling

**Thermal Pad Recommendations:**
- Thermalright Odyssey (high performance)
- Arctic Thermal Pad (good value)
- Gelid GP-Ultimate (premium)

## Fan Mounting Options

### Option 1: 3D Printed Shroud

Many community-designed fan shrouds are available on Printables:

**Popular Designs (GitHub):**
- [BC-250 Sleeve Adapter](https://github.com/onemorecap/bc-250-sleeve-adapter) - 120mm fan adapter for desktop use
- [BC-250 Shell Case](https://github.com/onemorecap/bc-250-shell-case) - Full enclosure design
- [BC-250 Custom Case](https://github.com/isaacalvex/BC-250-Custom-Case) - Alternative case design
- [BC250 Case by Jardon](https://github.com/jardon/bc250-case) - Compact case design

**Search for more on Printables:**
- [Search "BC-250" on Printables](https://www.printables.com/search/models?q=BC-250) - Community uploads new designs regularly

**Advantages:**
- Custom fit for board
- Integrated mounting for fans
- Can include case design
- No modification to heatsink needed

**Printing Requirements:**
- PLA or PETG filament
- 0.2mm layer height
- 20-30% infill

### Option 2: Direct Fan Mount

Mount fan directly using zip ties.

**Zip Tie Method:**
1. Position fan over heatsink center
2. Thread zip ties through fan mounting holes
3. Loop around heatsink fins or board mounting points
4. Tighten evenly
5. Trim excess zip tie length

!!!warning "Do Not Screw Into Heatsink"
    Do not drill holes in the heatsink fins to screw fans directly. The aluminum is soft and the fins are thin - this can damage the heatsink and reduce cooling efficiency. Use zip ties or a 3D printed shroud instead.

### Option 3: Cardboard/Foam Shroud

Quick DIY solution using cardboard or foam board.

**Materials:**
- Cardboard or foam core board
- Hot glue or duct tape
- Box cutter

**Process:**
1. Cut cardboard to create air duct from fan to heatsink
2. Glue/tape to create shroud around fan and heatsink
3. Ensure no air gaps
4. Mount fan to shroud

**Pros:** Free, fast, adjustable
**Cons:** Not durable, not aesthetically pleasing

## Fan Control

Fan control has its own page: [Fan Control](../system/fan-control.md). In short:

- PWM write access needs the out-of-tree `nct6687` driver (the in-kernel `nct6683` is read-only). Setup is in [Sensors & Monitoring](../system/sensors.md#option-b-full-pwm-fan-control-nct6687-recommended).
- The main fan on CPU_FAN1 (J1) is `pwm2` / `fan2_input`; J4003 carries the other four channels.
- The BIOS has three modes (Default, Full Speed, Customize). Default runs the board hot, Full Speed is the safe choice.
- For a GUI with fan curves use [CoolerControl](../system/sensors.md#coolercontrol); for a lightweight curve see the [bc250fc toolkit](../system/fan-control.md#the-bc250fc-toolkit).
- Manual PWM values do not survive a reboot.

## Cooling Solutions by Budget

| Budget | Solution | Expected Temps |
|--------|----------|----------------|
| **Minimal** | Single Arctic P12, zip tie mount, cardboard shroud | 75-85°C |
| **Budget** | Arctic P12 Max, 3D printed shroud, new thermal paste | 70-80°C |
| **Standard** | Dual Arctic P12, custom shroud, thermal paste + pads | 65-75°C |
| **Premium** | Noctua fans, aluminum case, PTM7950, RAM cooling | 60-70°C |
| **Enthusiast** | Tower cooler conversion, custom water cooling | 55-65°C |

## Cooling for Different Use Cases

### Gaming Build
- **Requirement:** 70-80°C sustained
- **Solution:** Arctic P12 Max or P14, BIOS full speed or custom curve

### Silent Build
- **Requirement:** <30 dB(A) noise
- **Solution:** Noctua NF-A12x25, custom fan curve (max 60%)
- **Trade-off:** Higher temps (75-85°C)

### Compact Build
- **Requirement:** Small form factor
- **Solution:** Single 120mm fan, integrated case design
- **Challenge:** Less cooling headroom

### LLM/Compute Build
- **Requirement:** 24/7 operation, reliability
- **Solution:** Dual 120mm fans, full speed, focus on dust filtering
- **Note:** Longevity over noise

## Troubleshooting Cooling Issues

### High Temps (>85°C) During Gaming { #high-temps-85c-during-gaming }

**Symptoms:**
- Performance starts good, then degrades after 5-15 minutes
- GPU frequency drops under sustained load (thermal throttling)
- Temperatures above 85-90°C

**Causes:**
- Insufficient fan speed
- Poor fan placement
- Dried thermal paste
- Blocked airflow
- High ambient temperature

**Solutions:**
1. Increase fan speed to 80-100%
2. Check fan is positioned over heatsink center
3. Replace thermal paste
4. Remove case panels for testing
5. Ensure room temperature <25°C
6. Undervolt the GPU if throttling persists (example: 2000MHz at 940mV instead of 1000mV), then test stability with benchmarks and update the governor config if stable:

```bash
echo vc 0 2000 940 > /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
echo c > /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
```

Recommended fans (Arctic P12 Max, Noctua NF-A12x25, Arctic P14 PWM) are compared in [Recommended Cooling Solutions](#recommended-cooling-solutions).

### System Crashes After 30 Minutes

**Symptoms:**
- Stable initially, crashes later
- Crashes during demanding games

**Likely Cause:** Memory overheating

**Solutions:**
1. Add thermal pads to memory chips (underside)
2. Add secondary fan for RAM cooling
3. Reduce VRAM allocation (4GB -> 512MB)
4. Improve case airflow

### Fan Not Spinning

**Causes:**
- Fan not connected
- Wrong header (use J1 or J4003)
- Fan header disabled in BIOS
- Faulty fan

**Solutions:**
1. Check fan connector is firmly seated
2. Verify fan works on another system
3. Check BIOS fan settings
4. Test with another fan

### Fan Speed Fluctuations

**Causes:**
- Aggressive fan curve
- Temperature sensor fluctuations
- Insufficient power

**Solutions:**
1. Use smoother fan curve (longer intervals)
2. Enable hysteresis in fan curve
3. Check PSU can deliver power

## See Also

- [Hardware Specifications](specifications.md)
- [Power Requirements](power.md)
- [System Configuration](../system/governor.md)
- [Troubleshooting Guide](../troubleshooting/display.md)
