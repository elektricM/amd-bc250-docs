# Debian and PikaOS Setup Guide

<img src="https://cdn.simpleicons.org/debian" alt="Debian" width="48"/>

Debian and PikaOS offer stable, low-power options for the BC-250. While requiring more setup than other distributions, they provide excellent stability and lower idle power consumption.

**Status:** Works well with some effort
**Difficulty:** Intermediate to Advanced
**Base:** Debian 13 (trixie) with trixie-backports, or Testing/Sid
**Power Usage:** Lowest among tested distros

---

## Distribution Options

### Debian Testing/Sid

**Advantages:**
- Rock-solid stability
- Lower power consumption
- Full control over system
- Large package repository

**Considerations:**
- Requires Debian 13 (trixie) with trixie-backports, or Testing/Sid (older stable releases are too old)
- Debian 13 stable ships Mesa 25.0.7 (too old); use trixie-backports for Mesa 25.1+ (see [Mesa](mesa.md#debian-13-trixie))
- More manual configuration needed
- Kernel selection critical

### PikaOS

**Advantages:**
- Debian-based gaming distro
- Mesa 25.1+ out of box
- GPU frequency patch included by default
- Works well with BC-250
- Gaming optimizations pre-configured

**Considerations:**
- Smaller community than mainstream distros
- Based on Ubuntu/Debian packages
- Update schedule less frequent

---

## Why Choose Debian/PikaOS?

**Best for:**
- Users who prioritize stability over bleeding edge
- Lower idle power consumption (~50-60W vs ~70W on other distros)
- Those familiar with Debian ecosystem
- Gaming on PikaOS with less configuration

**Not ideal for:**
- Users wanting latest packages immediately
- Beginners (Fedora/Bazzite easier)
- Those needing bleeding-edge Mesa updates

---

## BIOS Requirements

Before installing, ensure BIOS is configured:

1. Flash modified BIOS (P3.00 or later recommended. P5.00_clv exists but may cause ReBAR/USB issues; test before relying on it.)
2. Set VRAM allocation (512MB dynamic recommended)
3. Configure fan speeds
4. **Disable IOMMU if experiencing stability issues** (not universal, but can help)

See [BIOS Flashing Guide](../bios/flashing.md).

---

## Debian Installation

### Prerequisites

- Debian 13 (trixie) ISO with trixie-backports, or a Testing/Sid ISO
- USB drive (4GB+)
- Ethernet connection recommended
- Passive DP-to-HDMI adapter

### Installation Steps

1. **Download the Debian ISO**
   - Get from [debian.org](https://www.debian.org/devel/debian-installer/)
   - Choose the Debian 13 (trixie) stable installer, or the "testing" installer

2. **Create Bootable USB**
   - Use balenaEtcher or dd

3. **Boot and Install**
   - May need `nomodeset` kernel parameter initially
   - Complete standard Debian installation
   - Choose desktop environment (GNOME or KDE)

4. **First Boot**
   - Boot with `nomodeset` if needed
   - Update system before continuing

---

## Post-Installation Setup

### 1. Add the Backports Repository

Debian 13 (trixie) stable ships Mesa 25.0.7, which is too old for the BC-250 (25.1.0 is the minimum, see [Mesa version requirements](mesa.md#version-requirements)). Use `trixie-backports`, not experimental.

```bash
echo "deb http://deb.debian.org/debian trixie-backports main contrib non-free non-free-firmware" | sudo tee /etc/apt/sources.list.d/backports.list

sudo apt update
```

---

### 2. Install Mesa from Backports

```bash
sudo apt install -t trixie-backports mesa-vulkan-drivers libgl1-mesa-dri mesa-utils
```

Verify installation:

```bash
glxinfo | grep "OpenGL version"
# Should show Mesa 25.1 or higher
```

!!!warning "Mesa 25.1+ Availability on Debian"
    Debian 13 stable and Linux Mint releases based on older Debian/Ubuntu may not have Mesa 25.1+ in the standard repositories. Use trixie-backports on Debian 13. On older Debian/Ubuntu bases, use a newer base or compile from source. See [Mesa](mesa.md#debian-13-trixie).

---

### 3. Install Kernel

**Option 1: Debian 6.12 LTS (fallback, Debian 13 default, use 6.12.78 or newer)**

```bash
sudo apt install linux-image-6.12
```

**Option 1b: newer kernel from trixie-backports**

As of 2026-12-15 `trixie-backports` carries kernel 7.3.4 ([source](https://packages.debian.org/trixie-backports/linux-image-amd64)). Run this in a terminal, after adding the backports line from the Mesa step above. Debian keeps your older kernel installed, so you can pick it in the boot menu if the new one misbehaves.

```bash
sudo apt install -t trixie-backports linux-image-amd64
```

**Option 2: Xanmod (Better Performance)**

```bash
# Add Xanmod repository
wget -qO - https://dl.xanmod.org/archive.key | sudo gpg --dearmor -o /usr/share/keyrings/xanmod-archive-keyring.gpg

echo 'deb [signed-by=/usr/share/keyrings/xanmod-archive-keyring.gpg] http://deb.xanmod.org releases main' | sudo tee /etc/apt/sources.list.d/xanmod-kernel.list

sudo apt update

# Install Xanmod LTS
sudo apt install linux-xanmod-lts-x64v3
```

**Which kernel:** use the latest 6.18.x longterm kernel or the newest stable series. Avoid 6.15.0-6.15.6 and 6.17.8-6.17.10 (broken). See [Recommended kernels](kernel.md#recommended-kernels) for the full table.

---

### 4. Configure Kernel Parameters

Remove `nomodeset` if you added it during installation (after Mesa is installed), then regenerate GRUB with `sudo update-grub`. See the Debian tab of [Post-install setup](post-install.md#3-set-kernel-parameters).

---

### 5. Install GPU Governor

Install `cyan-skillfish-governor-smu` from filippor's releases (`.deb` or tarball, recommended, no kernel patch needed) with the Debian tab of [Post-install setup](post-install.md#2-install-the-gpu-governor).

---

### 6. Configure Temperature Sensors

Install `lm-sensors` and load `nct6683` with the Debian tab of [Post-install setup](post-install.md#5-set-up-sensors).

---

### 7. Install Gaming Tools

Steam (with the i386 architecture enabled), MangoHud and GameMode: see the Debian tab of [Post-install setup](post-install.md#6-gaming-tools-and-mangohud).

---

## PikaOS Installation

PikaOS is a Debian-based gaming distro with BC-250 optimizations included.

### Installation Steps

1. **Download PikaOS ISO**
   - Get from [pikaos.org](https://pikaos.org) or GitHub releases
   - Choose KDE or GNOME edition

2. **Install Normally**
   - Flash ISO to USB
   - Boot and install (should work without nomodeset)
   - Complete installation

3. **Update System**
   ```bash
   sudo apt update && sudo apt upgrade
   ```

4. **Verify GPU Support**
   ```bash
   # Check Mesa version
   glxinfo | grep "OpenGL version"
   # Should show Mesa 25.1+

   # Check Vulkan
   vulkaninfo | grep deviceName
   # Should show: AMD Radeon Graphics (RADV GFX1013)
   ```

### PikaOS Benefits

- Mesa 25.1+ included by default
- GPU frequency patch pre-applied to kernel
- Governor support built-in (may need to enable)
- Gaming tools pre-installed
- Less configuration needed than vanilla Debian

---

## Verification

Run the checks in [Post-install setup](post-install.md#7-verify-the-setup). For the expected kernel version see [Recommended kernels](kernel.md#recommended-kernels).

---

## Known Issues

### Mesa Too Old

**Symptom:** vulkaninfo shows llvmpipe instead of radv

**Solution:**
- On Debian 13 stable, install Mesa from `trixie-backports` (stable has 25.0.7)
- Do not use experimental
- Verify with `apt policy mesa-vulkan-drivers`

### Kernel Compatibility Issues

**Symptom:** GPU initialization failures, black screens on 6.15.0-6.15.6 or 6.17.8–6.17.10

**Solution:**
- Use the latest 6.18.x LTS or a newer stable series, see [Recommended kernels](kernel.md#recommended-kernels)
- 6.12.78 or newer is the fallback
- Avoid 6.15.0-6.15.6 and 6.17.8–6.17.10 (known broken)

### Audio Issues

**Symptom:** Pitched down or silent audio over DisplayPort, slowed video playback

**Cause:** a kernel bug in the DisplayPort audio clock for this chip, fixed upstream

**Solution:**
- Update the kernel. Kernels 6.12.78 and newer (Debian 13's own kernel once fully updated), 6.18.20 and newer and all 7.x fix the large error; 7.2 also removes a small remaining drift. Details and the kernel table are on the [DisplayPort audio page](../troubleshooting/audio.md)
- Or use a passive DP-to-HDMI adapter or a USB audio adapter

---

## Power Consumption Benefits

Debian/PikaOS users report lower idle power consumption:

- **Debian:** ~50-60W idle
- **Other distros:** ~70W idle
- **Under load:** Similar across all distros (~150-235W)

This makes Debian ideal for:
- Always-on servers
- HTPC use cases
- Power-conscious users

---

## Package Management

### Update System

```bash
sudo apt update
sudo apt upgrade
```

### Install Software

```bash
# From standard repos
sudo apt install <package>

# From backports
sudo apt install -t trixie-backports <package>
```

### Hold Packages

To prevent unwanted upgrades:

```bash
sudo apt-mark hold linux-image-6.12-amd64
```

---

## Troubleshooting

### Black Screen on Boot

**Solution:**
1. Add `nomodeset` to kernel parameters at GRUB
2. Boot, install Mesa 25.1+
3. Remove `nomodeset` from /etc/default/grub
4. Run `sudo update-grub`
5. Reboot

### GPU Not Detected

```bash
# Check Mesa version
apt policy mesa-vulkan-drivers

# Should show installed from trixie-backports
# If not, reinstall:
sudo apt install -t trixie-backports mesa-vulkan-drivers libgl1-mesa-dri --reinstall
```

### Governor Not Working

```bash
# Check service
systemctl status cyan-skillfish-governor-smu

# Check logs
journalctl -u cyan-skillfish-governor-smu -f

# Restart service
sudo systemctl restart cyan-skillfish-governor-smu
```

---

## Performance Tuning

### Disable Mitigations (Optional)

Setting `mitigations=off` gives a performance boost at the cost of CPU security mitigations. Only use it if you understand the implications. See the Debian tab of [Post-install setup](post-install.md#3-set-kernel-parameters).

### Install Performance Tools

```bash
# nvtop for GPU monitoring
sudo apt install nvtop

# htop for system monitoring
sudo apt install htop

# CoolerControl for fan management (from GitHub releases)
```

---

## Community Resources

- **Debian:** [debian.org](https://www.debian.org/)
- **PikaOS:** [pikaos.org](https://pikaos.org)
- **Xanmod Kernel:** [xanmod.org](https://xanmod.org/)
- **GPU Governor:** [cyan-skillfish-governor-smu](https://github.com/filippor/cyan-skillfish-governor/tree/smu) (recommended) or [cyan-skillfish-governor-tt](https://github.com/filippor/cyan-skillfish-governor) (alternative)

---

## Quick Reference

```bash
# Update system
sudo apt update && sudo apt upgrade

# Check Mesa
glxinfo | grep "OpenGL version"

# Check GPU
vulkaninfo | grep deviceName

# Check governor
systemctl status cyan-skillfish-governor-smu

# Check GPU frequency
cat /sys/class/drm/card0/device/pp_dpm_sclk

# Check temps
sensors

# Update GRUB
sudo update-grub
```

---

**Related Guides:**
- [Fedora Setup](fedora.md)
- [Arch Linux Setup](arch.md)
- [Bazzite Setup](bazzite.md)
- [GPU Governor](../system/governor.md)
