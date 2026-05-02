"""Tests for the cube rules in cube.py."""

import cube


def test_cube_has_54_different_stickers():
    assert len(set(cube.STICKERS)) == 54
    assert len(cube.SOLVED_STATE) == 54


def test_cube_has_26_pieces():
    positions = {position for position, direction in cube.STICKERS}
    assert len(positions) == 26  # 3 x 3 x 3, without the hidden piece in the middle


def test_each_face_reads_from_top_left_to_bottom_right():
    top_left_of_front = cube.STICKERS[18]
    bottom_right_of_front = cube.STICKERS[26]
    assert top_left_of_front == ((-1, 1, 1), (0, 0, 1))
    assert bottom_right_of_front == ((1, -1, 1), (0, 0, 1))


def test_solved_cube_is_solved():
    assert cube.is_solved(cube.SOLVED_STATE)


def test_cube_with_two_swapped_stickers_is_not_solved():
    state = list(cube.SOLVED_STATE)
    state[0], state[9] = state[9], state[0]
    assert not cube.is_solved(tuple(state))
