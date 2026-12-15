# Alpine Linux Setup Guide

<img src="https://cdn.simpleicons.org/alpinelinux" alt="Alpine Linux" width="48"/>

Alpine Linux works on the BC-250, but setup is more manual than on mainstream desktop distributions. It is best suited to advanced users who want a lean server build, efficient compute-focused system, custom desktop environment, or OpenRC-based installation with minimal overhead.

**Status:** Working with manual setup  
**Difficulty:** Advanced  
**Init System:** OpenRC  
**Best For:** Minimal systems, server workloads, custom builds, and low resource usage

---

## Why Choose Alpine?

### Advantages

- Very small base system
- Low RAM and power usage (150 MB & 35 W)
- OpenRC instead of systemd
- Good fit for server or appliance-style deployments
- Easy to keep lean if you only install what you need

### Considerations

- Much less BC-250 testing than Fedora, Bazzite, Arch, or Debian
- Graphics and Vulkan setup is manual
- Governor installation is manual
- Some packages and workflows differ across Alpine branches
- Not the easiest choice for gaming-focused installs

!!! info "Best Use Case"
    Alpine is a strong choice if you want a stripped-down BC-250 system, especially for GPU/CPU power server use or custom environments where low overhead matters more than convenience.

---

## BIOS Requirements

Before installing Alpine, ensure BIOS is configured:

