"""Tests for the keys in controls.py."""

import pytest

from controls import get_move


@pytest.mark.parametrize("key", list("udlrfbmes"))
def test_letter_turns_its_own_layer(key):
    assert get_move(key, shift_held=False, w_held=False) == key.upper()
    assert get_move(key, shift_held=True, w_held=False) == key.upper() + "'"


@pytest.mark.parametrize("key", list("udlrfb"))
def test_w_makes_a_face_turn_wide(key):
    assert get_move(key, shift_held=False, w_held=True) == key
    assert get_move(key, shift_held=True, w_held=True) == key + "'"


@pytest.mark.parametrize("key", list("mesxyz"))
def test_w_only_changes_face_turns(key):
    assert get_move(key, shift_held=False, w_held=True) == get_move(key, shift_held=False, w_held=False)


@pytest.mark.parametrize("key", list("xyz"))
def test_x_y_z_rotate_the_whole_cube(key):
    assert get_move(key, shift_held=False, w_held=False) == key
    assert get_move(key, shift_held=True, w_held=False) == key + "'"


@pytest.mark.parametrize("key", ["q", "w", "n", "up arrow", "r hold", "r up", "space", "left mouse down"])
def test_other_keys_make_no_move(key):
    assert get_move(key, shift_held=False, w_held=False) is None
