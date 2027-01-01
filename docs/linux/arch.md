# Arch Linux and Manjaro Setup Guide

<img src="https://cdn.simpleicons.org/archlinux" alt="Arch Linux" width="48"/>

Both Arch Linux and Manjaro work excellently on the BC-250. Arch provides maximum control and latest packages, while Manjaro offers easier installation with good hardware detection.

**Status:** Both fully working
**Difficulty:** Arch (Advanced), Manjaro (Intermediate)
**Mesa:** 25.1+ in official repos with upstream BC-250 support. Mesa 26 (development/git) available and confirmed working on Debian sid and Ubuntu 26.04 daily as of Jan 2026.
**Kernel:** use the latest 6.18.x LTS or the newest stable series, see [Recommended kernels](kernel.md#recommended-kernels). Avoid 6.17.8-6.17.10 and 6.15.0-6.15.6 (known broken).

---

## Why Choose Arch/Manjaro?

### Advantages

- **Rolling release** - Latest Mesa and kernel versions
- **Native BC-250 support** - Mesa 25.1+ in official repos (no COPR/PPAs)
- **Low RAM usage** - 1.3GB typical for Arch
- **Full control** - Configure everything
- **Community scripts** - Automated setup available

### Arch vs Manjaro

**Arch Linux:**
- Manual installation following the Arch Wiki
- Latest packages immediately
- Maximum control, minimal bloat
- Requires advanced Linux knowledge

**Manjaro:**
- GUI installer (Calamares)
- Boots out-of-box on BC-250 (no nomodeset)
- Delayed package updates (tested before release)
- Easier for beginners

**Performance:** Nearly identical. Both use ~1.3-1.5GB RAM.

---

## BIOS Requirements

**REQUIRED before installing:**
1. Flash modified BIOS (P3.00 recommended)
2. Set VRAM allocation (512MB dynamic recommended)
3. Configure fan speeds
4. **Disable IOMMU** (IOMMU is broken - MUST disable)

See [BIOS Flashing Guide](../bios/flashing.md).

---

## Arch Linux Installation

### Prerequisites

- USB drive (4GB+)
- Ethernet connection (for initial setup)
- Passive DP-to-HDMI adapter (recommended)
- Arch Linux ISO from [archlinux.org](https://archlinux.org/download/)
- Familiarity with Linux command line

### Installation Steps

!!!info "Follow the Arch Wiki"
    Arch Linux installation should be done following the official [Arch Installation Guide](https://wiki.archlinux.org/title/Installation_guide). This ensures you understand the system you're building and can troubleshoot issues.

**Key BC-250 Specific Requirements:**

1. **Kernel Selection**
   - **Recommended:** the latest 6.18.x LTS (`linux-lts` if it tracks 6.18) or the newest stable series, see [Recommended kernels](kernel.md#recommended-kernels)
   - **AVOID:** Kernel 6.15.0-6.15.6, 6.17.8-6.17.10 (GPU initialization failures)

2. **Boot Parameters**
   - If black screen during installation, add `nomodeset` to kernel parameters
   - **IMPORTANT:** Remove `nomodeset` after drivers are installed

3. **Required Packages During Installation**
   ```bash
   # Base system
   pacstrap -K /mnt base linux-lts linux-firmware

   # Desktop environment (example with KDE)
   pacstrap -K /mnt plasma-meta kde-applications-meta

   # Graphics drivers (DO NOT install during archinstall, install after reboot)
   # mesa vulkan-radeon xf86-video-amdgpu

   # Network and basic utilities
   pacstrap -K /mnt networkmanager git base-devel
   ```

4. **Swap Configuration**
   - Traditional swap partition recommended
   - **Note:** ZRAM compatibility depends on swap configuration; users running ZRAM successfully with proper swap settings (2026). Only relevant for 512MB dynamic VRAM users experiencing issues.

5. **Bootloader**
   - GRUB recommended for BC-250
   - Configure with ability to edit boot parameters

6. **Enable Multilib** (for 32-bit support and Steam)
   - Edit `/etc/pacman.conf` before `pacstrap`
   - Uncomment `[multilib]` section

**After Installation - First Boot:**

1. If black screen, use `nomodeset`:
   - At GRUB, press `e`
   - Add `nomodeset` to kernel line
   - Press Ctrl+X to boot

2. Install Mesa and drivers (see Post-Installation section below)

3. **Backplate Cooling:** Active cooling on backplate is strongly recommended. No VRAM temperature sensor exists — passive cooling alone insufficient for sustained loads. Multiple 2026 reports confirm thermal throttling without active cooling solution.

---

## Manjaro Installation

### Installation Steps

1. **Download Manjaro ISO**
   - Get KDE or GNOME edition from [manjaro.org](https://manjaro.org/download/)
   - Flash to USB with balenaEtcher

2. **Boot and Install**
   - Boot from USB (should work without nomodeset)
   - Run Calamares installer
   - Follow on-screen instructions
   - Complete installation and reboot

3. **First Boot**
   - Update system:
     ```bash
     sudo pacman -Syu
     ```

**Community note:** "Out of the box after the BIOS flash, Manjaro KDE just booted fine"

---

## Post-Installation Optimization

After installation, run the automated setup script to configure BC-250 specifics.

### Automated Setup Script (Recommended)

**For Arch:**

This is a community script. A second one, [pnbarbeito/bc250-arch](https://github.com/pnbarbeito/bc250-arch), is listed on the [distributions page](distributions.md) (legacy, installs oberon-governor). Neither is maintained by this project, read the script before running it.

```bash
git clone https://github.com/eabarriosTGC/BC250--ARCH.git
cd BC250--ARCH
sudo chmod +x ./Arch-setup.sh
sudo ./Arch-setup.sh
```

**For Manjaro:**
```bash
git clone https://github.com/eabarriosTGC/BC250--ARCH.git
cd BC250--ARCH
sudo chmod +x ./bc520-manjaro.sh
sudo ./bc520-manjaro.sh
```

### What the Script Does

1. **Package Installation**
   - Installs base-devel, git, cmake, lm_sensors
   - Installs build tools for GPU governor

2. **RADV Environment Configuration**
   - Creates `/etc/environment.d/99-radv-bc250.conf`:
     ```bash
     RADV_DEBUG=nohiz
     ```
   - Fixes Z-buffer glitches. Note: `nocompute` is no longer needed on Mesa 25.1+ (compute queue disabled automatically)

3. **AMD GPU Kernel Module**
   - May create `/etc/modprobe.d/amdgpu-bc250.conf`:
     ```bash
     options amdgpu sg_display=0
     ```
   - Only required for kernels older than 6.10 (below the 6.12 minimum), so new installs should not set it; harmless if kept

4. **Temperature Sensors**
   - Loads nct6683 module
   - Creates `/etc/modules-load.d/nct6683-bc250.conf`
   - Enables temperature monitoring

5. **GPU Governor**
   - Installs cyan-skillfish-governor-smu from AUR
   - Enables dynamic frequency scaling (1000MHz-2300MHz+)
   - Without this, GPU is locked at 1500MHz

6. **Initramfs Regeneration**
   - Rebuilds initial RAM filesystem with new modules

---

## Kernel Parameters

After running the script, follow [Post-install setup](post-install.md#3-set-kernel-parameters) (CachyOS / Arch tab): remove `nomodeset`, set the optional parameters in `/etc/default/grub`, and run `sudo grub-mkconfig -o /boot/grub/grub.cfg`. See also [amdgpu.sg_display](kernel.md#amdgpusg_display).

---

## Verification

Run the checks in [Post-install setup](post-install.md#7-verify-the-setup) (Mesa, Vulkan driver, GPU name, governor, frequency, sensors). To install the utilities used by those checks:

```bash
sudo pacman -S mesa-utils vulkan-tools fastfetch nvtop htop
```

To check the GPU directly:

```bash
lspci | grep VGA
# Expected: AMD/ATI Device
```

If you see `llvmpipe`, check `dmesg | grep amdgpu` and the [troubleshooting section below](#gpu-not-detected-llvmpipe).

---

## GPU Governor

Install and verify the governor with [Post-install setup](post-install.md#2-install-the-gpu-governor). If you still run the legacy `oberon-governor`, check it with `systemctl status oberon-governor` and migrate to the SMU variant.

### Known Issue: Governor Not Working on Boot

**Symptom:** GPU stuck at 1500MHz until you run a game once

**Affected:** Arch, Manjaro, CachyOS (NOT Fedora/Bazzite)

**Workaround:** Launch any game/benchmark once after boot to activate

**Manual start:**
```bash
sudo systemctl restart cyan-skillfish-governor-smu  # or cyan-skillfish-governor-tt
```

---

## Additional Configuration

### Temperature Sensors

Set up the `nct6683` module with [Post-install setup](post-install.md#5-set-up-sensors), then run `sensors`. Expected output is `nct6686-isa-0a20`: with nct6687 you get CPU, System and Pump Fan readings, with nct6683 you get VIN0-16, fan1-fan5, AMD TSI and thermistors. If nothing shows, check `lsmod | grep -E 'nct6683|nct6687'` and `dmesg | grep nct6683`.

### Fan Control (Optional)

Set up the sensor module first, see [Post-install setup](post-install.md#5-set-up-sensors).

```bash
# Install CoolerControl for GUI
yay -S coolercontrol
```

### Gaming Tools

Steam, MangoHud, Goverlay, GameMode, Gamescope and the Proton GE manager (`protonup-qt`) are covered in [Post-install setup](post-install.md#6-gaming-tools-and-mangohud).

---

## Troubleshooting

### Black Screen on Boot

**Solution 1: Use nomodeset**
- At GRUB, press `e`
- Add `nomodeset` to kernel line
- Boot and reinstall Mesa
- Remove nomodeset and add proper parameters

**Solution 2: Check kernel**
```bash
uname -r
# If 6.15.0-6.15.6 or 6.17.8-6.17.10, install a working kernel
```

See [Recommended kernels](kernel.md#recommended-kernels) for a working version.

### GPU Not Detected / llvmpipe

```bash
# Check Mesa
pacman -Q mesa  # Should be 25.1.X+

# Update if needed
sudo pacman -Syu

# Check amdgpu module
lsmod | grep amdgpu

# Check for errors
dmesg | grep amdgpu
```

### Audio Problems (Pitched Down / Slowed)

**Symptom:** Audio sounds like robot, video playback slowed

**Cause:** a kernel bug in the DisplayPort audio clock for this chip, fixed upstream

**Solution:** Update the kernel. The current `linux` package has both fixes and `linux-lts` has the one for the large error; see the [DisplayPort audio page](../troubleshooting/audio.md) for the kernel table

**Alternative:** passive DP-to-HDMI adapter or USB audio adapter

### Screen Freezing (Broken Kernel Versions)

**Symptom:** Random freezes, kernel panics on kernels 6.15.0-6.15.6 or 6.17.8–6.17.10

**Solution:**
```bash
# Option 1: Install a recommended kernel (see Recommended kernels on the kernel page)
sudo pacman -S linux  # Check the version against the Recommended kernels table
# Or
# Option 2: Install LTS for guaranteed stability
sudo pacman -S linux-lts linux-lts-headers
sudo pacman -R linux

# Update GRUB
sudo grub-mkconfig -o /boot/grub/grub.cfg
sudo reboot

# Hold kernel updates if needed
# Add to /etc/pacman.conf:
IgnorePkg = linux
```

### KDE/SDDM Crashes with nomodeset

**Symptom:** KDE crashes when nomodeset is enabled

**Solution:**
- Don't use nomodeset if Mesa 25.1+ is installed
- If needed for install, remove before installing KDE

---

## Community Scripts

**Primary repository:**
- [eabarriosTGC/BC250--ARCH](https://github.com/eabarriosTGC/BC250--ARCH)
- [eabarriosTGC/Instalacion-de-Arch](https://github.com/eabarriosTGC/Instalacion-de-Arch-para-la-Placa-BC-250-AMD)

**Alternative script:**
- [pnbarbeito/bc250-arch](https://github.com/pnbarbeito/bc250-arch)

**Governor projects:**
- [Cyan Skillfish Governor SMU](https://github.com/filippor/cyan-skillfish-governor/tree/smu) (AUR, recommended)
- [Cyan Skillfish Governor TT](https://github.com/filippor/cyan-skillfish-governor) (AUR, alternative)

---

## Quick Reference

```bash
# System info
fastfetch

# GPU monitoring
nvtop

# Check GPU frequency
cat /sys/class/drm/card0/device/pp_dpm_sclk

# Check governor (use whichever you installed)
systemctl status cyan-skillfish-governor-smu

# Check temps
sensors

# Update system
sudo pacman -Syu

# Check Mesa
glxinfo | grep "OpenGL version"

# Check Vulkan
vulkaninfo | grep deviceName
```

---

**Related Guides:**
- [Fedora Setup](fedora.md)
- [Bazzite Setup](bazzite.md)
- [CachyOS Setup](cachyos.md)
- [GPU Governor](../system/governor.md)
