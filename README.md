<div align="center">

# MUFUS

### **MUFUS is not RUFUS.**

A native Linux app for flashing bootable USB drives — Linux ISOs *and* Windows installers.
Built out of pure frustration, written entirely by AI.

![Linux](https://img.shields.io/badge/platform-Linux-5b5bf7?style=flat-square)
![GTK4](https://img.shields.io/badge/GTK4-libadwaita-22b8e6?style=flat-square)
![Python](https://img.shields.io/badge/python-3-5b5bf7?style=flat-square)
![License: MIT](https://img.shields.io/badge/license-MIT-22b8e6?style=flat-square)
![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-d97757?style=flat-square)

![MUFUS in light and dark mode](docs/screenshot.png)

</div>

---

## The story

Balena Etcher wouldn't install cleanly. Ventoy flashed drives that wouldn't boot. Rufus — the tool everyone recommends — is Windows-only.

So instead of fighting with any of them again, MUFUS got built from scratch: **every line of code written by AI** (Claude, through Claude Code), steered by a human who just wanted a USB stick that boots. It was then tested against real ISOs, real USB sticks and real UEFI firmware until it actually worked.

It's not a project with a roadmap. It's a tool that exists because it had to — opinionated, minimal, and honest about what it hasn't been tested on.

## Features

| | |
|---|---|
| **Two write modes** | Byte-for-byte clone for Linux ISOs, extract-and-rebuild for Windows installers |
| **Picks the mode for you** | Reads the image's boot sector and suggests DD or ISO mode (you can override it) |
| **Can't nuke your system disk** | Only *removable* USB disks are ever listed as targets |
| **Verifies the result** | Optional sha256 check: re-reads the drive and compares it with the image |
| **Hot-plug aware** | Plug a USB stick in and it shows up — no refresh button needed |
| **Drag and drop** | Drop an `.iso` or `.img` anywhere on the window |
| **Live stats** | Progress, throughput, processed size and time remaining |
| **Light and dark themes** | One click in the header bar, remembered between launches |
| **Native** | GTK4 + libadwaita, desktop notifications, `pkexec` only for the disk operations |

## How it works

```mermaid
flowchart LR
    A[Image .iso / .img] --> B{Boot signature<br/>0x55AA at byte 510?}
    B -- yes: hybrid ISO / raw image --> C[DD mode]
    B -- no: e.g. Windows installer --> D[ISO mode]
    C --> C1[Unmount partitions] --> C2[Raw write with dd] --> C3[sha256 verify]
    D --> D1[MBR partition table] --> D2[Format FAT32] --> D3[Extract ISO with 7z] --> D4[Copy files]
    C3 --> E[Bootable USB]
    D4 --> E
```

**DD mode** clones the image straight onto the drive. Most Linux distros (Manjaro, Ubuntu, Debian, Arch…) ship *hybrid* ISOs that boot like this. With verification on, MUFUS hashes the image first, writes it, then reads the same number of bytes back from the drive and compares the hashes.

**ISO mode** is for images that *aren't* bootable as-is, like Windows installers — including community builds such as Tiny10/Tiny11 that ship `install.esd` instead of `install.wim`. MUFUS creates an MBR partition table with a single FAT32 partition, extracts the ISO and copies its files over. The result boots on **UEFI** firmware.

## Install

Tested on Manjaro/Arch. Dependencies (Arch package names):

```bash
sudo pacman -S --needed python-gobject gtk4 libadwaita parted dosfstools 7zip udisks2 polkit
```

Then clone it and install it as a desktop app — no root needed, it only writes to `~/.local`:

```bash
git clone https://github.com/TheJoblessEngineer/MUFUS.git
cd MUFUS
./install.sh
```

MUFUS now shows up in your app launcher (GNOME, KDE, rofi, wofi…) and as the `mufus` command. Because the launcher points at your clone, a `git pull` updates the app. `./install.sh --uninstall` removes it.

Just want to try it without installing? Run `./run.sh` from the clone.

> If your `python3` comes from pyenv/asdf/a venv without PyGObject, that's fine: `run.sh` always uses the system `/usr/bin/python3`.

## Usage

1. **Source** — drop an image on the window or click to browse.
2. **Target** — pick your USB drive.
3. **Mode** — keep the suggested mode, or switch it.
4. **Flash** — confirm the dialog that names the exact drive, enter your password for `pkexec`, and wait for the notification.

### Test a Windows install without touching real hardware

`test_vm.sh` boots your freshly flashed USB stick inside a QEMU virtual machine with real UEFI firmware (OVMF), so you can run a full Windows installation end to end. The physical stick is protected by a copy-on-write overlay: nothing the guest does ever reaches the real device.

```bash
./test_vm.sh /dev/sdX
```

## Validation

Both modes were tested against real use, not just in theory:

- **DD mode** — a Manjaro live ISO written to a real USB stick and booted on real hardware.
- **ISO mode** — a Tiny10 ISO written to a real USB stick, booted through real UEFI firmware (QEMU + OVMF), and installed through to first boot.

## Known limitations

- **UEFI only.** ISO mode doesn't install a legacy BIOS bootloader (that means chainloading `bootmgr` through GRUB's `ntldr` module, which needed more validation than this project's scope justified). Basically any PC from the last ~12 years boots UEFI.
- **No persistence** for Linux live USBs (Ventoy-style persistent storage) yet.
- **No bad-block scan** yet.
- **No cancel button** while a write is in progress.
- Only exercised against Manjaro (DD mode) and Tiny10 (ISO mode). Other distros and Windows builds should behave the same, but haven't all been verified one by one.

## Project layout

```
mufus/
├── app.py        GTK4/libadwaita interface
├── devices.py    removable-disk discovery (lsblk)
├── writer.py     DD write, sha256 hashing and verification
└── iso_mode.py   partition, format, extract and copy for ISO mode
install.sh        desktop-app installer (~/.local)
run.sh            launcher using the system Python
test_vm.sh        UEFI virtual-machine test bench
```

## License

MIT — see [LICENSE](LICENSE).
