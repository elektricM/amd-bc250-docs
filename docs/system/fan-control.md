# Fan Control

Software fan control for the BC-250: set the CPU_FAN1 fan speed by hand or set a temperature-based fan curve with CoolerControl. This is useful when the BIOS fan modes are unsuitable: the default mode runs the board too hot, "Full Speed" runs the fan constantly at 100%.

PWM **write** access requires the out-of-tree `nct6687` driver. If it is not set up yet, follow [Sensors & Monitoring - Full PWM Fan Control](sensors.md#option-b-full-pwm-fan-control-nct6687-recommended) first. The in-kernel `nct6683` driver is read-only up to Linux 7.4; [Linux 7.5 adds fan control for this board](sensors.md#fan-control-in-the-kernel).

---

## How the fan header maps to Linux

The NCT6686D Super I/O chip exposes up to 8 fan channels, but the board has two fan connectors:

| Header | Linux (nct6687) | Notes |
|---|---|---|
| CPU_FAN1 (J1) | **Pump Fan** (fan2), PWM file `pwm2` | Main cooling fan; 4-pin PWM |
| J4003 | other fan channels | Signals for more fans, no 12V, see [Pinouts](../hardware/pinouts.md#j4003-multi-fan-header) |

The hwmon device shows up as `nct6686` (driver module `nct6687`):

```bash
HWMON=$(grep -l nct6686 /sys/class/hwmon/hwmon*/name | head -1 | xargs dirname)
echo "$HWMON"          # e.g. /sys/class/hwmon/hwmon3
cat "$HWMON/fan2_input"   # RPM
cat "$HWMON/pwm2"         # duty cycle 0-255
```

`pwm2_enable` selects the mode: `2` = BIOS-controlled, `1` = manual software control. Writing to `pwm2` only has an effect in manual mode.

!!!info "BIOS numbering is different"
    The BIOS calls the same header "CPU Fan" and numbers it differently from Linux. See the fan-numbering table in [Pinouts](../hardware/pinouts.md#fan-headers).

!!!warning "Pump and fans on one splitter"
    Everything on a CPU_FAN1 splitter gets the same PWM signal, so a fan curve slows a pump too. The current limit of the header is not known, see [Pinouts](../hardware/pinouts.md#header-limits).

## Manual PWM control

Quick check that the whole chain works. Open a terminal and run the following to set the CPU_FAN1 fan to about 50%. The first line finds the right `hwmon` folder for you, so there is nothing to edit:

```bash
HWMON=$(grep -l nct6686 /sys/class/hwmon/hwmon*/name | head -1 | xargs dirname)

echo 1 | sudo tee "$HWMON/pwm2_enable"    # manual mode
echo 127 | sudo tee "$HWMON/pwm2"         # 127/255 = about 50%
sleep 2
cat "$HWMON/fan2_input"                   # RPM should drop noticeably
```

Useful values: `0` is off, `127` is about 50%, `255` is 100%. Only channels with a fan connected report RPM; the others read 0.

!!!warning "PWM does not survive a reboot"
    Neither the manual duty cycle nor manual mode persists across reboots (the BIOS regains control every boot). For a permanent setup, use CoolerControl (see below).

## CoolerControl (GUI alternative)

If a GUI with drag-and-drop curves is preferred, [CoolerControl](https://coolercontrol.org) works with the `nct6687` hwmon device (see [Sensors & Monitoring](sensors.md#coolercontrol) for installation).

## BIOS fan modes

The BIOS offers three fan modes:

- **Default:** tries to hold the board at the highest safe temperature with the lowest fan speed. Fans run at 40% minimum. Not recommended, cooling is inadequate.
- **Full Speed:** fans at 100% constantly. Simplest and safest, noisy but effective.
- **Customize:** temperature thresholds with a fan speed at each one. More granular than Default, but can conflict with OS-level control.

!!!warning "BIOS vs OS control"
    Do not use BIOS Customize mode and CoolerControl  at the same time. They fight for control.

## BIOS vs software control

| | BIOS "Full Speed" | BIOS "Customize" | Software curve |
|---|---|---|---|
| Noise | worst | OK | OK |
| Reacts to GPU load | no (board sensor) | partially | yes (pick the GPU temperature) |
| Survives reboot | yes | yes | via CoolerControl service |
| Survives OS crash/hang | yes | yes | **no** |

!!!warning "Software fan control stops if the OS hangs"
    The PWM setting stays at its last value when Linux wedges. If the system hangs under load, the fan will not spin up. Keep the curve conservative (reach 100% well before 80 °C) and consider the BIOS "Full Speed" mode while stress-testing new overclocks.

---

## Troubleshooting

### Fan ignores manual PWM values

**Symptoms:**
- Writing to `pwmX` has no effect, the fan speed does not change
- The duty cycle reads back its old value a second later

**Solution:**
1. Close CoolerControl or stop its service (`sudo systemctl stop coolercontrold`), because it overwrites the channel.
2. Make sure the channel is in manual mode: `echo 1 | sudo tee "$HWMON/pwmX_enable"`.
3. If writes are still ignored, check which driver is loaded: `lsmod | grep nct668`. The in-kernel `nct6683` driver is read-only up to Linux 7.4 - swap to `nct6687 force=true` (see [Sensors & Monitoring](sensors.md#option-b-full-pwm-fan-control-nct6687-recommended)).

### `nct6683` and `nct6687` loaded together

**Symptoms:**
- Sensor readings flicker or disappear, PWM writes fail
- `dmesg` shows both drivers claiming the same chip

**Solution:**
1. Blacklist one of the two drivers - for PWM control keep `nct6687`:
   ```bash
   echo blacklist nct6683 | sudo tee /etc/modprobe.d/nct6683-blacklist.conf
   ```
2. Unload the other one: `sudo rmmod nct6683`, then reload `nct6687 force=true`.

### PWM does not survive reboot or suspend

**Symptoms:**
- After a reboot the fan runs at BIOS speed again; `pwmX_enable` is back to `2`

**Solution:**
1. This is expected - duty cycle and manual mode are volatile. Use CoolerControl, which reapplies your curve at boot.

### Fedora: kernel headers not found during module build

**Symptoms:**
- `make` for `nct6687d` fails with "No such file or directory" pointing into `/lib/modules/$(uname -r)/build`

**Solution:**
1. Install headers matching the running kernel: `sudo dnf install kernel-devel-$(uname -r)`.
2. After every kernel update, rebuild the module as described in [Sensors & Monitoring](sensors.md#option-b-full-pwm-fan-control-nct6687-recommended).

### btop shows 0°C CPU temperature after loading nct6687

**Symptoms:**
- btop's CPU box shows `0°C`, sometimes flipping to a real value between launches
- `sensors` shows a correct `Tctl` under `k10temp-pci-00c3`

**Root cause:** the `nct6687` driver adds the board's temperature sensors to hwmon, including an unpopulated **`CPU Socket`** sensor that reads exactly **0**. btop's auto-selection grabs any sensor with "cpu" in its name and can pick that one. Setting `cpu_sensor = "k10temp"` does not help: btop keys sensors by their full `chip/label` name, so the short value matches nothing and the broken auto-pick stays active.

**Solution:**
1. Use the full sensor name in `~/.config/btop/btop.conf`:
   ```toml
   cpu_sensor = "k10temp/Tctl"
   ```
2. Restart btop. The exact names btop knows are listed in its options menu (CPU sensor dropdown).
