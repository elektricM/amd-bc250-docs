# Kernel Requirements and Configuration

The Linux kernel version and configuration is critical for BC-250 stability and performance.

## Kernel Version Compatibility

### Recommended Kernels

The minimum supported kernel is 6.12. Within a series, use the latest point release rather than pinning an old one: for 6.18 that means 6.18.20 or newer, because earlier 6.18 releases have the DisplayPort audio bug. Checked on 2027-01-01 against kernel.org (mainline 7.4, stable 7.3.11, longterm 6.18.71, 6.12.124, 6.6.167, 6.1.197).

Fedora ships the current stable series (7.3.x at the time of checking) and Bazzite ships its own recent kernel, neither uses 6.18 LTS, so on those systems keep the distribution kernel up to date.

| Series | Status | Reason | Source |
|---|---|---|---|
| 7.4 (released 2026-12-20) | OK, new | Few reports on a BC-250 yet. CachyOS and the [patched BC-250 kernels](#patched-bc-250-kernels) already use it. Keep the IOMMU off: with it on, several NVMe SSDs log errors on 7.4, and one user of another computer had corrupted files | [CachyOS#1263](https://github.com/CachyOS/linux-cachyos/issues/1263) |
| 7.3.x (newest stable, 7.3.11) | **Recommended** (non-LTS, moves every few months) | Has both DP-audio fixes. If a 7.3 kernel freezes your board, boot the previous kernel or use 6.18.20 or newer (see the next row) | kernel.org releases.json; [audio page](../troubleshooting/audio.md#which-kernels-are-affected) |
| 7.2.x, 7.1.10 and newer 7.1.x | OK | Both DP-audio fixes. Upstream EOL, so only if the distro ships it | audio page; ChangeLog-7.1.10 |
| 6.18 LTS, **6.18.20 and newer** (latest 6.18.71) | **Recommended LTS** | Longterm. DP audio has only the 0.19% drift (about 7 s per hour) | ChangeLog-6.18.20 contains "fix dcn 2.01 check" |
| 6.19.10 to 6.19.14, 7.0.x, 7.1.0 to 7.1.9 | OK | Small DP-audio drift only. 6.19 and 7.0 are EOL | audio page |
| 6.12 LTS, **6.12.78 and newer** (latest 6.12.124) | OK (fallback, Debian 13 default) | Small drift only | ChangeLog-6.12.78 contains the fix |
| 6.18.0 to 6.18.19, 6.19 before 6.19.10, 6.12 before 6.12.78, 6.13 to 6.17 (except the broken ranges) | OK for games, **avoid if you use DisplayPort audio** | About 17.7% slow or silent DP audio | audio page; ChangeLog-6.18.19 and 6.12.77 lack the fix |
| 6.15.0 to 6.15.6, 6.17.8 to 6.17.10 | **Avoid** | GPU init fails, kernel panics (see the Broken Kernels section) | [Broken Kernels](#broken-kernels) |
| 6.10 and 6.11 | Works, not recommended | Needs `amdgpu.sg_display=0` on 6.9 and older only; no DP-audio fix | [sg_display](#amdgpusg_display) |
| 6.6, 6.1 and older | Avoid | Below the minimum (6.12) and large DP-audio error | audio page |
| Any `-rc` kernel, linux-next | Do not use | Release candidates, for developers | kernel.org |

If DisplayPort-to-HDMI adapter audio matters, prefer 7.2 or newer. Distribution pages link here instead of repeating version numbers.

### Patched BC-250 kernels

You do not need one for a normal desktop or for most games. The kernels above work for that. A patched kernel is for people who want features the stock kernel does not have: PS5 games (see [PS5 games](../gaming/ps5-games.md)) and the extra CPU/GPU unlock options.

[MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) is a community project (not CachyOS, not AMD, not the Linux kernel team). It builds ready-made CachyOS kernels with BC-250 patches (stable, release-candidate and BORE variants) and patched Mesa packages, and distributes them as an extra package repository for CachyOS and Arch. The patches are not in the upstream Linux kernel.

Before you use it:

- The kernels and Mesa come from a third party, not from your distribution, and the repository is added with signature checking turned off (`SigLevel = Optional TrustAll`). Only add it if you accept that risk.
- It installs alongside your normal kernel. Keep the kernel your distribution gave you as a second boot entry, so you can still start the board if the patched one fails.
- Follow the project's README for the exact steps. It is the source of truth and changes often. See also [CachyOS](cachyos.md#patched-bc-250-kernel-and-mesa-community).

### Broken Kernels

!!!danger "Avoid These Kernel Versions"
    - **6.15.0 - 6.15.6:** GPU initialization fails
    - **6.17.8 - 6.17.10:** GPU driver broken (fixed in 6.17.11)

    These versions cause:
    - Kernel panics on boot
    - GPU fails to initialize
    - `amdgpu: Failed to get gpu_info firmware` error
    - Black screen after boot

**Known Error Messages:**
```
[drm:amdgpu_discovery_init [amdgpu]] *ERROR* amdgpu_discovery_init failed
amdgpu 0000:01:00.0: amdgpu: Fatal error during GPU init
```

## Required Kernel Parameters

### Basic Parameters (All Installations)

Add these to GRUB configuration:

```bash
# Edit GRUB
sudo nano /etc/default/grub

# Add to GRUB_CMDLINE_LINUX_DEFAULT:
GRUB_CMDLINE_LINUX_DEFAULT="quiet"
```

**Parameter Explanations:**

- `quiet` - Reduces boot messages (optional)

### amdgpu.sg_display

`amdgpu.sg_display=0` disables scatter-gather display. It is only needed on kernels older than 6.10. On 6.10 and newer remove it (it is harmless if left). Since the minimum kernel is 6.12, new installs should not set it. The modprobe form `options amdgpu sg_display=0` is equivalent.

### Performance Parameters (Optional)

Disabling CPU security mitigations provides a noticeable performance boost for gaming:

**Performance Impact of `mitigations=off`:**
- +18 FPS in Cyberpunk 2077 (60 → 78 FPS at 1080p high settings)
- Reduces CPU overhead from Spectre/Meltdown mitigations
- **Security trade-off:** Disables CPU vulnerability mitigations

!!!warning "Security vs Performance"
    `mitigations=off` improves performance but disables all CPU vulnerability mitigations. Only use it on dedicated gaming systems, not for systems handling sensitive data. Do not confuse it with `mitigations=auto,nosmt`, which keeps mitigations on and disables SMT.

**Fedora/Arch/Debian (GRUB-based):**
```bash
# Edit GRUB config
sudo nano /etc/default/grub

# Add mitigations=off to GRUB_CMDLINE_LINUX_DEFAULT:
GRUB_CMDLINE_LINUX_DEFAULT="quiet mitigations=off"
# Note: amdgpu.sg_display=0 only needed for kernels < 6.10

# Update GRUB
sudo grub2-mkconfig -o /boot/grub2/grub.cfg  # Fedora
sudo update-grub                              # Debian/Ubuntu
sudo grub-mkconfig -o /boot/grub/grub.cfg    # Arch

# Reboot
sudo reboot
```

**Bazzite/Fedora Atomic (rpm-ostree):**
```bash
rpm-ostree kargs --append-if-missing="mitigations=off"
systemctl reboot
```

### Memory Allocation Parameters (Advanced)

For maximum GPU memory access (about 14.4 GiB, the `gttsize=14750` cap; see [Raising the dynamic VRAM limit](../bios/vram.md#raising-the-dynamic-vram-limit) for the math):

```bash
# Add to kernel parameters
amdgpu.gttsize=14750 ttm.pages_limit=3959290 ttm.page_pool_size=3959290
```

!!! danger "Do NOT Enable IOMMU"
    **NEVER use `amd_iommu=on`** - the IOMMU causes crashes and display failures on the BC-250 ([what changed in 7.4](../troubleshooting/boot.md#iommu-conflicts)). The memory parameters above work WITHOUT enabling IOMMU.

**Purpose:**
- Allows GPU to access more system RAM
- Useful for VRAM-heavy workloads
- Alternative to increasing BIOS VRAM allocation

**Via modprobe (alternative method):**
```bash
# Create /etc/modprobe.d/increase_amd_memory.conf
sudo nano /etc/modprobe.d/increase_amd_memory.conf

# Add:
options ttm pages_limit=3959290 page_pool_size=3959290
options amdgpu gttsize=14750

# Rebuild initramfs
sudo dracut --regenerate-all --force  # Fedora
sudo mkinitcpio -P  # Arch
```

### Installation Parameter (Temporary)

**nomodeset - Use during installation only:**

```bash
# Add temporarily at GRUB menu (press 'e' to edit)
nomodeset
```

**Purpose:** Disables GPU driver, allows booting with basic graphics

!!!danger "Remove After Installation"
    After installing Mesa drivers, **remove nomodeset** from GRUB. Leaving it prevents GPU acceleration.

## Applying Kernel Parameters

Fedora (`grubby`), Bazzite (`rpm-ostree kargs`) and CachyOS (systemd-boot or Limine) have their own steps, plus how to check and undo a change: see [Linux basics](basics.md#add-a-kernel-parameter).

### Fedora/RHEL

```bash
# Edit GRUB config
sudo nano /etc/default/grub

# Update GRUB
sudo grub2-mkconfig -o /boot/grub2/grub.cfg

# Reboot
sudo reboot
```

### Debian/Ubuntu

```bash
# Edit GRUB config
sudo nano /etc/default/grub

# Update GRUB
sudo update-grub

# Reboot
sudo reboot
```

### Arch Linux

```bash
# Edit GRUB config
sudo nano /etc/default/grub

# Update GRUB
sudo grub-mkconfig -o /boot/grub/grub.cfg

# Reboot
sudo reboot
```

### Temporary Boot Parameters

To test parameters without permanently changing configuration:

1. Reboot system
2. At GRUB menu, press **e** to edit boot entry
3. Find line starting with `linux` or `linuxefi`
4. Add parameters to end of line
5. Press **Ctrl+X** to boot with modified parameters

## GPU Frequency & Voltage Management (Advanced)

The cyan-skillfish-governor tools enable manual GPU frequency and voltage tuning on supported systems.

**Installation (Fedora/Bazzite):**
```bash
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu
```

**Important:** After installation, verify the governor is targeting the correct GPU device:

- Check which card is BC-250: `ls -la /sys/class/drm/ | grep card`
- The governor may target card0 or card1 depending on your system
- If governor settings don't apply, you may need to manually specify the correct card in configuration

**Emerging Alternative — SMU Governor:**

Some distributions (notably CachyOS) support `cyan-skillfish-governor-smu` as an alternative that works without kernel patches.

**Note:** GPU frequency management is optional and intended for advanced users. Default clocks are stable for most workloads.

For detailed setup instructions, see the [GPU Governor Setup guide](../system/governor.md).

## Kernel Management

### Checking Current Kernel

```bash
# Display kernel version
uname -r

# Example output: 6.18.x-200.fc43.x86_64
```

### Installing Specific Kernel Version

**Fedora:**
```bash
# List available kernels
dnf list kernel --showduplicates

# Pick a build from the list above (example value, use one that
# appears in your list). Fedora ships the current stable series, not
# the 6.18 longterm series: its last 6.18 build was 6.18.16, which has
# the DP audio bug, so do not pin 6.18 on Fedora.
KVER=7.3.11-200.fc44

# Install specific version
sudo dnf install kernel-$KVER

# Set as default in GRUB if needed
sudo grubby --set-default /boot/vmlinuz-$KVER.x86_64
```

**Arch Linux:**
```bash
# Install LTS kernel
sudo pacman -S linux-lts linux-lts-headers

# Set as default in bootloader
```

### Holding Kernel Version

To prevent automatic updates to problematic kernel versions:

**Fedora:**
```bash
# Install versionlock plugin
sudo dnf install python3-dnf-plugin-versionlock

# Lock kernel at current version
sudo dnf versionlock add kernel

# List locked packages
sudo dnf versionlock list

# Remove lock
sudo dnf versionlock delete kernel
```

**Arch Linux:**
```bash
# Edit pacman.conf
sudo nano /etc/pacman.conf

# Add under [options]:
IgnorePkg = linux

# Save and exit
```

**Debian:**
```bash
# Find the installed kernel image package name
dpkg -l 'linux-image-*' | grep ^ii

# Hold it (replace <package> with the name from the list above)
sudo apt-mark hold <package>

# Unhold
sudo apt-mark unhold <package>
```

### Removing Broken Kernel

If kernel 6.15.0-6.15.6 or 6.17.8-6.17.10 was installed and causes issues:

**Fedora:**
```bash
# Boot into working kernel from GRUB menu
# Remove broken kernel (example: 6.17.9)
sudo dnf remove kernel-6.17.9\*

# Or remove broken 6.17.8-6.17.10 kernels
sudo dnf remove 'kernel-6.17.[8-9]*' 'kernel-6.17.10*'

# Verify removal
dnf list installed kernel
```

**Arch Linux:**
```bash
# Boot into working kernel
# Remove problematic kernel
sudo pacman -R linux  # if on broken version

# Install known-good kernel
sudo pacman -S linux-lts  # check it is 6.18.20 or newer (or 6.12.78+)
# or
sudo pacman -S linux  # check the version against the Recommended Kernels table above
```

## Kernel Patches for BC-250

### GPU Frequency Range Patch

**Purpose:** Enables extended frequency range (350 MHz - 2230 MHz, the range of this kernel patch, not of the governor defaults) instead of the stock kernel limit (1000-2000 MHz)

**Distributions with Patch Included:**
- PikaOS (pre-applied)

!!!warning "Current Bazzite kernels do not include it"
    This page used to list Bazzite here. Since stable `44.20260429` Bazzite ships the Open Gaming Collective kernel, which keeps the stock 1000-2000 MHz limits (checked at `v7.2.4-ogc3` and `v7.2.7-ogc1`). On Bazzite, use the SMU governor below; see [Bazzite Setup](bazzite.md#prebuilt-bc-250-images-optional).

!!!info "SMU Governor Bypasses Kernel Patching"
    The `cyan-skillfish-governor-smu` manages clock speeds through SMU firmware calls and **does not require the kernel frequency range patch on ANY distro**. This is the easiest option for CachyOS, Arch, Fedora, or Debian users who don't want to compile a custom kernel. Install via AUR (`cyan-skillfish-governor-smu`) or COPR (`filippor/bazzite`).

**Manual Patching (only if not using PikaOS and not using SMU governor):**

Required for:
- Fedora (with TT governor)
- Arch Linux (with TT governor)
- Debian (with TT governor)

**Patch Application (Advanced):**

1. Download BC-250 frequency patch
2. Apply to kernel source
3. Compile custom kernel
4. Install and boot

[Detailed patching guide available in community resources]

**Alternative:** Use a distribution with the patch pre-applied (PikaOS) or use the SMU governor

### 40 CU Unlock Patch (Experimental)

**Purpose:** Re-enables all 40 RDNA2 CUs on the BC-250 (stock ships with 24 of 40 active).

**Status:** Experimental. Submitted as [CachyOS/kernel-patches#159](https://github.com/CachyOS/kernel-patches/pull/159) by duggasco. Not yet merged upstream.

**How it works:** Writes two hardware registers during `gfx_v10_0_get_cu_info()`:

- `CC_GC_SHADER_ARRAY_CONFIG` — clears the harvest enumeration mask
- `SPI_PG_ENABLE_STATIC_WGP_MASK` — enables SPI wave dispatch to all 5 WGPs per shader array

Both registers must be written together — neither alone produces compute scaling.

**Safety:**

- Default off, opt-in via `amdgpu.bc250_cc_write_mode=3` kernel parameter
- Guarded by PCI device ID `0x13FE` (BC-250 only)
- No permanent hardware change — rebooting without the parameter returns to stock

**Reported results** (Vulkan llama-bench pp512, same board):

| State                              | pp512 tok/s | Power |
|------------------------------------|-------------|-------|
| Stock (24 CU)                      | 302         | 56 W  |
| **Both registers (40 CU)**         | **466**     | **181 W** |

At 1500 MHz / 900 mV: 230 → 372 tok/s (1.61x). Power draw goes up significantly — only worth it for compute-heavy workloads.

**Reference:** Full writeup at [duggasco/bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock).

### TKG Kernel (Arch-based)

For Arch users, linux-tkg provides easy custom kernel building:

```bash
git clone https://github.com/Frogging-Family/linux-tkg
cd linux-tkg

# Create patch directory
mkdir linux612-tkg-userpatches

# Place BC-250 patch in directory

# Run installer
./install.sh install

# Select Linux 6.12 LTS during setup
```

**Benefits:**
- Easy kernel customization
- Includes performance optimizations
- BC-250 patch integration

**Compilation Time:**
- Full compile: ~45 minutes
- With modprobed-db: ~8 minutes

## Kernel Troubleshooting

### GPU Not Detected After Kernel Update

**Symptoms:**
- Black screen after boot
- `lspci | grep VGA` shows device but driver not loading
- `dmesg | grep amdgpu` shows errors

**Solution:**
1. Boot into older kernel from GRUB (hold Shift at boot)
2. Remove newer kernel
3. Hold kernel version
4. Report issue to distribution

### System Boots But No GPU Acceleration

**Check:**
```bash
# Is amdgpu module loaded?
lsmod | grep amdgpu

# Check for errors
dmesg | grep -i amdgpu

# Verify rendering
glxinfo | grep "OpenGL renderer"
# Should NOT show "llvmpipe"
```

**Possible Causes:**
- `nomodeset` still in GRUB config
- Missing kernel parameters
- Mesa not installed

### Kernel Panic on Boot

**Symptoms:**
- System crashes during boot
- Kernel panic message

**Most Common Cause:** Kernel 6.15.0-6.15.6 or 6.17.8-6.17.10

**Solution:**
1. Boot into working kernel (hold Shift, select previous kernel)
2. Remove problematic kernel version
3. Lock kernel version to prevent auto-update

## Kernel Version Matrix

See [Recommended Kernels](#recommended-kernels) at the top of this page. It is the single maintained table.

## See Also

- [Mesa Driver Installation](mesa.md)
- [Distribution Comparison](distributions.md)
- [System Configuration](../system/governor.md)
- [Troubleshooting Guide](../troubleshooting/display.md)
