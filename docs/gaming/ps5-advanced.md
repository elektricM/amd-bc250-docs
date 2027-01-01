---
description: "Advanced KytyPS5-Native settings on the BC-250: PRT net, upscaler environment variables, headless streaming and kernel notes."
---

# PS5 emulation advanced settings

This page collects settings for KytyPS5-Native on the BC-250 that are easy to miss. It is experimental and version-dependent: environment variable names and defaults come from the HelixSR fork and may change. The project's own documentation is authoritative. Keep a second working boot entry.

!!! warning "Community notes, not a supported configuration"
    These settings were used during BC-250 testing. They are not required for every title and may not apply to your build.

## Native GPU path and the PRT net

KytyPS5-Native runs the title's GPU work through KFD on the BC-250. The native backend can install a page-table **PRT net** so reads from unmapped GPU addresses return zero and writes are dropped instead of faulting. On this board a GPU page fault is more than a broken frame: it can halt the ring, and the recovery attempt can take the whole board down.

- `KYTY_NATIVE_GPU_PRT_NET` selects the coverage: `2` (or `all`, the default) covers the low window and the PS5 extended window, `1` (or `ps5`) covers only the extended window, and `0` disables the net.
- Installing the net needs kernel support for `AMDGPU_VM_EXPLICIT_SYNC` on GEM_VA. The patched BC-250 kernels from [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) accept this flag; some other kernels reject it. In that case the emulator logs `GemBacking: no PRT net ... page-table updates sync implicitly` and leaves the net off.
- A HelixSR fork build that includes the unsync opt-in patch can install the net anyway with `KYTY_NATIVE_GPU_PRT_NET_UNSYNC=1`. This is an opt-in trade-off, not a default. The net is still refused when KFD userptr external ranges are in use. The behavior and these variables are defined in the fork's [gemBacking.h](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/src/graphics/native_gpu/gemBacking.h).

## Upscaler environment variables

The BC-250 HelixSR fork contains the native upscaler and frame generation work. The CMake option that builds it (`KYTY_NATIVE_UPSCALER`) is **OFF by default**. If you compile the fork yourself, enable it in your build and use Clang; building the upscaler with GCC has failed. The fork's release builds are the easiest route.

The launcher normally sets these for you, but they can be set by hand:

| Variable | Values | Purpose |
| --- | --- | --- |
| `KYTY_UPSCALER` | `game`, `hlx_fsr4`, `hlx_dlss_e`, `hlx_fsr4_full`, `auto` | Which upscaler to use. `game` keeps the title's own rendering path. |
| `KYTY_UPSCALE_PRESET` | `dynamic`, `dlaa`, `ultra_quality`, `quality`, `balanced`, `performance`, `ultra_performance` | HLX quality preset. |
| `KYTY_UPSCALE_OUTPUT` | `1080`, `1440`, `1800` | HLX output height. Other values, including 2160/native, leave the default. |
| `KYTY_UPSCALER_PROFILE` | Path to a JSON profile file | Explicit profile selection. |

Without `KYTY_UPSCALER_PROFILE`, only a title with a built-in profile gets one; profile files in the profile directory are not selected automatically. If you generated a profile for a title, pass its file with `KYTY_UPSCALER_PROFILE`. The variables are read in the fork's [nativeUpscaler.cpp](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/src/graphics/native_gpu/nativeUpscaler.cpp); the build option is in [CMakeLists.txt](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/CMakeLists.txt).

### MAKO

MAKO ([eugeniosegala/MAKO](https://github.com/eugeniosegala/MAKO)) is a separate Vulkan layer, descended from lsfg-vk. It does spatial scaling and frame generation inside the game's own swapchain and is not one of the `KYTY_UPSCALER` values. Its own frame generation and scaler need no Lossless Scaling files.

- Since 0.2.0 the HelixSR fork also offers MAKO's own frame generation in games on its PSSR route. The model (CC BY-NC 4.0) is downloaded only after you accept its license.
- The HelixSR fork's two **Lossless Scaling** frame-generation modes (Fixed 2×, Adaptive 60 FPS) use the MAKO presentation layer and need a compatible `Lossless.dll` from your own Lossless Scaling installation (`--setup-lossless "/path/to/Lossless.dll"`). See the fork's [GRAPHICS.md](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-/blob/main/docs/GRAPHICS.md).
- On a BC-250 (RADV GFX1013), MAKO Renderer v5.8.0 installed user-locally: the standalone **Scaler 1.50×** upscaled 500×500 to 750×750 on `vkcube`, and frame generation ran at 2× and 3× on `vkcube` (0.5 GiB VRAM at 956×1052). Those are standalone-layer runs, not a Kyty launch route.

## Headless streaming

The emulator still needs an X11 or Xwayland display. A headless compositor such as sway works when Xwayland is enabled. On a headless BC-250 running Sunshine:

- Use a wlroots capture backend (`capture=wlr`) and the software encoder. The board has no usable VCN hardware video encoder.
- Set `system_tray = false`. With the system tray enabled on a headless host, a Qt/D-Bus wait can block the RTSP handler and the client times out during the handshake.
- Use a persistent null audio sink and make it the default before starting the game. Sunshine may select its own virtual sink as the default when a session starts, so a title that follows the default output can be silent in the stream. Check the default sink again after each new session.
- Slow software-encoding hosts can take longer than Moonlight's 15-second RTSP receive timeout. Keeping session startup short is part of avoiding connection failures; the timeout is hard-coded in `moonlight-common-c`.

These notes come from a headless BC-250 test setup using sway on a wlroots capture backend and Sunshine; check the current project documentation before copying settings.

## Kernel notes

- In BC-250 testing with PS5 emulation, a GPU page fault with `amdgpu.sched_policy=2` (MES) wedged the whole board, while the KIQ path (`amdgpu.sched_policy=1`) survived with a ring timeout. This is a debugging trade-off, not a general fix; test it on your kernel and keep a recovery boot entry.
- `amdgpu.bc250_huge_fault=1` is an experimental option in some BC-250 kernel trees. It was seen to reduce frame rate in a PS5 emulation test; do not treat it as a default tuning step.

Source: local BC-250 testing with KytyPS5-Native. Treat these as reports, not guarantees.
