---
description: "How to flash the modded BIOS on the AMD BC-250 to unlock dynamic VRAM and hidden chipset settings, including CMOS clearing and recovery tips."
---

# BIOS Flashing Guide

The modded BIOS enables **dynamic VRAM allocation**, custom VRAM splits beyond the stock 8GB/8GB and 12GB/4GB options, and the hidden **Chipset menu**. The MeiMeiDXE build also enables all 8 CPU cores ([8 Core CPU Unlock](../system/8core-unlock.md)). Overclocking and fan control do not need it.

!!!tip "Not always required"
    If you only want to change the VRAM size, do it from Linux on the stock P3.00 / P5.00 BIOS with [bc250_memcfg](https://github.com/fanoush/bc250_memcfg). See [VRAM Configuration](vram.md#changing-the-vram-split).

!!!danger "Hardware Safety: GPU Power Connector"
    Make sure the 8-pin PCIe power connector is wired correctly BEFORE you flash.
    - Verify the pinout matches your PSU diagram (12V vs GND positions)
    - Reversed polarity can permanently damage the board
    - If unsure, ask on the community Discord before powering on

!!!danger "Clear CMOS after flashing"
    Clearing CMOS resets the settings and makes sure the VRAM allocation applies. Some people report flashes that worked without it, but do it anyway.

### Which BIOS

All known versions, with checksums and problems, are in [BIOS Versions](versions.md).

*   **P3.00 Chipset Menu (recommended):** the community standard and the most tested. Unlocks VRAM allocation and the chipset menu without extra instability.
*   **P3.00 MeiMeiDXE-T-v2:** P3.00 with the chipset menu plus a `Bc250CoreUnlockDxe` driver that enables all 8 CPU cores at every boot ([Forbidden-Darkness](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script)). You can try the cores from Linux without flashing, see [8 Core CPU Unlock](../system/8core-unlock.md). It flashes the boot block, so it is the highest-risk option here.
*   **P3.00 with TPM 2.0 and Secure Boot (new, December 2026):** see [BIOS builds with TPM 2.0](#bios-tpm). Test versions, only tried on a few boards.
*   **P5.00_clv:** newer base, unlocks every hidden menu (including ReBAR). Very easy to brick by changing the wrong setting. Stick to P3.00 unless you are an advanced user.

!!!warning "P5.00_clv availability"
    `P5.00_clv` is not in any public repository we know of. It only circulates as a Discord attachment, so there is no canonical hash. If you want it anyway, get a copy from at least two people independently and confirm both have the same SHA256 before flashing. `BC250_3.00_CHIPSETMENU.ROM` has several public sources (see below).

---

### BIOS Builds with TPM 2.0 and Secure Boot { #bios-tpm }

Two P3.00 builds turn on the TPM that is inside the APU (fTPM) and add Secure Boot. Most people do not need them: Linux runs without both.

| Build | Adds | Tested, per its README on 2027-01-01 |
|---|---|---|
| [Ciphay/bc250-bios-ftpm-secureboot](https://github.com/Ciphay/bc250-bios-ftpm-secureboot) (2026-12-30) | TPM 2.0, Secure Boot (off by default), their menus | The author's board and two other owners |
| [MastaG/bc250-bios](https://github.com/MastaG/bc250-bios) (2026-12-31, marked as a test version) | The same TPM part, plus all 8 cores, the SMU patch and the [40 CU unlock](../system/40cu-unlock.md) in the BIOS menu | Three boards, all on CachyOS. Secure Boot not tried |

Both come with a `flash.sh` that runs on the board, makes a backup, refuses a BIOS that is not based on P3.00 and keeps your settings. Follow the README of the build you choose, not the steps on this page.

Before you flash one:

- Have a 3.3 V [hardware programmer](recovery.md) and a copy of your own BIOS on another device. A failed write can leave the board dead.
- With the MastaG build and its kernel, update to `7.4.0-6.560` or newer first. Older ones show a GPU temperature of 0 °C, so a governor cannot protect the GPU. Check the temperature before you play.
- Leave the IOMMU off, see [IOMMU conflicts](../troubleshooting/boot.md#iommu-conflicts).

---

## Flashing Methods

- **USB (EFI shell, recommended):** no special hardware, fast. Needs a working board, and a failed flash can only be recovered with a programmer.
- **Hardware programmer (CH341A/CH347/Pi Pico):** the only way to recover a board that will not POST, and the way to back up the original BIOS. Needs wiring.
- **flashrom from Linux (advanced):** no USB stick or programmer, you back up and flash from the running OS. You are writing the chip the board runs from.

!!!tip "Recommendation"
    Own a CH347 programmer before you start. If a USB flash fails, the board is unusable until you have one.

---

## Method 1: USB Flashing (EFI Shell Method)

This is the standard way to flash the BC-250. It uses the board's built-in EFI Shell.

### Prerequisites
*   **USB Stick:** formatted to **FAT32** (Max 32GB recommended).
*   **BC-250 Board:** Must be in working order.
*   **Display:** Direct DisplayPort connection is highly recommended.
    *   *Warning:* Active/Passive HDMI adapters can cause black screens in the BIOS menu.

### Step 1: Download Files

You need two things: the **Flashing Tools** (EFI shell utilities) and the **Modded BIOS File** itself.

1.  **Download the Flashing Tools (EFI Kit):**
    *   [**Click here to download (4U12G BIOS Update.zip)**](https://github.com/kenavru/BC-250/raw/refs/heads/main/4U12G%20BIOS%20Update.zip)
    *   *This zip contains the essential `AfuEfix64.efi` and `Flash.nsh` scripts.*
    *   **Note:** This zip also contains a **Stock P5.00 BIOS**. Do not use this file if you intend to flash the modded version.

2.  **Download the Modded BIOS ROM:**
    *   [**TuxThePenguin0 GitLab**](https://gitlab.com/TuxThePenguin0/bc250-bios/)
    *   Download the recommended version (**BC250_3.00_CHIPSETMENU.ROM**).

### Verified BIOS Sources and SHA256 Hashes { #bios-files }

These BIOS files are publicly hosted on at least one community repo, with hashes confirmed across independent sources where listed. Run `sha256sum your_file.rom` in a terminal and compare before you flash.

| File | Type | SHA256 | Sources |
|------|------|--------|---------|
| `BC250_3.00_CHIPSETMENU.ROM` | Modded P3.00 (VRAM + chipset unlock, **recommended**) | `48fbe5d366e6a56e2fdffdca848426216ba1f083610dab63db89d2f4e6c940b5` | [TuxThePenguin0 (GitLab)](https://gitlab.com/TuxThePenguin0/bc250-bios/-/blob/main/BC250_3.00_CHIPSETMENU.ROM), [forgenam](https://github.com/forgenam/BC250-Bios-Update-Guide), [tipitochen](https://github.com/tipitochen/debiantools_bc250flash), [csabakecskemeti](https://github.com/csabakecskemeti/amd_bc-250_how-to) (named `Robin3.00` in his repo), [scrakcho](https://github.com/scrakcho/BC-250), [dannybastos](https://github.com/dannybastos/bc-250-archlinux) (inside `Mod bios.zip`) |
| `Robin5.00` | Stock P5.00 (16 MB) | `0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82` | [forgenam](https://github.com/forgenam/BC250-Bios-Update-Guide), [MrrZed0](https://github.com/MrrZed0/bc-250-bios), [csabakecskemeti](https://github.com/csabakecskemeti/amd_bc-250_how-to), [scrakcho](https://github.com/scrakcho/BC-250) (inside the UEFI MOD zip), [dannybastos](https://github.com/dannybastos/bc-250-archlinux) (inside `Mod bios.zip`) |
| `BC250_3.00.ROM` | Stock P3.00 (16 MB) | `07595ca3aecf8a4caa28a397b5298f3946a1b769f87b16f67adc369c3f69045c` | [TuxThePenguin0 (GitLab)](https://gitlab.com/TuxThePenguin0/bc250-bios/-/blob/main/BC250_3.00.ROM) |
| `BC250_2.00.bin` | Stock P2.00 (16 MB) | `ee6150dfed33bd05ea46063a352549416fdf3f45fa0e5edac2a68ef78d71083c` | [kenavru](https://github.com/kenavru/BC-250) |
| `P5.00_clv` | Modded P5.00 (unlock everything) | not published anywhere we can find | Discord only, no public hash |

Notes:

- The modded P3.00 appears under different names in different repos (`BC250_3.00_CHIPSETMENU.ROM`, `BC250CHIPSETMENU.ROM`, `Robin3.00`). They all have the same hash.
- `Robin5.00` is the **stock** P5.00, not the modded P5.00_clv.
- If your own dump from `AfuEfix64` matches one of these hashes, you have a known-good copy. If not, your board may run a different stock revision or a custom mod, so be extra careful.

### Step 2: Prepare the USB Stick

1.  Format your USB stick to **FAT32**.
2.  **Extract the Tools:** Unzip the contents of `4U12G BIOS Update.zip`, and copy the contents of `BIOS EFI` to the **root** of the USB stick.
3.  **Save the Stock BIOS:** Move the `Robin5.00` file somewhere safe (this is stock P5.00).
4.  **Copy the Modded BIOS:** Place your downloaded modded BIOS file (e.g., `BC250_3.00_CHIPSETMENU.ROM`) onto the root of the USB stick.
5.  **Rename/Configure:**
    *   **Rename your modded BIOS file** to `Robin5.00` (remove the `.ROM` extension).
    *   *Alternatively, edit `Flash.nsh` to match your filename.*

    **Your USB Root should typically contain:**

    *   `AfuEfix64.efi`
    *   `Flash.nsh`
    *   `amdvbflash.efi`
    *   `Robin5.00` (Your renamed modded BIOS file)
    *   `EFI` (folder)

### Step 3: Boot to EFI Shell

The easiest way to boot the tool is to force the board to look for the USB stick automatically.

1.  **Unplug all Drives and SSDs.**
    *   If no OS drive is detected, the BC-250 will automatically default to the EFI Shell/USB stick.
2.  Insert the USB stick.
3.  Power on the BC-250.
4.  The system should bypass the standard boot order and load directly into the EFI Shell (Yellow text on black background).

### Step 4: Execute the Flash

Once you are at the yellow `Shell>` prompt, follow this exact sequence:

1.  Type `blk0:` and press **Enter**.
    *   **Ensure you add a space after the colon**
    *   *This selects your USB drive.*
2.  Type `Flash.nsh` and press **Enter**.
    *   *This executes the flashing script.*
3.  **WAIT.** You will see the AMI Firmware Update Utility run.
    *   *Do not touch the keyboard.*
    *   *Do not power off.*
    *   *If the process appears to hang during the flash, wait at least 15 minutes. Powering off while writing will brick the board.*
4.  The system will reboot automatically (or ask you to reboot) when finished.

### Step 5: Power Down & Remove USB

Once the flashing process finishes and the system attempts to reboot:

1.  **Power off the BC-250 immediately.**
2.  **Remove the USB stick.**
    *   *This prevents the system from accidentally booting back into the EFI shell or attempting to flash again.*

### Step 6: The Critical CMOS Clear

**Do not skip this.**

**Option A: Remove Battery (Recommended)**

1.  **Remove the CMOS Battery** (CR2032) for at least 60 seconds.
2.  (Optional) Press the power button a few times while unplugged to discharge capacitors.
3.  Reinsert battery.

**Option B: Use CMOS Jumper**

1.  **Locate CMOS clear jumper**
2.  Move jumper to clear position for 20 seconds
3.  Return jumper to normal position.
4.  Power on.

### Step 7: BIOS Configuration

Power on, press **Del** repeatedly to enter the BIOS, and check that the clock was reset (if not, repeat Step 6). Then apply the [Essential BIOS Settings](#essential-bios-settings) and press **F10** to save and exit.

---

## Method 2: Hardware Programmer (Recovery & Backup)

This method writes directly to the SPI flash chip, bypassing the CPU. It is the **only** way to unbrick a board that will not POST.

**Credits:** Segfault, for the reverse engineering, pinout documentation and the repository of modified firmware images.

### Critical Warnings

1.  **The 5V Trap:**
    *   **Do NOT use black-PCB CH341A programmers** (commonly found on Amazon/AliExpress). They often output **5V logic** even when set to 3.3V mode.
    *   The BC-250 BIOS chip operates at **3.3V**. Using 5V logic can fry the chip or the connected chipset.
2.  **Identify the Correct Chip (Don't Brick the SuperIO):**
    *   The board has *two* flash chips. Flashing the wrong one will brick the SuperIO controller (fan control/sensors).
    *   **Target:** `BIOS_A1` (16MB capacity). Usually Winbond or Macronix.
    *   **Avoid:** `SIO1_R` (512KB capacity). This is a small Macronix chip nearby. **Do not touch this.**

### 1. Tools & Hardware

*   **Programmer:**
    *   **WCH CH347** (recommended, native 3.3V, fast).
    *   **Raspberry Pi Pico** (3.3V alternative using `serprog` firmware).
    *   *Avoid standard CH341A unless you have verified 3.3V logic levels.*
*   **Connection:** Female-to-Female DuPont wires (for J4004 header) or an SOP8 Test Clip.

### 2. Chip Identification & Pinout

**Target Chip (`BIOS_A1`):**
*   **Model:** varies by board (see [SPI flash chips](../hardware/pinouts.md#spi-flash-chips)). Winbond **W25Q128JVSQ** (128M-bit / 16MB) has been seen
    *   *Note: Some community docs typo this as "25Q168". The correct density code for 16MB is 128.*
*   **Alternative Model:** Macronix **MX25L12835F** (found on some batches).
*   **Location:** Component `BIOS_A1`, near the PCIe slot/M.2 area.

**Programming Header (`J4004`):**
The board features a 2.54mm header specifically for flashing. This is safer than a clip.

**J4004 Pinout:**

| Pin | Function | | Function | Pin |
| :-: | :-: | :-: | :-: | :-: |
| **2** | **GND** | `[` `]` | **VCC (3.3V)** | **1** |
| **4** | **SCLK** | `[` `]` | **CS** | **3** |
| **6** | **MOSI** | `[` `]` | **MISO** | **5** |
| **8** | *(UNK)* | `[` `]` | *(no pin)* | **7** |

*   **Orientation:** Pin 1 (VCC) is marked by the arrow `>` or a square pad on the PCB.
*   **Note:** Pin 8 is tied to ground through a 10kΩ resistor and is not used for flashing.

### 3. Flashing Process

**Prerequisites:**
*   **Unplug the PSU from the wall.**
*   Press the power button several times to discharge capacitors.
*   **ALWAYS** create a backup.

#### Software Steps (Linux/Flashrom)

1.  **Install Flashrom:**
    ```bash
    sudo apt install flashrom
    ```
2.  **Test Connection & Identify Chip:**
    ```bash
    # Replace 'ch347_spi' with your programmer (e.g., 'serprog' for Pi Pico)
    sudo flashrom -p ch347_spi
    ```
    *   *If it detects "Winbond W25Q128..." or "Macronix MX25L128...":* **Success.** You are on the right chip.
    *   *If it detects "Macronix MX25L4005..." (512KB):* **STOP.** You are attached to the SuperIO chip. Move to the other chip.
    *   *If it lists several Macronix names and stops with "Multiple flash chip definitions match the detected chip(s)":* the Macronix 128 Mbit parts share one ID, so flashrom cannot tell them apart and wants `-c`. Read the part number printed on the chip and pass the matching definition to every later command, for example `-c "MX25L12835F/MX25L12873F"`. @poltpolt wrote a 3.00 image successfully with `-c MX25L12805D` on a 3.3 V CH341A ([#69](https://github.com/elektricM/amd-bc250-docs/issues/69)).
    *   *If the programmer reports overcurrent before it detects anything:* in-circuit, its 3.3 V pin most likely feeds more than the flash chip, so a programmer with a current limit can trip. @JustCryen's XGecu T76 tripped at its 120 mA default on a W25Q128JVSQ and worked at 250 mA ([#62](https://github.com/elektricM/amd-bc250-docs/issues/62)). Raise the limit in steps rather than switching the protection off.
3.  **Backup (Essential):**
    ```bash
    sudo flashrom -p ch347_spi -r backup_stock.bin
    # Verify backup integrity
    sudo flashrom -p ch347_spi -r backup_verify.bin
    diff backup_stock.bin backup_verify.bin
    ```
4.  **Flash Firmware:**
    ```bash
    sudo flashrom -p ch347_spi -w BC250_3.00_CHIPSETMENU.ROM
    ```

### 4. Post-Flash Configuration

Apply the [Essential BIOS Settings](#essential-bios-settings).

!!!warning "Safety Notice"
    The modded BIOS exposes many settings that are untested. Changing random voltages, timings, or unknown chipset options can permanently damage the board. **If you don't know what it does, do not touch it.**

## Method 3: Flashing from Linux with flashrom (Advanced)

The board's BIOS chip can be read and written from the running OS with `flashrom -p internal`. No USB stick, no EFI shell, no programmer. This procedure was verified start to finish on a real board (staged write, byte-identical read-back, clean reboot onto the new firmware). Tested by @Weijtmans on Bazzite (Fedora Atomic 43), kernel 6.17.7-ba29.

!!!danger "Advanced users only"
    You are erasing and rewriting the flash chip of the board you are booted from. Linux keeps running from RAM while you do it, but a mistake still means the next boot fails. The USB method needs a board that still reaches the EFI shell, so a hardware programmer is your only guaranteed way back. Have one before you start, and read the whole section before typing anything.

A safety property worth knowing: the board has [two flash chips](../hardware/pinouts.md): the 16MB BIOS chip on the FCH's SPI bus and a 512KB chip that holds the NCT6686D SuperIO's own program. `-p internal` drives the FCH's SPI controller, and flashrom has no way to reach a flash chip behind a Nuvoton SuperIO (its SuperIO bridges cover ITE parts and one Winbond family only), so the "accidentally flashed the SuperIO" failure mode of the programmer route does not apply here.

### 1. Back up your current BIOS, twice

```bash
sudo flashrom -p internal -r bios-backup-1.rom
sudo flashrom -p internal -r bios-backup-2.rom
cmp bios-backup-1.rom bios-backup-2.rom
# No output = the two reads are byte-identical = the dump is trustworthy
sha256sum bios-backup-1.rom
```

Two independent, identical reads prove the dump is good. Without a hardware programmer this backup is your **only** recovery image. Record the hash and store a copy off the board.

flashrom will identify the chip. Boards vary: some carry a Winbond W25Q128, others a Macronix (`MX25L12835F/MX25L12873F`, 16384 kB). On a Macronix board the first read stops with "Multiple flash chip definitions match" and reads nothing until you add `-c`; run both reads again with it. Pass the identified chip explicitly with `-c` in every later command.

### 2. Pre-flight checklist

Each of these can make an internal flash fail or refuse:

| Check | Command | Must be |
|---|---|---|
| Kernel lockdown | `cat /sys/kernel/security/lockdown` | `[none]` |
| Secure Boot | `mokutil --sb-state` | disabled |
| Firmware daemons | `systemctl stop fwupd` | stopped during the flash |
| Chip write protection | flashrom prints the status register | SRWD and BP0–BP3 all clear |

flashrom prints its "unknown laptop" warning because the board's DMI tables do not identify it as a desktop. That warning only switches off the legacy LPC/FWH buses; the SPI chip is still probed and written. It is aimed at embedded controllers that share the BIOS flash. On the BC-250 no EC shares the BIOS chip, and flashrom's own check reports the FCH's IMC as not active (it refuses to write when it is), which is why the warning does not apply here.

### 3. Diff first, then write only what differs

flashrom already skips every block whose contents do not change, so a staged write touches the same blocks a full-chip `-w` would. What staging adds is checkpoints: you see which blocks differ before anything is written, you stop if the boot block is among them, and you prove a small low-risk region before writing the rest. On this board's Bolton FCH, flashrom reads the chipset's four ROM protect ranges at startup and tries to clear them; run it once with `-V` and look for a "Disabling ... protection ... failed" line, which means a range stayed protected; if you see one, stop. First list the blocks that differ:

```bash
# Which 64KB blocks differ between current BIOS and target?
cmp -l bios-backup-1.rom new-bios.rom | awk '{print int(($1-1)/65536)}' | uniq
```

On the image pair flashed on the tested board (both from the community 3.00 lineage), the differences fell entirely in the NVRAM region (`0x000000–0x01ffff`) and a varstore/DXE range in the middle of the image, and the top 512KB boot block was byte-identical. Check your own pair with the diff above instead of assuming the same. Leaving the boot block alone keeps the earliest firmware stage intact, but AMI's USB crisis recovery has not been shown to work on the BC-250, so do not count on it as a way back.

!!!warning "If the boot block differs, stop"
    If the block diff shows differences in the last 512KB of the chip (blocks 248 to 255 in the output above, for a 16MB chip), this method's safety argument does not hold for your image pair. Use the USB method instead.

Write with a flashrom layout file, verifying between stages. NVRAM first (proves erase/write/verify works on your board while the rest is untouched), then the remaining differing regions:

```bash
cat > layout.txt <<'EOF'
000000:01ffff nvram
0ab0000:0abffff varstore
0ae0000:0c2ffff dxe
EOF
# Region bounds above are from the image pair on the tested board.
# Derive your own from the block diff if yours differ.

sudo flashrom -p internal -c "<your chip>" -l layout.txt -i nvram -w new-bios.rom
sudo flashrom -p internal -c "<your chip>" -l layout.txt -i varstore -i dxe -w new-bios.rom
```

### 4. Verify before rebooting

```bash
sudo flashrom -p internal -r readback.rom
sha256sum readback.rom new-bios.rom
# Hashes match = the chip now holds exactly the target image. Only then reboot.
```

On the verified run the full-chip read-back hash matched the target ROM exactly, with the boot block never erased or written.

### 5. CMOS clear and reconfigure

Same as the USB method: clear CMOS afterwards and redo your BIOS settings, see [The Critical CMOS Clear](#step-6-the-critical-cmos-clear).

To restore your original BIOS later (as long as Linux still boots; flashrom again rewrites only the blocks that differ):

```bash
sudo flashrom -p internal -c "<your chip>" -w bios-backup-1.rom
```

## Post-Flash Configuration

### Essential BIOS Settings { #essential-bios-settings }

Enter the BIOS with **Del** and set:

| Setting | Location | Value |
|---------|----------|-------|
| Integrated Graphics Controller | Chipset → GFX Configuration | Forced |
| UMA Mode | Chipset → GFX Configuration | UMA_SPECIFIED |
| UMA Frame Buffer Size | Chipset → GFX Configuration | 512MB (dynamic, recommended) or a fixed size |
| IOMMU | Advanced → CPU Configuration | Disabled |

Steps to disable IOMMU and verify it are in the [IOMMU boot fix](../troubleshooting/boot.md#iommu-conflicts). For fixed splits and what they mean, see the [VRAM guide](vram.md).

---

## Troubleshooting

### USB flash does nothing or the stick is not booted

Check that the stick is FAT32, the file is named exactly `Robin5.00` and sits in the root (not in a folder), then try another stick or USB port.

### Flash hangs

- **Before the utility starts:** you can reboot safely.
- **During the flash:** do **NOT** reboot. Wait 15 minutes.

### Board won't boot after flash (no display, fan spins, nothing happens)

1. **Clear CMOS again** (most common fix).
2. Check the 8-pin power connector is firmly seated.
3. Recover with a hardware programmer: see [Method 2](#method-2-hardware-programmer-recovery-backup) and the [Recovery Guide](recovery.md). Order a CH347 while you check the basics (power, CMOS, another display adapter).

### BIOS Settings Don't Stick { #bios-settings-dont-stick }

If you set 512MB but the system still shows an 8GB/8GB split, or settings reset after reboot, the CMOS clear was not done properly. This is almost always the cause.

1. Remove the CMOS battery for 60 seconds.
2. With the battery removed, press the power button 5 times (discharges capacitors).
3. Reinsert the battery.
4. Boot and reconfigure (see [Essential BIOS Settings](#essential-bios-settings)).

You can use the CLR_CMOS jumper instead of the battery, see [Method 1: Clear CMOS](recovery.md#method-1-clear-cmos-try-first).

To check, reboot into the BIOS and confirm 512MB is still selected, then in a terminal in the OS:

```bash
free -h                              # total RAM
vulkaninfo | grep -i memory          # or: glxinfo | grep "Video memory"
```

If a command is not found, install `vulkan-tools` (or `mesa-utils`, `mesa-demos` on Fedora), see [Linux basics](../linux/basics.md#install-a-package).

### Display works but the BIOS menu won't appear

Try a different display cable or adapter (a direct DisplayPort connection is best), press **Del** right when powering on, and check the monitor input.

### Flashed the wrong file

If the board still boots, flash the correct file via USB. If not, use a hardware programmer with your backup BIOS.

---

## Verification

In a terminal after flashing:

```bash
lspci | grep VGA         # should show AMD Radeon Graphics
sudo dmidecode -t bios   # shows the BIOS version string
```

## FAQ

**Can I revert to the stock BIOS?** Yes, flash your backup or a stock file from the table above.

**What if power fails during a USB flash?** The board may be bricked and need a hardware programmer.

**Can I flash from Linux?** Yes, see [Method 3](#method-3-flashing-from-linux-with-flashrom-advanced). The USB method needs to boot the BC-250 itself; a hardware programmer works from any machine running flashrom.

**Next:** [VRAM Configuration Guide](vram.md), [Recovery Guide](recovery.md)
