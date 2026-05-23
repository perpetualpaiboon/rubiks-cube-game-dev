"""A clickable button that shows a keyboard key and what it does, for example [Space] Scramble."""

from ursina import Button, Entity, Quad, Text, color

import theme

# The parts of a button:
#
#     +---------------------------+
#     |  [ Space ]  Scramble      |
#     +---------------------------+
#        the key    the label
#
# Sizes, where 1 is the height of the window
_HEIGHT =       0.054   # the whole button
_KEY_HEIGHT =   0.038   # the key
_KEY_PADDING =  0.024   # the empty space inside the key, left and right of its text together
_MARGIN =       0.01    # the empty space to the left of the key (the space after the label is twice as big)
_GAP =          0.012   # the empty space between the key and the label

# Text sizes, where 1 is normal text
_KEY_TEXT_SCALE =   0.7
_LABEL_SCALE =      0.8

# What is drawn on top of what. The lowest number is on top.
_TEXT_Z =       -0.03   # top: the texts
_KEY_Z =        -0.02   # middle: the key
_KEY_EDGE_Z =   -0.01   # bottom: the dark edge that shows under the key


class KeyButton:
    """One button. Clicking it does the same as pressing the key."""

    def __init__(self, parent, key, label, on_click):
        """Build the button. on_click is called every time the player clicks it."""
        self._root = Entity(parent=parent)
        key_text = self._create_text(key, origin=(0, 0), scale=_KEY_TEXT_SCALE, color=theme.TEXT_COLOR)
        label_text = self._create_text(label, origin=(-0.5, 0), scale=_LABEL_SCALE, color=theme.DIM_COLOR)

        # Add up the width of every part, from left to right: margin, key, gap, label, and two margins at the end
        key_width = max(_KEY_HEIGHT, key_text.width * _KEY_TEXT_SCALE + _KEY_PADDING)
        label_width = label_text.width * _LABEL_SCALE
        self._width = _MARGIN + key_width + _GAP + label_width + _MARGIN * 2

        key_x = -self._width / 2 + _MARGIN + key_width / 2
        key_text.x = key_x
        label_text.x = key_x + key_width / 2 + _GAP

        # Draw the key
        self._create_key_shape(position=(key_x, 0, _KEY_Z), width=key_width, color=theme.KEY_COLOR)
        # Draw a darker copy a little lower, so the key stands out
        self._create_key_shape(position=(key_x, -0.004, _KEY_EDGE_Z), width=key_width, color=theme.KEY_EDGE_COLOR)

        Button(
            parent=             self._root,
            scale=              (self._width, _HEIGHT),
            radius=             0.2,
            color=              color.clear,  # invisible until the mouse is over it
            highlight_color=    theme.PANEL_COLOR,
            pressed_color=      theme.KEY_EDGE_COLOR,
            on_click=           on_click,
        )

    def _create_text(self, text, **options):
        """Create a text on the button: either the one on the key or the label."""
        return Text(text=text, parent=self._root, z=_TEXT_Z, **options)

    def _create_key_shape(self, width, **options):
        """Create a rounded rectangle for the key."""
        Entity(
            parent=     self._root,
            model=      Quad(radius=0.2, aspect=width / _KEY_HEIGHT),
            scale=      (width, _KEY_HEIGHT),
            **options,
        )

    def get_width(self):
        """Return how wide the button is, in window heights."""
        return self._width

    def set_position(self, x, y):
        """Move the middle of the button."""
        self._root.position = (x, y)