1. Flash modified BIOS (P3.00 or later recommended)
2. Set VRAM allocation to 512MB dynamic (recommended for shared VRAM / UMA, see [Dynamic VRAM](../bios/vram.md#dynamic-vram))

For LLM or GPU-compute workloads, consider a higher fixed split such as 8GB or 12GB VRAM, depending on whether you want to prioritize GPU memory or system RAM. See [What VRAM Split is Best?](../bios/vram.md#what-vram-split-is-best) for the trade-offs.

See [BIOS Flashing Guide](../bios/flashing.md).

---

## Installation Overview

### Prerequisites

- Alpine installation media
- Ethernet connection recommended
- Passive DP-to-HDMI adapter if needed
- Comfort with manual post-install configuration

### Base Installation

1. Boot the Alpine installer
2. If the display does not initialize properly, boot once with `nomodeset`
3. Run the normal Alpine install process with `setup-alpine`
4. Install to disk as usual
5. Reboot into the installed system

!!! warning "Remove nomodeset After Setup"
    If you used `nomodeset` during installation, remove it after the graphics stack is working. Leaving it enabled will prevent normal GPU acceleration.

---

## Post-Installation Setup

### 1. Update the Base System and Install an Editor

!!! info "doas and sudo"
    The commands below use `doas`, which `setup-alpine` configures for the admin user. If you installed `sudo` (it lives in the `community` repository, which is off by default), substitute `sudo` for `doas`.

```bash
doas apk update
doas apk upgrade
doas apk add nano
```

---

### 2. Check the Kernel

`setup-alpine` already installs Alpine's canonical kernel package, `linux-lts`. Check the running version against the known-broken BC-250 ranges in [Kernel Configuration](kernel.md) and the [recommended kernels](kernel.md#recommended-kernels):

```bash
uname -r
```

!!! warning "Kernel Selection Still Matters"
    Avoid known-broken BC-250 kernel ranges such as 6.15.0-6.15.6 and 6.17.8-6.17.10. If your `linux-lts` is in one of them, upgrade with `doas apk upgrade` and reboot. For a 7.x kernel, `linux-stable` is available from the `community` repository (see [step 3](#3-install-firmware-and-graphics-packages) for enabling it).

---

### 3. Install Firmware and Graphics Packages

```bash
doas apk add \
  linux-firmware-amdgpu \
  mesa mesa-gl mesa-dri-gallium \
  mesa-vulkan-ati vulkan-loader vulkan-tools
```

- `linux-firmware-amdgpu`: amdgpu firmware
- `mesa mesa-gl mesa-dri-gallium`: Mesa drivers
- `mesa-vulkan-ati vulkan-loader vulkan-tools`: RADV Vulkan driver, loader and `vulkaninfo`

**Optional, Vulkan development tools:** `shaderc` and some other packages are only in the `community` repository, which is disabled by default. You only need them if you plan to compile Vulkan programs, so skip this if you just want to play games. To enable it, edit the repository list in a terminal:

1. Open the file with the nano editor: `doas nano /etc/apk/repositories`
2. Find the line that ends in `/community`. It starts with `#`, which means it is switched off.
3. Delete the `#` at the start of that line, so it no longer begins with `#`.
4. Save with `Ctrl+O` then `Enter`, and quit nano with `Ctrl+X`.

Then refresh the package list and install the tools:

```bash
doas apk update
doas apk add vulkan-loader-dev glslang-dev spirv-headers shaderc cmake
```

---

### 4. Configure the Bootloader and Rebuild Boot Files

If you added `nomodeset` during installation, remove it from your bootloader configuration after Mesa and Vulkan are working.

See [Environment Variables](../drivers/environment.md#mitigationsoff) for details on `mitigations=off`.

Set the kernel parameters and rebuild boot files with the Alpine tab of [Post-install setup](post-install.md#3-set-kernel-parameters). It covers both extlinux (`/etc/update-extlinux.conf`, then `mkinitfs` and `update-extlinux`) and GRUB. If your install uses GRUB, make sure `grub` plus `grub-efi` (UEFI) or `grub-bios` (legacy BIOS) is installed and configured first.

---

### 5. Verify AMDGPU and Vulkan

After reboot, verify that firmware is present, the kernel driver loaded correctly, and the system is using the AMD GPU instead of software rendering:

```bash
lsmod | grep amdgpu
# Should show: amdgpu

doas dmesg | grep -i amdgpu
# Use this if you need the full amdgpu log for troubleshooting

vulkaninfo --summary
# Should list the AMD RADV Vulkan driver and GPU0
```

---

### 6. Install the GPU Governor

The BC-250 still benefits heavily from a governor on Alpine. This uses the SMU variant, built from source (see [GPU Governor Setup, Option 3: Build from Source](../system/governor.md#option-3-build-from-source) for the general build notes and [Configuration](../system/governor.md#cyan-skillfish-governor-smu-config) for the config file).

Install the build dependencies and enable D-Bus:

```bash
doas apk add git rust cargo libdrm-dev dbus
doas rc-service dbus start
doas rc-update add dbus default
```

Clone, build and install the binary and default config:

```bash
git clone --branch smu https://github.com/filippor/cyan-skillfish-governor.git cyan-skillfish-governor-smu
cd cyan-skillfish-governor-smu
cargo build --release

doas install -Dm755 target/release/cyan-skillfish-governor-smu /usr/local/bin/cyan-skillfish-governor-smu
doas mkdir -p /etc/cyan-skillfish-governor-smu
doas cp default-config.toml /etc/cyan-skillfish-governor-smu/config.toml
```

Install the D-Bus policy file that ships in the clone (the governor's bus name is `com.cyanskillfish.Governor`). `install -D` also creates `/etc/dbus-1/system.d`, which Alpine's `dbus` package does not ship:

```bash
doas install -Dm644 com.cyanskillfish.Governor.conf /etc/dbus-1/system.d/com.cyanskillfish.Governor.conf
doas rc-service dbus restart
```

Test it manually first. It should print `D-Bus performance mode service ready: com.cyanskillfish.Governor`:

```bash
doas cyan-skillfish-governor-smu --verbose /etc/cyan-skillfish-governor-smu/config.toml
```

---

### 7. Create an OpenRC Service for the Governor

Create `/etc/init.d/cyan-skillfish-governor-smu`:

```bash
doas nano /etc/init.d/cyan-skillfish-governor-smu
```

Then copy the following to your file:

```bash
#!/sbin/openrc-run
name="cyan-skillfish-governor-smu"
description="GPU governor for AMD Cyan Skillfish APU"
depend() {
    need dbus
}
command="/usr/local/bin/cyan-skillfish-governor-smu"
command_args="/etc/cyan-skillfish-governor-smu/config.toml"
command_background=true
pidfile="/run/${RC_SVCNAME}.pid"
output_log="/var/log/cyan-skillfish-governor-smu.log"
error_log="/var/log/cyan-skillfish-governor-smu.log"
```

Then enable it:

```bash
doas chmod +x /etc/init.d/cyan-skillfish-governor-smu
doas rc-update add cyan-skillfish-governor-smu default
doas rc-service cyan-skillfish-governor-smu start
doas rc-service cyan-skillfish-governor-smu status
```

If you edit the config later, restart it with `doas rc-service cyan-skillfish-governor-smu restart`.

Verify that the governor survives a reboot:

```bash
doas reboot
```

Then:

```bash
cat /sys/class/drm/card0/device/pp_dpm_sclk
```
```bash
# Example output:
# 0: 1000Mhz
# 1: 1500Mhz
# 2: 2000Mhz *
#
# The * indicates active frequency
```

---

## Troubleshooting

### Governor Does Not Start
**Symptoms:**  
- Bad GPU performance  
- On start or restart, `start-stop-daemon` reports `no matching processes found`  

**Solution:**  
- `dbus` is installed and enabled  
- The D-Bus policy file at `/etc/dbus-1/system.d/com.cyanskillfish.Governor.conf` is present  
- `libdrm-dev` was present during build  
- The binary is installed in `/usr/local/bin/`  
- The config file exists at `/etc/cyan-skillfish-governor-smu/config.toml`  

```bash
doas rc-service cyan-skillfish-governor-smu status
doas /usr/local/bin/cyan-skillfish-governor-smu --verbose /etc/cyan-skillfish-governor-smu/config.toml # to debug
```

### D-Bus AccessDenied Error
**Symptoms:**  
- Running `doas /usr/local/bin/cyan-skillfish-governor-smu --verbose /etc/cyan-skillfish-governor-smu/config.toml` returns:  
  `org.freedesktop.DBus.Error.AccessDenied: Connection ":1.0" is not allowed to own the service "com.cyanskillfish.Governor"`  

**Solution:** Install the policy file as shown in [step 6](#6-install-the-gpu-governor) and restart D-Bus. The governor only logs a D-Bus failure and keeps governing, so this does not stop frequency scaling by itself.

### Invalid Voltage/Frequency Curve
**Symptoms:**  
- The governor starts, but clocks or voltage behavior is unstable  
- Performance tuning changes do not apply correctly  

**Solution:**  
Keep the voltage curve monotonic: higher frequencies should not use less mV.

---

## Community Resources

- **Alpine Linux:** [alpinelinux.org](https://alpinelinux.org/)
- **Alpine Wiki:** [wiki.alpinelinux.org](https://wiki.alpinelinux.org/)
- **GPU Governor SMU Branch:** [cyan-skillfish-governor-smu](https://github.com/filippor/cyan-skillfish-governor/tree/smu)

---

## Related Guides

- [Debian Setup](debian.md)
- [Arch Linux Setup](arch.md)
- [Fedora Setup](fedora.md)
- [GPU Governor](../system/governor.md)
