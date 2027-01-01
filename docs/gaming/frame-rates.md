---
title: Frame Rates
description: "Measured AMD BC-250 frame rates in more than 90 games: average and 1% low, with resolution, settings, compute units, clocks, system and source."
hide:
  - toc
---

# Frame Rates

Compare only rows with the same settings, clocks and compute units. An empty field means that the source does not say.

<!-- measured:games -->

## Reading the table

- **Board:** compute units, CPU cores, then GPU / CPU clock. A stock board has 24 CU, 6 cores and 1500 / 3500 MHz.
- **Own test:** the source shows its own measurement. **One report:** one owner's word. **Second-hand:** the source repeats somebody else, mostly from Discord.
- **Native** includes upscalers that only smooth edges (Native AA).
- **Date:** of the test, or of the source when it gives none.
- Runs of different people use different scenes, so two rows with the same settings can still differ.

The gain from more compute units, two more CPU cores and higher clocks is on [Benchmarks & Power Draw](../system/benchmarks.md#what-the-unlocks-bring). Which games start at all is on [Game Compatibility](compatibility.md).

## Add a result

Add one entry to [`docs/measurements/games.json`](https://github.com/elektricM/amd-bc250-docs/blob/main/docs/measurements/games.json). [How to](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md#add-a-measurement), or use the [issue form](https://github.com/elektricM/amd-bc250-docs/issues/new?template=tested-config.yml).
