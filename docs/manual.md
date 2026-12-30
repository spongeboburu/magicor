# Magicor manual

![Magicor](images/screenshot01.png)

Magicor is a fast-paced puzzle game that you can play for five minutes or for
hours, depending on how much time you have and how much you like it. The
objective is to extinguish burning fires using blocks of ice, either created by
the player or placed by the game itself. Learning the game physics and controls
is easy; solving some of the levels is not.

The game is free, released into the public domain (see [LICENSE](../LICENSE)),
and was developed with free tools and libraries on free platforms. Enjoy it!

## Game objective

The objective of the game is to extinguish all burning fires. You do this by
pushing or dropping ice blocks so they collide with the fires.

| Object    | Looks like                            |
|-----------|---------------------------------------|
| Player    | ![Player](images/player.png)          |
| Ice block | ![Ice block](images/ice.png)          |
| Fire      | ![Fire](images/fire.png)              |

To push an ice block, just walk towards it. Try to walk through it, even: the
player kicks the ice block once in contact with it, and the block slides until
it hits a wall or falls down.

![Like the arrows suggest, just walk towards the ice block.](images/screenshot02.png)

*Like the arrows suggest, just walk towards the ice block.*

![Kicking the ice block towards the fire.](images/screenshot03.png)

*Try walking past the ice block: the player kicks it, and the ice block slides
towards the fire, eventually hitting it and extinguishing it.*

That is how you push an existing block of ice, but the player can also create
and destroy ice blocks with the action button. The player can only create and
destroy ice blocks diagonally *below* itself, on the side it is facing. Hold the
action button to keep creating and destroying ice there.

To face the other way without moving, tap the other direction briefly: the
player turns on the spot. Hold the direction and it walks on after turning.
Changing direction in the middle of a step turns the player around and takes it
back to the tile it came from, so it always stops right on a tile.

![A level where you have to create your own ice blocks.](images/screenshot04.png)

*A clear case of having to create your own ice blocks. Walk up to the ledge and
press the action button. The tutorial arrows show that something needs to be
done no less than four times.*

![A newly created block of ice.](images/screenshot05.png)

*\*Swosh\* and there's the newly created block of ice. The block freezes stuck
to the ledge, so the player can safely stand on it.*

![A bridge of connected ice blocks.](images/screenshot06.png)

*The player has now created a bridge of connected ice blocks all the way to
above the fire.*

![Destroying a block to drop the last one onto the fire.](images/screenshot07.png)

*Step back one block and sever the connection by destroying a block of ice, so
the rightmost ice block is disconnected. Once disconnected, it falls towards the
fire, and when it hits the fire, the fire is extinguished. Mission
accomplished!*

You can only push an ice block if nothing is on its other side. Even another
ice block stops an ice block from being pushed.

![Ice blocks that are too heavy to push.](images/screenshot08.png)

*These ice blocks are too heavy to push.*

![The player climbing on top of the blocks.](images/screenshot09.png)

*So the player simply climbs up. The player can only climb onto blocks that are
within reach (one block high).*

Once on top of ice blocks, you can destroy one of them or jump down on the
other side. The player climbs whenever you try to push an ice block that is
next to another ice block or a solid ledge.

How falling works: a single ice block, or a row of connected ice blocks, falls
unless it is supported by something solid below it or connected to something
solid. It keeps falling until it hits something solid, is destroyed, or falls
into oblivion below the screen.

If the ice you are standing on falls, you fall with it, and you can't walk or
use ice until you land. The same goes for any fall: once you are falling, you
are at the mercy of gravity. If you are making or breaking ice at that moment, you
finish that first and then fall.

### Tubes

![The player above the openings of a tube maze.](images/tubes.png)

*Tubes take the player from one opening to another. Where they lead is up to
you to find out.*

Many levels have tubes. To travel through a tube, walk into an opening that
faces sideways, or stand at an opening above or below you and press up or down.
The tube carries you to its other end, as long as that end isn't blocked. Only
the player fits through tubes; ice blocks and enemies don't.

## Complications

You didn't think all levels would be as easy as the tutorial ones, did you?
Several more elements make the levels harder to solve.

| Object       | Looks like                                   | What it does |
|--------------|----------------------------------------------|--------------|
| Spikes       | ![Spikes](images/spikes.png)                 | Nearly invisible, buried in solid ground. When the player or an ice block comes near, spikes shoot out, killing the player or destroying the ice block. |
| Active lava  | ![Active lava](images/lava.png)              | Kills the player and destroys ice on touch. |
| Dormant lava | ![Dormant lava](images/dormant-lava.png)     | Harmless to the player and to ice blocks, but beware: if a burning fire touches it, it ignites and becomes active, lethal lava. |
| Trapola      | ![Trapola](images/trapola.png)               | A trap box (Pompei theme). When anything touches it, whether the player, an ice block or an enemy, it explodes and releases waves of seekers ![Seeker](images/seeker.png) that home in on the player and kill it if they reach it. |

To make things even worse, many levels have moving enemies that kill the player
on touch. Luckily for the player, you can destroy enemies by squishing them
between an ice block and something solid or another ice block. Enemies move and
look different depending on the level's theme. Here are some examples:

