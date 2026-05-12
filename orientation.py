"""
The math for placing the cube on screen and choosing which way it is tilted.

An orientation is a Panda3D quaternion (Quat), which describes a 3D rotation.

On screen, z points away from the player. 
In cube.py, z points toward the player, 
so to_screen() flips it.
"""

from panda3d.core import LVector3f, Quat

_RIGHT = LVector3f(1, 0, 0)
_UP =    LVector3f(0, 1, 0)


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


# Quat.ident_quat() is the identity rotation, which means no rotation, so this starts
# from a straight cube. The front is then pushed to the left and down, which brings the
# right and top faces into view.
HOME = tilt(Quat.ident_quat(), -35, -28)
