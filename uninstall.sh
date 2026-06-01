#!/usr/bin/env bash
# Remove himawari-wallpaper from this machine.
set -euo pipefail

systemctl --user disable --now himawari-wallpaper.timer 2>/dev/null || true
systemctl --user disable --now himawari-wallpaper.service 2>/dev/null || true
systemctl --user daemon-reload

rm -f "$HOME/.local/bin/update-himawari-wallpaper.py"
rm -f "$HOME/.config/systemd/user/himawari-wallpaper.service"
rm -f "$HOME/.config/systemd/user/himawari-wallpaper.timer"
rm -rf "$HOME/.cache/himawari"

echo "Uninstalled. Your previous wallpaper settings are unchanged."
