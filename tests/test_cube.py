"""Tests for the cube rules in cube.py."""

import pytest

import cube

_FACE_ORDER = "URFDLB"
_MIDDLE_LAYERS = "MES"
_WIDE_MOVES = "urfdlb"
_ROTATIONS = "xyz"
_TOP_ROW =          (0, 1, 2)
_MIDDLE_ROW =       (3, 4, 5)
_BOTTOM_ROW =       (6, 7, 8)
_LEFT_COLUMN =      (0, 3, 6)
_MIDDLE_COLUMN =    (1, 4, 7)
_RIGHT_COLUMN =     (2, 5, 8)
_WHOLE_FACE =       (0, 1, 2, 3, 4, 5, 6, 7, 8)


def _get_colors(state, face, places):
    """Return the colors at the given places (0 to 8, left to right and top to bottom) of one face."""
    start = _FACE_ORDER.index(face) * 9
    return [state[start + place] for place in places]


def _run(text, state=cube.SOLVED_STATE):
    """Return the state after making the moves written in the text."""
    return cube.apply_moves(state, cube.parse_moves(text))


def _count_moved_stickers(move):
    """Return how many stickers are in a different place after one move."""
    numbered_stickers = tuple(range(54))
    turned_stickers = cube.apply_move(numbered_stickers, move)
    moved_stickers = [number for number in numbered_stickers if turned_stickers[number] != number]
    return len(moved_stickers)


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


# Each row says which color must arrive where after one move on a solved cube.
# Without this test, a cube where every move turns the wrong way would still
# pass the other tests.
@pytest.mark.parametrize("move, face, places, expected_color", [
    ("U", "F", _TOP_ROW,        "red"),
    ("R", "U", _RIGHT_COLUMN,   "green"),
    ("F", "R", _LEFT_COLUMN,    "white"),
    ("D", "R", _BOTTOM_ROW,     "green"),
    ("L", "F", _LEFT_COLUMN,    "white"),
    ("B", "L", _LEFT_COLUMN,    "white"),
    ("M", "F", _MIDDLE_COLUMN,  "white"),
    ("E", "R", _MIDDLE_ROW,     "green"),
    ("S", "R", _MIDDLE_COLUMN,  "white"),
    ("u", "F", _MIDDLE_ROW,     "red"),
    ("r", "U", _MIDDLE_COLUMN,  "green"),
    ("f", "R", _MIDDLE_COLUMN,  "white"),
    ("d", "R", _MIDDLE_ROW,     "green"),
    ("l", "F", _MIDDLE_COLUMN,  "white"),
    ("b", "L", _MIDDLE_COLUMN,  "white"),
    ("x", "U", _WHOLE_FACE,     "green"),
    ("y", "F", _WHOLE_FACE,     "red"),
    ("z", "R", _WHOLE_FACE,     "white"),
])
def test_moves_turn_the_right_way(move, face, places, expected_color):
    state = cube.apply_move(cube.SOLVED_STATE, move)
    assert set(_get_colors(state, face, places)) == {expected_color}


@pytest.mark.parametrize("move", [move for move in cube.MOVES if move[0] in _FACE_ORDER])
def test_face_turn_moves_20_stickers(move):
    assert _count_moved_stickers(move) == 20  # 8 around the center of the face, and 12 on the sides next to it


@pytest.mark.parametrize("move", [move for move in cube.MOVES if move[0] in _MIDDLE_LAYERS])
def test_middle_layer_turn_moves_12_stickers(move):
    assert _count_moved_stickers(move) == 12  # 3 on each of the 4 faces it goes through


@pytest.mark.parametrize("wide_move, face_move, middle_move", [
    ("u", "U", "E'"),
    ("r", "R", "M'"),
    ("f", "F", "S"),
    ("d", "D", "E"),
    ("l", "L", "M"),
    ("b", "B", "S'"),
])
def test_wide_move_turns_a_face_and_its_middle_layer(wide_move, face_move, middle_move):
    numbered_stickers = tuple(range(54))
    face_turned = cube.apply_move(numbered_stickers, face_move)
    both_turned = cube.apply_move(face_turned, middle_move)
    assert cube.apply_move(numbered_stickers, wide_move) == both_turned


@pytest.mark.parametrize("rotation, face_move, middle_move, opposite_move", [
    ("x", "R", "M'", "L'"),
    ("y", "U", "E'", "D'"),
    ("z", "F", "S", "B'"),
])
def test_rotation_turns_all_three_layers(rotation, face_move, middle_move, opposite_move):
    numbered_stickers = tuple(range(54))
    state = cube.apply_move(numbered_stickers, face_move)
    state = cube.apply_move(state, middle_move)
    state = cube.apply_move(state, opposite_move)
    assert cube.apply_move(numbered_stickers, rotation) == state


