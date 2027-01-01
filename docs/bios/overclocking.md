# BIOS Overclocking Guide

How to go past the default 1500 MHz GPU lock, plus CPU overclocking and the RAM-timing risk. There is no BIOS overclocking menu. Everything here is done from Linux.

## Quick Start

1. Install a governor: [Governor Setup](../system/governor.md). It lifts the 1500 MHz lock and scales the GPU up to 2000-2230 MHz.
2. Raise voltage and frequency in the governor config (see [Governor config](#governor-config) below).
3. You only need a patched kernel for the TT governor or manual sysfs overclocking with the extended range. The [`cyan-skillfish-governor-smu`](https://github.com/filippor/cyan-skillfish-governor/tree/smu) works on any distribution without one. PikaOS ships the patch. Bazzite no longer does.

Before you start you need:

- A governor.
- Active cooling with high static pressure fans (Arctic P12 Max or equivalent). See [Cooling](../hardware/cooling.md).
- A PSU with 300 W or more on the 12 V rail (250 W absolute minimum). See [PSU requirements](../hardware/power.md#psu-requirements).

Memory timings are the one setting that can brick the board, see [Memory Timing Risks](#memory-timing-risks).

## GPU Frequency Range Kernel Patch

The stock kernel limits the GPU to 1000-2000 MHz. The patch (by ViRazY, [GitHub](https://github.com/Vinjul1704)) extends it to 350-2230 MHz, which allows idle downclocking to 350 MHz with a custom governor config (the shipped default minimum is 1000 MHz, see [Governor](../system/governor.md#cyan-skillfish-governor-smu-config)). Voltage range stays 700-1129 mV. An extended voltage patch (600-1300 mV) exists, do not use it.

Pre-patched kernels, so you do not need to build anything:

- **PikaOS:** patched by default.
- **CachyOS:** see [Patched BC-250 kernels](../linux/kernel.md#patched-bc-250-kernels).

For any other distribution use the SMU governor. That includes Bazzite, whose current kernel keeps the stock limits ([details](../linux/kernel.md#gpu-frequency-range-patch)). If you do want to patch your own kernel, the patch is shared in the BC-250 Discord (`bc250-resources`, "Increased GPU frequency range kernel patch"); [linux-tkg](https://github.com/Frogging-Family/linux-tkg) can apply it as a userpatch. This is an advanced build, see the [kernel page](../linux/kernel.md) first.

To check that the patch is active, run this in a terminal. The range should read 350-2230 MHz:

```bash
cat /sys/class/drm/card0/device/pp_od_clk_voltage
```

If the GPU stays at 1500 MHz with a patched kernel, first check that the governor is running (see [Governor Not Applying Overclock](#governor-not-applying-overclock)), then that its `safe-points` use the extended range.

!!!danger "Limits"
    - Never set the minimum voltage below 700 mV: it locks the GPU to 1500 MHz.
    - Do not exceed 1129 mV (hardware degradation risk).
    - Do not use Smokeless_UMAF: it may permanently damage the board.
    - Cooling: 2230 MHz @ 1050 mV runs much hotter than stock. Monitor temperatures.
    - PSU: FurMark reached [350 W at the wall](../system/benchmarks.md#power-draw) at 2100 MHz. Games stay near 200 W.

## CPU Overclocking & Undervolting (SMU Tool)

A community-developed SMU (System Management Unit) tool enables CPU overclocking and undervolting on the BC-250.

**Repository:** [bc250-collective/bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc)
**Created by:** mrfrakes and dantistnfs (via SMU reverse engineering); the repository's commits are by [@mrfrakes](https://github.com/mrfrakes) and [@shinf1x](https://github.com/shinf1x)

### What It Does

Overclocks or undervolts all CPU cores (6, or 8 after the [8-core unlock](../system/8core-unlock.md)), finds a stable overclock for your board, and can apply it at every boot (systemd).

### Requirements

- **Cooling and PSU:** a CPU overclock adds heat on top of the GPU load. See [Cooling](../hardware/cooling.md) and [PSU requirements](../hardware/power.md#psu-requirements).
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

!!!warning "Silicon lottery"
    Not every board reaches 4 GHz. Let `bc250-detect` find your board's limit and test under sustained load before making it permanent.

---

## Safe Overclocking Limits

Start at 2000 MHz @ 1000 mV and work up. There is no single voltage for a given frequency, it depends on your chip (silicon lottery), so raise voltage in small steps while testing.

<span id="air-cooled-conservative"></span>**Air cooled (conservative):**

- **2000 MHz @ 1000 mV:** safe starting point for most boards
- **2100-2175 MHz @ 1025-1050 mV:** works on many boards, test thoroughly
- **2230 MHz @ 1060 mV:** conservative air-cooled maximum

**Good air cooling (Arctic P12 Max or better):** 2300 MHz @ 1075 mV.

**Liquid cooling:** 2400 MHz @ 1125 mV, per NexGen3D testing. Treat this as one board's result: another board hung at 2100 MHz with 1110 mV and ran clean with 1075 mV, see [Sudden Hangs Under Graphics Load](../system/governor.md#sudden-hangs).

Gains shrink above about 2100 MHz while power and heat keep rising, so a stable 2000-2100 MHz is often the better choice.

## Memory Timing Risks { #memory-timing-risks }

!!!danger "Memory Timing Risks"
    A bad memory setting can leave the board unbootable, and a CMOS clear may not fix it. You would then need to reflash the BIOS with a hardware programmer. Only change RAM settings if you have one ready.

If you must change RAM timings or frequency (with the community Mem Timing Utility):

1. Have a hardware flasher ready (CH341A or Raspberry Pi Pico).
2. Back up the working BIOS first.
3. Change one setting at a time and keep notes.
4. If the board will not boot, try a CMOS clear, then follow the [BIOS recovery guide](recovery.md).

## Manual Overclocking

Run these in a terminal. The governor must be stopped first if it is running (`sudo systemctl stop cyan-skillfish-governor-smu`, or `-tt` for the TT governor), otherwise it overwrites your values.

### Method 1: sysfs (temporary, lost at reboot)

```bash
# View the current frequency/voltage table
cat /sys/class/drm/card0/device/pp_od_clk_voltage

# Format: vc <level> <frequency_MHz> <voltage_mV>
echo "vc 0 2100 1025" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage

# Commit, then verify
echo "c" | sudo tee /sys/class/drm/card0/device/pp_od_clk_voltage
cat /sys/class/drm/card0/device/pp_od_clk_voltage
```

Then run a stability test (below). Repeat for each frequency you care about and note the lowest voltage that stays stable.

### Method 2: governor config (permanent) { #governor-config }

```bash
sudo nano /etc/cyan-skillfish-governor-smu/config.toml
```

Each point is its own `[[safe-points]]` block. Keep the points that are in the file and add yours after the last one. The older `[MHz, mV]` list form is refused by the current governor.

```toml
[[safe-points]]
frequency = 2100   # MHz
voltage = 1025     # mV

[[safe-points]]
frequency = 2175
voltage = 1050
```

`max` in `[frequency-range]` is 1850 in the shipped file. Raise it too, or the governor never reaches the new points.

Save with Ctrl+O, Enter, exit with Ctrl+X, then restart the governor:

```bash
sudo systemctl restart cyan-skillfish-governor-smu
```

## Testing Stability

- **Unigine Superposition** ([download](https://benchmark.unigine.com/superposition)), 1080p Extreme preset, looped for 30+ minutes.
- **A demanding game** for 60+ minutes, including loading screens and open areas.
- **Temperatures** in a second terminal: `watch -n 1 sensors`. Keep the GPU below 85 °C (below 80 °C is better). More than 90 °C means stop and fix cooling.

Raise frequency in 50-100 MHz steps and test 30+ minutes at each step.

### Undervolting for efficiency

Start at 2000 MHz @ 1000 mV, lower the voltage by 25 mV, test, and repeat until it crashes. Then go back up 25 mV. Results vary by board.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Crash or freeze right away | Voltage too low for the frequency, or [above 1075 mV](../system/governor.md#sudden-hangs) | Lower frequency by 50-100 MHz, or add 25 mV but stay at 1075 mV or less |
| Crash after 10-30 minutes | Heat or marginal stability | Check temperatures (below 85 °C), improve cooling, add a little voltage, or lower frequency |
| Black textures, flicker, corrupted graphics | Unstable clock/voltage, or overheating | Lower frequency, check cooling |
| Slower than before | Thermal throttling or PSU limit | Check temperatures and PSU wattage, try another frequency |

### Governor Not Applying Overclock

```bash
# Use whichever governor you installed (-smu or -tt)
systemctl status cyan-skillfish-governor-smu
sudo systemctl restart cyan-skillfish-governor-smu
cat /sys/class/drm/card0/device/pp_od_clk_voltage
```

## Community Resources

- [GPU Governor Setup](../system/governor.md): start here
- [cyan-skillfish-governor-smu](https://github.com/filippor/cyan-skillfish-governor/tree/smu)
- [BIOS Recovery](recovery.md)
