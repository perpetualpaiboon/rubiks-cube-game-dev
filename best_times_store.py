"""Loads and saves the player's best times in a file on disk.

Best times are a list with the fastest first, for example:
    [{"seconds": 42.5, "moves": 60}, {"seconds": 51.2, "moves": 74}]
"""

import json
import os

_KEPT_TIMES = 5


def _get_directory():
    """Return the folder for the best times file."""
    return os.path.join(os.getenv("APPDATA"), "RubiksCubeGame")


def _get_path():
    """Return the full path of the best times file."""
    return os.path.join(_get_directory(), "best_times.json")


def _get_seconds(entry):
    """Return the time of one entry, for sorting."""
    return entry["seconds"]


def load():
    """Return the saved best times, or an empty list if there are none."""
    try:
        with open(_get_path(), encoding="utf-8") as file:
            data = json.load(file)
        best_times = [{"seconds": float(entry["seconds"]), "moves": int(entry["moves"])} for entry in data]
    except (FileNotFoundError, ValueError, TypeError, KeyError):
        return []  
    return sorted(best_times, key=_get_seconds)


def save(best_times):
    """Save the best times to the file, without risking the ones already saved.

        1. Write the whole list to a new file, next to the old one
        2. Replace the old file with the new one

    If step 1 goes wrong, the old file hasn't been touched.
    """
    os.makedirs(_get_directory(), exist_ok=True)
    temporary_path = _get_path() + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(best_times, file, indent=2)
    os.replace(temporary_path, _get_path())


def add_time(best_times, seconds, moves):
    """Return a new list with one more time in it. Only the fastest few are kept."""
    new_entry = {"seconds": seconds, "moves": moves}
    sorted_times = sorted(best_times + [new_entry], key=_get_seconds)
    return sorted_times[:_KEPT_TIMES]
