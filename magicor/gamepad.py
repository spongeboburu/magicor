"""
Gamepad input through SDL2's game controller API.

Only devices SDL recognizes as game controllers are used, so keyboards,
mice and other gadgets that also show up as joysticks are ignored, and
every pad gets the same layout: inputs are named after the buttons of a
standard gamepad ("a", "start", "dpup") and stick or trigger directions
("leftx neg", "lefty pos"). Bindings in config files use these names.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import pygame

try:
    from pygame._sdl2 import controller as sdl_controller
except ImportError:  # a pygame built without it, e.g. for the browser
    sdl_controller = None

BUTTONS = {
    "a": pygame.CONTROLLER_BUTTON_A,
    "b": pygame.CONTROLLER_BUTTON_B,
    "x": pygame.CONTROLLER_BUTTON_X,
    "y": pygame.CONTROLLER_BUTTON_Y,
    "back": pygame.CONTROLLER_BUTTON_BACK,
    "guide": pygame.CONTROLLER_BUTTON_GUIDE,
    "start": pygame.CONTROLLER_BUTTON_START,
    "leftstick": pygame.CONTROLLER_BUTTON_LEFTSTICK,
    "rightstick": pygame.CONTROLLER_BUTTON_RIGHTSTICK,
    "leftshoulder": pygame.CONTROLLER_BUTTON_LEFTSHOULDER,
    "rightshoulder": pygame.CONTROLLER_BUTTON_RIGHTSHOULDER,
    "dpup": pygame.CONTROLLER_BUTTON_DPAD_UP,
    "dpdown": pygame.CONTROLLER_BUTTON_DPAD_DOWN,
    "dpleft": pygame.CONTROLLER_BUTTON_DPAD_LEFT,
    "dpright": pygame.CONTROLLER_BUTTON_DPAD_RIGHT,
}
AXES = {
    "leftx": pygame.CONTROLLER_AXIS_LEFTX,
    "lefty": pygame.CONTROLLER_AXIS_LEFTY,
    "rightx": pygame.CONTROLLER_AXIS_RIGHTX,
    "righty": pygame.CONTROLLER_AXIS_RIGHTY,
    "triggerleft": pygame.CONTROLLER_AXIS_TRIGGERLEFT,
    "triggerright": pygame.CONTROLLER_AXIS_TRIGGERRIGHT,
}
INPUTS = frozenset(
    list(BUTTONS)
    + ["%s %s" % (axis, direction) for axis in AXES for direction in ("neg", "pos")]
)

# An axis counts as pushed past half its travel (axes run -32768..32767).
DEADZONE = 16384

# Default binding for each config option.
DEFAULTS = {
    "joy-up": "dpup",
    "joy-down": "dpdown",
    "joy-left": "dpleft",
    "joy-right": "dpright",
    "joy-action": "a",
    "joy-escape": "back",
    "joy-start": "start",
}

# The left stick always works like the d-pad, whatever the d-pad is bound to.
STICK_AS_DPAD = {
    "lefty neg": "dpup",
    "lefty pos": "dpdown",
    "leftx neg": "dpleft",
    "leftx pos": "dpright",
}


def init():
    pygame.joystick.init()
    if sdl_controller:
        sdl_controller.init()


def findController():
    """Open the first connected game controller, or return None."""
    if not sdl_controller or not sdl_controller.get_init():
        return None
    for i in range(pygame.joystick.get_count()):
        if sdl_controller.is_controller(i):
            return sdl_controller.Controller(i)
    return None


def get(config, option):
    """
    The input bound to option ("joy-up" etc.) in config. Values that
    aren't gamepad inputs, such as the raw joystick axes Magicor 1.x
    saved ("axis 5 neg"), give the default; an empty value means unbound.
    """
    if option not in config:
        return DEFAULTS[option]
    value = config[option]
    if value is None or value in INPUTS:
        return value
    return DEFAULTS[option]


def readInputs(controller):
    """Map every input name to whether it is pressed right now."""
    pressed = {name: bool(controller.get_button(b)) for name, b in BUTTONS.items()}
    for name, axis in AXES.items():
        value = controller.get_axis(axis)
        pressed["%s neg" % name] = value < -DEADZONE
        pressed["%s pos" % name] = value > DEADZONE
    return pressed
