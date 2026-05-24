"""A full-window picture that shows every move and the keys to press for it."""

from pathlib import Path

from ursina import Entity, Text, Texture, camera, window

import theme
from key_button import KeyButton

_PICTURE_PATH = Path(__file__).resolve().parent / "assets" / "notation.png"

# Sizes, where 1 is the height of the window
_PICTURE_HEIGHT =   0.98
_EDGE_MARGIN =      0.03    # the space beside the time and the close button, to the edge of the window

_TOP_Y = 0.455      # how high the time and the close button are
_TIME_SCALE = 1.4   # 1 is normal text

# What is drawn on top of what. The lowest number is on top.
_FRONT_Z =      -0.2    # top: the time and the close button
_PICTURE_Z =    -0.1    # middle: the picture. The plain background is at the bottom, at 0.


class NotationChart:
    """The notation chart. It's hidden until show() is called."""

    def __init__(self, on_close, get_running_time):
        """Load the picture, and create the time and the close button.

        on_close is called when the player clicks the close button.
        get_running_time returns the time as text, or "" when no solve is going on.
        """
        self._get_running_time = get_running_time
        texture = Texture(_PICTURE_PATH, filtering="mipmap")  # mipmap keeps a big picture sharp when it's shown small
        self._picture_shape = texture.width / texture.height  # how many times wider than high it is

        # z is -1 (closer to the player), so the chart is in front of the timer and the best time
        self._root = Entity(parent=camera.ui, z=-1, update=self._update)
        Entity(
            parent=     self._root,
            model=      "quad",
            scale=      10,  # much bigger than the window, so it always covers all of it
            color=      theme.BACKGROUND_COLOR,
        )
        self._picture = Entity(parent=self._root, model="quad", texture=texture, z=_PICTURE_Z)
        self._time_text = Text(
            text="", parent=self._root, y=_TOP_Y, z=_FRONT_Z, origin=(-0.5, 0), scale=_TIME_SCALE,
        )
        button_layer = Entity(parent=self._root, z=_FRONT_Z)
        self._close_button = KeyButton(button_layer, "N", "Close", on_close)
        self.hide()

    def is_open(self):
        """Return True while the chart is on screen."""
        return self._root.enabled

    def show(self):
        """Show the chart."""
        self._root.enabled = True

    def hide(self):
        """Hide the chart."""
        self._root.enabled = False

    def _update(self):
        """Called by Ursina each time it draws the screen, while the chart is open.

        The player can resize the window, so keep fitting everything to it.
        """
        running_time = self._get_running_time()
        if self._time_text.text != running_time:
            self._time_text.text = running_time
        self._time_text.x = window.left.x + _EDGE_MARGIN

        # In a narrow window, make the picture smaller, so its left and right sides aren't cut off
        height = min(_PICTURE_HEIGHT, window.aspect_ratio / self._picture_shape)
        self._picture.scale = (height * self._picture_shape, height)

        right_edge = window.right.x - _EDGE_MARGIN
        self._close_button.set_position(right_edge - self._close_button.get_width() / 2, _TOP_Y)
