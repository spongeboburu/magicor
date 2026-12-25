"""
Headless smoke tests: every bundled level loads and survives being
played with scripted input, and the menus can be walked through.

These don't judge whether the game plays *well*; they catch crashes
such as float tile indices, Python 2 leftovers and pygame API drift.
"""

import itertools

import pygame
import pytest

from magicor import paths
from magicor.level import Level
from magicor.states import ErrorState
from magicor.states.intro import CopyrightNoticeState
from magicor.states.play import PlayState
from magicor.states.title import LevelSelectState

LEVEL_FILES = sorted(paths.data_dir().glob("levels/**/*.lvl"))
FRAMES = 300

# A loop of (key, frames held) that walks, climbs and casts ice both ways.
SCRIPT = [
    (pygame.K_RIGHT, 20),
    (pygame.K_SPACE, 1),
    (None, 10),
    (pygame.K_UP, 4),
    (pygame.K_LEFT, 30),
    (pygame.K_SPACE, 1),
    (None, 10),
    (pygame.K_DOWN, 4),
    (pygame.K_RIGHT, 8),
    (pygame.K_SPACE, 1),
]


def scripted_keys():
    """Yield the key held down on each frame, forever."""
    for key, frames in itertools.cycle(SCRIPT):
        for _ in range(frames):
            yield key


def run_frames(state, frames, keys=None):
    """Run a state machine like GameEngine.start does, without a clock."""
    held = None
    for _ in range(frames):
        if keys is not None:
            key = next(keys)
            if key != held:
                if held is not None:
                    state.controls.unsetKey(held)
                if key is not None:
                    state.controls.setKey(key)
                held = key
        state.run()
        state = state.next()
        if state is None:
            break
    return state


def load_level(path):
    level = Level(path.read_text(encoding="utf-8"))
    level.theme = path.parent.name
    return level


def test_levels_found():
    assert len(LEVEL_FILES) >= 80


@pytest.mark.parametrize(
    "path", LEVEL_FILES, ids=lambda p: str(p.relative_to(paths.data_dir() / "levels"))
)
def test_level_parses(path):
    level = load_level(path)
    assert level.title
    assert level.tiles


@pytest.mark.parametrize(
    "path", LEVEL_FILES, ids=lambda p: str(p.relative_to(paths.data_dir() / "levels"))
)
def test_level_plays(engine, path):
    resources = engine.resources
    resources.clearLevelResources()
    resources.addLevelResources(str(path))
    state = PlayState(
        engine.config, None, engine.screen, load_level(path), LevelSelectState
    )
    assert state.next() is state, "level failed to initialize"
    final = run_frames(state, FRAMES, scripted_keys())
    assert not isinstance(final, ErrorState)


def test_menus(engine):
    """Intro -> title -> level select -> first level, pressing start."""
    state = CopyrightNoticeState(engine.config, None, engine.screen)
    for expected in ("TitleState", "LevelSelectState", "PlayState"):
        state.controls.setKey(pygame.K_RETURN)
        for _ in range(10):
            state.run()
            state = state.next()
            if type(state).__name__ == expected:
                break
        assert type(state).__name__ == expected
        state.controls.clear()
        state = run_frames(state, 20)


def test_below_the_level_is_empty():
    """Sprites falling out of an open-bottomed level may look below it."""
    level = load_level(paths.data_dir() / "levels/space/space-08.lvl")
    assert level[1, level.height] is None
    assert level[1, level.height + 3] is None
