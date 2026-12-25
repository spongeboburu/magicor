"""
Gameplay regression tests: solve the tutorial levels the way a player
would, and check that the game's physics behave (blocks block, pushed
ice slides, ice can be created and destroyed, fires go out).
"""

import pygame
import pytest
from conftest import settle

from magicor.sprites.player import Player


def act(state, *moves):
    """
    Make the player do each move ("goRight", "manipulateIce", ...).
    Like the keys, going the other way first only turns the player.
    """
    for move in moves:
        getattr(state.player, move)()
        settle(state)


def test_player_is_blocked_by_ice(play):
    state = play("level-01.lvl")
    player, ice = state.player, next(iter(state.blocks))
    player.x, player.y = ice.x - player.width, ice.y
    player.rect.topleft = (player.x, player.y)
    assert player.blockedRight()
    assert not player.blockedLeft()


def test_push_ice_into_fire(play):
    """Level 1: walk right, kick the ice block into the fire."""
    state = play("level-01.lvl")
    player, ice = state.player, next(iter(state.blocks))
    start = ice.x
    state.controls.setKey(pygame.K_RIGHT)
    for _ in range(150):
        state.run()
        # The player must never walk into the block.
        assert player.x + player.width <= ice.x or ice.x > start
        if state.fires.count() == 0:
            break
    assert ice.x > start, "the ice block was never pushed"
    assert state.fires.count() == 0, "the fire is still burning"
    assert not player.dead


def test_build_bridge_and_drop_ice_on_fire(play):
    """
    Level 2: build a bridge of ice over the pit, then destroy the
    block holding up the last one so it falls onto the fire.
    """
    state = play("level-02.lvl")
    level = state.level
    act(state, "goRight", "goRight", "goRight")  # to the end of the ledge
    assert state.player.x == 9 * 32

    for column in (10, 11, 12, 13):
        act(state, "manipulateIce")  # create ice diagonally below-right
        block = state.blocks.getSpriteAt(column * 32, 9 * 32, None)
        assert block is not None, "no ice created at column %d" % column
        assert not level[column, 9]
        if column < 13:
            act(state, "goRight")  # walk out onto the new block
            assert state.player.y == 8 * 32, "fell through the ice bridge"

    # Turn, step back onto column 11, and turn to face the bridge again.
    act(state, "goLeft", "goLeft", "goRight")
    assert (state.player.x, state.player.y) == (11 * 32, 8 * 32)
    act(state, "manipulateIce")  # destroy column 12: column 13 drops
    for _ in range(60):
        state.run()
    assert state.fires.count() == 0, "the dropped ice didn't put out the fire"


def test_walking_is_smooth(play):
    """Holding a direction moves the player on every frame, across tiles."""
    state = play("level-01.lvl")
    player = state.player
    state.controls.setKey(pygame.K_RIGHT)
    xs = []
    for _ in range(3 * 8):  # three tiles
        state.run()
        xs.append(player.x)
    steps = [b - a for a, b in zip(xs, xs[1:])]
    assert steps == [4] * len(steps), "walking paused: %s" % xs


def test_turning_takes_effect_after_a_step(play):
    state = play("level-01.lvl")
    player = state.player
    act(state, "goRight")
    act(state, "goLeft")  # turn only
    assert player.direction < 0
    x = player.x
    act(state, "goLeft")
    assert player.x == x - 32


@pytest.mark.parametrize("frames_right", [2, 4, 6])
def test_reversing_mid_step_returns_to_the_start_tile(play, frames_right):
    """
    Changing direction mid-step is the same turn as standing still: the
    player turns at once, stays put for the turn delay, then heads back
    and ends on the tile it started from.
    """
    state = play("level-01.lvl")
    player = state.player
    start = player.x
    state.controls.setKey(pygame.K_RIGHT)
    for _ in range(frames_right):
        state.run()
    assert player.x > start
    state.controls.unsetKey(pygame.K_RIGHT)
    state.controls.setKey(pygame.K_LEFT)
    state.run()
    state.controls.unsetKey(pygame.K_LEFT)
    assert player.direction < 0, "the player didn't turn at once"
    assert player._animationName == "turn-left"
    stopped = player.x
    for _ in range(Player.TURN_DELAY):
        state.run()
        assert player.x == stopped, "the player moved while turning"
    state.run()
    assert player.x < stopped, "the player didn't head back after the turn"
    settle(state)
    assert player.x == start
    assert player.direction < 0


