"""Tests for the best times file in best_times_store.py."""

import pytest

import best_times_store


@pytest.fixture(autouse=True)
def appdata(tmp_path, monkeypatch):
    """Use a temporary folder in every test, so the player's real times are never touched."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path


def test_no_file_means_no_times():
    assert best_times_store.load() == []


def test_saved_times_can_be_loaded_again():
    best_times = best_times_store.add_time([], 42.5, 60)
    best_times_store.save(best_times)
    assert best_times_store.load() == [{"seconds": 42.5, "moves": 60}]


def test_only_the_five_fastest_are_kept_in_order():
    best_times = []
    for seconds in (50, 30, 70, 20, 60, 40):
        best_times = best_times_store.add_time(best_times, seconds, 10)
    assert [entry["seconds"] for entry in best_times] == [20, 30, 40, 50, 60]


def test_old_file_survives_when_saving_fails():
    old_times = best_times_store.add_time([], 42.5, 60)
    best_times_store.save(old_times)
    with pytest.raises(TypeError):
        best_times_store.save([{"seconds": 30, "moves": object()}])  # can't be written, so saving stops halfway
    assert best_times_store.load() == old_times


@pytest.mark.parametrize("content", ["", "{broken", "5", "[1, 2]", '[{"seconds": 3}]', '{"seconds": 3}'])
def test_damaged_file_is_treated_as_empty(appdata, content):
    folder = appdata / "RubiksCubeGame"
    folder.mkdir()
    (folder / "best_times.json").write_text(content, encoding="utf-8")
    assert best_times_store.load() == []
