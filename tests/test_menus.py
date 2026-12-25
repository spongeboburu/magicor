"""The splash screen and title menu respond to input as expected."""

import pygame
import pytest

from magicor.states.intro import CopyrightNoticeState
from magicor.states.title import TitleState


def run(state, frames):
    for _ in range(frames):
        state.run()
        state = state.next()
        if state is None:
            break
    return state


@pytest.mark.parametrize(
    "key", [pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN, pygame.K_a]
)
def test_any_key_skips_splash_to_title(engine, key):
    splash = CopyrightNoticeState(engine.config, None, engine.screen)
    splash.controls.setKey(key)  # pressed and held
    title = run(splash, 1)
    assert isinstance(title, TitleState)
    # The title menu must not act on the same press.
    after = run(title, 10)
    assert after is title, "the splash key press leaked into the title menu"
    assert title.selected == 0
    title.controls.unsetKey(key)


def test_gamepad_button_skips_splash(engine):
    splash = CopyrightNoticeState(engine.config, None, engine.screen)
    splash.controls.joystick["a"] = "joyAction"
    splash.controls.setJoyInput("a", True)
    title = run(splash, 1)
    assert isinstance(title, TitleState)
    assert run(title, 10) is title
    assert title.selected == 0
    title.controls.setJoyInput("a", False)


def test_click_skips_splash(engine):
    splash = CopyrightNoticeState(engine.config, None, engine.screen)
    splash.eventMouseButtonDown(None)
    assert isinstance(run(splash, 1), TitleState)


def _select(engine, data=None):
    from magicor.states.title import LevelSelectState

    return LevelSelectState(engine.config, data, engine.screen)


def _start(state):
    state.controls.setKey(pygame.K_RETURN)
    state.run()
    state.controls.unsetKey(pygame.K_RETURN)
    return state.next()


def test_level_select_remembers_last_started_level(engine):
    state = _select(engine)
    for _ in range(3):
        state.controls.setKey(pygame.K_DOWN)
        state.run()
        state.controls.unsetKey(pygame.K_DOWN)
        for _ in range(3):
            state.run()
    started = state.levels[state.selected]
    assert type(_start(state)).__name__ == "PlayState"
    assert engine.config["last-level"] == started.title

    # A fresh run (no session data), with the config read back from disk.
    from magicor import getConfig, paths

    saved = getConfig([str(paths.user_config())])
    assert saved["last-level"] == started.title
    fresh = _select(engine)
    assert fresh.levels[fresh.selected].title == started.title


def test_level_select_without_history_starts_at_an_untried_level(engine):
    engine.config.pop("last-level", None)
    state = _select(engine)
    level = state.levels[state.selected]
    assert not engine.config.getInt("time_" + level.title)


@pytest.mark.parametrize("eyecandy", [0, 1])
def test_level_select_list_window(engine, eyecandy):
    """The list shows many levels, keeps the selection centred, no gaps."""
    engine.config["eyecandy"] = eyecandy
    state = _select(engine)
    rows = state.listRows()
    assert rows >= 20
    last = len(state.levels) - 1
    for selected, first in (
        (0, 0),  # at the top: no blank rows above
        (rows // 2 + 5, 5),  # in the middle: centred
        (last, last + 1 - rows),  # at the end: no blank rows below
    ):
        state.selected = selected
        state.loaded = False
        state.updateInfo()
        assert state.firstRow() == first
        state.run()  # draws without trouble


def _press(state, key, frames=1):
    """Press a key for one frame, release it, then run some more frames."""
    state.controls.setKey(key)
    state = run(state, 1)
    if state is not None:
        state.controls.unsetKey(key)
        state = run(state, frames)
    return state


def _title(engine):
    title = TitleState(engine.config, None, engine.screen, startMusic=False)
    title.shutter = 0
    return title


def test_escape_on_title_asks_before_quitting(engine):
    title = _title(engine)
    assert _press(title, pygame.K_ESCAPE) is title, "escape quit without asking"
    assert title.quitPrompt and title.quitPrompt.choice == "no"
    # Enter on the default "no" closes the prompt; the menu is back.
    assert _press(title, pygame.K_RETURN) is title
    assert title.quitPrompt is None
    assert title.selected == 0, "the prompt's key press moved the menu"


def test_escape_cancels_the_quit_prompt(engine):
    title = _title(engine)
    _press(title, pygame.K_ESCAPE)
    assert _press(title, pygame.K_ESCAPE) is title
    assert title.quitPrompt is None


def test_quit_menu_item_asks_then_quits(engine):
    title = _title(engine)
    title.selected = [s[0] for s in title.selectors].index("Quit")
    assert _press(title, pygame.K_RETURN) is title, "quit without asking"
    assert title.quitPrompt
    _press(title, pygame.K_LEFT)
    assert title.quitPrompt.choice == "yes"
    assert _press(title, pygame.K_RETURN) is None


def test_no_quit_or_fullscreen_in_a_browser(engine, monkeypatch):
    import magicor
    from magicor.states.options import MainOptionsState

    monkeypatch.setattr(magicor, "IN_BROWSER", True)
    title = _title(engine)
    assert "Quit" not in [s[0] for s in title.selectors]
    assert _press(title, pygame.K_ESCAPE) is title
    assert title.quitPrompt is None, "a browser tab can't quit"
    options = MainOptionsState(engine.config, None, engine.screen, title)
    assert "fullscreen" not in [o.title for o, _ in options.options]


def test_game_menu_quit_asks_first(engine, play):
    from magicor.states.play import PlayMenuState

    state = play("level-01.lvl")
    menu = PlayMenuState(engine.config, None, engine.screen, state)
    menu.selected = [s[0] for s in menu.selectors].index("quit")
    assert _press(menu, pygame.K_RETURN) is menu, "quit without asking"
    assert menu.quitPrompt
    # Escape answers "no": back to the game menu, not out of it.
    assert _press(menu, pygame.K_ESCAPE) is menu
    assert menu.quitPrompt is None
    _press(menu, pygame.K_RETURN)
    _press(menu, pygame.K_LEFT)
    assert _press(menu, pygame.K_RETURN) is None


def test_no_quit_in_the_browser_game_menu(engine, play, monkeypatch):
    import magicor
    from magicor.states.play import PlayMenuState

    monkeypatch.setattr(magicor, "IN_BROWSER", True)
    state = play("level-01.lvl")
    menu = PlayMenuState(engine.config, None, engine.screen, state)
    assert "quit" not in [s[0] for s in menu.selectors]


@pytest.mark.parametrize("key", [pygame.K_RETURN, pygame.K_ESCAPE])
def test_start_or_escape_opens_the_game_menu(engine, play, key):
    from magicor.states.play import PlayMenuState

    state = play("level-01.lvl")
    menu = _press(state, key, 0)
    assert isinstance(menu, PlayMenuState)
    assert menu.selectors[menu.selected][0] == "continue"


def test_start_twice_resumes_the_level(engine, play):
    state = play("level-01.lvl")
    menu = _press(state, pygame.K_RETURN, 0)
    assert _press(menu, pygame.K_RETURN, 0) is state, "start twice left the level"
    assert state.next() is state
    assert not state.player.dead


def test_gamepad_start_opens_the_game_menu(engine, play):
    from magicor.states.play import PlayMenuState

    state = play("level-01.lvl")
    state.controls.joystick["start"] = "joyStart"
    state.controls.setJoyInput("start", True)
    menu = run(state, 1)
    state.controls.setJoyInput("start", False)
    assert isinstance(menu, PlayMenuState)
