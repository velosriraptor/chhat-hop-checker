"""Proposes a play order, easiest first, from measured values.

difficulty_score = min_moves + 4 * keys + 2 * slides + 2 * ramps + states_explored / 20

keys, slides and ramps are counted on the shortest solution found by the solver.
"""
import csv
import os

from . import moves
from .level import KEYS, WET
from .parser import load_level
from .solver import solve

COLUMNS = ["new_order", "level_id", "title", "min_moves", "difficulty_score", "mechanics",
           "old_order"]


def measure(level, path):
    """(keys picked up, moves that slide, moves that enter a ramp) along a path."""
    (x, y), = level.find("S")
    keys = frozenset()
    slides = ramps = 0
    for d in path:
        dx, dy = moves.DIRS[d]
        first = level.tile(x + dx, y + dy)
        x, y, keys, goal = moves.move(level, x, y, keys, d)
        slides += first == WET
        ramps += level.tile(x, y) in moves.RAMP_DIR
        if goal:
            break
    return len(keys & set(KEYS)), slides, ramps


def score(min_moves, keys, slides, ramps, states):
    return round(min_moves + 4 * keys + 2 * slides + 2 * ramps + states / 20, 2)


def write_order(report_path, sheet_path, levels_dir, out_path):
    with open(sheet_path, newline="", encoding="utf-8") as fh:
        sheet = {r["file"]: r for r in csv.DictReader(fh)}
    with open(report_path, newline="", encoding="utf-8") as fh:
        report = list(csv.DictReader(fh))

    rows = []
    for r in report:
        if r["status"] == "ERROR" or r["file"] not in sheet:
            continue
        level = load_level(os.path.join(levels_dir, r["file"]))
        solution = solve(level)
        value = score(solution.moves, *measure(level, solution.path), solution.states_explored)
        rows.append({"level_id": sheet[r["file"]]["level_id"], "title": r["title"], "min_moves": solution.moves,
                     "difficulty_score": value, "mechanics": sheet[r["file"]]["mechanics"],
                     "old_order": int(sheet[r["file"]]["order"])})
    rows.sort(key=lambda r: (r["difficulty_score"], r["old_order"]))

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        for i, r in enumerate(rows, 1):
            writer.writerow(dict(r, new_order=i))
    return len(rows)
