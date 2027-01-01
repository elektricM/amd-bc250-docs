# Introduction to the AMD BC-250

The AMD BC-250 is an ex-cryptocurrency mining board featuring a cut-down PlayStation 5 APU. What started as specialized mining hardware has become a surprisingly capable budget gaming and compute platform thanks to extensive community reverse-engineering and Linux driver development.

## What is the BC-250?

The BC-250 was originally designed for cryptocurrency mining, likely Ethereum, before being repurposed and sold on the surplus market. It features:

- **CPU:** 6x Zen 2 cores running at ~3.5GHz (all 8 cores are [unlockable](../system/8core-unlock.md))
- **GPU:** 24 RDNA2 Compute Units (codename "Cyan Skillfish") (additional CUs are unlockable, up to [40](../system/40cu-unlock.md) if stable)
- **Memory:** 16GB GDDR6 shared between CPU and GPU
- **Connectivity:** 1x DisplayPort, 2x USB 3.0, 2x USB 2.0, 1x GbE Ethernet, M.2 NVMe/SATA slot
- **Power:** PCIe 8-pin connector, 220W TDP

## Key Capabilities

### Gaming Performance

With proper Linux setup, the BC-250 delivers performance comparable to:

- RX 6600 / GTX 1660 Ti range
- 1080p gaming at medium-high settings
- Ray tracing capable (though limited)
- Frame generation support via FSR

**Example Performance:**
- Cyberpunk 2077, 1080p High with FSR: 65 FPS on average on a [stock board](https://bc250.info/gaming/) with a governor
- More than 90 other games: [Frame Rates](../gaming/frame-rates.md)

### Compute & AI

- Language models with llama.cpp or Ollama (Vulkan): an 8B model writes about 32 tokens per second on a stock board, about 59 with 40 compute units at 2000 MHz. [All results](../system/local-ai.md#speed)
- Pictures: [from 27 seconds](../system/local-ai.md#pictures-and-video) for 512×512
- 10-12GB usable VRAM with the 4/6/8GB BIOS splits or the default limit; with the 512MB split it is 8.25GB by default and about 14.4 GiB with the kernel override (see [VRAM](../bios/vram.md#raising-the-dynamic-vram-limit))

### Limitations

!!!warning "Linux Only for Graphics"
    These docs cover Linux only. Windows is not supported here.

**Other limitations:**

- **No hardware video encode/decode** — VCN firmware is blocked by Sony, software decoding only
- Audio over DisplayPort needs a current kernel; older kernels play it slow or not at all (see [DisplayPort audio](../troubleshooting/audio.md))
- No built-in WiFi/Bluetooth (USB adapters work)
- Reduced floating-point throughput versus desktop Zen 2: the instruction set is complete, AVX2 included, but the 256-bit FPU datapath is halved (see [CPU specifications](../hardware/specifications.md#cpu-specifications))
- High idle power consumption ([33 to 82 W](../hardware/power.md#measured-power-consumption) at the wall, by setup)

!!!danger "Do NOT Use Smokeless_UMAF"
    Do not use Smokeless_UMAF on the BC-250 — it may cause **permanent damage** to the board.

## Why BC-250?

### The Good

**Budget Gaming:** One of the cheapest ways to build a capable 1080p gaming PC

**Active Community:** Discord server with members sharing mods, troubleshooting, and improvements

**Open Documentation:** Multiple GitHub repositories with setup guides, BIOS mods, and driver patches

**Hackable:** Modded BIOS unlocks VRAM configuration, overclocking, and other features

### The Challenges

**Requires Work:** Not plug-and-play. Expect to flash BIOS, configure Linux, and troubleshoot

**Cooling Needed:** Stock heatsink requires modification or replacement for reliable operation

**No Warranty:** Ex-mining hardware sold "as-is"

**Power Hungry:** Even at idle, draws more power than modern APUs

## Who Is This For?

The BC-250 is ideal if you:

- Want a cheap Linux gaming machine
- Enjoy tinkering and customization
- Need budget compute/AI inference
- Like unique hardware projects
- Want to learn Linux and system building

**Not recommended if:**

- You need Windows (not supported here)
- You want plug-and-play experience
- You need production-stable hardware
- You want modern power efficiency

## What's Next?

Ready to get started? Check out:

- [Quick Start Guide](quick-start.md) - Fast-track setup checklist
- [Prerequisites](prerequisites.md) - What you need to buy
- [BIOS Flashing](../bios/flashing.md) - Essential first step

## Board Versions

Most BC-250 boards are functionally identical, but you may encounter different BIOS versions (1.00, 2.00, 3.00 or 5.00). All can be flashed to the community-modded BIOS for optimal performance.

Some boards have minor heatsink variations (number of connecting tabs on fin tops), but these don't significantly affect cooling performance.

---

**Community Resources:**

- [GitHub Documentation](https://github.com/elektricM/amd-bc250-docs)
- [BIOS Repository](https://gitlab.com/TuxThePenguin0/bc250-bios/)
- Discord Server (active community, [invite](https://discord.gg/8eZfFWhczz))
