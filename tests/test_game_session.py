"""Tests for the game in game_session.py."""

import cube
from game_session import GameSession


def _start(turns):
    """Return a new session that adds every turn to the given list."""
    def on_turn(move, new_state):
        turns.append((move, new_state))

    return GameSession(on_turn)


def test_game_starts_with_a_solved_cube():
    turns = []
    session = _start(turns)
    assert session.get_state() == cube.SOLVED_STATE
    assert turns == []


def test_every_move_starts_from_the_last_state():
    turns = []
    session = _start(turns)
    session.make_move("R")
    session.make_move("U'")

    after_first_move = cube.apply_move(cube.SOLVED_STATE, "R")
    after_second_move = cube.apply_move(after_first_move, "U'")
    assert session.get_state() == after_second_move
    assert turns == [("R", after_first_move), ("U'", after_second_move)]
