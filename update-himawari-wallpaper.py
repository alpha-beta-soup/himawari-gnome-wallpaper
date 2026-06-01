#!/usr/bin/env python3
"""
Download the latest Himawari-8/9 full-disk satellite image and set it as the
GNOME desktop wallpaper.  Tiles come from NICT's public Himawari Real-time Web.

Himawari updates every 10 min; images are available ~20 min after observation.
A 4×4 tile grid is fetched (2200×2200 px), then the disk is cropped tight and
the background saved to ~/.cache/himawari/wallpaper.png.
"""

import logging
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
NICT_BASE = "https://himawari8.nict.go.jp/img/D531106"
ZOOM = 4          # 4×4 grid → 2200×2200 px total (each tile is 550 px)
TILE_PX = 550
DELAY_MIN = 20    # images lag observation by ~20 min
TIMEOUT = 30      # per-tile HTTP timeout (s)
RETRIES = 3       # attempts per tile

CACHE_DIR = Path.home() / ".cache" / "himawari"
OUTPUT = CACHE_DIR / "wallpaper.png"

# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("himawari")


def latest_image_time() -> datetime:
    """Most recent 10-min slot that should be available on NICT."""
    now = datetime.now(timezone.utc) - timedelta(minutes=DELAY_MIN)
    return now.replace(minute=(now.minute // 10) * 10, second=0, microsecond=0)


def fetch_tile(session: requests.Session, time_str: str, row: int, col: int) -> Image.Image:
    # NICT tile naming is _{x}_{y} i.e. col-first, row-second
    url = f"{NICT_BASE}/{ZOOM}d/{TILE_PX}/{time_str}_{col}_{row}.png"
    for attempt in range(1, RETRIES + 1):
        try:
            r = session.get(url, timeout=TIMEOUT)
            r.raise_for_status()
            img = Image.open(BytesIO(r.content))
            # NICT returns a 1×1 grey placeholder when the slot is not ready yet
            if img.size == (1, 1):
                raise ValueError("placeholder tile — slot not ready")
            return img
        except Exception as exc:
            log.warning("tile %d,%d attempt %d failed: %s", row, col, attempt, exc)
            if attempt == RETRIES:
                raise
    raise RuntimeError("unreachable")


def build_full_disk(dt: datetime) -> Image.Image:
    time_str = dt.strftime("%Y/%m/%d/%H%M%S")
    canvas = Image.new("RGB", (ZOOM * TILE_PX, ZOOM * TILE_PX))
    total = ZOOM * ZOOM
    with requests.Session() as session:
        session.headers["User-Agent"] = "HimawariWallpaper/1.0 (personal desktop use)"
        for row in range(ZOOM):
            for col in range(ZOOM):
                n = row * ZOOM + col + 1
                log.info("tile %2d/%d  (row %d, col %d)", n, total, row, col)
                tile = fetch_tile(session, time_str, row, col)
                canvas.paste(tile, (col * TILE_PX, row * TILE_PX))
    return canvas


def set_gnome_wallpaper(path: Path) -> None:
    uri = path.as_uri()
    settings = [
        ("picture-uri", uri),
        ("picture-uri-dark", uri),
        ("picture-options", "scaled"),
        ("primary-color", "#000000"),
        ("secondary-color", "#000000"),
    ]
    for key, value in settings:
        subprocess.run(
            ["gsettings", "set", "org.gnome.desktop.background", key, value],
            check=True,
        )


def main() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    dt = latest_image_time()
    log.info("Fetching Himawari image for %s UTC", dt.strftime("%Y-%m-%d %H:%M"))

    # Try the latest slot; if not ready yet, fall back one 10-min step
    for backoff in range(4):
        candidate = dt - timedelta(minutes=10 * backoff)
        log.info("Trying slot %s UTC (backoff=%d)", candidate.strftime("%H:%M"), backoff)
        try:
            img = build_full_disk(candidate)
            break
        except Exception as exc:
            log.warning("Slot failed: %s — trying earlier slot", exc)
    else:
        log.error("Could not fetch any recent Himawari image; giving up.")
        sys.exit(1)

    img.save(OUTPUT, optimize=True)
    log.info("Saved  → %s  (%d×%d px)", OUTPUT, *img.size)

    set_gnome_wallpaper(OUTPUT)
    log.info("Wallpaper updated.")


if __name__ == "__main__":
    main()
