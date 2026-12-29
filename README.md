<p align="center">
  <img src="docs/images/title.png" alt="Magicor!">
</p>

# Magicor

A puzzle game about a penguin who puts out fires with blocks of ice. Push, drop,
create and destroy ice blocks until every fire is out, while dodging spikes,
lava and enemies. There are 78 levels, most of them in five themes.

Magicor was first released in 2006, written for Python 2.4. Later Python
releases became stricter about mixing whole numbers and decimals, and the game
stopped working. Years later, on revisiting the project, it was clear that
Python itself, every dependency and the build systems were all outdated.

With the help of Claude Opus 5.5, the game was ported to Python 3 and pygame-ce,
and the old installers were retired. The level editor is Bradley Knockel's, from
[Bradley's own port](https://github.com/hellpig/magicor) of the game.

<p align="center">
  <img src="docs/images/screenie-01.jpg" width="32%" alt="An Egypt level: the penguin next to two ice blocks, between two fires">
  <img src="docs/images/screenie-03.jpg" width="32%" alt="A forest level: the penguin on an ice block among fires on earth ledges and climbing vines">
  <img src="docs/images/screenie-04.jpg" width="32%" alt="A Pompei level: a tower of ice blocks among stone ledges and four fires">
</p>

<p align="center">
  <b><a href="https://spongeboburu.github.io/magicor/">Play Magicor in your browser</a></b>
</p>

## Playing

The quickest way to play is **[in your browser](https://spongeboburu.github.io/magicor/)**,
with nothing to install. Click the page once to start. Settings and best times
aren't kept between visits there.

To play on your own computer, you need **Python 3.11 or newer** and **[pygame-ce](https://pyga.me/)**.

1. Get the game: clone this repository, or download and unzip it from GitHub
   (*Code → Download ZIP*).
2. Install pygame-ce, ideally in a virtual environment:

   ```sh
   cd magicor
   python3 -m venv .venv
   .venv/bin/pip install pygame-ce        # Windows: .venv\Scripts\pip install pygame-ce
   ```

3. Play, from the same directory:

   ```sh
   .venv/bin/python -m magicor            # Windows: .venv\Scripts\python -m magicor
   ```

Run with `--help` to see the command-line options.

### How to play

The goal is to put out every burning fire by hitting it with a block of ice.
Push ice blocks by walking into them, or drop them onto fires from above.

You can't push blocks that are stuck (to a wall or another ice block) or
blocked. If such a block is within reach, the player climbs on top of it
instead. Blocks that aren't stuck to anything and have nothing beneath them
fall. Blocks that fall onto a fire put it out too.

You can create and destroy ice blocks diagonally below the player, to the left
and right (not straight down or straight sideways). Use this to fill gaps, or to
destroy the block holding others up.

Enemies, traps, burning lava and fires kill the player, and so does falling
off the bottom of the screen. Have fun!

| Key        | Action                                          |
|------------|-------------------------------------------------|
| Arrow keys | Move, climb; navigate menus                     |
| Space      | Create or destroy ice; select in menus          |
| Escape     | Game menu (retry, options, level selection)     |
| Enter      | Game menu too; select in menus                  |

Gamepads work too, though not yet in the browser version: d-pad or left stick to
move, A for action, Start or Back for the game menu. The controls can be changed
in the options menu.

The [manual](docs/manual.md) explains all the game's elements, options and
settings files.

## Making levels

Start the level editor from the same directory as the game:

```sh
.venv/bin/python -m magicor.editor     # Windows: .venv\Scripts\python -m magicor.editor
```

The editor also needs Tkinter for its file dialogs. It usually comes with Python,
but on Linux you may have to install it: `python3-tkinter` on Fedora,
`python3-tk` on Debian and Ubuntu.

See the [level editor guide](docs/editor.md) for how it works.

## Development

```sh
python3 -m venv .venv
.venv/bin/pip install --upgrade pip   # --group needs pip 25.1 or newer
.venv/bin/pip install -e . --group dev
.venv/bin/pytest                 # headless: plays every level with scripted input
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

Layout:

- `magicor/`: the game package. `__main__.py` is the entry point.
- `magicor/editor/`: the level editor.
- `magicor/data/`: levels, graphics, music and sound.
- `magicor/paths.py`: where data and the player's settings are found.
- `tests/`: headless tests of the game and the editor.
- `tools/build_web.py`: builds the browser version with
  [pygbag](https://pypi.org/project/pygbag/) (`pip install pygbag`; also needs
  ffmpeg). Run it to build and serve the game at http://localhost:8000, or add
  `--build` to only build, into `build/magicor/build/web/`.
- `docs/`: the manual and the level editor guide.

Levels are plain text files in `magicor/data/levels/<theme>/`. Start the game
with `-d 1` to also show the developer test levels (`_test`).

## History

Magicor was written in 2006 by Peter Gebauer, for Python 2.4 and pygame 1.7. It
was first hosted on SourceForge and Gitorious, then moved to GitHub. The
`original` git tag marks the last Python 2 version, as it was moved here.

- Old website (SourceForge, still online): https://magicor.sourceforge.net/
- Old Gitorious page (defunct): https://gitorious.org/magicor/magicor.git/
- Old GitHub location (obsolete account): https://github.com/spongebob/magicor

### Contributors

- Frederic Wagner: Debian packages, levels and bug fixes.
- Claudio Canepa: Windows compatibility, levels and bug fixes.
- [Bradley Knockel](https://www.bradleyknockel.com/) contributed level fixes,
  wrote the current level editor ([earlier history](https://github.com/hellpig/magicor))
  and recorded a [video walkthrough of 75 levels](https://www.youtube.com/playlist?list=PLZr9Wbtug46at5jhAICo6ctHJzpMeWXmH).

### Special thanks

GNU, Debian, python.org, the libSDL and pygame hackers, the GIMP hackers (all
graphics were made with it), Michael Krause (author of SoundTracker, used for
the music), and Danc (http://www.lostgarden.com/) for his free textures. And
thanks to all the testers and puzzle fans out there!

## License

Public domain. See [LICENSE](LICENSE).
