"""Keeps track of the game while it's being played."""

import cube


class GameSession:
    """Remembers the cube's current state, and updates it when the player makes a move."""

    def __init__(self, on_turn):
        """Start with a solved cube. on_turn is called with (move, new state) every time the cube turns."""
        self._on_turn = on_turn
        self._state = cube.SOLVED_STATE
        self._undo_moves = []  # the moves that can be undone, newest last
        self._redo_moves = []  # the moves that were undone, newest last

    def get_state(self):
        """Return the current cube state."""
        return self._state

    def make_move(self, move):
        """Make a move chosen by the player. Moves that were undone can't be redone after this."""
        if cube.is_rotation(move):
            self.rotate_cube([move])
            self._on_turn(move, self._state)
            return
        self._undo_moves.append(move)
        self._redo_moves.clear()
        self._turn(move)

    def rotate_cube(self, rotations):
        """Rotate the whole cube. This can't be undone, because it doesn't change the puzzle.

        The moves to undo and redo get new names, so they still turn the same pieces.
        """
        for rotation in rotations:
            self._state = cube.apply_move(self._state, rotation)
            self._undo_moves = [cube.rename_move(move, rotation) for move in self._undo_moves]
            self._redo_moves = [cube.rename_move(move, rotation) for move in self._redo_moves]

    def undo(self):
        """Take back the last layer turn, if there is one."""
        if self._undo_moves:
            move = self._undo_moves.pop()
            self._redo_moves.append(move)
            self._turn(cube.invert_move(move))

    def redo(self):
        """Make the last undone turn again, if there is one."""
        if self._redo_moves:
            move = self._redo_moves.pop()
            self._undo_moves.append(move)
            self._turn(move)

    def _turn(self, move):
        """Update the state, and report the turn so it can be shown."""
        self._state = cube.apply_move(self._state, move)
        self._on_turn(move, self._state)
