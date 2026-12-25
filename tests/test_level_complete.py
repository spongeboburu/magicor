"""
The prompt after completing a level: next or retry, with the time, while
the escape menu keeps working.
"""

import pygame
import pytest

from magicor.states import StateData
from magicor.states.play import PlayMenuState, PlayState, formatTime
from magicor.states.title import findLevels


def complete(state):
    """Solve level 1 (kick the ice into the fire) and wait for the prompt."""
    state.controls.setKey(pygame.K_RIGHT)
    for _ in range(300):
        state.run()
        if state.fires.count() == 0:
            break
    state.controls.unsetKey(pygame.K_RIGHT)
    for _ in range(100):
        state.run()
        if state.complete:
            return state
    raise AssertionError("the level-complete prompt never came up")


def press(state, key, frames=1):
    state.controls.setKey(key)
    state.run()
    state.controls.unsetKey(key)
    for _ in range(frames - 1):
        state.run()


def finish(state):
    """Run the closing transition; return the state that follows."""
    for _ in range(30):
        state.run()
        following = state.next()
        if following is not state:
            return following
    raise AssertionError("the level never ended")


@pytest.fixture
def level1(play):
    def start():
        state = play("level-01.lvl")
        state.data.afterLevel = "next"  # fresh session
        return complete(state)

    return start


def test_next_is_the_default_and_plays_the_following_level(engine, level1):
    state = level1()
    assert state.complete.choice == "next"
    assert state.complete.lines()[0] == "level complete!"
    press(state, pygame.K_SPACE)
    following = finish(state)
    assert isinstance(following, PlayState)
    levels, _ = findLevels(engine.config)
    ids = [level.id for level in levels]
    assert following.level.id == ids[ids.index(state.level.id) + 1]
    # The level selector will open on it, even after a restart.
    assert engine.config["last-level"] == following.level.title
    assert state.data.lastLevel == following.level.id


def test_retry_replays_and_becomes_the_default(level1):
    state = level1()
    press(state, pygame.K_RIGHT)
    assert state.complete.choice == "retry"
    press(state, pygame.K_RETURN)
    following = finish(state)
    assert isinstance(following, PlayState)
    assert following.level is state.level
    assert following.data.afterLevel == "retry"
    # Next time, retry is preselected.
    for _ in range(20):
        following.run()
    complete(following)
    assert following.complete.choice == "retry"


def test_held_keys_do_not_choose(level1):
    """Keys still down from playing (or pressed in it) don't skip the prompt."""
    state = level1()
    state.controls.setKey(pygame.K_SPACE)
    state.complete.chosen = False
    state.controls.clear()  # as when the prompt appears
    for _ in range(10):
        state.run()
    assert not state.complete.chosen
    assert state.next() is state


def test_escape_menu_works_at_the_prompt(level1):
    state = level1()
    press(state, pygame.K_ESCAPE)
    menu = state.next()
    assert isinstance(menu, PlayMenuState)
    menu.run()
    press(menu, pygame.K_ESCAPE)
    assert menu.next() is state
    assert state.complete and not state.complete.chosen
    # And the prompt still answers afterwards.
    state.run()
    press(state, pygame.K_SPACE)
    assert state.complete.chosen


def test_the_level_holds_still_at_the_prompt(level1):
    state = level1()
    sprites = [s for g in (state.players, state.enemies, state.blocks) for s in g]
    before = [(s.x, s.y) for s in sprites]
    for _ in range(50):
        state.run()
    assert [(s.x, s.y) for s in sprites] == before
    assert not state.player.dead


def test_next_wraps_after_the_last_level(engine, play):
    levels, _ = findLevels(engine.config)
    state = play("level-01.lvl")
    state.level = levels[-1]
    assert state.nextLevelState().level.id == levels[0].id


def test_after_level_is_session_only():
    assert StateData().afterLevel == "next"


@pytest.mark.parametrize(
    "seconds, text",
    [(0, "0s"), (42, "42s"), (65, "1m 05s"), (3600 + 62, "1h 01m 02s")],
)
def test_format_time(seconds, text):
    assert formatTime(seconds) == text


@pytest.mark.parametrize(
    "seconds, best, new, expected",
    [
        (42, None, True, ["level complete!", "time 42s, a new best!"]),
        (65, 58, False, ["level complete!", "time 1m 05s, best 58s"]),
        (50, 58, True, ["level complete!", "time 50s, a new best!"]),
        (3662, 3599, False, ["level complete!", "time 1h 01m 02s", "best 59m 59s"]),
    ],
)
def test_prompt_text_fits_the_screen(level1, seconds, best, new, expected):
    prompt = level1().complete
    prompt.time, prompt.best, prompt.newBest = seconds, best or seconds, new
    lines = prompt.lines()
    assert lines == expected
    width = prompt.play.screen.get_width()
    assert all(prompt.text.getWidth(text) <= width for text in lines)
