"""Tests for the cube on screen in cube_view.py. They run without opening a window."""

import pytest
from ursina import Ursina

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
    view = cube_view.CubeView(cube.SOLVED_STATE)
    view._root.rotation = (0, 0, 0)
    return view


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
