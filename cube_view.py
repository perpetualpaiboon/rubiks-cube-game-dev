"""Draws the 3D cube on screen, animates its turns, and lets the player look around it."""

import math
from collections import deque

from ursina import Entity, Quad, Vec3, color, time

import cube
import orientation

_STICKER_COLORS = {
    "white":    color.hex("#f4f4f0"),
    "red":      color.hex("#c8202f"),
    "green":    color.hex("#12a150"),
    "yellow":   color.hex("#ffd21f"),
    "orange":   color.hex("#ff7a1a"),
    "blue":     color.hex("#1c5fd6"),
}
_PIECE_COLOR = color.hex("#0b0c0f")


# Pieces are 1 apart, so these sizes are measured in pieces:
#   _PIECE_SIZE         how wide each black block is. A little less than 1 leaves a thin
#                       gap, so you can see where one piece ends and the next begins.
#   _STICKER_SIZE       how wide each colored square is. Smaller than the block, 
#                       so a black border shows around it.
#   _STICKER_DISTANCE   how far the sticker is from the middle of its piece. The surface
#                       is at 0.49 (half of 0.98), so 0.495 puts the sticker just above it.
_PIECE_SIZE =       0.98
_STICKER_SIZE =     0.86
_STICKER_DISTANCE = 0.495

_QUARTER_TURN_SECONDS = 0.18
_SETTLE_SPEED = 12  # a higher number settles faster


class _Turn:
    """One turn of a layer on screen."""

    def __init__(self, axis, positions, degrees, new_state):
        """Describe the turn. new_state is the state to show once it's finished."""
        self.axis =         axis
        self.positions =    positions
        self.degrees =      degrees
        self.new_state =    new_state
        self.progress =     0  # from 0 (just started) to 1 (finished)


class CubeView:
    """The cube on screen.

    A state is the 54 sticker colors, as described in cube.py.
    This class only shows the state it is given.
    """

    def __init__(self, state, on_cube_rotated):
        """Build the cube and show the given state.

        on_cube_rotated is called with a list of whole-cube moves when the player
        has looked far enough around to see the cube from another side.
        """
        self._on_cube_rotated = on_cube_rotated
        self._waiting_turns = deque()  # oldest first
        self._current_turn = None
        self._orientation = orientation.HOME  # which way the cube is tilted
        self._looking = False

        self._root = Entity(update=self._update)
        self._turning_layer = Entity(parent=self._root)  # holds the pieces that are turning right now
        self._pieces = self._build_pieces()
        self._stickers = self._build_stickers()
        self._root.quaternion = self._orientation
        self.show_state(state)

    def _build_pieces(self):
        """Create the 26 pieces. Return them in a dictionary, by position."""
        pieces = {}
        for position, _ in cube.STICKERS:
            if position in pieces:
                continue  # edges and corners have more than one sticker
            piece = Entity(parent=self._root, position=Vec3(*orientation.to_screen(position)))
            Entity(parent=piece, model="cube", color=_PIECE_COLOR, scale=_PIECE_SIZE)
            pieces[position] = piece
        return pieces

    def _build_stickers(self):
        """Put the 54 stickers on the pieces. Return them in the same order as a state."""
        stickers = []
        for position, direction in cube.STICKERS:
            outward = Vec3(*orientation.to_screen(direction))  # an arrow pointing out of the cube
            sticker = Entity(
                parent=     self._pieces[position],
                model=      Quad(radius=0.14),
                position=   outward * _STICKER_DISTANCE,
                scale=      _STICKER_SIZE,
            )
            
            sticker.look_at(sticker.position - outward)  # Lay the sticker flat on its side of the piece.
            stickers.append(sticker)
        return stickers

    def show_state(self, state):
        """Show the given state right away, skipping any turns that haven't finished."""
        self._waiting_turns.clear()
        self._current_turn = None
        self._put_layer_back()
        self._color_stickers(state)

    def set_visible(self, visible):
        """Show or hide the cube. Its animations wait while it's hidden."""
        self._root.enabled = visible

    def animate_move(self, move, new_state):
        """Add a turn to the waiting line. _update() plays the turns one at a time."""
        axis, positions, degrees = cube.get_turn(move)
        self._waiting_turns.append(_Turn(axis, positions, degrees, new_state))

    def start_looking(self):
        """Let the player tilt the cube freely until stop_looking() is called."""
        self._looking = True

    def is_looking(self):
        """Return True while the player is looking around."""
        return self._looking

    def look(self, degrees_right, degrees_up):
        """Tilt the cube, so the player can see its other sides."""
        self._orientation = orientation.tilt(self._orientation, degrees_right, degrees_up)
        self._root.quaternion = self._orientation

    def stop_looking(self):
        """Let the cube settle. The side the player sees in front becomes the new front."""
        self._looking = False
        rotations = orientation.find_nearest_rotations(self._orientation)
        if rotations:
            self._orientation = orientation.rotate_cube(self._orientation, rotations)
            self._root.quaternion = self._orientation
            self._on_cube_rotated(rotations)

    def _settle(self):
        """Move the cube a little closer to the home view."""
        # Each step covers part of the distance that is left, so the cube slows down as it arrives.
        # math.exp makes it take the same time on slow and fast screens.
        fraction = 1 - math.exp(-_SETTLE_SPEED * time.dt)
        self._orientation = orientation.move_toward_home(self._orientation, fraction)
        self._root.quaternion = self._orientation

    def _update(self):
        """Play the turns in the waiting line and settle the cube, a small step at a time.

        Ursina calls this many times a second, each time it draws the screen.
        """        
        if self._current_turn is None and self._waiting_turns:
            self._current_turn = self._waiting_turns.popleft()
            self._pick_up_layer(self._current_turn.positions)
        if self._current_turn is not None:
            self._continue_turn()
        if not self._looking and self._orientation != orientation.HOME:
            self._settle()

    def _pick_up_layer(self, positions):
        """Attach the given pieces to the turning layer, so they all turn together."""
        for position in positions:
            self._pieces[position].parent = self._turning_layer

    def _continue_turn(self):
        """Turn the layer one small step further. After the last step, show the new state."""
        turn = self._current_turn
        # Turn faster when more turns are waiting, to keep up with fast key presses
        seconds = _QUARTER_TURN_SECONDS * abs(turn.degrees) / 90 / (1 + len(self._waiting_turns))
        turn.progress = min(1, turn.progress + time.dt / seconds)  # time.dt is the time since the last picture

        # Start slowly, speed up in the middle, and slow down at the end.
        smooth_progress = turn.progress ** 2 * (3 - 2 * turn.progress) # This formula is called "smoothstep".
        self._turning_layer.quaternion = orientation.get_turn_rotation(turn.axis, turn.degrees * smooth_progress)

        if turn.progress == 1:
            self._current_turn = None
            self._put_layer_back()
            self._color_stickers(turn.new_state)

    def _put_layer_back(self):
        """Move every piece back to where it started.

        The player doesn't see this, because the stickers get their new colors at the same moment.
        """
        self._turning_layer.rotation = (0, 0, 0)
        for piece in self._pieces.values():
            piece.parent = self._root

    def _color_stickers(self, state):
        """Color every sticker to match the given state."""
        for sticker, color_name in zip(self._stickers, state):
            sticker.color = _STICKER_COLORS[color_name]
