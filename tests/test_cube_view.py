"""Tests for the cube on screen in cube_view.py. They run without opening a window."""

import pytest
from ursina import Ursina, time

import cube
import cube_view
import orientation


@pytest.fixture(scope="module")
def app():
    """Start Ursina once, without a window."""
    return Ursina(window_type="none")


@pytest.fixture
def view(app):
    """Return a cube view that shows a solved cube, seen straight from the front."""
    view = cube_view.CubeView(cube.SOLVED_STATE, on_cube_rotated=_do_nothing)
    view._root.rotation = (0, 0, 0)
    return view


def _run_frames(view, seconds, frame_seconds=0.01):
    """Let the animation run for a while."""
    time.dt = frame_seconds
    for _ in range(round(seconds / frame_seconds)):
        view._update()


def _get_picture(view):
    """Return the color shown at every place on screen."""
    return {
        tuple(round(value, 1) for value in sticker.world_position): tuple(sticker.color)
        for sticker in view._stickers
    }


def _do_nothing(*arguments):
    """Take the place of a method that a test needs to switch off."""


def test_every_piece_and_sticker_has_its_own_place(view):
    piece_places = {tuple(round(value, 1) for value in piece.world_position) for piece in view._pieces.values()}
    sticker_places = {tuple(round(value, 1) for value in sticker.world_position) for sticker in view._stickers}
    assert len(piece_places) == 26
    assert len(sticker_places) == 54


def test_faces_are_on_the_correct_side_of_the_screen(view):
    top, right, front = view._stickers[4], view._stickers[13], view._stickers[22]  # the centers of U, R, and F
    assert top.world_position.y > 1
    assert right.world_position.x > 1
    assert front.world_position.z < -1  # on screen, a smaller z is closer to the player


def test_stickers_lie_flat_on_their_faces(view):
    """Every sticker must face straight out from its side of the cube."""
    for sticker, (_, direction) in zip(view._stickers, cube.STICKERS):
        outward = sticker.getQuat(view._root).xform(orientation.to_screen((0, 0, 1)))  # a quad's visible side
        assert outward.almost_equal(orientation.to_screen(direction), 0.001)


def test_stickers_are_not_twisted(view):
    """The edges of every sticker must line up with the edges of the cube."""
    for sticker in view._stickers:
        edge = sticker.getQuat(view._root).xform(orientation.to_screen((1, 0, 0)))
        assert max(abs(edge.x), abs(edge.y), abs(edge.z)) > 0.999


def test_show_state_colors_every_sticker(view):
    state = cube.apply_moves(cube.SOLVED_STATE, cube.parse_moves("R U F' L2 D B"))
    view.show_state(state)
    for sticker, color_name in zip(view._stickers, state):
        assert sticker.color == cube_view._STICKER_COLORS[color_name]


@pytest.mark.parametrize("move", cube.MOVES)
def test_turn_ends_exactly_where_the_new_state_begins(view, move, monkeypatch):
    """The last picture of a turn must look the same as the new state, or the player would see a jump."""
    new_state = cube.apply_move(cube.SOLVED_STATE, move)
    view.show_state(new_state)
    expected_picture = _get_picture(view)

    view.show_state(cube.SOLVED_STATE)
    monkeypatch.setattr(view, "_put_layer_back", _do_nothing)
    monkeypatch.setattr(view, "_color_stickers", _do_nothing)
    view.animate_move(move, new_state)
    _run_frames(view, seconds=1)

    assert _get_picture(view) == expected_picture


def test_fast_moves_are_all_shown_in_order(view, monkeypatch):
    shown_states = []
    monkeypatch.setattr(view, "_color_stickers", shown_states.append)

    state = cube.SOLVED_STATE
    expected_states = []
    for move in cube.parse_moves("R U R' U' F2 M E' S x y' R"):
        state = cube.apply_move(state, move)
        expected_states.append(state)
        view.animate_move(move, state)
    _run_frames(view, seconds=3)

    assert shown_states == expected_states


def test_show_state_skips_unfinished_turns(view):
    turned_state = cube.apply_move(cube.SOLVED_STATE, "R")
    solved_picture = _get_picture(view)
    view.animate_move("R", turned_state)
    view.animate_move("U", cube.apply_move(turned_state, "U"))
    _run_frames(view, seconds=0.05)
    assert _get_picture(view) != solved_picture

    view.show_state(cube.SOLVED_STATE)
    _run_frames(view, seconds=1)
    assert _get_picture(view) == solved_picture


def test_look_tilts_the_cube_on_screen(view):
    view.look(50, 20)
    expected = orientation.tilt(orientation.HOME, 50, 20)
    assert view._root.quaternion.almost_equal(expected, 0.001)


def test_view_settles_only_after_looking_around(app):
    rotations = []
    view = cube_view.CubeView(cube.SOLVED_STATE, on_cube_rotated=rotations.extend)
    view.start_looking()
    view.look(-90, 0)
    looking_orientation = view._orientation
    _run_frames(view, seconds=1)
    assert view._orientation == looking_orientation

    view.stop_looking()
    assert rotations == ["y"]  # the right face was pushed to the front
    _run_frames(view, seconds=2)
    assert view._orientation == orientation.HOME
