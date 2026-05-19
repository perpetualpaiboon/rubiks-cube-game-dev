"""Tests for the time shown by game_screen.py."""

import pytest

from game_screen import format_time


@pytest.mark.parametrize("seconds, decimals, expected", [
    (0,         2, "0:00.00"),
    (5.279,     2, "0:05.27"),
    (59.999,    1, "0:59.9"),
    (65.5,      2, "1:05.50"),
    (600,       1, "10:00.0"),
])
def test_format_time(seconds, decimals, expected):
    assert format_time(seconds, decimals) == expected
