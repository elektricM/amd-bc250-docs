# GPU Governor Setup

The GPU governor is essential for BC-250 performance, enabling dynamic frequency and voltage scaling.

## Why You Need a Governor

### Without Governor

- GPU frequency **locked at 1500 MHz**
- No dynamic scaling
- Higher power consumption at idle (85-105W)
- Lower performance (can't reach 2000+ MHz)

### With Governor

- GPU scales from 1000 MHz (idle) to 2000-2230 MHz (load)
- Dynamic voltage scaling (700-1000 mV)
- Better temperatures
- Lower idle power (65-85W)
- Better gaming performance

**Power Savings:** 20-30W reduction at idle

!!!success "Essential for Performance"
    The governor is not optional for good gaming performance. Without it, you're stuck at 1500 MHz.

!!!success "ACPI Fix: Recommended"
    [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) provides ACPI tables that fix CPU idle states (C-states) and publish CPU frequency scaling (P-states, 800 MHz to 3.2 GHz) through standard Linux cpufreq governors. It works on stock 6-core and unlocked 8-core boards, with the same tables for BIOS 1.00, 2.00, 3.00 and 5.00.

    The tables are loaded from the initrd, see the [ACPI fix installation section](#acpi-fix-installation) below. Not required for GPU governor operation, but significantly improves CPU idle power and enables CPU frequency scaling.

!!!danger "Minimum Voltage: 700mV"
    Never set minimum GPU voltage below 700mV. This locks the GPU to 1500MHz and defeats the purpose of the governor.

## Governor Options

### Cyan-Skillfish Governor TT (Alternative)

**Developer:** filippor (based on Magnap's work)
**Type:** Multi-step governor with thermal throttling
**Service name:** `cyan-skillfish-governor-tt`
**Config:** `/etc/cyan-skillfish-governor-tt/config.toml`

**Features:**
- Multiple frequency steps with thermal throttling
- Maintains GPU usage in optimal range
- Available as COPR/RPM and AUR
- Requires kernel frequency range patch (not in current Bazzite kernels, see [Bazzite Setup](../linux/bazzite.md#prebuilt-bc-250-images-optional))

**COPR:** `filippor/bazzite`
**Repository:** [github.com/filippor/cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor)

!!!warning "Service Name Changed (Dec 2025)"
    filippor renamed the service from `cyan-skillfish-governor` to `cyan-skillfish-governor-tt` on Dec 13, 2025. Config folder moved from `/etc/cyan-skillfish-governor/` to `/etc/cyan-skillfish-governor-tt/`. If upgrading, migrate your config:

    ```bash
    sudo cp /etc/cyan-skillfish-governor/config.toml /etc/cyan-skillfish-governor-tt/config.toml
    ```

### Cyan-Skillfish Governor SMU (Recommended)

**Developer:** filippor / Magnap
**Type:** SMU-based governor — bypasses kernel patches entirely
**Service name:** `cyan-skillfish-governor-smu`
**Config:** `/etc/cyan-skillfish-governor-smu/config.toml`
**Released:** January 18, 2026

**Features:**
- Manages clock speeds through SMU firmware calls
- **Does NOT require kernel frequency range patch on any distro**
- Available on AUR (`cyan-skillfish-governor-smu`) and COPR (`filippor/bazzite`); release tarball for all other distros
- Works on all distros without kernel patching
- Community recommended default (Mar 2026+)

!!!tip "Use the latest release"
    Install the newest [cyan-skillfish-governor release](https://github.com/filippor/cyan-skillfish-governor/releases). Its v0.4.15 release notes (2026-11-04) include "Start the governor only after amdgpu registers the GPU", which matters if the service fails or does nothing right after boot on an older version.

**COPR:** `filippor/bazzite`
**Repository:** [github.com/filippor/cyan-skillfish-governor (smu branch)](https://github.com/filippor/cyan-skillfish-governor/tree/smu)

### Oberon Governor (Legacy — Still Stable)

**Developer:** mothenjoyer69 / TuxThePenguin0
**Type:** Two-state governor (min/max frequency)

**Features:**
- Simple configuration
- Proven stability
- Low CPU overhead (0.4%)
- Binary states: 1000 MHz idle, 2000 MHz load

**COPR:** `@exotic-soc/oberon-governor`
**Repository:** [gitlab.com/mothenjoyer69/oberon-governor](https://gitlab.com/mothenjoyer69/oberon-governor)

### NexGen3D Setup Script (Bazzite Beginners)

**Repository:** [github.com/NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine)

Automated Bazzite setup script that installs cyan-skillfish-governor-smu, configures swap/zram, and applies CPU mitigations. De facto standard for Bazzite beginners. NexGen3D's script references this documentation as the main guide.

### PS5GPU-BC250 (GUI Controller — New)

**Developer:** ZEROAESQUERDA
**Type:** GUI-based GPU controller with automatic and manual modes

**Features:**
- Visual Qt-based interface (works on KDE, GNOME)
- Adjust min/max GPU frequency and voltage
- Set operating temperature limits
- Automatic clock control in 4 boost stages based on load and temperature
- Manual frequency and voltage control mode
- No kernel patches or config file editing required
- Works like MSI Afterburner / Adrenalin on Windows

**Repository:** [github.com/ZEROAESQUERDA/PS5GPU-BC250](https://github.com/ZEROAESQUERDA/PS5GPU-BC250)

!!!warning "Disable Other Governors First"
    You must disable any running GPU governor (cyan-skillfish-governor-smu, cyan-skillfish-governor-tt, or oberon) before using PS5GPU-BC250. Running multiple frequency controllers simultaneously will cause conflicts.

---

## Installation

### Option 1: COPR / Package Manager (Easiest)

Pre-built packages are available for all major distros.

**Fedora (dnf):**
```bash
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

**Bazzite (rpm-ostree):**
```bash
sudo dnf copr enable filippor/bazzite
rpm-ostree install cyan-skillfish-governor-smu
systemctl reboot
# After reboot:
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

**Arch/CachyOS (AUR):**
```bash
yay -S cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

**For TT Governor (Alternative — Requires Kernel Patch):**
```bash
# Fedora/Bazzite:
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-tt
sudo systemctl enable --now cyan-skillfish-governor-tt.service

# Arch/CachyOS:
yay -S cyan-skillfish-governor-tt
sudo systemctl enable --now cyan-skillfish-governor-tt.service
```

!!!warning "Important: Verify GPU Device Targeting"
    After installation, verify the governor is targeting the correct GPU device:

    - Check which card is BC-250: `ls -la /sys/class/drm/ | grep card`
    - The governor may target card0 or card1 depending on your system
    - If governor settings don't apply, you may need to manually specify the correct card in configuration

!!!success "No Compilation Required"
    Using COPR packages means you don't need to manually compile the governor from source. The packages are pre-built and maintained.

!!!info "COPR Package Status"
    The `filippor/bazzite` COPR provides both `cyan-skillfish-governor-smu` (recommended) and `cyan-skillfish-governor-tt` (alternative). Confirmed working as of Mar 2026.

### Option 2: Debian/Ubuntu/Generic Linux (.deb or release tarball)

Since v0.4.10, every release on [filippor's releases page](https://github.com/filippor/cyan-skillfish-governor/releases) carries a `.deb`, built with cargo-deb, next to the tarball. On Debian and Ubuntu, install that:

```bash
# Grab the latest cyan-skillfish-governor-smu_*_amd64.deb, then:
sudo apt install ./cyan-skillfish-governor-smu_*_amd64.deb   # also enables and starts the service
```

On other distributions, use the release tarball:

```bash
# Grab the latest cyan-skillfish-governor-smu-*-x86_64-linux.tar.gz, then:
tar -xf cyan-skillfish-governor-smu-*-x86_64-linux.tar.gz
cd cyan-skillfish-governor-smu-*/
sudo ./scripts/install.sh
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

### Option 3: Build from Source

See [github.com/filippor/cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor) for build instructions. The SMU variant lives on the `smu` branch and builds with `cargo build --release`.

## Configuration

### Cyan-Skillfish Governor SMU Config { #cyan-skillfish-governor-smu-config }

**Config File:** `/etc/cyan-skillfish-governor-smu/config.toml`

**Example Configuration:**

The `smu` branch uses a section-based TOML schema, not the older `safe-points = [...]` array. The block below is the shipped `default-config.toml` from the current `smu` branch, with every key annotated. **A fresh COPR, `.deb` or release-tarball install puts this file at `/etc/cyan-skillfish-governor-smu/config.toml`.** Package upgrades keep an existing file (it is marked `noreplace`), so an older install can lack newer keys, which then take their built-in defaults, and `scripts/install.sh` run from a source checkout installs the repo's own `config.toml`, which has different values. Either way, if your file has keys or values that an older guide did not mention, trust your file over the guide, and anything you have not consciously tuned is fine left as it is.

**Defaults at a glance.** The shipped file sets `[load-target]` `upper = 0.65` and `lower = 0.50` (fractions, not percents) and `[frequency-range]` `min = 1000`, `max = 1850` MHz, with safe points from 500 MHz/700 mV to 2000 MHz/960 mV. If you omit these keys the daemon's built-in defaults apply (`upper` 0.95, `lower` = upper minus 0.15). Overclock profiles of 2000 to 2300 MHz are user configuration, not defaults. The TT branch uses a different file (`/etc/cyan-skillfish-governor-tt/config.toml`), see the TT section below.

```toml
# Sampling and adjust periods, microseconds
[timing.intervals]
sample = 250
adjust = 100_000

# GPU usage metric patching (fixes the MangoHud 655% bug on BC-250)
[gpu-usage]
fix-metrics = true
# fix-freq additionally patches the broken sysfs frequency reporting: the
# governor overlays hwmon freq1_input with the true SMU-read clock. Useful
# because sysfs frequency readings on this board are unreliable, especially
# after the 8-core unlock. Off by default.
fix-freq = false
method = "busy-flag"   # "busy-flag", "process" or "kernel" (needs a patched kernel)
temp-read = "drm"      # "drm" or "sysfs", where the GPU temperature is read (v0.4.13+)
flush-every = 10

# Frequency/voltage backend
[gpu]
set-method = "smu"     # "smu" or "kernel"

# Optional D-Bus interface (used by cyan-skillfish-performance-mode helper)
[dbus]
enabled = true

# Initial operating range at service start, MHz. Optional: omit a key for no
# limit. Do not set max = 0 here: it is clamped up to the lowest safe point
# and holds the GPU there. The range is clamped inside the span of the
# [[safe-points]] curve below; D-Bus range changes outside it are rejected.
[frequency-range]
min = 1000
max = 1850

# Frequency change rate, MHz per millisecond
[timing.ramp-rates]
normal = 1
burst = 50

# Burst behaviour and step-down threshold, in samples
[timing]
burst-samples = 60
down-events = 5

# Minimum frequency change worth applying, MHz
[frequency-thresholds]
adjust = 10

# GPU load target range as fractions, not percents
[load-target]
upper = 0.65
lower = 0.50

# Thermal limits, °C
[temperature]
throttling = 85
throttling_recovery = 75

# Voltage curve. Each point is one [[safe-points]] table; the lowest and
# highest frequencies on the curve are the hard limits of what the governor
# will drive, and between two points it interpolates the voltage linearly.
# These are the shipped points; the shipped file also carries commented-out
# points up to 2400 MHz. Your file does not need to match any guide's
# example; see the tip below for raising the ceiling past 2000 MHz.
[[safe-points]]
frequency = 500    # MHz
voltage = 700      # mV

[[safe-points]]
frequency = 1000
voltage = 800

[[safe-points]]
frequency = 1175
voltage = 850

[[safe-points]]
frequency = 1500
voltage = 900

[[safe-points]]
frequency = 1600
voltage = 910

[[safe-points]]
frequency = 1700
voltage = 920

[[safe-points]]
frequency = 1850
voltage = 930

[[safe-points]]
frequency = 2000
voltage = 960
```

!!!tip "Voltage ceiling: try 1000 mV first, raise per-board if needed"
    The shipped curve stops at 2000 MHz. To raise the ceiling, add higher `[[safe-points]]` entries (for example 2150 and 2200 MHz) and pick their voltages per the guidance here. Some 40 CU boards hold 2150-2200 MHz at a flat 1000 mV under sustained load (verified live on one board). Others need a small bump at the top (~1025 mV at 2150, ~1050 mV at 2200) to stay stable. The "right" curve is board-specific because the GDDR6 and SoC bins vary.

    Recommended approach:

    1. Start with a flat 1000 mV at the top of the curve.
    2. Run a sustained Vulkan workload for 10+ minutes — `memtest_vulkan` works headless and stresses VRAM, `llama-bench` covers compute, your game of choice covers real-world load.
    3. If it crashes, hangs, or shows memory errors: raise the top point by 15-25 mV at a time, rerun. Don't go past 1075 mV at 2200 — beyond that you're adding heat without buying stability, and you should drop the top frequency point instead.

    Earlier guides that prescribed 1025-1075 mV across the board were universally conservative. The 2026 finding is that **many boards don't need it**, not that no board does.

!!!warning "Config edits do nothing until you restart the service"
    The config file is read once, at service start. There is no auto-reload: editing the file changes nothing about the running governor until you run

    ```bash
    sudo systemctl restart cyan-skillfish-governor-smu
    ```

    With `[dbus] enabled = true` you can read back what the running governor is actually using, which is the authoritative check after any change:

    ```bash
    busctl --system get-property com.cyanskillfish.Governor \
      /com/cyanskillfish/Governor/Range/Current com.cyanskillfish.Governor.Range Max
    ```

    Tested by: @Weijtmans. BC-250, Bazzite (Fedora Atomic 43), kernel 6.17.7-ba29, governor v0.4.11.

### Cyan-Skillfish Governor TT Config

**Config File:** `/etc/cyan-skillfish-governor-tt/config.toml`

**Example Configuration:**

The `tt` branch uses the same section-based schema as `smu`, minus the SMU-specific `[gpu-usage]`, `[gpu]`, and `[dbus]` sections (TT goes through sysfs, not SMU firmware calls).

```toml
[timing.intervals]
sample = 500
adjust = 200_000

[timing.ramp-rates]
normal = 1
burst = 50

[timing]
burst-samples = 60

[frequency-thresholds]
adjust = 10

[load-target]
upper = 0.80
lower = 0.65

[temperature]
throttling = 85
throttling_recovery = 75

[[safe-points]]
frequency = 1000
voltage = 700

[[safe-points]]
frequency = 1500
voltage = 900

[[safe-points]]
frequency = 2000
voltage = 1000

[[safe-points]]
frequency = 2150
voltage = 1000
```

!!!danger "Minimum Voltage: 700mV"
    Setting minimum voltage below 700mV locks the GPU to 1500MHz. Always keep min voltage ≥700mV.

**Test voltage/frequency manually:**
```bash
# Stop governor
sudo systemctl stop cyan-skillfish-governor-tt

# Manually set frequency and voltage
echo vc 0 2000 1000 > /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage

# Test stability with benchmark/game

# If stable, add to config
```

## Verification

### Check Governor is Running

```bash
# Check service status (use whichever you installed)
systemctl status cyan-skillfish-governor-smu
# Or: systemctl status cyan-skillfish-governor-tt

# Should show: active (running)
```

### Check Frequency Scaling

```bash
# View current GPU frequencies
cat /sys/class/drm/card0/device/pp_dpm_sclk

# Example output:
# 0: 1000Mhz
# 1: 1500Mhz
# 2: 2000Mhz *
#
# The * indicates active frequency
```

**Test dynamic scaling:**
1. Check frequency at idle (should be ~1000 MHz)
2. Start a game or benchmark
3. Check frequency under load (should increase to 2000+ MHz)

### Monitoring Tools

**CoolerControl (GUI):**
Install steps for Bazzite, Fedora and Arch are in [CoolerControl](sensors.md#coolercontrol).

Shows real-time GPU frequency, voltage, and temperature.

**Command Line:**
```bash
# Watch frequency changes
watch -n 1 'cat /sys/class/drm/card0/device/pp_dpm_sclk'
```

**MangoHud (In-Game Overlay):**
Install steps (distro package, or the Flatpak layer if Steam itself is a Flatpak) are in [MangoHud](sensors.md#mangohud). Then use `mangohud %command%` as the Steam launch option.

## Troubleshooting

### Governor Not Starting on Boot

**Symptoms:**
- GPU stuck at 1500 MHz
- Service shows as inactive

**Check service:**
```bash
# Check whichever governor you installed:
sudo systemctl status cyan-skillfish-governor-smu
# Or: sudo systemctl status cyan-skillfish-governor-tt

# Check logs
sudo journalctl -u cyan-skillfish-governor-smu
# Or: sudo journalctl -u cyan-skillfish-governor-tt
```

**Solutions:**

**1. Enable service:**
```bash
sudo systemctl enable cyan-skillfish-governor-smu
# Or: sudo systemctl enable cyan-skillfish-governor-tt
```

**2. Check config file exists:**
```bash
ls -l /etc/cyan-skillfish-governor-smu/config.toml
# Or: ls -l /etc/cyan-skillfish-governor-tt/config.toml

# If missing, reinstall governor
```

**3. Manual restart:**
```bash
sudo systemctl restart cyan-skillfish-governor-smu
# Or: sudo systemctl restart cyan-skillfish-governor-tt
```

**Workaround (Arch/CachyOS):**

Some users report governor doesn't activate until GPU is used:
- Run a game or benchmark once after boot
- Governor activates and stays active

### Frequency Stuck at 1500 MHz

**Possible causes:**
1. Governor not running
2. Config file missing/incorrect
3. Governor binary not installed

**Debug:**
```bash
# Check governor binary exists (use whichever you installed)
which cyan-skillfish-governor-smu
# Or: which cyan-skillfish-governor-tt

# Check config
cat /etc/cyan-skillfish-governor-smu/config.toml
# Or: cat /etc/cyan-skillfish-governor-tt/config.toml

# Check for errors in logs
sudo journalctl -u cyan-skillfish-governor-smu --no-pager -n 20
```

### Migrating from Oberon Governor

If you're still running the legacy oberon-governor, migrate to cyan-skillfish-governor-smu:

```bash
# Stop and disable oberon
sudo systemctl stop oberon-governor
sudo systemctl disable oberon-governor

# Remove oberon package
sudo dnf remove oberon-governor              # Fedora/Bazzite
# Or: sudo pacman -R oberon-governor         # Arch
# Or: rpm-ostree uninstall oberon-governor   # Bazzite (rpm-ostree)

# Remove old config
sudo rm -f /etc/oberon-config.yaml

# Install replacement
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu

# Enable and start
sudo systemctl enable --now cyan-skillfish-governor-smu.service

# Verify it's running
systemctl status cyan-skillfish-governor-smu
```

**Verify fix:**
```bash
# Should show 1000 MHz at idle (not stuck at 1500 MHz)
cat /sys/class/drm/card0/device/pp_dpm_sclk
```

!!!note "GPU Card Number"
    Your GPU may be `card0` or `card1` depending on system configuration. Check with `ls /sys/class/drm/` to find the correct card.

### Black Screen on GPU Reset (Governor Running)

If the GPU crashes during a game while the governor is running, the screen can stay black and only a hard reboot recovers it, because the governor keeps writing to sysfs during the reset. Stop the governor before crash-prone games (`sudo systemctl stop cyan-skillfish-governor-smu`) and use stable voltage and frequency settings. Full workaround: [Black Screen on GPU Reset](../troubleshooting/stability.md#black-screen-on-gpu-reset-governor-running).

### System Crashes with Governor

**Symptoms:**
- System unstable during gaming
- Crashes when GPU frequency changes

**Causes:**
- Voltage too low for frequency
- Overheating
- Unstable overclock

**Solutions, in order:**

**1. Check temperatures first.** Almost always the real cause on stock cooling.
```bash
sensors
# GPU edge should stay < 90 °C under sustained load. 95 °C+ is thermal throttle.
```

If you're hitting 95-100 °C, the fix is cooling (better fans, repaste, case airflow), not voltage. Adding voltage when you're thermal-limited makes things worse.

**2. Reduce max frequency** if your cooling is at its limit. Cap the curve by dropping the high-frequency `[[safe-points]]` blocks:
```toml
# Edit /etc/cyan-skillfish-governor-smu/config.toml
[[safe-points]]
frequency = 1000
voltage = 700

[[safe-points]]
frequency = 1500
voltage = 900

[[safe-points]]
frequency = 2000   # cap here, drop the 2150/2200 entries
voltage = 1000
```

**3. Only then consider voltage.** If temps are fine but you still crash at 2150-2200 MHz, your specific board may need a small bump on the top point only:
```toml
[[safe-points]]
frequency = 2200
voltage = 1025   # try +25 mV at the top only
```

Going beyond 1025 mV at 2200 MHz is rarely a stability fix and almost always just adds heat. If +25 mV doesn't help, drop the top point and live with 2 GHz.

### Governor High CPU Usage

**Normal CPU Usage:**
- Cyan-Skillfish SMU: 0.9-1.3% CPU
- Cyan-Skillfish TT: 0.9-1.3% CPU

**If CPU usage > 2%:**

**Check polling interval.** The `smu` branch measures intervals in microseconds under `[timing.intervals]`. Raise `sample` (and proportionally `adjust`) to reduce CPU overhead:
```toml
# Edit /etc/cyan-skillfish-governor-smu/config.toml
[timing.intervals]
sample = 1000      # was 500 µs, doubling halves the sample rate
adjust = 400_000   # keep the ratio with sample (default is sample * 400)
```

**Check for bugs:**
```bash
# View governor logs (use whichever you installed)
sudo journalctl -u cyan-skillfish-governor-smu -f
# Or: sudo journalctl -u cyan-skillfish-governor-tt -f
```

## Performance Comparison

| Governor | Idle Freq | Max Freq | CPU Usage | Response Time | Kernel Patch |
|----------|-----------|----------|-----------|---------------|-------------|
| **None** | 1500 MHz | 1500 MHz | 0% | N/A | No |
| **SMU (Recommended)** | Variable | 2300+ MHz | 0.9-1.3% | 24ms | No |
| **TT (Alternative)** | Variable | 2175+ MHz | 0.9-1.3% | 24ms | Yes |
| **Oberon (Legacy)** | 1000 MHz | 2000 MHz | 0.4% | 100ms | Yes |

## Governor Comparison

### When to Use Cyan-Skillfish SMU (Recommended)

- **No kernel patches:** Works on any distro without patching
- **Maximum control:** Precise frequency control via SMU firmware
- **Best efficiency:** Continuous scaling with multiple voltage points
- **Best for:** All users, especially CachyOS/Arch where kernel patching is extra work

### When to Use Cyan-Skillfish TT

- **Multi-step scaling:** Thermal throttling awareness
- **Available as package:** COPR and AUR
- **Best for:** Kernels that carry the frequency range patch; current Bazzite kernels do not

### When to Use Oberon (Legacy)

- **Simple setup:** Two-state governor (min/max)
- **Proven stability:** Oldest, most tested
- **Low overhead:** 0.4% CPU usage
- **Note:** No longer actively recommended — migrate to SMU

## Overclocking with Governor

### Safe Overclocking Guide

**Step 1: Test Maximum Stable Frequency**

```bash
# Stop governor (use whichever you installed)
sudo systemctl stop cyan-skillfish-governor-smu
# Or: sudo systemctl stop cyan-skillfish-governor-tt

# Manually set test frequency
echo vc 0 2100 1050 > /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage

# Run benchmark (30+ minutes)
# If stable, try higher
# If crashes, lower frequency or increase voltage
```

**Step 2: Update Governor Config**

Add (or adjust) `[[safe-points]]` blocks. Each block is one (frequency, voltage) point on the curve:

```toml
# /etc/cyan-skillfish-governor-smu/config.toml
[[safe-points]]
frequency = 1000
voltage = 700

[[safe-points]]
frequency = 2000
voltage = 1000

[[safe-points]]
frequency = 2100   # your stable test frequency
voltage = 1050     # and the voltage that held it
```

**Step 3: Restart and Test**

```bash
sudo systemctl restart cyan-skillfish-governor-smu
# Or: sudo systemctl restart cyan-skillfish-governor-tt

# Test with games/benchmarks
# Monitor temperatures
```

**Known GPU Limits (cooling dependent):**

- **350 MHz:** Minimum with kernel frequency range patch
- **1000 MHz:** Minimum on stock kernel
- **2000 MHz @ 1000 mV:** Safe starting point for all boards
- **2100-2175 MHz @ 1025-1050 mV:** Works on many boards, test thoroughly
- **2230 MHz @ 1060 mV:** Air cooled, conservative maximum
- **2300 MHz @ 1075 mV:** Good air cooling (Arctic P12 Max or better)
- **2400 MHz @ 1125 mV:** Liquid cooling only (per NexGen3D testing)

!!!warning "Cooling Determines Your Limit"
    Maximum stable frequency depends heavily on your cooling solution. The limits above assume sustained load. Test with 30+ minutes of gaming at each step before committing settings.

## CPU Overclocking with bc250_smu_oc

The [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) tool overclocks the CPU via SMU commands. It raises the boost clock ceiling while keeping dynamic frequency scaling intact.

!!!warning "Stop this governor while you tune"
    Install `stress` first, and stop `cyan-skillfish-governor-smu` before running `bc250-detect` or a manual `bc250-apply`: the governor and these tools drive the same SMU registers. The [overclocking page](../bios/overclocking.md#cpu-overclocking-undervolting-smu-tool) explains why and lists the tool's limits and warnings.

### Installation and Flags

Install steps, the `bc250-detect` and `bc250-apply` flags, the limits and the warning about stopping the SMU governor first are documented once, in [CPU Overclocking & Undervolting (SMU Tool)](../bios/overclocking.md#cpu-overclocking-undervolting-smu-tool). Stop the governor before running the tools.

### Verified CPU Overclock Results (Fedora 43, kernel 6.19.8)

The 3700, 3800 and 3900 MHz targets used here are one user's results on one board, not tested values for yours.

| Frequency | Auto-Tuned Voltage | 7zip MIPS | Temp (full load) | vs Stock |
|-----------|-------------------|-----------|------------------|----------|
| 3500 (stock) | auto | 26,062 | 60°C | baseline |
| 3600 MHz | 1150 mV | 26,518 | 65°C | +1.7% |
| 3700 MHz | 1199 mV | 27,212 | 68°C | +4.4% |
| 3800 MHz | 1250 mV | 27,919 | 72°C | +7.1% |
| 3900 MHz | 1275 mV | 28,410 | 75°C | +9.0% |
| 4000 MHz | — | throttles | 77°C | ❌ |

!!!note "Cooling Matters"
    These results were obtained with a fan curve service ramping PWM based on temperature. With the stock fan at PWM 80 (~1400 RPM), 3900 MHz throttles. Good cooling extends the OC headroom.

### Making CPU OC Permanent

```bash
# Test and generate config
bc250-detect --frequency 3900 --vid 1280 --keep --config /etc/bc250-overclock.conf

# Install as systemd service
bc250-apply --install /etc/bc250-overclock.conf
sudo systemctl enable bc250-smu-oc
```

The OC service raises the boost ceiling at boot. Combined with ACPI P-States and the `schedutil` governor, the CPU scales dynamically: **800 MHz at idle → 3900 MHz under load**.

!!!warning "Overclocking Risks"
    Overclocking can cause instability, crashes, and potentially hardware damage. Always monitor temperatures and test thoroughly.

## ACPI Fix Installation

The [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) tables (release v1.1.1) fix CPU idle states (C-states) and publish CPU frequency scaling (P-states). They work on stock 6-core and unlocked 8-core boards, cover all 16 CPU definitions the firmware declares, and are the same for BIOS 1.00, 2.00, 3.00 and 5.00. The older `bc250-collective/bc250-acpi-fix` repository is archived and points to e-tho. The 8-core page covers what changes after the [8-core unlock](8core-unlock.md#acpi-tables-must-be-updated-too).

!!!warning "Modded BIOSes"
    Modded BIOSes may already inject their own ACPI fixes. To avoid conflicts, disable ACPI injection in the firmware setup if available, or rely on the BIOS-provided tables only.

### What It Enables

- **C-states (SSDT-CPU):** replaces the broken idle state table, so cores enter C1/C2 at idle and reduce power consumption
- **P-states (SSDT-PST):** CPU frequency scales from 800 MHz to 3.2 GHz (eight steps) using standard Linux cpufreq governors (schedutil, powersave, performance, etc.)
- **SSDT-STUBS:** defines methods the firmware calls but never declares, which removes ACPI errors at boot

### Installation

Run these commands in a terminal, in the folder where you saved the files. The tables are loaded from the initrd through ACPI table upgrade, which most distribution kernels enable. Download the release assets (`acpi_override.cpio`, `SSDT-CPU.aml`, `SSDT-PST.aml`, `SSDT-STUBS.aml`) from the [v1.1.1 release](https://github.com/e-tho/bc250-acpi-fix/releases/tag/v1.1.1), or build them from source with `make` (needs `acpica`). Remove any previously installed ACPI tables first, because duplicates fail to load. Pick only the one boot loader section below that matches your system; if unsure which you use, ask before continuing, since a wrong boot entry can stop the system from booting.

**GRUB (Debian, Ubuntu and other distributions that provide `update-grub`).** Note `tee -a`, not `tee`:

```bash
sudo cp acpi_override.cpio /boot/
echo 'GRUB_EARLY_INITRD_LINUX_CUSTOM="acpi_override.cpio"' | sudo tee -a /etc/default/grub
sudo update-grub
```

**Fedora, Nobara, Bazzite and other Universal Blue images.** The path is relative to the GRUB config in `/boot/grub2/`:

```bash
sudo cp acpi_override.cpio /boot/
echo 'GRUB_EARLY_INITRD_LINUX_CUSTOM="../../acpi_override.cpio"' | sudo tee -a /etc/default/grub
sudo grub2-mkconfig -o /boot/grub2/grub.cfg   # Fedora
ujust regenerate-grub                         # Bazzite
```

**systemd-boot.** Copy `acpi_override.cpio` to the EFI system partition and add it as the first `initrd` line of your entry under `loader/entries/`, before the normal initramfs line. Some distributions discard added lines when they regenerate entries on kernel updates.

**mkinitcpio (CachyOS, Arch):**

```bash
sudo mkdir -p /etc/initcpio/acpi_override
sudo cp SSDT-*.aml /etc/initcpio/acpi_override/
sudo nano /etc/mkinitcpio.conf   # add acpi_override to HOOKS=(...), e.g. right after microcode
sudo mkinitcpio -P
```

Edit the `HOOKS` line by hand. The `sed -i` one-liner in the upstream README for this step ends in `q`, which with `sed -i` writes the file back only up to the `HOOKS=` line and deletes everything after it.

On rpm-ostree systems that cannot use the GRUB method, the dracut override on the [Fedora CoreOS page](../linux/fedora-coreos.md#enable-acpi-c-states-and-p-states) is an alternative.

**Reboot and verify:**

```bash
sudo dmesg | grep -iE 'ACPI.*(SSDT|Table Upgrade)'   # all three tables should load
cpupower idle-info                                   # POLL, C1 and C2
cpupower frequency-info                              # eight steps, 800 MHz to 3.2 GHz

# Set the recommended CPU governor:
echo schedutil | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Plain `dmesg` is not permitted for regular users on Bazzite, hence `sudo`. Cores idle at 800 MHz and boost to around 3.5 GHz under load, above the 3.2 GHz the tables publish.

!!!note "Kernel updates"
    With `GRUB_EARLY_INITRD_LINUX_CUSTOM` or the mkinitcpio hook the override persists across kernel updates. With systemd-boot, check that your entry still has the extra `initrd` line after an update.

## Community Resources

- [NexGen3D SteamMachine Scripts](https://github.com/NexGen-3D-Printing/SteamMachine) — automated Bazzite setup (governor + swap/zram + CPU mitigations); links to this documentation as the main guide
- [DeathStalker Grimoire](https://github.com/DeathStalker471/bc250theGrimoire) — community step-by-step guide
- [PS5GPU-BC250](https://github.com/ZEROAESQUERDA/PS5GPU-BC250) — GUI GPU controller
- [cyan-skillfish-governor-smu](https://github.com/filippor/cyan-skillfish-governor/tree/smu) — SMU governor (no kernel patch needed)

## See Also

- [BIOS Overclocking Guide](../bios/overclocking.md)
- [Cooling Solutions](../hardware/cooling.md)
- [Performance Tuning](../gaming/compatibility.md)

---

**Last Updated:** 2026-03-21
