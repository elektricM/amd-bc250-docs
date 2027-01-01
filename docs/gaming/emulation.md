---
title: Emulation
description: "Emulators on the AMD BC-250: measured frame rates for PS1, PS2, PS3, PS4, PS5, PSP, Switch, Switch 2, Wii U and Xbox 360 games."
hide:
  - toc
---

# Emulation

Use only games, keys and firmware from your own consoles.

<!-- measured:emulation -->

Nobody has published numbers for GameCube, Wii, Nintendo 3DS, PS Vita or the first Xbox on this board yet.

## If a game is slow

- Look at the GPU clock first, for example with MangoHud. Owners report that it can [stay at 1000 MHz](https://github.com/mkukuruza/awesome-bc250/blob/main/docs/en/15-emulation.md) in an emulator. Raise the minimum clock in the [governor](../system/governor.md) while you play.
- Switch, PS3 and Wii U emulation mostly waits for the CPU. The [8 core unlock](../system/8core-unlock.md) and a higher CPU clock help more than a lower resolution.

For PS5 games, see [PS5 Games](ps5-games.md) and [PS5 Advanced Settings](ps5-advanced.md).
