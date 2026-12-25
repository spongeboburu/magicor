"""
Shared fixtures: a headless game engine with the bundled data.

The engine is set up once per session because the game keeps its
config and resources as module-level singletons.
"""

import os
import tempfile

# Headless SDL, and keep tests away from the player's real settings.
# This must happen before pygame is imported.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="magicor-test-")
os.environ["APPDATA"] = os.environ["XDG_CONFIG_HOME"]

import pytest  # noqa: E402

from magicor import GameEngine, getConfig, paths  # noqa: E402
from magicor.level import Level  # noqa: E402
from magicor.states.play import PlayState  # noqa: E402
from magicor.states.title import LevelSelectState  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    config = getConfig([str(paths.default_config())])
    config["music"] = 0
    config["sound"] = 0
    config["joystick"] = 0
    config["devmode"] = True  # also load the _test levels
    return GameEngine(config)


@pytest.fixture
def play(engine):
    """Start a level by file name and run it past its fade-in."""

    def start(name):
        path = paths.data_dir() / "levels" / name
        engine.resources.clearLevelResources()
        engine.resources.addLevelResources(str(path))
        level = Level(path.read_text(encoding="utf-8"))
        state = PlayState(engine.config, None, engine.screen, level, LevelSelectState)
        for _ in range(20):
            state.run()
        assert state.player is not None
        settle(state)
        return state

    return start


def settle(state, frames=60):
    """Run until the player can take a new step (or frames run out)."""
    for _ in range(frames):
        state.run()
        player = state.player
        if player.canMove() and player.isDone() and not state.blocks.isMoving():
            return
    raise AssertionError("player never came to rest")
