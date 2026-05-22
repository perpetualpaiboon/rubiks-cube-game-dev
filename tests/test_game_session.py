"""Tests for the game in game_session.py."""

import random

import pytest

import cube
import game_session
from game_session import GameSession, create_scramble


class _FakeClock:
    """A clock that only moves when a test tells it to."""

    def __init__(self):
        """Start at any time. Only the difference between two times matters."""
        self.now = 100

    def get_time(self):
        """Return the current time in seconds."""
        return self.now


def _do_nothing(*arguments):
    """Take the place of a function that a test doesn't need."""


def _start(turns, scramble=()):
    """Return a new session that adds every turn to the given list."""
    def on_turn(move, new_state):
        turns.append((move, new_state))

    return GameSession(on_turn, _do_nothing, scramble)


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


def _start_timed(clock, scramble):
    """Return a new session that starts scrambled and uses the given clock."""
    return GameSession(_do_nothing, _do_nothing, scramble, clock.get_time)


def test_solving_a_scramble_goes_through_every_status():
    clock = _FakeClock()
    session = _start_timed(clock, scramble=["R", "U"])
    assert session.get_status() == game_session.SCRAMBLED

    clock.now += 50  # 50 seconds pass before the first turn, and the timer must not count them
    assert session.get_elapsed_seconds() == 0
    session.make_move("U'")
    assert session.get_status() == game_session.SOLVING

    clock.now += 7.5
    assert session.get_elapsed_seconds() == 7.5
    session.make_move("R'")
    assert session.get_status() == game_session.SOLVED

    clock.now += 100  # the final time doesn't change any more
    assert session.get_elapsed_seconds() == 7.5


def test_free_play_never_becomes_a_solve():
    session = _start([])
    session.make_move("R")
    session.make_move("R'")
    assert session.get_status() == game_session.FREE_PLAY


def test_rotating_does_not_start_the_timer():
    session = _start([], scramble=["R"])
    session.make_move("y")
    session.rotate_cube(["x"])
    assert session.get_status() == game_session.SCRAMBLED


def test_turning_after_solving_returns_to_free_play():
    session = _start([], scramble=["R"])
    session.make_move("R'")
    session.make_move("y")
    assert session.get_status() == game_session.SOLVED
    session.make_move("U")
    assert session.get_status() == game_session.FREE_PLAY


def test_scrambling_again_gets_ready_for_a_new_solve():
    clock = _FakeClock()
    session = _start_timed(clock, scramble=["R"])
    session.make_move("U")
    clock.now += 5
    session.scramble()
    assert session.get_status() == game_session.SCRAMBLED
    assert session.get_elapsed_seconds() == 0


def test_only_layer_turns_during_a_solve_are_counted():
    session = _start([], scramble=["R"])
    session.make_move("y")  # rotating the cube isn't a turn
    assert session.get_move_count() == 0

    session.make_move("U")
    session.undo()
    session.redo()
    session.undo()
    assert session.get_move_count() == 4

    session.make_move("F'")  # the R layer is at the front after y, so this solves the cube
    assert session.get_status() == game_session.SOLVED
    assert session.get_move_count() == 5

    session.scramble()
    assert session.get_move_count() == 0


def test_free_play_does_not_count_moves():
    session = _start([])
    session.make_move("R")
    assert session.get_move_count() == 0


def test_reset_forgets_everything_about_the_solve():
    clock = _FakeClock()
    session = _start_timed(clock, scramble=["R", "U"])
    session.make_move("F")
    session.make_move("y")
    session.make_move("L")
    session.undo()
    clock.now += 5
    session.reset()

    assert session.get_state() == cube.SOLVED_STATE
    assert session.get_status() == game_session.FREE_PLAY
    assert session.get_elapsed_seconds() == 0
    assert session.get_move_count() == 0

    session.undo()
    session.redo()
    assert session.get_state() == cube.SOLVED_STATE


def test_scramble_during_a_solve_needs_confirming():
    session = _start([], scramble=["R", "U"])
    session.make_move("F")
    solving_state = session.get_state()

    session.request_scramble()
    assert session.get_unconfirmed_request() == "scramble"
    assert session.get_state() == solving_state
    assert session.get_status() == game_session.SOLVING

    session.request_scramble()
    assert session.get_unconfirmed_request() is None
    assert session.get_status() == game_session.SCRAMBLED


def test_reset_during_a_solve_needs_confirming():
    session = _start([], scramble=["R", "U"])
    session.make_move("F")
    session.request_scramble()
    session.request_reset()  # asking for something else isn't a confirmation
    assert session.get_unconfirmed_request() == "reset"
    assert session.get_status() == game_session.SOLVING

    session.request_reset()
    assert session.get_unconfirmed_request() is None
    assert session.get_state() == cube.SOLVED_STATE


@pytest.mark.parametrize("move", ["F", "y"])
def test_playing_on_cancels_the_request(move):
    session = _start([], scramble=["R", "U"])
    session.make_move("L")
    session.request_reset()
    session.make_move(move)
    assert session.get_unconfirmed_request() is None
    session.request_reset()
    assert session.get_status() == game_session.SOLVING


def test_only_a_running_solve_needs_confirming():
    session = _start([])
    session.request_scramble()
    assert session.get_status() == game_session.SCRAMBLED
    session.request_scramble()
    assert session.get_unconfirmed_request() is None
    session.request_reset()
    assert session.get_status() == game_session.FREE_PLAY


def test_solving_a_random_scramble_is_reported():
    clock = _FakeClock()
    turns = []
    solves = []

    def on_turn(move, new_state):
        turns.append(move)

    def on_solved(seconds, move_count):
        solves.append((seconds, move_count))

    session = GameSession(on_turn, on_solved, ["R"], clock.get_time)
    session.make_move("R'")
    assert solves == []  # the player chose this scramble, so it doesn't count

    turns.clear()
    session.scramble()
    scramble_moves = list(turns)
    for move in reversed(scramble_moves):  # solve it by undoing the scramble
        session.make_move(cube.invert_move(move))
        clock.now += 1
    assert solves == [(19, 20)]  # 20 moves, with 19 pauses of a second between them
