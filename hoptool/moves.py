"""Movement rules (see docs/LEVEL-FORMAT.md, section 3).

The designers' browser viewer (viewer/rules.js) follows the rules correctly.
This Python version must behave exactly the same.

Keys are held in a frozenset of lower-case letters, for example frozenset({"r", "g"}).
"""
from typing import FrozenSet, Optional, Tuple

from .level import GATES, GOAL, KEYS, WALL, WET, Level

# (dx, dy) for each direction. Row 0 is the top row of the grid.
DIRS = {"U": (0, -1), "R": (1, 0), "D": (0, 1), "L": (-1, 0)}
ORDER = "URDL"   # always try directions in this order

RAMP_DIR = {"^": "U", ">": "R", "v": "D", "<": "L"}

MoveResult = Tuple[int, int, FrozenSet[str], bool]   # (x, y, keys, reached_kite)


def can_enter(level: Level, x: int, y: int, d: str, keys: FrozenSet[str]) -> bool:
    """Can the player enter tile (x, y) while moving in direction d?"""
    t = level.tile(x, y)
    if t is None or t == WALL:
        return False
    if t in GATES and t.lower() not in keys:
        return False
    if t in RAMP_DIR and RAMP_DIR[t] != d:          # M3
        return False
    return True


def move(level: Level, x: int, y: int, keys: FrozenSet[str], d: str) -> Optional[MoveResult]:
    """Apply one key press (rules M1-M6). Return the new state, or None if not allowed."""
    current = level.tile(x, y)
    if current in RAMP_DIR and RAMP_DIR[current] != d:          # M4
        return None
    dx, dy = DIRS[d]
    nx, ny = x + dx, y + dy
    if not can_enter(level, nx, ny, d, keys):                   # M1, M2, M3
        return None
    while True:
        t = level.tile(nx, ny)
        if t in KEYS:                                           # M6
            keys = keys | frozenset(t)
        if t == GOAL:
            return nx, ny, keys, True
        # M5: keep sliding while on wet roof and the next tile can be entered
        if t != WET or not can_enter(level, nx + dx, ny + dy, d, keys):
            return nx, ny, keys, False
        nx, ny = nx + dx, ny + dy


def replay(level: Level, path: str) -> MoveResult:
    """Play a path such as "RRDL" from the start tile. Raises ValueError on an illegal move.

    Stops early if the kite is reached. Useful in tests and for checking solutions.
    """
    (x, y), = level.find("S")
    keys: FrozenSet[str] = frozenset()
    goal = False
    for i, d in enumerate(path):
        result = move(level, x, y, keys, d)
        if result is None:
            raise ValueError("move %d (%s) is not allowed from (%d, %d)" % (i + 1, d, x, y))
        x, y, keys, goal = result
        if goal:
            break
    return x, y, keys, goal
