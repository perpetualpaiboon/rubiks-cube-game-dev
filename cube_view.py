"""Draws the 3D cube on screen."""

from ursina import Entity, Quad, Vec3, color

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


class CubeView:
    """The cube on screen.

    A state is the 54 sticker colors, as described in cube.py.
    This class only shows the state it is given.
    """

    def __init__(self, state):
        """Build the cube and show the given state."""
        self._root = Entity()
        self._pieces = self._build_pieces()
        self._stickers = self._build_stickers()
        self._root.quaternion = orientation.HOME  # tilted 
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
        """Color every sticker to match the given state."""
        for sticker, color_name in zip(self._stickers, state):
            sticker.color = _STICKER_COLORS[color_name]
