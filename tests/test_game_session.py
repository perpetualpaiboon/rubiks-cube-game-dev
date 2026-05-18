"""Tests for the game in game_session.py."""

import random

import cube
from game_session import GameSession, create_scramble


def _start(turns, scramble=()):
    """Return a new session that adds every turn to the given list."""
    def on_turn(move, new_state):
        turns.append((move, new_state))

    return GameSession(on_turn, scramble)


def test_game_starts_with_a_solved_cube():
    turns = []
    session = _start(turns)
    assert session.get_state() == cube.SOLVED_STATE
    assert turns == []


def test_game_can_start_with_a_chosen_scramble():
    turns = []
    session = _start(turns, scramble=["R", "U2"])
    scrambled_state = cube.apply_moves(cube.SOLVED_STATE, ["R", "U2"])
    assert session.get_state() == scrambled_state
    assert turns == []  # the cube is already scrambled when the window opens

    session.undo()
    assert session.get_state() == scrambled_state


def test_every_move_starts_from_the_last_state():
    turns = []
    session = _start(turns)
    session.make_move("R")
    session.make_move("U'")

    after_first_move = cube.apply_move(cube.SOLVED_STATE, "R")
    after_second_move = cube.apply_move(after_first_move, "U'")
    assert session.get_state() == after_second_move
    assert turns == [("R", after_first_move), ("U'", after_second_move)]


def test_undo_and_redo_go_back_and_forth():
    turns = []
    session = _start(turns)
    session.make_move("R")
    after_first_move = session.get_state()
    session.make_move("U2")
    after_second_move = session.get_state()

    session.undo()
    assert session.get_state() == after_first_move
    session.undo()
    assert session.get_state() == cube.SOLVED_STATE
    session.redo()
    assert session.get_state() == after_first_move
    session.redo()
    assert session.get_state() == after_second_move

    shown_moves = [move for move, _ in turns]
    assert shown_moves == ["R", "U2", "U2", "R'", "R", "U2"]


def test_nothing_happens_when_there_is_nothing_to_undo_or_redo():
    turns = []
    session = _start(turns)
    session.undo()
    session.redo()
    assert session.get_state() == cube.SOLVED_STATE
    assert turns == []


def test_new_move_clears_the_moves_to_redo():
    session = _start([])
    session.make_move("R")
    session.undo()
    session.make_move("U")
    after_new_move = session.get_state()
    session.redo()
    assert session.get_state() == after_new_move


def test_undoing_everything_solves_the_cube_again():
    generator = random.Random(0)  # always gives the same moves
    session = _start([])
    for move in generator.choices(cube.MOVES, k=100):
        session.make_move(move)
    for _ in range(100):
        session.undo()
    assert cube.is_solved(session.get_state())  # the cube may be facing another way


def test_undo_takes_back_the_last_turn_after_rotating():
    turns = []
    session = _start(turns)
    session.make_move("R")
    session.make_move("y")
    session.undo()

    shown_moves = [move for move, _ in turns]
    assert shown_moves == ["R", "y", "F'"]
    assert session.get_state() == cube.apply_move(cube.SOLVED_STATE, "y")


def test_rotating_keeps_the_moves_to_redo():
    session = _start([])
    session.make_move("R")
    session.undo()
    session.make_move("y")
    session.redo()
    assert session.get_state() == cube.apply_moves(cube.SOLVED_STATE, ["y", "F"])


def test_rotating_by_looking_around_renames_but_reports_no_turn():
    turns = []
    session = _start(turns)
    session.make_move("R")
    session.rotate_cube(["y", "x"])
    assert len(turns) == 1  # the picture already looks right, so there's nothing to animate
    assert session.get_state() == cube.apply_moves(cube.SOLVED_STATE, ["R", "y", "x"])
    session.undo()
    assert session.get_state() == cube.apply_moves(cube.SOLVED_STATE, ["y", "x"])


def test_scrambles_have_no_wasted_moves():
    for _ in range(300):
        faces = [move[0] for move in create_scramble()]
        assert len(faces) == 20
        for first, second in zip(faces, faces[1:]):
            assert first != second
        for first, second, third in zip(faces, faces[1:], faces[2:]):
            assert not (first == third and {first, second} in ({"U", "D"}, {"R", "L"}, {"F", "B"}))


def test_scramble_reports_every_turn():
    turns = []
    session = _start(turns)
    session.scramble()
    assert len(turns) == 20
    state = cube.SOLVED_STATE
    for move, reported_state in turns:
        state = cube.apply_move(state, move)
        assert reported_state == state
    assert session.get_state() == state


def test_undo_cannot_go_past_the_scramble():
    session = _start([])
    session.make_move("R")
    session.scramble()
    scrambled_state = session.get_state()
    session.undo()
    session.redo()
    assert session.get_state() == scrambled_state
