"""Tests for the math in orientation.py."""

import pytest

import cube
import orientation

_FACE_DIRECTIONS = {
    "U": (0, 1, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
}


def _get_screen_direction(view, face):
    """Return where a face of the cube points on screen."""
    return view.xform(orientation.to_screen(_FACE_DIRECTIONS[face]))


def test_home_shows_the_top_front_and_right_faces():
    top = _get_screen_direction(orientation.HOME, "U")
    front = _get_screen_direction(orientation.HOME, "F")
    right = _get_screen_direction(orientation.HOME, "R")
    assert max(top.z, front.z, right.z) < -0.3  # all three point toward the player
    assert front.z < right.z                    # the front faces the player the most
    assert right.x > 0 > front.x
    assert top.y > 0.8


def test_home_does_not_lean_to_one_side():
    top = _get_screen_direction(orientation.HOME, "U")
    assert abs(top.x) < 0.001


def test_tilt_pushes_the_front_the_same_way_as_the_mouse():
    start = orientation.Quat.ident_quat()
    assert _get_screen_direction(orientation.tilt(start, 30, 0), "F").x > 0
    assert _get_screen_direction(orientation.tilt(start, 0, 30), "F").y > 0


def test_looking_sideways_does_not_roll_the_cube():
    top_before = _get_screen_direction(orientation.HOME, "U")
    top_after = _get_screen_direction(orientation.tilt(orientation.HOME, 80, 0), "U")
    assert top_before.almost_equal(top_after, 0.001)


@pytest.mark.parametrize("rotation", ["x", "y'", "z2"])
def test_rotate_cube_keeps_the_picture_the_same(rotation):
    view = orientation.tilt(orientation.HOME, 70, 20)
    new_view = orientation.rotate_cube(view, [rotation])
    for direction in _FACE_DIRECTIONS.values():
        old_place = view.xform(orientation.to_screen(direction))
        new_place = new_view.xform(orientation.to_screen(cube.turn_direction(direction, rotation)))
        assert old_place.almost_equal(new_place, 0.001)


@pytest.mark.parametrize("degrees_right, degrees_up", [(0, 0), (30, 0), (-30, 0), (0, 30), (0, -30)])
def test_small_look_returns_to_the_same_side(degrees_right, degrees_up):
    view = orientation.tilt(orientation.HOME, degrees_right, degrees_up)
    assert orientation.find_nearest_rotations(view) == []


@pytest.mark.parametrize("rotation", ["x", "x'", "x2", "y", "y'", "y2", "z", "z'", "z2"])
def test_looking_at_another_side_rotates_the_cube(rotation):
    view = orientation.rotate_cube(orientation.HOME, [cube.invert_move(rotation)])
    view = orientation.tilt(view, 10, -10)
    nearest_rotations = orientation.find_nearest_rotations(view)
    expected_state = cube.apply_move(cube.SOLVED_STATE, rotation)
    assert cube.apply_moves(cube.SOLVED_STATE, nearest_rotations) == expected_state


def test_move_toward_home_arrives():
    view = orientation.tilt(orientation.HOME, 40, -30)
    for _ in range(100):
        view = orientation.move_toward_home(view, 0.2)
    assert view == orientation.HOME
