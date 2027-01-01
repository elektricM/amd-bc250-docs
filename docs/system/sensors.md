# Sensors and Monitoring

How to read temperatures, fan speeds, voltages and power on the BC-250. All commands run in a terminal.

## Overview

- **Nuvoton NCT6686D SuperIO chip**: board temperatures, voltages and fan speeds.
    - Read-only: the in-kernel `nct6683` driver (needs `force=true` before Linux 6.15). It gets fan control on this board in Linux 7.5, see [below](#fan-control-in-the-kernel).
    - Read and write (PWM fan control): the out-of-tree `nct6687` driver, [Fred78290/nct6687d](https://github.com/Fred78290/nct6687d) (needs `force=true`).
- **amdgpu**: GPU temperature, voltage, power and clocks.
- **k10temp**: CPU temperature.
- **NVMe**: SSD temperature.

For safe temperature ranges see [Cooling Solutions](../hardware/cooling.md#temperature-targets).

---

## SuperIO Driver Setup

The chip is not loaded automatically. `nct6687` needs `force=true`, and so does `nct6683` before Linux 6.15, which added the board's ID. The option does no harm on newer kernels. Whichever module you load, `sensors` reports the chip as `nct6686-isa-0a20`.

Load only one of the two modules, they conflict. Blacklist the one you do not use.

### Loading the Sensor Module

#### Option A: Read-Only Sensors (nct6683)

Use this if you only need temperature, voltage and fan speed readings.

Test that the module loads:

```bash
sudo modprobe nct6683 force=true
```

Make it permanent:

```bash
echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/sensors.conf
echo 'nct6683' | sudo tee /etc/modules-load.d/99-sensors.conf
```

##### Fan control in the kernel (Linux 7.5) { #fan-control-in-the-kernel }

Mainline Linux has a change that lets `nct6683` control the fans of the BC-250 ([commit](https://github.com/torvalds/linux/commit/c83a38cbdef93891bf15d6b102f0857ad83256f5), 2026-12-17). It is not in 7.4 or 7.3.11, so the first release with it will be 7.5. Until your kernel has it, use Option B for fan control.

With that kernel you need no extra module. `pwmN` controls the fan that `fanN_input` reports, and `pwmN_enable` takes `1` (manual) or `2` (automatic), as on the [Fan Control](fan-control.md) page. If you blacklisted `nct6683` for Option B, undo that first. To see whether your kernel has it, load the module and check for write permission (`w`) on `pwm2_enable`:

```bash
ls -l /sys/class/hwmon/hwmon*/pwm2_enable
```

#### Option B: Full PWM Fan Control (nct6687, Recommended) { #option-b-full-pwm-fan-control-nct6687-recommended }

Use this for software fan control (CoolerControl, manual PWM).

!!!warning "Atomic images (Bazzite, Bluefin, Silverblue) cannot use `make install`"
    Follow [Immutable / Atomic Distros](#immutable-atomic-distros-bazzite-silverblue-fedora-coreos) below instead of this step.

**Step 1:** Build and install the module (needs `git`, `make`, a compiler and the kernel headers for the running kernel):

```bash
git clone https://github.com/Fred78290/nct6687d.git
cd nct6687d
make
sudo make install
```

**Step 2:** Use nct6687 and blacklist nct6683:

```bash
echo 'blacklist nct6683' | sudo tee /etc/modprobe.d/sensors.conf
echo 'options nct6687 force=true' | sudo tee -a /etc/modprobe.d/sensors.conf
echo 'nct6687' | sudo tee /etc/modules-load.d/99-sensors.conf
```

**Step 3:** Regenerate the initramfs for your distro, then reboot:

| Distro | Command |
|---|---|
| Fedora | `sudo dracut --force` |
| Arch, Manjaro | `sudo mkinitcpio -P` |
| Debian, Ubuntu | `sudo update-initramfs -u` |

```bash
sudo reboot
```

!!!info "PWM values reset on reboot"
    `nct6687` does not keep PWM values across reboots. Set them at boot with CoolerControl, a systemd service or a udev rule (see [Fan Control](fan-control.md)). After every kernel update, rebuild the module.

#### Immutable / Atomic Distros (Bazzite, Silverblue, Fedora CoreOS)

On ostree images `/usr/lib/modules` is read-only. The build succeeds, but `make install` fails and `modprobe nct6687` then reports the module missing:

```
cp: cannot create '/lib/modules/.../nct6687.ko': Read-only file system
```

Rerunning will not help (see [#30](https://github.com/elektricM/amd-bc250-docs/issues/30)). Two working paths, depending on your kernel.

**Stock Bazzite kernel:** Bazzite ships the driver as an akmod, so on an up-to-date stock kernel you only load it:

```bash
sudo modprobe nct6687 force=true
```

**Custom BC-250 kernel:** prebuilt akmods match only the stock kernel, so a custom kernel (any non-stock suffix such as `-ogc`) has no matching module. Build it as shown above (`git clone` and `make`, skip `make install`), then load the built `.ko` directly:

```bash
cd nct6687d
sudo insmod ./"$(uname -r)"/nct6687.ko force=1
```

Check with `lsmod | grep nct6687` and `sensors`.

`insmod` does not survive a reboot, and the module must be rebuilt after every kernel update because the path contains `uname -r`. To load it at boot, copy the `.ko` to a writable place and use a systemd service.

Create the service file (as root, for example `sudo nano /etc/systemd/system/nct6687-load.service`):

```ini
[Unit]
Description=Load nct6687 SuperIO sensor module
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/usr/sbin/insmod /var/lib/nct6687/nct6687.ko force=1
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

Then, from the `nct6687d` build directory:

```bash
sudo mkdir -p /var/lib/nct6687
sudo cp ./"$(uname -r)"/nct6687.ko /var/lib/nct6687/
sudo systemctl enable nct6687-load.service
```

---

## Using lm-sensors

Install it:

| Distro | Command |
|---|---|
| Fedora, Bazzite | `sudo dnf install lm_sensors` |
| Arch, Manjaro | `sudo pacman -S lm_sensors` |
| Debian, Ubuntu | `sudo apt install lm-sensors` |

Run the detection tool once and answer YES to the prompts, then read the sensors:

```bash
sudo sensors-detect
sensors
```

To watch live (exit with `Ctrl+C`):

```bash
watch -n 1 sensors
```

### Expected Output

The labels depend on which SuperIO module you loaded. With `nct6687` (named labels):

```
amdgpu-pci-0100
Adapter: PCI adapter
vddgfx:      699.00 mV
vddnb:         1.10 V
edge:         +46.0°C
PPT:          38.01 W  (avg =  40.25 W)

nvme-pci-0300
Adapter: PCI adapter
Composite:    +38.9°C  (low  =  -0.1°C, high = +82.8°C)
                       (crit = +84.8°C)

k10temp-pci-00c3
Adapter: PCI adapter
Tctl:         +47.9°C

nct6686-isa-0a20
Adapter: ISA adapter
+12V:            0.00 V  (min =  +0.00 V, max =  +0.00 V)
+3.3V:           3.36 V  (min =  +0.00 V, max =  +3.36 V)
CPU Fan:          0 RPM  (min =    0 RPM, max =    0 RPM)
Pump Fan:      1907 RPM  (min = 1866 RPM, max = 1907 RPM)
...
CPU:            +47.0°C  (low  = +35.0°C, high = +47.0°C)
System:         +42.5°C  (low  = +20.0°C, high = +42.5°C)
VRM MOS:        +42.0°C  (low  = +20.0°C, high = +42.0°C)
```

With `nct6683` the same chip shows generic names (`VIN0` to `VIN16`, `fan1` to `fan5`, `AMD TSI Addr 98h` as the CPU temperature, `Thermistor 14` and `Thermistor 15` as board temperatures).

What the main entries mean:

- `edge`: GPU temperature (the one to watch). `PPT`: GPU power in watts. `vddgfx` / `vddnb`: GPU core and northbridge voltage.
- `Tctl`: CPU temperature.
- `Pump Fan`: the main cooling fan header (fan2). Channels with nothing connected read 0 RPM.

---

## GPU Monitoring via sysfs

These work without any extra driver. Run them in a terminal.

Temperature (value is in millidegrees, `63000` = 63°C):

```bash
awk '{print $1/1000 "°C"}' /sys/class/drm/card0/device/hwmon/hwmon*/temp1_input
```

Power (value is in microwatts):

```bash
awk '{print $1/1000000 "W"}' /sys/class/drm/card0/device/hwmon/hwmon*/power1_average
```

Clock (`*` marks the active level):

```bash
cat /sys/class/drm/card0/device/pp_dpm_sclk
```

```
0: 350Mhz
1: 1000Mhz *
2: 2000Mhz
```

---

## Fan Speeds

The board has two fan headers: **J1** (primary, CPU_FAN1 in the pin map) and **J4003** (secondary). The chip exposes up to 8 channels, but only connected headers report RPM. Check with:

```bash
sensors | grep -i fan
```

PWM control, BIOS fan modes and persistent curves are on the [Fan Control](fan-control.md) page.

---

## CoolerControl { #coolercontrol }

[CoolerControl](https://coolercontrol.org) is a GUI and web UI for sensor graphs and fan curves. It needs the `nct6687` driver ([Option B](#option-b-full-pwm-fan-control-nct6687-recommended)) to write fan speeds.

**Bazzite:** run `ujust install-coolercontrol` in a terminal. It sets up CoolerControl as a container, and the web UI is at `http://localhost:11987` (also added to the application menu).

**Other distros:** follow the [official install page](https://docs.coolercontrol.org/installation/) for your distro. The daemon serves the same UI at `http://localhost:11987`.

Setup for the BC-250: select the `nct6686` device and build the curve on `pwm2` (Pump Fan header), with k10temp `Tctl` as the temperature source. Do not combine CoolerControl with the BIOS Customize fan mode, they fight for control.

In Game mode (Steam Deck UI) you can use the Steam overlay performance monitoring in Quick Settings instead.

---

## Other Monitoring Tools

### nvtop and radeontop

Terminal GPU monitors (`nvtop` is like `htop` for GPUs). Press `q` to quit.

| Distro | Command |
|---|---|
| Fedora, Bazzite | `sudo dnf install nvtop radeontop` |
| Arch, Manjaro | `sudo pacman -S nvtop radeontop` |
| Debian, Ubuntu | `sudo apt install nvtop radeontop` |

```bash
nvtop
radeontop
```

### MangoHud (In-Game Overlay) { #mangohud }

MangoHud shows FPS, temperatures, usage and power in games.

| Distro | Command |
|---|---|
| Fedora, Bazzite | `sudo dnf install mangohud` |
| Arch, Manjaro | `sudo pacman -S mangohud` |
| Debian, Ubuntu | `sudo apt install mangohud` |

Use the distro package for native Steam and native games. Only if Steam itself is a Flatpak, install the Flatpak layer and enable it for Steam instead:

```bash
flatpak install flathub org.freedesktop.Platform.VulkanLayer.MangoHud
flatpak override --user --env=MANGOHUD=1 com.valvesoftware.Steam
```

In Steam, set the game's launch option to:

```
mangohud %command%
```

Optional config in `~/.config/MangoHud/MangoHud.conf` (create it with `nano`):

```ini
fps_limit=60
vsync=0
gpu_temp
cpu_temp
gpu_power
cpu_power
ram
vram
fps
frametime=0
frame_timing=1
position=top-left
font_size=24
```

---

## Troubleshooting

### `sensors` shows nothing or only a few chips

1. Run `sudo sensors-detect`.
2. Check what is loaded: `lsmod | grep -E "nct668|k10temp|amdgpu"`.
3. If no `nct668x` module is loaded, load one: `sudo modprobe nct6683 force=true` (or `nct6687`, see above).

### Module will not load

1. Check the kernel is supported (6.12 or newer, see [Recommended kernels](../linux/kernel.md#recommended-kernels)): `uname -r`.
2. Read the errors: `dmesg | grep -i nct`.
3. Make sure only one module is loaded: `lsmod | grep nct`. To switch to `nct6687`, run `sudo rmmod nct6683` and then `sudo modprobe nct6687 force=true`.
4. If `nct6687` is not packaged for your distro, build it from source (Option B). On atomic distros `make install` fails, see [Immutable / Atomic Distros](#immutable-atomic-distros-bazzite-silverblue-fedora-coreos).

### No GPU temperature

1. Check the driver is loaded: `lsmod | grep amdgpu`.
2. Check the GPU is detected: `lspci | grep VGA`.
3. Read sysfs directly: `cat /sys/class/drm/card0/device/hwmon/hwmon*/temp1_input`.

### Fans show 0 RPM

If you can see or hear the fan spinning, it works, and the GPU temperature confirms the cooling. Common reasons for a 0 RPM reading:

- The fan is not on the monitored header (the BC-250 usually reports only the Pump Fan / fan2 channel).
- A 3-pin fan on a PWM header, or a fan splitter that does not pass the tach signal.
- The BIOS fan mode, try another one.

### Power reading looks wrong

- Readings update slowly, wait 10 to 30 seconds.
- `PPT` is GPU chip power only, not the whole board. For total draw use a smart plug or wall meter (see [Measured Power Consumption](../hardware/power.md#measured-power-consumption)).

---

## Logging Script

Save as `~/monitor-temps.sh` with `nano`, make it executable with `chmod +x ~/monitor-temps.sh`, and run `~/monitor-temps.sh`. It appends GPU temperature, CPU temperature and GPU power to `~/bc250-temps.log` every 5 seconds. Stop it with `Ctrl+C`.

```bash
#!/bin/bash
LOGFILE="$HOME/bc250-temps.log"
echo "Timestamp,GPU_Temp,CPU_Temp,GPU_Power" > "$LOGFILE"

while true; do
    TIMESTAMP=$(date +%s)
    GPU_TEMP=$(cat /sys/class/drm/card0/device/hwmon/hwmon*/temp1_input 2>/dev/null | awk '{print $1/1000}')
    CPU_TEMP=$(sensors k10temp-pci-00c3 -u 2>/dev/null | grep temp1_input | awk '{print $2}')
    GPU_POWER=$(cat /sys/class/drm/card0/device/hwmon/hwmon*/power1_average 2>/dev/null | awk '{print $1/1000000}')
    echo "$TIMESTAMP,$GPU_TEMP,$CPU_TEMP,$GPU_POWER" >> "$LOGFILE"
    sleep 5
done
```

---

## Related Pages

- [Fan Control](fan-control.md)
- [GPU Governor](governor.md)
- [Cooling Solutions](../hardware/cooling.md)
- [Performance troubleshooting](../troubleshooting/performance.md)
