"""Run this file to start the game."""

from ursina import Ursina, window

import theme

_WINDOW_SIZE = (1280, 720)


def _open_window():
    """Open the game window and return the Ursina app."""
    # development_mode=False hides Ursina's own buttons and most of its shortcuts
    app = Ursina(title="Rubik's Cube", size=_WINDOW_SIZE, borderless=False, development_mode=False)
    window.input_entity.enabled = False  # turns off F10, F11 and F12
    window.color = theme.BACKGROUND_COLOR
    return app


def main():
    """Start the game."""
    app = _open_window()
    app.run()


if __name__ == "__main__":
    main()
