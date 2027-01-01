---
description: "AMD BC-250 game compatibility: community-tested games on Linux with Proton, FPS data, ray tracing and FSR notes, and known issues."
---

# Game Compatibility and Performance

Community-tested games with performance data and known issues for the BC-250.

Looking for PS5 games? See [Running PS5 games on the BC-250](ps5-games.md). This page covers PC games on Linux.

## Performance Overview

The BC-250 delivers solid 1080p gaming performance, comparable to an RX 6600 or GTX 1660 Ti.

**Typical Performance:**
- **1080p High Settings:** 60-100+ FPS in most titles
- **1080p Medium Settings:** 80-120+ FPS
- **1440p:** Playable in many titles with FSR
- **Ray Tracing:** Entry-level performance (30-60 FPS with compromises)

## Tested AAA Games

### Cyberpunk 2077

**Performance:**
- **1080p High + FSR:** 70-90 FPS (no RT)
- **1080p High + FSR + RT (lighting only):** 50-60 FPS
- **1080p Ultra + FSR3.1:** 100+ FPS

**Settings Recommendations:**
- Enable FSR 2.0/3.1 Quality mode
- Ray tracing: Lighting only (disable RT shadows)
- DLSS/FSR Frame Generation works well

**Known Issues:**
- Maximum power draw game (up to 235W)
- Requires good cooling

**Benchmarks:**
- Stock (2000 MHz @ 1000mV): 57.66 FPS
- OC (2230 MHz @ 1035mV on this board, voltage varies per chip): 60.82 FPS
- With `mitigations=off`: +18 FPS boost

### The Last of Us Part I

**Performance:**
- **1080p Medium-High:** 60 FPS (stable)

**Settings Recommendations:**
- Medium-High settings for 60 FPS
- FSR helps maintain frame rate

