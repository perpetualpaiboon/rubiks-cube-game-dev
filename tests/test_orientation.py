"""Tests for the math in orientation.py."""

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