def test_mid_step_turn_takes_as_long_as_a_standing_turn(play):
    """From the press, walking off the new way takes the same frames either way."""

    def frames_until_moving_left(state):
        frames = 0
        while True:
            before = state.player.x
            state.run()
            frames += 1
            if state.player.x < before:
                return frames
            assert frames < 30, "never walked left"

    state = play("level-01.lvl")
    act(state, "goRight")
    state.controls.setKey(pygame.K_LEFT)
    standing = frames_until_moving_left(state)
    state.controls.unsetKey(pygame.K_LEFT)

    state = play("level-01.lvl")
    act(state, "goRight")
    state.controls.setKey(pygame.K_RIGHT)
    state.run()
    state.run()
    state.controls.unsetKey(pygame.K_RIGHT)
    state.controls.setKey(pygame.K_LEFT)
    mid_step = frames_until_moving_left(state)
    state.controls.unsetKey(pygame.K_LEFT)
    assert mid_step == standing


def _reverse_after(state, frames_right, frames_left):
    """Walk right briefly, then hold left for a while and let go."""
    state.controls.setKey(pygame.K_RIGHT)
    for _ in range(frames_right):
        state.run()
    state.controls.unsetKey(pygame.K_RIGHT)
    state.controls.setKey(pygame.K_LEFT)
    for _ in range(frames_left):
        state.run()
    state.controls.unsetKey(pygame.K_LEFT)
    settle(state)


@pytest.mark.parametrize("frames_right", [2, 3, 5])
@pytest.mark.parametrize("frames_left", [1, 2, 4, 6])
def test_quick_reversal_never_overshoots(play, frames_right, frames_left):
    """A quick tap the other way mid-step returns to the start tile, no further."""
    state = play("level-01.lvl")
    start = state.player.x
    _reverse_after(state, frames_right, frames_left)
    assert state.player.x == start
    assert state.player.direction < 0


def test_holding_after_reversal_walks_on(play):
    state = play("level-01.lvl")
    act(state, "goRight")  # room to walk left (tile 4 is the ledge's end)
    start = state.player.x
    _reverse_after(state, 2, 12)  # turn, back, then one step left
    assert state.player.x == start - 32


def test_standing_turn_only_turns_on_a_tap(play):
    """Standing still, a tap the other way turns without moving."""
    state = play("level-01.lvl")
    act(state, "goRight")  # room to walk left
    start = state.player.x
    state.controls.setKey(pygame.K_LEFT)
    for _ in range(Player.TURN_DELAY - 1):
        state.run()
    state.controls.unsetKey(pygame.K_LEFT)
    settle(state)
    assert state.player.x == start
    assert state.player.direction < 0


def test_standing_turn_then_hold_walks(play):
    state = play("level-01.lvl")
    act(state, "goRight")
    start = state.player.x
    state.controls.setKey(pygame.K_LEFT)
    frames = 0
    while state.player.x == start:
        state.run()
        frames += 1
        assert frames < 20, "never started walking"
    state.controls.unsetKey(pygame.K_LEFT)
    settle(state)
    assert state.player.x == start - 32
    # Turned on the first frame, walked once the turn delay had passed.
    assert frames == Player.TURN_DELAY + 2


def _add_ceiling(state):
    """Put a low ceiling over the start of level 1, so the player crawls."""
    for column in range(3, 10):
        state.level[column, 7] = "tiles/squares"
    assert state.player.blockedAbove()


