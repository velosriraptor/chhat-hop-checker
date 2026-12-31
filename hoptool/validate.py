"""Checks single levels and the whole pack (docs/LEVEL-FORMAT.md, sections 5 and 6).
"""
import csv
import os
from typing import Dict, List

from .level import GATES, KEYS, Issue, Level, LevelFormatError, ReportRow
from .parser import load_level
from .solver import solve


def validate_level(level: Level) -> List[Issue]:
    """Content checks for one level that loaded without a format error."""
    issues: List[Issue] = []
    starts = level.find("S")
    if len(starts) != 1:
        issues.append(Issue("E_START", "found %d start tiles" % len(starts)))
    goals = level.find("K")
    if len(goals) != 1:
        issues.append(Issue("E_GOAL", "found %d kite tiles" % len(goals)))
    for key, gate in zip(KEYS, GATES):
        has_key, has_gate = bool(level.find(key)), bool(level.find(gate))
        if has_gate and not has_key:
            issues.append(Issue("E_NOKEY", "gate %s has no key %s" % (gate, key)))
        if has_key and not has_gate:
            issues.append(Issue("W_SPARE_KEY", "key %s has no gate %s" % (key, gate)))
    return issues


def read_sheet(path: str) -> Dict[str, dict]:
    """designer_sheet.csv as {file name: row dict}. Complete."""
    with open(path, newline="", encoding="utf-8") as fh:
        return {row["file"]: row for row in csv.DictReader(fh)}


def check_pack(levels_dir: str, sheet_path: str) -> List[ReportRow]:
    sheet = read_sheet(sheet_path)
    report: List[ReportRow] = []
    seen_grids: Dict[tuple, str] = {}
    files = sorted(f for f in os.listdir(levels_dir) if f.endswith(".lvl"))
    for name in files:
        row = ReportRow(file=name)
        report.append(row)
        entry = sheet.get(name)
        if entry:
            _copy_sheet(row, entry)
        else:
            row.issues.append(Issue("W_NOT_IN_SHEET", "not listed in the designer sheet"))
        try:
            level = load_level(os.path.join(levels_dir, name))
        except LevelFormatError as err:
            row.issues.append(Issue(err.code, err.message))
            continue
        row.level_id, row.title = level.level_id, level.title
        row.issues += validate_level(level)

        codes = {i.code for i in row.issues}
        if "E_START" not in codes and "E_GOAL" not in codes:
            solution = solve(level)
            if solution is None:
                row.issues.append(Issue("E_UNSOLVABLE", "the kite cannot be reached"))
            else:
                row.min_moves = solution.moves
                row.solution = solution.path
                row.states_explored = solution.states_explored

        grid = tuple(level.rows)
        if grid in seen_grids:
            row.issues.append(Issue("E_DUPLICATE", "same grid as %s" % seen_grids[grid]))
        else:
            seen_grids[grid] = name
        if level.level_id != name[:-len(".lvl")]:
            row.issues.append(Issue("W_ID_MISMATCH", "id is %s" % level.level_id))

        if (entry and not any(i.is_error for i in row.issues)
                and row.designer_par is not None and row.min_moves is not None):
            if row.designer_par > row.min_moves:
                row.issues.append(Issue("W_PAR_HIGH", "a shorter route exists"))
            elif row.designer_par < row.min_moves:
                row.issues.append(Issue("W_PAR_LOW", "par cannot be reached"))

    for name, entry in sheet.items():
        if name not in files:
            row = ReportRow(file=name, level_id=entry["level_id"], title=entry["title"])
            _copy_sheet(row, entry)
            row.issues.append(Issue("E_MISSING_FILE", "listed in the sheet but no file"))
            report.append(row)
    return report


def _copy_sheet(row: ReportRow, entry: dict) -> None:
    row.designer_par = int(entry["designer_par"]) if entry.get("designer_par") else None
    row.sheet_order = int(entry["order"]) if entry.get("order") else None
