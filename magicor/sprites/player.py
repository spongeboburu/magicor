"""
Player implementation.

Copyright 2006  Peter Gebauer. Licensed as Public Domain.
(see LICENSE for more info)
"""

from magicor.sprites import *
from magicor.sprites.blocks import *
from magicor.sprites.lights import Burning, IceDust
from magicor.sprites.world import Tube


class Player(PhysicsSprite):
    IMAGE = "sprites/player-penguin"

    def __init__(
        self,
        x,
        y,
        level,
        players,
        blocksGroup,
        fireGroup,
        worldGroup,
        lightGroup,
        enemyGroup,
        eyecandy=True,
    ):
        PhysicsSprite.__init__(
            self,
            level,
            x,
            y,
            32,
            32,
            {
                "default": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(1, 0),
                ),
                "die": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(29, 4),
                    AnimationFrame(30, 4),
                    JumpFrame(1),
                ),
                "falling": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/fall"),
                    AnimationFrame(17, 4),
                    AnimationFrame(18, 4),
                    JumpFrame(2),
                ),
                "happy": (
                    ImageFrame(self.IMAGE, 32, 48),
                    MoveFrame(0, -10),
                    AnimationFrame(17, 4),
                    MoveFrame(0, -4),
                    AnimationFrame(18, 4),
                    MoveFrame(0, -2),
                    AnimationFrame(17, 4),
                    MoveFrame(0, 2),
                    AnimationFrame(18, 4),
                    MoveFrame(0, 4),
                    AnimationFrame(18, 4),
                    MoveFrame(0, 10),
                    AnimationFrame(17, 4),
                    SoundFrame("samples/done"),
                    AnimationFrame(35, 32),
                ),
                # right side
                "stand-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(1, 8),
                    AttributeFrame("direction", 1),
                ),
                # Turning: face the camera for a moment, then the new way.
                "turn-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(0, 2),
                    AnimationFrame(1, 8),
                    AttributeFrame("direction", 1),
                ),
                "crouch-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(19, 8),
                ),
                "walk-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/walk"),
                    AnimationFrame(2, 2),
                    AnimationFrame(3, 2),
                    SoundFrame("samples/walk"),
                    AnimationFrame(2, 2),
                    AnimationFrame(1, 2),
                ),
                "crawl-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(20, 4),
                    AnimationFrame(19, 4),
                ),
                "jump-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/jump"),
                    MoveFrame(8, 0),
                    AnimationFrame(7, 4),
                    MoveFrame(8, -16),
                    AnimationFrame(8, 4),
                    MoveFrame(8, 0),
                    AnimationFrame(9, 4),
                    MoveFrame(8, -16),
                    AnimationFrame(1, 0),
                    CallbackFrame(self.doneJumping),
                ),
                "jump-tube-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/jump"),
                    MoveFrame(8, 0),
                    AnimationFrame(7, 4),
                    MoveFrame(8, -16),
                    AnimationFrame(8, 4),
                    MoveFrame(8, 0),
                    AnimationFrame(9, 4),
                    MoveFrame(8, -16),
                    AnimationFrame(27, 0),
                    CallbackFrame(self.doneJumping),
                ),
                "push-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/push"),
                    AnimationFrame(13, 2),
                    AnimationFrame(14, 2),
                    AnimationFrame(13, 2),
                    AnimationFrame(1, 0),
                    AttributeFrame("pushing", False),
                ),
                "tube-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(27, 0),
                ),
                "freeze-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(31, 2),
                    AnimationFrame(32, 4),
                    AnimationFrame(31, 2),
                    AnimationFrame(1, 0),
                    AttributeFrame("freezing", False),
                ),
                "crouch-freeze-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(23, 2),
                    AnimationFrame(24, 4),
                    AnimationFrame(23, 2),
                    AnimationFrame(19, 0),
                    AttributeFrame("freezing", False),
                ),
                "land-right": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/playerland"),
                    AnimationFrame(19, 4),
                    AnimationFrame(1, 0),
                ),
                # left side
                "stand-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(4, 8),
                    AttributeFrame("direction", -1),
                ),
                # Turning: face the camera for a moment, then the new way.
                "turn-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(0, 2),
                    AnimationFrame(4, 8),
                    AttributeFrame("direction", -1),
                ),
                "crouch-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(21, 8),
                ),
                "walk-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/walk"),
                    AnimationFrame(5, 2),
                    AnimationFrame(6, 2),
                    SoundFrame("samples/walk"),
                    AnimationFrame(5, 2),
                    AnimationFrame(4, 2),
                ),
                "crawl-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(22, 4),
                    AnimationFrame(21, 4),
                ),
                "jump-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/jump"),
                    MoveFrame(-8, -0),
                    AnimationFrame(10, 4),
                    MoveFrame(-8, -16),
                    AnimationFrame(11, 4),
                    MoveFrame(-8, 0),
                    AnimationFrame(12, 4),
                    MoveFrame(-8, -16),
                    AnimationFrame(4, 0),
                    CallbackFrame(self.doneJumping),
                ),
                "jump-tube-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/jump"),
                    MoveFrame(-8, -0),
                    AnimationFrame(10, 4),
                    MoveFrame(-8, -16),
                    AnimationFrame(11, 4),
                    MoveFrame(-8, 0),
                    AnimationFrame(12, 4),
                    MoveFrame(-8, -16),
                    AnimationFrame(28, 0),
                    CallbackFrame(self.doneJumping),
                ),
                "push-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/push"),
                    AnimationFrame(15, 2),
                    AnimationFrame(16, 2),
                    AnimationFrame(15, 2),
                    AnimationFrame(4, 0),
                    AttributeFrame("pushing", False),
                ),
                "tube-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(28, 0),
                ),
                "freeze-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(33, 2),
                    AnimationFrame(34, 4),
                    AnimationFrame(33, 2),
                    AnimationFrame(4, 0),
                    AttributeFrame("freezing", False),
                ),
                "crouch-freeze-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    AnimationFrame(25, 2),
                    AnimationFrame(26, 4),
                    AnimationFrame(25, 2),
                    AnimationFrame(21, 0),
                    AttributeFrame("freezing", False),
                ),
                "land-left": (
                    ImageFrame(self.IMAGE, 32, 48),
                    SoundFrame("samples/playerland"),
                    AnimationFrame(21, 4),
                    AnimationFrame(4, 0),
                ),
            },
            blocksGroup,
        )
        self.eyecandy = eyecandy
        self.players = players
        self.dead = False
        self.dieX = 0
        self.dieY = 0
        self.freezing = False
        self._usedIce = False  # was making or breaking ice until just now
        self.direction = 1
        self._deadCounter = 0
        self._finished = False
        self.jumping = False
        self.pushing = False
        self._reversing = False
        self._turnTimer = 0
        self.fireGroup = fireGroup
        self.vertical = 0
        self.worldGroup = worldGroup
        self.enemyGroup = enemyGroup
        self.lightGroup = lightGroup
        self._iceType = NormalIce
        self.setAnimation("stand-right")

    def canMove(self):
        return (
            self.moving == 0
            and not self.falling
            and not self.jumping
            and not self.pushing
            and not self.tubed
            and not self.dead
            and not self._finished
            and not self.freezing
        )

    def carry(self, ice, dy):
        """
        The ice under the player has started to fall (dy 0) or moved down
        by dy. Unless something else holds the player up, it falls along
        with the ice, in step, without input until it lands (as in any
        fall). Falling from the moment the ice does means input in that
        same frame can't start a step any more.

        While making or breaking ice the player stays up until it is done,
        and only then falls. Levels depend on that: it is what keeps the
        player above spikes that break the ice it stands on.
        """
        if self.freezing:
            return
        if self.dead or self._finished or self.jumping or self.tubed:
            return
        if self._supportedApartFrom(ice):
            return  # still standing on something else
        if self.moving and not self.falling:
            self._fallMidStep()
            if self.moving:
                dy = 0  # finishing the step, it falls under its own weight
        elif self.moving:
            return  # already falling and finishing its step
        self.y += dy
        self.rect.y = self.y
        if not self.falling:
            self.falling = True
            self.pushing = False
            self._turnTimer = 0
            self.eventFalling()

    # When the support goes partway through a step, a step at most this
    # many frames along is undone (the player is put back on its tile,
    # at most 4 pixels away); a step further along is finished falling.
    UNDO_STEP_FRAMES = 1

    def _fallMidStep(self):
        """Starting to fall partway through a step (self.moving)."""
        travelled = 8 - abs(self.moving)
        if travelled <= self.UNDO_STEP_FRAMES:
            self.x -= (4 if self.moving > 0 else -4) * travelled
            self.rect.x = self.x
            self.moving = 0
        # Otherwise _fallFinishingStep finishes it, frame by frame.

    def _fallFinishingStep(self):
        """
        The support went from under the player partway through a step:
        it falls at once, and drifts on at walking speed (4 pixels a frame,
        as fast as it falls) until the step is done, so it ends up right
        above the tile it was stepping to and falls on from there.
        """
        if self._supportedApartFrom(None):  # landed on something solid
            self.falling = False
            self.eventStop()
            return  # and the step carries on as a walk
        self.y += 4
        if self.moving > 0:
            self.x += 4
            self.moving -= 1
        else:
            self.x -= 4
            self.moving += 1

    def _supportedApartFrom(self, ice):
        """
        Whether anything but this ice block (or falling ice) is right
        below the player.
        """
        y = (self.y + self.height) // 32
        if y >= self.level.height:
            return False
        if (
            self.level[self.x // 32, y]
            or self.level[(self.x + self.width - 1) // 32, y]
        ):
            return True
        below = self.blocksGroup.getSprites(
            self.x, self.y + self.height, self.width, 0, self
        )
        return any(block is not ice and not block.falling for block in below)

    def _ridingIce(self):
        """Falling on ice that is still falling: the ice carries the player."""
        block = self.blocksGroup.getSprite(
            self.x, self.y + self.height, self.width, 0, self
        )
        return bool(block and block.falling)

    def eventFalling(self):
        self._reversing = False
        self.setAnimation("falling")

    def eventStop(self):
        if self.direction < 0:
            self.setAnimation("land-left")
        elif self.direction > 0:
            self.setAnimation("land-right")

    # Every turn is the same short stop, standing or mid-step: the player
    # turns on the spot and stays put for TURN_DELAY frames. Mid-step it
    # then walks back to the tile it came from; holding the new direction
    # walks on from there. A quick tap therefore only turns (needed to face
    # a side and make or break ice there). In game frames (25/s).
    TURN_DELAY = 5

    STEP_ANIMATIONS = (
        "walk-left",
        "walk-right",
        "crawl-left",
        "crawl-right",
    )
    # Still poses, which a new step or turn may cut short.
    STILL_ANIMATIONS = (
        "stand-left",
        "stand-right",
        "crouch-left",
        "crouch-right",
        "turn-left",
        "turn-right",
    )

    def _canAct(self):
        """
        Whether the current animation lets the player walk or turn now.
        Walk and crawl cycles last as long as a step (8 frames) but only
        count as done one update later, so the next step may start as soon
        as the last one ends; that keeps walking smooth. Still poses may be
        cut short too. Anything else (jumps, pushes, landing) must finish.
        """
        return (
            self.isDone()
            or self._animationName in self.STEP_ANIMATIONS
            or self._animationName in self.STILL_ANIMATIONS
        )

    def _readyToStep(self):
        return self._turnTimer == 0 and self._canAct()

    def _turn(self, direction, animation):
        self.direction = direction
        self._turnTimer = self.TURN_DELAY
        self.setAnimation(animation)

    def _reverseStep(self, direction):
        """
        Turn back in the middle of a walk or crawl step (or while turning
        back from one): turn on the spot like a standing turn, then head
        back to the tile the step started from, so the player still ends
        up exactly on a tile. Returns whether the step was reversed.
        """
        if (
            self.moving * direction >= 0  # standing still, or same way
            or self.falling
            or self.jumping
            or self.pushing
            or self.tubed
            or self.dead
            or self._finished
            or self.freezing
            or not (self._reversing or self._animationName in self.STEP_ANIMATIONS)
        ):
            return False
        travelled = 8 - abs(self.moving)  # in 4-pixel steps
        if travelled == 0:
            return False
        origin = self.x + direction * travelled * 4
        if self.blocksGroup.getSprite(origin, self.y, self.width, self.height, self):
            return False  # something has dropped into the tile we left
        if not self._reversing:
            crawling = self._animationName.startswith("crawl")
            self._reversing = "crawl" if crawling else "walk"
        side = "left" if direction < 0 else "right"
        self.moving = direction * travelled
        self._turn(
            direction, ("crouch-%s" if self._reversing == "crawl" else "turn-%s") % side
        )
        return True

    def _finishReversal(self):
        """
        Back on the tile a reversed step started from: stand there, facing
        the new way. Holding the direction walks straight on (the turn
        delay is long over), so the return and the next step flow together.
        """
        self._reversing = False
        side = "left" if self.direction < 0 else "right"
        if self.blockedAbove():
            self.setAnimation("crouch-%s" % side)
        else:
            self.setAnimation("stand-%s" % side)

    def _fallingIceBeside(self, direction):
        """
        Whether ice is falling past on this side. It can't be kicked in mid
        air, so the player waits for it to land or drop out of the way.
        """
        x = self.x + self.width if direction > 0 else self.x - 1
        blocks = self.blocksGroup.getSprites(x, self.y, 0, self.height, self, Ice)
        return any(block.falling for block in blocks)

    def goLeft(self):
        if self._reverseStep(-1) or not self.canMove():
            return
        if self.direction < 0:
            if self._readyToStep() and not self._fallingIceBeside(-1):
                if self.blockedAbove() or (
                    self.blockedLeftAbove() and not self.blockedLeft()
                ):
                    self.setAnimation("crawl-left")
                else:
                    self.setAnimation("walk-left")
                self.moving = -8
        elif self._canAct():
            self._turn(-1, "crouch-left" if self.blockedAbove() else "turn-left")

    def goRight(self):
        if self._reverseStep(1) or not self.canMove():
            return
        if self.direction > 0:
            if self._readyToStep() and not self._fallingIceBeside(1):
                if self.blockedAbove() or (
                    self.blockedRightAbove() and not self.blockedRight()
                ):
                    self.setAnimation("crawl-right")
                else:
                    self.setAnimation("walk-right")
                self.moving = 8
        elif self._canAct():
            self._turn(1, "crouch-right" if self.blockedAbove() else "turn-right")

    def goDown(self):
        if self.canMove() and not self.tubed:
            tube = self.worldGroup.getSprite(
                self.x, self.y + 32, self.width, 0, self, Tube
            )
            matching = tube and tube.getMatching() or None
            if tube and tube.direction == "up" and matching and not matching.blocked():
                self.x = tube.x
                self.tubed = True
                self.moving = 0
                self.vertical = 8
                if self.direction > 0:
                    self.setAnimation("tube-right")
                else:
                    self.setAnimation("tube-left")

    def goUp(self):
        if self.canMove() and not self.tubed:
            tube = self.worldGroup.getSprite(
                self.x, self.y - 32, self.width, 0, self, Tube
            )
            matching = tube and tube.getMatching() or None
            if (
                tube
                and tube.direction == "down"
                and matching
                and not matching.blocked()
            ):
                self.x = tube.x
                self.tubed = True
                self.moving = 0
                self.vertical = -8
                if self.direction > 0:
                    self.setAnimation("tube-right")
                else:
                    self.setAnimation("tube-left")

    def standing(self):
        if self.direction > 0:
            if self.blockedAbove():
                if not self._animationName.startswith(
                    "crouch"
                ) and not self._animationName.startswith("crawl"):
                    self.setAnimation("crouch-right")
            else:
                if not self._animationName.startswith(
                    "stand"
                ) and not self._animationName.startswith("walk"):
                    self.setAnimation("stand-right")
        elif self.direction < 0:
            if self.blockedAbove():
                if not self._animationName.startswith(
                    "crouch"
                ) and not self._animationName.startswith("crawl"):
                    self.setAnimation("crouch-left")
            else:
                if not self._animationName.startswith(
                    "stand"
                ) and not self._animationName.startswith("walk"):
                    self.setAnimation("stand-left")
        self.x = (self.x // 32) * 32
        self.y = (self.y // 32) * 32

    def manipulateIce(self):
        # Not twice in a row in the air: holding the key would keep the player
        # there.
        if self.canMove() and (self.blockedBelow() or not self._usedIce):
            if (
                self.direction > 0
                and self.x // 32 < self.level.width - 1
                and not self.level[self.x // 32 + 1, self.y // 32 + 1]
                and not self.fireGroup.getSprite(
                    self.x + self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
                and not self.enemyGroup.getSprite(
                    self.x + self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
            ):
                block = self.blocksGroup.getSprite(
                    self.x + self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
                x, y = (self.x // 32) * 32 + 32, (self.y // 32) * 32 + 32
                if block:
                    block.life = 0
                    block.kill()
                else:
                    i = self._iceType(
                        x,
                        y,
                        self.level,
                        self.blocksGroup,
                        self.lightGroup,
                        self.players,
                        self.enemyGroup,
                        self.eyecandy,
                    )
                    i.setAnimation("create")
                    self.lightGroup.add(IceDust(self.x + 20, self.y, x, y, 1))
                    self.resources.playSound("samples/createice")
                if self.blockedAbove():
                    self.setAnimation("crouch-freeze-right")
                else:
                    self.setAnimation("freeze-right")
                self.freezing = True
            elif (
                self.direction < 0
                and self.x // 32 > 0
                and not self.level[(self.x - 1) // 32, self.y // 32 + 1]
                and not self.fireGroup.getSprite(
                    self.x - self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
                and not self.enemyGroup.getSprite(
                    self.x - self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
            ):
                block = self.blocksGroup.getSprite(
                    self.x - self.width,
                    self.y + self.height,
                    self.width,
                    self.height,
                    self,
                )
                x, y = (self.x // 32) * 32 - 32, (self.y // 32) * 32 + 32
                if block:
                    block.life = 0
                    block.kill()
                else:
                    i = self._iceType(
                        x,
                        y,
                        self.level,
                        self.blocksGroup,
                        self.lightGroup,
                        self.players,
                        self.enemyGroup,
                        self.eyecandy,
                    )
                    i.setAnimation("create")
                    self.lightGroup.add(IceDust(self.x - 20, self.y, x, y, -1))
                    self.resources.playSound("samples/createice")
                if self.blockedAbove():
                    self.setAnimation("crouch-freeze-left")
                else:
                    self.setAnimation("freeze-left")
                self.freezing = True

    def testFall(self):
        return bool(
            not self.blockedBelow()
            and not self.jumping
            and not self.pushing
            and not self.tubed
            and not self.dead
            and not self._finished
            and not self.freezing
        )

    def die(self):
        if not self.dead:
            self.dead = True
            self._finished = False
            self._deadCounter = 0
            self.dieX = random.randint(-40, 40) / 10.0
            self.dieY = random.randint(-80, -60) / 10.0
            self.setAnimation("die")
            self.resources.playSound("samples/playerdie")

    def finished(self):
        if not self.dead and not self._finished and self.canMove():
            self.setAnimation("happy")
            self._finished = True

    def doAction(self, action):
        if action == "die":
            self.die()

    def physics(self):
        self._usedIce = self.freezing
        turning = self._turnTimer > 0
        if turning:
            self._turnTimer -= 1
        if self.dead:
            self.x += self.dieX
            self.y += self.dieY
            self.dieY += 0.5
            self._deadCounter += 1
            if self._deadCounter % 4 == 0:
                self.lightGroup.add(
                    Burning(
                        self.x - random.randint(8, 24),
                        self.y - random.randint(8, 24),
                        0,
                        -1,
                    )
                )
        elif self.falling and self.moving:
            self._fallFinishingStep()
        elif self.falling and self._ridingIce():
            pass  # carried down by the ice (see carry)
        elif not self._finished:
            wasFalling = self.falling
            moving = self.moving
            if turning and self._reversing:
                # Turning back mid-step: stay put until the turn is done.
                moving, self.moving = self.moving, 0
                PhysicsSprite.physics(self)
                if not self.falling:
                    self.moving = moving
            else:
                if self._reversing and self._animationName not in self.STEP_ANIMATIONS:
                    # Turned: now walk (or crawl) back to the tile.
                    side = "left" if self.direction < 0 else "right"
                    self.setAnimation("%s-%s" % (self._reversing, side))
                PhysicsSprite.physics(self)
                if self._reversing and self.moving == 0:
                    self._finishReversal()
            if not self.jumping and not self.pushing:
                if self.moving > 6 and self.blockedRight():
                    tube = self.worldGroup.getSprite(
                        self.x + self.width, self.y, 0, self.height, self, Tube
                    )
                    matching = tube and tube.getMatching() or None
                    if (
                        tube
                        and tube.direction == "left"
                        and matching
                        and not matching.blocked()
                    ):
                        if not self.tubed:
                            self.tubed = True
                            self.moving += 1
                            self.setAnimation("tube-right")
                    else:
                        block = self.blocksGroup.getSprite(
                            self.x + self.width, self.y, 0, self.height, self, Ice
                        )
                        if (
                            not block or block.blockedRight()
                        ) and not self.blockedAbove():
                            tube = self.worldGroup.getSprite(
                                self.x + self.width,
                                self.y - self.height,
                                self.width,
                                self.height,
                                self,
                                Tube,
                            )
                            if (
                                tube and tube.direction == "left"
                            ) or not self.blockedRightAbove():
                                self.jumping = True
                                if tube:
                                    self.setAnimation("jump-tube-right")
                                    self.tubed = True
                                else:
                                    self.setAnimation("jump-right")
                                self.moving = 0
                        elif (
                            block
                            and not block.blockedRight()
                            and block.y + 4 < self.y + 32
                        ):  # block.top+4<self.bottom
                            self.pushing = True
                            block.push(1)
                            self.setAnimation("push-right")
                            self.moving = 0
                elif self.moving < -6 and self.blockedLeft():
                    tube = self.worldGroup.getSprite(
                        self.x - 1, self.y, 0, self.height, self, Tube
                    )
                    matching = tube and tube.getMatching() or None
                    if (
                        tube
                        and tube.direction == "right"
                        and matching
                        and not matching.blocked()
                    ):
                        if not self.tubed:
                            self.tubed = True
                            self.moving -= 1
                            self.setAnimation("tube-left")
                    else:
                        block = self.blocksGroup.getSprite(
                            self.x - 1, self.y, 0, self.height, self, Ice
                        )
                        if (
                            not block or block.blockedLeft()
                        ) and not self.blockedAbove():
                            tube = self.worldGroup.getSprite(
                                self.x - self.width,
                                self.y - self.height,
                                self.width,
                                self.height,
                                self,
                                Tube,
                            )
                            if (
                                tube and tube.direction == "right"
                            ) or not self.blockedLeftAbove():
                                self.jumping = True
                                if tube:
                                    self.setAnimation("jump-tube-left")
                                    self.tubed = True
                                else:
                                    self.setAnimation("jump-left")
                                self.moving = 0
                        elif (
                            block
                            and not block.blockedLeft()
                            and block.y + 4 < self.y + 32
                        ):  # block.top+4<self.bottom
                            self.pushing = True
                            block.push(-1)
                            self.setAnimation("push-left")
                            self.moving = 0
                elif self.moving == 0 and self.tubed and self.vertical == 0:
                    tube = self.worldGroup.getSpriteAt(self.x, self.y, self, Tube)
                    if tube:
                        tube.output(self)
                    else:
                        self.tubed = False
                        self.standing()
                elif self.vertical > 0:
                    self.y += 4
                    self.vertical -= 1
                elif self.vertical < 0:
                    self.y -= 4
                    self.vertical += 1
                elif self.moving == 0 and self.isDone():
                    self.standing()
            # big if end (jumping,  etc)
            if self.x < 0:
                self.x = 0
            elif self.x + self.width > self.level.width * 32:
                self.x = self.level.width * 32 - self.width
            if self.falling and not wasFalling and moving:
                self.moving = moving
                self._fallMidStep()
        # end if dead
        if self.y - self.height > self.level.height * 32:
            self.kill()
            return

    def doneJumping(self):
        self.jumping = False
        self.x = (self.x // 32) * 32
        self.y = (self.y // 32) * 32

    def draw(self, surface):
        surface.blit(
            self.image,
            (self.x, self.y - 16),
            (self._frameIndex * self.width, 0, self.width, self.height + 16),
        )

    def hack_info_vel(self):
        if self.vertical:
            self.veldir[1] = self.vertical // abs(self.vertical)
            self.fasteness = 4
        else:
            self.veldir[1] = 0
        if self.jumping or self.freezing or self.pushing:
            self.veldir[0] = 0
            self.fasteness = 0
        elif not self.moving and self.isDone:
            self.veldir[0] = 0
            self.fasteness = 0
        else:
            self.veldir[0] = self.direction
            self.fasteness = 4
