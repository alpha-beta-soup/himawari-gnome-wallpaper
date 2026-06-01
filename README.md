# himawari-wallpaper

Sets your GNOME desktop wallpaper to the latest full-disk satellite image from
[Himawari-8/9](https://www.data.jma.go.jp/mscweb/en/himawari89/), updated every
10 minutes. Imagery is fetched from
[NICT's public Himawari Real-time Web](https://himawari8.nict.go.jp/) tile API.

Himawari is a Japanese geostationary meteorological satellite at 140.7°E,
giving a clear view of the western Pacific including New Zealand, Australia,
and East Asia. The image is visible-light Band 3 (0.64 µm), so it is dark on
the night side of Earth.

![example full-disk Himawari image](https://himawari8.nict.go.jp/img/D531106/1d/550/2024/01/01/000000_0_0.png)

## Requirements

- Linux with GNOME desktop
- Python 3.8+
- `requests` and `Pillow` Python packages (installed automatically by `install.sh`)
- systemd user session

## Install

```bash
git clone https://github.com/yourname/himawari-wallpaper.git
cd himawari-wallpaper
bash install.sh
```

`install.sh` will:
1. Install Python dependencies if missing
2. Copy the script to `~/.local/bin/`
3. Install the systemd service and timer to `~/.config/systemd/user/`
4. Enable the timer and fetch the first image immediately

## Uninstall

```bash
bash uninstall.sh
```

## How it works

`update-himawari-wallpaper.py` runs every 10 minutes via a systemd user timer.
Each run:

1. Calculates the most recent available image slot (Himawari publishes every
   10 minutes with ~20 minutes lag)
2. Downloads a 4×4 grid of 550 px tiles from NICT (16 requests, ~15 seconds)
3. Stitches them into a 2200×2200 px full-disk image
4. Saves it to `~/.cache/himawari/wallpaper.png`
5. Sets it as the GNOME wallpaper via `gsettings`

If the latest slot is not yet available, the script automatically tries the
previous slot (up to 4 attempts, i.e. up to 40 minutes back).

## Files

| File | Installed to |
|---|---|
| `update-himawari-wallpaper.py` | `~/.local/bin/` |
| `himawari-wallpaper.service` | `~/.config/systemd/user/` |
| `himawari-wallpaper.timer` | `~/.config/systemd/user/` |

## Logs

```bash
journalctl --user -u himawari-wallpaper.service -f
```

## Manual run

```bash
python3 ~/.local/bin/update-himawari-wallpaper.py
```

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE).
