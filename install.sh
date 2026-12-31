#!/bin/bash
# Installs MUFUS as a desktop app for the current user (no root needed):
#   ~/.local/bin/mufus                                       launcher command
#   ~/.local/share/applications/io.github.mufus.Mufus.desktop  app-menu entry (GNOME, KDE, rofi, wofi...)
# The launcher points at this clone, so `git pull` updates the installed app.
# Run `./install.sh --uninstall` to remove both files.
set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="${XDG_BIN_HOME:-$HOME/.local/bin}"
APP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
LAUNCHER="$BIN_DIR/mufus"
DESKTOP="$APP_DIR/io.github.mufus.Mufus.desktop"

if [ "$1" = "--uninstall" ]; then
    rm -f "$LAUNCHER" "$DESKTOP"
    command -v update-desktop-database >/dev/null && update-desktop-database "$APP_DIR" || true
    echo "MUFUS uninstalled."
    exit 0
fi

missing=()
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")' \
    2>/dev/null || missing+=("python-gobject + gtk4 + libadwaita")
for cmd in parted mkfs.vfat 7z udisksctl pkexec; do
    command -v "$cmd" >/dev/null || missing+=("$cmd")
done
if [ ${#missing[@]} -gt 0 ]; then
    echo "Warning: missing dependencies: ${missing[*]}"
    echo "MUFUS will be installed anyway; see the README for the package list."
fi

mkdir -p "$BIN_DIR" "$APP_DIR"

cat > "$LAUNCHER" <<EOF
#!/bin/bash
exec "$REPO_DIR/run.sh" "\$@"
EOF
chmod +x "$LAUNCHER"

cat > "$DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Name=MUFUS
GenericName=Bootable USB Writer
Comment=MUFUS is not Rufus — flash ISOs to USB drives
Exec=$LAUNCHER
Icon=drive-removable-media
Terminal=false
Categories=Utility;
Keywords=usb;iso;flash;bootable;rufus;etcher;dd;
StartupWMClass=io.github.mufus.Mufus
StartupNotify=true
EOF

command -v update-desktop-database >/dev/null && update-desktop-database "$APP_DIR" || true
echo "MUFUS installed. Launch it from your app menu or run: mufus"
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) echo "Note: $BIN_DIR is not in your PATH." ;; esac
