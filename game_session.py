"""
Keeps track of the game while it's being played.

A game goes through these statuses:
    FREE_PLAY   Turning the cube without a timer
    SCRAMBLED   Ready to solve. The timer starts on the first turn
    SOLVING     The timer is running
    SOLVED      The timer has stopped
"""

import random
import time

import cube

FREE_PLAY = "free_play"
SCRAMBLED = "scrambled"
SOLVING =   "solving"
SOLVED =    "solved"

_SCRAMBLE_LENGTH = 20
_OPPOSITE_FACES = {"U": "D", "D": "U", "R": "L", "L": "R", "F": "B", "B": "F"}


def create_scramble():
    """Return a list of random moves that mixes up the cube.

    It never picks a move that adds nothing new:

        R R      Not allowed. It's just R2
        R L R    Not allowed. It's just R2 L, because L doesn't touch the right face
        R U R    Allowed, because U brings new pieces to the right face
    """
    moves = []
    blocked_faces = []  # turning one of these next would add nothing new
    while len(moves) < _SCRAMBLE_LENGTH:
        face = random.choice(list(_OPPOSITE_FACES))
        if face in blocked_faces:
            continue  # pick again
        moves.append(face + random.choice(["", "'", "2"]))

        if _OPPOSITE_FACES[face] in blocked_faces:
            blocked_faces.append(face)  # after R L, both R and L are blocked
        else:
            blocked_faces = [face]      # after R U, only U is blocked
    return moves


class GameSession:
    """Remembers the cube's current state, updates it when the player makes a move, and times each solve."""

    def __init__(self, on_turn, on_solved, scramble=(), get_time=time.perf_counter):
        """Start with a solved cube, or a scrambled one if moves are given.

        on_turn is called with (move, new state) every time the cube turns.
        on_solved is called with (seconds, move count) after the player solves a random scramble.
        A scramble given here doesn't count, because the player could have picked an easy one.
        get_time returns the current time in seconds. Tests replace it with a clock they control.
        """
        self._on_turn = on_turn
        self._on_solved = on_solved
        self._state = cube.apply_moves(cube.SOLVED_STATE, scramble)
        self._undo_moves = []  # the moves that can be undone, newest last
        self._redo_moves = []  # the moves that were undone, newest last

        self._get_time = get_time
        self._started_at = None         # when the timer started
        self._finished_seconds = None   # how long the last solve took
        self._move_count = 0            # how many turns the player has made in this solve
        self._unconfirmed_request = None  # "scramble" or "reset" while waiting for the player to confirm it
        self._is_random_scramble = False
        if cube.is_solved(self._state):
            self._status = FREE_PLAY
        else:
            self._status = SCRAMBLED

    def get_state(self):
        """Return the current cube state."""
        return self._state

    def get_status(self):
        """Return the game's status: FREE_PLAY, SCRAMBLED, SOLVING, or SOLVED."""
        return self._status

    def get_elapsed_seconds(self):
        """Return how long this solve has taken so far, or its final time once solved."""
        if self._status == SOLVING:
            return self._get_time() - self._started_at
        if self._status == SOLVED:
            return self._finished_seconds
        return 0

    def get_move_count(self):
        """Return how many turns the player has made in this solve. Undo and redo count too."""
        return self._move_count

    def get_unconfirmed_request(self):
        """Return "scramble" or "reset" while waiting for the player to confirm it, or None."""
        return self._unconfirmed_request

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
        self._unconfirmed_request = None
        for rotation in rotations:
            self._state = cube.apply_move(self._state, rotation)
            self._undo_moves = [cube.rename_move(move, rotation) for move in self._undo_moves]
            self._redo_moves = [cube.rename_move(move, rotation) for move in self._redo_moves]

    def request_scramble(self):
        """Scramble the cube. During a solve, only do it if the player has just confirmed it."""
        if self._needs_confirming("scramble"):
            self._unconfirmed_request = "scramble"
        else:
            self.scramble()

    def request_reset(self):
        """Go back to a solved cube. During a solve, only do it if the player has just confirmed it."""
        if self._needs_confirming("reset"):
            self._unconfirmed_request = "reset"
        else:
            self.reset()

    def _needs_confirming(self, request):
        """Return True if the player must confirm first, so a solve isn't lost by accident.

        Requesting the same thing a second time confirms it.
        """
        return self._status == SOLVING and self._unconfirmed_request != request

    def scramble(self):
        """Mix up the cube with random moves. The scramble can't be undone."""
        self._start_over(SCRAMBLED)
        self._is_random_scramble = True
        for move in create_scramble():
            self._state = cube.apply_move(self._state, move)
            self._on_turn(move, self._state)

    def reset(self):
        """Go back to a solved cube in free play. This can't be undone."""
        self._start_over(FREE_PLAY)
        self._state = cube.SOLVED_STATE

    def _start_over(self, status):
        """Set the move count to 0, and empty the lists of moves to undo and redo.

        status is the one the game starts again with: SCRAMBLED or FREE_PLAY.
        """        
        self._status = status
        self._move_count = 0
        self._unconfirmed_request = None
        self._undo_moves.clear()
        self._redo_moves.clear()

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
        """Turn a layer and count it. Start or stop the timer if needed."""
        self._unconfirmed_request = None  # the player went on solving instead
        if self._status == SCRAMBLED:
            self._status = SOLVING
            self._started_at = self._get_time()
        elif self._status == SOLVED:
            self._status = FREE_PLAY

        self._state = cube.apply_move(self._state, move)
        if self._status == SOLVING:
            self._move_count += 1
            if cube.is_solved(self._state):
                self._status = SOLVED
                self._finished_seconds = self._get_time() - self._started_at
                if self._is_random_scramble:
                    self._on_solved(self._finished_seconds, self._move_count)
        self._on_turn(move, self._state)
