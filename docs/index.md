---
description: "AMD BC-250 documentation: setup guides for the PS5-derived APU board on Linux. BIOS flashing, Fedora, Bazzite and CachyOS install, cooling, power, troubleshooting and game compatibility."
---

# AMD BC250 Documentation

!!! tip "New to the BC-250?"
    Read **[New to the BC-250? Start here](getting-started/start-here.md)** for a shopping checklist and the step by step path from BIOS flash to gaming. Questions? See the [FAQ](reference/faq.md).

Documentation for the **AMD BC250** board — an ex-mining board featuring a cut-down PlayStation 5 APU.

## What is the BC250?

The AMD BC250 is a compact motherboard built around AMD's "Cyan Skillfish" APU, originally designed for cryptocurrency mining. The community has transformed this hardware into a capable Linux gaming and desktop system, and more recently into a low-cost home AI server (Ollama + Vulkan inference up to 35B MoE models, see [akandr/bc250](https://github.com/akandr/bc250) for that use case).

### Key Specifications

- **CPU:** 6x AMD Zen 2 cores @ ~3.5GHz
- **GPU:** 24 RDNA2 Compute Units (1536 shaders)
- **Memory:** 16GB GDDR6 shared memory
- **TDP:** 220W (33 to 82 W at idle, up to about 235 W in games; see [power](hardware/power.md#measured-power-consumption))
- **OS Support:** Linux only

!!! warning "Important"
    These docs cover Linux only. Windows is not supported here.

## Quick Links

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } __Getting Started__

    ---

    New to BC250? Start here for board introduction, prerequisites, and quick setup guide.

    [:octicons-arrow-right-24: Get Started](getting-started/introduction.md)

-   :fontawesome-solid-microchip:{ .lg .middle } __Hardware__

    ---

    Detailed hardware specifications, power requirements, cooling solutions, and pinouts.

    [:octicons-arrow-right-24: Hardware Guide](hardware/specifications.md) · [:octicons-arrow-right-24: Power supplies](hardware/power-supplies.md) · [:octicons-arrow-right-24: Coolers](hardware/cooler-data.md) · [:octicons-arrow-right-24: Accessories](hardware/accessories.md)

-   :material-linux:{ .lg .middle } __Linux Setup__

    ---

    Distribution guides, kernel configuration, Mesa installation for Fedora, Bazzite, Arch, Alpine, and more.

    [:octicons-arrow-right-24: Linux Setup](linux/distributions.md)

-   :material-flash:{ .lg .middle } __BIOS & Firmware__

    ---

    BIOS flashing procedures, VRAM configuration, overclocking, and recovery.

    [:octicons-arrow-right-24: BIOS Guide](bios/flashing.md)

-   :material-gamepad-variant:{ .lg .middle } __Gaming & Performance__

    ---

    Game compatibility database, performance tips, benchmarks, FSR setup, and experimental PS5 game emulation.

    [:octicons-arrow-right-24: Gaming Guide](gaming/compatibility.md) · [:octicons-arrow-right-24: Frame rates](gaming/frame-rates.md) · [:octicons-arrow-right-24: PS5 games](gaming/ps5-games.md)

-   :material-wrench:{ .lg .middle } __Troubleshooting__

    ---

    Common issues and solutions for display, boot, performance, and stability problems.

    [:octicons-arrow-right-24: Troubleshooting](troubleshooting/display.md)

</div>

## Critical Requirements

Before you begin, be aware of these essential requirements:

!!! danger "Kernel Version"
    **AVOID Linux kernel 6.15.0-6.15.6 and 6.17.8-6.17.10** - Known to cause GPU driver failures. The minimum kernel is 6.12; use the newest stable 7.3.x or the latest 6.18.x LTS (6.18.20 or newer). Never pin a point release. See [recommended kernels](linux/kernel.md#recommended-kernels).

!!! warning "Mesa Version"
    **Mesa 25.1.0 minimum** (first release with BC-250 support), current stable from your distro (25.3 or newer) recommended. See [Mesa version requirements](linux/mesa.md#version-requirements).

!!! info "BIOS Configuration"
    **P3.00 BIOS** with **512MB dynamic VRAM allocation** is the recommended configuration for most use cases.

!!! tip "Installation Boot Parameter"
    Use `nomodeset` as a kernel boot parameter during OS installation. Remove after drivers are installed.

## Recommended Linux Distributions

Based on extensive community testing:

1. **Fedora 44** - Most tested, beginner-friendly, Mesa 26.3 in repos (Fedora 42 and 43 are end of life)
2. **Bazzite** - Gaming-focused, works out-of-box
3. **CachyOS** - Best performance for advanced users
4. **Arch Linux** - Maximum control and flexibility
5. **Debian/PikaOS** - Stable with low power consumption

## Community

This documentation is built from the collective knowledge of the BC250 community, combining:

- **Active Discord community** sharing real-world testing and troubleshooting
- **Multiple distribution-specific setup guides**

### Get Involved

This is a community project and it gets better every time someone shows up with a fix, a benchmark, a build photo or a question that pushes a section to be clearer. A few low-effort things that help a lot:

<div class="grid cards" markdown>

-   :material-star:{ .lg .middle } __Star the repo__

    ---

    If this saved you a few hours of digging through Discord, a star helps other people find it too.

    [:octicons-arrow-right-24: GitHub](https://github.com/elektricM/amd-bc250-docs)

-   :material-forum:{ .lg .middle } __Join the Discussions__

    ---

    Got a working cooling setup, a benchmark, a weird issue, or a question that doesn't quite fit an issue? Drop it in Discussions. It is much easier to find later than Discord scrollback.

    [:octicons-arrow-right-24: Discussions](https://github.com/elektricM/amd-bc250-docs/discussions)

-   :material-source-pull:{ .lg .middle } __Open a PR__

    ---

    Found a typo, a broken command, a missing distro guide, or a hardware quirk that should be documented? PRs welcome, even tiny ones.

    [:octicons-arrow-right-24: Contribute](https://github.com/elektricM/amd-bc250-docs/pulls)

-   :material-bug:{ .lg .middle } __Report an issue__

    ---

    Something in the docs is wrong, outdated, or actively misleading? File an issue and it gets fixed.

    [:octicons-arrow-right-24: Issues](https://github.com/elektricM/amd-bc250-docs/issues)

</div>

## Quick Start Checklist

For those eager to get started, here's a minimal checklist:

- [ ] Verify you have proper cooling (high static pressure fan recommended)
- [ ] Ensure 300W+ 12V power supply with 8-pin PCIe connector
- [ ] Download Linux distribution ISO (Fedora 44 or Bazzite recommended for beginners)
- [ ] Flash BIOS to P3.00 with 512MB dynamic VRAM allocation
- [ ] Install Linux with `nomodeset` boot parameter
- [ ] Install a current Mesa (25.3 or newer recommended, 25.1.0 minimum) and RADV driver
- [ ] Install GPU governor for optimal performance
- [ ] Remove `nomodeset` from boot parameters

For detailed step-by-step instructions, see the [Quick Start Guide](getting-started/quick-start.md).
