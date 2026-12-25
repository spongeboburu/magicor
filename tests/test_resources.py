"""Audio problems and the wrong pygame must not crash the game."""

import pygame
import pytest

import magicor.__main__


def test_unloadable_music_is_silent(engine, monkeypatch):
    def broken_load(*args, **kwargs):
        raise pygame.error("Failed loading libxmp.so.4")

    monkeypatch.setattr(pygame.mixer.music, "load", broken_load)
    monkeypatch.setattr(engine.resources, "music", True)
    with pytest.warns(UserWarning, match="unable to load music"):
        engine.resources.playMusic("music/menu")
    assert engine.resources.lastMusic == "music/menu"


def test_requires_pygame_ce(monkeypatch):
    monkeypatch.delattr(pygame, "IS_CE")
    with pytest.raises(SystemExit, match="needs pygame-ce"):
        magicor.__main__.main([])
