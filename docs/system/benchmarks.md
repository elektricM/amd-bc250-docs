---
title: Benchmarks & Power Draw
description: "AMD BC-250 benchmark scores (Superposition, FurMark, Geekbench 6, 7-Zip, vkpeak), what 40 compute units and 8 cores bring, and measured power draw."
---

# Benchmarks & Power Draw

Game results are on [Frame Rates](../gaming/frame-rates.md), language models on [Local AI](local-ai.md).

## Scores

<!-- measured:benchmarks -->

## What the unlocks bring

Both runs of a row come from the same source and share the settings in "Same in both".

### 24 to 40 compute units

<!-- measured:comparisons:compute units -->

Left out because more than the compute units changed: Tom's Hardware's Cyberpunk 2077, Forza Horizon 6 and CachyOS Superposition results. How to unlock them: [40 CU Unlock](40cu-unlock.md).

### 6 to 8 CPU cores

<!-- measured:comparisons:CPU cores -->

The two sources for Cyberpunk 2077 differ: 5 to 14% at 1080p, nothing to 3% at 1440p. How to unlock them: [8 Core CPU Unlock](8core-unlock.md).

### GPU clock

<!-- measured:comparisons:GPU clock -->

### CPU clock

<!-- measured:comparisons:CPU clock -->

### mitigations=off

<!-- measured:comparisons:mitigations=off -->

### Async compute patch

<!-- measured:comparisons:async compute patch -->

The [patch](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) changes the kernel and Mesa.

### Bazzite, CachyOS and Windows

<!-- measured:comparisons:system -->

## Power draw

Readings at the wall include the losses of the power supply. Readings of the chip's own sensor leave out the rest of the board. Do not compare one with the other.

### At the wall

<!-- measured:power:wall -->

The idle values differ a lot, from 33 W to 82 W: power supply, governor settings and clocks were not the same.

### Chip sensor

<!-- measured:power:sensor -->

### Where it was measured is not stated

<!-- measured:power:not stated -->

To choose a power supply, see [Power Requirements](../hardware/power.md).

## Add a result

Add one entry to a file in [`docs/measurements`](https://github.com/elektricM/amd-bc250-docs/tree/main/docs/measurements). [How to](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md#add-a-measurement).
