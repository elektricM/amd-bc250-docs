# Quick Reference Guide

Short answers with links to the full pages. Commands run in a terminal.

## Quick Start Checklist

**Hardware:**

- BC-250 board
- 300W+ 12V PSU with PCIe 8-pin
- High static pressure 120mm fan (Arctic P12/P14)
- DisplayPort cable or passive DP-HDMI adapter
- USB stick (FAT32) for the BIOS flash
- M.2 NVMe SSD (optional but recommended)
- USB WiFi adapter (the board has no wireless)

**Software:**

1. Flash the modded BIOS ([TuxThePenguin0 GitLab](https://gitlab.com/TuxThePenguin0/bc250-bios/), steps in [BIOS Flashing](../bios/flashing.md)).
2. Set the UMA Frame Buffer Size to 512MB and disable IOMMU in the BIOS.
3. Clear CMOS (critical after a USB flash).
4. Install Fedora or Bazzite, using "Basic Graphics Mode" (`nomodeset`) if the installer shows no display.
5. Install Mesa 25.1 or newer ([Mesa](../linux/mesa.md#version-requirements)) and a GPU governor (below).
6. Remove `nomodeset` from GRUB once the drivers are installed.

[Full quick start guide](../getting-started/quick-start.md)

---

## Critical Settings

### BIOS

| Setting | Value | Why |
|---------|-------|-----|
| UMA Frame Buffer Size | 512MB | Dynamic VRAM allocation |
| IOMMU | **Disabled** | Causes display failures and crashes |

[BIOS guide](../bios/flashing.md)

### Kernel

- **Use:** the latest 6.18.x LTS or the newest stable series, minimum 6.12, see [Recommended kernels](../linux/kernel.md#recommended-kernels).
- **Avoid:** 6.15.0-6.15.6 and 6.17.8-6.17.10 (GPU fails to start).
- **`nomodeset`:** only during install, remove it afterwards.

### Kernel parameters

Edit `GRUB_CMDLINE_LINUX_DEFAULT` in `/etc/default/grub` (see [GRUB](#grub-configuration) below; Bazzite, Fedora and CachyOS differ, see [Linux basics](../linux/basics.md#add-a-kernel-parameter)). The standard value is `quiet`. `mitigations=off` is optional, disables CPU security mitigations and speeds up some games. `amdgpu.sg_display=0` is only for kernels older than 6.10. More in [Kernel](../linux/kernel.md#required-kernel-parameters).

---

## Power & Cooling

| State | Power |
|-------|-------|
| Idle | 33 to 82 W |
| Games | 168 to 225 W |
| FurMark | 210 to 350 W |

[Where these come from](../hardware/power.md#measured-power-consumption)

| State | Temperature |
|-------|-------------|
| Idle | 40-60°C |
| Gaming | 70-85°C |
| Stress | 85-90°C, caution |
| Critical | above 90°C, too hot |

Fans: **Arctic P12 Max** (4.35 mmH2O, best value), **Noctua NF-A12x25** (quieter, premium), **Arctic P14 PWM PST** (140mm, 2.40 mmH2O).

!!!warning "High static pressure required"
    Regular case fans are not enough. Use a P12-class fan.

[Cooling guide](../hardware/cooling.md)

---

## Operating System and Drivers

- **Recommended:** Fedora 44 Workstation (easiest), Bazzite (gaming), CachyOS (performance, harder setup).
- **Also works:** Manjaro, Arch, Debian, SteamOS (with effort).
- These docs are Linux only.

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Mesa | 25.1.0 | see [Mesa](../linux/mesa.md#version-requirements) |
| Kernel | 6.12 | see [Recommended kernels](../linux/kernel.md#recommended-kernels) |
| Governor | any | cyan-skillfish-governor-smu |

[Linux setup guide](../linux/distributions.md)

---

## VRAM

**512MB dynamic (recommended):** memory is shared between CPU and GPU automatically. By default about 8.25 GB is GPU-addressable; with the `gttsize`/`ttm.pages_limit` override about 14.4 GiB, see [VRAM](../bios/vram.md#raising-the-dynamic-vram-limit).

**Fixed splits (RAM/VRAM):** 10GB/6GB for AAA games, 8GB/8GB balanced and good for AI/compute, 12GB/4GB for light gaming.

If RDR2 or Company of Heroes 3 crash on 512MB dynamic, switch to 10GB/6GB fixed.

[VRAM guide](../bios/vram.md)

---

## Display

| Method | Resolution | Audio |
|--------|------------|-------|
| Native DP | up to 4K60 | yes, best option |
| Passive DP-HDMI | up to 1440p60 | yes, most common |
| Active DP-HDMI | 4K60+ | yes |
| USB DAC | n/a | yes, workaround |

!!!info "DisplayPort audio needs a current kernel"
    On older kernels, audio over native DP and active adapters plays about 18% slow or not at all. Kernel 7.2 and newer fix it completely; 6.12.78+, 6.18.20+ and 7.0+ fix the large error. Passive adapters and USB audio are unaffected. See [DisplayPort Audio](../troubleshooting/audio.md).

---

## GPU Governor

The governor controls GPU frequency and voltage. Without it the GPU is stuck at 1500 MHz.

```bash
# Fedora:
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service

# Bazzite (rpm-ostree):
sudo dnf copr enable filippor/bazzite
rpm-ostree install cyan-skillfish-governor-smu
systemctl reboot
sudo systemctl enable --now cyan-skillfish-governor-smu.service

# Arch/CachyOS:
yay -S cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

Settings are in `/etc/cyan-skillfish-governor-smu/config.toml`; see [the config reference](../system/governor.md#cyan-skillfish-governor-smu-config). Never set a voltage below 700 mV (the GPU locks to 1500 MHz). Restart after changes: `sudo systemctl restart cyan-skillfish-governor-smu`.

!!!note "GPU card number"
    The BC-250 GPU is usually `card0`, but `card1` if another GPU is present. List them with `ls /sys/class/drm/ | grep "^card"`.

```bash
cat /sys/class/drm/card0/device/pp_dpm_sclk   # several frequencies, current one marked with *
```

[Governor guide](../system/governor.md)

---

## Common Commands

```bash
glxinfo | grep "OpenGL version"                 # Mesa version
lspci | grep VGA                                # GPU detected?
vulkaninfo | grep deviceName
free -h                                         # RAM
cat /sys/class/drm/card0/device/mem_info_vram_total
sensors                                         # temperatures
nvtop                                           # GPU monitor

systemctl status cyan-skillfish-governor-smu    # or ...-tt
sudo systemctl restart cyan-skillfish-governor-smu
journalctl -u cyan-skillfish-governor-smu -f    # logs
```

### GRUB configuration

```bash
sudo nano /etc/default/grub                     # edit boot parameters
sudo grub2-mkconfig -o /boot/grub2/grub.cfg     # Fedora/RHEL
sudo update-grub                                # Debian/Ubuntu
sudo grub-mkconfig -o /boot/grub/grub.cfg       # Arch
sudo reboot
cat /proc/cmdline                               # after reboot: is the parameter there?
```

Fedora can use `sudo grubby --update-kernel=ALL --args="<parameter>"` instead, Bazzite uses `sudo rpm-ostree kargs --append=<parameter>` (it ignores `/etc/default/grub`), and CachyOS may use systemd-boot or Limine. Per-distribution steps and how to undo them: [Linux basics](../linux/basics.md#add-a-kernel-parameter).

---

## Gaming

For visual glitches, try `RADV_DEBUG=nohiz %command%` as a Steam launch option. See [Environment variables](../drivers/environment.md) and the [game compatibility list](../gaming/compatibility.md).

---

## Quick Fixes

**No display:** at the GRUB menu press `e`, add `nomodeset` to the `linux` line, press Ctrl+X to boot.

**GPU not detected:**

1. Mesa 25.1 or newer: `glxinfo | grep Mesa`
2. Kernel not in the broken ranges above: `uname -r`
3. `nomodeset` removed from GRUB
4. Governor running: `systemctl status cyan-skillfish-governor-smu`

**BIOS settings don't stick:** clear CMOS properly. Power off and unplug, remove the CMOS battery for 60 seconds, press the power button 5 times with the battery out, put it back, boot and reconfigure. See [BIOS Settings Don't Stick](../bios/flashing.md#bios-settings-dont-stick).

**Game crashes:**

1. If you use 512MB dynamic with ZRAM, try 10GB/6GB fixed.
2. Disable ZRAM: `sudo systemctl disable zram-swap`
3. Update Mesa.
4. Check the kernel version.

**High temperatures:** check the fans spin (`sensors`), straighten bent heatsink fins, replace the thermal paste, use a P12-class fan.

[Full troubleshooting](../troubleshooting/display.md)

---

## Important Warnings

!!!danger "Critical Warnings"
    1. **Always clear CMOS after a USB BIOS flash**
    2. **Disable IOMMU in the BIOS**
    3. **Use `nomodeset` during install only**, remove it after the drivers are installed
    4. **Avoid kernel 6.15.0-6.15.6 and 6.17.8-6.17.10** (GPU driver fails)
    5. **700mV minimum GPU voltage** (the GPU locks to 1500MHz below this)
    6. **DisplayPort audio needs a current kernel**, see [details](../troubleshooting/audio.md)
    7. **ACPI fix recommended:** SSDT tables enable CPU C-States (idle power) and P-States (frequency scaling 800-3200 MHz). Confirmed working on kernel 6.19.8. ([bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix))
    8. **No hardware video encode/decode:** VCN firmware is blocked by Sony, software decoding only
    9. **Do NOT use Smokeless_UMAF:** it may permanently damage the board

---

## Resources

- [BIOS repo (TuxThePenguin0)](https://gitlab.com/TuxThePenguin0/bc250-bios/)
- [Cyan Skillfish Governor SMU](https://github.com/filippor/cyan-skillfish-governor/tree/smu)
- [mothenjoyer69/bc250-documentation](https://github.com/mothenjoyer69/bc250-documentation) (original community notes)
- [TheRetroWeb board page](https://theretroweb.com/motherboards/s/amd-bc-250)
- Discord: link in the GitHub repository

Sections: [Getting Started](../getting-started/introduction.md), [BIOS Flashing](../bios/flashing.md), [Linux Setup](../linux/distributions.md), [Troubleshooting](../troubleshooting/display.md)
