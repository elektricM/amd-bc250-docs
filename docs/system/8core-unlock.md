# 8 Core CPU Unlock

The BC-250 ships with 6 of its 8 Zen 2 cores active. The other two are **not fused off** — they are masked by a writable SMU register, and flipping that register brings them back. This is the CPU counterpart to the [40 CU Unlock](40cu-unlock.md).

!!!success "Credits"
    The BIOS-side unlock is the work of **[Forbidden-Darkness](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script)**, whose `MeiMeiDXE-T-v2` mod ships a purpose-built `Bc250CoreUnlockDxe` driver, and of the **BC-250 Telegram community**, who found, tested and documented it. The Linux-side tool and the register documentation on this page come from **[GabriWar](https://github.com/GabriWar/bc250-core-cu-unlock)**, derived by reverse engineering that driver. The matching 8-core ACPI tables are **[mendesrr](https://github.com/mendesrr/bc250-acpi-fix-updated-8c)**'s rebuild of the **[bc250-collective](https://github.com/bc250-collective/bc250-acpi-fix)** fix.

## What It Does

One register controls core availability:

| Register | What it does | Stock | Unlocked |
|----------|--------------|-------|----------|
| `SMN 0x0115A870` | CPU core enable bitmask, one bit per core | `0x77` (cores 3 and 7 masked) | `0xFF` (all 8 cores) |

`0x77` is `0b0111_0111` — bits 3 and 7 clear. That is one core disabled per CCX, the symmetric pattern you get from a firmware down-core, not from defect harvesting.

The mask is not writable directly. It is set through an **SMU mailbox command, message `0x98`**, reached over SMN via the PCI config index/data pair `0xB8`/`0xBC` on device `00:00.0`:

```
SmnWrite32(0x3B10A80, 0)           # clear response register
SmnWrite32(0x3B10A88, 0x115A870)   # arg0 = target register
SmnWrite32(0x3B10A8C, 0)           # arg1
SmnWrite32(0x3B10A20, 0x98)        # message id
poll 0x3B10A80 until == 1 (ok) or 0xFC..0xFF (error)
```

CPU topology is fixed by firmware at reset, so the cores do not appear until the platform re-enumerates.

!!!danger "Stop the governor first, including for reads"
    `cyan-skillfish-governor-smu` drives the same `0xB8`/`0xBC` index/data pair on `00:00.0`. Every SMN access here is a write to the index register followed by a read or write of the data register, and the governor can land between the two. You then read or write a completely different SMN address than the one you selected.

    Stop the service before touching the mailbox, do the work, start it again. This applies to reads as much as writes, so a "just checking the mask" one-liner is not safe either.

    Reported from a second board in [#41](https://github.com/elektricM/amd-bc250-docs/pull/41).

!!!important "Warm reset keeps it, cold boot loses it"
    | reset | result |
    |---|---|
    | **warm** (`reboot`, `systemctl reboot`) | mask preserved → cores stay unlocked |
    | **cold** (`poweroff`, PSU switch, unplug) | mask reverts to `0x77` → back to 6 cores |

    Nothing is written to flash by the Linux method, so **cutting power is a guaranteed way back to a stock 6-core machine** if anything misbehaves.

## Two Ways To Do It

### Method 1: Linux (no BIOS flash)

Applies the unlock at boot and warm-reboots once so firmware re-enumerates. Reverted by any cold boot, which is also its safety net.

```bash
git clone https://github.com/GabriWar/bc250-core-cu-unlock
cd bc250-core-cu-unlock

sudo ./bc250-8core-unlock.sh status     # show the current mask
sudo ./bc250-8core-unlock.sh apply      # unlock now, then: sudo reboot
sudo ./bc250-8core-unlock.sh install    # persist: installs and enables a systemd unit
```

The optional systemd unit re-applies the mask after a cold boot. **It never reboots for you** — the cores appear on your next reboot, whenever you choose to do one.

!!!danger "Do not have anything reboot for you here"
    An earlier version of that tool rebooted automatically so firmware would re-enumerate in the same session. On a real board it **bootlooped**: the reset it triggered did not preserve the mask, so every boot read `0x77`, re-applied and reset again. Both intended safeguards also failed — an attempt counter under `/var` (not reliably writable that early in boot) and `systemctl reboot` (cannot work before D-Bus is up). Set the mask, then let the user choose when to reboot.

Requires `pciutils` (`setpci`) and root.

### Method 2: BIOS flash (permanent, no extra reboot)

The `MeiMeiDXE-T-v2` mod contains `Bc250CoreUnlockDxe`, which performs the same SMU sequence pre-OS on every boot, so there is no double-boot and nothing to install in the OS. Get it from [Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script) and follow the [BIOS Flashing Guide](../bios/flashing.md).

!!!warning "This is a P3.00-based mod"
    It is built on P3.00 and flashes the boot block. If you are running P5.00 or a different mod, this is a downgrade and you will lose whatever that mod unlocked. Have a [hardware programmer and a verified backup](../bios/recovery.md) before flashing. If you only want to try the cores out, use Method 1 first — it cannot brick anything.

### Other tools people use

**[rw-r-r-0644/bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock)** is the original Linux script that the other tools build on. Open a terminal in the folder with the script and run:

```bash
sudo su                                       # become root
systemctl stop cyan-skillfish-governor-smu    # stop the governor first
chmod +x ./bc250-unlock-cores.py
./bc250-unlock-cores.py
reboot
```

It survives `reboot` but not a power-off, so repeat it after every cold boot. Its README says to run `mprime` or `stress-ng` for a few hours and check `dmesg` for machine-check errors (MCE) before you rely on the cores. It can only enable both extra cores at once, so if one is defective this tool cannot help you. It refuses a core mask other than `0x77` unless you add `-f`; do not add `-f` unless you accept that the board may have had a bad core deliberately skipped.

**[RescueMei/BC250-DXEv3-BIOSMOD](https://github.com/RescueMei/BC250-DXEv3-BIOSMOD)** is a BIOS mod, so the same warnings as Method 2 apply: it patches the P3.00 chipset-menu ROM, you flash it yourself, and a bad flash needs a [hardware programmer](../bios/recovery.md) to undo. Its README says not every core combination can be enabled: both CCXs must have the same number of cores, and CCX0 needs at least one.

## Are The Extra Cores Healthy?

**On the board tested, yes — completely.** This looks like market segmentation rather than defect harvesting.

Per-physical-core `stress-ng --cpu-method all --verify` (20 s each). `--verify` validates the *result* of each computation, so a marginal core shows up as wrong answers rather than merely lower throughput:

| core | bogo-ops/s | vs median | verify failures |
|---|---|---|---|
| 0 | 1526.19 | +0.0% | 0 |
| 1 | 1526.74 | +0.1% | 0 |
| 2 | 1529.30 | +0.2% | 0 |
| **3** | **1530.10** | **+0.3%** | **0** |
| 4 | 1524.21 | −0.1% | 0 |
| 5 | 1525.53 | +0.0% | 0 |
| 6 | 1522.13 | −0.2% | 0 |
| **7** | **1524.00** | **−0.1%** | **0** |

Cores 3 and 7 are the newly unlocked ones. Whole-die spread is ±0.3%, which is measurement noise — core 3 was in fact the fastest core on the die. A 60 s all-16-thread `--verify` run passed with zero failures and zero machine-check events.

The repo ships `test-cores.sh` to run this sweep on your own board. As with the CU unlock, silicon lottery applies and this is a single board — any core reporting verify failures is producing wrong results and should not be trusted.

## Performance

On an unlocked board the new cores are **CPUs 6 and 7** (core 3) and **CPUs 14 and 15** (core 7). The two threads of a core have neighbouring numbers. Measured on one board (2026-12); check yours with `lscpu -e`.

### A Clock-Matched A/B On One Boot

Pinning to the CPU set `0-5,8-13` leaves out the new cores and reproduces the 6-core machine without reverting anything: same silicon, same clocks, same boot. An unpinned `--cpu 12` run would not be a fair baseline, because the scheduler would spread the 12 workers over all eight cores.

```bash
taskset -c 0-5,8-13 stress-ng --cpu 12 --cpu-method all --verify --metrics-brief -t 60   # stock six cores
stress-ng --cpu 16 --cpu-method all --verify --metrics-brief -t 60                       # all eight cores
```

| Config | bogo ops (60 s) | bogo ops/s | vs baseline |
|---|---|---|---|
| Stock six cores (`taskset -c 0-5,8-13`) | 732,343 | 12,205 | baseline |
| **All eight cores, 16 threads** | **1,002,698** | **16,711** | **+36.9%** |

The core count alone predicts +33.3%. Both runs passed `--verify` with `failed: 0`, so the benchmark doubles as a wrong-results check on the newly unlocked cores.

Tested by: @Weijtmans. BC-250, Bazzite (Fedora Atomic 43), kernel 6.17.7-ba29, both runs on one boot at identical clock settings.

Scaling is best in threaded workloads. Anything memory-bound is still limited by the 450 MHz FCLK, which this does not change.

## Known Issues

- **GPU frequency reporting breaks.** After unlocking, `pp_dpm_sclk` reports nonsense (for example `1: 15Mhz` where it should read `1500Mhz`) and `gpu_busy_percent` may return empty. On one 8-core board (2026-12) no GPU load reading worked at any time. The GPU still clocks correctly according to your [governor](governor.md) curve — this is a monitoring bug, not a performance one. Reported by the BC-250 Telegram community and reproduced on the tested board.
- **Patched SMU firmware is needed for correct telemetry on MastaG kernels.** The README of [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) (see [Patched BC-250 kernels](../linux/kernel.md#patched-bc-250-kernels)) says its kernels decode the 8-core telemetry table assuming patched SMU firmware, with no fallback for stock firmware. If you unlock 8 cores without it, clocks, power, temperatures and `gpu_busy_percent` read as garbage. Its README points to a prebuilt UEFI that bundles the unlock with the SMU patch, or to [bc250-smu-unlock](https://github.com/rw-r-r-0644/bc250-smu-unlock) to patch a running system. Read the README first.
- **A GPU temperature of 0 °C means: do not play yet.** The current MeiMeiDXEv3 BIOS module keeps AMD's own sensor table and adds the two cores behind it. Kernels patched for the older, wider table then show 0 °C, and a governor cannot slow down a hot GPU. MastaG's kernels read both tables since `7.4.0-6.560` ([commit](https://github.com/MastaG/linux-cachyos-bc250/commit/9b9fcced), 2026-12-31). Update the kernel before you flash that BIOS.
- **Your ACPI tables need updating.** The 6-core SSDTs leave CPUs 12-15 without C-states — see [below](#acpi-tables-must-be-updated-too).
- **Any existing overclock or undervolt is no longer valid.** See [below](#your-overclock-needs-re-validating).
- **`bc250_detect.py` from [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) is a tuner, not a diagnostic.** Its core-detection path applies an SMU frequency and voltage state as a side effect (`smu_apply(3500, 0)`), which resets any undervolt scale you had, and it writes an `overclock.conf` into the working directory. Do not reach for it as a read-only status check. Reported from a second board in [#41](https://github.com/elektricM/amd-bc250-docs/pull/41).
- **Other mask values may exist.** Not every board reads `0x77`: the [cachenetics/project-ariel](https://github.com/cachenetics/project-ariel/blob/main/arieltune-core.md) notes report one that read `0xD7`, which masks cores 3 and 5 instead, and [another owner](https://github.com/GabriWar/bc250-core-cu-unlock/issues/3) reports `0x7E`, which masks cores 0 and 7. The Linux tool refuses to act on any mask it does not recognise rather than guessing.

## ACPI Tables Must Be Updated Too

!!!warning "Old 6-core tables leave 4 threads with no C-states"
    The original community ACPI tables stop at 12 threads. If you installed them, replace them with the current tables from [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix).

The firmware's DSDT already declares one processor object per **thread**, `\_PR.P000` to `\_PR.P00F`; the SSDTs attach `_CST` and `_PSS` methods to them. The old 6-core tables stop at `P00B`, which is 12 threads. Unlock all 8 cores and you have 16, so **CPUs 12-15 receive no cpuidle states at all**: they cannot enter any C-state and burn power at idle.

Measured on the tested board, before updating the tables:

```
cpu0:  4 idle states
cpu6:  4 idle states
cpu12: 0 idle states   <-- no C-states
cpu14: 0 idle states
cpu15: 0 idle states
```

The e-tho tables cover all 16 CPU definitions and work on both stock 6-core and unlocked 8-core boards, with the same files for BIOS 1.00, 2.00, 3.00 and 5.00. Install them with the steps on the [governor page](governor.md#acpi-fix-installation) (GRUB, systemd-boot or mkinitcpio). Modded BIOSes may already inject ACPI fixes; disable injection in the firmware setup to avoid conflicts.

Replace the old tables where you installed them rather than adding the new ones alongside. Duplicates fail to load: a leftover cpio from the older method keeps loading through `GRUB_EARLY_INITRD_LINUX_CUSTOM` independently of mkinitcpio, and a stray `.aml` in `/etc/initcpio/acpi_override/` is picked up by the hook's `*.aml` glob. Remove the old files and their GRUB line first, and back up any `.aml` files outside that directory.

History: the [mendesrr/bc250-acpi-fix-updated-8c](https://github.com/mendesrr/bc250-acpi-fix-updated-8c) fork first extended the CST and PST tables to `P00F` for 8-core boards. It is superseded by the e-tho tables, which include that coverage.

Check it worked:

```bash
cpupower --cpu all idle-info --silent
# every CPU, including 12-15, should now report C-states
```

## Your Overclock Needs Re-validating

Two extra cores change the electrical and thermal behaviour of the whole SoC. A curve tuned at 6 cores is not a curve that holds at 8, and the failure mode is not a clean error — it is intermittent instability that reads like a bad game, a bad driver or a bad kernel.

- **Load-line droop gets worse.** Eight cores pulling current sag the rail further than six at the same requested voltage. A voltage that was marginal-but-stable at 6 cores can land under the silicon's floor at 8 during an all-core transient. Undervolts break first.
- **Thermals rise.** Measured on the tested board: **82.4 °C Tctl at stock clocks** under a 16-thread load, before any overclock.
- **The shared budget shifts.** CPU and GPU draw from one SoC power and thermal envelope. Two more cores take a bigger slice, leaving the GPU less headroom than it had. If you have also done the [40 CU Unlock](40cu-unlock.md), both ends now compete harder.
- **Your sweet spot moves.** Peak-throughput frequency, the efficiency knee, and the point where more clock stops buying anything are all functions of the thermal envelope — and that envelope just changed.

After unlocking, redo the work in this order:

1. **Per-core correctness** on all 8 cores (`test-cores.sh`) before tuning anything.
2. **Re-benchmark** and find the new plateau. Frequencies that paid off at 6 cores may sit past the knee at 8.
3. **Re-check droop** — measure actual voltage under an all-core load, not at idle, and compare against what you asked for. Widen the margin wherever it sagged.
4. **Re-cliff the undervolt** at 8 cores. Do not carry the old curve across.
5. **Re-validate thermals** under sustained load rather than a burst, with CPU and GPU loaded *together* — the co-load case is where the shared envelope actually bites.

Treat your old numbers as a starting hypothesis, not a configuration.

## Verifying

```bash
lscpu | grep -E 'Core\(s\) per socket|^CPU\(s\)'
# Core(s) per socket:  8
# CPU(s):              16

sudo ./bc250-8core-unlock.sh status
# SMN 0x0115A870 = 0xFF  enabled=[0 1 2 3 4 5 6 7] disabled=[]
```

If the mask reads `0xFF` but `lscpu` still shows 6 cores, firmware has not re-enumerated yet — warm reboot.
