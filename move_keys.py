"""The row of clickable move keys under the cube. It helps new players learn the notation.

Each key shows the move it makes right now, so R changes to R' while Shift is held.
"""

from functools import partial

from ursina import Button, Entity, Text, camera, held_keys

import theme
from controls import get_move

# The row, as (label, keys):
#
#     [R] [L] [U] [D] [F] [B]    [M] [E] [S]    [x] [y] [z]
#          Turn a face          Middle layer  Rotate the cube
_GROUPS = [
    ("Turn a face",         "rludfb"),
    ("Middle layer",        "mes"),
    ("Rotate the cube",     "xyz"),
]

# Sizes, where 1 is the height of the window
_KEY_SIZE =     0.058
_KEY_GAP =      0.008   # between two keys in the same group
_GROUP_GAP =    0.035   # between two groups

_KEYS_Y =       -0.335
_LABELS_Y =     -0.384
_LABEL_SCALE =  0.7     # 1 is normal text


def _get_group_width(keys):
    """Return how wide a group is: all its keys, and the gaps between them."""
    return len(keys) * _KEY_SIZE + (len(keys) - 1) * _KEY_GAP


class MoveKeys:
    """The row of keys. Clicking a key does the same as pressing it on the keyboard."""

    def __init__(self, on_move, is_covered):
        """Create the keys. on_move is called with the move when the player clicks a key.

        is_covered returns True while the menu or the notation chart is in front of the cube.
        """
        self._on_move = on_move
        self._is_covered = is_covered
        self._buttons = {}  # the button of each key, for example self._buttons["r"]
        self._root = Entity(parent=camera.ui, update=self._update)
        self._row = Entity(parent=self._root)  # everything you can see, so it can be hidden together
        self._create_groups()

    def _create_groups(self):
        """Create the groups from left to right, with the whole row in the middle of the window."""
        row_width = sum(_get_group_width(keys) for _, keys in _GROUPS) + _GROUP_GAP * (len(_GROUPS) - 1)

        left_edge = -row_width / 2
        for label, keys in _GROUPS:
            group_width = _get_group_width(keys)
            for index, key in enumerate(keys):
                x = left_edge + _KEY_SIZE / 2 + index * (_KEY_SIZE + _KEY_GAP)
                self._buttons[key] = self._create_button(key, x)
            Text(
                text=       label,
                parent=     self._row,
                position=   (left_edge + group_width / 2, _LABELS_Y),
                origin=     (0, 0),
                scale=      _LABEL_SCALE,
                color=      theme.DIM_COLOR,
            )
            left_edge += group_width + _GROUP_GAP

    def _create_button(self, key, x):
        """Create the button for one key."""
        return Button(
            parent=         self._row,
            text=           get_move(key, shift_held=False, w_held=False),
            position=       (x, _KEYS_Y),
            scale=          _KEY_SIZE,
            radius=         0.2,
            color=          theme.KEY_COLOR,
            text_color=     theme.TEXT_COLOR,
            pressed_color=  theme.ACCENT_COLOR,
            on_click=       partial(self._click, key),  # calls self._click(key)
        )

    def _click(self, key):
        """Make the move that the key shows."""
        self._on_move(get_move(key, held_keys["shift"], held_keys["w"]))

    def _update(self):
        """Called by Ursina each time it draws the screen. Keeps the text and color of every key up to date."""
        self._row.enabled = not self._is_covered()

        for key, button in self._buttons.items():
            move = get_move(key, held_keys["shift"], held_keys["w"])
            if button.text != move:
                button.text = move

            # Light up the key while it's pressed on the keyboard. Ctrl Z and Ctrl Y don't make a move.
            if held_keys[key] and not held_keys["control"]:
                self._set_color(button, theme.ACCENT_COLOR)
            else:
                self._set_color(button, theme.KEY_COLOR)

    def _set_color(self, button, key_color):
        """Change the color of a key, but only if it's different."""
        if button.color != key_color:
            button.color = key_color
            button.highlight_color = key_color.tint(0.1)  # a little lighter while the mouse is over it
