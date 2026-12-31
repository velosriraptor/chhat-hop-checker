"""Data types shared by the whole tool. This file is complete; you should not need to change it."""
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

WALL = "#"
FLOOR = "."
START = "S"
GOAL = "K"          # the kite
WET = "~"
KEYS = "rgb"        # latch keys
GATES = "RGB"       # gates, opened by the key of the same colour
RAMPS = "^>v<"      # one-way ramps
GLYPHS = set(WALL + FLOOR + START + GOAL + WET + KEYS + GATES + RAMPS)

MIN_W, MAX_W = 5, 15
MIN_H, MAX_H = 5, 12


@dataclass
class Level:
    file: str                      # file name, for example "CH-007.lvl"
    level_id: str                  # value of the "id:" header
    title: str
    author: str
    rows: List[str]                # grid rows, trailing spaces already removed

    @property
    def width(self) -> int:
        return len(self.rows[0]) if self.rows else 0

    @property
    def height(self) -> int:
        return len(self.rows)

    def tile(self, x: int, y: int) -> Optional[str]:
        """Glyph at column x, row y (row 0 is the top row). None when outside the grid."""
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.rows[y][x]
        return None

    def find(self, glyph: str) -> List[Tuple[int, int]]:
        return [(x, y) for y, row in enumerate(self.rows) for x, c in enumerate(row) if c == glyph]


@dataclass
class Issue:
    code: str                      # for example "E_UNSOLVABLE" or "W_PAR_HIGH"
    message: str = ""

    @property
    def is_error(self) -> bool:
        return self.code.startswith("E_")


class LevelFormatError(Exception):
    """Raised by the parser when a file cannot be turned into a Level."""

    def __init__(self, code: str, message: str):
        super().__init__("%s: %s" % (code, message))
        self.code = code
        self.message = message


@dataclass
class Solution:
    moves: int                     # minimum number of moves
    path: str                      # one shortest path, for example "RRDLU"
    states_explored: int = 0       # how many (x, y, keys) states the search visited


@dataclass
class ReportRow:
    file: str
    level_id: str = ""
    title: str = ""
    issues: List[Issue] = field(default_factory=list)
    min_moves: Optional[int] = None
    solution: str = ""
    states_explored: Optional[int] = None
    designer_par: Optional[int] = None
    sheet_order: Optional[int] = None

    @property
    def status(self) -> str:
        if any(i.is_error for i in self.issues):
            return "ERROR"
        return "WARN" if self.issues else "OK"

    @property
    def codes(self) -> str:
        return ";".join(i.code for i in self.issues)
