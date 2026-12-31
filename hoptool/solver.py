"""Finds the minimum number of moves for a level (docs/LEVEL-FORMAT.md, section 4).

Breadth-first search over states (x, y, keys). Every move costs 1, so states are
reached in order of distance and the first time we reach the kite is a shortest way.
"""
from collections import deque
from typing import Optional

from .level import Level, Solution
from . import moves


def solve(level: Level) -> Optional[Solution]:
    """Shortest solution, or None if the kite cannot be reached. Needs exactly one S."""
    (sx, sy), = level.find("S")
    start = (sx, sy, frozenset())
    seen = {start}
    queue = deque([(start, "")])
    while queue:
        (x, y, keys), path = queue.popleft()
        for d in moves.ORDER:
            result = moves.move(level, x, y, keys, d)
            if result is None:
                continue
            nx, ny, new_keys, goal = result
            if goal:
                seen.add((nx, ny, new_keys))
                return Solution(len(path) + 1, path + d, len(seen))
            state = (nx, ny, new_keys)
            if state not in seen:
                seen.add(state)
                queue.append((state, path + d))
    return None