def test_crouched_turn_only_turns_on_a_tap(play):
    state = play("level-01.lvl")
    _add_ceiling(state)
    act(state, "goRight")  # crawl one tile, for room to the left
    assert state.player._animationName.startswith("crawl")
    start = state.player.x
    state.controls.setKey(pygame.K_LEFT)
    for _ in range(Player.TURN_DELAY - 1):
        state.run()
    state.controls.unsetKey(pygame.K_LEFT)
    settle(state)
    assert state.player.x == start
    assert state.player.direction < 0
    assert state.player._animationName == "crouch-left"


def test_crouched_turn_then_hold_crawls(play):
    state = play("level-01.lvl")
    _add_ceiling(state)
    act(state, "goRight")
    start = state.player.x
    state.controls.setKey(pygame.K_LEFT)
    frames = 0
    while state.player.x == start:
        state.run()
        frames += 1
        assert frames < 20, "never started crawling"
    state.controls.unsetKey(pygame.K_LEFT)
    assert state.player._animationName == "crawl-left"
    settle(state)
    assert state.player.x == start - 32
    assert frames == Player.TURN_DELAY + 2  # same delay as standing up


@pytest.mark.parametrize("frames_left", [1, 2, 4])
def test_quick_reversal_mid_crawl_returns_to_start(play, frames_left):
    state = play("level-01.lvl")
    _add_ceiling(state)
    act(state, "goRight")  # room to the left
    start = state.player.x
    _reverse_after(state, 3, frames_left)
    assert state.player.x == start
    assert state.player.direction < 0


def _stand_on_dropping_ice(state, drop):
    """Put the player on an ice block that will fall `drop` tiles."""
    level, player, ice = state.level, state.player, next(iter(state.blocks))
    for column in range(0, 4):
        level[column, 10 + drop] = "tiles/squares"
    level[2, 10] = "tiles/squares"
    ice.x, ice.y = 2 * 32, 9 * 32
    player.x, player.y = 2 * 32, ice.y - player.height
    settle(state)
    level[2, 10] = None  # pull the support away
    return player, ice


@pytest.mark.parametrize("drop", [1, 3])
def test_player_falls_in_step_with_the_ice_below(play, drop):
    state = play("level-01.lvl")
    player, ice = _stand_on_dropping_ice(state, drop)
    falls = []
    original = player.setAnimation

    def setAnimation(name, *args, **kwargs):
        if name == "falling":
            falls.append(name)
        return original(name, *args, **kwargs)

    player.setAnimation = setAnimation
    # Held from the very frame the ice comes loose: no step may start.
    state.controls.setKey(pygame.K_RIGHT)
    for frame in range(drop * 8 + 10):
        state.run()
        if frame == 0:
            assert player.falling, "the player didn't fall with the ice at once"
        if ice.falling and ice.y > 9 * 32:
            assert player.falling, "the player didn't fall with the ice"
            assert player.y + player.height == ice.y, "the player lags the ice"
        if player.falling:
            assert player.x == ice.x, "the player moved while falling"
            if frame == drop * 8 - 1:
                break  # the ice lands next frame: stop before walking on
    state.controls.unsetKey(pygame.K_RIGHT)
    settle(state)
    assert falls == ["falling"], "the fall animation restarted"
    assert not ice.falling and not player.falling
    assert player.y + player.height == ice.y == (9 + drop) * 32
    assert player.x == ice.x


def test_falling_ice_cuts_short_making_ice(play):
    """Level 2: drop the bridge the player stands on; it falls at once."""
    state = play("level-02.lvl")
    act(state, "goRight", "goRight", "goRight")
    for column in (10, 11, 12, 13):
        act(state, "manipulateIce")
        if column < 13:
            act(state, "goRight")
    act(state, "goLeft", "goLeft")  # on column 11, facing left
    player = state.player
    player.manipulateIce()  # destroy column 10: the bridge falls
    under = state.blocks.getSpriteAt(11 * 32, 9 * 32, None)
    state.run()
    state.run()
    assert player.falling and player._animationName == "falling"
    assert player.y + player.height == under.y


