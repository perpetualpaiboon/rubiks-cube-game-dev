"""Shows the timer, the messages, the best time, and the buttons around the 3D cube."""

from ursina import Entity, Text, camera, window

import game_session
import theme
from key_button import KeyButton

# Where each text goes, and how big it is:
#     _Y        How high it is: 0.5 is the top of the window, 0 is the middle, and -0.5 is the bottom
#     _SCALE    How many times bigger it is than normal text
_TIMER_Y =          0.42
_TIMER_SCALE =      4
_DECIMALS_Y =       0.41  # a little lower than the timer, so the bottoms of the digits line up
_DECIMALS_SCALE =   2.4
_STATUS_Y =         0.348
_BEST_LABEL_Y =     0.455
_BEST_LABEL_SCALE = 0.8
_BEST_TIME_Y =      0.417
_BEST_TIME_SCALE =  1.4

_EDGE_MARGIN = 0.03  # the space between the best time and the right edge of the window
_BUTTONS_Y = -0.45
_BUTTON_GAP = 0.02


def format_time(seconds, decimals=2):
    """Turn seconds into text with minutes, for example 65.27 into "1:05.27"."""
    scale = 10 ** decimals
    total = int(seconds * scale)  # int() cuts off extra digits, so 59.96 shows as 0:59.9 and not 1:00.0
    minutes, rest = divmod(total, 60 * scale)
    whole_seconds, fraction = divmod(rest, scale)
    return f"{minutes}:{whole_seconds:02}.{fraction:0{decimals}}"


def format_move_count(count):
    """Turn a number of moves into text, for example 12 into "12 moves"."""
    if count == 1:
        return "1 move"
    return f"{count} moves"


class GameScreen:
    """The text and buttons around the cube. It asks the game session what to show."""

    def __init__(self, session, is_covered, on_scramble, on_reset, on_undo, on_redo, on_notation, on_move_keys,
                 on_menu):
        """Create the texts and buttons. Ursina then calls _update() to keep them up to date.

        is_covered returns True while the menu or the notation chart is in front of the cube.
        """
        self._session = session
        self._is_covered = is_covered
        self._root = Entity(parent=camera.ui, update=self._update)
        self._timer_text = self._create_text(y=_TIMER_Y, origin=(-0.5, 0), scale=_TIMER_SCALE)
        self._decimals_text = self._create_text(y=_DECIMALS_Y, origin=(-0.5, 0), scale=_DECIMALS_SCALE)
        self._status_text = self._create_text(y=_STATUS_Y, origin=(0, 0), color=theme.DIM_COLOR)

        self._best_label = self._create_text(
            y=_BEST_LABEL_Y, origin=(0.5, 0), scale=_BEST_LABEL_SCALE, color=theme.DIM_COLOR,
        )
        self._best_time_text = self._create_text(y=_BEST_TIME_Y, origin=(0.5, 0), scale=_BEST_TIME_SCALE)
        self._is_new_best = False

        self._button_row = Entity(parent=self._root)
        self._create_buttons([
            ("Space",       "Scramble", on_scramble),
            ("Backspace",   "Reset",    on_reset),
            ("Ctrl Z",      "Undo",     on_undo),
            ("Ctrl Y",      "Redo",     on_redo),
            ("N",           "Moves",    on_notation),
            ("H",           "Keys",     on_move_keys),
            ("Esc",         "Menu",     on_menu),
        ])

    def _create_text(self, **options):
        """Create a text that has no words yet. They are filled in later.

        origin says how the text lines up with its position:
            (0, 0)       The text is centered on it
            (-0.5, 0)    The text starts there and goes to the right
            (0.5, 0)     The text ends there
        """
        return Text(text="", parent=self._root, **options)

    def _create_buttons(self, descriptions):
        """Create a row of buttons in the middle of the window, from a list of (key, label, action)."""
        buttons = [KeyButton(self._button_row, key, label, action) for key, label, action in descriptions]
        row_width = sum(button.get_width() for button in buttons) + _BUTTON_GAP * (len(buttons) - 1)

        left_edge = -row_width / 2
        for button in buttons:
            button.set_position(left_edge + button.get_width() / 2, _BUTTONS_Y)
            left_edge += button.get_width() + _BUTTON_GAP

    def show_best_time(self, best_times, is_new_best=False):
        """Show the fastest time in the corner. A new best also changes the message after the solve."""
        if best_times:
            self._best_label.text = "Best"
            self._best_time_text.text = format_time(best_times[0]["seconds"])
        self._is_new_best = is_new_best

    def get_running_time(self):
        """Return the time as text while the player is solving, for example "0:12.3". Otherwise return ""."""
        if self._session.get_status() != game_session.SOLVING:
            return ""
        return format_time(self._session.get_elapsed_seconds(), decimals=1)

    def _update(self):
        """Called by Ursina each time it draws the screen. Shows the current time and status."""
        status = self._session.get_status()
        if status == game_session.SOLVED:
            decimals = 2
        else:
            decimals = 1  # two decimals would change too fast to read
        self._show_time(format_time(self._session.get_elapsed_seconds(), decimals))
        self._color_time(status)
        self._set_text(self._status_text, self._get_status_line(status))

        self._button_row.enabled = not self._is_covered()

        # The player can resize the window, so keep following its right edge
        self._best_label.x = window.right.x - _EDGE_MARGIN
        self._best_time_text.x = window.right.x - _EDGE_MARGIN

    def _get_status_line(self, status):
        """Return the message to show under the timer."""
        request = self._session.get_unconfirmed_request()
        if request == "scramble":
            return "Give up this solve? Press Space again to scramble"
        if request == "reset":
            return "Give up this solve? Press Backspace again to reset"

        if status == game_session.FREE_PLAY:
            return "Scramble the cube to start a solve"
        if status == game_session.SCRAMBLED:
            return "The timer starts on your first turn"

        count_text = format_move_count(self._session.get_move_count())
        if status == game_session.SOLVED and self._is_new_best:
            return f"New best time! {count_text}"
        if status == game_session.SOLVED:
            return f"Solved in {count_text}"
        return count_text

    def _show_time(self, time_text):
        """Show the time in the middle of the window, with big minutes and seconds and small decimals."""
        whole, decimals = time_text.split(".")
        self._set_text(self._timer_text, whole)
        self._set_text(self._decimals_text, "." + decimals)

        whole_width = self._timer_text.width * _TIMER_SCALE
        decimals_width = self._decimals_text.width * _DECIMALS_SCALE
        self._timer_text.x = -(whole_width + decimals_width) / 2
        self._decimals_text.x = self._timer_text.x + whole_width

    def _color_time(self, status):
        """Color the time to match the status."""
        if status == game_session.SOLVED:
            self._timer_text.color = theme.SOLVED_COLOR
            self._decimals_text.color = theme.SOLVED_COLOR
        elif status == game_session.FREE_PLAY:
            self._timer_text.color = theme.FAINT_COLOR  
            self._decimals_text.color = theme.FAINT_COLOR
        else:
            self._timer_text.color = theme.TEXT_COLOR
            self._decimals_text.color = theme.DIM_COLOR

    def _set_text(self, text_entity, text):
        """Change the text, but only if it's different, so Ursina doesn't build the same letters again and again."""
        if text_entity.text != text:
            text_entity.text = text
