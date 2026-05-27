"""Loads and saves the player's settings in a file on disk.

Settings are a dictionary, for example:
    {"show_move_keys": False}
"""

import json
import os

_DEFAULTS = {
    "show_move_keys": True,  # so new players see the keys
}


def _get_directory():
    """Return the folder for the settings file."""
    return os.path.join(os.getenv("APPDATA"), "RubiksCubeGame")


def _get_path():
    """Return the full path of the settings file."""
    return os.path.join(_get_directory(), "settings.json")


def load():
    """Return the saved settings. Any setting that isn't in the file gets its default value."""
    try:
        with open(_get_path(), encoding="utf-8") as file:
            saved_settings = json.load(file)
        return {**_DEFAULTS, **saved_settings}  # start with the defaults, then replace them with the saved ones
    except (FileNotFoundError, ValueError, TypeError):
        return dict(_DEFAULTS)


def save(settings):
    """Save the settings to the file, without risking the ones already saved.

        1. Write all the settings to a new file, next to the old one
        2. Replace the old file with the new one

    If step 1 goes wrong, the old file hasn't been touched.
    """
    os.makedirs(_get_directory(), exist_ok=True)
    temporary_path = _get_path() + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)
    os.replace(temporary_path, _get_path())
