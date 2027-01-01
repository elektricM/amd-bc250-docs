# Environment Variables Guide

Variables that matter on the BC-250. On a current Mesa you do not need any of them until a game shows a problem: add one at a time and keep only what helps. See [Mesa version requirements](../linux/mesa.md#version-requirements).

!!!warning "RADV_DEBUG is an environment variable, NOT a kernel argument"
    Do not put it in GRUB or any kernel parameter. Set it in Steam launch options, in a terminal before starting the program, or in `/etc/environment`.

## How to set a variable

**Per game (Steam):** right-click the game, Properties, General, Launch Options:

```bash
RADV_DEBUG=nohiz %command%
```

**Per terminal session:** run `export RADV_DEBUG=nohiz`, then start the program from the same terminal.

**System-wide:** open the file in a terminal with `sudo nano /etc/environment`, add one `NAME=value` line per variable (no `export`), save with Ctrl+O and Enter, exit with Ctrl+X, then log out and back in. Prefer per-game settings when possible. See [Linux basics](../linux/basics.md#edit-a-file-with-nano) if you have not used nano before.

## RADV (Vulkan driver)

### RADV_DEBUG=nocompute

**Deprecated, do not use on Mesa 25.1 or newer.** Mesa 25.1.0 itself disables the broken BC-250 compute queue (release note: "radv,radeonsi: disable compute queue for BC250"). It was only needed on Mesa 25.0 and older, which this project does not support. Remove it from Steam launch options or `/etc/environment` if an older guide told you to add it.

### RADV_DEBUG=nohiz

Disables the hierarchical Z buffer. Try it when a game shows Z-buffer style artifacts, flickering or black textures. Several flags combine with commas, for example `RADV_DEBUG=nohiz,<other-flag>`.

### VK_ICD_FILENAMES

Tells the Vulkan loader where the RADV driver description files are. Normally automatic. Needed in some cases such as hardware acceleration in Steam Big Picture mode, applications that cannot find the driver, and Flatpak apps (different path).

```bash
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/radeon_icd.x86_64.json:/usr/share/vulkan/icd.d/radeon_icd.i686.json
```

Check that the files exist first with `ls /usr/share/vulkan/icd.d/`. The path can differ on your distribution.

### radv_enable_unified_heap_on_apu

A Mesa setting (not an environment variable) that helps with out-of-memory errors and games that do not use all the memory. Create or edit `/etc/drirc` with `sudo nano /etc/drirc`:

```xml
<driconf>
    <device>
        <application name="Default">
            <option name="radv_enable_unified_heap_on_apu" value="true" />
        </application>
    </device>
</driconf>
```

### MESA_LOADER_DRIVER_OVERRIDE=zink

Runs OpenGL games on top of Vulkan (Zink). It adds some overhead but can help compatibility with some OpenGL applications. Test per game, not system-wide:

```bash
MESA_LOADER_DRIVER_OVERRIDE=zink %command%
```

### AMD_VULKAN_ICD=RADV

Only matters if AMD's separate AMDVLK driver is installed. It is simpler to remove AMDVLK, see [Mesa troubleshooting](../linux/mesa.md#troubleshooting).

## Memory and local AI

### GGML_VK_FORCE_MAX_ALLOCATION_SIZE

Limits the size of a single Vulkan allocation in llama.cpp to avoid out-of-memory errors with large models. Value in bytes:

```bash
GGML_VK_FORCE_MAX_ALLOCATION_SIZE=2000000000  # 2 GB
```

See [Local AI](../system/local-ai.md) for the full llama.cpp setup. ROCm and HSA variables are not covered because AMD's ROCm does not support this GPU as shipped. Patched versions are on that page.

### TTM module configuration

Vulkan may see less GPU memory than you expect. The TTM limits control how much system memory the GPU can use. Create the file with `sudo nano /etc/modprobe.d/ttm-mem-limit.conf`:

```bash
options ttm pages_limit=3959290 page_pool_size=3959290
```

Then rebuild the initramfs and reboot (`sudo dracut --regenerate-all --force` on Fedora, `sudo mkinitcpio -P` on Arch, `sudo update-initramfs -u` on Debian and Ubuntu). The value is in 4 KiB pages: `pages_limit = GiB * 262144`. 3959290 pages is about 15.1 GiB, and `gttsize=14750` (MiB) is the effective cap. How to choose the value is in [Raising the dynamic VRAM limit](../bios/vram.md#raising-the-dynamic-vram-limit).

### FLATPAK_GL_DRIVERS

Makes Flatpak apps use mesa-git. The full setup is in [Flatpak Mesa Override](../linux/mesa.md#flatpak-mesa-override).

## mitigations=off

A kernel boot parameter, not an environment variable. It turns off CPU security mitigations (Spectre, Meltdown and others). Only use it on a trusted, isolated system. [One test](../system/benchmarks.md#mitigationsoff) in Horizon Zero Dawn went from 77 to 80 FPS (+4%).

Edit the GRUB file with `sudo nano /etc/default/grub` and add the parameter to the existing line:

```bash
GRUB_CMDLINE_LINUX_DEFAULT="... mitigations=off"
```

Then regenerate the GRUB config and reboot:

```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg   # Fedora/RHEL
sudo update-grub                              # Debian/Ubuntu
sudo grub-mkconfig -o /boot/grub/grub.cfg     # Arch
```

Fedora (`sudo grubby --update-kernel=ALL --args="mitigations=off"`), Bazzite (`sudo rpm-ostree kargs --append=mitigations=off`) and CachyOS with systemd-boot or Limine use other commands: see [Add a kernel parameter](../linux/basics.md#add-a-kernel-parameter). Check after the reboot with `cat /proc/cmdline`.

## Proton and Wine

### DXVK_HUD

Shows an FPS overlay: `DXVK_HUD=fps,gpu,cpu %command%`

### PROTON_LOG

Writes a Proton debug log: `PROTON_LOG=1 %command%`

### WINE_HIDE_APU

Makes Proton report a discrete GPU to the game instead of an integrated one (APU). Proton has a `PROTON_HIDE_APU` option that sets `WINE_HIDE_APU=1` (see the `proton` launch script in the [Proton repository](https://github.com/ValveSoftware/Proton)). Add it to the game's launch options:

```bash
WINE_HIDE_APU=1 %command%
```

Try it only if a game complains about too little video memory or locks its texture settings even though `vulkaninfo` shows several GB of device-local memory. There is no named test report for it, so treat it as an experiment and remove it if it changes nothing.

### PROTON_USE_WINED3D

Uses OpenGL instead of Vulkan, as a fallback if Vulkan has issues: `PROTON_USE_WINED3D=1 %command%`

## Troubleshooting

- Game not using the GPU: run `vulkaninfo | grep deviceName`, see [RADV troubleshooting](radv.md#troubleshooting).
- Still getting artifacts: `RADV_DEBUG=nohiz %command%`
- Memory errors: enable the unified heap setting above.
- Check which variables are set in a terminal: `env | grep -i -E "radv|mesa|vk_"`

Files these settings live in: `/etc/environment` (system-wide variables), `/etc/drirc` (Mesa driver settings), `/etc/modprobe.d/` (kernel module options).
