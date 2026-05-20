"""Tests for the text shown by game_screen.py."""

import pytest

from game_screen import format_move_count, format_time


@pytest.mark.parametrize("seconds, decimals, expected", [
    (0,         2, "0:00.00"),
    (5.279,     2, "0:05.27"),
    (59.999,    1, "0:59.9"),
    (65.5,      2, "1:05.50"),
    (600,       1, "10:00.0"),
])
def test_format_time(seconds, decimals, expected):
    assert format_time(seconds, decimals) == expected


def test_format_move_count():
    assert format_move_count(0) == "0 moves"
    assert format_move_count(1) == "1 move"
    assert format_move_count(12) == "12 moves"
