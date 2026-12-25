"""
Where Magicor finds its bundled data and keeps the player's own files.

Bundled data lives inside the package, so the game runs straight from a
checkout or an unpacked zip as well as from an installed package. The
player's settings, best times and any custom levels live in the
platform's usual per-user location.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import os
import shutil
import sys
import warnings
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent

# Where Magicor 1.x kept its user files on every platform.
LEGACY_USER_DIR = Path.home() / ".magicor"


def data_dir():
    """Directory with the bundled levels, sprites, music and sounds."""
    return PACKAGE_DIR / "data"


def default_config():
    """The bundled config file with the default settings."""
    return PACKAGE_DIR / "default.conf"


def user_dir():
    """Per-user directory for settings, best times and custom levels."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "magicor"


def user_config():
    """The player's own config file, which overrides the defaults."""
    return user_dir() / "magicor.conf"


def migrate_legacy_user_dir():
    """Copy an old ~/.magicor over to the new user directory, once."""
    new = user_dir()
    if new.exists() or not LEGACY_USER_DIR.is_dir():
        return
    try:
        shutil.copytree(LEGACY_USER_DIR, new)
        print("copied old settings from %s to %s" % (LEGACY_USER_DIR, new))
    except OSError as e:
        warnings.warn("could not copy old settings from %s: %s" % (LEGACY_USER_DIR, e))
