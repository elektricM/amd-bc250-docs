---
description: "Glossary of AMD BC-250 and Linux gaming terms: nomodeset, RADV, Mesa, ACO, COPR, AUR, IOMMU, CMOS, SMU, governor, CU, APU, VRAM split, SPI flash, Proton and more."
---

# Glossary

Short definitions of terms used across these docs, with a link to the page that covers each one. See also the [FAQ](faq.md).

## ACO

Mesa's shader compiler for AMD GPUs, used by the RADV driver. It compiles game shaders into code the GPU runs. See [RADV Driver](../drivers/radv.md).

## ACPI tables

Firmware-provided tables that tell the kernel what hardware the board has and how to power it. The community ACPI fix adds tables for CPU idle and frequency scaling. See [GPU Governor](../system/governor.md).

## APU

Accelerated Processing Unit: a CPU and GPU on one chip. The BC-250 uses a cut-down PlayStation 5 APU. See [Specifications](../hardware/specifications.md).

## AUR

Arch User Repository: a community package source for Arch Linux and Arch-based systems such as CachyOS. See [Arch Linux Setup](../linux/arch.md).

## BIOS

The firmware stored on a chip on the board. It starts the hardware before the operating system loads and holds the settings menu. The BC-250 needs a modded BIOS for adjustable VRAM. See [BIOS Flashing Guide](../bios/flashing.md).

## CMOS

The small memory that stores BIOS settings. Clearing it resets the BIOS to defaults and is recommended after a flash. See [BIOS Flashing Guide](../bios/flashing.md).

## COPR

Fedora's community package repositories, where some BC-250 tools such as the GPU governor are published. See [Fedora Setup](../linux/fedora.md).

## CU

Compute Unit: a block of GPU shader cores. More CUs means more GPU power. See [40 CU Unlock](../system/40cu-unlock.md).

## GDDR6

The graphics memory type used on the board, shared between the CPU and GPU. See [Specifications](../hardware/specifications.md).

## Governor

Software that sets the GPU clock speed and voltage based on load. The BC-250 needs a community governor for proper performance. See [GPU Governor](../system/governor.md).

## GRUB

The bootloader used by many Linux distributions. Kernel parameters such as `nomodeset` are set in its configuration. See [Boot Problems](../troubleshooting/boot.md).

## IOMMU

Hardware that isolates device memory access, used for virtualization and device passthrough. On the BC-250 it can cause boot or display problems with some setups. See [Display Issues](../troubleshooting/display.md#iommu-related-display-issues).

## Kernel

The core of the operating system. It talks to the hardware and loads drivers. Not every kernel version works on the BC-250. See [Recommended kernels](../linux/kernel.md#recommended-kernels).

## Linux distribution

A complete, ready-to-install version of Linux, such as Fedora, Bazzite or CachyOS. See the [Distribution Guide](../linux/distributions.md).

## Mesa

The open source graphics driver stack on Linux. The BC-250 needs a recent Mesa version. See [Mesa Installation](../linux/mesa.md).

## nomodeset

A kernel parameter that disables kernel mode setting, so the system boots with basic graphics. It is commonly used to get through the installer when the screen stays black. See [Boot Problems](../troubleshooting/boot.md).

## Proton

Valve's compatibility layer that runs Windows games on Linux through Steam. Proton-GE is a community build. See [Game Compatibility](../gaming/compatibility.md#proton-compatibility).

## RADV

The open source Vulkan driver for AMD GPUs, part of Mesa. It is the driver used for gaming on the BC-250. See [RADV Driver](../drivers/radv.md).

## SMU

System Management Unit: the chip firmware that controls GPU clocks and power. The recommended governor talks to it directly. See [GPU Governor](../system/governor.md).

## SPI flash

The small chip that holds the BIOS. Flashing the BIOS means rewriting it, and a clip programmer can recover a bad flash. See [BIOS Flashing Guide](../bios/flashing.md) and [Recovery](../bios/recovery.md).

## sudo

A command prefix that runs the command as the administrator. It asks for your password, and nothing is shown on screen while you type it. See [Post-install setup](../linux/post-install.md#before-you-start).

## Terminal

A window where you type text commands. Look for an application called Terminal or Konsole in your application menu. See [Post-install setup](../linux/post-install.md#before-you-start).

## UMA and VRAM split

Unified Memory Architecture: the CPU and GPU share one memory pool. The VRAM split is how much of that pool is reserved for the GPU. See [VRAM Configuration](../bios/vram.md).

## Vulkan

The graphics API most Linux games use through Proton. RADV is the Vulkan driver. See [RADV Driver](../drivers/radv.md).
