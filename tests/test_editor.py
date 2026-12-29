"""
The level editor, headless. Adapted from Bradley Knockel's smoke test in
https://github.com/hellpig/magicor.
"""

import sys

import pygame
import pytest

from magicor import paths
from magicor.editor import EditorDocument
from magicor.editor.brushes import (
    FireBrush,
    IceBrush,
    PlayerBrush,
    TileBrush,
    TubeBrush,
    WalkingEnemyBrush,
)
from magicor.editor.pygame_editor import EditorApp, FileDialog
from magicor.level import Level
from magicor.states.title import findLevels

DATA = paths.data_dir()
LEVELS = sorted(
    path for path in (DATA / "levels").rglob("*.lvl") if path.parent.name != "_test"
)


@pytest.fixture
def document():
    return EditorDocument(DATA)


@pytest.fixture
def app(engine, monkeypatch):
    """The editor, giving the display back to the shared game engine after."""
    size, flags = engine.screen.get_size(), engine.screen.get_flags()
    monkeypatch.setattr(pygame, "quit", lambda: None)
    yield EditorApp(headless=True)
    engine.screen = pygame.display.set_mode(size, flags)


def brush(document, kind, **values):
    return next(
        b
        for b in document.brushes
        if isinstance(b, kind) and all(getattr(b, k) == v for k, v in values.items())
    )


def mouse(app, kind, x, y, **values):
    """A mouse event in the middle of a level cell."""
    pos = (
        app.map_rect.x + int((x + 0.5) * app.map_rect.width / 20),
        app.map_rect.y + int((y + 0.5) * app.map_rect.height / 18),
    )
    return pygame.event.Event(kind, pos=pos, **values)


def test_palette(document):
    assert len(document.brushes) >= 25
    for b in document.brushes:
        resource = getattr(b, "resource", None)
        assert not resource or document.resolver.find_image(resource), resource


def test_place_undo_scroll_and_save(document, tmp_path):
    document.change()
    assert document.apply_brush(1, 1, brush(document, PlayerBrush))
    assert document.apply_brush(2, 2, brush(document, FireBrush))
    assert document.apply_brush(3, 3, brush(document, IceBrush, connect=None))
    tube = brush(document, TubeBrush)
    tube.direction = "right"
    tube.id = "A"
    assert document.apply_brush(4, 4, tube)
    assert len(document.level.sprites) == 4
    assert document.undo()
    assert document.level.sprites == []

    document.change()
    document.apply_brush(1, 1, brush(document, PlayerBrush))
    document.apply_brush(2, 2, brush(document, FireBrush))
    document.scroll(1, 0)
    positions = {(s.name, s.x, s.y) for s in document.level.sprites}
    assert positions == {("player", 2, 1), ("fire", 3, 2)}

    document.set_level_property("title", "Editor test")
    document.set_level_property("description", "Saved by the editor")
    path = document.save_level(tmp_path / "roundtrip.lvl")
    loaded = EditorDocument(DATA)
    loaded.load_level(path)
    assert loaded.level.title == "Editor test"
    assert loaded.level.description == "Saved by the editor"
    assert len(loaded.level.sprites) == 2


def test_every_level_opens_draws_and_survives_saving(app, tmp_path):
    assert len(LEVELS) == 78
    for path in LEVELS:
        app.document.load_level(path)
        assert app.render_level().get_size() == (640, 576)
        for sprite in app.document.level.sprites:
            assert app.document.brush_copy_for_sprite(sprite), (path, str(sprite))
        before = str(app.document.level)
        saved = app.document.save_level(tmp_path / path.name)
        assert str(Level(saved.read_text(encoding="utf-8"))) == before, path
    app.run(max_frames=3)