def _mid_step_on_ice(state, travelled):
    """The player on an ice block, `travelled` frames into a step right."""
    level, player, ice = state.level, state.player, next(iter(state.blocks))
    for column in range(0, 6):
        level[column, 12] = "tiles/squares"  # a floor two tiles down
    level[2, 10] = "tiles/squares"
    ice.x, ice.y = 2 * 32, 9 * 32
    player.x, player.y = 2 * 32, ice.y - player.height
    settle(state)
    player.setAnimation("walk-right")
    player.moving = 8 - travelled
    player.x += 4 * travelled
    return player, ice


def _watch_fall(state, player):
    """Run until the player has landed; return its path."""
    path = []
    for _ in range(60):
        state.run()
        path.append((player.x, player.y))
        if not player.falling and player.canMove() and len(path) > 2:
            break
    return path


@pytest.mark.parametrize("travelled", [2, 4, 7])
@pytest.mark.parametrize("how", ["ice falls", "ice breaks"])
def test_losing_support_mid_step_finishes_the_step_falling(play, travelled, how):
    state = play("level-01.lvl")
    player, ice = _mid_step_on_ice(state, travelled)
    start = (player.x, player.y)
    if how == "ice falls":
        state.level[2, 10] = None  # the ice drops away
    else:
        ice.life = 0  # the ice is destroyed (lava, a trap, ...)
        ice.kill()
    path = _watch_fall(state, player)
    # Falls at once, drifting diagonally at walking speed, no snapping.
    # (Ice that drops is only marked as falling at the end of a frame, so
    # the player has walked on that frame, as in any frame before.)
    steps = [(b[0] - a[0], b[1] - a[1]) for a, b in zip([start] + path, path)]
    sideways = [(dx, dy) for dx, dy in steps if dx]
    assert sum(dx for dx, _ in sideways) == 4 * (8 - travelled), steps
    assert all(dx == 4 for dx, _ in sideways), steps
    walked = 1 if how == "ice falls" else 0
    assert all(dy == 4 for _, dy in sideways[walked:]), steps
    assert all(abs(dy) <= 4 for _, dy in steps), steps
    # Then straight down onto the floor, on the tile stepped to.
    assert (player.x, player.y) == (3 * 32, 11 * 32)
    assert not player.falling


def test_a_step_not_yet_begun_is_dropped_when_falling(play):
    """Walking off a ledge holding the key still drops straight down."""
    state = play("level-01.lvl")
    player, ice = _mid_step_on_ice(state, 0)
    player.moving = 8  # accepted, not moved yet
    ice.life = 0
    ice.kill()
    _watch_fall(state, player)
    assert (player.x, player.y) == (2 * 32, 9 * 32)  # onto the tile below


@pytest.mark.parametrize(
    "how, travelled, landing",
    [
        # The step walks on one frame before the ice is marked as falling,
        # then is undone: the player rides its ice down (to row 11).
        ("ice falls", 0, (2 * 32, 10 * 32)),
        # Undone at once: straight down onto the tile below the ice.
        ("ice breaks", 1, (2 * 32, 9 * 32)),
    ],
)
def test_a_step_barely_begun_is_undone_when_falling(play, how, travelled, landing):
    """At most one frame (4 pixels) into a step: back to the tile, then fall."""
    state = play("level-01.lvl")
    player, ice = _mid_step_on_ice(state, travelled)
    if how == "ice falls":
        state.level[2, 10] = None
    else:
        ice.life = 0
        ice.kill()
    path = _watch_fall(state, player)
    assert max(x for x, _ in path) <= 2 * 32 + 4, "the player drifted off"
    assert (player.x, player.y) == landing
    assert not player.falling
