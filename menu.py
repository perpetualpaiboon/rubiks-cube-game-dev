"""The menu, with the best times and a way to quit."""

from ursina import Button, Entity, Quad, Text, camera

import theme
from game_screen import format_move_count, format_time

# The menu:
#
#     +---------------------------+
#     |  Best times               |
#     |                           |
#     |  1  0:42.50     60 moves  |
#     |  2  0:51.20     74 moves  |
#     |  3  -                     |
#     |                           |
#     |  [  Back  ]  [  Quit  ]   |
#     +---------------------------+
#
# Sizes, where 1 is the height of the window
_PANEL_WIDTH =      0.6
_PANEL_HEIGHT =     0.56
_BUTTON_WIDTH =     0.232
_BUTTON_HEIGHT =    0.058
_ROW_HEIGHT =       0.056   # from one best time to the next

# Where things go, measured from the middle of the panel
_LEFT_X =       -0.24       # where the text on the left starts
_TIME_X =       -0.195      # where the times start, after the place numbers
_RIGHT_X =      0.24        # where the text on the right ends
_TITLE_Y =      0.205
_FIRST_ROW_Y =  0.125
_BUTTONS_Y =    -0.21

_PANEL_Y = -0.05    # a little below the middle of the window, to leave some space under the timer and message
_SHOWN_TIMES = 5


class Menu:
    """A panel in front of the cube. It's hidden until show() is called."""

    def __init__(self, on_back, on_quit):
        """Build the menu. on_back and on_quit are called when the player clicks those buttons."""

        # z is -1 (closer to the player), so the menu is in front of the other texts and buttons
        self._root = Entity(parent=camera.ui, position=(0, _PANEL_Y, -1))  
        Entity(
            parent=     self._root,
            model=      Quad(radius=0.04, aspect=_PANEL_WIDTH / _PANEL_HEIGHT),
            scale=      (_PANEL_WIDTH, _PANEL_HEIGHT),
            color=      theme.PANEL_COLOR,
        )
        self._create_text("Best times", x=_LEFT_X, y=_TITLE_Y, origin=(-0.5, 0), scale=1.5)
        self._rows = [self._create_row(place) for place in range(1, _SHOWN_TIMES + 1)]
        self._create_button("Back", x=_LEFT_X + _BUTTON_WIDTH / 2, color=theme.ACCENT_COLOR, on_click=on_back)
        self._create_button("Quit", x=_RIGHT_X - _BUTTON_WIDTH / 2, color=theme.KEY_COLOR, on_click=on_quit)
        self.hide()

    def _create_text(self, text, **options):
        """Create a text on the panel."""
        return Text(text=text, parent=self._root, z=-0.1, **options)

    def _create_button(self, label, **options):
        """Create one of the two buttons at the bottom of the panel."""
        Button(
            text=           label,
            parent=         self._root,
            y=              _BUTTONS_Y,
            z=              -0.1,
            scale=          (_BUTTON_WIDTH, _BUTTON_HEIGHT),
            radius=         0.2,
            text_color=     theme.TEXT_COLOR,
            **options,
        )

    def _create_row(self, place):
        """Create one row of the list. Return its two texts, for the time and the moves. show() fills them in."""
        y = _FIRST_ROW_Y - (place - 1) * _ROW_HEIGHT
        self._create_text(str(place), x=_LEFT_X, y=y, origin=(-0.5, 0), scale=0.9, color=theme.DIM_COLOR)
        time_text = self._create_text("", x=_TIME_X, y=y, origin=(-0.5, 0))
        moves_text = self._create_text("", x=_RIGHT_X, y=y, origin=(0.5, 0), scale=0.9, color=theme.DIM_COLOR)
        return time_text, moves_text

    def is_open(self):
        """Return True while the menu is on screen."""
        return self._root.enabled

    def show(self, best_times):
        """Show the menu with the given best times. Rows without a time show a dash."""
        for index, (time_text, moves_text) in enumerate(self._rows):
            if index < len(best_times):
                time_text.text = format_time(best_times[index]["seconds"])
                time_text.color = theme.TEXT_COLOR
                moves_text.text = format_move_count(best_times[index]["moves"])
            else:
                time_text.text = "-"
                time_text.color = theme.DIM_COLOR
                moves_text.text = ""
        self._root.enabled = True

    def hide(self):
        """Hide the menu."""
        self._root.enabled = False
