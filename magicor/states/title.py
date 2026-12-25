"""
All title-like (intros, level selection, etc) states are here.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import math
import os
import random
import warnings

import pygame

import magicor
from magicor import Text
from magicor.level import Level
from magicor.resources import ResourceNotFound, getResources
from magicor.sprites import AnimationGroup
from magicor.sprites.decorations import WalkingPenguin
from magicor.sprites.lights import Sun
from magicor.states import BaseState, MenuState, QuitPrompt
from magicor.states.options import MainOptionsState
from magicor.states.play import PlayState, formatTime


class TitleState(MenuState):
    def __init__(self, config, data, screen, startMusic=True):
        MenuState.__init__(
            self,
            config,
            data,
            screen,
            [
                ("play", LevelSelectState, config, data, screen),
                ("Options", MainOptionsState, config, data, screen, self),
            ],
        )
        # A browser tab can't quit, only be closed.
        if not magicor.IN_BROWSER:
            self.selectors.append(("Quit", None))
        self.quitPrompt = None
        self.eyecandy = self.config.getBool("eyecandy")
        self.resources.addResources("sprites/")
        self.angle = 0
        self.rippleAngle = 0
        self.logo = self.resources.loadImage("images/magicor", False)
        self.logoSurface = pygame.Surface(
            (800, self.logo.get_height() + 128), pygame.HWSURFACE, 32
        )
        self.sky = self.resources.loadImage("images/title-sky", False)
        self.ice = self.resources.loadImage("images/title-ice", False)
        self.ice.set_colorkey(0)
        self.clouds = self.resources.loadImage("images/title-clouds", False)
        self.cloudX = 0
        self.shutter = 16
        self.sun = AnimationGroup()
        self.lights = AnimationGroup()
        self.sun.add(Sun(368, 100, self.lights))
        x = -32
        for i in range(10):
            self.lights.add(WalkingPenguin(x, 450, 550, self.ice))
            x -= random.randint(32, 128)
        self.lights.sort(key=lambda s: s.y)
        if self.logo:
            self.distRect = pygame.Rect((0, 0, 1, self.logo.get_height()))
        if startMusic:
            self.resources.playMusic("music/soft-trance")

    def control(self):
        if self.quitPrompt:
            if self.quitPrompt.control(self.controls):
                if self.quitPrompt.quitting():
                    self.setNext(None)
                else:
                    self.quitPrompt = None
            return
        quit = self.selectors[self.selected][0] == "Quit" and (
            self.controls.start or self.controls.action
        )
        if quit or (self.controls.escape and not magicor.IN_BROWSER):
            self.quitPrompt = QuitPrompt(self.screen)
            self.controls.clear()
            return
        MenuState.control(self)

    def run(self):
        self.control()
        if self.eyecandy:
            self.screen.blit(self.sky, (0, 0))
            self.sun.update()
            self.sun.draw(self.screen)
            self.screen.blit(self.clouds, (self.cloudX, 0))
            self.screen.blit(self.clouds, (self.cloudX - 800, 0))
            self.cloudX = (self.cloudX + 1) % 800
            self.screen.blit(self.ice, (0, 250))
            self.lights.update()
            self.lights.draw(self.screen)
        else:
            self.screen.blit(self.sky, (0, 0))
            self.screen.blit(self.ice, (0, 250))
        if self.logo:
            if self.eyecandy:
                self.logoSurface.set_colorkey(None)
                self.logoSurface.fill(0)
                angle = self.angle
                middle = self.logoSurface.get_width() // 2 - self.logo.get_width() // 2
                for x in range(self.logo.get_width()):
                    self.distRect.left = x
                    y = 64 * math.sin(math.radians(angle))
                    self.logoSurface.blit(
                        self.logo, (middle + x, 64 + y), self.distRect
                    )
                    angle = (angle + 1) % 360
                angle = self.rippleAngle
                for y in range(256):
                    x = 64 * math.sin(math.radians(angle))
                    self.logoSurface.set_colorkey(0)
                    self.screen.blit(self.logoSurface, (x, y), (0, y, 800, 1))
                    angle = (angle + 0.8) % 360
                self.angle = (self.angle + 1.5) % 360
                self.rippleAngle = (self.rippleAngle + 1.5) % 360
            else:
                self.screen.blit(self.logo, (400 - self.logo.get_width() // 2, 40))
        if not self.quitPrompt:  # the prompt takes its place
            self.renderMenu(260, self.screen)
        if self.shutter > 0:
            for y in range(0, 600, 32):
                for x in range(0, 800, 32):
                    self.screen.fill(
                        0,
                        (
                            x + 16 - self.shutter,
                            y + 16 - self.shutter,
                            self.shutter * 2,
                            self.shutter * 2,
                        ),
                    )
            self.shutter -= 1
        if self.quitPrompt:
            self.quitPrompt.draw()


def findLevels(config):
    """
    All playable levels in level-selector order, and a dict mapping each
    to its file (for its level resources).
    """
    resources = getResources()
    levels, levelPaths = [], {}
    for path, levelInfo in resources.loadLevelData():
        for filename, data in levelInfo:
            theme = os.path.dirname(filename[len(path) :])[1:]
            if not theme.startswith("_") or config.get("devmode"):
                level = Level(data)
                level.theme = theme or None
                levels.append(level)
                levelPaths[level] = path + filename
    # Python 2 sorted None before any string; keep that order.
    levels.sort(
        key=lambda lvl: (
            lvl.theme is not None,
            lvl.theme or "",
            lvl.title is not None,
            lvl.title or "",
        )
    )
    return levels, levelPaths


def rememberStarted(config, data, level):
    """The level selector opens on the level last started, even next run."""
    data.lastLevel = level.id
    config["last-level"] = level.title
    config.saveFile()


def smallFont(resources, name, charWidth):
    """
    The game's bitmap font smoothly scaled down to charWidth pixels per
    character (from 32), keeping its proportions. Made once per size.
    """
    key = (name, charWidth)
    if key not in _smallFonts:
        font = resources[name]
        chars = len(Text.TEXT_INDEX)
        height = round(font.get_height() * charWidth * chars / font.get_width())
        size = (charWidth * chars, height)
        _smallFonts[key] = pygame.transform.smoothscale(font, size)
    return _smallFonts[key]


_smallFonts = {}


class LevelSelectState(BaseState):
    # Layout, in screen pixels: the level list down the left with a
    # scrollbar beside it; on the right the level's preview, with its
    # credits and description below it.
    MARGIN = 16
    CHAR_WIDTH = 18  # the font, scaled down from 32 pixels a character
    LIST_CHARS = 17  # title, a space and the best time
    SCROLLBAR = 14  # gap and bar

    def __init__(self, config, data, screen):
        BaseState.__init__(self, config, data, screen)
        self.resources.addResources("tiles/")
        self.levels = []
        self.eyecandy = self.config.get("eyecandy")
        self.selected = 0
        self.top = 0
        self.resources.setDefaultTile(self.resources[self.config["default_tile"]])
        self.selectDelay = 0
        self.loaded = False
        self.renderSurface = pygame.Surface((640, 576), pygame.HWSURFACE, 32)
        self.renderSurface.set_colorkey(0)
        self.screen.fill(0)
        self.swayAngle = 0  # the preview's gentle sway (eyecandy)
        self.activeFont = smallFont(self.resources, "fonts/info", self.CHAR_WIDTH)
        self.inactiveFont = smallFont(
            self.resources, "fonts/info-inactive", self.CHAR_WIDTH
        )
        self.text = Text(self.screen, self.activeFont)
        # The right-hand column: the preview fills its width, and the
        # credits and description wrap within it.
        self.columnLeft = (
            2 * self.MARGIN + self.LIST_CHARS * self.text.width + self.SCROLLBAR
        )
        self.columnWidth = screen.get_width() - self.MARGIN - self.columnLeft
        self.previewScale = self.columnWidth / 640.0
        self.infoText = Text(self.screen, self.activeFont, self.columnWidth)
        self.levels, self.levelPaths = findLevels(config)
        # start possibly at a level never tried
        for i in range(len(self.levels)):
            if not self.config.getInt("time_" + self.levels[i].title):
                self.selected = i
                break
        # But prefer the level last highlighted in this session, or else the
        # level last started, which is remembered across runs.
        selected = self._findLevel(lambda lvl: lvl.id == self.data.lastLevel)
        if selected is None:
            last = self.config.get("last-level")
            selected = self._findLevel(lambda lvl: lvl.title == last)
        if selected is not None:
            self.selected = selected
        if config.getBool("music"):
            self.resources.playMusic("music/menu")
        self.updateInfo()

    def _findLevel(self, match):
        for i, level in enumerate(self.levels):
            if match(level):
                return i
        return None

    def control(self):
        if self.controls.escape:
            self.setNext(TitleState(self.config, self.data, self.screen))
            self.resources.stopMusic()
            self.controls.clear()
        elif self.controls.start or self.controls.action:
            self.resources.stopMusic()
            self.resources.playSound("samples/start")
            rememberStarted(self.config, self.data, self.levels[self.selected])
            self.setNext(
                PlayState(
                    self.config,
                    self.data,
                    self.screen,
                    self.levels[self.selected],
                    LevelSelectState,
                )
            )
        elif self.controls.up:
            self.resources.playSound("samples/menu")
            self.selected = (self.selected - 1) % len(self.levels)
            self.loaded = False
            self.selectDelay = 2
            self.updateInfo()
        elif self.controls.down:
            self.resources.playSound("samples/menu")
            self.loaded = False
            self.selected = (self.selected + 1) % len(self.levels)
            self.selectDelay = 2
            self.updateInfo()

    def updateInfo(self):
        rendered = False
        while not rendered and self.levels:
            if self.levels:
                try:
                    if not self.loaded:
                        self.resources.clearLevelResources()
                        lp = self.levelPaths[self.levels[self.selected]]
                        self.resources.addLevelResources(lp)
                        self.loaded = True
                    if self.selected < 0:
                        self.selected = len(self.levels) - 1
                    elif self.selected >= len(self.levels):
                        self.selected = 0
                    self.data.lastLevel = self.levels[self.selected].id
                    self.renderLevel(self.renderSurface)
                    rendered = True
                except (ValueError, ResourceNotFound) as e:
                    warnings.warn("Unable to init level-Resource not found: %s" % e)
                    del self.levels[self.selected]

    def run(self):
        if self.selectDelay:
            self.selectDelay -= 1
        else:
            self.control()
        if self.levels:
            self.screen.fill(0)
            self.drawPreview()
            self.drawList()
            self.drawInfo()
        else:
            self.screen.fill(0)
            self.text.draw("Error: no levels found!", 0, 0)

    def listRows(self):
        """How many level names fit down the screen."""
        return (self.screen.get_height() - 2 * self.MARGIN) // self.text.height

    def firstRow(self):
        """The level at the top of the list: the selection stays in the
        middle, but the list doesn't scroll past its ends."""
        rows = self.listRows()
        return max(0, min(self.selected - rows // 2, len(self.levels) - rows))

    def drawList(self):
        text, line, margin = self.text, self.text.height, self.MARGIN
        rows = self.listRows()
        width = self.LIST_CHARS * text.width
        first = self.firstRow()
        for row, i in enumerate(range(first, min(first + rows, len(self.levels)))):
            level = self.levels[i]
            text.font = self.activeFont if i == self.selected else self.inactiveFont
            y = margin + row * line
            best = self.config.getInt("time_" + level.title)
            label = ""
            if best >= 3600:  # keep it short: no seconds past an hour
                label = "%dh %02dm" % divmod(best // 60, 60)
            elif best:
                label = formatTime(best)
            room = self.LIST_CHARS - len(label) - (1 if label else 0)
            text.draw(level.title[:room], margin, y, False)
            if label:
                text.draw(label, margin + width - text.getWidth(label), y, False)
        # The scrollbar: its thumb shows how much of the list is in view,
        # and where.
        if len(self.levels) > rows:
            x, height = margin + width + self.SCROLLBAR - 6, rows * line
            pygame.draw.rect(
                self.screen, (60, 52, 40), (x, margin, 6, height), border_radius=3
            )
            thumb = max(12, height * rows // len(self.levels))
            y = margin + (height - thumb) * first // (len(self.levels) - rows)
            pygame.draw.rect(
                self.screen, (222, 204, 160), (x, y, 6, thumb), border_radius=3
            )

    def previewHeight(self):
        return round(576 * self.previewScale)

    def drawPreview(self):
        """The level, scaled down, right of the list; it sways a little."""
        angle, scale = 0, self.previewScale
        if self.eyecandy:
            sway = math.sin(math.radians(self.swayAngle))
            angle, scale = sway, scale * (1 + 0.015 * sway)
            self.swayAngle = (self.swayAngle + 2) % 360
        preview = pygame.transform.rotozoom(self.renderSurface, angle, scale)
        preview.set_colorkey(0)
        self.screen.blit(
            preview,
            (
                self.columnLeft + (self.columnWidth - preview.get_width()) // 2,
                self.MARGIN + (self.previewHeight() - preview.get_height()) // 2,
            ),
        )

    def drawInfo(self):
        """The level's credits and description, under the preview."""
        level = self.levels[self.selected]
        text, x = self.infoText, self.columnLeft
        y = self.MARGIN + self.previewHeight() + self.MARGIN
        text.font = self.activeFont
        y = text.draw("credits %s" % (level.credits or "unknown"), x, y)
        if level.description:
            text.font = self.inactiveFont
            text.draw(level.description, x, y + 4)

    def renderLevel(self, surface):
        level = self.levels[self.selected]
        surface.fill(0)
        for y in range(level.height):
            for x in range(level.width):
                v = level[x, y]
                if v and v != "!":
                    resource = self.resources.getTile("%s" % v)
                    surface.blit(resource, (x * 32, y * 32), (0, 0, 32, 32))
        for sprite in level.sprites:
            v, offset, w, h = None, 0, 32, 32
            dy = 0  # drawn this far below the tile's top
            x, y = sprite.x, sprite.y
            if sprite.name == "tube":
                v = "sprites/tube-endings"
                if sprite.args.startswith("up"):
                    offset = 1
                elif sprite.args.startswith("down"):
                    offset = 2
                elif sprite.args.startswith("right"):
                    offset = 3
                w, h = 32, 32
            elif sprite.name == "ice":
                v = "sprites/ice-normal"
                if sprite.args == "connect-left":
                    offset = 5
                elif sprite.args == "connect-right":
                    offset = 6
                elif sprite.args == "connect":
                    offset = 7
                else:
                    offset = 4
                w, h = 32, 32
            elif sprite.name == "fire":
                v = "sprites/fire-normal"
                w, h = 32, 32
            elif sprite.name == "player":
                v = "sprites/player-penguin"
                w, h, dy = 32, 48, -16  # as in the game: 48 tall, from above
                offset = 4 if sprite.args == "left" else 1
            elif sprite.name in ("walking-enemy", "climbing-enemy"):
                spl = sprite.args.split(" ", 3)
                if len(spl) == 4:
                    v = spl[1]
                    if spl[0] == "left":
                        offset = 3
                    s = int(spl[3])
            elif sprite.name == "stationary-enemy":
                spl = sprite.args.split(" ", 3)
                if len(spl) == 4:
                    v = spl[1]
                    offset = ["up", "left", "down", "right"].index(spl[0]) * 4
            elif sprite.name == "lava":
                w, h = 32, 64
                offset = sprite.args == "dormant" and 4 or 0
                v = "sprites/lava"
            elif sprite.name == "decoration":
                spl = sprite.args.split(" ", 3)
                v = spl[0]
                w, h, s = (int(s) for s in spl[1:])
            elif sprite.name == "direction":
                v = "sprites/arrow"
                offset = ["right", "down", "left", "up"].index(sprite.args)
            elif sprite.name == "trapola":
                w, h = 32, 32
                v = "sprites/trapola2_q"
            elif sprite.name == "ball":
                w, h = 8, 8
                v = "sprites/ball_b"
            if v:
                surface.blit(
                    self.resources["%s" % v],
                    (x * 32, y * 32 + dy),
                    (offset * w, 0, w, h),
                )
