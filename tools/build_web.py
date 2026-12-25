"""
Build the browser version of Magicor with pygbag (pip install pygbag).

pygbag packs a folder with a main.py, so this copies just the game into
build/magicor, adds a main.py and runs pygbag on it. Without options it
builds and serves the game at http://localhost:8000; any options are
passed on to pygbag, e.g. --build to only build (into
build/magicor/build/web).

The browser's SDL_mixer can't play the XM music, so the copy gets OGG
renderings of it instead, made with ffmpeg (which needs libopenmpt, as
most ffmpeg builds have). The desktop game keeps the XM files.

    .venv/bin/python tools/build_web.py [pygbag options]
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "build" / "magicor"  # pygbag names the app after it
ICON = ROOT / "magicor" / "data" / "images" / "icon.png"

# pygbag decides what to load from main.py's own imports, so pygame has to
# be imported here, not just inside the game.
MAIN = """\
import asyncio

import pygame  # noqa: F401

from magicor.__main__ import main_async

asyncio.run(main_async([]))
"""

# Vorbis quality 4 (about 112 kbps): smaller than the XM files in total.
OGG_QUALITY = "4"


def convert_music(folder):
    """Replace every .xm file under folder with an .ogg rendering."""
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed to convert the music for the browser.")
    tracks = sorted(folder.rglob("*.xm"))
    for i, xm in enumerate(tracks, 1):
        print("music %d/%d: %s" % (i, len(tracks), xm.relative_to(folder)))
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(xm),
                "-c:a",
                "libvorbis",
                "-q:a",
                OGG_QUALITY,
                "-y",
                str(xm.with_suffix(".ogg")),
            ],
            check=True,
        )
        xm.unlink()


def main():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    shutil.copytree(
        ROOT / "magicor",
        STAGE / "magicor",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "editor"),
    )
    convert_music(STAGE / "magicor" / "data")
    (STAGE / "main.py").write_text(MAIN, encoding="utf-8")
    command = [
        sys.executable,
        "-m",
        "pygbag",
        "--title",
        "Magicor",
        "--width",
        "800",
        "--height",
        "600",
        # Keep the sound effects as .wav: pygbag's optimizer would make them
        # .ogg, which the game would then take for music. pygbag warns that
        # .wav is unsupported, but SDL_mixer decodes it itself and it plays.
        "--no_opt",
        "--disable-sound-format-error",
        # Let the tab close without an "are you sure?" popup.
        "--can_close",
        "1",
        "--icon",
        str(ICON),
        *sys.argv[1:],
        str(STAGE),
    ]
    sys.exit(subprocess.call(command))


if __name__ == "__main__":
    main()
