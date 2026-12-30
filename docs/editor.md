# Magicor level editor

The level editor was written by [Bradley Knockel](https://www.bradleyknockel.com/)
for [Bradley's port of Magicor](https://github.com/hellpig/magicor), which has its
earlier history. It replaces the original PyGTK 2 editor, keeps things simple and
follows the original's behavior where practical. This guide is adapted from
Bradley's documentation.

Start it from the directory you run the game from, optionally with a level to open:

```sh
python -m magicor.editor
python -m magicor.editor magicor/data/levels/forest/forest-01.lvl
```

If you installed Magicor itself with pip (`pip install .`), you can also start it
with `magicor-editor`.

The editor uses Pygame for its window and Tkinter for the file dialogs. Tkinter
comes with Python on Windows and with the official macOS installer, but some
Linux distributions package it separately (`python3-tkinter` on Fedora,
`python3-tk` on Debian and Ubuntu). Without it you can't choose files: open levels
from the command line instead, and Save As picks a new file name for you.

## Editing

- Select a brush in the left palette.
- Left-click or drag on the level to paint.
- Select the same type of sprite and drag an existing sprite to move it.
- Holding **Shift** while dragging also moves an existing sprite.
- Right-click a sprite to edit its properties in the right panel.
- The erase brush removes the tile and any sprites overlapping that cell.
- Background and music may be entered as resource names or selected with the
  `...` buttons.

New, Open and closing the window ask first if there are unsaved changes.

Toolbar buttons provide new, open, save, save as, undo, redo, grid, and
wraparound scrolling.

| Key            | Action                                         |
|----------------|------------------------------------------------|
| `Ctrl+N`       | New                                            |
| `Ctrl+O`       | Open                                           |
| `Ctrl+S`       | Save                                           |
| `Ctrl+Shift+S` | Save as                                        |
| `Ctrl+Z`       | Undo                                           |
| `Ctrl+Y` or `Ctrl+Shift+Z` | Redo                               |
| `Ctrl+G`       | Toggle the grid                                |
| `Alt+Arrow`    | Wrap the level one cell                        |
| `Delete`       | Delete the selected sprite                     |
| `Escape`       | Cancel text editing or clear sprite selection  |

## Playing your levels

New levels are saved in the `levels` folder in your
[user directory](manual.md#configuration-file) unless you choose another place, and
the game lists them with its own. The game also finds levels in
`magicor/data/levels/`. Folders beginning with `_` are hidden unless developer mode is enabled.
The title stored in the level, rather than its filename, affects its display
order.

## Differences from the original editor

- The main window, palette, settings and sprite options are drawn in one window
  instead of separate GTK dialogs.
- Window positions aren't remembered, and there is no `magicor-editor.conf`.
- Undo works for ordinary editing, and there is redo. The original had an undo menu item that was
  never connected.
- Description and hint can be edited, because the level format already supports
  them. The hint doesn't affect the game yet.

The palette is built from `magicor/data/brushes` and the `brushes` file in each
theme's folder under `magicor/data/levels/`.
