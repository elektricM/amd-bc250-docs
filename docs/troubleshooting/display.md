# Display & No Signal Issues

Display problems are the #1 issue new BC-250 users encounter. This guide covers all known display-related issues and their solutions.

---

## Quick fixes

- **Black screen while the installer boots:** use `nomodeset`. See [Black screen when booting installer](#problem-black-screen-when-booting-installer).
- **Installed fine, black screen on first boot:** boot with `nomodeset`, install drivers. See [No display after installation](#no-display-after-installation).
- **BIOS shows up, OS does not:** see [Display works in BIOS, fails in OS](#display-works-in-bios-fails-in-os).
- **Nothing at all after a BIOS flash:** clear CMOS first. See [No display after BIOS flash](#no-display-after-bios-flash).
- **Screen goes black at random:** see [Intermittent black screens](#intermittent-black-screens).
- **Black screen after the monitor idles:** see [Black screen after idle](#problem-black-screen-after-idle-nothing-wakes-it).
- **Flickering or artifacts:** see [Display flickering](#display-flickering-artifacts).
- **Works with one adapter but not another:** see [Active vs passive adapters](#special-case-active-vs-passive-adapters) and [IOMMU](#iommu-related-display-issues).
- **No display after a kernel update:** see [Kernel-specific display issues](#kernel-specific-display-issues).

---

## Quick Diagnosis

**Symptoms checklist:**

- [ ] Complete black screen, no signal
- [ ] Display works in BIOS but not in OS
- [ ] Display flickers or goes black intermittently
- [ ] Display works on first boot, fails after reboot
- [ ] No display after BIOS flash

**Most common causes:**

1. Missing GPU drivers + no nomodeset
2. BIOS settings not applied (CMOS not cleared)
3. Incompatible display adapter (active DP-HDMI)
4. IOMMU enabled in BIOS
5. Broken kernel version (6.15.0-6.15.6 or 6.17.8-6.17.10) driver issues

---

## No Display During Installation

### Problem: Black Screen When Booting Installer

The installer has no BC-250 GPU driver, so kernel mode setting fails and the screen goes black. Boot the installer with `nomodeset` (Fedora: Troubleshooting, then "Install in Basic Graphics Mode"), and remove it once Mesa is installed. The full steps are in [Black Screen When Booting Installer](boot.md#problem-black-screen-when-booting-installer) on the boot page.

---

## No Display After Installation

### Problem: Boots But Black Screen

**Symptoms:**
- Installation completed successfully
- System boots (fan spins, LED lights up)
- But display shows nothing

**Cause:**
Same as installer - no GPU drivers yet.

**Solution:**

Boot once with `nomodeset` to get a picture (steps: [No display after installation](boot.md#no-display-after-installation)), then install drivers (see the [driver installation guide](../linux/distributions.md)). Some distros also offer a recovery mode with basic display drivers.

**Permanent fix:**

After booting with nomodeset:

```bash
# Install drivers (distro-specific)
# Fedora 43 - Mesa 25.1+ included in repos:
sudo dnf update
sudo dnf install mesa-vulkan-drivers mesa-dri-drivers

# Install GPU governor (recommended)
sudo dnf copr enable filippor/bazzite
sudo dnf install cyan-skillfish-governor-smu
sudo systemctl enable --now cyan-skillfish-governor-smu.service
```

Then remove `nomodeset`: see [Removing nomodeset](boot.md#removing-nomodeset-after-driver-installation).

---

## Display Works in BIOS, Fails in OS

### Problem: Can Access BIOS But Not Boot OS

**Symptoms:**
- BIOS menu displays fine
- Boot process starts
- Screen goes black when OS loads

**Cause:**
OS tries to initialize GPU with KMS, fails because drivers missing or incompatible.

**Solution:**
Add `nomodeset` to the kernel parameters (see [nomodeset](boot.md#nomodeset)).

**If drivers ARE installed:**

Check kernel version:
```bash
uname -r
```

If the kernel is 6.15.0-6.15.6 or 6.17.8-6.17.10, see [Broken kernel versions](stability.md#broken-kernel-versions).

---

## No Display After BIOS Flash

### Problem: Flashed BIOS, Now No Display

**Symptoms:**
- USB BIOS flash appeared successful
- Board powers on (fan spins)
- No display at all, not even BIOS

**Causes:**
1. CMOS not cleared (most common)
2. BIOS flash corrupted
3. Display adapter incompatibility
4. IOMMU enabled by default in new BIOS

**Solutions (in order of likelihood):**

**1. Clear CMOS (fixes 90% of cases)**

!!!success "This Usually Fixes It"
    Most "bricked after flash" boards are just waiting for CMOS clear.

Method A: Remove battery
1. Power off, unplug everything
2. Remove CR2032 CMOS battery
3. Wait 60 seconds (or press power button 5 times with battery out)
4. Replace battery
5. Plug back in, power on

Method B: Use CMOS jumper
1. Power off, unplug
2. Locate CMOS clear jumper (check board pinout)
3. Move jumper to clear position
4. Wait 10 seconds
5. Return jumper to normal position
6. Power on

**2. Try Different Display Adapter**

- If using active DP-HDMI adapter, try passive
- If using passive, try native DP cable
- Try different monitor if possible

**3. Reflash BIOS**

If board still doesn't display:
- BIOS may be corrupted
- Reflash using USB method again
- Or use hardware programmer (CH341A)

[BIOS recovery guide →](../bios/recovery.md)

---

## Intermittent Black Screens

### Problem: Display Works, Then Randomly Goes Black

**Symptoms:**
- Display works initially
- Goes black during gaming or after some time
- Requires reboot to restore

**Possible causes:**

**1. Overheating**

Check temperatures:
```bash
sensors
```

If GPU >90°C:
- Improve cooling (better fans, straighten fins)
- Lower clock speeds in governor config
- Increase fan speed

**2. Unstable Overclock**

If using custom governor settings:

```bash
# Edit governor config (e.g., /etc/cyan-skillfish-governor-smu/config.toml)
# Reduce max in [frequency-range] or raise the safe-point voltage
sudo systemctl restart cyan-skillfish-governor-smu
```

**3. Power Supply Issues**

- Insufficient wattage (need 300W+)
- Bad 8-pin connection
- Voltage sag under load

Test with lower power limit:
```bash
# Limit max frequency to reduce power draw
# Edit /etc/cyan-skillfish-governor-smu/config.toml
# Set max in [frequency-range] to 1500
```

**4. Display Adapter Overheating**

Some active adapters overheat and fail.
- Switch to passive adapter
- Ensure adapter has airflow

### Problem: Black Screen After Idle, Nothing Wakes It

**Symptoms:**
- Display goes black after a period of inactivity
- No input wakes it: not mouse, keyboard or controller
- The box is not reachable over the network either
- Only a power cut recovers it (on some boards the power button still wakes it)

**Cause: the box suspended and never resumed.** The BC-250 only offers `s2idle` (`cat /sys/power/mem_sleep` shows `[s2idle]` with no `deep` state), and resume from s2idle does not work reliably on this hardware. The machine hangs in suspend, which is why no input does anything.

**Fix:** stop anything from suspending the box, for example `sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target`. The full fix, the journal check that confirms the hang, and a second workaround that turns Sleep into Shutdown are on the [stability page](stability.md#system-freezes-when-sleeping).

---

## Display Flickering / Artifacts

### Problem: Image Has Visual Glitches

**Symptoms:**
- Screen flickers
- Colored artifacts
- Horizontal lines
- Partial display corruption

**Causes & Solutions:**

**1. Bad Display Cable**
- Try different DP or HDMI cable
- Ensure cable supports your resolution/refresh rate

**2. Refresh Rate Too High**
- Some passive adapters limited to 60Hz
- Reduce refresh rate in display settings:
  ```bash
  # KDE: System Settings → Display
  # GNOME: Settings → Displays
  ```

**3. VRAM Allocation Issues**

If using fixed VRAM allocation and seeing artifacts:
- May need more VRAM
- Switch from 4GB to 6GB or 8GB VRAM in BIOS

**4. Unstable GPU Overclock**

Reduce frequency or increase voltage in governor config.

---

## Display Works But No BIOS Menu

### Problem: Can't Access BIOS Setup

**Symptoms:**
- Display shows boot process
- Can't enter BIOS menu
- Del/F2 keys don't work

**Solutions:**

**1. Press Del EARLIER**
- Start pressing Del immediately when powering on
- Some boards have very short window

**2. Try Different Keys**
- Del (most common)
- F2
- F12
- Esc

**3. Boot Too Fast**
- Add delay to GRUB timeout
- Or hold Shift during boot for GRUB menu
- Then reboot from GRUB to BIOS

**4. Display Adapter Issue**
- Some adapters don't initialize fast enough for BIOS
- Try different adapter
- Try native DP cable

**5. Keyboard Not Detected**
- Try different USB port
- Try USB 2.0 instead of 3.0
- Ensure keyboard plugged in before power on

---

## Special Case: Active vs Passive Adapters

### Understanding the Difference

**Passive DP-to-HDMI adapters:**
- Simple physical connector conversion
- No power needed
- Limited to 1080p60 or 1440p60 typically
- Audio works properly
- Cost: $5-10

**Active DP-to-HDMI adapters:**
- Contains electronics/chip for signal conversion
- Powered from DP port
- Supports 4K60Hz, 4K120Hz
- **Audio:** silent on kernels without the [DP audio clock fix](audio.md#which-kernels-are-affected). A kernel bug, not the adapter's fault
- Cost: $15-30

### Known Issues with Active Adapters

!!!info "The silence is a kernel bug, not the adapter"
    Kernels without the upstream fix program the DisplayPort audio clock ~21% off, so every sample rate comes out ~17.65% slow. An active adapter is a real DisplayPort sink and receives that off-spec stream; most refuse to lock, which reads as "video works, audio doesn't". This was proven adapter-innocent: with an active adapter silent, a single register write restored audio instantly through that same adapter. Kernel 7.2 and newer fix it completely, and current longterm kernels fix the large error. See [DisplayPort Audio: Silence, Desync or Slow Pitch](audio.md) for which kernels are affected, the mechanism and a workaround for older ones.

**Why passive adapters seem immune:** the driver treats a passive DP++ dongle as an HDMI sink and clocks audio from the pixel clock instead of the affected DisplayPort audio clock. A native DP monitor takes the same affected path as an active adapter, but usually plays the stream anyway, just slow and drifting.

**Workarounds:**
1. Update to a kernel with the [DP audio clock fix](audio.md#which-kernels-are-affected), which keeps the active adapter and its capabilities (4K60+, CEC)
2. Use passive adapter (unaffected path, if its resolution limits suit you)
3. Use USB DAC for audio

### Recommended Adapters

**Passive adapters that work:**
- Amazon Basics DP to HDMI adapter
- Cable Matters DP to HDMI adapter
- Most cheap unbranded passive adapters

**Active adapters:**
- "4K120"/"8K"-branded adapters are active adapters: fine for video, and fine for audio on a kernel with the [DP audio clock fix](audio.md) (a UGREEN 8K unit is verified working, including CEC); on older kernels expect no audio
- USB power ports or status LEDs usually indicate an active adapter

---

## IOMMU Related Display Issues

### Problem: Display Fails with Certain Adapters

**Symptoms:** works with some display adapters and not others, random "no signal", or a display that works at first and then fails. IOMMU is broken on the BC-250 and must be disabled. The BIOS steps and the check from the OS are in [IOMMU conflicts](boot.md#iommu-conflicts).

---

## Kernel-Specific Display Issues

### Broken Kernel Versions - No Display

If the display disappeared after upgrading to kernel 6.15.0-6.15.6 or 6.17.8-6.17.10, boot an older kernel from the GRUB "Advanced options" menu and install a working one. See [Broken kernel versions](stability.md#broken-kernel-versions).

### Kernel 6.10+ and sg_display Parameter

**Note:** Kernel 6.10+ doesn't need `amdgpu.sg_display=0` parameter (the minimum supported kernel is 6.12, so new installs should not set it)

If you have this in your GRUB config and kernel ≥6.10, you can remove it:

```bash
sudo nano /etc/default/grub
# Remove amdgpu.sg_display=0
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

---

## Hardware-Level Display Issues

### Dead Display Port

If you never had a display, multiple adapters fail, and everything above has been tried, the DisplayPort may be dead. See [Dead Display Port](../hardware/display.md#dead-display-port) for the checks and options.

---

## Diagnostic Commands

### Check Display Connection

```bash
# List displays detected
xrandr

# Should show:
# DisplayPort-0 connected ...

# Check DRM
ls /sys/class/drm/
# Should show card0, card0-DP-1, etc.
```

### Check GPU Initialization

```bash
# Check GPU detected
lspci | grep VGA
# Should show: AMD Radeon Graphics

# Check driver loaded
lsmod | grep amdgpu
# Should show amdgpu module

# Check for errors
dmesg | grep -i amdgpu
# Look for errors or failures
```

### Check Mesa/Driver

```bash
# Mesa version
glxinfo | grep "OpenGL version"
# Should be Mesa 25.1+

# Vulkan
vulkaninfo | grep deviceName
# Should show: AMD Radeon Graphics (RADV GFX1013)
```

---

## Recovery Procedures

### If Completely Unable to Get Display

**Step 1: Verify hardware**
- Power supply working? (8-pin firmly connected)
- Fans spinning?
- LED lights on?

**Step 2: Clear CMOS**
- Remove battery 60 seconds
- Press power button 5 times while battery out
- Replace, power on

**Step 3: Reflash BIOS**
- Create bootable USB with modded BIOS
- Flash again
- Clear CMOS again

**Step 4: Hardware programmer**
- Use CH341A to reflash BIOS directly
- Bypass potentially corrupted BIOS

[BIOS recovery guide →](../bios/recovery.md)

### If Display Works in Linux But Not Windows

!!!info "No Windows Drivers"
    BC-250 has NO Windows GPU drivers. Display will only work in BIOS and Linux. This is expected and cannot be fixed.

---

## FAQ

**Q: Display worked yesterday, now doesn't. What changed?**
A: Check if kernel updated (`uname -r`). If now on 6.15.0-6.15.6 or 6.17.8-6.17.10, boot a kernel from [Recommended kernels](../linux/kernel.md#recommended-kernels).

**Q: Can I use HDMI directly?**
A: No, board only has DisplayPort. Must use DP cable or adapter.

**Q: Will USB-C to HDMI work?**
A: No, board doesn't have USB-C DisplayPort alt mode. Use the DP port.

**Q: Why does BIOS show but Linux doesn't?**
A: BIOS uses UEFI framebuffer. Linux tries to use GPU drivers which may be missing or broken.

**Q: Display sometimes works, sometimes doesn't?**
A: Likely loose cable, bad adapter, or overheating. Check all connections and temps.

---

**Related Guides:**
- [BIOS Flashing](../bios/flashing.md)
- [Linux Installation](../linux/distributions.md)
- [Hardware Setup](../hardware/power.md)
- [BIOS Recovery](../bios/recovery.md)
