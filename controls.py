"""Turns keyboard and mouse input into moves, looking around, and other actions."""

from ursina import Button, Entity, application, held_keys, mouse

import cube

_DEGREES_PER_WINDOW_HEIGHT = 220  # mouse sensitivity: a higher number tilts the cube more for the same drag

_MOVE_KEYS = {
    "u":    "U",
    "d":    "D",
    "l":    "L",
    "r":    "R",
    "f":    "F",
    "b":    "B",
    "m":    "M",
    "e":    "E",
    "s":    "S",
    "x":    "x",
    "y":    "y",
    "z":    "z",
}

_WIDE_KEYS = "udlrfb" 


def get_move(key, shift_held, w_held):
    """Return the move for a key, or None if the key doesn't make a move.

    Shift turns the other way. 
    W makes a face turn wide, so the middle layer next to it turns too.
    """
    move = _MOVE_KEYS.get(key)
    if w_held and key in _WIDE_KEYS:
        move = key  
    if shift_held and move is not None:
        move = cube.invert_move(move)
    return move


def _get_mouse_position():
    """Return the mouse position as (x, y) in window heights, or None if it's outside the window."""
    if not application.base.win.get_pointer(0).in_window:
        return None  # Ursina would report the middle of the window here
    return mouse.x, mouse.y


class Controls:
    """Listens to the keyboard and mouse, and passes on what the player wants to do."""

    def __init__(self, cube_view, on_move, on_undo, on_redo, on_scramble, on_reset, on_move_keys, on_notation,
                 on_menu, is_covered):
        """Start listening for input, and remember the function to call for each action.

        is_covered returns True while the menu or the notation chart is in front of the cube.
        """
        self._cube_view = cube_view
        self._on_move = on_move
        self._on_undo = on_undo
        self._on_redo = on_redo
        self._on_scramble = on_scramble
        self._on_reset = on_reset
        self._on_move_keys = on_move_keys
        self._on_notation = on_notation
        self._on_menu = on_menu
        self._is_covered = is_covered
        self._clicked_modifiers = set()  # "shift" and "w", while they're on because the player clicked them
        self._held_button = None    # the mouse button being held to look around
        self._last_position = None  # where the mouse was the last time the cube was tilted
        self._entity = Entity(input=self._handle_input, update=self._update)

    def _handle_input(self, key):
        """Called by Ursina every time a key or mouse button is pressed or let go."""
        if key == "escape":
            self._on_menu()
        elif key == "n":
            self._on_notation()
        elif self._is_covered():
            return  # the player can't see the cube, so the other keys do nothing
        elif key in ("left mouse down", "right mouse down"):
            self._start_looking(key.replace(" down", ""))
        elif self._held_button is not None and key == self._held_button + " up":
            self._stop_looking()
        elif held_keys["control"]:
            self._handle_control_key(key)
        elif key == "space":
            self._stop_looking()
            self._on_scramble()
        elif key == "backspace":
            self._stop_looking()
            self._on_reset()
        elif key == "h":
            self._on_move_keys()
        else:
            move = get_move(key, self.is_modifier_on("shift"), self.is_modifier_on("w"))
            if move is not None:
                self.make_move(move)

    def make_move(self, move):
        """Make a move from the keyboard or from a key that was clicked on screen."""
        self.clear_modifiers()  # a clicked Shift or W is only for one move
        self._stop_looking()  # so R means the face the player now sees on the right
        self._on_move(move)

    def click_modifier(self, key):
        """Turn Shift or W on for the next move, or off again if it was already clicked."""
        if key in self._clicked_modifiers:
            self._clicked_modifiers.remove(key)
        else:
            self._clicked_modifiers.add(key)

    def clear_modifiers(self):
        """Turn off Shift and W if they were clicked."""
        self._clicked_modifiers.clear()

    def is_modifier_on(self, key):
        """Return True if Shift or W is held on the keyboard, or was clicked on screen."""
        return bool(held_keys[key]) or key in self._clicked_modifiers

    def _handle_control_key(self, key):
        """Handle a key that is pressed while Ctrl is held."""
        if key == "z":
            self._stop_looking()
            self._on_undo()
        elif key == "y":
            self._stop_looking()
            self._on_redo()

    def _start_looking(self, button):
        """Start looking around. This lasts until the player lets go of the mouse button."""
        position = _get_mouse_position()
        if self._held_button is not None or position is None:
            return
        if isinstance(mouse.hovered_entity, Button):
            return  # the player is clicking a button on screen, not dragging the cube
        self._held_button = button
        self._last_position = position
        self._cube_view.start_looking()

    def _stop_looking(self):
        """Let the cube settle, if the player was looking around."""
        if self._held_button is None:
            return
        self._look_to_mouse()  # include any movement since the last update
        self._held_button = None
        self._cube_view.stop_looking()

    def _update(self):
        """Called by Ursina each time it draws the screen. Keeps the cube in step with the mouse."""
        if self._is_covered():
            self._stop_looking()  # the menu or the chart was opened while looking around
        elif self._held_button is not None:
            self._look_to_mouse()

    def _look_to_mouse(self):
        """Tilt the cube by however far the mouse has moved since last time."""
        position = _get_mouse_position()
        if position is None:
            return
        x, y = position
        last_x, last_y = self._last_position
        self._last_position = position
        self._cube_view.look((x - last_x) * _DEGREES_PER_WINDOW_HEIGHT, (y - last_y) * _DEGREES_PER_WINDOW_HEIGHT)
