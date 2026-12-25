"""
The main magicor package.

Contains the base types for sprites, maps and the
game itself.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import asyncio
import os
import sys
import textwrap
import warnings

import pygame
from pygame.locals import *

from magicor import gamepad, paths
from magicor.resources import getResources

_CONFIG = None
# Running in a web browser (the pygbag build): there is no quitting the
# program, nor a fullscreen of its own.
IN_BROWSER = sys.platform == "emscripten"

g_groups = {}
g_printkeys = {}
g_devflags = {"F5": False, "F6": False, "F7": False, "F8": False}


def toggle_devflag(key):
    global g_devflags
    if key in g_devflags:
        g_devflags[key] = not g_devflags[key]


def dbgPrint(key, cond, *args):
    global g_printkeys
    if cond and key in g_printkeys:
        print(args)


def parse_printkeys(s):
    global g_printkeys
    kl = s.split(":")
    for k in kl:
        g_printkeys[k] = True
        print("In parse printkeys: found key:>%s<" % k)


def set_group(key, val):
    global g_groups
    g_groups[key] = val


class Text:
    TEXT_INDEX = "abcdefghijklmnopqrstuvwxyz0123456789.,!?"

    def __init__(self, surface, font, maxWidth=None):
        self.setSurface(surface, maxWidth)
        self.setFont(font)

    def setSurface(self, surface, maxWidth=None):
        self.surface = surface
        if maxWidth:
            self.maxWidth = maxWidth
        else:
            self.maxWidth = surface.get_width()

    def setFont(self, font):
        self.font = font
        self.width = self.font.get_width() // len(self.TEXT_INDEX)
        self.height = self.font.get_height()

    def getWidth(self, s):
        width = self.font.get_width() // len(self.TEXT_INDEX)
        return width * len(s)

    def draw(self, s, x, y, wrap=True):
        s = s.lower()
        srcr = pygame.Rect((0, 0, self.width, self.height))
        if wrap:
            ss = textwrap.wrap(s, self.maxWidth // self.width)
        else:
            ss = [s]
        yy = y
        for l in ss:
            xx = x
            for c in l:
                i = self.TEXT_INDEX.find(c)
                if i >= 0:
                    srcr.left = i * self.width
                    self.surface.blit(self.font, (xx, yy), srcr)
                xx += self.width
                if xx - x >= self.maxWidth:
                    break
            yy += self.height
        return yy  # below the text


class State:
    """
    A state does something in a game's run-method.
    It can animate a title, run a map, show a movie, etc.
    """

    def __init__(self, config):
        self.config = config
        self._next = self

    def setNext(self, next):
        self._next = next

    def run(self):
        raise NotImplementedError()

    def eventJoystick(self):
        pass

    def eventQuit(self, event):
        self._next = None

    def next(self):
        return self._next

    def eventKeyDown(self, event):
        print(event)
        pass

    def eventKeyUp(self, event):
        pass

    def control(self):
        raise NotImplementedError()


class Controls:
    def __init__(self, keys, joystick):
        """
        keys maps keycodes, and joystick maps gamepad input names (see
        magicor.gamepad), to the control attributes below ("keyUp", ...).
        """
        self.keys = keys
        self.joystick = joystick
        self.joyStates = {}
        self.key = None
        self.keyUp = False
        self.keyDown = False
        self.keyLeft = False
        self.keyRight = False
        self.keyAction = False
        self.keyEscape = False
        self.keyStart = False
        self.joyUp = False
        self.joyDown = False
        self.joyLeft = False
        self.joyRight = False
        self.joyAction = False
        self.joyEscape = False
        self.joyStart = False
        self.joyState = None

    def setKey(self, key):
        if key and key in self.keys:
            setattr(self, self.keys[key], True)
        self.key = key

    def unsetKey(self, key):
        if key and key in self.keys:
            setattr(self, self.keys[key], False)
        self.key = None

    def setJoyInput(self, name, pressed):
        """
        Update one gamepad input. Only changes count, so an input held
        down doesn't trigger again after clear() until it's released.
        joyState remembers the last input pressed, for rebinding.
        """
        if self.joyStates.get(name, False) == pressed:
            return
        self.joyStates[name] = pressed
        control = self.joystick.get(name)
        if not control and name in gamepad.STICK_AS_DPAD:
            control = self.joystick.get(gamepad.STICK_AS_DPAD[name])
        if control:
            setattr(self, control, pressed)
        if pressed:
            self.joyState = name

    def clear(self, value=False):
        for control in list(self.keys.values()) + list(self.joystick.values()):
            if control:
                setattr(self, control, value)
        self.key = None
        self.joyState = None

    @property
    def up(self):
        return self.keyUp or self.joyUp

    @property
    def down(self):
        return self.keyDown or self.joyDown

    @property
    def left(self):
        return self.keyLeft or self.joyLeft

    @property
    def right(self):
        return self.keyRight or self.joyRight

    @property
    def action(self):
        return self.keyAction or self.joyAction

    @property
    def escape(self):
        return self.keyEscape or self.joyEscape

    @property
    def start(self):
        return self.keyStart or self.joyStart


class GameEngine:
    """
    The base gametype initializes PyGame, sets up a display, loads
    resources and handles map and sprites. (everything)
    To make the code more readable (and possible more reusable), subclass
    and write events and handling somewhere else.
    """

    def __init__(self, config={}):
        self.byFrame = False
        self.doFrame = True
        pygame.display.init()
        pygame.display.set_caption("Magicor")
        pygame.mouse.set_visible(False)
        for k in ("sound", "joystick", "music", "eyecandy"):
            if k not in config:
                config[k] = 1
            if k not in config or config.getInt(k) < 0 or config.getInt(k) > 100:
                config[k] = 100
        if config.getBool("sound") or config.getBool("music"):
            try:
                pygame.mixer.init(44100, -16, 2, 4096)  # stereo
                pygame.mixer.set_num_channels(8)
            except pygame.error as e:
                warnings.warn("unable to init audio; %s" % e)
                config["sound"] = 0
                config["music"] = 0
        if config.getBool("joystick", True):
            gamepad.init()
        fullscreen = (
            config.getBool("fullscreen", False) and not IN_BROWSER and pygame.FULLSCREEN
        )
        # SCALED keeps the game's 800x600 but lets the window (and
        # fullscreen) scale up on today's much larger displays.
        self.screen = pygame.display.set_mode(
            (800, 600), pygame.SCALED | fullscreen, vsync=0
        )
        self.config = config
        if "default_tile" not in self.config:
            self.config["default_tile"] = "tiles/stone"
        # The player's own directory comes first so custom levels and
        # resources there override the bundled ones.
        self.resources = getResources(
            paths=[str(paths.user_dir()), str(paths.data_dir())],
            sound=config.getBool("sound"),
            music=config.getBool("music"),
        )
        self.resources.soundVol = self.config.getInt("sound_vol", 100)
        self.resources.musicVol = self.config.getInt("music_vol", 100)
        self.clock = pygame.time.Clock()

    def handleEvents(self, state, events):
        if events:
            for event in events:
                if event.type in (
                    pygame.CONTROLLERDEVICEADDED,
                    pygame.CONTROLLERDEVICEREMOVED,
                ):
                    self.resources.resetController()
                if self.config.get("devmode", False) and event.type == pygame.KEYDOWN:
                    self.doFrame = True
                    if event.key == pygame.K_F11:
                        self.byFrame = not self.byFrame
                    if event.key == pygame.K_F5:
                        toggle_devflag("F5")
                    if event.key == pygame.K_F6:
                        toggle_devflag("F6")
                    if event.key == pygame.K_F7:
                        toggle_devflag("F7")
                    if event.key == pygame.K_F8:
                        toggle_devflag("F8")

                en = "event%s" % pygame.event.event_name(event.type)
                f = getattr(state, en, None)
                if callable(f):
                    f(event)

    def start(self, state):
        """Run the game from this state until it quits."""
        asyncio.run(self.run(state))

    async def run(self, state):
        # Async so the same loop runs in a browser (pygbag), which needs
        # the game to hand control back to it once every frame.
        self.doFrame = True
        while state:
            if self.byFrame:
                self.doFrame = False
            self.handleEvents(state, pygame.event.get())
            state.eventJoystick()
            if self.doFrame:
                state.run()
                pygame.display.flip()
            self.clock.tick(25)
            await asyncio.sleep(0)
            state = state.next()


class ConfigDict(dict):
    def __init__(self, d={}):
        dict.__init__(self, d)

    @classmethod
    def parse(cls, s):
        d = cls()
        lc = 1
        lines = s.replace("\r", "").split("\n")
        for line in lines:
            if not line.strip().startswith("#"):
                spl = [ss.strip() for ss in line.split("=", 1)]
                if len(spl) == 2:
                    if spl[1].strip():
                        try:
                            d[spl[0]] = int(spl[1])
                        except ValueError:
                            d[spl[0]] = spl[1]
                    else:
                        d[spl[0]] = None
                elif line:
                    warnings.warn("invalid stuff in config on line %d" % lc)
            lc += 1
        return d

    @classmethod
    def parseFile(cls, filename):
        filename = os.path.normpath(
            os.path.abspath(os.path.expanduser(os.path.expandvars(filename)))
        )
        try:
            with open(filename, encoding="utf-8") as f:
                return cls.parse(f.read())
        except OSError as ie:
            warnings.warn("error loading config '%s'; %s" % (filename, ie))
        return None

    def serialize(self):
        ret = []
        for k, v in list(self.items()):
            if v is None:
                ret.append("%s =" % k)
            else:
                ret.append("%s = %s" % (k, str(v).replace("\r", "").replace("\n", "")))
        ret.sort()
        return "%s\n" % "\n".join(ret)

    def getBool(self, key, default=False):
        if key not in self:
            return default
        if str(self.get(key)).strip().lower() in ("false", "0", "no"):
            return False
        return True

    def getInt(self, key, default=0):
        if key not in self:
            return default
        try:
            return int(self.get(key, default))
        except ValueError:
            pass
        return 0

    def saveFile(self, filename=None):
        if filename is None:
            filename = str(paths.user_config())
        filename = os.path.normpath(
            os.path.abspath(os.path.expanduser(os.path.expandvars(filename)))
        )
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(self.serialize())
        except OSError as ie:
            warnings.warn("error writing config '%s'; %s" % (filename, ie))
        print("saved config %s" % filename)


def getConfig(filenames=()):
    """
    Load and merge the config files in order (later ones win). Files
    that don't exist yet, such as a new player's own config, are skipped.
    """
    global _CONFIG
    if not _CONFIG:
        _CONFIG = ConfigDict()
        done = []
        for path in filenames:
            path = os.path.normpath(os.path.expandvars(os.path.expanduser(path)))
            if path not in done and os.path.exists(path):
                c = ConfigDict.parseFile(path)
                if c:
                    _CONFIG.update(c)
                done.append(path)
        # Old configs carried install locations; these now come from
        # magicor.paths, and must not be saved back to the player's file.
        for key in ("data_path", "user_path"):
            _CONFIG.pop(key, None)
    return _CONFIG
