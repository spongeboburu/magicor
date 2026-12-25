"""
Magicor, the puzzle game. Run with:  python -m magicor

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import argparse
import sys

import pygame

from magicor import GameEngine, getConfig, parse_printkeys, paths
from magicor.states.intro import CopyrightNoticeState


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="magicor",
        description="Magicor, a puzzle game: push ice blocks into fires.",
    )
    parser.add_argument(
        "-c",
        "--config",
        metavar="PATH",
        default=str(paths.default_config()),
        help="default settings file to read before the player's own "
        "(default: the bundled default.conf)",
    )
    parser.add_argument(
        "-j",
        "--joystick",
        type=int,
        metavar="0|1",
        help="enable/disable gamepad support",
    )
    parser.add_argument(
        "-m", "--music", type=int, metavar="0|1", help="enable/disable music"
    )
    parser.add_argument(
        "-s", "--sound", type=int, metavar="0|1", help="enable/disable sound"
    )
    parser.add_argument(
        "-f", "--fullscreen", type=int, metavar="0|1", help="enable/disable fullscreen"
    )
    parser.add_argument(
        "-d",
        "--dev",
        type=int,
        dest="devmode",
        metavar="0|1",
        help="enable developer keys and levels",
    )
    parser.add_argument(
        "-k",
        "--keysprintdbg",
        dest="printkeys",
        default="",
        metavar="KEYS",
        help="keys that enable selective printing of debug info, separated by ':'",
    )
    return parser.parse_args(argv)


def require_pygame_ce():
    """Exit with a helpful message unless pygame-ce is the pygame in use."""
    if not getattr(pygame, "IS_CE", False):
        sys.exit(
            "Magicor needs pygame-ce (found pygame %s). Install it with "
            "'pip install pygame-ce', or run the game with the project's venv: "
            "'.venv/bin/python -m magicor'." % pygame.version.ver
        )


def setup(argv=None):
    """Read the options and settings; returns the engine and first state."""
    options = parse_args(argv)
    require_pygame_ce()
    paths.migrate_legacy_user_dir()
    conf = getConfig([options.config, str(paths.user_config())])

    if options.joystick is not None:
        conf["joystick"] = bool(options.joystick)
    if options.music is not None:
        conf["music"] = options.music
    if options.sound is not None:
        conf["sound"] = options.sound
    if options.fullscreen is not None:
        conf["fullscreen"] = bool(options.fullscreen)
    if options.devmode is not None:
        conf["devmode"] = bool(options.devmode)
    parse_printkeys(options.printkeys)

    gameEngine = GameEngine(conf)
    return gameEngine, CopyrightNoticeState(conf, None, gameEngine.screen)


def main(argv=None):
    gameEngine, state = setup(argv)
    gameEngine.start(state)


async def main_async(argv=None):
    """The same, for running inside an event loop (the browser build)."""
    gameEngine, state = setup(argv)
    await gameEngine.run(state)


if __name__ == "__main__":
    main()
