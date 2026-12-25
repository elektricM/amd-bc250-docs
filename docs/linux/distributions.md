---
description: "Which Linux distribution to run on the AMD BC-250: Fedora, Bazzite, CachyOS, Arch, Debian and Alpine compared, with pros, cons and setup notes."
---

# Linux Distribution Recommendations

Choosing the right Linux distribution for your BC-250 is important for a smooth experience. This guide covers tested distributions with their pros, cons, and suitability.

## Quick Recommendations

| User Type | Recommended Distro | Reason |
|-----------|-------------------|--------|
| **Beginners** | Fedora 43 or Bazzite | Easy setup, works out-of-box, good documentation |
| **Gaming Focus** | Bazzite | Steam Deck experience, pre-configured for gaming |
| **Performance** | CachyOS | Optimized packages, best frame times |
| **Advanced Users** | Arch Linux | Full control, latest packages |
| **Stability** | Debian/PikaOS | Rock-solid, good for production work |
| **Minimal / DIY** | Alpine Linux | Tiny OpenRC-based system for advanced manual setups |

## Community Setup Toolkits

Several community projects bundle the common post-install steps (governor, overclock, swap, compute-unit unlock) into one script or menu. They move fast and aren't maintained here, so read what they do before running them. The per-distro guides below stay the reference for what each step actually does.

