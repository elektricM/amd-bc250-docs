# Stability Troubleshooting

Crashes, freezes and random reboots on the BC-250 usually come from the kernel, the governor voltage, cooling, the PSU or BIOS settings that did not stick. Commands run in a terminal.

---

## Quick fixes

- **Whole system freezes or reboots during games:** check the kernel first ([Broken kernel versions](#broken-kernel-versions)), then temperatures and the PSU. See [GPU-related system crashes](#gpu-related-system-crashes).
- **Games crash or run out of memory with 512MB dynamic VRAM:** see [ZRAM conflicts](#zram-conflicts).
- **Freezes after a few minutes or switches itself off:** see [Thermal-related freezes](#thermal-related-freezes) and [Overheating auto-shutoff](#overheating-auto-shutoff).
- **Random reboots under load:** see [Power supply issues](#power-supply-issues).
- **Crashes after overclocking or undervolting:** see [Overclocking instability](#overclocking-instability) and [Voltage-related instability](#voltage-related-instability).
- **Stops dead at a normal temperature when a game starts or changes load, nothing in the log:** see [Sudden Hangs Under Graphics Load](../system/governor.md#sudden-hangs).
- **Weird crashes with a correct setup:** make sure IOMMU is disabled ([IOMMU instability](#iommu-instability)) and CMOS was cleared ([BIOS settings not persisting](#bios-settings-not-persisting)).
- **Freezes or black screen when sleeping or waking:** see [Power state and sleep issues](#power-state-and-sleep-issues).
- **Board completely off the network after a freeze (ping dead, remote login dead):** see [Power-Cycle Recovery](../system/power-recovery.md) — first check remote login again after a few minutes; if the board is still unreachable, cut mains with a smart plug for longer than 30 s and restore. Do not cycle a board that still answers ping.

Check these first, in order:

1. Kernel: not 6.15.0-6.15.6 or 6.17.8-6.17.10 (they cause GPU crashes).
2. CMOS was cleared after the last BIOS flash.
3. IOMMU is disabled in the BIOS.
4. VRAM is 512MB dynamic and ZRAM is not enabled with it.
5. The governor voltage is enough for the frequency.
6. The PSU is sufficient and stable.

---

## System Crashes and Freezes

### GPU-Related System Crashes

If the whole system freezes or crashes under GPU load and needs a hard reboot: on this APU the driver cannot reset a crashed GPU without taking the system down, so any GPU crash is a system crash. Work through these:

1. **Kernel.** Run `uname -r`. Avoid 6.15.0-6.15.6 and 6.17.8-6.17.10. Use the newest stable kernel or the latest 6.18.x LTS (6.18.20 or newer), see [Recommended kernels](../linux/kernel.md#recommended-kernels). If you are on a broken version, fix it before anything else.
2. **Governor voltage.** Run a benchmark such as `vkmark`. If it crashes, the voltage is probably too low for the frequency: raise it by 10-15mV and test again. Low voltage is the most common cause of crashes.
3. **Temperature.** Run `sensors`. Stay below 85°C under load. At 90°C or more the GPU throttles. Some boards freeze at 60-65°C when cooling is poor (see [Thermal-related freezes](#thermal-related-freezes)).
4. **Locked frequency test.** Lock the clock in your governor config (for example `/etc/cyan-skillfish-governor-smu/config.toml`), restart the governor and test:

    ```toml
    [frequency-range]
    min = 1500
    max = 1500
    ```

    ```bash
    sudo systemctl restart cyan-skillfish-governor-smu
    ```

    The voltage follows the `[[safe-points]]` curve, see the [Governor page](../system/governor.md#cyan-skillfish-governor-smu-config). If it is stable locked, the problem is governor tuning.

### Thermal-Related Freezes

Some boards freeze or turn off above roughly 60-65°C (sometimes with a white screen). Watch temperatures under load:

```bash
watch -n 1 sensors
```

Keep the APU edge temperature below 85°C. To improve cooling:

- Use a high static pressure fan (Arctic P12 Pro, see [Cooling Solutions](../hardware/cooling.md)).
- Reapply thermal paste, or use PTM7950, if the paste dried out (typical sign: rapid temperature spikes). See [Thermal Paste Replacement](../hardware/cooling.md#thermal-paste-replacement).
- Check the heatsink contact pressure.

### Overclocking Instability

If you get crashes, artifacts or freezes in benchmarks or games after raising clocks:

1. Run a benchmark until it crashes, then add 10-15mV. Start conservative (2000MHz at 1000mV) and raise the frequency in 50MHz steps.
2. Known trouble spots: around 1000MHz can be wonky (give it more voltage or change the loadline in the BIOS); setting a minimum voltage below 700mV locks the GPU to 1500MHz; at 2230MHz and above there is no single working voltage (silicon lottery), so start at 1050mV (see [Air-Cooled Conservative](../bios/overclocking.md#air-cooled-conservative)).
3. For voltage limits and a worked frequency/voltage table, see [Safe Overclocking Limits](../bios/overclocking.md#safe-overclocking-limits). Every board differs, so test your own.

### Black Screen on GPU Reset (Governor Running)

If a GPU crash leaves the screen black and only a hard reboot recovers it: the governor keeps writing to sysfs while the driver tries to reset the GPU, so the reset never completes. Stop the governor before playing crash-prone games, and start it again afterwards:

```bash
sudo systemctl stop cyan-skillfish-governor-smu
sudo systemctl start cyan-skillfish-governor-smu   # when done
```

Stable voltage and frequency settings make the GPU crash less often in the first place.

*Source: Discord user nohanmv, Feb 26 2026*

### Governor-Related Instability

If you see random crashes when the load changes:

- **Governor not starting:** run `systemctl status cyan-skillfish-governor-smu`. If it fails, it may be installed in the wrong place; reinstall following the guide for your distribution.
- **Crashes on default governor settings:** some boards need a higher minimum voltage. Edit your governor config.
- **Frequency/voltage mismatch (crashes when load rises or falls):** lower `max` in `[frequency-range]`, or raise the `voltage` of the top `[[safe-points]]` entries. Schema and defaults: [Governor page](../system/governor.md#cyan-skillfish-governor-smu-config).

---

## Random Reboots

### Power Supply Issues

A sudden power-off and restart under load points at the PSU or its cabling.

- **Wattage:** the BC-250 draws up to 235W in the heaviest games (see [measured power](../hardware/power.md#measured-power-consumption)). Add 20-30W for fans, storage and peripherals, so use a 300W PSU or better. The Meanwell LOP-300 is a popular choice, but it gives 300W only with a fan blowing over it (about 11 CFM) and 180W without, see [PSU options](../hardware/power.md#option-1-mean-well-lop-300-12).
- **Voltage stability:** some cheap PSUs cannot hold a stable 12V as the load varies. One user's two units ran fine at 940mV but shut off under load at higher voltages.
- **Connectors:** check the 8-pin PCIe power connector is firmly seated. For custom builds use 16 AWG wire minimum and clean solder joints.

To test, lower max frequency to 1500MHz and voltage to 850mV. If that is stable, power delivery is the problem. A power meter on the PSU input shows how close you are to its limit.

### Overheating Auto-Shutoff

If the board cuts power by itself (no shutdown from the OS), and it happens a roughly fixed time after power-on and sooner when you switch it straight back on, the chip is still hot from the last attempt and a thermal trip is the most likely cause. This is protective behaviour: fix the cooling rather than looking for a setting to disable it.

**Shuts off seconds after power-on, right after heatsink work**

After a repaste, pad change or fin work, the usual cause is that the heatsink no longer sits properly on the APU die. With the heatsink off, check:

1. **Pad thickness under the heatsink.** Replace the pads between the board and the heatsink with the same thickness as the ones you took off. A pad thicker than the gap holds the heatsink off the die. One community report puts the heatsink-side pads at 1.5 mm and the underside ones at 2 mm (Discord, September 2025); measure your own old pads rather than relying on that.
2. **Paste imprint.** Apply paste, mount the heatsink, take it off again and look at the die. No imprint, or one that does not cover the die, means no contact.
3. **Thermal putty.** Community reports mention putty on some small components under the heatsink as well as pads. Put the same amount back where it was; missing or stacked material changes the height too.
4. **Screw pressure.** Tighten the four heatsink screws evenly in an X pattern, without cranking them down.
5. **Fan.** Confirm the fan spins during those seconds. The stock heatsink is passive and needs airflow ([Cooling Solutions](../hardware/cooling.md)).
6. **Debris.** If you removed fins, check the board for aluminium fragments before powering on again.

Let the board cool down completely between attempts, and keep each test short.

Missing pads on the underside memory are worth fixing too, but those symptoms show up after 30 to 60 minutes of load, not seconds after power-on. See [Memory Thermal Pad Replacement](../hardware/cooling.md#memory-thermal-pad-replacement).

If it still shuts off on a schedule with the heatsink seated and the fan running, look at [Power Supply Issues](#power-supply-issues).

---

## Kernel Panics

### Broken Kernel Versions - GPU Driver Failures { #broken-kernel-versions }

Kernels 6.15.0-6.15.6 and 6.17.8-6.17.10 break GPU driver support on the BC-250: kernel panics, GPU errors in `dmesg`, crashes under GPU load. Install a working kernel (minimum 6.12; the current pick is in [Recommended kernels](../linux/kernel.md#recommended-kernels)).

**Arch/Manjaro**

```bash
sudo pacman -S linux                          # newest stable, check it is not in a broken range
sudo pacman -S linux-lts linux-lts-headers    # or LTS (check it is 6.18.20 or newer)
sudo grub-mkconfig -o /boot/grub/grub.cfg
```

**Fedora**

```bash
sudo dnf install kernel-6.18.*                # latest 6.18.x LTS (6.18.20 or newer)
sudo grubby --set-default /boot/vmlinuz-6.18.*
```

**CachyOS**: choose the LTS kernel during installation, or install it afterwards:

```bash
paru -S linux-cachyos-lts linux-cachyos-lts-headers
```

Reboot into the new kernel and confirm it with `uname -r`; if the boot menu still picks the old one, choose the new entry in the GRUB menu ([how](../linux/basics.md#pick-an-older-kernel-or-roll-back)). **Debian/Ubuntu:** kernel choice follows the distribution, so check the available version first (`apt policy linux-image-amd64`) and see [Kernel](../linux/kernel.md#recommended-kernels). **Bazzite:** if an update broke things, run `rpm-ostree rollback` and reboot.

To check for GPU errors, run `sudo dmesg | grep -i "amdgpu\|gpu\|drm"` (more log commands: [Read logs](../linux/basics.md#read-logs)). "GPU reset failed" points to a kernel version problem. If it will not boot at all, see [Kernel panic on boot](boot.md#kernel-panic-on-boot).

### ACPI Errors on Boot

If the live USB boots with ACPI errors, stays up a few seconds, then crashes with a black or green screen: clear CMOS and reset the BIOS to defaults. If that does not help, reflash the BIOS in case it is corrupted ([BIOS Recovery](../bios/recovery.md)).

---

## Voltage-Related Instability

Signs: artifacts in games (textures going black or missing), random crashes under load, freezes when the GPU frequency changes.

**Finding your minimum voltage:** start at a safe 1000mV and lower it in 25mV steps, testing each for 30 minutes of gaming or a benchmark. When it crashes, add back 50mV as margin. Alternatively, binary search between 700mV (the minimum) and 850mV and add 25-50mV margin to what you find.

**Limits:** stay within the voltage limits on the overclocking page. More voltage only adds heat. See [Safe Overclocking Limits](../bios/overclocking.md#safe-overclocking-limits).

**Voltage droop:** some boards drop voltage under load. Set a slightly higher base voltage in the governor (for example 1025mV if you need 1000mV effective). Some modified BIOS builds give more headroom against droop.

---

## ZRAM Conflicts with Dynamic VRAM { #zram-conflicts }

ZRAM (compressed swap in RAM) conflicts with the 512MB dynamic VRAM setting and causes memory allocation failures and game crashes. One user's RDR2 crashes stopped after moving to a fixed 10GB CPU / 6GB GPU split; another stopped crashes by setting the ZRAM swap to 8GB. Pick one:

**Option 1: disable ZRAM (recommended for gaming)**

```bash
# Fedora and other zram-generator setups
sudo swapoff /dev/zram0
sudo systemctl disable systemd-zram-setup@zram0.service

# Other distributions with a zram-swap service
sudo systemctl stop zram-swap
sudo systemctl disable zram-swap
```

**Option 2: use a fixed VRAM split.** Enter the BIOS (usually **Del** or **F2**), go to AMD CBS, UMA Frame Buffer Size, and change from Auto (512MB) to a fixed split. Examples: 10GB CPU / 6GB GPU (gaming), 12GB CPU / 4GB GPU (general use), 8GB CPU / 8GB GPU (balanced). See the [VRAM guide](../bios/vram.md).

**Option 3: shrink ZRAM.** Edit `/etc/systemd/zram-generator.conf`, for example:

```ini
[zram0]
zram-size = 4096   # 4GB instead of 8GB (or: ram / 4 instead of ram / 2)
```

---

## Memory Errors and RAM Issues

### Insufficient RAM Crashes

Symptoms: games crash with "low system RAM" errors, the system becomes unresponsive when memory fills, the OOM killer fires.

Typical causes are BIOS settings that did not stick (the 512MB dynamic setting reverts to a fixed 4GB or 8GB split, leaving only 8-12GB for the system) and ZRAM conflicts (above).

1. Check the real allocation with `free -h`. With 512MB dynamic VRAM it should show about 15-15.5GB total. If it shows 10-12GB, the BIOS setting was not applied.
2. Clear CMOS after the BIOS flash, reconfigure, and check that 512MB is still selected after a reboot. It may take 2-3 attempts. See [BIOS Settings Don't Stick](../bios/flashing.md#bios-settings-dont-stick).
3. If you do not use ZRAM, add a traditional swap file:

```bash
sudo dd if=/dev/zero of=/swapfile bs=1G count=8
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap defaults 0 0' | sudo tee -a /etc/fstab   # make permanent
```

### RAM Timing/Frequency Issues

Unstable RAM timings or frequency can corrupt the BIOS and force a reflash. Read [Memory Timing Risks](../bios/overclocking.md#memory-timing-risks) before changing them.

---

## Audio and Video Freezing

- **Audio clicks, pops, stutter:** if DisplayPort audio is silent or pitched down, that is the DP audio clock bug, fixed by a kernel update: see [DisplayPort audio](audio.md). Passive DisplayPort-to-HDMI adapters work; USB audio is the most reliable fallback.
- **Screen freezes, then goes black after about 10 seconds:** check the VRAM allocation, check the governor is running (see [Governor-related instability](#governor-related-instability)), watch GPU temperature, and test at lower resolution and settings.

---

## BIOS-Related Stability Issues

### IOMMU Instability

IOMMU is broken on the BC-250 and causes weird crashes, so keep it disabled. Steps and verification: [IOMMU conflicts](boot.md#iommu-conflicts). If the IOMMU option is not visible, flash the modded BIOS to unlock advanced settings.

### BIOS Settings Not Persisting

Settings appear to save but revert on reboot, VRAM allocation is not applied, or the system is unstable despite a "correct" configuration. The cause is almost always that CMOS was not cleared after a USB BIOS flash. See [BIOS Settings Don't Stick](../bios/flashing.md#bios-settings-dont-stick) for the CMOS clear, the reconfiguration list and how to verify the settings stuck.

### BIOS Corruption from Unstable Settings

If the board will not boot after changing RAM timings or voltages, try a CMOS clear first. If that fails, a hardware reflash is required (CH341A or Raspberry Pi Pico, see the [BIOS recovery guide](../bios/recovery.md)). Prevention: [Memory Timing Risks](../bios/overclocking.md#memory-timing-risks).

---

## Power State and Sleep Issues

### System "Freezes" When Sleeping

The screen goes black when the box suspends and it does not come back. On some boards the power button wakes it; on others nothing does, the network is dead too, and only a power cut recovers it.

The BC-250 only offers `s2idle` (`cat /sys/power/mem_sleep` shows `[s2idle]` and no `deep`), and resume from it does not work reliably on this hardware. After a forced reboot, `journalctl -b -1 -n 5` ending in `PM: suspend entry (s2idle)` with no resume line confirms it hung while suspending. The [display page](display.md#problem-black-screen-after-idle-nothing-wakes-it) has the same diagnosis from the black-screen angle.

**Fix: never let it suspend.** Turning off idle suspend in the desktop's power settings is the first step (GNOME: `gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type 'nothing'`), but on Bazzite it is not enough: Steam Game Mode has its own idle suspend, and Steam's power menu keeps a Sleep entry you cannot remove. Pick one of the two system-wide workarounds below. They are mutually exclusive, because both use the same path, `/etc/systemd/system/suspend.target`; remove one before applying the other.

**Option A: make suspend do nothing.** Masking the sleep targets makes every suspend request fail immediately, whether it comes from the desktop, Game Mode or Steam's menu:

```bash
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
```

Revert with `sudo systemctl unmask` and the same four targets. Tested by @Weijtmans on Bazzite (Fedora Atomic 43), kernel 6.17.7-ba29 ([#55](https://github.com/elektricM/amd-bc250-docs/pull/55)).

**Option B: turn Sleep into Shutdown.** If you keep hitting Sleep in Steam's power menu out of console muscle memory, retarget suspend at poweroff so the entry does something predictable instead of hanging the box:

```bash
sudo ln -sf /usr/lib/systemd/system/poweroff.target /etc/systemd/system/suspend.target
sudo systemctl daemon-reload
```

Revert by deleting the symlink and running `daemon-reload` again. Contributed by @tfabris in [#59](https://github.com/elektricM/amd-bc250-docs/issues/59) and confirmed by a second user.

### Native Hibernation (S4) Hangs on Freeze or Resume

Hibernation (S4) writes RAM to disk and powers the board off, so it does not use the broken `s2idle` suspend. It worked on one BC-250, twice in a row, after the two changes below. Before them, that board hung in two places:

- **While hibernating:** the board stayed on with a blinking red LED. The next boot logged `PM: Image not found (code -22)` and `Previous system reset reason [0x40010400]: a parity error occurred`.
- **On resume:** it hung after the root disk was unlocked.

**Before you start:**

- Set up hibernation itself: swap on disk (ZRAM does not count) and the `resume=` kernel parameter. See the [Arch Wiki](https://wiki.archlinux.org/title/Power_management/Suspend_and_hibernate#Hibernation). On Omarchy, `omarchy hibernation setup` does this.
- If you masked the sleep targets (Option A above), run `sudo systemctl unmask sleep.target hibernate.target`. Suspend stays masked.
- If you added `amdgpu` to the initramfs yourself (`MODULES=(amdgpu)` or `add_drivers`), remove it.
- Close games and other large programs first. If there is not enough free memory for the image, hibernation stops and the GPU may not come back (error `-62`) until you cut the power. Seen on one BC-250, also with `reset_method=3` ([drm/amd 6402](https://gitlab.freedesktop.org/drm/amd/-/issues/6402)).
- Keep a second boot entry, and save your work before each test. If a resume hangs, cut the power: the board then boots normally, but the saved session is lost.

**Changes (Arch / mkinitcpio, tested on BIOS P3.00, kernel `7.3.10-6-omarchy`, Omarchy 4.6, LUKS + Btrfs swapfile + Limine UKI):**

1. Add `amdgpu.reset_method=3` to your [kernel command line](../linux/basics.md#add-a-kernel-parameter). On Omarchy: `sudo omarchy-boot-cmdline set amdgpu-reset-method amdgpu.reset_method=3`.
2. Remove `kms` from `HOOKS` in `/etc/mkinitcpio.conf`, so that `amdgpu` loads after the resume and not before it. Omarchy sets `HOOKS` in `/etc/mkinitcpio.conf.d/00-omarchy-hooks.conf`, which overrides that file. There, create `/etc/mkinitcpio.conf.d/90-no-kms.conf` instead:

    ```bash
    HOOKS=($(printf '%s\n' "${HOOKS[@]}" | grep -vx kms))
    OMARCHY_SPLASH_NO_KMS=1
    ```

3. Rebuild the initramfs (`sudo mkinitcpio -P`, or `sudo omarchy-boot-rebuild` on Omarchy) and reboot once before you hibernate.

To undo it, remove the parameter, put `kms` back and rebuild.

On dracut distributions such as Fedora, step 2 would be `omit_drivers+=" amdgpu "` in a file in `/etc/dracut.conf.d/`. That is not tested on a BC-250 yet.

**Why `reset_method=3`:** it selects the MODE2 reset, for which the driver has [no function on this chip](https://github.com/torvalds/linux/blob/v7.3/drivers/gpu/drm/amd/pm/swsmu/smu11/cyan_skillfish_ppt.c), so nothing is reset. The default is MODE1 ([nv.c](https://github.com/torvalds/linux/blob/v7.3/drivers/gpu/drm/amd/amdgpu/nv.c)). Why the default hangs is not known: mainline 7.3 has [no MODE1 function](https://github.com/torvalds/linux/blob/v7.3/drivers/gpu/drm/amd/amdgpu/psp_v11_0_8.c) for this chip either.

On a follow-up test on kernel `7.4.0-1-omarchy` with `kms` removed and **no** `amdgpu.reset_method=3` (`reset_method=-1`), the driver logged `MODE1 reset` → `GPU mode1 reset` → `GPU psp mode1 reset` → `SMU is resumed successfully!`, and all tested `6c/12t` cycles passed (stock `24 CU`, `1800 MHz`, `2000 MHz`, `40/40 CU`, and combined `40/40 CU` + `2000 MHz`). Both runtime `pp_od_clk_voltage` overclocks and `umr` WGP/CU routing (`40/40 CU`) reset to stock (`1500 MHz / 837 mV` and `24/40 CU`) after S4 resume because the board cold-boots; re-apply them from a `/usr/lib/systemd/system-sleep/` `post` hook if you want them to persist. Also note that `Previous system reset reason [0x40080400]: a parity error occurred` appeared on that board even after a clean `sudo reboot`, so that bit alone does not always indicate a hibernate hang.

**Log of a working resume** (`journalctl -b 0`, default `HibernateMode=platform`). Tested by: @Klebiano, one board.

```text
PM: hibernation: Allocated 1533808 pages for snapshot
PM: hibernation: Allocated 6135232 kbytes in 1.11 seconds (5527.23 MB/s)
amdgpu 0000:01:00.0: MODE2 reset
amdgpu 0000:01:00.0: SMU is resuming...
amdgpu 0000:01:00.0: SMU is resumed successfully!
PM: hibernation: hibernation exit
System returned from sleep operation 'hibernate'.
```

**If using the 8c/16t CPU core unlock:**

The `SMU 0x98` core unlock (`0x77 -> 0xFF`) is volatile and only takes effect after a warm reset. After S4 powers the board off, the cold boot brings up only **12 threads** (`0x77`). Trying to resume a **16-thread** hibernation image on that 12-thread kernel froze at login/resume and required a hard reset (tested on one BC-250, kernel `7.4.0-1-omarchy`).

On Arch Linux (`mkinitcpio` with the busybox `udev` hook), an early initramfs hook placed right after `udev` — **before** `encrypt` and `resume` — solves both cold boot and S4 resume without a BIOS flash or a second LUKS prompt. It sends `SMU 0x98` via `setpci` (`pciutils`), verifies `0xFF`, and performs one warm reset before touching LUKS or the swapfile image (bypass with `bc250.no_cpu_unlock=1`).

??? note "Arch Linux (`mkinitcpio` / `udev`) — `bc250-cpu-unlock` hook"

    1. Create `/etc/initcpio/install/bc250-cpu-unlock`:

        ```bash
        #!/bin/bash

        build() {
            add_binary /usr/bin/setpci
            add_runscript
        }

        help() {
            cat <<HELPEOF
        Unlocks the 2 factory-disabled CPU cores on AMD BC-250 (6c/12t -> 8c/16t)
        via SMU message 0x98 before LUKS unlock and hibernation resume. Performs a
        single warm reset when the cold-boot core mask is 0x77 so the resume kernel
        boots with all 16 threads present. Bypass with bc250.no_cpu_unlock=1.
        HELPEOF
        }
        ```

    2. Create `/etc/initcpio/hooks/bc250-cpu-unlock` (pure POSIX `ash`, `pciutils` required for `setpci`):

        ```sh
        #!/usr/bin/ash

        _bc250_smn_read() {
            setpci -s 0000:00:00.0 "B8.L=$1" >/dev/null 2>&1 || return 1
            setpci -s 0000:00:00.0 BC.L 2>/dev/null
        }

        _bc250_smn_write() {
            setpci -s 0000:00:00.0 "B8.L=$1" >/dev/null 2>&1 || return 1
            setpci -s 0000:00:00.0 "BC.L=$2" >/dev/null 2>&1
        }

        _bc250_rsp_done() {
            case "$((0x$1))" in
                1|252|253|254|255) return 0 ;;
            esac
            return 1
        }

        run_hook() {
            # Escape hatch via kernel cmdline
            case " $(cat /proc/cmdline 2>/dev/null) " in
                *" bc250.no_cpu_unlock=1 "*)
                    echo "bc250-cpu-unlock: disabled via cmdline"
                    return 0
                    ;;
            esac

            # Already booted with all 16 threads (8c/16t)
            [ "$(cat /sys/devices/system/cpu/present 2>/dev/null)" = "0-15" ] && return 0
            [ -x /usr/bin/setpci ] || return 0
            [ -r /sys/bus/pci/devices/0000:00:00.0/config ] || return 0

            # Cyan Skillfish / BC-250 SMN registers
            mask_reg="0115a870"
            q3_cmd="03b10a20"
            q3_rsp="03b10a80"
            q3_arg="03b10a88"
            q3_arg_hi="03b10a8c"
            msg_unlock="00000098"

            before="$(_bc250_smn_read "$mask_reg")" || return 0
            [ -n "$before" ] || return 0
            lo=$((0x$before & 0xFF))

            # Only write on stock 0x77 mask; never loop on 0xFF or unknown values
            [ "$lo" -eq 119 ] || return 0

            i=0
            while [ "$i" -lt 6 ]; do
                rsp="$(_bc250_smn_read "$q3_rsp")" || return 0
                [ -n "$rsp" ] && _bc250_rsp_done "$rsp" && break
                sleep 1
                i=$((i + 1))
            done

            _bc250_smn_write "$q3_rsp" "00000000" || return 0
            _bc250_smn_write "$q3_arg" "$mask_reg" || return 0
            _bc250_smn_write "$q3_arg_hi" "00000000" || return 0
            _bc250_smn_write "$q3_cmd" "$msg_unlock" || return 0

            ok=0
            i=0
            while [ "$i" -lt 6 ]; do
                rsp="$(_bc250_smn_read "$q3_rsp")" || return 0
                if [ -n "$rsp" ] && _bc250_rsp_done "$rsp"; then
                    [ "$((0x$rsp))" -eq 1 ] && ok=1
                    break
                fi
                sleep 1
                i=$((i + 1))
            done

            [ "$ok" -eq 1 ] || return 0

            sleep 1
            after="$(_bc250_smn_read "$mask_reg")" || return 0
            if [ -n "$after" ] && [ "$((0x$after & 0xFF))" -eq 255 ]; then
                echo "bc250-cpu-unlock: armed 0x77 -> 0xFF; triggering warm reset for 8c/16t"
                [ -w /proc/sys/kernel/sysrq ] && echo 1 > /proc/sys/kernel/sysrq
                [ -w /proc/sysrq-trigger ] && echo b > /proc/sysrq-trigger
                sleep 2
                reboot -f
            fi
        }
        ```

    3. Add `bc250-cpu-unlock` immediately after `udev` in `HOOKS` in `/etc/mkinitcpio.conf` (before `encrypt` and `resume`). If your distro overrides `HOOKS` via `/etc/mkinitcpio.conf.d/` (such as Omarchy's `00-omarchy-hooks.conf`), insert it in a later drop-in such as `/etc/mkinitcpio.conf.d/95-bc250-cpu-unlock.conf`:

        ```bash
        _bc250_hooks=()
        for _bc250_h in "${HOOKS[@]}"; do
          _bc250_hooks+=("$_bc250_h")
          [[ $_bc250_h == "udev" ]] && _bc250_hooks+=("bc250-cpu-unlock")
        done
        HOOKS=("${_bc250_hooks[@]}")
        unset _bc250_hooks _bc250_h
        ```

    4. Rebuild the initramfs (`sudo mkinitcpio -P`, or `sudo omarchy-boot-rebuild` on Omarchy). To bypass it from the bootloader, append `bc250.no_cpu_unlock=1`.

> On `mkinitcpio` systems using the `systemd` initramfs hook instead of busybox `udev`, `add_runscript` hooks do not execute; an equivalent early systemd unit ordered before `systemd-cryptsetup@.service` and `systemd-hibernate-resume.service` would be required (**not tested yet**).

Verified by @Klebiano on one BC-250 (BIOS P3.00, kernel `7.4.0-1-omarchy`, `zz-no-early-kms.conf`, no `amdgpu.reset_method=3`): cold boot automatically reset once and brought up `16 CPUs` (`present=0-15`), and S4 hibernate/resume restored the 16-thread session (`PM: hibernation: hibernation entry` → `MODE1 reset` → `GPU psp mode1 reset` → `SMU is resumed successfully!` → `PM: hibernation: hibernation exit`).

### Sleep State Power Issues

Linux on the BC-250 has no usable low-power suspend (`s2idle`/S3) states. Idle power is [33 to 82 W](../hardware/power.md#measured-power-consumption) at the wall, and putting the CPU into idle states saves only 2-3W. To save the session and power off, see [Native Hibernation (S4)](#native-hibernation-s4-hangs-on-freeze-or-resume).

---

## Systematic Stability Testing

If you have general instability, work from a safe baseline.

**Phase 1: baseline**

1. Use a kernel from [Recommended kernels](../linux/kernel.md#recommended-kernels).
2. BIOS: 512MB VRAM, IOMMU disabled. Clear CMOS and verify the settings stuck.
3. Governor: `[frequency-range]` `min = max = 1500`.
4. Disable ZRAM.
5. Test for 1 hour of gaming.

**Phase 2: baseline is stable.** Enable frequency scaling starting at a 1000-2000MHz `[frequency-range]`, test each step for 30 minutes and raise the maximum gradually.

**Phase 3: baseline is unstable.** Recheck the kernel version, monitor temperatures under stress, test the PSU under load, verify the BIOS flash succeeded, and consider a hardware fault (next section).

**Stress and monitoring tools**

```bash
vkmark                              # GPU benchmark
stress-ng --cpu 6 --timeout 300s    # CPU stress
watch -n 1 sensors                  # temperatures
watch -n 1 'cat /sys/class/drm/card0/device/pp_od_clk_voltage'   # frequency/voltage table
journalctl -f | grep -i "error\|fail\|crash\|amdgpu"             # live errors
```

---

## Common Error Messages

| Message | Likely cause and fix |
|---------|----------------------|
| "GPU reset failed" | Kernel 6.15.0-6.15.6 or 6.17.8-6.17.10, overclocking instability or a GPU crash. Install a [recommended kernel](../linux/kernel.md#recommended-kernels), lower frequency or raise voltage. |
| "Out of memory" | VRAM exhausted, BIOS settings not applied or ZRAM conflict. Check `free -h`, verify 512MB VRAM, disable ZRAM. |
| "Low system RAM" | Fixed VRAM split too large or BIOS settings reverted. Set 512MB dynamic, clear CMOS. |
| ACPI errors on boot | BIOS corruption or incompatible kernel. Clear CMOS, reflash the BIOS, try another kernel. |
| "Adapter not found" / "Unknown graphics adapter" | Mesa too old or not installed, or VRAM not allocated. Install Mesa 25.1.0 or newer (see [Mesa](../linux/mesa.md)), verify RADV, check VRAM in the BIOS. |

---

## Hardware Failure Indicators

Suspect the hardware if:

1. Instability persists with every BIOS and kernel combination.
2. The board crashes even at a locked 1500MHz.
3. Artifacts appear at low temperatures and safe voltages.
4. Memtest86+ reports memory errors.
5. Random shutoffs continue with a known-good PSU.

Also try swapping in a known-good PSU, inspecting the board for damaged components or scorch marks, and comparing with a second board if you have one. Some boards are simply less stable than others (silicon lottery).

---

## Prevention

- Always clear CMOS after a BIOS flash and check the settings over the first few boots.
- Run a benchmark before long gaming sessions, and raise frequency and voltage gradually.
- Keep a hardware flasher (CH341A) available for BIOS recovery.
- Check thermal paste about every 6 months (or use PTM7950), clean dust from the heatsink fins and check the fan.
- Avoid kernels 6.15.0-6.15.6 and 6.17.8-6.17.10.
- Keep a copy of your working BIOS settings, kernel version and governor config file.

Reference setups (governor `[frequency-range]`, 512MB dynamic VRAM, ZRAM off):

- **Maximum stability:** locked `min = max = 1500`. Kernel 6.12.78 or newer 6.12 LTS as a fallback.
- **Balanced:** `min = 1000`, `max = 2000`. Latest 6.18.x LTS (6.18.20 or newer) or the newest stable. ZRAM off or 4GB max.
- **Performance:** 700-2230MHz with a custom voltage curve, high static pressure fan, and the GPU frequency patch if you need clocks above stock.

---

## Getting Help

Collect this report and attach it to an [issue](https://github.com/elektricM/amd-bc250-docs/issues), with the exact error message, kernel version, BIOS version and your configuration:

```bash
{
  uname -a
  lspci | grep VGA
  free -h
  sensors
  systemctl status cyan-skillfish-governor-smu
  journalctl -p err -n 50
} > bc250-diagnostic.txt
```
