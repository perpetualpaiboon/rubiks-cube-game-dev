"""Tests for the settings file in settings_store.py."""

import pytest

import settings_store


@pytest.fixture(autouse=True)
def appdata(tmp_path, monkeypatch):
    """Use a temporary folder in every test, so the player's real settings are never touched."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path


def test_move_keys_are_shown_when_there_is_no_file():
    assert settings_store.load() == {"show_move_keys": True}


def test_saved_settings_can_be_loaded_again():
    settings_store.save({"show_move_keys": False})
    assert settings_store.load() == {"show_move_keys": False}


@pytest.mark.parametrize("content", ["", "{broken", "5", "[1, 2]", "{}"])
def test_damaged_or_empty_file_gives_the_defaults(appdata, content):
    directory = appdata / "RubiksCubeGame"
    directory.mkdir()
    (directory / "settings.json").write_text(content, encoding="utf-8")
    assert settings_store.load() == {"show_move_keys": True}