- **Bazzite:** [NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine) gives you one-shot tuning scripts plus a 3D-printed case.
- **CachyOS:** [redbeard1083/bc250-toolkit](https://github.com/redbeard1083/bc250-toolkit) is a menu-driven setup covering governor, swap, on-the-fly overclock and compute-unit unlock. It needs the Limine bootloader.
- **Arch:** [pnbarbeito/bc250-arch](https://github.com/pnbarbeito/bc250-arch) installs oberon-governor and mesa-git; [Boundbygravity/bc250-arch-setup](https://github.com/Boundbygravity/bc250-arch-setup) is a post-install setup script.

## Fedora 43 (Most Recommended for Beginners)

!!!warning "Fedora 42 is End of Life"
    Fedora 42 reached EOL. Upgrade to Fedora 43.

### Overview

**Status:** Highly recommended, most tested
- **Desktop:** GNOME or KDE Plasma
- **Kernel:** latest 6.18.x LTS or newer stable, see [Recommended kernels](kernel.md#recommended-kernels)
- **Mesa:** 25.x in mainline repos (Fedora 43)

### Pros

- Easiest setup with automated scripts
- Mesa 25.1 now in official repositories (no COPR needed)
- Extensive community documentation
- Good power efficiency (~10W less idle vs some distros)
- Strong hardware support

### Cons

- Kernel 6.15.0-6.15.6 and 6.17.8–6.17.10 break BC-250 (see [Recommended kernels](kernel.md#recommended-kernels))
- Some users report MTG Arena crashes specifically on Fedora
- Auto-updates can break things if not careful

!!!info "Governor Installation Command"
    Use `sudo dnf copr enable filippor/bazzite && sudo dnf install cyan-skillfish-governor-smu` (confirmed Mar 2026).

### Setup Resources

- Automated script: [mothenjoyer69/bc250-documentation](https://github.com/mothenjoyer69/bc250-documentation)
- Governor COPR: `filippor/bazzite`
- [Detailed Fedora Setup Guide](fedora.md)

### Installation Notes

!!!warning "Use Basic Graphics Mode"
    During installation, select "Troubleshooting" → "Install in Basic Graphics Mode" to avoid black screen issues.

## Bazzite (Best for Gaming)

### Overview

**Status:** Steam Deck-like experience, works OOTB
- **Base:** Fedora Atomic (immutable)
- **Desktop:** Deck UI or Desktop Mode (GNOME/KDE)
- **Kernel:** Bazzite's own kernel (stock BC-250 clock limits; use the SMU governor)
- **Mesa:** 25.1+ out-of-box

### Pros

- Works out-of-box with latest ISO
- Immutable system (harder to break)
- Governor installation script available
- Steam Deck UI for couch gaming
- Pre-configured for gaming

### Cons

- Immutable system harder to customize
- Some users report sleep/wake issues
- Package installation more complex (rpm-ostree)
- Updates can occasionally break things (use pinning)

### Setup

After installation, follow [Post-install setup](post-install.md) (governor, kernel parameters, ACPI tables, sensors).

```bash
# Pin working version after successful boot:
rpm-ostree pin 0
```

### Recovery

If an update breaks your system:

```bash
# Rollback to previous version
rpm-ostree rollback
systemctl reboot
```

## CachyOS (Best Performance)

### Overview

**Status:** Best gaming performance, requires advanced setup
- **Base:** Arch Linux with optimized repos
- **Kernel:** 6.12 LTS (cachyos-lts)
- **Scheduler:** BORE scheduler for better frame times
- **Mesa:** 25.1+ by default

### Pros

- Best overall gaming performance
- BORE scheduler improves frame latency
- Optimized packages (v3/v4 CPU instructions)
- Kernel manager GUI for easy patching
- Latest software

### Cons

- May need Arch migration if standard ISO fails
- SMU governor now available via AUR packages without requiring a pre-patched kernel
- Kernel 6.15.0-6.15.6 and 6.17.8–6.17.10 cause panics (see [Recommended kernels](kernel.md#recommended-kernels))
- More complex setup

!!!success "SMU Governor Alternative"
    Install the cyan-skillfish-governor-smu or cyan-skillfish-governor-tt package from AUR. Kernel patches are no longer required; the governor controls frequency/voltage directly.

### Installation Method

**Option 1: Arch + Migration (Recommended)**

1. Install Arch Linux following the [Arch Installation Guide](https://wiki.archlinux.org/title/Installation_guide)
2. Use `linux-lts` kernel (see [Recommended kernels](kernel.md#recommended-kernels))
3. Boot with `nomodeset` if needed (remove after driver installation)
4. Use CachyOS migration script from their documentation
5. Install CachyOS LTS kernel during migration
6. Install kernel manager: `pacman -S cachyos-kernel-manager`
7. Select LTS kernel (6.12.x)

**Option 2: Custom ISO (Advanced)**

Build CachyOS ISO with LTS kernel:

```bash
git clone https://github.com/CachyOS/CachyOS-Live-ISO
cd CachyOS-Live-ISO
# Replace stable kernel with LTS
grep -rl 'linux-cachyos' ./ | xargs sed -i 's/linux\-cachyos/linux\-cachyos\-lts/g'
# Build ISO (follow repo instructions)
```

## Arch Linux (Maximum Control)

### Overview

**Status:** Works well, requires manual configuration
- **Desktop:** Your choice
- **Kernel:** see [Recommended kernels](kernel.md#recommended-kernels)
- **Mesa:** 25.1+ from official repos

### Pros

- Rolling release (latest packages)
- Full control over system
- Excellent documentation (Arch Wiki)
- Works with bc250-arch automated script
- AUR provides extensive software library

### Cons

- Manual setup required
- More maintenance needed
- Easier to break if not careful
- Steeper learning curve

### Installation

**Option 1: Automated Script**

```bash
# Clone and run the pnbarbeito/bc250-arch script (legacy community script, installs oberon-governor)
git clone https://github.com/pnbarbeito/bc250-arch
cd bc250-arch
./install.sh
```

**Option 2: Manual Installation**

Follow the [Arch Installation Guide](https://wiki.archlinux.org/title/Installation_guide), then:

```bash
# Install required packages after base installation:
pacman -S base-devel cmake git mesa vulkan-radeon

```

Then follow [Post-install setup](post-install.md).

## Debian / PikaOS (Stable Choice)

### Overview

**Status:** Very stable, requires some manual work
- **Kernel:** Debian 13 default 6.12.78 or newer, or Xanmod, see [Recommended kernels](kernel.md#recommended-kernels)
- **Mesa:** 25.1+ from trixie-backports (Debian 13 stable has 25.0.7), see [Mesa](mesa.md#debian-13-trixie)
- **Desktop:** GNOME or KDE Plasma

### Pros

- Extremely stable
- Fast and secure
- Low power consumption (55W idle under Plasma)
- Good for production/work use
- Mature ecosystem

### Cons

- Requires manual compilation of some components
- Fewer gaming-specific optimizations
- Mesa from trixie-backports on Debian 13
- Qt 6.83+ required for Plasma to work properly

### PikaOS (Debian-based Gaming Distro)

**Features:**
- Debian base with gaming focus
- Mesa 25.1+ out-of-box
- GPU frequency patch included by default
- Easier than vanilla Debian for gaming

**Setup:**
- Download and install PikaOS
- Works mostly out-of-box
- Install governor manually

## SkillFishOS (Built for This Board)

!!!info "Community-maintained, not verified by the docs maintainers"
    SkillFishOS is a separate project by [@MTSistemi](https://github.com/MTSistemi). It is not maintained here and this guide has not tested it. Everything below is taken from the project's own README and release notes, so read those before you install it.

**What the project says it is** ([README](https://github.com/MTSistemi/SkillFishOS)):

- Based on Debian sid (unstable, rolling), with the KDE Plasma desktop, licensed GPL-3.0
- Two editions: **BC-250** and **Generic x86-64**
- Its own `linux-tkg` kernel with BC-250 patches (GPU clock range 350-2230 MHz, and an opt-in 40 CU unlock)
- Btrfs with Snapper snapshots, so you can roll back from the GRUB menu
- Board-specific packages come from the project's own signed apt repository. The kernel is the exception: `skillfishos-kernel` is a small package that downloads the kernel `.deb` from the project's GitHub Releases

Unlike the other entries on this page, it is not a general distribution that you tune for the BC-250 afterwards. The tuning is part of the image.

!!!warning "The 8-core unlock reboots the board by itself"
    SkillFishOS includes the [8-core CPU unlock](../system/8core-unlock.md). According to the project's [26.06.4 release notes](https://github.com/MTSistemi/SkillFishOS/blob/main/RELEASE-NOTES-26.06.4.md) it is off by default and is switched on from the Tuner, and once on it causes one extra reboot on every cold start. Read the 8-core page before you turn it on.

!!!warning "Installed from an image older than 26.06.4?"
    The project's [26.06.4 release notes](https://github.com/MTSistemi/SkillFishOS/blob/main/RELEASE-NOTES-26.06.4.md) explain that older images were built by cloning the developer's own board and carried files that belong to that one machine. Read those notes and the project's [changelog](https://github.com/MTSistemi/SkillFishOS/blob/main/CHANGELOG.md) to see what to remove.

**Getting it:** download the **BC-250** edition ISO from the project's [SourceForge files](https://sourceforge.net/projects/skillfishos/files/). If a checksum file is next to the ISO, check it before writing the ISO to a USB stick.

- Project site and documentation: <https://www.skillfishos.com>
- Source: [MTSistemi/SkillFishOS](https://github.com/MTSistemi/SkillFishOS)

## Alpine Linux (Minimal Advanced Option)

### Overview

**Status:** Viable, but lightly tested and fully manual
- **Base:** Alpine Linux
- **Init:** OpenRC
- **Kernel:** `linux-lts` recommended (canonical Alpine kernel package)
- **Mesa:** Use a branch with Mesa 25.1+ available

### Pros

- Extremely small base install
- Clean package management
- Good for custom appliances or lean desktops
- Lower background overhead than heavier desktop distros

### Cons

- Not beginner-friendly
- Much less BC-250 testing than Fedora/Bazzite/Arch/Debian
- Manual governor integration
- Desktop stack and firmware setup take extra work

### Setup

```bash
# Install graphics stack and firmware
sudo apk add linux-lts linux-firmware-amdgpu mesa-dri-gallium mesa-vulkan-ati mesa-gl

# Optional: turn off CPU mitigations (Alpine kernels are 6.12+, so amdgpu.sg_display=0 is not needed)
# /etc/update-extlinux.conf
default_kernel_opts="quiet mitigations=off"

sudo update-extlinux
```

See the [Detailed Alpine Setup Guide](alpine.md).

## Manjaro (Easy Arch Alternative)

### Overview

**Status:** Works out-of-box
- **Base:** Arch Linux (user-friendly)
- **Desktop:** KDE Plasma or GNOME (GNOME more stable)
- **Kernel:** see [Recommended kernels](kernel.md#recommended-kernels)

### Pros

- Boots from USB without issues
- Latest KDE Plasma works well
- GPU governor installs easily
- Good hardware detection
- Easier than Arch for beginners

### Cons

- Some boot issues for certain users (ensure IOMMU is disabled)
- Less tested than Fedora/Bazzite
- Delayed package updates compared to Arch

### Notes

- Works well with KDE + Wayland
- Some games work better than on Fedora (e.g., MTG Arena)

## Also Works Well

### Ubuntu

**Status:** Works with updated Mesa
- **Mesa:** 25.1+ available via PPAs. Ubuntu 26.04 daily server ISO includes Mesa 25+ and kernel 6.17/6.18 with out-of-box BC-250 support.
- **Kernel:** 6.18.x LTS recommended
- **Desktop:** GNOME by default

**Pros:**
- Large user base
- Extensive documentation
- Long-term support (LTS) versions

**Cons:**
- Requires adding PPAs for latest Mesa
- Less tested on BC-250 than Fedora/Bazzite
- May need manual configuration

**Setup:**
```bash
# Add PPA for a recent Mesa (25.1.0 is the minimum)
sudo add-apt-repository ppa:kisak/kisak-mesa
sudo apt update && sudo apt upgrade

# Install governor (build from source)
```

### SteamOS

**Status:** Now works - Mesa updated
- **Base:** Arch-based immutable system
- **Mesa:** Now includes 25.1+ in recent updates
- **Desktop:** KDE Plasma with Steam Deck UI

**Pros:**
- Steam Deck experience
- Gaming-optimized
- Immutable system

**Cons:**
- Less flexible than standard distros
- Valve's update schedule
- Limited testing on BC-250

**Note:** Previously not recommended due to old Mesa, but recent updates have addressed this issue.

### Omarchy Linux

**Status:** Works well on BC-250 (tested on BIOS P3.00, PCI `1002:13fe`)
- **Base:** Arch Linux (Hyprland + Wayland, Limine UKI, Btrfs + Snapper snapshots)
- **Kernel:** `linux-omarchy` (tested on `7.3.10-6-omarchy`; mainline Arch `linux` also selectable via `omarchy kernel`)
- **Mesa:** Latest Arch repositories (`26.3.x`, RADV works out-of-box)

**Pros:**
- Pre-configured Arch + Hyprland desktop with Limine bootloader and automatic Snapper snapshots
- Built-in Btrfs swapfile hibernation tooling (`omarchy hibernation setup`) and kernel command-line manager (`omarchy-boot-cmdline`)
- Recent Arch kernels and Mesa out of the box

**Cons:**
- Opinionated keyboard-driven Hyprland workflow
- Enables ZRAM by default (see [ZRAM conflicts](../troubleshooting/stability.md#zram-conflicts) if running memory-hungry games with 512MB dynamic VRAM)

**Notes:**
- Project site: <https://omarchy.org/>
- Native S4 hibernation works on BC-250 after setting `amdgpu.reset_method=3` via `omarchy-boot-cmdline` and disabling early `kms` (`OMARCHY_SPLASH_NO_KMS=1` in `/etc/mkinitcpio.conf.d/`) before running `omarchy-boot-rebuild` (see [Power State and Sleep Issues](../troubleshooting/stability.md#power-state-and-sleep-issues)).

### Kernel Compatibility

!!!danger "Avoid Broken Kernel Versions"
    Kernel 6.15.0-6.15.6 and 6.17.8–6.17.10 cause kernel panics and GPU initialization failures on BC-250. **Use the latest 6.18.x LTS or a newer stable series, see [Recommended kernels](kernel.md#recommended-kernels).**

!!!warning "GPU Stability Testing"
    CLI stress tests (Furmark, etc.) may not catch GPU instability reliably. BC-250 design causes full system crashes at unstable voltages without artifacting first. Users attempting frequency tuning need this warning to prevent data loss. Incremental tuning with small voltage steps is required; always save work frequently when testing.

## Distribution Comparison Table

| Feature | Fedora | Bazzite | CachyOS | Arch | Debian | Alpine |
|---------|--------|---------|---------|------|--------|--------|
| **Ease of Setup** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐ |
| **Gaming Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **Stability** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Documentation** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| **Power Efficiency** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Customization** | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## Desktop Environment Recommendations

### GNOME (Recommended for Stability)

**Works on:** Fedora, Bazzite, Arch, Debian
- Modern, clean interface
- Good Wayland support
- Resource-efficient
- **Most stable choice for BC-250**
- No known major issues

### KDE Plasma

**Works on:** Fedora, Manjaro, Arch, Debian
- Highly customizable
- Wayland support improving (Plasma 6+)
- Feature-rich
- **Historical issues:** Had Qt RDSEED bug crashes (fixed as of mid-2025)
- **Current status:** Works now, but GNOME has better track record

### Cinnamon

**Works on:** Fedora, Debian
- Traditional desktop
- X11-based (very stable)
- Lightweight
- Good choice for stability

## Installation Flow Comparison

### Fedora (Easiest)

1. Download Fedora 43 Workstation ISO
2. Flash to USB
3. Boot in "Basic Graphics Mode"
4. Install normally
5. Run setup script
6. Done

### Bazzite (Gaming-Focused)

1. Download Bazzite ISO (Desktop or Deck variant)
2. Flash to USB
3. Boot and install
4. Run governor installation script
5. Optional: Configure Deck UI
6. Done

### CachyOS (Performance)

1. Download Arch ISO
2. Install Arch following the [Arch Installation Guide](https://wiki.archlinux.org/title/Installation_guide)
3. Use `linux-lts` kernel during installation
4. Boot Arch
5. Run CachyOS migration script
6. Install CachyOS LTS kernel
7. Configure system
8. Install governor

## Common Issues by Distribution

### Fedora

- **Issue:** Kernel 6.15.0-6.15.6 and 6.17.8-6.17.10 break GPU
- **Solution:** Pin kernel to 6.18 LTS

### Bazzite

- **Issue:** Updates sometimes break system
- **Solution:** Use `rpm-ostree pin 0` and rollback if needed

### CachyOS/Arch

- **Issue:** Governor doesn't auto-start on boot
- **Solution:** Run game once to activate, or check service status

### Debian

- **Issue:** Requires manual Mesa compilation
- **Solution:** Use trixie-backports (Debian 13 stable has Mesa 25.0.7)

## Switching Distributions

If you want to try a different distribution:

1. **Back up your data** (M.2 SSD contents)
2. **Flash new distro** to USB
3. **Boot and install** (will overwrite previous install)
4. **Reconfigure BIOS** if needed
5. **Reinstall software** and restore data

!!!tip "Test Before Committing"
    Try distributions as live USB before installing to ensure compatibility with your hardware.

## See Also

- [Fedora Detailed Setup Guide](fedora.md)
- [Alpine Setup Guide](alpine.md)
- [Kernel Requirements](kernel.md)
- [Mesa Driver Installation](mesa.md)
- [Getting Started Guide](../getting-started/quick-start.md)
