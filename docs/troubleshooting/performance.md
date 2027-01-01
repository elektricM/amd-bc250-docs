# Performance Troubleshooting

Low FPS, stutter and throttling on the BC-250. Commands run in a terminal.

---

## Quick fixes

- **GPU stuck at 1500MHz, low FPS:** you need a GPU governor. See [GPU locked at 1500MHz](#gpu-locked-at-1500mhz).
- **GPU never goes above 2000MHz:** see [GPU frequency not scaling above 2000MHz](#gpu-frequency-not-scaling-above-2000mhz).
- **Everything is slow, `llvmpipe` in the renderer string:** the GPU driver is not in use. See [Software rendering (llvmpipe)](#software-rendering-llvmpipe-instead-of-gpu).
- **Slow or crashing after a kernel update:** see [Broken kernel version](#issue-broken-kernel-version).
- **Fast at first, then slows down after 5-15 minutes:** see [Thermal throttling](#thermal-throttling).
- **Game crashes with "out of memory":** see [VRAM allocation issues](#vram-allocation-issues).
- **Stutter, uneven frame times, choppy video:** see [Stuttering and frame pacing](#stuttering-and-frame-pacing).
- **Overlay shows 655% GPU usage:** see [Performance monitoring tools](#performance-monitoring-tools).

---

## Quick Diagnostics

```bash
sensors                                                  # temperatures
ls -l /sys/class/drm/ | grep card                        # which card (usually card0)
watch -n 1 cat /sys/class/drm/card0/device/pp_dpm_sclk   # GPU clock, * marks the current level
watch -n 1 cat /sys/class/drm/card0/device/pp_dpm_mclk   # memory clock
lspci -k | grep -A 3 VGA                                 # driver in use (should be amdgpu)
glxinfo | grep "OpenGL version"                          # Mesa version
systemctl status cyan-skillfish-governor-smu             # governor (or ...-tt for the TT governor)
```

`gpu_busy_percent` does not work on the BC-250 (the amdgpu driver leaves the field uninitialised, which is also the cause of the MangoHud 655% bug below). Use the clock level as a proxy: the `*` at the lowest level under a heavy game means the governor is not boosting; at the top level means the GPU is loaded, so check temperatures. `radeontop` gives a busier overview.

---

## GPU Locked at 1500MHz

The GPU stays at 1500MHz whatever the load, FPS is low with acceptable temperatures, and `radeontop` shows a constant 1500MHz. The default clock is locked by the BIOS, and without a user-space governor the GPU cannot scale. Install the **Cyan Skillfish Governor SMU** (recommended): it needs no kernel patch on any distribution.

- Install steps for every distribution: [Governor page, Installation](../system/governor.md#installation).
- Config format (`[frequency-range]`, `[load-target]`, `[[safe-points]]`) and the shipped defaults: [Governor page](../system/governor.md#cyan-skillfish-governor-smu-config). Add only points you have tested as stable.

!!! warning "Test your values"
    The defaults are conservative, but every board differs. To test a clock and voltage by hand, stop the governor first:

    ```bash
    sudo systemctl stop cyan-skillfish-governor-smu
    echo vc 0 <CLOCK> <VOLTAGE> > /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/pp_od_clk_voltage
    ```

    Replace `<CLOCK>` with MHz and `<VOLTAGE>` with mV, then run a benchmark or game. If it is stable, add the point to the config; if it crashes, raise the voltage or lower the clock. Then start the governor again:

    ```bash
    sudo systemctl enable --now cyan-skillfish-governor-smu
    ```

---

## GPU Frequency Not Scaling Above 2000MHz

The governor is installed and its config allows 2300MHz, but the clock stops at 2000MHz. The stock kernel limits the range to 1000-2000MHz; extending it needs the frequency range patch. The SMU governor does not need the patch. Patched kernels and manual steps are covered in [GPU Frequency Range Kernel Patch](../bios/overclocking.md#gpu-frequency-range-kernel-patch). CachyOS has pre-patched kernels in its repository. On Bazzite, use the SMU governor instead of a patched kernel (see [Bazzite Setup](../linux/bazzite.md#prebuilt-bc-250-images-optional)).

Verify:

```bash
cat /sys/class/drm/card0/device/pp_od_clk_voltage   # range should go up to 2300MHz or higher
```

---

## Software Rendering (llvmpipe) Instead of GPU

Symptoms: `glxinfo | grep "OpenGL renderer"` shows `llvmpipe`, games run at 5-10 FPS, Steam reports "Software Rendering".

```bash
glxinfo | grep "OpenGL renderer"   # bad: llvmpipe ...   good: AMD Radeon Graphics (gfx1013 ...)
vulkaninfo --summary               # should show the AMD RADV driver
```

**Cause 1: Mesa too old.** BC-250 support starts with Mesa 25.1.0. For which version to run and how to install it on your distribution, see [Mesa](../linux/mesa.md). Check with `glxinfo | grep "OpenGL version"`.

**Cause 2: wrong graphics adapter selected.** Some games (notably Red Dead Redemption 2) default to software rendering. Run `vulkaninfo --summary` and set the in-game graphics adapter to the GPU, not llvmpipe. For RDR2, also launch with `-useMaximumSettings`.

**Cause 3: driver not loaded.** `lspci -k | grep -A 3 VGA` should show `Kernel driver in use: amdgpu`. If not, check `dmesg | grep amdgpu` for errors, and make sure `nomodeset` is removed from the kernel parameters ([Removing nomodeset](boot.md#removing-nomodeset-after-driver-installation)).

---

## Low FPS / Poor Gaming Performance

If none of the above applies, check these in order:

- **No governor:** see [GPU locked at 1500MHz](#gpu-locked-at-1500mhz).
- **Thermal throttling:** see [Thermal throttling](#thermal-throttling).
- **IOMMU enabled:** IOMMU is broken on the BC-250 and must be disabled in the BIOS (see [IOMMU conflicts](boot.md#iommu-conflicts)). The kernel parameter `amd_iommu=off` works as a backup.

### Issue: Broken Kernel Version { #issue-broken-kernel-version }

A previously working setup gets slow or crashes after a kernel update, with random GPU crashes or freezes under load, on kernel 6.15.0-6.15.6 or 6.17.8-6.17.10. See [Broken kernel versions](stability.md#broken-kernel-versions) for the fix.

---

## Thermal Throttling { #thermal-throttling }

If performance starts good and degrades after 5-15 minutes, temperatures sit above 85-90C, or the GPU frequency drops under sustained load, the board is throttling. Check temperatures with `watch -n 1 sensors`, then follow [High Temps (>85°C) During Gaming](../hardware/cooling.md#high-temps-85c-during-gaming) for fan, paste, pad and undervolt fixes. Target temperatures are in [Temperature Targets](../hardware/cooling.md#temperature-targets).

---

## VRAM Allocation Issues

Check the current split:

```bash
free -h                                    # total system RAM
sudo lshw -C display | grep -i memory      # GPU VRAM visible
```

### Issue: Game Crashes with "Out of Memory"

Games crash after loading, or show artifacts and then crash (seen in Company of Heroes 3 and RDR2). This is common with 512MB dynamic VRAM plus ZRAM. Options, in order:

**1. Use a fixed VRAM split** in the BIOS (see the [VRAM guide](../bios/vram.md)):

- Most games: 4GB VRAM / 12GB RAM
- Competitive/esports: 6GB VRAM / 10GB RAM
- VRAM-heavy games: 8GB VRAM / 8GB RAM, or 10GB VRAM / 6GB RAM

**2. Disable ZRAM.** Commands in [ZRAM conflicts with dynamic VRAM](stability.md#zram-conflicts).

**3. Replace ZRAM with zswap** (better for RAM-hungry games). zswap compresses swap in RAM before writing to disk, avoiding the ZRAM conflict. Example for Bazzite:

```bash
# Disable zram
echo "" | sudo tee /etc/systemd/zram-generator.conf

# Set up a swapfile first (see https://docs.bazzite.gg/Advanced/swapfile/)

# Enable lz4 drivers in initramfs
rpm-ostree initramfs --enable \
  --arg=--add-drivers \
  --arg=lz4 \
  --arg=--add-drivers \
  --arg=lz4_compress

# Add kernel parameters
rpm-ostree kargs --append-if-missing="zswap.enabled=1 zswap.max_pool_percent=25 zswap.compressor=lz4"

# Reboot, then set swappiness
echo 180 | sudo tee /proc/sys/vm/swappiness
```

Verify with `grep -r . /sys/module/zswap/parameters/`.

!!!warning "zswap and SSD wear"
    zswap eventually writes to your swap file on disk. Not recommended on slow storage.

**4. Raise the VRAM limit (advanced, for LLM/AI workloads that need more than 12GB).** Add this to the kernel command line:

```text
amdgpu.gttsize=14750 ttm.pages_limit=3959290 ttm.page_pool_size=3959290
```

This allows the GPU to allocate up to about 14.4 GiB (`gttsize=14750` is the effective cap). Keep applications to about 14 GB to avoid crashes. The unit, formula and the one-line recipe are in [Raising the Dynamic VRAM Limit](../bios/vram.md#raising-the-dynamic-vram-limit).

---

## Stuttering and Frame Pacing

### Issue: Inconsistent Frame Times

The FPS counter shows 60+ but the game feels choppy, or the frame time graph shows spikes. Run the game through Gamescope for steadier frame pacing. Set it as the Steam launch option:

```bash
sudo dnf install gamescope    # Fedora (Arch: sudo pacman -S gamescope, Debian/Ubuntu: sudo apt install gamescope)

gamescope -W 1920 -H 1080 -f -- %command%             # Steam launch option
gamescope -W 1920 -H 1080 -r 60 -f -- %command%       # with a 60 FPS limit
```

On KDE Plasma under X11, disabling the compositor can also help (System Settings, Display, Compositor, or **Alt+Shift+F12**).

### Issue: Video Playback Stutters, Feels Like Slow Internet

YouTube and other video stutter or stall while games run fine, downloads and speed tests are fine, and DisplayPort audio may be silent, slow or desynced at the same time.

**Cause:** the [DisplayPort audio clock bug](audio.md), on kernels that still have its large error (older than 6.12.78, 6.18.20, 6.19.10 or 7.0; see [which kernels are affected](audio.md#which-kernels-are-affected)). PipeWire drives its whole graph off the HDMI/DisplayPort sink's clock, so a sink that consumes samples at roughly 39.5 kHz while applications feed it 48 kHz stalls the shared media clock, and everything synced to audio stutters with it.

Check your kernel and the audio clock before debugging the network or GPU: the [audio page](audio.md) has the kernel table, a two-minute measurement and a workaround for kernels that cannot be updated yet.

Tested by: @Weijtmans. BC-250, Bazzite (Fedora Atomic 43), kernel 6.17.7-ba29.

---

## System Configuration Issues

### mitigations=off

`mitigations=off` disables CPU vulnerability mitigations. [One test](../system/benchmarks.md#mitigationsoff) in Horizon Zero Dawn went from 77 to 80 FPS (+4%). See [Kernel](../linux/kernel.md#performance-parameters-optional) for how to apply it.

!!! danger "Security warning"
    Only use it on a dedicated gaming system, never one that runs code you do not trust or handles sensitive data.

### Remove nomodeset

`nomodeset` is only for installation. It disables GPU acceleration, so remove it once Mesa is installed (check with `cat /proc/cmdline`, it must not contain `nomodeset`). See [Removing nomodeset](boot.md#removing-nomodeset-after-driver-installation).

---

## Performance Monitoring Tools

**MangoHud (in-game overlay):** install steps are in [MangoHud](../system/sensors.md#mangohud). Use `mangohud %command%` as the Steam launch option, or a global config in `~/.config/MangoHud/MangoHud.conf`.

!!! warning "MangoHud reports 655% GPU usage on BC-250"

    The BC-250 `amdgpu` driver does not populate the GPU activity field of `/sys/.../gpu_metrics`. Bytes 0x1C-0x1D stay at `0xFFFF`, MangoHud reads that as 65535 and divides by 100, so the overlay shows **655%** GPU load. Reproduced on Fedora 43, kernel `7.0.9-105.fc43.x86_64`, MangoHud 0.8.2.

    Fix: run `cyan-skillfish-governor-smu` (smu branch) with its defaults. The governor bind-mounts a writable tmpfs file over `gpu_metrics` and writes a sampled activity value into byte 0x1C every cycle, so anything that reads `gpu_metrics` (MangoHud, `radeontop`) sees a sane percent. No MangoHud config change is needed.

    ```toml
    # /etc/cyan-skillfish-governor-smu/config.toml, defaults shown for reference
    [gpu-usage]
    fix-metrics = true
    method = "busy-flag"
    flush-every = 10
    ```

    With the governor stopped the bytes at offset 0x1C read `ffff`; with it running they read `0000` at idle. Source: [`src/gpu_usage_fix.rs`](https://github.com/filippor/cyan-skillfish-governor/blob/smu/src/gpu_usage_fix.rs) on the `smu` branch.

**Other tools:** `radeontop` (terminal; install commands per distribution in [Sensors](../system/sensors.md#nvtop-and-radeontop)), `watch -n 1 sensors` (temperatures), [CoolerControl](../system/sensors.md#coolercontrol) (GUI fan control and sensors), `vkmark` (Vulkan benchmark).

### Testing GPU Load on a Headless BC-250

!!!warning "Do not use `glmark2 --off-screen` on a headless box"
    Without a display it silently falls back to **LLVMpipe** (CPU software rendering). The GPU does nothing, the governor never boosts, and you may chase a phantom "governor doesn't work" bug for hours.

Load the GPU for real with one of these:

```bash
vkmark                                # Vulkan rendering benchmark (works offscreen; install the vkmark package, see [Linux basics](../linux/basics.md#install-a-package))
clpeak                                # compute
llama-bench -m model.gguf -ngl 99     # real-world Vulkan workload
```

While it runs, confirm the GPU is actually loaded in another terminal:

```bash
watch -n 1 cat /sys/kernel/debug/dri/0/amdgpu_pm_info 2>/dev/null \
    | grep -E "GFX|SCLK|MCLK|^[[:space:]]*[0-9]+\.[0-9]+ W"
```

If SCLK stays at idle and power stays under 60 W, the test is not loading the GPU and its results are noise.

---

## Distribution-Specific Issues

- **Bazzite, update breaks the system:** roll back with `rpm-ostree status` then `rpm-ostree rollback`.
- **Bazzite, freeze on sleep:** see [System "freezes" when sleeping](stability.md#system-freezes-when-sleeping).
- **CachyOS, installer ISO will not boot:** use the LTS kernel ISO.

---

## Quick Performance Checklist

- [ ] Mesa 25.1.0 or newer, ideally the version in [Mesa](../linux/mesa.md#recommended-version)
- [ ] A kernel from [Recommended kernels](../linux/kernel.md#recommended-kernels) (not 6.15.0-6.15.6 or 6.17.8-6.17.10)
- [ ] GPU governor installed and active (`systemctl status cyan-skillfish-governor-smu`)
- [ ] `nomodeset` removed, IOMMU disabled in the BIOS
- [ ] 512MB dynamic or a fixed 4-12GB VRAM split
- [ ] `glxinfo` shows RADV, not llvmpipe
- [ ] Temperatures under 85C under load, with a high static pressure fan

Quick test: run a game or benchmark while `watch -n 0.5 'cat /sys/class/drm/card0/device/pp_dpm_sclk'` runs in another terminal. The clock should climb from idle to 2000MHz or more under load.

---

## Getting Help

Collect this and attach it to an [issue](https://github.com/elektricM/amd-bc250-docs/issues):

```bash
uname -r
glxinfo | grep -i mesa
sensors
systemctl status cyan-skillfish-governor-smu
dmesg | grep amdgpu | tail -50
```

More: [BIOS Flashing](../bios/flashing.md), [Linux Distribution Setup](../linux/distributions.md), [Overclocking](../bios/overclocking.md), [Cooling Solutions](../hardware/cooling.md)
