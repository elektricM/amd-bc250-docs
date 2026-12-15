---
description: "Linux basics for AMD BC-250 owners: open a terminal, use sudo, edit files with nano, install packages, add kernel parameters, read logs, roll back a kernel."
---

# Linux basics for BC-250 owners

The other pages tell you to "install a package", "add a kernel parameter" or "check the logs". This page shows how, once, for every distribution these docs cover. Commands here are from the distributions' own documentation (Fedora, Arch Wiki, Debian Wiki, Bazzite, CachyOS wiki).

## Open a terminal

Most commands in these docs are typed into a terminal (a text window where you type commands and press Enter).

- KDE (Bazzite, CachyOS KDE, Fedora KDE): open the application menu and search for **Konsole**.
- GNOME (Fedora Workstation): press the Super (Windows) key and search for **Terminal**.
- From another computer: `ssh your-user@<your-ip>` (see placeholders below).

## sudo and the password prompt

`sudo` runs one command as the administrator. Put it in front of commands that change the system:

```bash
sudo dmesg
```

It asks for your own user password. While you type, **nothing appears on screen, not even dots**. That is normal: type the password and press Enter.

## Copy and paste in a terminal

**Ctrl+C** and **Ctrl+V** do not work the way they do elsewhere. In a terminal use **Ctrl+Shift+C** and **Ctrl+Shift+V**. Right-click also offers Paste. Pasting several lines runs them one after the other, so read them first.

## Placeholders like `<your-ip>`

Text in angle brackets is a placeholder. Replace it, including the brackets, with your own value. For example `ssh user@<your-ip>` becomes `ssh user@192.168.1.50`. To find your IP address run:

```bash
ip -brief address
```

## Edit a file with nano

nano is a simple text editor that runs in the terminal. System files need `sudo`:

```bash
sudo nano /etc/environment
```

- Move with the arrow keys and type as normal.
- **Ctrl+O**, then **Enter**: save.
- **Ctrl+X**: exit (it asks to save if you did not).
- **Ctrl+W**: search.

## Install a package

A package is a program or driver your distribution provides. Replace `<package>` with the name from the guide you are following (for example `vulkan-tools`).

=== "Fedora"

    ```bash
    sudo dnf install <package>
    ```

=== "Bazzite / Fedora Atomic"

    Bazzite is image-based, so the system is not changed with `dnf`. Prefer a Flatpak (the Bazzite Portal or the Discover app store), Homebrew or a container. Only use `rpm-ostree` for system-level tools that have no other option:

    ```bash
    rpm-ostree install <package>
    ```

    This builds a new system image. Nothing changes until you **reboot**. `rpm-ostree uninstall <package>` removes it (also needs a reboot). Bazzite's documentation recommends Flatpak, Homebrew and containers before layering.

=== "Arch / CachyOS"

    ```bash
    sudo pacman -S <package>
    ```

    Update the whole system with `sudo pacman -Syu`. Do not install single packages on an out-of-date system (partial upgrades are not supported on Arch).

=== "Debian / Ubuntu"

    ```bash
    sudo apt update
    sudo apt install <package>
    ```

Package names differ a little between distributions. The tools used most in these docs:

| Tool | Fedora, Bazzite | Arch, CachyOS | Debian, Ubuntu |
|---|---|---|---|
| `vulkaninfo` | `vulkan-tools` | `vulkan-tools` | `vulkan-tools` |
| `glxinfo` | `mesa-demos` | `mesa-utils` | `mesa-utils` |
| Vulkan driver (RADV) | `mesa-vulkan-drivers` | `vulkan-radeon` | `mesa-vulkan-drivers` |

## Add a kernel parameter

A kernel parameter is an option the bootloader hands to Linux at boot, for example `mitigations=off` or `nomodeset`. Where you set it depends on the distribution. Replace `<parameter>` with the text the guide gives you (for example `mitigations=off`). It takes effect after a **reboot**.

=== "Fedora"

    ```bash
    sudo grubby --update-kernel=ALL --args="<parameter>"
    ```

=== "Bazzite / Fedora Atomic"

    Editing `/etc/default/grub` has no effect on Bazzite. Use:

    ```bash
    sudo rpm-ostree kargs --append=<parameter>
    ```

    The change goes into a new deployment and needs a reboot. `rpm-ostree kargs` without options prints the current list.

=== "Debian / Ubuntu"

    Open the GRUB settings file:

    ```bash
    sudo nano /etc/default/grub
    ```

    Find the line `GRUB_CMDLINE_LINUX_DEFAULT="quiet"` and add the parameter inside the quotes, separated by a space:

    ```bash
    GRUB_CMDLINE_LINUX_DEFAULT="quiet <parameter>"
    ```

    Save (Ctrl+O, Enter), exit (Ctrl+X), then:

    ```bash
    sudo update-grub
    ```

