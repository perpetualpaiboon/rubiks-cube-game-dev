"""
The math for placing the cube on screen, choosing which way it is tilted, and
settling it after the player looks around.

An orientation is a Panda3D quaternion (Quat), which describes a 3D rotation.

On screen, z points away from the player. 
In cube.py, z points toward the player, 
so to_screen() flips it.
"""

from panda3d.core import LVector3f, Quat

import cube

_RIGHT = LVector3f(1, 0, 0)
_UP =    LVector3f(0, 1, 0)

_SETTLED_SIMILARITY = 0.999999  # close enough to the home view to stop moving


def to_screen(direction):
    """Turn a direction or position from cube.py into screen directions."""
    x, y, z = direction
    return LVector3f(x, y, -z)


def get_turn_rotation(axis, degrees):
    """Return the rotation for turning a layer clockwise around an axis from cube.py."""
    rotation = Quat()
    rotation.set_from_axis_angle(degrees, to_screen(axis))
    return rotation


def tilt(orientation, degrees_right, degrees_up):
    """Return the orientation after pushing the front of the cube to the right and up.

    Negative degrees push it to the left and down instead.
    """
    push_right = Quat()
    push_right.set_from_axis_angle(-degrees_right, _UP)
    push_up = Quat()
    push_up.set_from_axis_angle(degrees_up, _RIGHT)

    # Between rotations, * means "then", read from left to right:
    #   1. push_right       spin the cube while it's still upright, like a turntable
    #   2. orientation      add the tilt it already had
    #   3. push_up          tip it up or down, as seen on screen
    new_orientation = push_right * orientation * push_up
    new_orientation.normalize()  # removes tiny rounding errors, which would add up over time
    return new_orientation


# The home view: the angle the cube always settles at, showing the top, front, and right faces.
#
# Quat.ident_quat() is the identity rotation, which means no rotation, so this starts
# from a straight cube. The front is then pushed to the left and down, which brings the
# right and top faces into view.
HOME = tilt(Quat.ident_quat(), -35, -28)


def _build_rotations():
    """Return the whole-cube moves for each of the 24 ways a cube can face.

    Any of the 6 faces can be on top, and each one leaves 4 faces that can be in front:

        On top    Possible fronts
        White     green, orange, blue, red
        Yellow    green, orange, blue, red
        Green     white, orange, yellow, red
        Blue      white, orange, yellow, red
        Red       white, green, yellow, blue
        Orange    white, green, yellow, blue

    That makes 6 * 4 = 24 ways.
    """
    rotations = []
    for bring_to_top in ([], ["x"], ["x2"], ["x'"], ["z"], ["z'"]):     # any of the 6 faces
        for spin in ([], ["y"], ["y2"], ["y'"]):                        # then any of the 4 sides to the front
            rotations.append(bring_to_top + spin)
    return rotations


_ROTATIONS = _build_rotations()


def rotate_cube(orientation, rotations):
    """Return the orientation that keeps the picture the same after the cube state is rotated.

    Rotating the state moves every color to a new place. Turning the cube on
    screen the opposite way cancels that out, so the player sees no jump.
    """
    for rotation in rotations:
        axis, _, degrees = cube.get_turn(rotation)
        orientation = get_turn_rotation(axis, -degrees) * orientation
    return orientation


def _get_similarity(first, second):
    """Return how close two orientations are, from 0 (far apart) to 1 (the same)."""
    return abs(first.dot(second))


def find_nearest_rotations(orientation):
    """Return the whole-cube moves that make the side the player is looking at the new front.

    This picks the side that needs the smallest movement to settle at the home view.
    The list is empty if the front stays the same.
    """
    nearest_rotations = []
    highest_similarity = 0
    for rotations in _ROTATIONS:
        similarity = _get_similarity(rotate_cube(orientation, rotations), HOME)
        if similarity > highest_similarity:
            nearest_rotations = rotations
            highest_similarity = similarity
    return nearest_rotations


def move_toward_home(orientation, fraction):
    """Return an orientation that is part of the way home. A fraction of 1 goes all the way."""
    home = HOME
    if orientation.dot(home) < 0:
        home = -home  # the same view written another way, which gives the short way around
    new_orientation = Quat(orientation * (1 - fraction) + home * fraction)
    new_orientation.normalize()

    if _get_similarity(new_orientation, HOME) > _SETTLED_SIMILARITY:
        return HOME
    return new_orientation
