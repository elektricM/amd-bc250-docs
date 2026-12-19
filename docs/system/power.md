# Power Management Guide

Power draw, PSU choice and power tuning for the BC-250. All commands run in a terminal.

## Power Draw and PSU

- Measured draw (idle 65-85 W with a governor, about 235 W peak in games) and PSU sizing are in [Measured Power Consumption](../hardware/power.md#measured-power-consumption) and [PSU Requirements](../hardware/power.md#psu-requirements). Short version: a PSU with 300 W or more on a single 12 V rail (250 W absolute minimum) and a PCIe 8-pin connector.
- Do not power the board through SATA-to-8-pin or Molex-to-8-pin adapters. SATA is limited to about 55 W, which is a fire hazard with a 220 W board.
- Signs of an undersized PSU: random shutdowns under load, fan speed swings, crashes in demanding games, overcurrent protection trips. Recommended PSUs are listed on the [hardware power page](../hardware/power.md#recommended-psu-options).

---

## Power Limit Configuration

### Using the GPU Governor

The GPU governor is the main power control. The config file is `/etc/cyan-skillfish-governor-smu/config.toml`. The schema, the shipped defaults and every key are documented once on the [Governor page](governor.md#cyan-skillfish-governor-smu-config); this page does not repeat them.

To lower power draw, the simplest change is a lower `max` in `[frequency-range]` (this value is an example, not a tested setting):

```toml
[frequency-range]
min = 1000
max = 1500
```

Edit with `sudo nano /etc/cyan-skillfish-governor-smu/config.toml`, then restart the service:

```bash
sudo systemctl restart cyan-skillfish-governor-smu
```

### Manual Frequency and Voltage (Advanced)

Stop the governor first, otherwise it overwrites your values. A wrong value can crash the system, so test before putting it in the governor config:

```bash
sudo systemctl stop cyan-skillfish-governor-smu
echo "vc 0 1800 950" | sudo tee /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
echo "c" | sudo tee /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
```

!!!danger "Never force GPU clocks (power_dpm_force_performance_level, pp_dpm_sclk, amdgpu_force_sclk)"
    On gfx1013, forcing a GPU clock wedges the whole board — not just the GPU: no ping, no SSH, and nothing inside the OS recovers it; only a mains power cycle brings it back (see [Power-Cycle Recovery](power-recovery.md)). Hit on kernel `7.3.4-skillfishos`, PMFW 88.6.0, `skillfish-vf-governor` active, `power_dpm_force_performance_level` at `auto` (2026-11-16): `echo 2500 > /sys/kernel/debug/dri/0/amdgpu_force_sclk` wedged the node, and `echo 2100 > /sys/kernel/debug/dri/0/amdgpu_force_sclk` (a clock DPM selects by itself under load) wedged it again; `echo high > /sys/class/drm/card0/device/power_dpm_force_performance_level` had hung the board the same way earlier. These writes (and a clock written to `pp_dpm_sclk`) land in `cyan_skillfish_set_soft_freq_limited_range()` / `set_performance_level()` → `smu_cmn_send_smc_msg_with_param(SMU_MSG_ForceGfxFreq, freq)`, which does not return on this firmware — and the SMU owns power for the whole SoC. The guard kernel `7.3.4-skillfishos-b` makes both return `-EOPNOTSUPP` unless booted with `amdgpu.bc250_allow_force_sclk=1`. Set clocks through the governor instead.

    Tested by: @ebowwa. BC-250, kernel 7.3.4-skillfishos (PMFW 88.6.0), skillfish-vf-governor active, 2026-11-16.

---

## Undervolting for Power Savings

Lower voltage at the same clock means less power and heat, with no performance loss if the board stays stable. Edit the voltages of the `[[safe-points]]` entries in the governor config.

Conservative starting point:

| Frequency | Stock voltage | Undervolt target |
|-----------|---------------|------------------|
| 1000 MHz | 700 mV | 700 mV (no change) |
| 1500 MHz | 900 mV | 850 mV |
| 2000 MHz | 1000 mV | 950 mV |

Procedure:

1. Lower a point in the governor config and restart the service.
2. Test for 30+ minutes with a game or a GPU benchmark such as `vkmark`, watching for crashes, artifacts and black screens.
3. If stable, lower the voltage another 25 mV. If unstable, raise it 25 mV and keep that as your minimum.

Voltage is not linear in frequency and every chip differs (silicon lottery), so test each point; do not guess one from its neighbours. Never go below 700 mV. For 2230 MHz, start at 1050 mV, see [Air-Cooled Conservative](../bios/overclocking.md#air-cooled-conservative).

### CPU Undervolting

The CPU is undervolted through the SMU with `bc250-detect` from [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc). Its README gives `bc250-detect --frequency 3500 --vid 1000 --keep` to stay at the stock 3.5 GHz with a 1000 mV core voltage limit, against about 1180 mV stock at that clock. Installation, limits, and why the GPU governor must be stopped first are on the [overclocking page](../bios/overclocking.md#cpu-overclocking-undervolting-smu-tool).

---

## Idle Power

1. **Install the governor.** Idle drops from 85-105 W (GPU locked at 1500 MHz) to 65-85 W (GPU at its 1000 MHz minimum). See [Governor installation](governor.md#installation). The shipped default already idles at 1000 MHz; going lower needs a custom lower `min` and a matching low safe point.
2. **Install the ACPI fix** for CPU idle states and frequency scaling. Without it the CPU has no cpufreq interface and `cpupower frequency-set` does nothing. Steps: [ACPI Fix Installation](governor.md#acpi-fix-installation) (works on stock 6-core and unlocked 8-core boards). Then pick a CPU governor:

    ```bash
    echo schedutil | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
    ```

    Other choices: `conservative`, `ondemand`, `userspace`, `powersave`, `performance`.

---

## Measuring Power

**Software:** `sensors` shows GPU voltage (`vddgfx`), temperature (`edge`) and GPU power (`PPT`), see [Sensors and Monitoring](sensors.md).

```bash
watch -n 1 'sensors | grep -A 4 amdgpu'                                   # live GPU power and temperature
cat /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage   # current voltage/frequency table
cat /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_dpm_sclk         # clock levels, * is active
```

For overlays and graphs see [CoolerControl](sensors.md#coolercontrol) and [MangoHud](sensors.md#mangohud).

**Wall power:** `PPT` is GPU chip power only. For total draw including PSU losses use a smart plug with power metering (for example Tasmota-based) or a plug-in watt meter such as a Kill A Watt.

---

## Power-Related Stability Issues

**Random shutdowns under load** (power loss, no error message). Causes: PSU too small or tripping overcurrent protection, or voltage too low for the frequency. Lower `max` in `[frequency-range]`, raise the voltage of the top `[[safe-points]]` entry, or use a PSU of 300 W+ on a single 12 V rail.

**Fan speed swings or fans slowing under load.** The PSU may not hold 12 V under load (12 V rail should deliver 20 A or more). Check the 8-pin connector seating, use a bigger PSU, or cut power with undervolting.

**Crashes, artifacts or black screen flashes.** Voltage too low for the set frequency, or an unstable undervolt. Raise the `voltage` of the affected `[[safe-points]]` entries in 25 mV steps until stable.

**High idle power (above 100 W).** The governor is not running or the GPU is stuck at max:

```bash
systemctl status cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu
cat /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_dpm_sclk   # should show lower levels at idle
```

**Throttling after long sessions (above 85°C).** Improve cooling (see [Cooling Solutions](../hardware/cooling.md)), lower the maximum frequency, raise the fan speed or repaste. As a temporary workaround only, you can pin the clock so the governor does not ramp up and down:

```toml
[frequency-range]
min = 2000
max = 2000
```

---

## Swap and ZRAM

The BC-250 has about 8 GB of usable system RAM (with 512 MB dynamic VRAM). ZRAM conflicts with the dynamic VRAM allocation and causes crashes in memory-hungry games (for example RDR2, Company of Heroes 3). The recommended setup is no ZRAM, a disk swap file, zswap with lz4 and `vm.swappiness=180`. With zswap, a swappiness above the default 60 makes the kernel compress and swap pages instead of dropping file caches. zswap eventually writes to the swap file, so avoid it on slow storage. Other ZRAM details: [ZRAM conflicts](../troubleshooting/stability.md#zram-conflicts).

Approach based on [NexGen3D's SteamMachine script](https://github.com/NexGen-3D-Printing/SteamMachine).

**Bazzite (rpm-ostree):**

```bash
# 1. Disable zram
echo "" | sudo tee /etc/systemd/zram-generator.conf

# 2. Create a 16-32 GB swap file (see https://docs.bazzite.gg/Advanced/swapfile/)
sudo btrfs filesystem mkswapfile --size 16G /swap/swapfile
sudo swapon /swap/swapfile
echo '/swap/swapfile none swap defaults 0 0' | sudo tee -a /etc/fstab

# 3. Enable lz4 compression in the initramfs
rpm-ostree initramfs --enable \
  --arg=--add-drivers \
  --arg=lz4 \
  --arg=--add-drivers \
  --arg=lz4_compress

# 4. Enable zswap
rpm-ostree kargs --append-if-missing="zswap.enabled=1 zswap.max_pool_percent=25 zswap.compressor=lz4"

# 5. Reboot, then set swappiness (persistent)
systemctl reboot
echo 180 | sudo tee /proc/sys/vm/swappiness
echo 'vm.swappiness=180' | sudo tee -a /etc/sysctl.d/99-swap.conf
```

**Fedora (dnf):**

```bash
# 1. Disable zram
sudo systemctl stop zram-swap
sudo systemctl disable zram-swap

# 2. Create a swap file
sudo dd if=/dev/zero of=/swapfile bs=1G count=16
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap defaults 0 0' | sudo tee -a /etc/fstab

# 3. Enable zswap
echo 'zswap.enabled=1 zswap.max_pool_percent=25 zswap.compressor=lz4' >> /etc/default/grub
sudo grub2-mkconfig -o /boot/grub2/grub.cfg

# 4. Set swappiness
echo 'vm.swappiness=180' | sudo tee /etc/sysctl.d/99-swap.conf
sudo sysctl -p /etc/sysctl.d/99-swap.conf
```

Verify after a reboot:

```bash
grep -r . /sys/module/zswap/parameters/   # zswap active
swapon --show                             # swap file present
cat /proc/sys/vm/swappiness               # 180
```

---

## Recommended Settings

- **Balanced (gaming):** the shipped governor defaults (`[frequency-range]` 1000 to 1850 MHz, `[load-target]` 0.65/0.50, shipped `[[safe-points]]`).
- **Low power:** lower `max` in `[frequency-range]` (for example 1500) so the GPU stays in the low part of the curve.
- **Maximum performance:** raise `max` and add curve points above 2000 MHz to the shipped curve (do not replace it), as in the [governor tip](governor.md#cyan-skillfish-governor-smu-config). Start the 2230 MHz point at 1050 mV and tune per board.

After any change, check idle power, the temperature under load (below 85°C) and stability over a 30+ minute game or benchmark.

!!!warning "Safety limits"
    Keep voltage within the [overclocking limits](../bios/overclocking.md), do not run hours-long stress tests at maximum power, and do not combine high voltage with temperatures above 85°C. Fix cooling before chasing clocks.
