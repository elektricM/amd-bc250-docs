# RADV Driver Guide for BC-250

RADV is the open-source Vulkan driver in Mesa and the only graphics driver for the BC-250 on Linux. These docs cover Linux only. Games use it directly through Vulkan (Steam/Proton uses it through DXVK), and OpenGL apps use Mesa's radeonsi driver or, optionally, Zink (OpenGL on top of Vulkan).

AMDVLK and AMD's proprietary driver do not support this GPU. AMD's ROCm does not either as shipped, but works with patches (see [Local AI](../system/local-ai.md)).

## The GPU as Linux sees it

- **Codename:** Cyan Skillfish, architecture GFX1013 (RDNA 1.5)
- **Compute units:** 24 (a 40 CU unlock exists, see [40 CU unlock](../system/40cu-unlock.md))
- **Memory:** 512 MB BIOS split plus dynamic GTT of up to about 14.4 GiB shared with the CPU, see [VRAM](../bios/vram.md#raising-the-dynamic-vram-limit)
- **Vulkan name:** `AMD Radeon Graphics (RADV GFX1013)`

## Mesa version and installation

BC-250 support arrived in Mesa 25.1.0, and some newer releases have their own problems. See [Mesa version requirements](../linux/mesa.md#version-requirements) for what to install and [Mesa installation by distribution](../linux/mesa.md#installation-by-distribution) for the commands. On Debian 13 use [trixie-backports](../linux/mesa.md#debian-13-trixie).

## Check that RADV is active

Run these in a terminal (`vulkaninfo` is in the `vulkan-tools` package, `glxinfo` in `mesa-utils`, or `mesa-demos` on Fedora; install commands per distribution: [Mesa](../linux/mesa.md#checking-mesa-version)):

```bash
vulkaninfo | grep -E "driverName|deviceName"
# driverName = radv
# deviceName = AMD Radeon Graphics (RADV GFX1013)

glxinfo | grep "OpenGL renderer"
# AMD Radeon Graphics (radv gfx1013 ...), NOT llvmpipe
```

If you see `llvmpipe` (CPU software rendering) or no device, go to [Troubleshooting](#troubleshooting).

## Tuning

Variables such as `RADV_DEBUG=nohiz`, Zink, the drirc unified heap setting and the Vulkan ICD path, and how to set them per game or system-wide, are on the [Environment Variables](environment.md) page. On a current Mesa you do not need to set anything until a game shows a problem.

## Known Issues with RADV on BC-250

### Visual Artifacts and Glitches

Texture corruption, flickering, black textures or black squares. In order:

1. Update Mesa (see above). Many artifacts were fixed upstream.
2. Add `RADV_DEBUG=nohiz` to the game's Steam launch options (disables the hierarchical Z buffer): `RADV_DEBUG=nohiz %command%`
3. Enable the unified heap in drirc, see [environment variables](environment.md#radv_enable_unified_heap_on_apu).
4. Try a [recommended kernel](../linux/kernel.md#recommended-kernels).

### Compute Queue

The BC-250 compute-only queue is broken (crashes at launch, hangs in compute shaders). Mesa 25.1 and newer disable it automatically for this board, so no variable is needed, see [environment variables](environment.md#radv_debugnocompute).

### Limited VRAM Visibility in Vulkan

Vulkan may report less memory than the BIOS split (about 10 GB of a 12 GB GPU split, for example). ROCm sees the full amount. Raising the TTM limits lets the GPU use more system memory, see [Raising the dynamic VRAM limit](../bios/vram.md#raising-the-dynamic-vram-limit).

### No Video Encode/Decode Acceleration

VA-API does not work: `vainfo` fails with `vaInitialize failed with error code -1`. The video block (VCN) firmware is blocked by Sony and this is unlikely to change. Use software decoding (mpv and VLC fall back automatically) and the x264 software encoder in OBS.

### Ray Tracing

The BC-250 has RDNA 1.5 ray tracing hardware, which is slow. Turn ray tracing off in demanding games, or use a lower resolution.

## Local AI

The Vulkan backend of llama.cpp runs on RADV and is the supported way to run LLMs on this board. Setup, speeds and the `GGML_VK_FORCE_MAX_ALLOCATION_SIZE` variable are covered in [Local AI](../system/local-ai.md) and [environment variables](environment.md#ggml_vk_force_max_allocation_size). To free about 800 MB of RAM for a model, run the board without a desktop (reversible):

```bash
sudo systemctl set-default multi-user.target && sudo reboot
# later, to get the desktop back:
sudo systemctl set-default graphical.target && sudo reboot
```

## Troubleshooting

### RADV Not Being Used (llvmpipe)

`vulkaninfo | grep deviceName` shows `llvmpipe`. Mesa's Vulkan driver is missing or the kernel driver did not load.

1. Check the Mesa version: `glxinfo | grep "OpenGL version"`
2. Install the RADV package: `sudo dnf install mesa-vulkan-drivers` (Fedora), `sudo pacman -S vulkan-radeon` (Arch), `sudo apt install mesa-vulkan-drivers` (Debian, Ubuntu)
3. Check the kernel module: `lsmod | grep amdgpu`. If nothing prints, the GPU driver did not load; reboot once, and if it persists check the kernel version ([Kernel](../linux/kernel.md#recommended-kernels))
4. Look for errors: `sudo dmesg | grep -i amdgpu` (how to read logs: [Linux basics](../linux/basics.md#read-logs))
5. After installing or changing packages, reboot and run the check at the top of this page again

More in [Mesa troubleshooting](../linux/mesa.md#troubleshooting).

### Vulkan Initialization Fails

`vulkaninfo` prints `Failed to create Vulkan instance` or `No drivers found`: the Vulkan driver description files are missing.

```bash
ls /usr/share/vulkan/icd.d/         # should contain radeon_icd.x86_64.json

# Reinstall the driver
sudo dnf reinstall mesa-vulkan-drivers  # Fedora
sudo pacman -S vulkan-radeon            # Arch
```

If the file exists but is still not found, set `VK_ICD_FILENAMES`, see [environment variables](environment.md#vk_icd_filenames).

### Games Crash on Shader Compilation

The game crashes while loading, "Compiling shaders" freezes, or Steam shader pre-caching fails. Clear the caches and retry:

```bash
rm -rf ~/.cache/mesa_shader_cache
rm -rf ~/.local/share/Steam/steamapps/shadercache
```

To test without the cache, set `MESA_SHADER_CACHE_DISABLE=1` (Steam launch options: `MESA_SHADER_CACHE_DISABLE=1 %command%`). If that fixes the crash, remove the variable again and let the game rebuild its cache.

### Poor Performance Despite RADV Working

Low FPS, low GPU use in `nvtop`, or the GPU clock stuck at 1500 MHz usually means the GPU governor is not running.

```bash
cat /sys/class/drm/card0/device/pp_dpm_sclk   # * marks the current clock
systemctl status cyan-skillfish-governor-smu
```

If the clock is stuck and the service is not running, set up the governor: [GPU Governor Setup](../system/governor.md).

## See also

[Linux distributions](../linux/distributions.md), [GPU Governor Setup](../system/governor.md), [Gaming](../gaming/compatibility.md)