@pytest.mark.parametrize("move", [move for move in cube.MOVES if move[0] not in _ROTATIONS])
def test_one_turn_is_not_solved(move):
    assert not cube.is_solved(cube.apply_move(cube.SOLVED_STATE, move))


def test_solved_cube_is_solved_in_all_24_orientations():
    orientations = {cube.SOLVED_STATE}
    unexplored = [cube.SOLVED_STATE]
    while unexplored:
        state = unexplored.pop()
        for rotation in _ROTATIONS:
            rotated_state = cube.apply_move(state, rotation)
            if rotated_state not in orientations:
                orientations.add(rotated_state)
                unexplored.append(rotated_state)

    assert len(orientations) == 24  # 6 colors can be on top, and then 4 can be at the front
    for state in orientations:
        assert cube.is_solved(state)


@pytest.mark.parametrize("move", cube.MOVES)
def test_four_turns_restore_the_cube(move):
    state = cube.SOLVED_STATE
    for _ in range(4):
        state = cube.apply_move(state, move)
    assert state == cube.SOLVED_STATE


@pytest.mark.parametrize("move", _FACE_ORDER + _MIDDLE_LAYERS + _WIDE_MOVES + _ROTATIONS)
def test_half_turn_is_the_same_as_two_turns(move):
    turned_once = cube.apply_move(cube.SOLVED_STATE, move)
    turned_twice = cube.apply_move(turned_once, move)
    assert cube.apply_move(cube.SOLVED_STATE, move + "2") == turned_twice


@pytest.mark.parametrize("move", _FACE_ORDER + _MIDDLE_LAYERS + _WIDE_MOVES + _ROTATIONS)
def test_counterclockwise_turn_undoes_a_clockwise_turn(move):
    turned_state = cube.apply_move(cube.SOLVED_STATE, move)
    assert cube.apply_move(turned_state, move + "'") == cube.SOLVED_STATE


def test_parse_moves_reads_notation():
    assert cube.parse_moves("R U2  F'") == ["R", "U2", "F'"]
    assert cube.parse_moves("") == []


@pytest.mark.parametrize("text", ["Q", "R3", "m", "RU", "R''"])
def test_parse_moves_rejects_unknown_moves(text):
    with pytest.raises(ValueError):
        cube.parse_moves(text)


def test_t_permutation_gives_the_known_result():
    """The T permutation swaps two corners and two edges of the top layer, and nothing else."""
    state = _run("R U R' U' R' F R2 U' R' U' R U R' F'")

    assert _get_colors(state, "F", _TOP_ROW) == ["green", "green", "red"]
    assert _get_colors(state, "R", _TOP_ROW) == ["blue", "orange", "green"]
    assert _get_colors(state, "B", _TOP_ROW) == ["red", "blue", "blue"]
    assert _get_colors(state, "L", _TOP_ROW) == ["orange", "red", "orange"]

    changed_places = [place for place in range(54) if state[place] != cube.SOLVED_STATE[place]]
    assert len(changed_places) == 6


@pytest.mark.parametrize("text, repeats", [
    ("R U R' U'",   6),
    ("R U",         105),
])
def test_sequence_first_restores_the_cube_after_known_repeats(text, repeats):
    state = cube.SOLVED_STATE
    for _ in range(repeats - 1):
        state = _run(text, state)
        assert state != cube.SOLVED_STATE
    assert _run(text, state) == cube.SOLVED_STATE


@pytest.mark.parametrize("move", cube.MOVES)
def test_inverse_undoes_the_move(move):
    state = _run("R U F' L2 D B")
    moved_state = cube.apply_move(state, move)
    assert moved_state != state
    assert cube.apply_move(moved_state, cube.invert_move(move)) == state


@pytest.mark.parametrize("move, piece_count, expected_degrees", [
    ("R",   9,  90),
    ("R2",  9,  180),
    ("R'",  9,  -90),
    ("M",   8,  90),
    ("r",   17, 90),
    ("x",   26, 90),
])
def test_get_turn_describes_the_animation(move, piece_count, expected_degrees):
    _, positions, degrees = cube.get_turn(move)
    assert len(positions) == piece_count
    assert degrees == expected_degrees


@pytest.mark.parametrize("rotation", ["x", "x2", "x'", "y", "y2", "y'", "z", "z2", "z'"])
@pytest.mark.parametrize("move", [move for move in cube.MOVES if not cube.is_rotation(move)])
def test_renamed_move_turns_the_same_pieces(move, rotation):
    """Turning and then rotating must give the same cube as rotating and then making the renamed turn."""
    state = _run("R U F' L2 D B")
    turned_first = cube.apply_moves(state, [move, rotation])
    rotated_first = cube.apply_moves(state, [rotation, cube.rename_move(move, rotation)])
    assert turned_first == rotated_first
