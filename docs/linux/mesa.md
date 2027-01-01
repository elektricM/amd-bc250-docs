# Mesa Driver Installation

Mesa provides the OpenGL and Vulkan (RADV) drivers the BC-250 GPU needs. All commands below are typed in a terminal.

## Version requirements

### Minimum Version

**Mesa 25.1.0 or newer is required.** It is the first release with BC-250 support: the [25.1.0 release notes](https://docs.mesa3d.org/relnotes/25.1.0.html) list "radv: add experimental support for AMD BC-250 board" and "radv,radeonsi: disable compute queue for BC250". No manual patching is needed, and earlier versions will not work.

### Recommended Version

**Use Mesa 26.2.1 or newer if your distribution offers it.** The [26.2.1 release notes](https://docs.mesa3d.org/relnotes/26.2.1.html) list "ac/gpu_info: fix detecting AMD BC250 as RDNA1", so Mesa 26.2.0 can misdetect the board and should be avoided. Older series (25.3.6 and 26.1.x) predate that regression and are fine. As of 2027-01-01 the newest Mesa release is [26.3.3](https://docs.mesa3d.org/relnotes/26.3.3.html) (2026-12-21); its notes list no BC-250 change.

To see what your distribution ships:

```bash
apt policy mesa-vulkan-drivers      # Debian, Ubuntu, Mint, PikaOS
dnf info mesa-vulkan-drivers        # Fedora
pacman -Si vulkan-radeon            # Arch, CachyOS, Manjaro
```

## Checking Mesa version

```bash
glxinfo | grep "OpenGL version"     # ends with "Mesa 25.x" or newer
vulkaninfo | grep "driverName"      # should say: driverName = radv
```

`glxinfo` comes from `mesa-utils` (`mesa-demos` on Fedora) and `vulkaninfo` from `vulkan-tools`. Install them if the command is not found (run in a terminal, see [Linux basics](basics.md#install-a-package)):

=== "Fedora"

    ```bash
    sudo dnf install vulkan-tools mesa-demos
    ```

=== "Bazzite"

    Prefer not to layer packages on an image-based system, but these two are small diagnostic tools: `rpm-ostree install vulkan-tools mesa-demos`, then reboot.

=== "Arch / CachyOS"

    ```bash
    sudo pacman -S vulkan-tools mesa-utils
    ```

=== "Debian / Ubuntu"

    ```bash
    sudo apt install vulkan-tools mesa-utils
    ```

## Installation by Distribution

### Fedora

Mesa is already new enough in the official repositories:

```bash
sudo dnf upgrade --refresh
dnf list mesa-\*
sudo reboot
```

!!!warning "Fedora 42 and 43 are End of Life"
    Upgrade to Fedora 44. Fedora 43 stays on Mesa 25.3.6.

### Arch Linux / CachyOS / Manjaro

```bash
sudo pacman -Syu mesa vulkan-radeon
pacman -Q mesa
sudo reboot
```

### Debian

#### Debian 13 (trixie)

Debian 13 stable ships Mesa 25.0.7, which is too old. Use `trixie-backports` (26.1.6-1~bpo13+1 as of 2027-01-01; sid has 26.3.3). Backports is built against stable, so do not use experimental or sid.

```bash
echo "deb http://deb.debian.org/debian trixie-backports main" | sudo tee /etc/apt/sources.list.d/backports.list
sudo apt update
sudo apt install -t trixie-backports mesa-vulkan-drivers libgl1-mesa-dri mesa-utils
glxinfo | grep "OpenGL version"
```

!!!warning "Older Debian and Linux Mint"
    On Debian 12 (bookworm), `bookworm-backports` only reaches `mesa 25.0.7-2~bpo12+1`, just under the 25.1 floor. Mint releases based on bookworm inherit that. Move to a trixie base or compile Mesa.

### Ubuntu

The Kisak PPA carries newer Mesa builds. Check which Mesa version it offers for your Ubuntu release before relying on it (it must be 25.1 or newer):

```bash
sudo add-apt-repository ppa:kisak/kisak-mesa
sudo apt update
sudo apt upgrade
glxinfo | grep "OpenGL version"
```

### Bazzite

Mesa is included and updated with the system:

```bash
rpm -qa | grep mesa
rpm-ostree upgrade
```

## Verifying Installation

After the reboot, run these in a terminal:

```bash
glxinfo | grep "OpenGL renderer"
# AMD Radeon Graphics (radv gfx1013 ...)

vulkaninfo | grep deviceName
# deviceName = AMD Radeon Graphics (RADV GFX1013)
```

!!!danger "llvmpipe Means No GPU"
    If the renderer says "llvmpipe", the GPU driver is NOT working and the CPU is doing the rendering. See below.

## Environment Variables

The BC-250 needs no variables on a current Mesa. For the ones that help with specific problems (`RADV_DEBUG=nohiz`, Zink, drirc), see [Environment Variables](../drivers/environment.md).

## Flatpak Mesa Override

Flatpak apps use their own runtime Mesa, which can be older than 25.1. Flatpaks on runtime 23.08 or older cannot use Mesa 25.1 at all and must be on 24.08 or newer. To give Flatpak apps a newer Mesa:

```bash
flatpak remote-add --if-not-exists flathub-beta https://flathub.org/beta-repo/flathub-beta.flatpakrepo

# 24.08 is the runtime version; use the one your Flatpak apps use
flatpak install --system flathub-beta org.freedesktop.Platform.GL.mesa-git//24.08
flatpak install --system flathub-beta org.freedesktop.Platform.GL32.mesa-git//24.08

sudo mkdir -p /etc/systemd/system/service.d
sudo bash -c 'echo -e "[Service]\nEnvironment=FLATPAK_GL_DRIVERS=mesa-git" > /etc/systemd/system/service.d/99-flatpak-mesa-git.conf'
sudo reboot
```

## Compiling Mesa (Advanced)

Only needed if your distribution has no Mesa 25.1 or newer. Installing Mesa system-wide can break graphics. Only do this if you know how to revert it (see "Mesa Update Breaks System" below).

```bash
sudo dnf install git meson ninja-build gcc-c++ \
    libdrm-devel libXrandr-devel libXext-devel \
    libXdamage-devel libX11-devel libxcb-devel \
    libxshmfence-devel libXxf86vm-devel libXfixes-devel \
    wayland-devel wayland-protocols-devel \
    llvm-devel libunwind-devel zlib-devel \
    expat-devel elfutils-libelf-devel python3-mako \
    flex bison                      # Fedora; other distros: see the Mesa docs

git clone https://gitlab.freedesktop.org/mesa/mesa.git
cd mesa
meson setup build --buildtype=release -Dgallium-drivers=radeonsi \
    -Dvulkan-drivers=amd -Dplatforms=x11,wayland -Dglx=dri
ninja -C build -j$(nproc)           # 10-30 minutes
sudo ninja -C build install
```

Build instructions for other distributions are in the [Mesa install guide](https://docs.mesa3d.org/install.html).

## Troubleshooting

### GPU Not Detected or llvmpipe (software rendering)

`vulkaninfo` shows no devices, or `glxinfo` renderer says llvmpipe. Likely causes: Mesa older than 25.1, the `amdgpu` module not loaded, or `nomodeset` still on the kernel command line.

```bash
glxinfo | grep "OpenGL version"     # must be Mesa 25.1 or newer
lsmod | grep amdgpu                 # empty means the driver is not loaded
dmesg | grep -i amdgpu              # look for errors
cat /proc/cmdline                   # must NOT contain "nomodeset"
```

Also check your kernel against [Recommended Kernels](kernel.md#recommended-kernels).

### AMDVLK Instead of RADV

If `vulkaninfo | grep driverName` shows `AMDVLK`, AMD's separate Vulkan driver was loaded instead of RADV. Remove it, or force RADV:

```bash
sudo dnf remove amdvlk              # Fedora
sudo pacman -R amdvlk               # Arch
export AMD_VULKAN_ICD=RADV          # for the current terminal only
```

### Graphical Glitches in Games

Black textures, flickering or artifacts: update Mesa first, then try `RADV_DEBUG=nohiz` in the game's Steam launch options (`RADV_DEBUG=nohiz %command%`). More in [RADV: known issues](../drivers/radv.md#known-issues-with-radv-on-bc-250).

### Mesa Update Breaks System

Black screen or no boot after a Mesa update: boot an older kernel entry or a recovery mode, then downgrade Mesa and hold the version until a fixed release arrives.

```bash
# Fedora
sudo dnf downgrade mesa\*
sudo dnf versionlock add mesa\*

# Arch: reinstall the previous package from the cache, then add to
# /etc/pacman.conf under [options]:  IgnorePkg = mesa
sudo pacman -U /var/cache/pacman/pkg/mesa-<previous-version>-x86_64.pkg.tar.zst
```

Replace `<previous-version>` with a file name from `ls /var/cache/pacman/pkg/ | grep ^mesa-`.

## See Also

- [Kernel Requirements](kernel.md)
- [Distribution Comparison](distributions.md)
- [GPU Governor Setup](../system/governor.md)
- [Troubleshooting Display Issues](../troubleshooting/display.md)
