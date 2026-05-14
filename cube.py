"""
The rules of the Rubik's Cube: what a cube looks like and what each move does
to it. This file knows nothing about the screen, the mouse, or the timer.

A cube state is a tuple of 54 colors, one per sticker. A state never changes.
Applying a move returns a new state instead.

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

# For each move: the face it turns with, and which layers turn. Layers are counted
# along that face's direction: 
# 1 is the face itself, 
# 0 is the middle layer, and 
# -1 is the opposite face.
_TURNS = {
    "U": ("U", (1,)),
    "R": ("R", (1,)),
    "F": ("F", (1,)),
    "D": ("D", (1,)),
    "L": ("L", (1,)),
    "B": ("B", (1,)),

    # Middle layers
    "M": ("L", (0,)),
    "E": ("D", (0,)),
    "S": ("F", (0,)),

    # Wide moves: a face together with the middle layer next to it
    "u": ("U", (0, 1)),
    "r": ("R", (0, 1)),
    "f": ("F", (0, 1)),
    "d": ("D", (0, 1)),
    "l": ("L", (0, 1)),
    "b": ("B", (0, 1)),

    # Whole cube
    "x": ("R", (-1, 0, 1)),
    "y": ("U", (-1, 0, 1)),
    "z": ("F", (-1, 0, 1)),
}

# What can follow a move's letter, and how many clockwise quarter turns it means
_QUARTER_TURNS = {
    "":     1,
    "2":    2,
    "'":    3,  # three clockwise turns are the same as one counterclockwise turn
}

_STICKERS_PER_FACE = 9


def dot(first, second):
    """Return the dot product of two directions."""
    return first[0] * second[0] + first[1] * second[1] + first[2] * second[2]


def cross(first, second):
    """Return the cross product of two directions."""
    return (
        first[1] * second[2] - first[2] * second[1],
        first[2] * second[0] - first[0] * second[2],
        first[0] * second[1] - first[1] * second[0],
    )


def _rotate_clockwise(vector, axis):
    """Turn a vector 90 degrees clockwise around an axis and return the new vector.

    vector: a sticker's position, or the direction it faces
    axis: the direction the turning face points

    Clockwise is as seen when looking straight at that face from outside the cube.

    Example, turning R:
    (1, 1, 1) becomes (1, 1, -1), so top-front-right moves to top-back-right.
    """
    
    # A turn keeps the part of the vector along the axis, and swings the other part:
    #     Turn      Along the axis    The other part
    #     R or L    x                 y and z
    #     U or D    y                 x and z
    #     F or B    z                 x and y
    along_axis = dot(vector, axis)  # a number: how far the vector goes along the axis
    sideways = cross(vector, axis)  # a vector: the other part, after it has swung 90 degrees
    return (
        along_axis * axis[0] + sideways[0],
        along_axis * axis[1] + sideways[1],
        along_axis * axis[2] + sideways[2],
    )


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


def _build_move_table(face, layers, quarter_turns):
    """Work out where each sticker comes from when layers make a number of clockwise quarter turns.

    The table has one entry per place on the cube. Each entry is the old index of
    the sticker that is there after the turn.

    Example, turning R once:
    move_table[5] is 23, so the sticker at index 23 moves to index 5.
    """
    axis = _FACES[face][0]
    move_table = list(range(len(STICKERS)))  # start with no sticker moving: 0 from 0, 1 from 1, and so on

    for old_index, (position, direction) in enumerate(STICKERS):
        if dot(position, axis) not in layers:
            continue  # not in a turning layer, so this sticker stays where it is
        for _ in range(quarter_turns):
            position = _rotate_clockwise(position, axis)
            direction = _rotate_clockwise(direction, axis)
        new_index = STICKERS.index((position, direction))
        move_table[new_index] = old_index

    return tuple(move_table)


STICKERS = _build_stickers()
SOLVED_STATE = tuple(_SOLVED_COLORS[face] for face in _FACES for _ in range(_STICKERS_PER_FACE))

_MOVE_TABLES = {
    name + suffix: _build_move_table(face, layers, quarter_turns)
    for name, (face, layers) in _TURNS.items()
    for suffix, quarter_turns in _QUARTER_TURNS.items()
}
MOVES = tuple(_MOVE_TABLES)


def parse_moves(text):
    """Turn text like "R U2 F'" into a list of moves. Raise ValueError if a move doesn't exist."""
    moves = text.split()
    for move in moves:
        if move not in _MOVE_TABLES:
            raise ValueError(f"Unknown move: {move}")
    return moves


def apply_move(state, move):
    """Return the new state after making one move."""
    return tuple(state[old_index] for old_index in _MOVE_TABLES[move])


def apply_moves(state, moves):
    """Return the new state after making a list of moves in order."""
    for move in moves:
        state = apply_move(state, move)
    return state


def get_turn(move):
    """Return how to animate a move: the axis, the positions that turn, and the clockwise degrees."""
    face, layers = _TURNS[move[0]]
    axis = _FACES[face][0]
    positions = {position for position, _ in STICKERS if dot(position, axis) in layers}
    if move.endswith("'"):
        degrees = -90  # one quarter turn back, instead of three forward
    else:
        degrees = 90 * _QUARTER_TURNS[move[1:]]
    return axis, positions, degrees


def is_rotation(move):
    """Return True if a move rotates the whole cube instead of turning a layer."""
    return move[0] in "xyz"


def turn_direction(direction, rotation):
    """Return where a direction points after rotating the whole cube with a move like "x" or "y'"."""
    face, _ = _TURNS[rotation[0]]
    for _ in range(_QUARTER_TURNS[rotation[1:]]):
        direction = _rotate_clockwise(direction, _FACES[face][0])
    return direction


def rename_move(move, rotation):
    """Return the new name of a layer turn after the whole cube is rotated.

    Example: a y rotation brings the right face to the front, so R becomes F.
    """
    face, layers = _TURNS[move[0]]
    new_axis = turn_direction(_FACES[face][0], rotation)

    for new_name, (new_face, new_layers) in _TURNS.items():
        if new_layers != layers:
            continue  # a face turn stays a face turn, and a wide move stays wide
        same_way = dot(_FACES[new_face][0], new_axis)  # 1 is the same way, -1 is the opposite way
        if same_way == 1:
            return new_name + move[1:]
        if same_way == -1 and layers == (0,):
            # A middle layer has only one name, so turning it the other way needs the inverse
            return invert_move(new_name + move[1:])


def invert_move(move):
    """Return the move that undoes the given move."""
    if move.endswith("2"):
        return move
    if move.endswith("'"):
        return move[:-1]
    return move + "'"


def is_solved(state):
    """Return True if every face shows a single color, no matter which way the cube is facing."""
    for start in range(0, len(state), _STICKERS_PER_FACE):
        face_colors = state[start:start + _STICKERS_PER_FACE]
        if len(set(face_colors)) != 1:
            return False
    return True