def test_mouse_editing(app):
    app.draw()
    index = next(
        i for i, b in enumerate(app.document.brushes) if isinstance(b, PlayerBrush)
    )
    app.select_brush(index)
    app.map_mouse_down(mouse(app, pygame.MOUSEBUTTONDOWN, 5, 6, button=1))
    app.map_mouse_up()
    player = app.document.sprite_at(5, 6)
    assert player.name == "player"

    # Clicking a sprite of the brush's own type drags it.
    app.map_mouse_down(mouse(app, pygame.MOUSEBUTTONDOWN, 5, 6, button=1))
    app.map_mouse_motion(mouse(app, pygame.MOUSEMOTION, 7, 8))
    app.map_mouse_up()
    assert app.document.sprite_at(7, 8) is player

    app.map_mouse_down(mouse(app, pygame.MOUSEBUTTONDOWN, 7, 8, button=3))
    assert app.selected_sprite is player
    app.sprite_edit_brush.direction = "left"
    app.apply_sprite_properties()
    assert player.args == "left"
    app.action_undo()
    assert app.document.sprite_at(7, 8).args == "right"


def press(app, key, mod=0):
    pygame.key.set_mods(mod)
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
    pygame.key.set_mods(0)


def click(app, label):
    """Click the button with this label, as drawn."""
    app.draw()
    rect = next(rect for rect, _, name in app.click_targets if name == label)
    app.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=rect.center, button=1)
    )


def set_title(app, title):
    app.document.set_level_property("title", title)


@pytest.fixture
def no_dialogs(monkeypatch):
    """As if Tkinter weren't installed."""
    monkeypatch.setitem(sys.modules, "tkinter", None)


def test_undo_and_redo(document):
    assert not document.dirty and not document.can_undo
    for title in ("One", "Two"):
        document.set_level_property("title", title)
    assert document.dirty and document.undo()
    assert document.level.title == "One"
    # An edit that changes nothing neither adds an undo step nor loses redo.
    document.change()
    assert document.redo() and document.level.title == "Two"
    assert not document.can_redo
    document.change()
    assert document.undo() and document.level.title == "One"
    assert document.undo() and not document.level.title
    assert not document.dirty and not document.undo()
    assert document.redo() and document.level.title == "One"
    # A new edit replaces what could be redone.
    document.set_level_property("title", "Three")
    assert not document.redo()
    assert document.undo() and document.level.title == "One"
    assert document.redo() and document.level.title == "Three"
    assert not document.can_redo


def test_dirty_follows_the_saved_level(document, tmp_path):
    document.set_level_property("title", "Saved")
    document.save_level(tmp_path / "a.lvl")
    assert not document.dirty
    document.undo()
    assert document.dirty
    document.redo()
    assert not document.dirty


def test_opening_a_level_starts_a_new_undo_history(document, tmp_path):
    document.set_level_property("title", "First")
    first = document.save_level(tmp_path / "first.lvl")
    document.new_level()
    document.set_level_property("title", "Second")
    document.load_level(first)
    assert not document.undo() and not document.redo()
    assert (document.level.title, document.saved_path) == ("First", first)


@pytest.mark.parametrize("answer", ["Save", "Don't save", "Cancel"])
@pytest.mark.parametrize("action", ["new", "open", "quit"])
def test_unsaved_changes_are_asked_about(app, monkeypatch, tmp_path, action, answer):
    set_title(app, "Other")
    other = app.document.save_level(tmp_path / "other.lvl")
    app.document.new_level()
    set_title(app, "Mine")
    mine = app.document.save_level(tmp_path / "mine.lvl")
    set_title(app, "Mine, changed")
    monkeypatch.setattr(FileDialog, "open_level", lambda *args: other)

    if action == "new":
        press(app, pygame.K_n, pygame.KMOD_CTRL)
    elif action == "open":
        press(app, pygame.K_o, pygame.KMOD_CTRL)
    else:
        app.handle_event(pygame.event.Event(pygame.QUIT))
    assert app.dialog and app.running and app.document.level.title == "Mine, changed"
    # Nothing behind the question reacts.
    app.draw()
    press(app, pygame.K_z, pygame.KMOD_CTRL)
    app.handle_event(mouse(app, pygame.MOUSEBUTTONDOWN, 1, 1, button=1))
    assert app.dialog and app.document.level.title == "Mine, changed"

    click(app, answer)
    assert not app.dialog
    assert ("Mine, changed" in mine.read_text("utf-8")) == (answer == "Save")
    if answer == "Cancel":
        assert app.running and app.document.dirty
        assert app.document.level.title == "Mine, changed"
    elif action == "quit":
        assert not app.running
    else:
        assert app.document.level.title == ("Other" if action == "open" else None)


