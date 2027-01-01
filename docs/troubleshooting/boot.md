# Boot Troubleshooting

Find your symptom, then jump to the fix. Commands run in a terminal unless noted.

- **Black screen while the installer boots:** add `nomodeset` to the installer boot line. See [Black screen when booting installer](#problem-black-screen-when-booting-installer).
- **Installed fine, but black screen or "No Signal" after reboot:** boot once with `nomodeset`, install Mesa, then remove it. See [No display after installation](#no-display-after-installation).
- **GRUB works, then the screen goes black:** see [Black screen after GRUB](#black-screen-after-grub).
- **Hangs during boot or at the desktop:** check IOMMU first, then CMOS, then ZRAM. See [Boot hangs or freezes](#boot-hangs-or-freezes).
- **Worked yesterday, broken after an update:** you may have a broken kernel. See [Kernel panic on boot](#kernel-panic-on-boot).
- **Board looks dead after a BIOS flash:** clear CMOS (see [VRAM allocation not applied](#2-vram-allocation-not-applied)).
- **No response at all with an NVMe SSD installed:** see [Hardware power issues](#hardware-power-issues).
- **Switches itself off after a few seconds:** see [Overheating auto-shutoff](stability.md#overheating-auto-shutoff).
- **Black screen after installing drivers:** you probably left `nomodeset` on. See [Removing nomodeset](#removing-nomodeset-after-driver-installation).

If the board does not power on, or you cannot reach the BIOS (press **Del** during boot), go to [Hardware power issues](#hardware-power-issues).

---

## No Display During Installation

### Problem: Black Screen When Booting Installer

The USB boots, then the screen goes black or the monitor shows "No Signal" (BIOS still works). The installer has no working BC-250 GPU driver, so the kernel's display setup (KMS) fails.

**Fix: boot the installer with `nomodeset`.**

!!!tip "Fedora"
    In the installer boot menu choose **Troubleshooting**, then **Install in Basic Graphics Mode**. This sets `nomodeset` for you.

#### Manual Method (Any Distro)

1. At the GRUB menu, press **e** to edit the boot entry.
2. Find the line starting with `linux` or `linuxefi` and go to its end.
3. Add a space and `nomodeset`.
4. Press **Ctrl+X** or **F10** to boot.

```bash
# Before:
linux /vmlinuz root=live:CDLABEL=Fedora quiet
# After:
linux /vmlinuz root=live:CDLABEL=Fedora quiet nomodeset
```

#### What nomodeset Does { #nomodeset }

It stops the kernel from initialising the GPU and falls back to a basic UEFI/VESA framebuffer. You get a picture without drivers, but no GPU acceleration.

!!!warning "Remove it after installing drivers"
    With `nomodeset` left on, Mesa cannot use the GPU. See [Removing nomodeset](#removing-nomodeset-after-driver-installation).

---

## No Display After Installation

### Problem: Installation Complete But No Display on Boot

The system boots (fan, LED, disk activity) but the display shows "No Signal" or stays black. Same cause as the installer: no GPU driver yet.

#### Option 1: Boot with nomodeset (Recommended)

1. Power on and watch for the GRUB menu (it shows for about 5 seconds). If it never appears, see [GRUB not appearing](#grub-not-appearing).
2. Press **e**, find the line starting with `linux`, add `nomodeset` at the end.
3. Press **Ctrl+X** to boot.
4. Install Mesa (per-distribution commands in [Mesa](../linux/mesa.md#installation-by-distribution), then reboot). If you have not typed commands in a terminal before, see [Linux basics](../linux/basics.md).
5. [Remove `nomodeset`](#removing-nomodeset-after-driver-installation).

#### Option 2: Recovery Mode

Some distributions offer a recovery entry with basic graphics: GRUB **Advanced options**, then the entry marked "(recovery mode)", then "Resume normal boot". Install the drivers once booted.

#### Option 3: Install Drivers Before the First Reboot

Boot the installer with `nomodeset`, install the OS, then before rebooting chroot into the new system (steps in [Recovery procedures](#recovery-procedures)) and install Mesa 25.1 or newer.

---

## Black Screen After GRUB

### Problem: GRUB Shows, Select Entry, Then Black Screen

The kernel loads but cannot start the display, usually because Mesa or the kernel is missing or wrong.

1. Reboot, highlight your entry in GRUB and press **e**.
2. Add `nomodeset` to the `linux` line and press **Ctrl+X**.
3. Once booted, check the drivers and kernel:

```bash
glxinfo | grep "OpenGL version"    # needs Mesa 25.1 or newer
uname -r                           # kernel version
```

The kernel minimum is 6.12. For what to run, see [Recommended kernels](../linux/kernel.md#recommended-kernels). If `uname -r` shows 6.15.0-6.15.6 or 6.17.8-6.17.10, install a working kernel: see [Broken kernel versions](stability.md#broken-kernel-versions). If Mesa is too old or missing, see [Mesa](../linux/mesa.md).

---

## Boot Hangs or Freezes

### Problem: System Starts Booting But Hangs

Boot starts (text or logo), stops at one point with no error, and never reaches the login screen.

#### 1. IOMMU Conflicts { #iommu-conflicts }

If the hang comes after "AMD-Vi" messages in the boot log, disable IOMMU in the BIOS:

1. Reboot and press **Del** to enter the BIOS.
2. Go to Advanced, AMD CBS, NBIO, **IOMMU** (the name varies by BIOS).
3. Set it to **Disabled**, then save and exit (**F10**).

Verify after boot:

```bash
dmesg | grep -i iommu
# Should show: "AMD-Vi: AMD IOMMU disabled"
```

!!! danger "Keep IOMMU disabled"
    With the IOMMU on, the BC-250 gets display issues, black screens and instability. This includes virtualization: it does not work reliably on this board.

??? note "Linux 7.4 changes this, but leave it off"
    Since 7.4 the kernel keeps the GPU of AMD APUs in `identity` mode, which means its memory accesses are not translated ([commit](https://github.com/torvalds/linux/commit/bf5bdfd1f8d4)). The author of the [TPM 2.0 BIOS](../bios/flashing.md#bios-tpm) reports a working picture and GPU acceleration on a BC-250 with kernel 7.4.0 and the IOMMU on. On 7.3 and older the screen stays black unless you install the script from [that project](https://github.com/Ciphay/bc250-bios-ftpm-secureboot#iommu-on-linux).

    There is a new problem on 7.4: with the IOMMU on, several NVMe SSD models read outside their memory area. The log shows `IO_PAGE_FAULT` lines with `nvme`, and one user of another computer had corrupted files ([CachyOS#1263](https://github.com/CachyOS/linux-cachyos/issues/1263)).

#### 2. VRAM Allocation Not Applied

If you set 512MB dynamic VRAM in the BIOS and it did not stick, or the board seems dead after a BIOS flash, clear CMOS. BIOS settings do not persist after flashing unless CMOS is cleared. Almost every "bricked after flash" report is this.

**Method A: remove the battery**

1. Power off and unplug the power cable.
2. Remove the CR2032 CMOS battery and wait 60 seconds (or press the power button 5 times).
3. Put the battery back, power on, enter the BIOS and set VRAM again.

**Method B: CMOS jumper**

1. Power off and unplug.
2. Find the CLR_CMOS jumper (see the board pinout), move it to the clear position and wait 10 seconds.
3. Move it back, power on and reconfigure the BIOS.

If it still does not POST, see [BIOS Recovery](../bios/recovery.md).

#### 3. Insufficient RAM (ZRAM Conflict)

If it hangs when loading the desktop or apps: ZRAM (compressed swap) conflicts with 512MB dynamic VRAM. Disable or shrink ZRAM, or use a fixed VRAM split. See [ZRAM conflicts with dynamic VRAM](stability.md#zram-conflicts).

#### 4. Boot Timeout Issues

If boot hangs for 90 seconds or more and then continues, a service is timing out (network wait, failing unit, missing swap partition). After it boots:

```bash
systemctl --failed
journalctl -b | grep -i "timed out"
sudo systemctl disable <service-name>   # replace with the failing unit
```

---

## Kernel Panic on Boot

### Problem: Kernel Panic Error Message

The boot starts, a kernel panic appears (often "unable to mount root") and the system halts.

#### 1. Wrong Kernel Version

Typical messages: "Kernel panic - not syncing: VFS: Unable to mount root fs", "amdgpu initialization failed".

1. At GRUB choose **Advanced options** and boot an older kernel that is not in the broken ranges (see [Recommended kernels](../linux/kernel.md#recommended-kernels)).
2. If it boots, make it the default or remove the broken one:

```bash
# Fedora: list kernels, set the default
sudo grubby --info=ALL
sudo grubby --set-default /boot/vmlinuz-6.18.*   # use a version listed above

# Remove a broken kernel (example versions; use the ones you have)
sudo dnf remove kernel-6.15.5\* kernel-6.17.8\*              # Fedora
sudo apt remove linux-image-6.15.5\* linux-image-6.17.8\*    # Debian/Ubuntu
```

#### 2. Corrupted initramfs

Typical messages: "Failed to execute /init", "Unable to find root device", "No init found". Regenerate the initramfs from a live USB, using the chroot steps in [Recovery procedures](#recovery-procedures), then run the command for your distribution:

```bash
sudo dracut -f                    # Fedora/RHEL
sudo update-initramfs -u -k all   # Debian/Ubuntu
sudo mkinitcpio -P                # Arch
```

#### 3. Missing Drivers in initramfs

Make sure `amdgpu` is included, then regenerate the initramfs (commands above):

```bash
# Fedora/RHEL: /etc/dracut.conf.d/amdgpu.conf
add_drivers+=" amdgpu "

# Debian/Ubuntu: add a line to /etc/initramfs-tools/modules
amdgpu

# Arch: in /etc/mkinitcpio.conf
MODULES=(amdgpu)
```

---

## GRUB/Bootloader Problems

Disk names below (`/dev/nvme0n1`) are examples. Run `lsblk` to see yours.

### GRUB Not Appearing

If the board goes straight to a black screen with no boot menu, GRUB's menu is hidden. Tap **Esc** (UEFI) or hold **Shift** (BIOS) during boot to force it once. To make it permanent, boot a live USB with `nomodeset`, chroot into the system and edit the file:

```bash
sudo nano /etc/default/grub
# Change:
GRUB_TIMEOUT_STYLE=hidden
GRUB_TIMEOUT=0
# To:
GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=10
```

Then regenerate the config:

```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg   # Fedora
sudo update-grub                              # Debian/Ubuntu
sudo grub-mkconfig -o /boot/grub/grub.cfg     # Arch
```

### GRUB Command Line or Rescue Mode

If boot drops to a `grub>` or `grub rescue>` prompt, GRUB cannot find its files. Find the partition that holds `/boot` and load the normal menu:

```bash
grub> ls                          # lists (hd0) (hd0,gpt1) (hd0,gpt2)
grub> ls (hd0,gpt2)/boot          # try each; vmlinuz files mean this is it
grub> set root=(hd0,gpt2)
grub> set prefix=(hd0,gpt2)/boot/grub
grub> insmod normal
grub> normal
```

On `grub rescue>` the same commands apply, then type `boot`. After it boots, reinstall GRUB:

```bash
sudo grub2-install /dev/nvme0n1 && sudo grub2-mkconfig -o /boot/grub2/grub.cfg   # Fedora
sudo grub-install /dev/nvme0n1 && sudo update-grub                               # Debian/Ubuntu
sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi \
  && sudo grub-mkconfig -o /boot/grub/grub.cfg                                   # Arch
```

### systemd-boot Issues

If you use systemd-boot and have no entries, boot a live USB, mount the system, chroot in (see [Recovery procedures](#recovery-procedures)) and run:

```bash
bootctl install
bootctl update
```

---

## Removing nomodeset After Driver Installation

Once Mesa is installed, remove `nomodeset` or GPU acceleration will not work.

With GRUB (Fedora, Debian/Ubuntu, Arch), edit the file, delete `nomodeset` from the `GRUB_CMDLINE_LINUX_DEFAULT` line, regenerate the config (commands in [GRUB not appearing](#grub-not-appearing)) and reboot:

```bash
sudo nano /etc/default/grub
# GRUB_CMDLINE_LINUX_DEFAULT="quiet nomodeset"  ->  "quiet"
```

On Fedora, run `sudo grubby --update-kernel=ALL --remove-args="nomodeset"` and reboot. On Bazzite, run `sudo rpm-ostree kargs --delete=nomodeset` and reboot (Bazzite does not read `/etc/default/grub`). With systemd-boot, remove it from the `options` line of your entry in `/boot/loader/entries/` (for example `sudo nano /boot/loader/entries/arch.conf`) and reboot. For CachyOS with Limine and for other kernel parameters see [Add a kernel parameter](../linux/basics.md#add-a-kernel-parameter) and [Applying kernel parameters](../linux/kernel.md#applying-kernel-parameters).

Verify after reboot:

```bash
cat /proc/cmdline                         # must NOT contain nomodeset
glxinfo | grep "direct rendering"         # direct rendering: Yes
vulkaninfo --summary | grep deviceName    # AMD Radeon Graphics (RADV GFX1013)
```

---

## BIOS Settings That Affect Boot { #bios-settings-that-affect-boot }

Four BIOS settings affect booting: IOMMU must be disabled (see [IOMMU conflicts](#iommu-conflicts)), VRAM should be 512MB dynamic for most users (see the [VRAM guide](../bios/vram.md)), and Secure Boot and CSM should both be disabled. The recommended values and menu locations are listed in [Essential BIOS Settings](../bios/flashing.md#essential-bios-settings).

---

## Hardware Power Issues { #hardware-power-issues }

If the board powers on (fan spins, LED lights) but nothing boots and the BIOS is unreachable, work through [Board powers on but won't boot](../hardware/power.md#board-powers-on-but-wont-boot). It covers the 8-pin connector, PSU wattage, the CMOS battery, short circuits and an NVMe SSD with leftover Windows partitions (which can stop the board from responding at all; wipe the SSD's partitions).

---

## Diagnostic Commands

Run these after a successful boot (use `journalctl -b -1` for the previous, failed one).

```bash
journalctl -b -p 3            # errors from this boot
dmesg | grep -i amdgpu        # GPU driver messages
dmesg | grep -i firmware      # firmware loading
lspci | grep VGA              # should show AMD/ATI Device [1002:13fe]
lsmod | grep amdgpu           # driver loaded?
ls /sys/class/drm/            # should list card0 and a connector such as card0-DP-1
cat /proc/cmdline             # current kernel parameters
systemd-analyze blame         # slow boot steps
```

---

## Recovery Procedures

### Complete Boot Failure Recovery

Use this if the system fails to boot after a change. Boot a live USB of the same distribution (with `nomodeset` if needed), then:

```bash
# Replace with your root and boot partitions (see lsblk)
sudo mount /dev/nvme0n1p2 /mnt
sudo mount /dev/nvme0n1p1 /mnt/boot        # only if /boot is a separate partition

for i in /dev /dev/pts /proc /sys /run; do sudo mount -B $i /mnt$i; done
sudo chroot /mnt                           # on Arch: sudo arch-chroot /mnt
```

Inside the chroot, fix the cause: put `nomodeset` back temporarily in `/etc/default/grub` and regenerate the config, or reinstall GRUB (see [GRUB command line](#grub-command-line-or-rescue-mode)), or install Mesa 25.1 or newer and regenerate the initramfs ([Corrupted initramfs](#2-corrupted-initramfs)). Then:

```bash
exit
sudo umount -R /mnt
sudo reboot
```

### BIOS Recovery

If the BIOS itself looks corrupted (it will not POST after a flash), follow the [BIOS Recovery Guide](../bios/recovery.md): clear CMOS first, then reflash over USB, then use a hardware programmer.

---

## Extra Kernel Parameters for Debugging

Add these at the GRUB `e` edit screen for one boot (they are not saved):

```text
nomodeset                    # no GPU driver, basic display
modprobe.blacklist=amdgpu    # do not load the AMD GPU driver
loglevel=7                   # verbose kernel messages (also remove "quiet")
systemd.unit=rescue.target   # single-user root shell
systemd.unit=emergency.target  # minimal emergency shell
iommu=off                    # IOMMU off (the BIOS setting is the real fix)
```

---

To read what went wrong during a boot (`journalctl -b -p err`, `journalctl -b -1`, `sudo dmesg`), see [Read logs](../linux/basics.md#read-logs).

**Related:** [Display issues](display.md), [Linux installation](../linux/distributions.md), [BIOS flashing](../bios/flashing.md), [Mesa](../linux/mesa.md), [BIOS recovery](../bios/recovery.md)
