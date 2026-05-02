"""
The rules of the Rubik's Cube. This file knows nothing about the screen, the
mouse, or the timer.

A cube state is a tuple of 54 colors, one per sticker.

Directions are written as (x, y, z), 
where x points right, 
y points up, and
z points toward the player.
"""

# Each face is written as (direction, right, down):
#     direction   Which way the face points
#     right       Which way is right when looking straight at the face
#     down        Which way is down when looking straight at the face
_FACES = {
    "U": ((0, 1, 0),    (1, 0, 0),      (0, 0, 1)),
    "R": ((1, 0, 0),    (0, 0, -1),     (0, -1, 0)),
    "F": ((0, 0, 1),    (1, 0, 0),      (0, -1, 0)),
    "D": ((0, -1, 0),   (1, 0, 0),      (0, 0, -1)),
    "L": ((-1, 0, 0),   (0, 0, 1),      (0, -1, 0)),
    "B": ((0, 0, -1),   (-1, 0, 0),     (0, -1, 0)),
}

_SOLVED_COLORS = {
    "U": "white",
    "R": "red",
    "F": "green",
    "D": "yellow",
    "L": "orange",
    "B": "blue",
}

_STICKERS_PER_FACE = 9


def _build_stickers():
    """Return all 54 stickers as (position, direction).

    The position is where the sticker's piece is, and the direction is the way
    the sticker points. Stickers are listed face by face, 
    from left to right and top to bottom.
    """
    stickers = []
    for direction, right, down in _FACES.values():
        for row in (-1, 0, 1):
            for column in (-1, 0, 1):
                # Start at the center of the face, then move right by the column and down by the row
                position = (
                    direction[0] + column * right[0] + row * down[0],
                    direction[1] + column * right[1] + row * down[1],
                    direction[2] + column * right[2] + row * down[2],
                )
                stickers.append((position, direction))
    return tuple(stickers)


STICKERS = _build_stickers()
SOLVED_STATE = tuple(_SOLVED_COLORS[face] for face in _FACES for _ in range(_STICKERS_PER_FACE))


def is_solved(state):
    """Return True if every face shows a single color."""
    for start in range(0, len(state), _STICKERS_PER_FACE):
        face_colors = state[start:start + _STICKERS_PER_FACE]
        if len(set(face_colors)) != 1:
            return False
    return True