**Launch Options:**
```
WINE_HIDE_APU=1 %command%
```
Makes the game see a discrete GPU so it uses the full VRAM budget, see [WINE_HIDE_APU](../drivers/environment.md#wine_hide_apu).

**Known Issues:**
- Heat: 90-100°C during shader compilation
- Some clicking in audio reported

### Control

**Performance:**
- **1080p + RT:** 40 FPS

**Settings Recommendations:**
- Ray tracing works but demanding
- Lower RT quality for better FPS

**Notes:**
- Good RT performance for entry-level RT hardware

### Detroit: Become Human

**Performance:**
- **1080p Medium:** 60 FPS (capped)

**Settings Recommendations:**
- Medium settings for best frame latency
- Caps at 60 FPS for cinematic feel

**Notes:**
- Runs smoothly, no issues reported

### Devil May Cry 5

**Performance:**
- **1080p High:** 100 FPS

**Settings Recommendations:**
- High settings easily achievable
- Lowest frame latency (10ms) of tested games

**Notes:**
- Excellent optimization, runs great

### Company of Heroes 3

**Performance:**
- **Playable**

**Settings Recommendations:**
- Use 4GB VRAM split (512MB causes artifacts/crashes)

**Notes:**
- VRAM-sensitive game, needs adequate allocation

### Red Dead Redemption 2

**Performance:**
- **Benchmark:** 45+ FPS minimum

**Settings Recommendations:**
- Use `-useMaximumSettings` launch flag
- May detect as software rendering - change adapter in graphics settings to match `vulkaninfo --summary` output

**Known Issues:**
- Can detect wrong graphics adapter

## Popular Games

### Fortnite

!!! failure "Does Not Work"
    Fortnite uses Easy Anti-Cheat which does not support Linux. **Cannot run on BC-250.**

### Apex Legends

**Status:** Not tested extensively
**Expected:** Good performance expected

### Valorant

**Status:** Anti-cheat may have issues on Linux
**Expected:** Technical challenges

### CS2 (Counter-Strike 2)

**Status:** Works well
**Expected:** 100+ FPS at 1080p

### Rocket League

**Status:** Works well
**Expected:** 120+ FPS at 1080p

### Elden Ring

**Status:** Playable
**Expected:** 60 FPS with some settings adjustments

## Streaming (Sunshine and Moonlight)

[Sunshine](https://docs.lizardbyte.dev/projects/sunshine/) on the BC-250 and [Moonlight](https://moonlight-stream.org/) on another device let you play on a second screen. The BC-250 has no usable hardware video encoder: the [MastaG/linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) README says its attempt to enable the video block froze the machine. Sunshine therefore encodes on the CPU, which the game also needs. In Sunshine's web page, set the encoder to software if you get a black stream.

## Emulation

### Ryujinx (Nintendo Switch)

**Game:** The Legend of Zelda: Tears of the Kingdom

**Performance:**
- **Consistent:** 20 FPS across multiple boards and distros
- **Appears to be board limitation** for this specific game
- Other users report 60+ FPS with specific configurations

**Notes:**
- Performance varies significantly by game
- Some games run at 60 FPS
- TOTK specifically seems problematic

### Other Emulators

**Status:** Generally good
**PCSX2 (PS2):** Excellent
**RPCS3 (PS3):** Good for lighter titles
**Dolphin (GameCube/Wii):** Excellent

## Ray Tracing Performance

### Games with RT Tested

| Game | Resolution | FPS | Notes |
|------|------------|-----|-------|
| Cyberpunk 2077 | 1080p | 50-60 | RT lighting only, FSR quality |
| Control | 1080p | 40 | Full RT |
| Portal 2 RTX | 720p | 40 | Software RT |
| Half-Life 2 RTX | 720p | 20-30 | Very demanding |

## FSR (FidelityFX Super Resolution)

**FSR 2.0/3.0 Support:** Excellent

**Performance Gains:**
- FSR Quality: +20-30% FPS
- FSR Balanced: +30-40% FPS
- FSR Performance: +40-60% FPS

**FSR Frame Generation:**
- Works in supported games
- Can double frame rate
- Adds slight latency

**FSR 4 with Optiscaler:**
- Community reports Balance mode better than FSR 3.1.5 Quality
- Worth testing in supported games
- If the full FSR 4 model flickers and stays coarse until you restart the board, the cause is in Mesa: this GPU does not number compute waves, and Mesa's substitute can be wrong. MastaG's Mesa has a fix since 2026-12-31 ([commit](https://github.com/MastaG/linux-cachyos-bc250/commit/6bb8cca4)) and SkillFishOS has merged it for its next release. Without it, restart the board

**HelixSR:** [HelixSR](https://github.com/lonewolf0622/HelixSR) is a closed-source freeware upscaler and frame generator that its README says was developed and tested on the BC-250 under Linux. You install it per game with its Linux AppImage or `./helixsr-setup.sh`, then pick the game's DLSS option. During setup it asks before downloading NVIDIA's DLSS DLL from NVIDIA and builds its network on your machine from it; its license says that result belongs to NVIDIA and must not be shared. Its license also forbids modifying or redistributing HelixSR. Expect problems in some games: the project has many open issues.

## Known Game Issues

### Magic: The Gathering Arena

**Issue:** Crashes/freezes specifically on Fedora
**Workaround:** Works better on Manjaro or Bazzite
**Possible Fix:** Try different Proton versions

### Final Fantasy VII Rebirth

**Issue:** "DX12 is not supported on your system"
**Cause:** Game checks for specific GPU compatibility
**Cause in detail:** The game needs DirectX 12 Ultimate features such as mesh shaders, which stock Mesa does not offer on this GPU.
**Status:** Not fixed in stock Mesa. It runs with the patched Mesa from [MastaG/linux-cachyos-bc250](../linux/kernel.md#patched-bc-250-kernels): one owner reports 60-70 FPS ([#49](https://github.com/MastaG/linux-cachyos-bc250/issues/49), 2026-12-23).
**Proton version:** Choose Proton 11.0-3. With newer builds, Proton Experimental included, the same owner dropped to 10-17 FPS in busy scenes.

### Black Myth Wukong

**Issue:** Cleaned files version - "CreateProcess() returned 2" error
**Cause:** Anti-tamper detection
**Workaround:** Use unmodified game files

### Star Wars Zero Company

**Issue:** Intermittent GPU page faults, usually about 50 s after launch. The game drops to `CrashReportClient`, or the whole board hangs and needs a power cycle. In `journalctl -k -b` (or `-b -1` after a hang) look for an amdgpu `[gfxhub] page fault` with `Process GameThread`, thread `vkd3d_queue`, `Faulty UTCL2 client ID: TCP (0x8)` and `GCVM_L2_PROTECTION_FAULT_STATUS: 0x00641041` (or `0x00741041`). The Proton log contains `VK_ERROR_DEVICE_LOST`.
**Cause:** vkd3d-proton descriptor-table change. Proton Experimental `experimental-11.0-20261105c` ships vkd3d-proton [563eb6ca](https://github.com/HansKristian-Work/vkd3d-proton/commit/563eb6caaa8fb1386cbc629e7527c6522f5bfde8), which includes [03a508fb](https://github.com/HansKristian-Work/vkd3d-proton/commit/03a508fb) ("Clear descriptor table offsets to 0 on heap rebind"). Upstream made it opt-in in [1a46e2f7](https://github.com/HansKristian-Work/vkd3d-proton/commit/1a46e2f7).
**Status:** Upstream vkd3d-proton master did not fault in testing; waiting for Proton Experimental to ship it.
**Workaround:** Swap the [vkd3d-proton v3.1](https://github.com/HansKristian-Work/vkd3d-proton/releases/tag/v3.1) DLLs into a copy of Proton Experimental.

??? note "Steps: custom Proton Experimental with vkd3d-proton 3.1"
    Run these commands in a terminal on the BC-250. They do not touch your installed Proton: they make a separate copy (a few GB of disk space) and change only the copy, so the stock Proton Experimental stays as the backup. To undo, delete the folder `~/.local/share/Steam/compatibilitytools.d/ExpV31` and restart Steam. The paths assume the normal Steam install (not the Flatpak version) and that Proton Experimental is installed.

    Check whether your Proton Experimental already includes the upstream change (checked on `experimental-11.0-20261105c`, where it is not yet fixed):
    ```bash
    grep -q clear_table_offsets_on_rebind \
      ~/.local/share/Steam/steamapps/common/"Proton - Experimental"/files/lib/wine/vkd3d-proton/x86_64-windows/d3d12core.dll \
      && echo "included" || echo "not yet"
    ```
    This only identifies the build.

    Create the custom compatibility tool:
    ```bash
    T=~/.local/share/Steam/compatibilitytools.d/ExpV31
    mkdir -p "${T%/*}"
    cp -a --reflink=auto ~/.local/share/Steam/steamapps/common/"Proton - Experimental" "$T"  # independent copy
    cd "$(mktemp -d)"
    curl -sSLO https://github.com/HansKristian-Work/vkd3d-proton/releases/download/v3.1/vkd3d-proton-3.1.tar.zst
    tar --zstd -xf vkd3d-proton-3.1.tar.zst
    for a in x64:x86_64 x86:i386; do
      for f in d3d12.dll d3d12core.dll; do
        cp -f "vkd3d-proton-3.1/${a%:*}/$f" "$T/files/lib/wine/vkd3d-proton/${a#*:}-windows/"
      done
    done
    echo "1 ExpV31" > "$T/version"
    cat > "$T/compatibilitytool.vdf" <<'VDF'
    "compatibilitytools"
    {
      "compat_tools"
      {
        "ExpV31"
        {
          "install_path" "."
          "display_name" "Proton Experimental (vkd3d 3.1)"
          "from_oslist" "windows"
          "to_oslist" "linux"
        }
      }
    }
    VDF
    ```
    Restart Steam, then pick **Proton Experimental (vkd3d 3.1)** in the game's Properties, Compatibility. When the check prints `included` after an update, test stock Proton Experimental again before removing the workaround.

    If the fault hangs the whole board instead of crashing the game, see [Black Screen on GPU Reset](../troubleshooting/stability.md#black-screen-on-gpu-reset-governor-running).

*Source: tested by @gojomoso1, Nov 2026. BC-250 on Bazzite (kernel 7.2.15, Mesa 26.2.6, cyan-skillfish-governor-smu, 8-core/40-CU unlocked). Stock Proton Experimental: 11 launches (some with diagnostic env vars) gave 5 GPU faults, 1 hard hang, 1 early exit and 4 runs still alive after 150-430 s. ExpV31 had 5/5 clean 5-minute runs. vkd3d-proton master (2576c0b4) was also 5/5 clean, and 2/2 hung with `VKD3D_CONFIG=clear_table_offsets_on_rebind`, which re-enables the regressed behavior.*

## Proton Compatibility

**Recommended Proton Versions:**
- **Proton Experimental:** Latest features, some instability
- **Proton GE:** Community-maintained, better compatibility
- **Proton 8.0/9.0:** Stable versions

**Per-Game Proton Selection:**
- Some games work better with specific Proton versions
- Test different versions if game doesn't work

**Install Proton GE:**
```bash
# Install ProtonUp-Qt
sudo dnf install protonup-qt  # Fedora
sudo pacman -S protonup-qt    # Arch

# Launch and install Proton-GE
protonup-qt
```

## Performance Optimization

### Steam Launch Options

**MangoHud (FPS overlay):**
```
mangohud %command%
```

**Force RADV and fix glitches:**
```
RADV_DEBUG=nohiz %command%
```

**GameMode (CPU optimization):**
```
gamemoderun %command%
```

**Combined:**
```
RADV_DEBUG=nohiz mangohud gamemoderun %command%
```

### In-Game Settings

**Graphics Priority:**
1. **Resolution:** 1080p native or with FSR
2. **Texture Quality:** High (plenty of VRAM)
3. **Shadows:** Medium-High
4. **Effects:** Medium
5. **Post-Processing:** Medium
6. **Ray Tracing:** Selective (lighting only, or off)

**V-Sync:**
- Disable for lowest latency
- Enable if screen tearing bothers you
- Use FreeSync/G-Sync if monitor supports it

### System Tweaks

**CPU Governor:**
```bash
# Set to performance mode for gaming
sudo cpupower frequency-set -g performance
```

**Disable Compositing (X11):**
- Reduces latency
- Automatic in most games with fullscreen

## VRAM Requirements by Game

| VRAM Usage | Games | Recommended Split |
|------------|-------|-------------------|
| < 2GB | Esports, indie games | 512MB |
| 2-4GB | Most games | 4GB |
| 4-6GB | AAA titles | 4GB + mem params |
| 6GB+ | Highest settings, RT | 4GB + mem params |

**Memory Parameters for More VRAM:**
```bash
# Add to kernel parameters (see Kernel guide)
amdgpu.gttsize=14750 ttm.pages_limit=3959290 ttm.page_pool_size=3959290
```

This lets the 512MB split reach about 14.4GiB of dynamic VRAM, versus 8.25GB by default. See [Raising the dynamic VRAM limit](../bios/vram.md#raising-the-dynamic-vram-limit).

## Benchmark Scores

### Unigine Superposition (1080p Extreme)

| Configuration | Score | GPU Temp |
|---------------|-------|----------|
| Stock (2000 MHz, 1000mV) | 3888 | 76°C |
| Patched (2230 MHz, 1035mV on this board) | 4118 | 86°C |
| 40 CU, 1500 MHz (another board) | 4139 | not listed |
| 40 CU, 2000 MHz (the same other board) | 5167 | not listed |

The 40 CU rows are one board's results (2026-12, kernel 7.1.3, 6 cores). Its cooler was faulty, so its temperatures say nothing about a normal build.

### Furmark (Stress Test)

**Warning:** Unrealistic load, not representative of gaming

| Configuration | Power Draw |
|---------------|------------|
| Stock (2000 MHz, 1000mV) | 250W |
| OC (2230 MHz, 1085mV, Furmark test) | 320W |

!!!danger "Furmark Power Draw"
    Furmark draws significantly more power than any game. Use game benchmarks for realistic testing.

## Game-Specific Tweaks

### Improve Stuttering

**Check shader caching:**
- Steam pre-compiles shaders
- Wait for shader compilation before playing
- Can cause initial stuttering

**Increase shader cache size:**
```bash
# Add to /etc/environment
__GL_SHADER_DISK_CACHE_SIZE=10737418240  # 10GB
```

### Fix Audio Clicking

**Some games have audio issues:**
- Try different Proton versions
- Use Proton-GE
- Check game-specific ProtonDB reports

## Resources

### ProtonDB

Check game compatibility: [protondb.com](https://www.protondb.com)

- Community reports on Linux compatibility
- Specific BC-250 performance may vary
- Look for similar AMD GPU reports

### Are We Anti-Cheat Yet

Check anti-cheat compatibility: [areweanticheatyet.com](https://areweanticheatyet.com)

- Some games with kernel-level anti-cheat don't work on Linux
- Situation improving over time

## Performance Expectations

### vs. Desktop GPUs

**Approximate Equivalent:**
- Rasterization: Between RX 6600 and RX 6600 XT
- Ray Tracing: Similar to RX 6600
- Memory: 16GB total (split), vs 8GB dedicated

## Tips for Best Experience

1. **Use FSR:** Free performance boost in supported games
2. **Install Governor:** Essential for dynamic frequency scaling
3. **Update Mesa:** Use a current Mesa (25.1.0 minimum, 25.3 or newer recommended, see [Mesa version requirements](../linux/mesa.md#version-requirements))
4. **Try Proton-GE:** Better compatibility than stock Proton
5. **Monitor Temps:** Keep GPU < 85°C for stability
6. **Adequate VRAM:** Use 4GB split for AAA games
7. **Disable Mitigations:** `mitigations=off` for +10-15% FPS
8. **Optimize Kernel:** See [recommended kernels](../linux/kernel.md#recommended-kernels) (minimum 6.12, avoid 6.15.0-6.15.6 and 6.17.8-6.17.10)

## See Also

- [System Configuration](../system/governor.md)
- [BIOS VRAM Configuration](../bios/vram.md)
- [Linux Distribution Recommendations](../linux/distributions.md)
- [Performance Troubleshooting](../troubleshooting/display.md)
