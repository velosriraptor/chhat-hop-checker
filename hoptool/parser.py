"""Reads .lvl files (see docs/LEVEL-FORMAT.md, section 1).
"""
import re

from .level import GLYPHS, MAX_H, MAX_W, MIN_H, MIN_W, Level, LevelFormatError

REQUIRED_HEADERS = ("id", "title", "author")


def load_level(path: str) -> Level:
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    name = path.replace("\\", "/").split("/")[-1]
    return parse_text(text, name)


def parse_text(text: str, file: str = "<text>") -> Level:
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = re.split(r"\r\n|\n|\r", text)

    headers = {}
    grid_start = None
    for i, line in enumerate(lines):
        stripped = line.strip(" ")
        if stripped == "" or stripped.startswith(";"):
            continue
        if stripped == "grid:":
            grid_start = i
            break
        if ":" not in stripped:
            raise LevelFormatError("E_HEADER", "line %d is not 'key: value': %r" % (i + 1, line))
        key, value = stripped.split(":", 1)
        headers[key.strip().lower()] = value.strip()

    if grid_start is None:
        raise LevelFormatError("E_HEADER", "no 'grid:' line")
    for key in REQUIRED_HEADERS:
        if key not in headers:
            raise LevelFormatError("E_HEADER", "missing header '%s'" % key)

    end_index = None
    for j in range(grid_start + 1, len(lines)):
        if lines[j].strip(" ") == "end":
            end_index = j
            break
    if end_index is None:
        raise LevelFormatError("E_HEADER", "no 'end' line after the grid")

    rows = [r.rstrip(" ") for r in lines[grid_start + 1:end_index]]

    # Format errors are checked in the rulebook's order; only the first is reported.
    if any("\t" in r for r in rows):
        raise LevelFormatError("E_TAB", "tab character in the grid")

    for r in rows:
        for c in r:
            if c not in GLYPHS:
                raise LevelFormatError("E_GLYPH", "unknown glyph %r in row %r" % (c, r))

    if len({len(r) for r in rows}) > 1:
        raise LevelFormatError("E_RAGGED", "rows have different lengths")

    width, height = (len(rows[0]) if rows else 0), len(rows)
    if not (MIN_W <= width <= MAX_W and MIN_H <= height <= MAX_H):
        raise LevelFormatError("E_SIZE", "grid is %dx%d" % (width, height))

    return Level(file=file, level_id=headers["id"], title=headers["title"],
                 author=headers["author"], rows=rows)
