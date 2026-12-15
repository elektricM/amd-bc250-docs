# BIOS Overclocking Guide

Overclocking the BC-250 GPU beyond the default 1500 MHz lock.

## Quick Start

**Most users only need to install a governor.** The governor unlocks the GPU from its 1500 MHz lock and enables dynamic frequency scaling up to 2000-2230 MHz.

1. **Install a governor** → [Governor Setup](../system/governor.md)
2. **Tune voltage/frequency** in governor config (see below)
3. **Only patch kernel if needed** — Bazzite is pre-patched, SMU governor bypasses patches entirely

### Requirements

- **GPU Governor** — required for frequency scaling (see [Governor Setup](../system/governor.md))
- **Active cooling** — high static pressure fan (Arctic P12 Max or equivalent)
- **PSU**: 300W or more on the 12V rail recommended, 250W absolute minimum (see [PSU requirements](../hardware/power.md#psu-requirements))

### What Can Be Overclocked

- **GPU Frequency:** 1500 MHz (locked) → 2000-2230 MHz (with governor)
- **GPU Voltage:** 700-1129 mV (stock kernel OD_RANGE)
- **Memory:** Adjustable via community Mem Timing Utility (advanced — incorrect settings will crash the system)

---

## GPU Frequency Range Kernel Patch

The kernel patch extends the GPU frequency range from 1000-2000 MHz to 350-2230 MHz.

**Created by:** ViRazY ([GitHub](https://github.com/Vinjul1704))

!!!success "Most Users Don't Need to Manually Patch"
    - **Bazzite/PikaOS:** Kernel already includes this patch.
    - **Any distro:** The [`cyan-skillfish-governor-smu`](https://github.com/filippor/cyan-skillfish-governor/tree/smu) bypasses the need for kernel patches entirely via SMU firmware calls.
    - Manual patching is only needed for non-Bazzite users who want to use the TT governor or manual sysfs overclocking with extended frequency range.

### What the Patch Does

- **Default range:** 1000-2000 MHz → **Patched range:** 350-2230 MHz
- **Voltage range:** 700-1129 mV (unchanged by standard patch)
- Allows idle downclocking to 350 MHz for lower power draw (needs a custom governor config; the shipped default minimum is 1000 MHz, see [Governor](../system/governor.md#cyan-skillfish-governor-smu-config))
- Extended voltage patch (600-1300 mV) exists but is NOT recommended

#### Pre-Patched Distributions (Easiest)

1. **Bazzite** - Kernel pre-patched, no compilation needed
   - Download: [Bazzite Kernel Releases](https://github.com/bazzite-org/kernel-bazzite/releases)

2. **Arch Linux (AUR packages)**
   - `linux-bazzite-bin` - Bazzite kernel for Arch
   - `linux-lts-amd-bc250-headers` - BC-250 LTS kernel

3. **PikaOS** - Includes GPU frequency patch by default

#### Manual Download

The patch file is available in the BC-250 Discord server:
- **Forum thread:** `bc250-resources` → "Increased GPU frequency range kernel patch"
- **File:** `linux-6.12-bc250-freq.mypatch` (639 bytes)

### Manual Application

#### Method 1: Linux-TKG (Recommended)

```bash
# Clone linux-tkg repository
git clone https://github.com/Frogging-Family/linux-tkg.git
cd linux-tkg

# Create userpatches folder
mkdir linux612-tkg-userpatches

# Download and place patch
# (Get linux-6.12-bc250-freq.mypatch from Discord)
mv linux-6.12-bc250-freq.mypatch linux612-tkg-userpatches/

# Compile kernel
# Follow linux-tkg instructions
# Press Y when asked to apply userpatches
```

**Benefits:**
- Automatic patch application
- Gaming-optimized tweaks included
- Well-tested compilation process

#### Method 2: AMDGPU Module Only (Fast Method)

Instead of 3-hour full kernel build, compile just the amdgpu module in 3 minutes:

**Trade-off:** Loads an out-of-tree module (taints kernel)

**Process:**
1. Download kernel source matching your running kernel
2. Apply patch to cyan_skillfish driver files
3. Build only amdgpu module
4. Load patched module

**Note:** The patch modifies only 3 values in the cyan_skillfish file.

#### Method 3: Distribution-Specific

**Fedora:**
```bash
# Follow Fedora's kernel patching guide
# Or install Bazzite kernel RPMs directly
```

**Arch Linux:**
```bash
# Use AUR packages (recommended)
yay -S linux-bazzite-bin
# Or linux-lts-amd-bc250-headers

# Or apply patch to PKGBUILD for custom builds
```

### Verifying the Patch

Check if patch is applied:

```bash
cat /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
```

Expected output should show frequency range **350-2230 MHz**.

### Troubleshooting: GPU Locked at 1500 MHz

If GPU remains at 1500 MHz after installing patched kernel:

1. **Verify patch applied:**
   - Try setting frequencies in unpatched range (1000-2000 MHz) via governor
   - If works: Patch NOT applied, rebuild kernel
   - If doesn't work: Governor issue, not patch

2. **Update governor configuration:**
   ```bash
   # For cyan-skillfish-governor-smu:
   sudo nano /etc/cyan-skillfish-governor-smu/config.toml
   # Update safe-points to include extended range frequencies

   sudo systemctl restart cyan-skillfish-governor-smu
   ```

### Recommended Settings

**Maximum Performance:**
```yaml
frequency:
  min: 1000
  max: 2230
voltage:
  min: 700
  max: 1060    # Adjust based on stability (1000-1060 typical)
```

**Balanced Profile:**
```yaml
frequency:
  min: 1000
  max: 2000
voltage:
  min: 700
  max: 1000
```

**Low Power Profile:**
```yaml
frequency:
  min: 350     # Deep idle (custom config, not the shipped default)
  max: 2000
voltage:
  min: 700     # Don't go below 700 mV
  max: 1000
```

### Compatibility

**Kernel Versions:**
- **Tested:** 6.12 (original), 6.15, 6.16.x
- **Expected:** Works on newer kernels (driver-level patch)

**Distribution Support:**

| Distribution | Status | Method |
|--------------|--------|--------|
| Bazzite | ✅ Pre-patched | Use stock kernel |
| Arch (AUR) | ✅ Pre-patched | Install from AUR |
| PikaOS | ✅ Pre-patched | Use stock kernel |
| Fedora | ⚠️ Manual | linux-tkg or Bazzite RPM |
| CachyOS | ⚠️ Manual | May be included in future |
| Manjaro | ⚠️ Manual | No pre-built packages |
| Debian | ⚠️ Manual | Patch kernel source |

### Warnings

!!!danger "Cooling Required at 2230 MHz"
    2230 MHz @ 1050 mV generates significantly more heat than stock. Ensure high static pressure cooling (Arctic P12 Max or Noctua NF-A12x25). Temperature monitoring essential.

!!!warning "Silicon Lottery"
    Not all chips stable at 2000 MHz @ 1000 mV. Voltage requirements for 2230 MHz vary (1000-1060 mV typical). Test stability incrementally.

!!!warning "PSU Requirements"
    Maximum power draw can exceed 320W with full GPU load (Furmark). Ensure adequate PSU capacity. Games typically draw 220-250W max.

!!!danger "Minimum Voltage: 700mV"
    Setting minimum voltage below 700mV locks the GPU to 1500MHz. Always keep min voltage ≥700mV.

**Do NOT:**
- Use extended voltage patch (600-1300 mV) - unnecessary and risky
- Go below 700 mV (locks GPU to 1500MHz, defeats the purpose of overclocking)
- Exceed 1129 mV without careful testing (hardware degradation risk)
- Use Smokeless_UMAF — may cause permanent damage to the board

---

## CPU Overclocking & Undervolting (SMU Tool)

A community-developed SMU (System Management Unit) tool enables CPU overclocking and undervolting on the BC-250.

**Repository:** [bc250-collective/bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc)
**Created by:** mrfrakes and dantistnfs (via SMU reverse engineering); the repository's commits are by [@mrfrakes](https://github.com/mrfrakes) and [@shinf1x](https://github.com/shinf1x)

### What It Does

- Overclock all CPU cores, 6 or 8 after the [8-core unlock](../system/8core-unlock.md) (up to 4 GHz @ 1275 mV reported)
- Undervolt the CPU for lower power and temperatures
- Detect viable overclock for your specific board
- Apply overclock automatically on startup (systemd only)

### Requirements

- **Cooling:** Good active cooling is essential — CPU overclocking adds significant heat on top of GPU load
- **PSU:** Ensure adequate headroom (300W+ recommended when combined with GPU overclock)
- **Testing:** Use incremental steps and stress test thoroughly
- **`stress`:** install it from your distribution's packages first. `bc250-detect` runs `stress --cpu 12` as its load and fails with `No such file or directory: 'stress'` without it; `stress-ng` does not replace it ([bc250_smu_oc#2](https://github.com/bc250-collective/bc250_smu_oc/issues/2))

!!!danger "The tool's own warnings"
    The README warns that raising the CPU frequency without undervolting leads to uncapped Vid scaling, and its author, @mrfrakes, reports permanently bricking one BC-250 that way. It says core voltage (Vid) must never exceed 1.325 V and advises staying below 1300 mV.

### Running It

```bash
git clone https://github.com/bc250-collective/bc250_smu_oc.git
cd bc250_smu_oc
pipx install .                                   # or pip install ., depending on your distro

sudo systemctl stop cyan-skillfish-governor-smu  # see the warning below
bc250-detect --frequency 4000 --vid 1275 --keep  # writes overclock.conf in the current directory
sudo systemctl start cyan-skillfish-governor-smu
```

`bc250-detect` steps the clock up from 3500 MHz under load, undervolts as needed to keep the measured Vid under `--vid`, and saves the last passing step. Without `--keep` it restores stock settings on exit. If the board crashes during detection, the README says to retry with `--vid 1300`, then lower the target frequency.

`bc250-apply` does nothing, silently, unless it gets `--apply` or `--install`: `bc250-apply overclock.conf` on its own changes nothing ([bc250_smu_oc#4](https://github.com/bc250-collective/bc250_smu_oc/issues/4)). `--apply` applies the file now. `--install` copies it to `/etc/bc250-smu-oc.conf` and writes a systemd unit that applies it at boot, which you then enable with `sudo systemctl enable bc250-smu-oc`. `--uninstall` deletes both files but does not disable the unit, so disable it first.

On OpenRC (Alpine, Artix, Gentoo) there is no unit: put an executable script ending in `.start` in `/etc/local.d/` that runs `bc250-apply --apply` on your config by its full path (`command -v bc250-apply` shows it; `pipx` and `pip --user` put it in your `~/.local/bin`, which is not on root's `PATH` at boot), and enable the `local` service with `rc-update add local default`.

The tools refuse values outside the limits in `bc250_limits.py`: 3500-4500 MHz, a `--vid` of 950-1325 mV, a temperature limit of 0-100 °C, and a Vid curve scale of −50 to 0, so the curve can only be lowered.

!!!danger "Stop the GPU governor before bc250-detect or a manual bc250-apply"
    `cyan-skillfish-governor-smu` reaches the SMU through the same `0xB8`/`0xBC` index/data pair on `00:00.0` as these tools. Each program locks single register accesses, not an address/value pair and not a whole mailbox exchange, so the governor can land in the middle of the tool's message and one of them reads or writes the wrong SMN address ([bc250_smu_oc#8](https://github.com/bc250-collective/bc250_smu_oc/issues/8)). The [8-core unlock](../system/8core-unlock.md) page gives the same warning for its mailbox. Stop the service, run the tool, start it again.

!!!note "Temperature limits: the last one written wins"
    `bc250-detect` and `bc250-apply` set both the CPU and the GPU temperature limit (90 °C unless you pass `--temp` to `bc250-detect`, which saves it in the config; stock is 100 °C). The SMU governor, with its default `set-method = "smu"`, sets the GPU limit to 80 °C once, when it starts. Restarting the governor after `bc250-detect --keep` therefore puts the GPU back at 80 °C, and since nothing orders the `bc250-smu-oc` unit against the governor at boot, either value can end up in force.

!!!warning "8-core boards"
    `stress --cpu 12` loads every thread of a stock board but only 12 of 16 after the [8-core unlock](../system/8core-unlock.md), so `bc250-detect` validates under less load than the board can see. The open pull request [bc250_smu_oc#3](https://github.com/bc250-collective/bc250_smu_oc/pull/3) scales the workers to the CPU count. Until it lands, re-check the result under a full 16-thread load as the 8-core page's [re-validation steps](../system/8core-unlock.md#your-overclock-needs-re-validating) describe.

!!!warning "Silicon Lottery"
    Not all BC-250 boards will reach 4 GHz. Use the tool's detection features to find your chip's safe limits. Always test stability under sustained load before committing settings.

---

## Safe Overclocking Limits

Start at 2000 MHz @ 1000 mV and work up. Stability varies by board (silicon lottery). Maximum achievable frequency depends on your cooling solution:

<span id="air-cooled-conservative"></span>**Air Cooled (conservative):**

There is no single voltage for 2230 MHz, it depends on the individual chip. Start at 1050 mV; the typical working range is 1000-1100 mV. One board was stable at 1035 mV while another needed 1050 mV or more.

- **2000 MHz @ 1000 mV** — safe starting point for most boards
- **2100-2175 MHz @ 1025-1050 mV** — works on many boards, test thoroughly
- **2230 MHz @ 1060 mV** — conservative air-cooled maximum

**Good Air Cooling (Arctic P12 Max or better):**

- **2300 MHz @ 1075 mV** — achievable with high static pressure fans and good case airflow

**Liquid Cooling:**

- **2400 MHz @ 1125 mV** — per NexGen3D testing with liquid cooling setup

## Memory Timing Risks { #memory-timing-risks }

Unstable RAM settings can permanently corrupt the BIOS. Users in the Russian BC-250 chat report that unstable RAM settings frequently result in BIOS corruption that requires a reflash.

!!!danger "Memory Timing Risks"
    **P3.00 BIOS** typically triggers a watchdog reset on bad memory timings. The most rewarding timing to tune is tREF; other UDIMM timings yield minimal gains. The BC-250's GDDR6 ICs are bottom-binned Micron parts with limited overclocking headroom.

If you must change RAM timings or frequency:

1. Have a hardware flasher ready (CH341A or Raspberry Pi Pico).
2. Back up the working BIOS first.
3. Test one parameter at a time and keep notes of working configurations.
4. If the board will not boot, a CMOS clear may not be enough (it often does not help with corruption). Reflash a known-good BIOS (P3.00 modded recommended), see the [BIOS recovery guide](recovery.md).

## Manual Overclocking

### Method 1: Via sysfs (Temporary)

**Test frequencies before making permanent:**

```bash
# View current frequency/voltage table
cat /sys/class/drm/card0/device/pp_od_clk_voltage

# Set voltage and frequency
# Format: vc <level> <frequency_MHz> <voltage_mV>
echo "vc 0 2100 1025" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage

# Commit changes
echo "c" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage

# Verify
cat /sys/class/drm/card0/device/pp_od_clk_voltage
```

**Test with benchmark:**
```bash
# Run Unigine Superposition or game for 30+ minutes
# Monitor temperatures and stability
```

### Method 2: Via Governor Config (Permanent)

**Edit config:**
```bash
sudo nano /etc/cyan-skillfish-governor-smu/config.toml
```

**Multi-voltage point configuration:**
```toml
safe-points = [
    [1000, 700],   # 1000 MHz @ 700 mV
    [1500, 900],   # 1500 MHz @ 900 mV
    [2000, 1000],  # 2000 MHz @ 1000 mV
    [2100, 1025],  # 2100 MHz @ 1025 mV
    [2175, 1050],  # 2175 MHz @ 1050 mV (overclock)
    [2300, 1075],  # 2300 MHz @ 1075 mV (good air cooling)
]
```

**Restart governor:**
```bash
sudo systemctl restart cyan-skillfish-governor-smu
```

## Testing Stability

### Stress Testing

**1. Unigine Superposition (Recommended):**
```bash
# Download from: https://benchmark.unigine.com/superposition

# Run benchmark
# 1080p Extreme preset
# Loop for 30+ minutes
```

**2. Gaming Stress Test:**
- Run demanding game for 60+ minutes
- Test different scenarios (loading screens, open world, combat)

**3. Monitor During Testing:**
```bash
# Watch sensors
watch -n 1 sensors

# Check for:
# - GPU temp < 85°C (< 80°C better)
# - No crashes or artifacts
# - Stable frame rates
```

### Signs of Instability

**Reduce frequency or increase voltage if:**
- System crashes/freezes
- Visual artifacts (flickering, black textures, corrupted graphics)
- Performance degradation
- GPU temp > 90°C

## Performance Notes

Overclocking from 2000 to 2230 MHz gives diminishing returns — expect single-digit percentage gains in most games, with significantly higher power draw and temperatures. Most users will see better results from stable governor tuning at 2000-2100 MHz than pushing for maximum clocks.

## Voltage Tuning

### Undervolting for Efficiency

**Goal:** Reduce voltage while maintaining frequency

**Process:**
1. Start at stock frequency (2000 MHz @ 1000mV)
2. Reduce voltage by 25mV (to 975mV)
3. Test stability
4. If stable, reduce another 25mV
5. If crashes, increase by 25mV
6. Find minimum stable voltage

Results vary by board. Test stability thoroughly at each step.

### Overvolting for Higher Clocks

**Use Case:** Pushing beyond 2100 MHz

**Caution:**
- Higher voltage = more heat and power
- Diminishing stability gains above 1050mV
- Risk of hardware degradation

**Safe limits:**
- **Maximum recommended:** 1085mV
- **Absolute maximum:** 1100mV (high risk)

## Cooling and Power

Higher clocks mean more heat and power draw. Keep GPU below 85°C under load. See [Cooling Solutions](../hardware/cooling.md) and [Power Requirements](../hardware/power.md) for details.

**Before overclocking:** Ensure you have a governor installed, adequate cooling, and a PSU that meets the [PSU requirements](../hardware/power.md#psu-requirements). Increase frequency in 50-100 MHz steps, testing stability for 30+ minutes at each step.

## Troubleshooting Overclocking Issues

### System Crashes Immediately

**Cause:** Voltage too low for frequency

**Solution:**
- Increase voltage by 25-50mV
- OR reduce frequency by 50-100 MHz

### Crashes After 10-30 Minutes

**Cause:** Thermal throttling or marginal stability

**Solutions:**
1. Check temperatures (should be < 85°C)
2. Improve cooling
3. Increase voltage slightly
4. Reduce frequency

### Visual Artifacts

**Symptoms:**
- Black textures
- Flickering
- Corrupted graphics

**Causes:**
- Memory clock too high (not adjustable)
- Unstable frequency/voltage
- Overheating

**Solutions:**
- Reduce GPU frequency
- Add RADV_DEBUG=nohiz to environment
- Check cooling

### Performance Worse After Overclock

**Possible Causes:**
1. Thermal throttling (too hot)
2. Power limit hit (PSU insufficient)
3. Hitting frequency that triggers instability

**Solutions:**
- Check temperatures
- Verify PSU wattage
- Try different frequency

### Governor Not Applying Overclock

**Check:**
```bash
# Verify governor running (use whichever you installed)
systemctl status cyan-skillfish-governor-smu
# Or: systemctl status cyan-skillfish-governor-tt

# Restart governor
sudo systemctl restart cyan-skillfish-governor-smu

# Check applied settings
cat /sys/class/drm/card0/device/pp_od_clk_voltage
```

## Advanced: Multiple Voltage Points

For Cyan-Skillfish Governor or manual tuning:

**Create voltage curve:**

1. Test each frequency point:
```bash
# Test 1500 MHz
echo "vc 0 1500 875" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage
echo "c" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage
# Run benchmark, find minimum stable voltage

# Test 1750 MHz
echo "vc 0 1750 950" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage
echo "c" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage
# Run benchmark, find minimum stable voltage

# Repeat for 2000, 2100, 2175, 2230 MHz
```

2. Record stable voltage for each frequency
3. Add to governor config

**Benefits:**
- More efficient (lower voltage at mid frequencies)
- Better temperature management
- Smoother frequency transitions

**Time Investment:**
- Testing each frequency point thoroughly
- Recording stable voltages
- Validating with benchmarks

## Community Resources

- [GPU Governor Setup](../system/governor.md) — start here
- [cyan-skillfish-governor-smu](https://github.com/filippor/cyan-skillfish-governor/tree/smu) — SMU governor (no kernel patch needed)
- [PS5GPU-BC250](https://github.com/ZEROAESQUERDA/PS5GPU-BC250) — GUI GPU controller
- [NexGen3D SteamMachine Scripts](https://github.com/NexGen-3D-Printing/SteamMachine) — automated Bazzite setup; links to this documentation as the main guide
- [DeathStalker Grimoire](https://github.com/DeathStalker471/bc250theGrimoire) — community step-by-step guide
- [Cooling Solutions](../hardware/cooling.md)
- [Power Requirements](../hardware/power.md)
- [BIOS Recovery](recovery.md)

---

**Last Updated:** 2026-03-18
