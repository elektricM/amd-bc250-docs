---
description: "AMD BC-250 FAQ. Is it worth buying, can it run Windows, which Linux distro to pick, why the screen is black, how much VRAM it has, local AI and LLMs, and whether it can run PS5 games or GTA 6."
---

# BC-250 FAQ

Short answers to the questions beginners ask most. Each answer links to the page with the details. New here? Start with [New to the BC-250? Start here](../getting-started/start-here.md).

## Is the BC-250 worth buying?

It depends on what you want from it. It is a cheap way to get a Linux gaming or desktop machine with a capable GPU, but you must supply the power supply, cooling, case and display adapters yourself, and you need to flash a modded BIOS. Read the [Introduction](../getting-started/introduction.md) for who the board suits and who it does not, then the [Prerequisites](../getting-started/prerequisites.md#before-you-order) checklist before ordering.

## Can the BC-250 run Windows?

These docs cover Linux only. Windows is not supported here. Use Linux; the [Distribution Guide](../linux/distributions.md) lists the tested options.

## What OS should I pick?

Pick a distribution from the [Distribution Guide](../linux/distributions.md). The guide marks [Fedora](../linux/fedora.md) as the most recommended for beginners and [Bazzite](../linux/bazzite.md) as best for gaming. [CachyOS](../linux/cachyos.md) is covered for people who want maximum performance and are comfortable tuning.

## Why do I get a black screen or no signal?

This is the most common first-boot problem. Typical causes are a missing or old GPU driver, a bad kernel version, or a display adapter that does not work with the board. The installer usually needs `nomodeset` (see the [Glossary](glossary.md#nomodeset)). Follow [Display Issues](../troubleshooting/display.md) and [Boot Problems](../troubleshooting/boot.md), and check the [Display Connectors](../hardware/display.md) page for adapter advice.

## How much VRAM does the BC-250 have?

The board has a single pool of shared GDDR6 memory (see [Specifications](../hardware/specifications.md)). With the modded BIOS you choose how it is split between the GPU and the system. See [VRAM Configuration](../bios/vram.md) for how to change the split and what works best, and [UMA](glossary.md#uma-and-vram-split) in the glossary.

## Can the BC-250 run local AI and LLMs?

Community members run local models on it with Ollama and Vulkan. The [home page](../index.md) points to the [akandr/bc250](https://github.com/akandr/bc250) project for that use case. This site focuses on the Linux, driver and BIOS setup that any such workload depends on, starting with [Quick Start](../getting-started/quick-start.md) and [RADV Driver](../drivers/radv.md).

## Can the BC-250 run PS5 games?

Community projects say yes, experimentally. KytyPS5-Native and a BC-250 fork of it run some PS5 games on the BC-250 under Linux, but they need a patched kernel and system changes, and this site has not tested them. Only use game files you legally obtained. See [Running PS5 games on the BC-250](../gaming/ps5-games.md).

## Can the BC-250 run GTA 6?

Not officially: GTA VI came out on 19 November 2026 for PlayStation 5 and Xbox Series X|S, and Rockstar and Take-Two have not announced a PC version, according to [PCGamesN](https://www.pcgamesn.com/gta-6-release-date).

Unofficially, yes, experimentally: the PS5 version runs in the community KytyPS5-Native project on the BC-250. As of mid-December 2026 testers reach gameplay and report multi-hour sessions, but crashes are still being fixed, and a GPU reset can hang the board. It needs a patched kernel and your own legally obtained copy of the game. This site has not tested it. Details and current status: [GTA VI on the BC-250](../gaming/ps5-games.md#gta-vi).

## I am new to Linux. Where do I learn the basics?

[Linux basics for BC-250 owners](../linux/basics.md) covers opening a terminal, `sudo`, editing files with nano, installing packages and setting kernel parameters on each distribution, reading logs, and rolling back a kernel.

## Where do I ask for help?

Check [Troubleshooting](../troubleshooting/boot.md) and the [Glossary](glossary.md) first, then ask in the [GitHub Discussions](https://github.com/elektricM/amd-bc250-docs/discussions).
