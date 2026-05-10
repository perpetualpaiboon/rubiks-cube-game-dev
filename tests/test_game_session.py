"""Tests for the game in game_session.py."""

import cube
from game_session import GameSession


def test_game_starts_with_a_solved_cube():
    shown_states = []
    session = GameSession(on_turn=shown_states.append)
    assert session.get_state() == cube.SOLVED_STATE
    assert shown_states == []


def test_every_move_starts_from_the_last_state():
    shown_states = []
    session = GameSession(on_turn=shown_states.append)
    session.make_move("R")
    session.make_move("U'")

    after_first_move = cube.apply_move(cube.SOLVED_STATE, "R")
    after_second_move = cube.apply_move(after_first_move, "U'")
    assert session.get_state() == after_second_move
    assert shown_states == [after_first_move, after_second_move]
