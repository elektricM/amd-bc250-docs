---
title: Community tools and projects
description: Short list of community-made BC-250 software and hardware projects that these docs already use or link to, with a plain summary of what each README says.
---

# Community tools and projects

A short list of projects made by the BC-250 community that these docs already link to elsewhere. Each summary repeats only what the project's own README says. Where this documentation covers the tool, the entry links to that page.

!!! warning "Read this before you try any of these projects"
    These projects are written by other people. The docs maintainers have not tested or audited them, and a short description here is not a recommendation.

    **What can go wrong:** most of these tools run as the administrator ("root") and change low-level settings. A mistake can make the board refuse to start, crash, or, in the worst cases named in some READMEs, permanently damage it. Tools that touch the BIOS or the CPU voltage carry the highest risk.

    **Before you start:**

    - Back up anything you care about, and (for BIOS tools) save a copy of your original BIOS first. See [BIOS flashing](../bios/flashing.md) and [BIOS recovery](../bios/recovery.md).
    - Read the project's README to the end, including its warnings, before you copy any command.
    - Do not paste commands you do not understand into a terminal. If you are unsure, ask on the community Discord first.

*Last reviewed: December 2026.* "Last active" is the month of the most recent commit when this page was reviewed. A project that has not been updated for a while may still work, but check it against your BIOS version and kernel first. Know of a project that is missing? See [how to contribute](../contribute.md).

## Monitoring and sensors

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [Fred78290/nct6687d](https://github.com/Fred78290/nct6687d) | Linux kernel module that lets the lm-sensors package recognize the Nuvoton NCT6687-R sensor chip. Its README gives install steps for .deb and .rpm packages. | December 2026 | [Sensors](../system/sensors.md) |

## Power control hardware

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [mosfetparty/bc250-psu-adapter](https://github.com/mosfetparty/bc250-psu-adapter) | Adapter for the ATX power supply PS_ON signal, so the board can power on and off without extra buttons or jumpers. Hardware, not software. The README lists three versions, one still work in progress. | May 2026 | [Power](../hardware/power.md) |

## Overclocking and unlocks

These tools change CPU and GPU settings from Linux. Only use them if you have read [Overclocking](../bios/overclocking.md) and the page for the specific unlock.

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [bc250-collective/bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) | CPU overclocking and undervolting tool that sends SMU messages. Its README warns that ignoring the instructions can damage hardware, and says the author permanently bricked one board this way. | November 2026 | [Overclocking](../bios/overclocking.md), [Governor](../system/governor.md) |
| [GabriWar/bc250-core-cu-unlock](https://github.com/GabriWar/bc250-core-cu-unlock) | Unlocks 8 CPU cores (from 6) and 40 GPU compute units (from 24) from Linux with one SMU mailbox command, no BIOS flash. | August 2026 | [8 core unlock](../system/8core-unlock.md), [40 CU unlock](../system/40cu-unlock.md) |
| [cachenetics/project-ariel](https://github.com/cachenetics/project-ariel) | Open-source reverse-engineering effort and tuning suite (terminal interface and command line) covering SMU mailboxes, GDDR6 memory timings and clock and power limits. Needs a Rust toolchain to build and root access. | October 2026 | [8 core unlock](../system/8core-unlock.md) |
| [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) | ACPI table overrides that give the CPU idle states and frequency scaling on Linux. The README says it works on stock 6-core and unlocked 8-core boards with all stock BIOS versions, and warns that modded BIOSes may already include their own fixes. | October 2026 | [ACPI fix installation](../system/governor.md#acpi-fix-installation) |
| [rw-r-r-0644/bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) | Python script that enables the 2 disabled CPU cores from Linux. Lost on every cold boot. | September 2026 | [8 core unlock](../system/8core-unlock.md#other-tools-people-use) |

## BIOS

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script) | Menu script and firmware archive for a USB drive. The README describes it as a configuration and firmware menu with 8 unlocked cores, ACPI fixes, individual toggles and custom boot logos. It has a video with the deployment steps. | October 2026 | [Flashing](../bios/flashing.md) |
| [RescueMei/BC250-DXEv3-BIOSMOD](https://github.com/RescueMei/BC250-DXEv3-BIOSMOD) | Patch that turns the P3.00 chipset-menu BIOS into a mod with core unlock, SMU patch and ACPI drivers. Flashing risk applies. | November 2026 | [8 core unlock](../system/8core-unlock.md#other-tools-people-use) |

## Setup scripts

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [redbeard1083/bc250-toolkit](https://github.com/redbeard1083/bc250-toolkit) | Setup script for CachyOS (governors, swap, ZSWAP, overclock settings, optional unlocks). The README says all functions need the Limine bootloader and that Grub support is untested. | November 2026 | [CachyOS](../linux/cachyos.md) |

## Kernels and PS5 games

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) | Package repository with patched CachyOS kernels and Mesa for the BC-250. Its setup tells pacman to accept unsigned packages from it. | December 2026 | [CachyOS](../linux/cachyos.md#patched-bc-250-kernel-and-mesa-community) |
| [superkeka/KytyPS5-Native](https://github.com/superkeka/KytyPS5-Native) | Runs PS5 games on the BC-250 under Linux. Games can hang the GPU and take the board down. | December 2026 | [PS5 games](../gaming/ps5-games.md) |
