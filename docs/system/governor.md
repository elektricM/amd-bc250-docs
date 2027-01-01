# GPU Governor Setup

Without a governor the BC-250 GPU stays locked at 1500 MHz: it cannot reach 2000 MHz and idles at higher power (85-105 W instead of 65-85 W with a governor). A governor scales the GPU clock and voltage with load (about 1000 MHz idle, 2000 MHz or more under load). Install one on every BC-250 Linux setup.

!!!danger "Minimum voltage: 700 mV"
    Never set a GPU voltage below 700 mV. It locks the GPU to 1500 MHz and defeats the governor.

!!!tip "ACPI fix: recommended"
    [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) fixes CPU idle states (C-states) and adds CPU frequency scaling (P-states, 800 MHz to 3.2 GHz). It is not needed for the GPU governor, but it lowers CPU idle power. Steps: [ACPI Fix Installation](#acpi-fix-installation).

## Governor Options

Use **Cyan-Skillfish Governor SMU**. The other two are only for existing setups.

### Cyan-Skillfish Governor SMU (Recommended)

- Developer: filippor / Magnap. Repository: [filippor/cyan-skillfish-governor (smu branch)](https://github.com/filippor/cyan-skillfish-governor/tree/smu)
- Service: `cyan-skillfish-governor-smu`. Config: `/etc/cyan-skillfish-governor-smu/config.toml`
- Sets clocks through SMU firmware calls, so it needs **no kernel frequency range patch** on any distro.
- Packages: AUR (`cyan-skillfish-governor-smu`) and COPR (`filippor/bazzite`); `.deb` and tarball for other distros.

!!!tip "Use the latest release"
    Install the newest [release](https://github.com/filippor/cyan-skillfish-governor/releases). Since v0.4.15 the governor starts only after amdgpu registers the GPU, which fixes a service that does nothing right after boot on older versions.

### Cyan-Skillfish Governor TT (Alternative)

- Developer: filippor (based on Magnap's work). Repository: [filippor/cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor)
- Service: `cyan-skillfish-governor-tt`. Config: `/etc/cyan-skillfish-governor-tt/config.toml`
- Multi-step governor with thermal throttling. It needs the kernel frequency range patch, which current Bazzite kernels lack (see [Bazzite Setup](../linux/bazzite.md#prebuilt-bc-250-images-optional)). Packages: COPR (`filippor/bazzite`) and AUR.

!!!warning "Service renamed on 2025-12-13"
    The service was `cyan-skillfish-governor` and the config folder `/etc/cyan-skillfish-governor/`. When upgrading from the old name, copy your config:

    ```bash
    sudo cp /etc/cyan-skillfish-governor/config.toml /etc/cyan-skillfish-governor-tt/config.toml
    ```

### Oberon Governor (Legacy)

Two-state governor (1000 MHz idle, 2000 MHz load) by mothenjoyer69 / TuxThePenguin0, COPR `@exotic-soc/oberon-governor`, [repository](https://gitlab.com/mothenjoyer69/oberon-governor). No longer recommended, see [Migrating from Oberon](#migrating-from-oberon-governor).

### Other tools

- [NexGen3D SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine): Bazzite setup script that installs the SMU governor, swap/zram and CPU mitigations.
- [PS5GPU-BC250](https://github.com/ZEROAESQUERDA/PS5GPU-BC250): Qt GUI to set GPU clocks, voltage and limits by hand. Stop any other governor first (SMU, TT or Oberon), two frequency controllers at once conflict.

---

## Installation

### Option 1: COPR / Package Manager (Easiest)

Run these in a terminal.

**Fedora:**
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
# After the reboot:
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

**Arch/CachyOS (AUR):**
```bash
yay -S cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

For the TT governor, use the same commands with `cyan-skillfish-governor-tt` (Fedora/Bazzite and Arch/CachyOS only, kernel patch required).

!!!warning "Check the GPU card number"
    The governor may target `card0` or `card1`. Find the BC-250 with `ls -la /sys/class/drm/ | grep card`. If the settings do not apply, set the correct card in the config.

### Option 2: Debian/Ubuntu/Generic Linux (.deb or release tarball)

Every release on the [releases page](https://github.com/filippor/cyan-skillfish-governor/releases) carries a `.deb` (since v0.4.10) next to the tarball. On Debian and Ubuntu:

```bash
# Download the latest cyan-skillfish-governor-smu_*_amd64.deb, then:
sudo apt install ./cyan-skillfish-governor-smu_*_amd64.deb   # also enables and starts the service
```

On other distributions use the tarball:

```bash
# Download the latest cyan-skillfish-governor-smu-*-x86_64-linux.tar.gz, then:
tar -xf cyan-skillfish-governor-smu-*-x86_64-linux.tar.gz
cd cyan-skillfish-governor-smu-*/
sudo ./scripts/install.sh
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

### Option 3: Build from Source

See [filippor/cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor) for build instructions. The SMU variant is on the `smu` branch and builds with `cargo build --release`.

## Configuration

### SMU Config { #cyan-skillfish-governor-smu-config }

**Config file:** `/etc/cyan-skillfish-governor-smu/config.toml`. Edit it with `sudo nano /etc/cyan-skillfish-governor-smu/config.toml`.

The `smu` branch uses a section-based TOML file. The block below is the shipped `default-config.toml`, every key annotated. A fresh COPR, `.deb` or tarball install puts it at the path above. Package upgrades keep an existing file, so an older install can lack newer keys (they take built-in defaults), and `scripts/install.sh` run from a source checkout installs the repo's own `config.toml` with different values. If your file differs from this page, trust your file; anything you have not consciously tuned is fine as it is.

**Defaults at a glance:** `[load-target]` `upper = 0.65`, `lower = 0.50` (fractions, not percents); `[frequency-range]` `min = 1000`, `max = 1850` MHz; safe points from 500 MHz/700 mV to 2000 MHz/960 mV. If you omit the load keys the daemon uses `upper` 0.95 and `lower` = upper minus 0.15. Overclock profiles of 2000 to 2300 MHz are user configuration, not defaults.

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
# points up to 2400 MHz. See the tip below for raising the ceiling.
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

!!!tip "Raising the ceiling past 2000 MHz"
    The shipped curve stops at 2000 MHz. To go higher, add `[[safe-points]]` entries (for example 2150 and 2200 MHz). The right voltage is board-specific because GDDR6 and SoC bins vary: some 40 CU boards hold 2150-2200 MHz at a flat 1000 mV under sustained load, others need about 1025 mV at 2150 and 1050 mV at 2200.

    1. Start with a flat 1000 mV at the top of the curve.
    2. Run a sustained Vulkan workload for 10+ minutes: `memtest_vulkan` (stresses VRAM, works headless), `llama-bench` (compute) or a game.
    3. If it crashes, hangs or shows memory errors, raise the top point by 15-25 mV and rerun. Do not go past 1075 mV at 2200 MHz; drop the top frequency instead.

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

### TT Config

**Config file:** `/etc/cyan-skillfish-governor-tt/config.toml`. Same section-based schema as `smu`, without the SMU-only `[gpu-usage]`, `[gpu]` and `[dbus]` sections (TT goes through sysfs). The keys are explained in the SMU block above.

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

## Verification

Check the service (use `-tt` instead of `-smu` if that is what you installed):

```bash
systemctl status cyan-skillfish-governor-smu   # should show: active (running)
cat /sys/class/drm/card0/device/pp_dpm_sclk    # * marks the active clock
```

At idle the clock should sit near 1000 MHz. Start a game or benchmark and it should climb to 2000 MHz or more. For live graphs see [CoolerControl](sensors.md#coolercontrol) and [MangoHud](sensors.md#mangohud), or:

```bash
watch -n 1 'cat /sys/class/drm/card0/device/pp_dpm_sclk'
```

## Troubleshooting

### Governor Not Starting, or Frequency Stuck at 1500 MHz

The governor is not running, its config is missing or wrong, or it is not installed. Check, replacing `-smu` with `-tt` if needed:

```bash
which cyan-skillfish-governor-smu
ls -l /etc/cyan-skillfish-governor-smu/config.toml   # if missing, reinstall
sudo systemctl status cyan-skillfish-governor-smu
sudo journalctl -u cyan-skillfish-governor-smu --no-pager -n 20
```

Then enable and restart it:

```bash
sudo systemctl enable cyan-skillfish-governor-smu
sudo systemctl restart cyan-skillfish-governor-smu
```

If the service does nothing right after boot, update to the latest release (see the tip under [Governor Options](#governor-options)).

### Governor Does Not Start Again After It Crashed or Was Killed

With `fix-metrics = true` (the default), version 0.4.15 cannot restart after a crash or a `kill -9`. The log shows `gpu_metrics: move_mount() failed: No such file or directory`, and the GPU stays at the last clock and voltage that was set. Reboot to recover. A normal `systemctl stop` or `restart` is not affected. A fix is proposed in [#41](https://github.com/filippor/cyan-skillfish-governor/pull/41) (2026-12-22, not merged yet).

### Migrating from Oberon Governor

```bash
# Stop and disable oberon
sudo systemctl stop oberon-governor
sudo systemctl disable oberon-governor

# Remove the package (use the line for your distro)
sudo dnf remove oberon-governor              # Fedora
sudo pacman -R oberon-governor               # Arch
rpm-ostree uninstall oberon-governor         # Bazzite (reboot afterwards)

# Remove the old config
sudo rm -f /etc/oberon-config.yaml

# Install the replacement (Fedora; see Installation for other distros)
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

Verify: `cat /sys/class/drm/card0/device/pp_dpm_sclk` should show 1000 MHz at idle, not 1500 MHz. Your GPU may be `card1`, check with `ls /sys/class/drm/`.

### Black Screen on GPU Reset (Governor Running)

If the GPU crashes during a game while the governor is running, the screen can stay black and only a hard reboot recovers it, because the governor keeps writing to sysfs during the reset. Stop the governor before crash-prone games (`sudo systemctl stop cyan-skillfish-governor-smu`) and use stable voltage and frequency settings. Full workaround: [Black Screen on GPU Reset](../troubleshooting/stability.md#black-screen-on-gpu-reset-governor-running).

### System Crashes with Governor

Crashes when the GPU clock changes come from heat, too little voltage for the frequency, or an unstable overclock. If the board stops dead at a low temperature with nothing in the log, read [Sudden Hangs Under Graphics Load](#sudden-hangs) first. Otherwise work through these in order:

**1. Check temperatures first.** This is almost always the real cause on stock cooling.

```bash
sensors   # GPU edge should stay below 90 °C under sustained load; 95 °C+ is thermal throttle
```

At 95-100 °C the fix is cooling (fans, repaste, airflow), not voltage. Extra voltage when thermal-limited makes it worse.

**2. Lower the maximum frequency** if cooling is at its limit: delete the high-frequency `[[safe-points]]` blocks (for example 2150 and 2200) so the curve ends at 2000 MHz / 1000 mV, then restart the service.

**3. Only then add voltage.** If temperatures are fine and it still crashes at 2150-2200 MHz, try +25 mV on the top point only (for example `voltage = 1025` at 2200 MHz). More than that rarely helps and mostly adds heat; drop the top point and live with 2 GHz instead.

### Idle Voltage Stays High After Restarting the Governor

Restarting `cyan-skillfish-governor-smu` at the moment a GPU load stops can leave the GPU at a load voltage while idle. On one board it stayed at 824 mV and 58 W. Restarting the service again, with the GPU idle, brought it to 699 mV and 35 W. Check with `sensors` (`vddgfx` and `PPT`).

*One board, kernel 7.1.3, 40 CU, 2026-12.*

### Governor High CPU Usage

Normal usage is 0.9-1.3% CPU for both SMU and TT. Above 2%, raise the polling interval in `/etc/cyan-skillfish-governor-smu/config.toml` (microseconds) and keep `adjust` at about 400 times `sample`:

```toml
[timing.intervals]
sample = 1000
adjust = 400_000
```

Then restart the service and read the log with `sudo journalctl -u cyan-skillfish-governor-smu -f`.

### Sudden Hangs Under Graphics Load { #sudden-hangs }

The picture freezes or goes black, the network is gone, the log usually shows no GPU error, and only cutting the power helps. It happens when a game or benchmark starts or changes load, at normal temperatures. Two projects published measurements in December 2026, each from its own board. The last row is a single hang on a third board:

| Source | Setting | Result |
|---|---|---|
| [BC-250 study](https://kerneltainted.github.io/BC-250-study/) (40 CU) | GPU 2200 MHz at 975 mV, CPU overclocked to 3700 MHz and undervolted | 2 hangs in 27 `vkmark` runs, at 41-45 °C |
| Same board | GPU 2000 MHz at 900 mV, same CPU setting | 1 hang in 70 runs |
| Same board | GPU 2200 MHz at 975 mV, CPU at 3500 MHz with a smaller undervolt | 0 hangs in 70 runs |
| Same board | GPU 2000 MHz at 900 mV, CPU at 3500 MHz with a smaller undervolt | 0 hangs in 175 runs |
| [SkillFishOS](https://github.com/MTSistemi/SkillFishOS/pull/172) | 2100 MHz at 1110 mV | Hung on the second climb from idle, 2 times out of 2, at 46-48 °C |
| Same board | 2100 MHz at 1060 or 1075 mV | No hang in 84 and 116 climbs |
| One owner's board, 40 CU and 8 cores | 2200 MHz at 1045 mV | Hung once, 15 seconds into Superposition |

Nobody knows the cause yet. The study says its counts are too small to blame the GPU or the CPU setting. What you can take from it:

- **More voltage is not always safer.** The SkillFishOS board hung at 1110 mV and not at 1075 mV. Do not go above 1075 mV.
- **Staying below 1075 mV does not prevent it.** The other two boards hung at 900, 975 and 1045 mV.
- **Passing a compute test proves little.** All four graphics hangs in the study came at settings that had passed `memtest_vulkan`, `vkpeak` and `llama-bench`. Test with many runs of a graphics program.
- **Go back in steps.** Set `max` to 2000, then set the CPU to stock. If it still hangs at 1500 MHz, look at the [power supply](../hardware/power.md#psu-requirements).
- **Do not count on the hardware watchdog.** It was armed for 6 of the study's 7 hangs and recovered none.

## Overclocking with Governor

Limits depend on your cooling. Test 30+ minutes of load at each step.

**Step 1: find the maximum stable frequency.** Stop the governor, set a test point by hand, and run a benchmark. If it is stable, try higher; if it crashes, lower the frequency or raise the voltage.

```bash
sudo systemctl stop cyan-skillfish-governor-smu   # or -tt
echo vc 0 1900 950 | sudo tee /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
echo c | sudo tee /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage   # commit
```

On a stock kernel this file accepts 1000 to 2000 MHz only. To test a point outside that range, leave the SMU governor running and use its test mode, which sets one clock (MHz) and voltage (mV) and stops the automatic scaling ([governor README](https://github.com/filippor/cyan-skillfish-governor/tree/smu#testmode-interface)). Restart the service to go back:

```bash
sudo busctl --system call com.cyanskillfish.Governor /com/cyanskillfish/Governor \
  com.cyanskillfish.Governor.TestMode SetTestMode uu 2100 1050
sudo systemctl restart cyan-skillfish-governor-smu   # back to normal
```

**Step 2: add the stable point** to `/etc/cyan-skillfish-governor-smu/config.toml` as a `[[safe-points]]` block:

```toml
[[safe-points]]
frequency = 2100   # your stable test frequency
voltage = 1050     # the voltage that held it
```

**Step 3: restart** with `sudo systemctl restart cyan-skillfish-governor-smu`, then test games and watch temperatures.

Reference points (from earlier community testing, board and cooling dependent):

- 350 MHz and 2200 MHz both work through the SMU governor without the kernel frequency range patch (one board, 2026-12). The 1000-2000 MHz limit of a stock kernel applies to sysfs and to the TT governor. This is the range the governor can set, not a promise of stability: the same board hung once at 2200 MHz with 1045 mV, 15 seconds into a benchmark.
- 2000 MHz at 1000 mV: safe starting point for all boards.
- 2100-2175 MHz at 1025-1050 mV: works on many boards, test thoroughly.
- 2230 MHz at 1060 mV: air cooled, conservative maximum.
- 2300 MHz at 1075 mV: good air cooling (Arctic P12 Max or better).
- Below 1000 MHz is for idle only. One board ran fine at a fixed 500 MHz on the desktop, but the GPU hung after about 20 seconds of a game ([#39](https://github.com/filippor/cyan-skillfish-governor/pull/39)).

For higher clocks and CPU/BIOS overclocking see the [BIOS Overclocking Guide](../bios/overclocking.md).

## CPU Overclocking with bc250_smu_oc

The [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) tool raises the CPU boost ceiling via SMU commands while keeping frequency scaling. Install steps, the `bc250-detect` and `bc250-apply` flags and the tool's limits are on the [overclocking page](../bios/overclocking.md#cpu-overclocking-undervolting-smu-tool).

!!!warning "Stop the SMU governor while you tune"
    Install `stress` first, and stop `cyan-skillfish-governor-smu` before running `bc250-detect` or a manual `bc250-apply`: the governor and these tools drive the same SMU registers.

### Making CPU OC Permanent

```bash
# Test and generate the config
bc250-detect --frequency 3900 --vid 1280 --keep --config /etc/bc250-overclock.conf

# Install as a systemd service
bc250-apply --install /etc/bc250-overclock.conf
sudo systemctl enable bc250-smu-oc
```

The service raises the boost ceiling at boot. With the ACPI P-states below and the `schedutil` governor the CPU scales from 800 MHz at idle to 3900 MHz under load.

!!!warning "Overclocking risks"
    Overclocking can cause instability, crashes and hardware damage. Monitor temperatures and test thoroughly.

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

## See Also

- [BIOS Overclocking Guide](../bios/overclocking.md)
- [Cooling Solutions](../hardware/cooling.md)
- [Sensors and Monitoring](sensors.md)
