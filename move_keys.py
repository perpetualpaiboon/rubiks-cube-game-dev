"""The row of clickable move keys under the cube. It helps new players learn the notation.

Each key shows the move it makes right now, so R changes to R' while Shift is on.
A small picture of a mouse shows that dragging looks around the cube.
"""

from functools import partial

from ursina import Button, Circle, Entity, Quad, Text, camera, held_keys

import theme
from controls import get_move

# The row, as (label, keys):
#
#     [R] [L] [U] [D] [F] [B]    [M] [E] [S]    [x] [y] [z]      < mouse >      [Shift]      [W]
#          Turn a face          Middle layer  Rotate the cube  Drag to look  Other way  Two layers
_GROUPS = [
    ("Turn a face",         ["r", "l", "u", "d", "f", "b"]),
    ("Middle layer",        ["m", "e", "s"]),
    ("Rotate the cube",     ["x", "y", "z"]),
    ("Drag to look",        ["mouse"]),  # a picture, not a key
    ("Other way",           ["shift"]),
    ("Two layers",          ["w"]),
]
_MODIFIERS = ["shift", "w"]  # these don't make a move, they change what the other keys do

# Sizes, where 1 is the height of the window
_KEY_SIZE =     0.058
_SHIFT_WIDTH =  0.1     # wider than the other keys, like on a real keyboard
_MOUSE_WIDTH =  0.09    # the mouse with an arrow on each side
_KEY_GAP =      0.008   # between two keys in the same group
_GROUP_GAP =    0.035   # between two groups

_KEYS_Y =       -0.335
_LABELS_Y =     -0.384
_LABEL_SCALE =  0.7     # 1 is normal text


def _get_key_width(key):
    """Return how wide a key is."""
    if key == "shift":
        return _SHIFT_WIDTH
    if key == "mouse":
        return _MOUSE_WIDTH
    return _KEY_SIZE


def _get_group_width(keys):
    """Return how wide a group is: all its keys, and the gaps between them."""
    return sum(_get_key_width(key) for key in keys) + _KEY_GAP * (len(keys) - 1)


class MoveKeys:
    """The row of keys. Clicking a key does the same as pressing it on the keyboard."""

    def __init__(self, on_move, on_modifier, is_modifier_on, is_looking, is_covered):
        """Create the keys.

        on_move is called with the move when the player clicks a key like R.
        on_modifier is called with "shift" or "w" when the player clicks one of those.
        is_modifier_on returns True if "shift" or "w" is on, held or clicked.
        is_looking returns True while the player is looking around the cube.
        is_covered returns True while the menu or the notation chart is in front of the cube.
        """
        self._on_move = on_move
        self._on_modifier = on_modifier
        self._is_modifier_on = is_modifier_on
        self._is_looking = is_looking
        self._is_covered = is_covered
        self._is_visible = True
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
            key_left_edge = left_edge
            for key in keys:
                x = key_left_edge + _get_key_width(key) / 2
                if key == "mouse":
                    self._mouse_body = self._create_mouse(x)
                else:
                    self._buttons[key] = self._create_button(key, x)
                key_left_edge += _get_key_width(key) + _KEY_GAP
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
            text=           key.capitalize(),  # _update() changes it to the move
            position=       (x, _KEYS_Y),
            scale=          (_get_key_width(key), _KEY_SIZE),
            radius=         0.2,
            color=          theme.KEY_COLOR,
            text_color=     theme.TEXT_COLOR,
            pressed_color=  theme.ACCENT_COLOR,
            on_click=       partial(self._click, key),  # calls self._click(key)
        )

    def _create_mouse(self, x):
        """Draw a mouse with an arrow on each side. Return its body, which lights up while looking around."""
        body = Entity(
            parent=     self._row,
            model=      Quad(radius=0.36, aspect=0.034 / 0.05),
            position=   (x, _KEYS_Y),
            scale=      (0.034, 0.05),
            color=      theme.DIM_COLOR,
        )
        Entity(  # the wheel
            parent=     self._row,
            model=      Quad(radius=0.36, aspect=0.005 / 0.013),
            position=   (x, _KEYS_Y + 0.011, -0.01),  # -0.01 is in front of the body
            scale=      (0.005, 0.013),
            color=      theme.BACKGROUND_COLOR,
        )
        for side in (-1, 1):  # left and right
            Entity(
                parent=     self._row,
                model=      Circle(3),  # a circle with only 3 corners is a triangle that points up
                position=   (x + side * 0.034, _KEYS_Y),
                rotation_z= side * 90,  # turn it, so it points away from the mouse
                scale=      0.014,
                color=      theme.DIM_COLOR,
            )
        return body

    def is_visible(self):
        """Return True if the player wants to see the keys, even while the menu or the chart hides them."""
        return self._is_visible

    def set_visible(self, is_visible):
        """Show or hide the keys."""
        self._is_visible = is_visible

    def _click(self, key):
        """Make the move that the key shows, or turn Shift or W on or off."""
        if key in _MODIFIERS:
            self._on_modifier(key)
        else:
            self._on_move(self._get_move(key))

    def _get_move(self, key):
        """Return the move that a key makes right now."""
        return get_move(key, self._is_modifier_on("shift"), self._is_modifier_on("w"))

    def _update(self):
        """Called by Ursina each time it draws the screen. Keeps the text and color of every key up to date."""
        self._row.enabled = self._is_visible and not self._is_covered()

        if self._is_looking():
            self._mouse_body.color = theme.ACCENT_COLOR
        else:
            self._mouse_body.color = theme.DIM_COLOR

        for key, button in self._buttons.items():
            if key in _MODIFIERS:
                is_lit = self._is_modifier_on(key)
            else:
                is_lit = held_keys[key] and not held_keys["control"]  # Ctrl Z and Ctrl Y don't make a move
                move = self._get_move(key)
                if button.text != move:
                    button.text = move

            if is_lit:
                self._set_color(button, theme.ACCENT_COLOR)
            else:
                self._set_color(button, theme.KEY_COLOR)

    def _set_color(self, button, key_color):
        """Change the color of a key, but only if it's different."""
        if button.color != key_color:
            button.color = key_color
            button.highlight_color = key_color.tint(0.1)  # a little lighter while the mouse is over it
