---
description: "New to the AMD BC-250? Start here. What the board is, what to buy, and the step by step path from BIOS flash to Linux install and gaming."
---

# New to the BC-250? Start here

This page is for people who have heard about the AMD BC-250 (or just bought one) and want the shortest path from a bare board to a working Linux gaming or desktop machine. No prior knowledge of the board is assumed.

## What is the BC-250?

The BC-250 is a small motherboard built around a cut-down PlayStation 5 APU, originally sold for cryptocurrency mining. It comes with a heatsink but without a case, a power supply or a fan. With a modded BIOS and Linux it works as a gaming and desktop PC. PS5 games run only through experimental community projects (see [PS5 games](../gaming/ps5-games.md)), and these docs do not cover Windows.

For the full background, read the [Introduction](introduction.md).

## Words you will see

- **BIOS:** the small program stored on the board that runs before any operating system. You replace it with a modified one in step 1 so the board exposes more settings.
- **Linux distribution (distro):** a ready-made version of Linux, like Fedora or Bazzite. You install one to use as the operating system, the way other computers use Windows.
- **Terminal:** a window where you type text commands. Guides on this site tell you when to use it and what each command does. Every unfamiliar term is explained in the [Glossary](../reference/glossary.md).
- **Kernel, driver, Mesa:** the core of Linux, the software that talks to hardware, and the graphics driver collection. The guides tell you which versions to use.

## Step 0: Shopping checklist

Get these before the board arrives. Exact requirements are kept on the linked pages so they stay in one place.

- [ ] **The board:** prices and what to check are on [Buying a Board](../hardware/buying.md).
- [ ] **Power supply:** see [Power Requirements](../hardware/power.md) and the [models people use](../hardware/power-supplies.md).
- [ ] **Cooling and fans:** see [Cooling Solutions](../hardware/cooling.md).
- [ ] **Case or mounting:** see [Cases & Enclosures](../community/cases.md).
- [ ] **Display adapter and Wi-Fi:** see [Accessories](../hardware/accessories.md).
- [ ] **Everything else** (monitor, keyboard, USB installer stick, storage, network): see the "Before You Order" section in [Prerequisites](prerequisites.md#before-you-order).

## The path

Follow these in order.

1. **Flash the modded BIOS.** Flashing rewrites the firmware on the board, so follow the guide exactly, and read the recovery page before you start. This unlocks adjustable VRAM and the hidden chipset settings. Read the [BIOS Flashing Guide](../bios/flashing.md). If something goes wrong, use [Recovery](../bios/recovery.md).
2. **Choose an operating system.** The [Distribution Guide](../linux/distributions.md) compares the options. The beginner-oriented picks there are [Fedora](../linux/fedora.md) and [Bazzite](../linux/bazzite.md); [CachyOS](../linux/cachyos.md) is covered for people who want more tuning.
3. **Linux basics.** New to Linux? [Linux basics for BC-250 owners](../linux/basics.md) explains the terminal, `sudo`, nano, installing packages, kernel parameters and logs, which the other pages assume.
4. **Post-install setup.** Follow the [Post-install setup](../linux/post-install.md) page, which lists each command with where to type it, and the [Quick Start](quick-start.md) checklist for the GPU governor, drivers and kernel notes, then check [VRAM Configuration](../bios/vram.md).
5. **Play games.** See [Game Compatibility](../gaming/compatibility.md) for tested titles, Proton notes and launch options. Curious about PS5 games? See [Running PS5 games](../gaming/ps5-games.md) (experimental).

## When something goes wrong

- Black screen or no signal: [Display Issues](../troubleshooting/display.md) and [Boot Problems](../troubleshooting/boot.md).
- Unknown term: the [Glossary](../reference/glossary.md).
- Common questions: the [FAQ](../reference/faq.md).
- Still stuck: ask in the [GitHub Discussions](https://github.com/elektricM/amd-bc250-docs/discussions).

If this saved you time, a star on [GitHub](https://github.com/elektricM/amd-bc250-docs) helps other people find these docs.
