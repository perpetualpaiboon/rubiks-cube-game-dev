"""Run this file to start the game."""

import argparse

from panda3d.core import AntialiasAttrib, loadPrcFileData
from ursina import Ursina, application, camera, window

import best_times_store
import cube
import settings_store
import theme
from controls import Controls
from cube_view import CubeView
from game_screen import GameScreen
from game_session import GameSession
from menu import Menu
from move_keys import MoveKeys
from notation_chart import NotationChart

_WINDOW_SIZE =      (1280, 720)
_FIELD_OF_VIEW =    23  # in degrees. A smaller angle zooms in, a larger one zooms out.

# The camera is lower while the move keys are on screen, so the cube is higher and not too close to them
_CAMERA_POSITION =              (0, -0.35, -21.5)
_CAMERA_POSITION_WITHOUT_KEYS = (0, 0.25, -21.5)


def _parse_arguments():
    """Read the options typed after "python main.py"."""
    parser = argparse.ArgumentParser(description="Rubik's Cube")
    parser.add_argument(
        "--scramble",
        default="",
        metavar="MOVES",
        help="start with these moves already made, for example --scramble \"R U2 F'\"",
    )
    arguments = parser.parse_args()

    try:
        arguments.scramble = cube.parse_moves(arguments.scramble)
    except ValueError as error:
        parser.error(str(error))  # shows the message and stops the program
    return arguments


def _open_window():
    """Open the game window and return the Ursina app."""
    loadPrcFileData("", "framebuffer-multisample 1\nmultisamples 4")    # Smooths the edges of the cube.

    # development_mode=False hides Ursina's own buttons and most of its shortcuts
    app = Ursina(title="Rubik's Cube", size=_WINDOW_SIZE, borderless=False, development_mode=False)
    window.input_entity.enabled = False  # turns off F10, F11 and F12
    window.color = theme.BACKGROUND_COLOR
    app.render.set_antialias(AntialiasAttrib.MMultisample)  # turns on the smooth edges
    camera.perspective_lens.set_min_fov(_FIELD_OF_VIEW)     # Keeps the whole cube in view at any window shape
    camera.position = _CAMERA_POSITION
    return app


def main():
    """Start the game: open the window, build every part, and connect them."""
    arguments = _parse_arguments()
    app = _open_window()

    def on_turn(move, new_state):
        """Called by the game session every time the cube turns."""
        cube_view.animate_move(move, new_state)

    def on_cube_rotated(rotations):
        """Called by the cube view when the player has looked around to another side."""
        session.rotate_cube(rotations)
        cube_view.show_state(session.get_state())

    def on_solved(seconds, move_count):
        """Called by the game session when the player solves a random scramble. Saves and shows the time."""
        old_times = best_times_store.load()
        best_times = best_times_store.add_time(old_times, seconds, move_count)
        try:
            best_times_store.save(best_times)
        except OSError as error:  # for example, the disk is full
            print(f"Could not save the best times: {error}")
        is_new_best = not old_times or seconds < old_times[0]["seconds"]
        game_screen.show_best_time(best_times, is_new_best)

    def request_reset():
        """Go back to a solved cube, unless the player still has to confirm it."""
        session.request_reset()
        if session.get_unconfirmed_request() is None:
            cube_view.show_state(session.get_state())  # there's no turn to animate, so show it right away

    def is_covered():
        """Return True while the menu or the notation chart is open."""
        return menu.is_open() or notation_chart.is_open()

    def toggle_menu():
        """Open the menu, or close whatever is open now."""
        if notation_chart.is_open():
            notation_chart.hide()  
        elif menu.is_open():
            menu.hide()
        else:
            menu.show(best_times_store.load())
        cube_view.set_visible(not is_covered())

    def toggle_notation():
        """Open the notation chart, or close it if it's open. It doesn't open on top of the menu."""
        if notation_chart.is_open():
            notation_chart.hide()
        elif not menu.is_open():
            notation_chart.show()
        cube_view.set_visible(not is_covered())

    def show_move_keys(is_visible):
        """Show or hide the move keys, and move the camera to fit."""
        move_keys.set_visible(is_visible)
        if is_visible:
            camera.position = _CAMERA_POSITION
        else:
            camera.position = _CAMERA_POSITION_WITHOUT_KEYS

    def toggle_move_keys():
        """Hide the move keys, or show them if they're hidden. Save the choice for next time."""
        controls.clear_modifiers()  # so a clicked Shift doesn't stay on where the player can't see it
        show_move_keys(not move_keys.is_visible())
        try:
            settings_store.save({"show_move_keys": move_keys.is_visible()})
        except OSError as error:  # for example, the disk is full
            print(f"Could not save the settings: {error}")

    session = GameSession(on_turn, on_solved, arguments.scramble)
    cube_view = CubeView(session.get_state(), on_cube_rotated)
    menu = Menu(on_back=toggle_menu, on_quit=application.quit)
    game_screen = GameScreen(
        session,
        is_covered=     is_covered,
        on_scramble=    session.request_scramble,
        on_reset=       request_reset,
        on_undo=        session.undo,
        on_redo=        session.redo,
        on_notation=    toggle_notation,
        on_move_keys=   toggle_move_keys,
        on_menu=        toggle_menu,
    )
    game_screen.show_best_time(best_times_store.load())
    notation_chart = NotationChart(on_close=toggle_notation, get_running_time=game_screen.get_running_time)
    controls = Controls(
        cube_view,
        on_move=        session.make_move,
        on_undo=        session.undo,
        on_redo=        session.redo,
        on_scramble=    session.request_scramble,
        on_reset=       request_reset,
        on_notation=    toggle_notation,
        on_move_keys=   toggle_move_keys,
        on_menu=        toggle_menu,
        is_covered=     is_covered,
    )
    move_keys = MoveKeys(
        on_move=        controls.make_move,
        on_modifier=    controls.click_modifier,
        is_modifier_on= controls.is_modifier_on,
        is_looking=     cube_view.is_looking,
        is_covered=     is_covered,
    )
    show_move_keys(settings_store.load()["show_move_keys"])

    app.run()


if __name__ == "__main__":
    main()
