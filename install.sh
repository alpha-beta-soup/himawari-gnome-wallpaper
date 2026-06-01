#!/usr/bin/env bash
# Install himawari-wallpaper: copies files to their runtime locations,
# enables the systemd user timer, and runs the script immediately.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Dependencies
if ! python3 -c "import PIL" &>/dev/null; then
    echo "Installing Pillow..."
    pip install --quiet pillow
fi

if ! python3 -c "import requests" &>/dev/null; then
    echo "Installing requests..."
    pip install --quiet requests
fi

# Copy files
mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user"
install -m 755 "$SCRIPT_DIR/update-himawari-wallpaper.py" "$HOME/.local/bin/"
install -m 644 "$SCRIPT_DIR/himawari-wallpaper.service" "$HOME/.config/systemd/user/"
install -m 644 "$SCRIPT_DIR/himawari-wallpaper.timer"   "$HOME/.config/systemd/user/"

# Enable timer
systemctl --user daemon-reload
systemctl --user enable --now himawari-wallpaper.timer

# Run immediately
echo "Fetching first image..."
python3 "$HOME/.local/bin/update-himawari-wallpaper.py"

echo "Done. Wallpaper will update every 10 minutes."
echo "Logs: journalctl --user -u himawari-wallpaper.service"
