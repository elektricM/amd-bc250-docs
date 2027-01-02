# Fedora Complete Setup Guide

<img src="https://cdn.simpleicons.org/fedora" alt="Fedora Workstation" width="48"/>

Step-by-step guide to installing and configuring Fedora on the BC-250.

## Overview

Fedora is the most recommended distribution for BC-250, offering:
- Easy installation process
- Mesa 26.3 in official repositories (Fedora 44 and 45)
- Extensive BC-250 community support
- Automated setup scripts available

## Prerequisites

- BC-250 board with BIOS flashed and configured
- USB drive (4GB+) for installation media
- Display connected via DisplayPort
- Keyboard and mouse (USB)
- Internet connection recommended

## Download Fedora

**Recommended Version:** Fedora 44 Workstation. Fedora 45 works too and has the same kernel and Mesa versions

**Download from:** [getfedora.org](https://getfedora.org/workstation/)

**Desktop Options:**
- **GNOME** (default) - Modern, clean interface
- **KDE Plasma** (Fedora Spins) - Highly customizable, recommended by many users

## Create Installation Media

**Using Fedora Media Writer (Recommended):**
1. Download [Fedora Media Writer](https://getfedora.org/fmw)
2. Run and select Fedora Workstation
3. Select your USB drive
4. Click "Write" and wait

**Using balenaEtcher:**
1. Download ISO from Fedora website
2. Download [balenaEtcher](https://www.balena.io/etcher/)
3. Select ISO, select USB drive, flash

## Installation

### Step 1: Boot Installation Media

1. Insert USB drive into BC-250
2. Power on the BC-250
3. System should boot to GRUB menu

!!!warning "Black Screen Issue"
    If you get a black screen, the installer is trying to use the GPU before drivers are loaded.

### Step 2: Select Boot Mode

!!!warning "Fedora 42 and 43 are End of Life"
    Fedora 43 reached EOL on 2026-12-02 and gets no more kernel, Mesa or security updates ([Bodhi](https://bodhi.fedoraproject.org/releases/)). Upgrade to Fedora 44.

**For Fedora 44 with a working kernel (see [Recommended kernels](kernel.md#recommended-kernels)):**

You can try the standard "Install Fedora" option. If it boots successfully, no need for basic graphics mode.

**If you get a black screen:**

1. At GRUB menu, select **"Troubleshooting"**
2. Choose **"Install Fedora Workstation in basic graphics mode"**
3. This enables `nomodeset` automatically

!!!info "Nomodeset May Not Be Required"
    On Fedora with a working kernel version, nomodeset is often no longer needed during installation. However, if you encounter a black screen, use basic graphics mode.

!!!info "Recommended Kernel Versions"
    - Use the latest 6.18.x LTS or the newest stable series, see [Recommended kernels](kernel.md#recommended-kernels)
    - Kernels 6.17.8-6.17.10 and 6.15.0-6.15.6: Known broken, avoid
    - Note: Unpatched kernels have 1000–2000 MHz frequency limits. Custom kernel compilation or distro patches (e.g., CachyOS) unlock higher ranges.

### Step 3: Complete Installation

1. Select language
2. Choose installation destination (your M.2 SSD)
3. Configure network (optional but recommended)
4. Create user account
5. Set root password (optional)
6. Click "Begin Installation"
7. Wait for installation to complete
8. Click "Reboot System"

**Note:** System will reboot with `nomodeset` still active (limited resolution is normal for now).

## Post-Installation Setup

### Step 1: First Boot and Update

```bash
# Update system
sudo dnf upgrade --refresh
```

### Step 2: Install Dependencies

```bash
sudo dnf install -y git cmake make gcc-c++ libdrm-devel lm_sensors
```

### Step 3: Continue with the shared post-install steps

As of 2027-01-01 Fedora 44 and 45 ship kernel 7.3.11 and Mesa 26.3.3 ([Bodhi](https://bodhi.fedoraproject.org/)). Both are usable, so no extra Mesa setup is needed. Then follow [Post-install setup](post-install.md): verify Mesa, install the governor (COPR `filippor/bazzite`), remove `nomodeset` and set kernel parameters (GRUB with `grub2-mkconfig`), install the ACPI tables, set up sensors and run the verification checks. Reboot when you are done.

!!!info "Governor Package"
    The `filippor/bazzite` COPR provides both `cyan-skillfish-governor-smu` (recommended, no kernel patch needed) and `cyan-skillfish-governor-tt` (alternative, requires kernel patch). Confirmed stable as of Mar 2026.

## Install Gaming Software

### Steam

```bash
sudo dnf install steam
```

**Proton for Windows games:** nothing to enable. Since June 30, 2025, Steam uses Proton [by default](https://store.steampowered.com/news/app/593110/view/500577186633220571) for games without a Linux version.

To use another version for all of them, go to Settings → Compatibility and change "Default compatibility tool" ([which Proton version to pick](https://steamvaults.org/blog/steam-linux-native-vs-proton-build#which-proton)).

### Proton GE (Recommended)

```bash
# Install ProtonUp-Qt
sudo dnf install protonup-qt

# Run ProtonUp-Qt and install latest Proton-GE
```

### Gaming Tools

MangoHud, Goverlay, GameMode and Gamescope are covered in [Post-install setup](post-install.md#6-gaming-tools-and-mangohud).

## Optional: Hold Kernel Version

Since kernel 6.15.0-6.15.6 and 6.17.8–6.17.10 break BC-250, you may want to prevent automatic kernel updates to broken versions. See [Recommended kernels](kernel.md#recommended-kernels) for working versions:

```bash
# Install versionlock plugin
sudo dnf install python3-dnf-plugin-versionlock

# Lock current kernel
sudo dnf versionlock add kernel

# To unlock later:
# sudo dnf versionlock delete kernel
```

## Troubleshooting

### Display Still Not Working After Setup

```bash
# Check amdgpu module loaded
lsmod | grep amdgpu

# Check for errors
dmesg | grep amdgpu

# Verify Mesa
glxinfo | grep -i "opengl renderer"
# Should NOT show "llvmpipe"
```

### Governor Not Starting

```bash
# Check governor service
sudo systemctl status cyan-skillfish-governor-smu

# Check logs
sudo journalctl -u cyan-skillfish-governor-smu

# Restart service
sudo systemctl restart cyan-skillfish-governor-smu
```

### Low FPS in Games

```bash
# Verify GPU is being used (not CPU rendering)
# Run game with MangoHud:
mangohud steam

# Check GPU frequency scaling
cat /sys/class/drm/card0/device/pp_dpm_sclk
# Should show frequencies changing under load
```

## Fedora-Specific Issues

### Kernel Auto-Update to Broken Version

**Symptom:** System breaks after update
**Cause:** Kernel 6.15.0-6.15.6 or 6.17.8-6.17.10 breaks BC-250 (6.17.11+ is fixed)

**Solution:**
```bash
# Boot into rescue mode or older kernel
# Remove broken kernel (example for 6.15.5)
sudo dnf remove kernel-6.15.5\*
# Or for 6.17.8-6.17.10 range
sudo dnf remove kernel-6.17.9\*

# Upgrade to the latest kernel (recommended on Fedora)
sudo dnf upgrade kernel
```

Fedora ships the current stable kernel series, not a longterm one. Its
last 6.18 build was 6.18.16, which still has the DP audio bug, so stay
on the current Fedora kernel rather than pinning 6.18. See
[Recommended kernels](kernel.md#recommended-kernels).

### MTG Arena Crashes on Fedora

**Symptom:** Magic: The Gathering Arena crashes/freezes
**Workaround:** Some users report better stability on Manjaro or Bazzite
**Possible Fix:** Try different Proton version

## Performance Tuning

### CPU Frequency Scaling

!!!info "Requires ACPI Fix"
    CPU frequency scaling is not available by default on BC-250. Install the [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) SSDT-PST table to enable cpufreq with 8 P-states (800-3200 MHz). With the fix, `schedutil` governor is recommended:

    ```bash
    echo schedutil | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
    ```

### Optimize for Low Latency

```bash
# Edit /etc/sysctl.conf
sudo nano /etc/sysctl.conf

# Add:
vm.swappiness=180
vm.vfs_cache_pressure=50

# Apply
sudo sysctl -p
```

## Desktop Environment Tips

### KDE Plasma

- Wayland works well on Plasma 6
- Configure compositor for lowest latency:
  - System Settings → Display → Compositor
  - Set latency to "Low" or "Lowest"

### GNOME

- Most stable desktop environment for BC-250
- Wayland generally stable
- Recommended for reliability

## See Also

- [Kernel Requirements](kernel.md)
- [Mesa Installation](mesa.md)
- [GPU Governor Setup](../system/governor.md)
- [Distribution Comparison](distributions.md)
