---
description: "Can the AMD BC-250 run PS5 games? Community projects (KytyPS5-Native) run PS5 games natively on the BC-250 under Linux. Requirements, status, getting started, and what is known about GTA 6."
---

# Running PS5 games on the BC-250

The BC-250 is built around the same kind of chip as the PS5, so people have written software that runs PS5 games on it under Linux. This page explains what exists, what it needs, and how far to trust it. It is an overview, not a full install guide: the project's own documentation is the authority and changes quickly.

For environment variables and known pitfalls, see [PS5 advanced settings](ps5-advanced.md).

!!! warning "Experimental software, not tested by this site"
    The projects below are young, change every few days, and need a patched kernel and changes to system settings. The authors of this site have not run them. Back up your data, keep a working boot entry, and expect problems.

## What it is

KytyPS5-Native is a PS5 emulator for Linux. An emulator is a program that pretends to be another machine so that software written for it can run. Normally the emulator has to translate the PS5's graphics instructions for your graphics card. The BC-250 has the PS5's own chip (GPU architecture gfx1013), so according to the original project's README the game's graphics command buffers run natively on the BC-250 without translation.

Two projects matter here:

| Project | What it is |
| --- | --- |
| [superkeka/KytyPS5-Native](https://github.com/superkeka/KytyPS5-Native) | The original native-mode project. Its README shows screenshots of Gran Turismo 7, ASTRO BOT, Stray, My First Gran Turismo and Dead Cells running on a BC-250. |
| [BC-250 HelixSR fork](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-) | A BC-250 community fork that says it integrates work from superkeka, MastaG and HelixSR. It ships ready-to-run AppImage downloads, a launcher, and a built-in system checker. |

Both repositories list the GPL-2.0 license on GitHub. [MastaG/KytyPS5-Native](https://github.com/MastaG/KytyPS5-Native) is a related repository, and [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) is the BC-250 kernel that the fork names as a source of the driver patches it needs.

## Status

- Experimental. At the time of writing (December 2026) the fork has a stable release (v0.1.5, 10 December 2026) and a preview release (v0.1.8, 13 December 2026).
- This site has not tested any of it. Everything below is what the projects say about themselves.
- Check the [fork's releases page](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/releases) for the current version before you download anything.

## What runs

Per the fork's README, its "Tested games" table lists ASTRO BOT, Demon's Souls, Ghost of Yōtei and Marvel's Wolverine. The project describes these as historical observations, not guaranteed frame rates. The original project's README shows the five games named above. Nothing else is promised. Read the fork's [compatibility guide](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/docs/COMPATIBILITY.md) before assuming a particular game works.

## Legal note

Use only game files you legally obtained, from a console you own. This site does not explain how to get game files and does not link to any. Both projects say the same thing in their READMEs.

## Requirements

Per the fork's README and INSTALLATION.md:

- An AMD BC-250 and a BC-250-capable AMDGPU/KFD kernel, which means a patched kernel. See [Kernel](../linux/kernel.md) and the [40 CU unlock](../system/40cu-unlock.md) page.
- Mesa RADV (the Vulkan driver) and an X11 or Xwayland desktop session.
- A very recent system: the package needs glibc 2.44. The project names CachyOS as its tested distribution and says other distributions are not validated.
- The validation machine used 512 MiB of VRAM (see [VRAM configuration](../bios/vram.md)), the kernel setting `ttm.pages_limit=3670016` (14 GiB of GPU-addressable memory), and 40 active compute units. The fork's validation used the CachyOS kernel `7.3.7-2.481-cachyos-bc250`.
- The project says the GPU clock governor can manage clocks and that no overclock is applied automatically. See the [governor page](../system/governor.md).

## Getting started (high level)

Follow the fork's [INSTALLATION.md](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/docs/INSTALLATION.md) for exact, current commands. In outline:

1. Make sure you already run a patched BC-250 kernel and have a second working boot entry or another way to recover (see [Boot problems](../troubleshooting/boot.md)).
2. On the fork's releases page, download the AppImage and the `SHA256SUMS` file into the same folder.
3. Open a terminal in that folder and verify the download with `sha256sum -c SHA256SUMS`. It must report OK for the AppImage. If not, delete the file and download it again.
4. Make the file runnable with `chmod +x` followed by the AppImage file name, then run it from the terminal.
5. Run the built-in checker first: the AppImage name followed by `--doctor`. It inspects your system and changes nothing.
6. If the checker reports missing settings, run the AppImage with `--prepare-system --dry-run`. This only shows what would change. Read it. Only apply it (`--prepare-system`, which needs administrator access) if you understand and accept the changes, then reboot. The project says `--prepare-system --revert` undoes the changes it made.
7. Start the launcher, add the folder that holds your own legally obtained game files, pick a game and press Play.

The project says this tool does not install a kernel, flash firmware or set an overclock.

## GTA VI

GTA VI was released on 19 November 2026 for PS5 and Xbox Series X|S. No PC version has been announced (see the [FAQ](../reference/faq.md#can-the-bc-250-run-gta-6)).

GTA VI (PS5 title ID PPSA38500, game version 01.002.001) runs in KytyPS5-Native on the BC-250, but it is not stable yet. What the projects' own issue trackers show, as of 15 December 2026:

- Testers reach gameplay on BC-250 boards. One logged a clean session of 3 h 26 min on the 13 December build ([MastaG/KytyPS5-Native#15](https://github.com/MastaG/KytyPS5-Native/issues/15)).
- On 15 December the maintainer of that repository wrote that their own 40-CU board has run the game for many hours in the densest part of the city without a stall, and that those settings are now the game's defaults in the current package (same issue). Their advice is to test with the defaults, not with your own tweaks.
- Crashes are still reported: the game stops after a graphics stall anywhere from under a minute to over half an hour in ([MastaG/KytyPS5-Native#11](https://github.com/MastaG/KytyPS5-Native/issues/11), [superkeka/KytyPS5-Native#43](https://github.com/superkeka/KytyPS5-Native/issues/43)), and there are open audio and boot issues on the [BC-250 fork](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/issues).
- On stock kernels such as Bazzite's, the developers documented a workaround for one crash ([MastaG/KytyPS5-Native#22](https://github.com/MastaG/KytyPS5-Native/issues/22)). The tested setup is the patched BC-250 kernel.

!!! danger "A GPU reset can hang the board"
    When a stall turns into a full GPU reset, the BC-250 can hang, and in one report the next boot also failed while the graphics driver was starting. The developers are working on a recovery method ([linux-cachyos-bc250#24](https://github.com/MastaG/linux-cachyos-bc250/issues/24)). Keep a second working boot entry and expect to power the board off and on.

This site has not tested GTA VI. The status changes every few days: check the issue trackers linked above for the current state.
