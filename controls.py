"""Turns key presses into moves and other actions."""

from ursina import Entity, held_keys

import cube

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


class Controls:
    """Listens to the keyboard, and passes on what the player wants to do."""

    def __init__(self, on_move, on_undo, on_redo):
        """Start listening for keys, and remember the function to call for each action."""
        self._on_move = on_move
        self._on_undo = on_undo
        self._on_redo = on_redo
        self._entity = Entity(input=self._handle_input)

    def _handle_input(self, key):
        """Called by Ursina every time a key is pressed or let go."""
        if held_keys["control"]:
            self._handle_control_key(key)
            return
        move = get_move(key, held_keys["shift"], held_keys["w"])
        if move is not None:
            self._on_move(move)

    def _handle_control_key(self, key):
        """Handle a key that is pressed while Ctrl is held."""
        if key == "z":
            self._on_undo()
        elif key == "y":
            self._on_redo()