| Enemy                     | Looks like                   |
|---------------------------|------------------------------|
| Scarab (Egypt theme)      | ![Scarab](images/scarab.png) |
| Blob (Space theme)        | ![Blob](images/blob.png)     |

With these very dangerous extras, the game can get quite complicated despite
its simple physics. Many levels need logic and timing as well as a good deal of
intuition. Good luck!

## Playing the levels

Choose **play** on the title screen to get to the level selector. Pick a level
with up and down, and start it with action. The selector opens on the level you
last started, even after you quit the game; the first time, it opens on the
first level you haven't completed.

To quit, choose **quit** on the title screen or press escape there; the game
asks first, and escape again (or **no**) stays.

When the last fire is out, the penguin celebrates and the game shows your time
and your best time for the level. Then choose **next** to go on to the following
level (after the last level, that is the first one again), or **retry** to play
the same level again. Whichever you choose stays the default for the rest of
the session.

![The prompt after completing a level.](images/level-complete.png)

If the player dies, or falls out of the bottom of the level, the level simply
starts over.

Press escape (or enter) during a level to open the game menu:

| Menu entry      | What it does                                         |
|-----------------|------------------------------------------------------|
| continue        | Back to the level.                                   |
| retry           | Restart the level.                                   |
| options         | Change the options (see [Configuration](#configuration)). |
| level selection | Back to the level selector.                          |
| quit            | Quit the game, after asking.                         |

Press escape again, or choose **continue**, to close the menu and carry on.
As the menu opens on **continue**, pressing enter (or start on a gamepad) twice
pauses and resumes.

## Controls

The default keyboard controls are:

| Key         | In game                      | In menus                     |
|-------------|------------------------------|------------------------------|
| Left, right | Walk, turn, push, climb      | Change values                |
| Up, down    | Enter a tube above or below  | Move up and down             |
| Space       | Create or destroy ice        | Select or toggle an option   |
| Enter       | Open the game menu           | Select (same as Space)       |
| Escape      | Open or close the game menu  | Go back                      |

With a gamepad, use the d-pad or left stick to move, **A** for action, **Start**
to select in menus, and **Start** or **Back** for the game menu. Magicor uses SDL's game
controller support, so most modern gamepads work without any setup; devices SDL
doesn't recognize as gamepads are ignored.

The player climbs by itself: walk into an ice block or ledge one block high
that can't be pushed, and the player climbs on top of it.

You can rebind the keyboard and gamepad controls in the options menu, except the
Escape key, which can only be changed in the
[configuration file](#configuration-file) (`key-escape`).

## Configuration

You can configure Magicor in three ways: in the in-game options menu, with
command-line options, or by editing your configuration file.

### In-game options

| Option            | What it does |
|-------------------|--------------|
| Fullscreen        | Fullscreen or windowed. Toggle with action. |
| Sound             | Sound effects on or off. Toggle with action. |
| Music             | Music on or off. Toggle with action. |
| Eyecandy          | Turn off to disable extra graphical effects. Toggle with action. |
| Sound vol         | Sound volume from 0 (silent) to 100 (loud). Change with left and right. |
| Music vol         | Music volume from 0 (silent) to 100 (loud). Change with left and right. |
| Keyboard controls | Rebind the keyboard keys. Enter the submenu with action. |
| Gamepad controls  | Rebind the gamepad. Enter the submenu with action. |

If both sound and music are off when the game starts, audio is not initialized
at all.

### Configuration file

Your own settings are saved to `magicor.conf` in your Magicor user directory:

| Platform | User directory |
|----------|----------------|
| Linux and other Unix | `~/.config/magicor` (or `$XDG_CONFIG_HOME/magicor`) |
| Windows  | `%APPDATA%\magicor` |
| macOS    | `~/Library/Application Support/magicor` |

If you played an old version of Magicor, the first run copies your old
`~/.magicor` there.

Your settings override the bundled defaults in
[`magicor/default.conf`](../magicor/default.conf), which lists every setting.
A typical file looks like this:

```
eyecandy = 1
fullscreen = 0
joystick = 1
key-action = space
music = 1
music_vol = 100
sound = 1
sound_vol = 100
```

Boolean values are 0 or 1. Keys are given by name, such as `up`, `space` or
`left ctrl`. The game also keeps track of your progress here: your best time
for each level (`time_` followed by the level's title, in seconds) and the
level you last started (`last-level`).

You can also put your own levels in a `levels` folder in your user directory.
The [level editor guide](editor.md) explains how to make them.

### Command-line options

```
usage: magicor [-h] [-c PATH] [-j 0|1] [-m 0|1] [-s 0|1] [-f 0|1] [-d 0|1]
               [-k KEYS]

Magicor, a puzzle game: push ice blocks into fires.

options:
  -h, --help            show this help message and exit
  -c, --config PATH     default settings file to read before the player's own
                        (default: the bundled default.conf)
  -j, --joystick 0|1    enable/disable gamepad support
  -m, --music 0|1       enable/disable music
  -s, --sound 0|1       enable/disable sound
  -f, --fullscreen 0|1  enable/disable fullscreen
  -d, --dev 0|1         enable developer keys and levels
  -k, --keysprintdbg KEYS
                        keys that enable selective printing of debug info,
                        separated by ':'
```
