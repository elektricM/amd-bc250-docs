---
title: Community tools and projects
description: Directory of community-maintained BC-250 software, grouped by purpose: monitoring, governors, overclocking, unlocks, BIOS mods, distros, Mesa patches, AI and Windows.
---

# Community tools and projects

A directory of software the BC-250 community has built around the board. Each entry gives a one-line summary based on the project's own README and the month of its last commit. Where this documentation already covers the tool, the entry links to that page.

!!! warning "Community projects, not verified by the docs maintainers"
    These projects are written and maintained by third parties. The docs maintainers have not tested or audited them. Read the source before running anything as root. **BIOS mods, SMU unlocks and overclocking tools can brick or damage your board.** Keep a hardware flasher backup of your original firmware and follow the warnings in each project.

*Last reviewed: December 2026.* "Last active" is the month of the most recent commit when this page was reviewed. A project that has not been updated for a while may still work, but check it against your BIOS version and kernel first. Know of a project that is missing? See [how to contribute](../contribute.md).


## Monitoring and control

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [movacx/bc250-control-center](https://github.com/movacx/bc250-control-center) | Linux control center for setup, tuning and monitoring from a desktop, terminal or web browser. Covers the GPU governor, CPU tuning, compute units, fans and memory. | December 2026 | [Governor](../system/governor.md), [Sensors](../system/sensors.md) |
| [onlinermm/BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) | Telemetry daemon and web dashboard in one binary. Runs on Bazzite, SteamOS and CachyOS. | November 2026 | [Sensors](../system/sensors.md) |
| [katzzero/250mon](https://github.com/katzzero/250mon) | Lightweight monitor for frequency, voltage, temperature, power, usage and fan speed. Outputs CSV, JSON, live dashboards and WebSocket streams. | September 2026 | [Sensors](../system/sensors.md) |
| [Hexxeh/bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) | hwmon kernel driver that reads voltage, current, temperature and power from the CPU and GPU VRM over PMBus. | November 2026 | [Sensors](../system/sensors.md) |
| [Fred78290/nct6687d](https://github.com/Fred78290/nct6687d) | Out-of-tree kernel module for the Nuvoton NCT6687-R sensor chip, so lm-sensors can read it. | December 2026 | [Sensors](../system/sensors.md) |
| [Necrosiak/bc250-toolkit-decky](https://github.com/Necrosiak/bc250-toolkit-decky) | Decky Loader plugin to tune and monitor the board from Steam Game Mode, including a CU/UMA tab and a database of launch options. | December 2026 | [Governor](../system/governor.md) |
| [BoggyP/BC-250-Skillfish-Tuner](https://github.com/BoggyP/BC-250-Skillfish-Tuner) | Linux app for compute unit management, overclocking, fan control, governor integration and monitoring. | May 2026 |  |
| [bandlayash/bc250-autotune](https://github.com/bandlayash/bc250-autotune) | MCP server that exposes telemetry and tuning controls, plus an optimizer with a boot watchdog that reverts an unproven configuration after a hang. | September 2026 |  |
| [superkeka/bc250-sleep](https://github.com/superkeka/bc250-sleep) | Makes Steam's Sleep use hibernation or ACPI S3 on SteamOS, Bazzite or CachyOS. Tested only on SteamOS with the CPU unlock done in the BIOS. | December 2026 | [Power](../system/power.md) |

## Power control hardware

Open hardware and firmware projects for switching the ATX PSU on and off. Only attempt these if you are comfortable with mains-powered electronics.

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [Thunkar/bc250-esp32-switch](https://github.com/Thunkar/bc250-esp32-switch) | ESP32-C3 firmware that drives the PSU PS_ON# line and senses board power, giving the board a real power button, with optional Bluetooth controller wake. | June 2026 | [Power](../hardware/power.md) |
| [PetteriLah/BC-250-PC-Remote-Control](https://github.com/PetteriLah/BC-250-PC-Remote-Control) | ESP32 relay device for remote control of the ATX power supply with a web interface and DualSense wake. | June 2026 | [Power](../hardware/power.md) |
| [mosfetparty/bc250-psu-adapter](https://github.com/mosfetparty/bc250-psu-adapter) | Adapter for ATX PSU PS_ON signal control without extra buttons or jumpers. | May 2026 | [Power](../hardware/power.md) |

## GPU governors

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [bc250-collective/cyan-skillfish-governor](https://github.com/bc250-collective/cyan-skillfish-governor) | Fork of the GPU governor with pprofile autoswitching. Its README says it needs BIOS Robin 3.00 and does not work correctly with Robin 5.00, and that its config differs from the original. | March 2026 | [Governor](../system/governor.md) |

## Overclocking and SMU

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [bc250-collective/bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) | CPU overclocking and undervolting tool that sends SMU messages. Its README warns that ignoring the instructions can damage hardware. | November 2026 | [Governor](../system/governor.md) |
| [bc250-collective/amd_smu_reverse_engineering](https://github.com/bc250-collective/amd_smu_reverse_engineering) | Reverse-engineering notes on the SMU firmware. | December 2025 |  |
| [rw-r-r-0644/bc250-smu-unlock](https://github.com/rw-r-r-0644/bc250-smu-unlock) | Proof of concept that exploits an SMU message handler bug for arbitrary SMU read/write and code execution. BIOS 3 only. | September 2026 |  |
| [GabriWar/bc250-smu-unlock-bios5](https://github.com/GabriWar/bc250-smu-unlock-bios5) | Port of the SMU unlock to BIOS 5 (SMU firmware 0.58.7.1), with a static analysis of what changed between BIOS 3 and 5. | August 2026 |  |
| [cachenetics/project-ariel](https://github.com/cachenetics/project-ariel) | Open-source reverse-engineering effort covering SMU mailboxes, GDDR6 memory timings and clock and power limits, with a TUI/CLI tuning suite. | October 2026 | [Overclocking](../bios/overclocking.md) |

## CPU core and CU unlock

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [rw-r-r-0644/bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) | Python script that enables the two disabled CPU cores (6c/12t to 8c/16t). README says it should work on all BIOS versions. | September 2026 | [8 core unlock](../system/8core-unlock.md) |
| [Hexxeh/bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock) | EFI application that applies the core unlock at every boot, before the bootloader. | September 2026 | [8 core unlock](../system/8core-unlock.md) |
| [GabriWar/bc250-core-cu-unlock](https://github.com/GabriWar/bc250-core-cu-unlock) | Unlocks 8 CPU cores and 40 GPU compute units from Linux with a single SMU mailbox command, no BIOS flash. | August 2026 | [8 core unlock](../system/8core-unlock.md), [40 CU unlock](../system/40cu-unlock.md) |
| [mendesrr/bc250-acpi-fix-updated-8c](https://github.com/mendesrr/bc250-acpi-fix-updated-8c) | ACPI tables that work with both 6 and 8 cores. | August 2026 | [8 core unlock](../system/8core-unlock.md) |
| [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) | ACPI table overrides for CPU idle states and frequency scaling. Works on stock and unlocked boards. | October 2026 | [8 core unlock](../system/8core-unlock.md) |

## BIOS mods

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script) | Script that backs up the firmware and flashes a custom firmware with 8 unlocked cores, ACPI fixes, toggles and custom boot logos. | October 2026 | [Flashing](../bios/flashing.md) |
| [RescueMei/BC250-DXEv3-BIOSMOD](https://github.com/RescueMei/BC250-DXEv3-BIOSMOD) | Third version of a BIOS patch with DXE drivers for core unlock, ACPI injection and SMU unlock/patching, plus a menu driver. | November 2026 | [Flashing](../bios/flashing.md) |
| [tmghd272/bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo) | Custom BIOS boot logo theme, with the AMI ChangeLogo tool for making your own. Cosmetic only, but still a flash. | March 2026 | [Flashing](../bios/flashing.md) |

## Kernels, distros and setup scripts

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) | Pacman repository with patched CachyOS kernels, patched Mesa with FSR4, FSR4 Proton builds and Dolby Digital audio output. | December 2026 | [CachyOS](../linux/cachyos.md), [Kernel](../linux/kernel.md) |
| [MTSistemi/SkillFishOS](https://github.com/MTSistemi/SkillFishOS) | Debian-based, KDE Plasma gaming distribution with a BC-250 edition. Uses Btrfs snapshots. | December 2026 | [Distributions](../linux/distributions.md), [Debian](../linux/debian.md) |
| [redbeard1083/bc250-toolkit](https://github.com/redbeard1083/bc250-toolkit) | Setup script for CachyOS. Needs the Limine bootloader for all functions. | November 2026 | [CachyOS](../linux/cachyos.md) |
| [rpf16rj/bc250-steamos-real-toolkit](https://github.com/rpf16rj/bc250-steamos-real-toolkit) | SteamOS toolkit that changes bootloader, kernel modules, power and overclock profiles. README warns to re-check it after every SteamOS update. | December 2026 | [Distributions](../linux/distributions.md) |
| [keyboardspecialist/bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos) | SteamOS system management toolkit covering core system, power and thermals. | December 2026 | [Distributions](../linux/distributions.md) |
| [mrsasy89/steamos-bc250-restore](https://github.com/mrsasy89/steamos-bc250-restore) | Restore script that re-applies the fixes and overclocking after a SteamOS update. | June 2026 | [Boot problems](../troubleshooting/boot.md) |
| [NeOdYmS/bazzite-bc250-toolkit](https://github.com/NeOdYmS/bazzite-bc250-toolkit) | Post-install, test-first toolkit for Bazzite covering kernel arguments, services, sensors, CPU tests and governor settings. | October 2026 | [Bazzite](../linux/bazzite.md) |
| [samedayhurt/bc250-buddy](https://github.com/samedayhurt/bc250-buddy) | Scripted Bazzite setup for BC-250 Steam Machines. | September 2026 | [Bazzite](../linux/bazzite.md) |
| [bglopez/bazzite-bc250-stealth-ultra](https://github.com/bglopez/bazzite-bc250-stealth-ultra) | Bazzite Deck image with the governor and automatic 40 CU unlock. README says the latest build still needs hardware validation. | November 2026 | [Bazzite](../linux/bazzite.md) |
| [TesseractCat/bc250-nixos](https://github.com/TesseractCat/bc250-nixos) | NixOS module with the governor, zswap and ACPI overrides. | October 2026 | [Distributions](../linux/distributions.md) |
| [tmghd272/bc250-batocera-tools](https://github.com/tmghd272/bc250-batocera-tools) | Scripts for running a BC-250 on Batocera. | August 2026 | [Distributions](../linux/distributions.md) |
| [hojnikb/moraine](https://github.com/hojnikb/moraine) | Alpine-based inference distribution for the BC-250. | December 2026 | [Alpine](../linux/alpine.md) |

## Mesa and driver patches

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [DryhoppedIPA/bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) | Kernel and Mesa/RADV patches so the GPU uses its compute queues. The author reports gains in a Cyberpunk 2077 benchmark (their numbers, not verified here). | August 2026 | [RADV](../drivers/radv.md) |
| [lonewolf0622/Mesh-Shaders-for-Rdna-1-](https://github.com/lonewolf0622/Mesh-Shaders-for-Rdna-1-) | DirectMesh: adds VK_EXT_mesh_shader support to RADV for the BC-250 and some RDNA 1 GPUs, enabled per game. | November 2026 | [RADV](../drivers/radv.md) |
| [simpmix/bc250-encoding-decoding-fix](https://github.com/simpmix/bc250-encoding-decoding-fix) | Custom VA-API driver that does H.264 and HEVC video work with Vulkan compute. | December 2026 | [RADV](../drivers/radv.md) |
| [alexcid123/bc250-512mb-dynamic-vram-patch](https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch) | amdgpu kernel patch that makes a 512 MiB dynamic UMA size work under Gamescope. Shared as an RFC for testing. | December 2026 | [VRAM](../bios/vram.md) |

## Emulation

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [MastaG/bc250-emulators](https://github.com/MastaG/bc250-emulators) | Pacman repository of emulator packages built for the BC-250 on CachyOS and Arch. Packaging only, no games or firmware. | December 2026 | [Compatibility](../gaming/compatibility.md) |

## Local AI, LLM and ROCm

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [Trecto34/PreonStar](https://github.com/Trecto34/PreonStar) | Inference engine in plain C with Vulkan that runs a 35B mixture-of-experts model on the board. | December 2026 |  |
| [4claps/bc250-llama-cluster](https://github.com/4claps/bc250-llama-cluster) | Ansible automation for a two-node Fedora llama.cpp Vulkan/RPC cluster. README warns that stock boards are not ready for sustained inference. | September 2026 |  |
| [atostivint/bc250-ansible](https://github.com/atostivint/bc250-ansible) | Ansible role that turns the board into a local inference node for LLM, vision, OCR and embeddings on Bazzite. | December 2026 |  |
| [setnev/bc250](https://github.com/setnev/bc250) | Build log of a BC-250 inference server with benchmarks (single board, short tests). | October 2026 |  |
| [akandr/bc250-rocm](https://github.com/akandr/bc250-rocm) | Makes ROCm work on Fedora with ROCm 7.1.1 and measures the result, with an investigation write-up. | December 2026 | [Environment](../drivers/environment.md) |
| [GabriWar/bc250-rocm-working](https://github.com/GabriWar/bc250-rocm-working) | Stable Diffusion with ComfyUI on ROCm, with kernel patches and a companion unlock repo. | August 2026 | [Environment](../drivers/environment.md) |

## Windows

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [D-Ogi/amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm) | Open WDDM driver stack for AMD GPUs on Windows 11, first developed on the BC-250. | December 2026 |  |
| [DanielLimaFN/BC250_Windown_Driver](https://github.com/DanielLimaFN/BC250_Windown_Driver) | Native Windows driver and reverse-engineering lab suite for bring-up of the BC-250 APU. README is in Portuguese. | November 2026 |  |
| [Keshas-dev/AMD-BC-250-Windows-Driver](https://github.com/Keshas-dev/AMD-BC-250-Windows-Driver) | Windows 11 driver work with SMU mailbox access and a Vulkan ICD. Marked as paused by its author. | October 2026 |  |

## Other guides

| Project | What it does | Last active | In these docs |
|---|---|---|---|
| [katzzero/bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide) | Unofficial community guide for the board. | December 2026 |  |
| [kalpakprod/awesome-bc250](https://github.com/kalpakprod/awesome-bc250) | Curated newcomer handbook covering buying, assembly, power, cooling, OS choice and cases. | October 2026 |  |
