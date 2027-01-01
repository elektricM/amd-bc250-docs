# 40 CU Unlock

The BC-250 ships with 24 of 40 RDNA2 Compute Units active. The remaining 16 CUs are not physically damaged, they are fused off in firmware. The community has found a way to re-enable them at the driver level, with no permanent hardware changes and no firmware modification.

!!!success "Credits"
    All of this work is by **[duggasco](https://github.com/duggasco)** and contributors. The kernel patch, helper scripts, methodology, controlled A/B testing, and academic writeup all live at **[duggasco/bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock)**. If you find this useful, star their repo. This page summarises and adds distro-specific notes and field-verified thermal data.

!!!note "The upstream repo is archived"
    duggasco archived the repository on 17 September 2026. It still clones and the scripts, patch and reports are all still there, but it is read-only now: nothing in it will be updated if a later kernel breaks the patch or the build scripts. [Option 4](#option-4-runtime-umr-no-kernel-rebuild), the runtime UMR route, does not depend on it.

## What It Does

Two hardware registers control CU availability on Cyan Skillfish, and both need to be modified:

| Register | What it does | Stock | Unlocked |
|----------|--------------|-------|----------|
| `CC_GC_SHADER_ARRAY_CONFIG` | Tells the driver how many CUs exist | `0xfff80000` (24 CU) | `0xffe00000` (40 CU) |
| `SPI_PG_ENABLE_STATIC_WGP_MASK` | Tells the SPI hardware where to dispatch waves | `0x07` (WGP 0-2) | `0x1F` (WGP 0-4) |

Neither register alone produces compute scaling. Both must be modified together. See duggasco's [technical report](https://github.com/duggasco/bc250-40cu-unlock/blob/main/docs/technical-report.md) for the dual-register analysis and the [whitepaper PDF](https://github.com/duggasco/bc250-40cu-unlock/blob/main/docs/whitepaper-cu-unlock.pdf) for the full methodology.

The patched `amdgpu` module writes both registers during driver init, gated by PCI device ID `0x13FE` (BC-250 only) and a kernel module parameter (default off).

## Performance

From duggasco's controlled A/B/A testing on Vulkan llama-bench `pp512`:

| Config | Frequency | Voltage | pp512 tok/s | Power | Temp |
|--------|-----------|---------|-------------|-------|------|
| Stock 24 CU | 1500 MHz | 881 mV | 230.4 | 95 W | 79 °C |
| **40 CU unlocked** | **1500 MHz** | **874 mV** | **371.6** | **125 W** | **83 °C** |
| Ratio | same | same | **1.61x** | +30 W | +4 °C |

At 2 GHz the same test bursts to 466 tok/s, but power and temps go up substantially. **1500 MHz / 900 mV is the recommended operating point** because it captures close to the theoretical 1.67x scaling without thermal trouble. Power draw at 2 GHz depends a lot on the workload:

- duggasco's controlled `llama-bench pp512` instantaneous snapshot: ~181 W, 96 °C
- 10-minute sustained `llama-bench` with governor allowed to drift to 2060-2130 MHz: 220-230 W peak, package thermal-throttles after a few minutes
- Heavier graphics workloads can push higher: the existing [power table](../hardware/power.md#measured-power-consumption) shows stock 24 CU Cyberpunk 2077 at 235 W and Furmark OC at 320 W, so a 40 CU board under similar load is reasonably expected to land above those numbers, not below

Don't read the 181 W figure as a typical sustained draw, it's a single A/B-test snapshot. Plan PSU and cooling for the upper end (see [thermal reality](#thermal-reality-check) below).

Games gain less than compute, and it depends on the game: 17 to 33% in the pairs measured on one board, 29% in Superposition, and only 4.4% in `glmark2`. A game that waits for the CPU gains nothing. All pairs are on [Benchmarks & Power Draw](benchmarks.md#24-to-40-compute-units).

## Requirements and Caveats

!!!warning "Not all boards will unlock cleanly"
    The 16 fused-off CUs are not necessarily silicon-healthy. Some boards run all 40 cleanly, some end up between 24 and 40 after masking CUs that fail under load, and the only way to know which you have is to test: enable the CUs, then run duggasco's per-WGP health test (see [selective CU masking](#selective-cu-masking)) before trusting them with real work.

Before you enable this:

- This rebuilds the `amdgpu` kernel module out-of-tree. Every kernel update reverts the change. Plan to rebuild after upgrades or pin your kernel. On Bazzite and other rpm-ostree distros the rebuild is not possible at all, see the [distro note](#bazzite-and-other-rpm-ostree-distros).
- Sustained 40 CU at 2 GHz on the stock heatsink will throttle. Plan for a governor cap at 1500 MHz, better cooling, or both. See the [thermal reality check](#thermal-reality-check) below.
- Compute is rock solid on boards where the unlock holds, graphics has not been as widely tested. If you hit corruption in games, drop back to 24 CU or mask suspect CUs.
- Secure Boot must be off or you need to sign the rebuilt module yourself.

### Read Your Harvest Map First

duggasco's `cu_map.sh` shows which CUs firmware left active on each shader array. It only reads the driver's CU bitmap through libdrm, so it runs on any distro, Bazzite included, without building or installing anything. Clone the repo first and run it from the clone. It needs `python3` and libdrm, both already present on any system running Mesa, and access to `/dev/dri/renderD128` (use `sudo` if that is denied):

```bash
git clone https://github.com/duggasco/bc250-40cu-unlock.git
cd bc250-40cu-unlock
./scripts/cu_map.sh
```

A **contiguous** map has the fused CUs packed at one end of every array:

```text
BC-250 CU Map
SE0 SH0: ■■■■■■□□□□
SE0 SH1: ■■■■■■□□□□
SE1 SH0: ■■■■■■□□□□
SE1 SH1: ■■■■■■□□□□
24/40 CUs active, 16 harvested
```

A **scattered** map has a gap in the middle of at least one array:

```text
BC-250 CU Map
SE0 SH0: ■■■■■■□□□□
SE0 SH1: ■■■■■■□□□□
SE1 SH0: ■■■■■■□□□□
SE1 SH1: ■■□□■■■■□□
24/40 CUs active, 16 harvested
```

Treat the map as context, not as a verdict. A scattered map suggests CUs were switched off selectively during binning, which raises the odds that some of them are defective; a contiguous map looks like firmware policy and is the common case in duggasco's n=58 survey. Neither predicts your outcome. bangstk reports both a "good" map with bad CUs and a "bad" map with all 40 usable, and ddscentral's summary is the right one: the pattern by itself means nothing until you test the CUs ([#57](https://github.com/elektricM/amd-bc250-docs/issues/57)). Whatever yours shows, run the health test.

## Installation

### Option 1: Build Script (recommended)

The cleanest path. duggasco's repo ships one script per distro family, each handling the patch, build, install, modprobe config, and a backup of the stock module.

| Distro | Script | Tested kernel |
|---|---|---|
| Debian / Ubuntu | `bc250-enable-40cu.sh` | Debian Forky 6.19.14 |
| Fedora 43+ | `bc250-enable-40cu-fedora.sh` | Fedora 43 / 7.0.9-105.fc43 |
| Arch / CachyOS | `bc250-enable-40cu-arch.sh` | Arch / CachyOS |

```bash
git clone https://github.com/duggasco/bc250-40cu-unlock.git
cd bc250-40cu-unlock
# pick the script for your distro
sudo ./scripts/bc250-enable-40cu-fedora.sh build
sudo ./scripts/bc250-enable-40cu-fedora.sh enable    # writes modprobe config and reboots
```

Requirements: `gcc`, `make`, `zstd`, and your kernel headers (`linux-headers-$(uname -r)` on Debian/Ubuntu, `kernel-devel` on Fedora, `linux-headers` on Arch).

### Option 2: Manual Patch

For when you want to do it by hand or integrate the patch into a custom kernel build:

```bash
# In your kernel source tree
cd /path/to/linux-source/drivers/gpu/drm/amd/amdgpu/
patch -p5 < /path/to/bc250-40cu-unlock/patch/bc250-40cu-amdgpu.patch

# Build only the amdgpu module
make -C /lib/modules/$(uname -r)/build M=$(pwd) -j$(nproc) modules

# Install (zstd-compressed on most modern distros)
sudo cp amdgpu.ko.zst /lib/modules/$(uname -r)/kernel/drivers/gpu/drm/amd/amdgpu/
sudo depmod -a

# Enable
echo 'options amdgpu bc250_cc_write_mode=3' | sudo tee /etc/modprobe.d/bc250-40cu.conf
sudo reboot
```

### Option 3: CachyOS / Arch with PKGBUILD

Apply `patch/bc250-40cu-amdgpu.patch` to your kernel PKGBUILD patch set, rebuild the kernel package, install, then add the modprobe config. duggasco's `scripts/bc250-enable-40cu-arch.sh` automates this if you build from CachyOS or Arch kernel sources.

### Option 4: Runtime UMR (no kernel rebuild)

If you don't want to rebuild the `amdgpu` module on every kernel update, **[WinnieLV/bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager)** writes the same three registers (CC + SPI + RLC) from userspace via `umr` after the driver has booted, with a TUI for routing decisions and a systemd unit for boot persistence.

```bash
curl -L -o bc250-cu-live-manager.sh https://raw.githubusercontent.com/WinnieLV/bc250-cu-live-manager/refs/heads/main/bc250-cu-live-manager.sh
chmod +x bc250-cu-live-manager.sh
sudo ./bc250-cu-live-manager.sh
```

The script installs `umr` itself if missing (pacman / dnf / rpm-ostree supported), then opens a dashboard. Pick *Full dispatch* (`f`) to route all 20 WGPs (40 CUs) live, *Write table* (`w`) to save the layout to `/etc/bc250-cu-live-manager.conf`, and *Install service* (`i`) to enable the systemd unit that replays the saved table on boot.

When to pick runtime over the kernel patch:

- **Pick runtime UMR if:** you don't want to rebuild `amdgpu` after every kernel update, you're on Bazzite or another rpm-ostree distro where you cannot (see [below](#bazzite-and-other-rpm-ostree-distros)), you want to A/B different WGP layouts live (per-WGP toggle), or you're on a board with a scattered harvest map and you want to experiment safely without rebooting between each test.
- **Pick the kernel patch if:** you want `active_cu_number 40` reflected in the driver topology from boot 0, you want everything to go through standard module loading without an extra service, or you're packaging this into a distro image.

!!!warning "ROCm and a runtime unlock"
    The driver sizes the save area for ROCm compute queues from the CUs it counts when it loads. If the other 16 CUs are switched on later, that area is too small. SkillFishOS, which also unlocks after the driver has loaded, lost the board in 4 of 10 ROCm starts that way, and in 0 of 12 with the CUs enabled at driver load ([SkillFishOS#183](https://github.com/MTSistemi/SkillFishOS/pull/183), 2026-12-28). The live manager was not part of that test, but it unlocks at the same point. For ROCm, use the kernel patch. Games do not use this save area.

Both approaches end at the same hardware state when applied. The runtime tool reads the driver's factory topology as the baseline and refuses to disable driver-active WGPs live, which makes per-board experimentation noticeably safer than hand-running `umr -w` commands.

## Distro-Specific Notes

### Fedora 43 / 44

Use `scripts/bc250-enable-40cu-fedora.sh` from duggasco's repo. It needs `kernel-devel`, `gcc`, `make`, `zstd`, and `curl`:

```bash
sudo dnf install kernel-devel gcc make zstd curl
sudo ./scripts/bc250-enable-40cu-fedora.sh build
sudo ./scripts/bc250-enable-40cu-fedora.sh enable
```

Verified on Fedora 43, kernel `7.0.9-105.fc43.x86_64`. On this kernel `kernel-devel` ships complete (`cpufeaturemasks.awk` + `scripts/` are present), so the standard `make -C $kbuild M=$src` path works without any source-tree patching.

??? note "Historical: older Fedora kernels (pre-7.0)"

    Earlier Fedora `kernel-devel` packages were missing `arch/x86/tools/cpufeaturemasks.awk` and parts of `scripts/`, and the full source RPM shipped with an empty `EXTRAVERSION` plus a stale `include/generated/utsrelease.h`, causing `vermagic` mismatches. If you hit that on an older kernel, install `kernel-debuginfo-common-$(uname -r)`, then in `/usr/src/linux-$(uname -r)` set `EXTRAVERSION = -<your suffix>` in the top-level Makefile and overwrite `include/generated/utsrelease.h` with `#define UTS_RELEASE "$(uname -r)"` before building. The merged Fedora script avoids all of this by building against `kernel-devel` directly.

### Ubuntu / Debian

Standard path. `apt install linux-headers-$(uname -r) build-essential zstd` then run the build script. No known gotchas.

### CachyOS

The kernel patch is being pursued upstream as [CachyOS/kernel-patches#159](https://github.com/CachyOS/kernel-patches/pull/159). Until it lands, treat it as the manual patch path with the `linux-cachyos` PKGBUILD.

### Bazzite and Other rpm-ostree Distros

Options 1 to 3 do not work here: the build scripts want kernel sources from `apt` or `dnf` and a writable `/lib/modules`, and an rpm-ostree image has neither ([duggasco/bc250-40cu-unlock#16](https://github.com/duggasco/bc250-40cu-unlock/issues/16) is exactly this failure on Bazzite Deck). Two paths work:

- **[Option 4](#option-4-runtime-umr-no-kernel-rebuild), runtime UMR.** Nothing to rebuild. The live manager installs `umr` through `rpm-ostree` itself and its systemd unit replays your layout on boot. This is the least invasive route on Bazzite.
- **Rebase to a prebuilt image.** [62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images) builds Deck, GNOME and KDE images on the official Bazzite `stable` base with the SMU governor and the 655% usage fix, plus separate `-40cu` variants that bundle duggasco's tooling and the live manager behind `ujust bc250-cu-*` commands. Their README calls the `-40cu` images experimental, and Bazzite does not support rebasing between desktop variants, so stay on the one you already run:

    ```bash
    # Deck variant shown; use -gnome-40cu or -kde-40cu to match your install
    rpm-ostree rebase ostree-image-signed:docker://ghcr.io/62fixolab/bazzite-bc250-patched-deck-40cu:latest
    systemctl reboot
    ujust bc250-cu-status
    ```

    Reported working on a Bazzite Deck install by tfabris in [#57](https://github.com/elektricM/amd-bc250-docs/issues/57).

## Verification

After reboot, you should see all four shader arrays log the register writes, the kernel report 40 active CUs, and Vulkan agree.

Real output from a working install (Fedora 43, kernel 7.0.9-105.fc43.x86_64):

```text
$ cat /sys/module/amdgpu/parameters/bc250_cc_write_mode
3

$ sudo dmesg | grep -E 'bc250-40cu|active_cu_number'
amdgpu 0000:01:00.0: bc250-40cu-enable: mode=3 se=0 sh=0 CC=0xfff80000->0xffe00000 SPI=0x00000007->0x0000001f
amdgpu 0000:01:00.0: bc250-40cu-enable: mode=3 se=0 sh=1 CC=0xfff80000->0xffe00000 SPI=0x00000007->0x0000001f
amdgpu 0000:01:00.0: bc250-40cu-enable: mode=3 se=1 sh=0 CC=0xfff80000->0xffe00000 SPI=0x00000007->0x0000001f
amdgpu 0000:01:00.0: bc250-40cu-enable: mode=3 se=1 sh=1 CC=0xfff80000->0xffe00000 SPI=0x00000007->0x0000001f
amdgpu 0000:01:00.0: SE 2, SH per SE 2, CU per SH 10, active_cu_number 40

$ RADV_DEBUG=info vulkaninfo --summary 2>&1 | grep num_cu
    num_cu = 40
    num_cu_per_sh = 10
```

If `active_cu_number` is 24 or `num_cu` is 24, the patched module did not load. Check that `/etc/modprobe.d/bc250-40cu.conf` exists, that you have not overwritten your patched `amdgpu.ko.zst` with a stock one from a kernel update, and that Secure Boot is off (or that you signed the module).

!!!tip "Check with dmesg"
    The authoritative check is `dmesg | grep active_cu_number`. The wrapper's `status` subcommand uses a more conservative heuristic and can occasionally underreport a working install.

## Governor Settings for Sustained Operation

40 CU at the governor's default 2 GHz pushes 96-100 °C on stock cooling, with sustained `llama-bench` peaking at 220-230 W and heavier workloads (gaming, Furmark) reasonably expected to draw more. To run sustained workloads, cap frequency at 1500 MHz and use the community-recommended voltage curve. From a working `cyan-skillfish-governor-smu` config tested under sustained Vulkan compute:

```toml
# /etc/cyan-skillfish-governor-smu/config.toml

[[safe-points]]
frequency = 350
voltage = 700

[[safe-points]]
frequency = 1500
voltage = 900

[[safe-points]]
frequency = 2000
voltage = 1000

[[safe-points]]
frequency = 2200
voltage = 1000
```

The 1000 mV ceiling at 2150-2200 MHz is the practical stable limit on stock cooling. Older config examples that ran 1050 mV at 2200 MHz are overvolted and worth trimming back. See [GPU Governor](governor.md) for the full setup.

## Thermal Reality Check

Sustained 10-minute `llama-bench` on Llama-3.2-1B Q4_K_M with 40 CU at 2 GHz on a BC-250 with the stock heatsink and two Arctic P12 Max fans in push-pull (verified):

| Metric | Average | Peak |
|--------|---------|------|
| GPU edge temp | 89.6 °C | **107 °C** |
| Package power (PPT) | 136 W | **223 W** |
| CPU temp | 96.7 °C | **100 °C (TJmax)** |
| VRM MOSFET temp | 57 °C | 58.5 °C |
| Fan speed | ~2950 RPM | **2977 RPM (ceiling)** |

Sustained throughput drops about 10% over 10 minutes (3034 → 2835 tok/s) as the package throttles. The bottleneck is heatsink dissipation and CPU thermals, not VRM headroom.

**Bottom line:** if you want to run a sustained overclock across all 40 CUs, you need effective cooling. Stock heatsinks and entry-level dual-fan setups will throttle under sustained load. With a 1500 MHz governor cap the heat stays manageable on the configuration above and the board runs comfortably. The unlock itself is solid: 25 minutes of looped Vulkan compute correctness testing produced zero `fp_errors`, zero `int_errors`, no amdgpu hangs, no resets, no oops. The thermal envelope is the constraint, not the silicon.

!!!info "Running LLM / AI workloads on BC-250?"
    [akandr/bc250](https://github.com/akandr/bc250) is a community deep-dive on running Ollama + Vulkan inference on this hardware (35B MoE at 107 tok/s with 40 CU at 2000 MHz, FLUX.2 image generation, 33 model benchmarks, GTT/TTM memory tuning, ROCm-vs-Vulkan analysis). If sustained AI inference is your use case, that guide covers everything this page intentionally skips (model selection, quantization impact, KV cache sizing, long-context behaviour).

## Selective CU Masking

Not every unlocked CU is silicon-healthy on every board, whatever the [harvest map](#read-your-harvest-map-first) looks like: a defective CU passes enumeration and fails under compute load. duggasco ships a per-WGP health test that reboots into each WGP configuration in isolation and runs correctness checks:

```bash
sudo ./scripts/bc250-cu-health-test.sh start
./scripts/bc250-cu-mask.sh --results /var/lib/bc250-cu-health-test/results.tsv --install
```

The mask uses the standard `amdgpu.disable_cu` parameter at WGP granularity (disabling CU 6 also disables CU 7, same WGP). Full details, examples, and the `cu_map.sh` visualisation in duggasco's [README](https://github.com/duggasco/bc250-40cu-unlock#selective-cu-masking).

### Unlock only the healthy WGPs (MastaG kernels)

The patched CachyOS kernels from [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) (see [Patched BC-250 kernels](../linux/kernel.md#patched-bc-250-kernels)) document two kernel parameters for this unlock, in its [PATCHES.md](https://github.com/MastaG/linux-cachyos-bc250/blob/main/docs/PATCHES.md):

- `amdgpu.bc250_cc_write_mode=3` enables all 16 disabled compute units.
- `amdgpu.bc250_cc_wgp_mask` enables only some of them. It takes four comma-separated values, one per shader array, each at most `0x1f` (one bit per WGP, a pair of CUs). The README's example is `amdgpu.bc250_cc_wgp_mask=0x1d,0x1f,0x0f,0x1f`. Entries left out are all-on, and the mask takes precedence over `bc250_cc_write_mode`. A value that does not parse, a fifth entry or a mask above `0x1f` leaves the board as fused and logs a warning.

To check it took effect, run `sudo dmesg | grep bc250-wgp-mask`: it prints one line per shader array. The README's own validation, by the reporter of its issue #14 on a board with a defective WGP pair, ended with the driver reporting 36 active CUs. The same thermal warnings as above apply. Both parameters only exist on those kernels.

## Disabling and Reverting

```bash
# Remove the modprobe config and reboot to stock 24 CU
sudo ./scripts/bc250-enable-40cu.sh disable

# Restore the original amdgpu module from backup
sudo ./scripts/bc250-enable-40cu.sh restore
```

The backup module is saved at `/lib/modules/$(uname -r)/kernel/drivers/gpu/drm/amd/amdgpu/amdgpu.ko.*.bc250-backup-*` during install. Keep it. If a kernel update replaces your patched module, the rollback is instant.

## Going Deeper

- [duggasco/bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): the full repo with scripts, patch, technical report, whitepaper
- [Technical report](https://github.com/duggasco/bc250-40cu-unlock/blob/main/docs/technical-report.md): register map, 4-state controlled test, dual-register architecture analysis
- [Whitepaper PDF](https://github.com/duggasco/bc250-40cu-unlock/blob/main/docs/whitepaper-cu-unlock.pdf): 8-page academic writeup including the n=58 community harvest map survey
- [CachyOS/kernel-patches#159](https://github.com/CachyOS/kernel-patches/pull/159): upstream patch submission
- [GPU Governor](governor.md): voltage/frequency curve setup
- [Sensors & Monitoring](sensors.md): reading temps, power, fan speed
