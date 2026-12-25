"""
Magicor states are defined here.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

import pygame
from pygame.locals import *

from magicor import Controls, State, Text, gamepad, keys
from magicor.resources import getResources


class StateData:
    def __init__(self, **kwargs):
        self.lastLevel = kwargs.get("lastLevel")
        # "next" or "retry", the default after completing a level.
        self.afterLevel = kwargs.get("afterLevel", "next")
        self.controls = kwargs.get("controls")


class BaseState(State):
    def __init__(self, config, data, screen):
        State.__init__(self, config)
        self.resources = getResources()
        if not data:
            data = StateData(
                controls=Controls(
                    {
                        keys.get(config, "key-up", K_UP): "keyUp",
                        keys.get(config, "key-down", K_DOWN): "keyDown",
                        keys.get(config, "key-left", K_LEFT): "keyLeft",
                        keys.get(config, "key-right", K_RIGHT): "keyRight",
                        keys.get(config, "key-escape", K_ESCAPE): "keyEscape",
                        keys.get(config, "key-action", K_SPACE): "keyAction",
                        keys.get(config, "key-start", K_RETURN): "keyStart",
                    },
                    {
                        gamepad.get(config, "joy-up"): "joyUp",
                        gamepad.get(config, "joy-down"): "joyDown",
                        gamepad.get(config, "joy-left"): "joyLeft",
                        gamepad.get(config, "joy-right"): "joyRight",
                        gamepad.get(config, "joy-action"): "joyAction",
                        gamepad.get(config, "joy-escape"): "joyEscape",
                        gamepad.get(config, "joy-start"): "joyStart",
                    },
                )
            )
        self.data = data
        self.controls = data.controls
        self.screen = screen
        self.resources = getResources()
        self.resources.addResources("tiles")
        self.resources.addResources("sprites")
        self.resources.addResources("samples")
        self.resources.addResources("fonts")

    def eventJoystick(self):
        if not self.config.get("joystick", 1):
            return
        controller = self.resources.getController()
        if controller:
            for name, pressed in gamepad.readInputs(controller).items():
                self.controls.setJoyInput(name, pressed)

    def eventKeyDown(self, event):
        self.controls.setKey(event.key)

    def eventKeyUp(self, event):
        self.controls.unsetKey(event.key)


class MenuState(BaseState):
    def __init__(self, config, data, screen, selectors):
        BaseState.__init__(self, config, data, screen)
        self.resources.addResources("fonts/")
        self.activeFont = self.resources["fonts/info"]
        self.inactiveFont = self.resources["fonts/info-inactive"]
        self.selectors = selectors
        self.selected = 0
        self.text = Text(screen, self.activeFont, screen.get_width())

    def renderMenu(self, y, surface=None):
        if not surface:
            surface = self.screen
        i = 0
        middle = surface.get_width() // 2
        for selector in self.selectors:
            if self.selected == i:
                self.text.font = self.activeFont
            else:
                self.text.font = self.inactiveFont
            self.text.draw(
                selector[0].lower(),
                middle - self.text.getWidth(selector[0]) // 2,
                y + i * self.text.font.get_height(),
                False,
            )
            i += 1

    def control(self):
        if self.controls.up:
            self.selected = (self.selected - 1) % len(self.selectors)
            self.resources.playSound("samples/menu")
        elif self.controls.down:
            self.selected = (self.selected + 1) % len(self.selectors)
            self.resources.playSound("samples/menu")
        elif self.controls.start or self.controls.action:
            self.resources.playSound("samples/start")
            stCls = self.selectors[self.selected][1]
            if stCls:
                self.setNext(stCls(*self.selectors[self.selected][2:]))
            else:
                self.setNext(None)
        self.controls.clear()


class ChoicePrompt:
    """
    A band across the screen with a few lines of text and a row of choices
    under them: the arrows move between the choices, start or action picks
    one. The state showing it calls control() and draw() every frame.
    """

    PADDING = 12

    def __init__(self, screen, choices, choice=None):
        self.screen = screen
        self.choices = choices
        self.choice = choice if choice in choices else choices[0]
        self.resources = getResources()
        self.activeFont = self.resources["fonts/info"]
        self.inactiveFont = self.resources["fonts/info-inactive"]
        self.text = Text(screen, self.activeFont)
        self.chosen = False
        self.resources.playSound("samples/menu")

    def lines(self):
        """The text above the choices."""
        return []

    def control(self, controls):
        """Handle input; returns True once a choice is made."""
        if self.chosen:
            return False
        if controls.left or controls.right or controls.up or controls.down:
            i = self.choices.index(self.choice)
            self.choice = self.choices[(i + 1) % len(self.choices)]
            self.resources.playSound("samples/menu")
        elif controls.start or controls.action:
            self.chosen = True
            self.resources.playSound("samples/start")
        controls.clear()
        return self.chosen

    def draw(self):
        screen = self.screen
        line = self.text.height
        gap = line // 2
        lines = self.lines()
        height = line * (len(lines) + 1) + gap + self.PADDING * 2
        top = (screen.get_height() - height) // 2
        band = pygame.Surface((screen.get_width(), height))
        band.fill(0)
        band.set_alpha(192)
        screen.blit(band, (0, top))
        middle = screen.get_width() // 2
        y = top + self.PADDING
        self.text.font = self.activeFont
        for text in lines:
            self.text.draw(text, middle - self.text.getWidth(text) // 2, y, False)
            y += line
        y += gap
        spacing = self.text.width * 4
        widths = [self.text.getWidth(c) for c in self.choices]
        x = middle - (sum(widths) + spacing * (len(widths) - 1)) // 2
        for choice, width in zip(self.choices, widths):
            self.text.font = (
                self.activeFont if choice == self.choice else self.inactiveFont
            )
            self.text.draw(choice, x, y, False)
            x += width + spacing


class QuitPrompt(ChoicePrompt):
    """Asks before quitting the game; escape is the same as "no"."""

    def __init__(self, screen):
        ChoicePrompt.__init__(self, screen, ("yes", "no"), "no")

    def lines(self):
        return ["quit magicor?"]

    def control(self, controls):
        if not self.chosen and controls.escape:
            self.choice = "no"
            self.chosen = True
            self.resources.playSound("samples/menu")
            controls.clear()
            return True
        return ChoicePrompt.control(self, controls)

    def quitting(self):
        return self.chosen and self.choice == "yes"


class ErrorState(BaseState):
    def __init__(self, config, data, screen, message, previous):
        BaseState.__init__(self, config, data, screen)
        self.previous = previous
        self.text = Text(screen, self.resources["fonts/info"], screen.get_width())
        self.message = message

    def control(self):
        if self.controls.start or self.controls.escape:
            self.setNext(self.previous(self.config, self.data, self.screen))

    def run(self):
        self.control()
        self.screen.fill(0)
        self.text.draw(
            self.message,
            self.screen.get_width() // 2 - self.text.getWidth(self.message) // 2,
            self.screen.get_height() // 2 - self.text.font.get_height() // 2,
        )
