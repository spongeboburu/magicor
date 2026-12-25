"""
Key bindings in config files.

Bindings are saved by key name ("up", "space", "left ctrl"), which reads
well and doesn't depend on SDL's keycode numbering. Configs from Magicor
1.x stored SDL 1.2 keycodes, whose numbers changed in SDL 2 for every key
that isn't plain ASCII (arrows, keypad, function keys, modifiers); those
are translated when read.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import pygame

# SDL 1.2 keycodes 256-322 that have SDL 2 equivalents. ASCII keycodes
# (below 128) are the same in both versions.
_SDL1_NAMES = {
    **{256 + i: "K_KP%d" % i for i in range(10)},
    266: "K_KP_PERIOD",
    267: "K_KP_DIVIDE",
    268: "K_KP_MULTIPLY",
    269: "K_KP_MINUS",
    270: "K_KP_PLUS",
    271: "K_KP_ENTER",
    272: "K_KP_EQUALS",
    273: "K_UP",
    274: "K_DOWN",
    275: "K_RIGHT",
    276: "K_LEFT",
    277: "K_INSERT",
    278: "K_HOME",
    279: "K_END",
    280: "K_PAGEUP",
    281: "K_PAGEDOWN",
    **{282 + i: "K_F%d" % (i + 1) for i in range(15)},
    300: "K_NUMLOCK",
    301: "K_CAPSLOCK",
    302: "K_SCROLLOCK",
    303: "K_RSHIFT",
    304: "K_LSHIFT",
    305: "K_RCTRL",
    306: "K_LCTRL",
    307: "K_RALT",
    308: "K_LALT",
    309: "K_RMETA",
    310: "K_LMETA",
    311: "K_LSUPER",
    312: "K_RSUPER",
    313: "K_MODE",
    315: "K_HELP",
    316: "K_PRINT",
    317: "K_SYSREQ",
    318: "K_BREAK",
    319: "K_MENU",
    320: "K_POWER",
    321: "K_EURO",
    322: "K_UNDO",
}
SDL1_KEYCODES = {
    code: getattr(pygame, name)
    for code, name in _SDL1_NAMES.items()
    if hasattr(pygame, name)
}


def fromConfig(value, default):
    """
    Turn a config value into a pygame keycode. Accepts key names,
    current keycodes and Magicor 1.x (SDL 1.2) keycodes. A missing or
    unknown value gives default; an explicitly empty one gives None.
    """
    if value is None:
        return None
    if isinstance(value, int):
        return SDL1_KEYCODES.get(value, value)
    try:
        return pygame.key.key_code(str(value))
    except ValueError:
        return default


def get(config, option, default):
    """The keycode bound to option ("key-up" etc.) in config."""
    if option not in config:
        return default
    return fromConfig(config[option], default)


def toConfig(keycode):
    """The value to save in a config file for keycode."""
    if keycode is None:
        return None
    name = pygame.key.name(keycode)
    # Number keys are named "0"-"9", which the config parser would read
    # back as (different) keycodes; their keycodes are stable, so use those.
    if not name or name.isdigit():
        return keycode
    return name