=== "Arch with GRUB"

    Edit the file as in the Debian tab, then:

    ```bash
    sudo nano /etc/default/grub
    sudo grub-mkconfig -o /boot/grub/grub.cfg
    ```

=== "CachyOS"

    CachyOS can use different bootloaders. It supports GRUB, systemd-boot and Limine, so first find out which one you have, then follow the matching line:

    - **GRUB:** edit `GRUB_CMDLINE_LINUX_DEFAULT` in `/etc/default/grub` as in the Debian tab, then `sudo grub-mkconfig -o /boot/grub/grub.cfg`.
    - **systemd-boot:** edit the `LINUX_OPTIONS=` line in `/etc/sdboot-manage.conf` (`sudo nano /etc/sdboot-manage.conf`), then `sudo sdboot-manage gen`.
    - **Limine:** edit the `KERNEL_CMDLINE` lines in `/etc/default/limine` (`sudo nano /etc/default/limine`), then `sudo limine-mkinitcpio`.

    Source: [CachyOS wiki, Boot Manager Configuration](https://wiki.cachyos.org/configuration/boot_manager_configuration/). To see which loader runs, look at the menu that appears at boot, or ask `bootctl status` (systemd-boot).

Reboot:

```bash
sudo reboot
```

### Check that it applied

After the reboot, print the command line the kernel started with:

```bash
cat /proc/cmdline
```

Your parameter must appear in that line. If it does not, the edit went to the wrong place or the config was not regenerated; go through the tab for your distribution again.

### Remove it again

=== "Fedora"

    ```bash
    sudo grubby --update-kernel=ALL --remove-args="<parameter>"
    ```

=== "Bazzite / Fedora Atomic"

    ```bash
    sudo rpm-ostree kargs --delete=<parameter>
    ```

=== "Debian, Arch, CachyOS"

    Delete the parameter from the same file you added it to, run the same regenerate command (`update-grub`, `grub-mkconfig`, `sdboot-manage gen` or `limine-mkinitcpio`), and reboot.

## Check versions

Kernel version:

```bash
uname -r
```

Mesa and the GPU driver (install the tools first, see the table in [Install a package](#install-a-package)):

```bash
vulkaninfo --summary
glxinfo -B
```

`vulkaninfo --summary` should list `AMD Radeon Graphics (RADV GFX1013)`. `glxinfo -B` shows the OpenGL renderer and the Mesa version. If either mentions `llvmpipe`, the CPU is drawing instead of the GPU, see [Mesa troubleshooting](mesa.md#troubleshooting). Which versions to use: [Kernel](kernel.md#recommended-kernels) and [Mesa](mesa.md#version-requirements).

## Read logs

Messages from the current boot that are errors or worse:

```bash
journalctl -b -p err
```

The previous boot (useful after a crash or freeze):

```bash
journalctl -b -1
```

`journalctl --list-boots` lists the boots it has stored. These commands page through the text like `less`: arrows or Page Up and Down to scroll, **/** to search, **q** to quit.

Kernel messages (GPU driver, firmware, hardware):

```bash
sudo dmesg
```

To only see GPU lines: `sudo dmesg | grep -i amdgpu`. On Bazzite and many other distributions `dmesg` needs `sudo`.

## Pick an older kernel or roll back

If a new kernel or update breaks the board, boot the previous one.

=== "Fedora, Debian, Arch, CachyOS (GRUB)"

    Reboot and open the GRUB menu: tap **Esc** right after the firmware logo (if that does nothing, hold **Shift**). Choose **Advanced options** (Debian) or an older kernel entry in the list, and press Enter. This applies to one boot only. To make an older kernel the default, see [Kernel management](kernel.md#kernel-management).

=== "Bazzite"

    If the system still boots to a desktop, open a terminal and run:

    ```bash
    rpm-ostree rollback
    ```

    then reboot. This switches back to the previous system image and does not touch your files. If the new image does not boot at all, open the GRUB menu (tap **Esc**, then the down arrow, if it does not appear on its own), choose the `ostree:1` entry, boot it, and then run `rpm-ostree rollback` so the old image stays the default. Source: [Bazzite docs, Rolling back system updates](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rolling_back_system_updates/).

Do not remove a kernel before you have booted a working one. The list of broken kernels is in [Kernel](kernel.md#broken-kernels).

## Environment variables

An environment variable is a setting a program reads when it starts, like `RADV_DEBUG=nohiz`. Set it only when a guide tells you to.

- **One game in Steam:** right-click the game, Properties, General, Launch Options, and write the variable in front of `%command%`:

    ```bash
    RADV_DEBUG=nohiz %command%
    ```

- **One terminal session:** `export RADV_DEBUG=nohiz`, then start the program from the same terminal.
- **Everything, system-wide:** `sudo nano /etc/environment`, add one `NAME=value` line per variable (no `export`, no spaces around `=`), save, then log out and back in. Prefer the per-game way: a system-wide variable affects every program.

More in [Environment variables](../drivers/environment.md).