def test_no_question_without_changes(app):
    press(app, pygame.K_n, pygame.KMOD_CTRL)
    assert not app.dialog
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert not app.dialog and not app.running


@pytest.mark.parametrize("failure", ["cancelled", "disk"])
def test_nothing_is_lost_if_saving_first_fails(app, monkeypatch, tmp_path, failure):
    (tmp_path / "file").write_text("")
    path = None if failure == "cancelled" else tmp_path / "file" / "a.lvl"
    monkeypatch.setattr(FileDialog, "save_level", lambda *args: path)
    set_title(app, "Precious")
    app.handle_event(pygame.event.Event(pygame.QUIT))
    press(app, pygame.K_RETURN)
    assert app.running and app.document.dirty
    assert app.document.level.title == "Precious"


def test_shortcuts_while_typing(app, tmp_path):
    path = app.document.save_level(tmp_path / "typed.lvl")
    app._begin_text("level", app.document.level, "title")
    app.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="Typed"))
    press(app, pygame.K_s, pygame.KMOD_CTRL)
    assert "title Typed" in path.read_text("utf-8")
    assert not app.document.dirty
    press(app, pygame.K_z, pygame.KMOD_CTRL)
    assert not app.document.level.title
    press(app, pygame.K_z, pygame.KMOD_CTRL | pygame.KMOD_SHIFT)
    assert app.document.level.title == "Typed"


def test_new_levels_go_to_the_players_folder(app, monkeypatch):
    asked = []
    monkeypatch.setattr(FileDialog, "save_level", lambda *args: asked.append(args))
    set_title(app, "My Level: 1")
    assert not app.action_save()
    assert asked == [(paths.user_dir() / "levels", "my-level-1.lvl")]


def test_saving_without_tkinter(app, no_dialogs):
    folder = paths.user_dir() / "levels"
    set_title(app, "No dialogs")
    try:
        assert app.action_save()
        assert app.document.saved_path == folder / "no-dialogs.lvl"
        app.document.new_level()
        set_title(app, "No dialogs")
        assert app.action_save()
        assert app.document.saved_path == folder / "no-dialogs-2.lvl"
        app.action_open()
        assert "Tkinter" in app.status
        app.action_pick_music()
        assert "Tkinter" in app.status
    finally:
        for path in folder.glob("no-dialogs*.lvl"):
            path.unlink()


def test_play_a_new_level_with_mixed_themes(document, engine, play):
    """Make a level, save it with the player's own levels, and play it."""
    document.change()
    for x in range(20):
        theme = "egypt/bricks" if x % 2 else "forest/tile-wood"
        document.apply_brush(x, 10, brush(document, TileBrush, resource=theme))
    document.apply_brush(3, 9, brush(document, PlayerBrush))
    document.apply_brush(12, 9, brush(document, FireBrush))
    enemy = brush(document, WalkingEnemyBrush)
    document.apply_brush(16, 9, enemy)
    document.set_level_property("title", "Mixed themes")
    path = document.save_level(paths.user_dir() / "levels" / "mixed.lvl")
    try:
        levels, level_paths = findLevels(engine.config)
        level = next(l for l in levels if l.title == "Mixed themes")
        assert level_paths[level].endswith("mixed.lvl")
        state = play(path)
        for name in ("egypt/bricks", "forest/tile-wood"):
            assert engine.resources.getTile(name) is not engine.resources._defaultTile
        assert len(state.fires) == 1
        for _ in range(50):
            state.run()
    finally:
        path.unlink()
