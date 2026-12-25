"""Key bindings in config files, and the options menus that edit them."""

import pygame
import pytest

from magicor import ConfigDict, Controls, gamepad, keys, paths
from magicor.states.options import KeyOptionsState, MainOptionsState
from magicor.states.title import TitleState


@pytest.mark.parametrize(
    "value, expected",
    [
        ("up", pygame.K_UP),  # saved by name
        ("left ctrl", pygame.K_LCTRL),
        (pygame.K_UP, pygame.K_UP),  # current keycode
        (273, pygame.K_UP),  # Magicor 1.x / SDL 1.2 keycodes
        (276, pygame.K_LEFT),
        (306, pygame.K_LCTRL),
        (32, pygame.K_SPACE),  # ASCII is the same in SDL 1 and 2
        (pygame.K_1, pygame.K_1),
        ("no such key", pygame.K_HOME),  # falls back to the default
        (None, None),  # explicitly unbound
    ],
)
def test_key_from_config(engine, value, expected):
    assert keys.fromConfig(value, pygame.K_HOME) == expected


@pytest.mark.parametrize(
    "keycode",
    [pygame.K_UP, pygame.K_SPACE, pygame.K_a, pygame.K_1, pygame.K_8, pygame.K_LCTRL],
)
def test_key_config_round_trip(engine, keycode):
    """A binding saved to a config file reads back as the same key."""
    saved = ConfigDict.parse("key-up = %s\n" % keys.toConfig(keycode))
    assert keys.get(saved, "key-up", None) == keycode


def test_rebind_key_and_save(engine, monkeypatch):
    config = engine.config
    previous = TitleState(config, None, engine.screen, False)
    state = KeyOptionsState(config, previous.data, engine.screen, previous)

    # Select "up", start binding, press "w".
    state.activateOption(0)
    state.controls.setKey(pygame.K_w)
    state.run()
    assert config["key-up"] == "w"
    assert state.controls.keys[pygame.K_w] == "keyUp"

    # Leaving the options saves the player's config file.
    state.controls.setKey(pygame.K_ESCAPE)
    state.control()
    saved = ConfigDict.parseFile(str(paths.user_config()))
    assert saved["key-up"] == "w"
    config["key-up"] = "up"


def test_main_options_toggles(engine):
    config = engine.config
    previous = TitleState(config, None, engine.screen, False)
    state = MainOptionsState(config, previous.data, engine.screen, previous)
    for i, (option, _) in enumerate(state.options):
        if option.title in ("eyecandy", "fullscreen"):
            state.activateOption(i)
            state.activateOption(i)
        state.run()


# --- Gamepads -------------------------------------------------------------


class FakeController:
    """Stands in for pygame._sdl2.controller.Controller."""

    def __init__(self, buttons=(), axes=None):
        self.buttons = {gamepad.BUTTONS[b] for b in buttons}
        self.axes = {gamepad.AXES[a]: v for a, v in (axes or {}).items()}

    def get_button(self, button):
        return button in self.buttons

    def get_axis(self, axis):
        return self.axes.get(axis, 0)


@pytest.fixture
def pad(engine, monkeypatch):
    """Turn gamepad support on with a fake controller; returns a setter."""
    monkeypatch.setitem(engine.config, "joystick", 1)
    current = {"controller": FakeController()}
    monkeypatch.setattr(
        engine.resources, "getController", lambda: current["controller"]
    )

    def use(controller):
        current["controller"] = controller

    return use


def test_joy_input_triggers_once_per_press():
    controls = Controls({}, {"a": "joyAction", "dpup": "joyUp"})
    controls.setJoyInput("a", True)
    assert controls.action and controls.joyState == "a"
    controls.clear()
    controls.setJoyInput("a", True)  # still held: no new press
    assert not controls.action
    controls.setJoyInput("a", False)
    controls.setJoyInput("a", True)  # pressed again
    assert controls.action


def test_left_stick_works_like_dpad():
    controls = Controls({}, {"dpup": "joyUp"})
    controls.setJoyInput("lefty neg", True)
    assert controls.up
    controls.setJoyInput("lefty neg", False)
    assert not controls.up


@pytest.mark.parametrize(
    "value, expected",
    [
        ("a", "a"),
        ("leftx neg", "leftx neg"),
        ("axis 5 neg", "dpup"),  # raw joystick binding from Magicor 1.x
        ("button 0", "dpup"),
        (None, None),  # explicitly unbound
    ],
)
def test_gamepad_binding_from_config(value, expected):
    assert gamepad.get(ConfigDict({"joy-up": value}), "joy-up") == expected


def test_gamepad_defaults():
    assert gamepad.get(ConfigDict(), "joy-action") == "a"
    assert gamepad.get(ConfigDict(), "joy-escape") == "back"


def test_held_dpad_moves_menu_once(engine, pad):
    title = TitleState(engine.config, None, engine.screen, False)
    title.controls.clear()
    pad(FakeController(buttons=["dpdown"]))
    for _ in range(10):
        title.eventJoystick()
        title.run()
    assert title.selected == 1  # "options", not cycling on to "quit"
    pad(FakeController())


def test_resting_triggers_and_drift_do_nothing(engine, pad):
    """A pad whose triggers rest fully pressed, or whose stick drifts."""
    title = TitleState(engine.config, None, engine.screen, False)
    title.controls.clear()
    pad(
        FakeController(
            axes={"leftx": 2441, "lefty": -129, "triggerleft": 0, "triggerright": 0}
        )
    )
    for _ in range(10):
        title.eventJoystick()
        title.run()
    assert title.selected == 0
    assert not (title.controls.up or title.controls.down)
    pad(FakeController())


def test_volumes_default_to_full(engine):
    """Without sound_vol/music_vol in any config file, sounds and music play
    at full volume (they used to default to 0: silent for new players)."""
    from magicor import GameEngine, getConfig

    config = getConfig([str(paths.default_config())])
    config["music"] = 0
    config["sound"] = 0
    config["joystick"] = 0
    assert "sound_vol" not in config and "music_vol" not in config
    fresh = GameEngine(config)
    assert fresh.resources.soundVol == 100
    assert fresh.resources.musicVol == 100
