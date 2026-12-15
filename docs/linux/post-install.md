# Post-install setup (all distributions)

These steps apply after the first boot on any distribution. Do them in order. Install steps that are specific to one distribution (ISO, repositories, Mesa source, package manager quirks) stay on the [distribution pages](distributions.md).

1. [Verify Mesa](#1-verify-mesa)
2. [Install the GPU governor](#2-install-the-gpu-governor)
3. [Set kernel parameters](#3-set-kernel-parameters)
4. [Install the ACPI tables](#4-install-the-acpi-tables)
5. [Set up sensors](#5-set-up-sensors)
6. [Gaming tools and MangoHud](#6-gaming-tools-and-mangohud)
7. [Verify the setup](#7-verify-the-setup)

## Before you start

- **Where to type commands:** every command block on this page is meant for a terminal. Open the Terminal (or Konsole) application from your application menu. Type or paste one line, press `Enter`, and wait for it to finish before the next line.
- **`sudo`** runs a command as the administrator. It asks for your password. Nothing appears on screen while you type the password, that is normal. Type it and press `Enter`. Alpine uses `doas` instead of `sudo` (the Alpine tab says so where it matters).
- **Lines starting with `#`** are comments for you to read. Do not type them.
- **Editing a file:** `sudo nano /path/to/file` opens a simple text editor. Move with the arrow keys, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`.
- **Rebooting:** `sudo reboot` (or `systemctl reboot`) restarts the machine. Save your work first. Where this page says to reboot, do it before the next step.
- **Nothing here is risky for the hardware.** It changes software settings only, and the BIOS is not touched. If a step goes wrong, ask in the [GitHub Discussions](https://github.com/elektricM/amd-bc250-docs/discussions).

## 1. Verify Mesa

The BC-250 needs Mesa 25.1 or newer, see [Mesa version requirements](mesa.md#version-requirements). Run the command for your distribution below. `dnf list` shows the installed Mesa package version, `glxinfo` prints the OpenGL version, and `vulkaninfo --summary` lists the Vulkan graphics devices. If you see `llvmpipe` right after install, `nomodeset` is probably still set: remove it in [step 3](#3-set-kernel-parameters), reboot, then repeat this check.

=== "Fedora"

    ```bash
    dnf list mesa-\*
    ```

=== "Bazzite"

    ```bash
    glxinfo | grep "OpenGL version"
    ```

=== "CachyOS / Arch"

    ```bash
    glxinfo | grep "OpenGL version"
    ```

=== "Debian"

    ```bash
    glxinfo | grep "OpenGL version"
    ```

    Debian 13 stable needs `trixie-backports`, see the [Debian page](debian.md#2-install-mesa-from-backports).

=== "Alpine"

    ```bash
    vulkaninfo --summary
    ```

If you see `llvmpipe`, Mesa or the kernel driver is not working: see [Mesa](mesa.md) and [Kernel troubleshooting](kernel.md#kernel-troubleshooting).

## 2. Install the GPU governor

Without a governor the GPU stays locked at 1500 MHz. The SMU governor (`cyan-skillfish-governor-smu`) is recommended and needs no kernel patch. The full options, configuration and tuning live on the [GPU Governor](../system/governor.md) page; the install commands per distribution are:

=== "Fedora"

    ```bash
    sudo dnf copr enable filippor/bazzite
    sudo dnf install cyan-skillfish-governor-smu
    sudo systemctl enable --now cyan-skillfish-governor-smu.service
    ```

=== "Bazzite"

    ```bash
    # Step 1: add the package source and install the package
    sudo dnf copr enable filippor/bazzite
    rpm-ostree install cyan-skillfish-governor-smu
    # Step 2: reboot, then run the last line in a new terminal
    systemctl reboot
    # After the reboot:
    sudo systemctl enable --now cyan-skillfish-governor-smu.service
    ```

=== "CachyOS / Arch"

    ```bash
    # yay installs packages from the AUR. If you get "yay: command not found", install yay first: https://github.com/Jguer/yay
    yay -S cyan-skillfish-governor-smu
    sudo systemctl enable --now cyan-skillfish-governor-smu.service
    ```

=== "Debian"

    Grab the latest `.deb` from [filippor's releases page](https://github.com/filippor/cyan-skillfish-governor/releases), then:

    ```bash
    sudo apt install ./cyan-skillfish-governor-smu_*_amd64.deb   # also enables and starts the service
    ```

    Or use the release tarball:

    ```bash
    tar -xf cyan-skillfish-governor-smu-*-x86_64-linux.tar.gz
    cd cyan-skillfish-governor-smu-*/
    sudo ./scripts/install.sh
    sudo systemctl enable --now cyan-skillfish-governor-smu.service
    ```

=== "Alpine"

    Alpine has no package. Build from source and create an OpenRC service, see [Alpine: install the GPU governor](alpine.md#6-install-the-gpu-governor).

=== "Fedora CoreOS"

    Layer the package with rpm-ostree, see [Fedora CoreOS: enable the governor](fedora-coreos.md#enable-cyan-skillfish-governor).

The TT variant (`cyan-skillfish-governor-tt`) is an alternative that needs a kernel frequency patch, see [GPU Governor](../system/governor.md). On Arch, CachyOS and Manjaro, the governor may stay at 1500 MHz after boot until a game has been started once, see [CachyOS known issues](cachyos.md#governor-doesnt-start-on-boot) and the [Arch page](arch.md#known-issue-governor-not-working-on-boot).

!!!warning "Check the GPU card number"
    The governor may target the wrong device (card0 vs card1). If frequency scaling does not work, check `ls -la /sys/class/drm/ | grep card` and the governor configuration.

## 3. Set kernel parameters

Remove `nomodeset` if you added it during installation, once Mesa works. `quiet` is optional. `mitigations=off` is optional and disables CPU security mitigations, so use it only on a dedicated gaming system. `amdgpu.sg_display=0` is not needed on kernels 6.10 and newer. Details and the trade-offs are on the [Kernel Configuration](kernel.md#required-kernel-parameters) page.

This step edits the boot loader settings file. In `/etc/default/grub`, find the line that starts with `GRUB_CMDLINE_LINUX_DEFAULT=` and change only the text between the quotation marks, so that it reads:

```bash
GRUB_CMDLINE_LINUX_DEFAULT="quiet"
# or, only if you accept the security trade-off described above:
GRUB_CMDLINE_LINUX_DEFAULT="quiet mitigations=off"
```

Then run the commands for your distribution. The first line opens the file in nano, the second applies the change, and the third restarts the machine (you will make the edit in nano before running the second line):

=== "Fedora"

    ```bash
    sudo nano /etc/default/grub
    sudo grub2-mkconfig -o /boot/grub2/grub.cfg
    sudo reboot
    ```

=== "Bazzite"

    Bazzite uses rpm-ostree instead of GRUB edits:

    ```bash
    rpm-ostree kargs --append-if-missing="mitigations=off"
    systemctl reboot
    ```

    Bazzite boots without `nomodeset`. If you added it, remove it with `rpm-ostree kargs --delete-if-present="nomodeset"`.

=== "CachyOS / Arch"

    ```bash
    sudo nano /etc/default/grub
    sudo grub-mkconfig -o /boot/grub/grub.cfg
    sudo reboot
    ```

=== "Debian"

    ```bash
    sudo nano /etc/default/grub
    sudo update-grub
    sudo reboot
    ```

=== "Alpine"

    On extlinux (the Alpine default), set `default_kernel_opts` in `/etc/update-extlinux.conf`:

    ```bash
    sudo nano /etc/update-extlinux.conf
    # default_kernel_opts="quiet mitigations=off"
    sudo mkinitfs
    sudo update-extlinux
    sudo reboot
    ```

    On GRUB, edit `/etc/default/grub` as above, then run `sudo mkinitfs` and `sudo grub-mkconfig -o /boot/grub/grub.cfg`.

=== "Fedora CoreOS"

    ```bash
    sudo rpm-ostree kargs --append-if-missing="mitigations=off"
    systemctl reboot
    ```

## 4. Install the ACPI tables

The [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) tables enable CPU idle states (C-states) and CPU frequency scaling (P-states). They are not required for the GPU governor, but they lower idle power. The procedure is on the [ACPI Fix Installation](../system/governor.md#acpi-fix-installation) page, with these differences:

- **Bazzite:** follow the rpm-ostree variant of Step 2 on that page. The plain Fedora instructions do not work, because Bazzite's boot entries are managed by ostree.
- **Fedora CoreOS:** use the dracut procedure on the [Fedora CoreOS page](fedora-coreos.md#enable-acpi-c-states-and-p-states).
- **All others:** follow the main procedure on the governor page.

## 5. Set up sensors

For read-only monitoring (temperatures, voltages, fan speeds) load the `nct6683` module. For PWM fan control use `nct6687` instead, see the [Sensors Guide](../system/sensors.md).

=== "Fedora"

    ```bash
    sudo dnf install -y lm_sensors
    # These lines create two small settings files (the second file allows the module to load on this board)
    echo 'nct6683' | sudo tee /etc/modules-load.d/99-sensors.conf
    echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/options-sensors.conf
    sudo dracut --regenerate-all --force
    sudo reboot
    ```

=== "Bazzite"

    ```bash
    echo 'nct6683' | sudo tee /etc/modules-load.d/nct6683.conf
    echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/sensors.conf
    systemctl reboot
    ```

=== "CachyOS / Arch"

    ```bash
    sudo pacman -S lm_sensors
    echo 'nct6683' | sudo tee /etc/modules-load.d/nct6683.conf
    echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/sensors.conf
    sudo mkinitcpio -P
    sudo reboot
    ```

=== "Debian"

    ```bash
    sudo apt install lm-sensors
    echo 'nct6683' | sudo tee /etc/modules-load.d/nct6683.conf
    echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/sensors.conf
    sudo modprobe nct6683 force=true
    ```

=== "Alpine"

    See the [Sensors Guide](../system/sensors.md).

=== "Fedora CoreOS"

    See [Fedora CoreOS: enable hardware monitor](fedora-coreos.md#enable-hardware-monitor).

Then run `sensors`. You should see `nct6686-isa-0a20` with temperatures and fan speeds. If nothing shows, check `lsmod | grep -E 'nct6683|nct6687'` and `dmesg | grep nct6683`.

## 6. Gaming tools and MangoHud

=== "Fedora"

    ```bash
    sudo dnf install mangohud goverlay gamemode gamescope
    ```

=== "Bazzite"

    Steam, Gamescope and MangoHud are preinstalled.

=== "CachyOS / Arch"

    ```bash
    sudo pacman -S steam mangohud goverlay gamemode gamescope
    sudo pacman -S protonup-qt
    ```

=== "Debian"

    ```bash
    sudo dpkg --add-architecture i386
    sudo apt update
    sudo apt install steam mangohud gamemode
    ```

MangoHud is the FPS overlay, Goverlay configures it, GameMode optimizes CPU governor behavior and Gamescope is a compositor for better frame pacing.

## 7. Verify the setup

```bash
uname -r                                      # see Recommended kernels
glxinfo | grep "OpenGL version"               # Mesa 25.1 or newer
vulkaninfo | grep driverName                  # driverName = radv
vulkaninfo | grep deviceName                  # AMD Radeon Graphics (RADV GFX1013)
systemctl status cyan-skillfish-governor-smu  # active (running); use -tt if you installed TT
cat /sys/class/drm/card0/device/pp_dpm_sclk   # several frequencies, the * moves with load
sensors                                       # nct6686-isa-0a20, temperatures, fan speeds
```

The kernel must not be one of the [broken versions](kernel.md#broken-kernels). BC-250 is usually `card0`, unless an iGPU is enumerated first (check `ls /sys/class/drm/`). On Alpine, which uses OpenRC, check the governor with `rc-service cyan-skillfish-governor-smu status`.

If something fails, see the troubleshooting section of your distribution page, or the [boot](../troubleshooting/boot.md) and [display](../troubleshooting/display.md) troubleshooting pages.
