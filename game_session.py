"""Keeps track of the game while it's being played."""

import cube


class GameSession:
    """Remembers the cube's current state, and updates it when the player makes a move."""

    def __init__(self, on_turn):
        """Start with a solved cube. on_turn is called with (move, new state) every time the cube turns."""
        self._on_turn = on_turn
        self._state = cube.SOLVED_STATE

    def get_state(self):
        """Return the current cube state."""
        return self._state

    def make_move(self, move):
        """Make a move chosen by the player."""
        self._state = cube.apply_move(self._state, move)
        self._on_turn(move, self._state)
