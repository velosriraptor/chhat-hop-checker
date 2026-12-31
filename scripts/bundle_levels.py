#!/usr/bin/env python3
"""Bundle loadable, solvable Chhat Hop levels into viewer/levels.js.

Uses report/pack_order.csv and report/pack_report.csv when present.
Otherwise computes exact min_moves (matching viewer/rules.js rules M1-M6)
and a smooth difficulty ordering directly from levels/ and designer_sheet.csv.

Does not modify levels/, designer_sheet.csv, hoptool/, tests/, or viewer/rules.js.
"""
from __future__ import annotations

import csv
import json
from collections import deque
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
LEVELS_DIR = ROOT / "levels"
SHEET_PATH = ROOT / "designer_sheet.csv"
REPORT_DIR = ROOT / "report"
PACK_ORDER_PATH = REPORT_DIR / "pack_order.csv"
PACK_REPORT_PATH = REPORT_DIR / "pack_report.csv"
OUT_PATH = ROOT / "viewer" / "levels.js"

GLYPHS = set("#.SK~rgbRGB^>v<")
DIRS = {"U": (0, -1), "R": (1, 0), "D": (0, 1), "L": (-1, 0)}
RAMP_DIR = {"^": "U", ">": "R", "v": "D", "<": "L"}


def parse_level(text: str) -> tuple[dict[str, str], list[str]]:
    """Parse a .lvl file per docs/LEVEL-FORMAT.md section 1 & 5."""
    clean = text.lstrip("\ufeff")
    lines = clean.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    head: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s == "" or s.startswith(";"):
            i += 1
            continue
        if s == "grid:":
            break
        if ":" not in s:
            raise ValueError(f"E_HEADER: line {i + 1}")
        k, v = s.split(":", 1)
        head[k.strip().lower()] = v.strip()
        i += 1
    if i >= len(lines):
        raise ValueError("E_HEADER: no grid: line")
    for req in ("id", "title", "author"):
        if not head.get(req):
            raise ValueError(f"E_HEADER: missing {req}")
    rows: list[str] = []
    j = i + 1
    while j < len(lines):
        if lines[j].strip() == "end":
            break
        rows.append(lines[j].rstrip(" "))
        j += 1
    if j >= len(lines):
        raise ValueError("E_HEADER: no end line")
    if any("\t" in r for r in rows):
        raise ValueError("E_TAB")
    for r in rows:
        for ch in r:
            if ch not in GLYPHS:
                raise ValueError(f"E_GLYPH: {ch!r}")
    if not rows:
        raise ValueError("E_SIZE: empty grid")
    w = len(rows[0])
    if any(len(r) != w for r in rows):
        raise ValueError("E_RAGGED")
    h = len(rows)
    if not (5 <= w <= 15 and 5 <= h <= 12):
        raise ValueError(f"E_SIZE: {w}x{h}")
    return head, rows


def tile(rows: list[str], x: int, y: int) -> Optional[str]:
    if y < 0 or y >= len(rows) or x < 0 or x >= len(rows[0]):
        return None
    return rows[y][x]


def can_enter(rows: list[str], x: int, y: int, d: str, keys: str) -> bool:
    t = tile(rows, x, y)
    if t is None or t == "#":
        return False
    if t in "RGB" and t.lower() not in keys:
        return False
    if t in RAMP_DIR and RAMP_DIR[t] != d:
        return False
    return True


def move(rows: list[str], x: int, y: int, keys: str, d: str) -> Optional[tuple[int, int, str, bool]]:
    """Exact mirror of viewer/rules.js HopRules.move."""
    cur = tile(rows, x, y)
    if cur in RAMP_DIR and RAMP_DIR[cur] != d:
        return None
    dx, dy = DIRS[d]
    nx, ny = x + dx, y + dy
    if not can_enter(rows, nx, ny, d, keys):
        return None
    while True:
        t = tile(rows, nx, ny)
        if t in "rgb" and t not in keys:
            keys = "".join(sorted(keys + t))
        if t == "K":
            return (nx, ny, keys, True)
        if t != "~":
            return (nx, ny, keys, False)
        if not can_enter(rows, nx + dx, ny + dy, d, keys):
            return (nx, ny, keys, False)
        nx += dx
        ny += dy


def find_all(rows: list[str], ch: str) -> list[tuple[int, int]]:
    return [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == ch]


def solve_bfs(rows: list[str]) -> Optional[dict]:
    starts = find_all(rows, "S")
    goals = find_all(rows, "K")
    if len(starts) != 1 or len(goals) != 1:
        return None
    sx, sy = starts[0]
    q: deque[tuple[int, int, str, str]] = deque([(sx, sy, "", "")])
    visited = {(sx, sy, "")}
    explored = 0
    while q:
        x, y, keys, path = q.popleft()
        explored += 1
        for d in ("U", "R", "D", "L"):
            res = move(rows, x, y, keys, d)
            if res is None:
                continue
            nx, ny, nkeys, is_goal = res
            if is_goal:
                sol = path + d
                return {
                    "min_moves": len(sol),
                    "solution": sol,
                    "states": explored,
                }
            st = (nx, ny, nkeys)
            if st not in visited:
                visited.add(st)
                q.append((nx, ny, nkeys, path + d))
    return None


def detect_mechanics(rows: list[str]) -> str:
    joined = "".join(rows)
    mechs = []
    if "~" in joined:
        mechs.append("wet")
    if any(c in joined for c in "^>v<"):
        mechs.append("ramp")
    if any(c in joined for c in "rgbRGB"):
        mechs.append("key")
    return "+".join(mechs) if mechs else "basic"


def load_csv_map(path: Path, key_col: str) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return {row[key_col]: row for row in csv.DictReader(f)}


def main() -> None:
    sheet_by_file = load_csv_map(SHEET_PATH, "file")
    sheet_by_id = {r["level_id"]: r for r in sheet_by_file.values()}
    report_by_id = load_csv_map(PACK_REPORT_PATH, "level_id") if PACK_REPORT_PATH.exists() else {}
    report_by_file = {r["file"]: r for r in report_by_id.values() if "file" in r}

    seen_grids: set[str] = set()
    entries: dict[str, dict] = {}
    entries_by_file: dict[str, dict] = {}
    skipped: list[tuple[str, str]] = []

    for lvl_path in sorted(LEVELS_DIR.glob("*.lvl")):
        fname = lvl_path.name
        raw = lvl_path.read_text(encoding="utf-8")
        try:
            head, rows = parse_level(raw)
        except ValueError as err:
            skipped.append((fname, str(err)))
            continue

        grid_key = "\n".join(rows)
        if grid_key in seen_grids:
            skipped.append((fname, "E_DUPLICATE"))
            continue
        seen_grids.add(grid_key)

        starts = find_all(rows, "S")
        goals = find_all(rows, "K")
        if len(starts) != 1:
            skipped.append((fname, f"E_START ({len(starts)})"))
            continue
        if len(goals) != 1:
            skipped.append((fname, f"E_GOAL ({len(goals)})"))
            continue

        joined = "".join(rows)
        missing_keys = [c for c in "rgb" if c.upper() in joined and c not in joined]
        if missing_keys:
            skipped.append((fname, f"E_NOKEY ({','.join(missing_keys)})"))
            continue

        sol_info = solve_bfs(rows)
        if sol_info is None:
            skipped.append((fname, "E_UNSOLVABLE"))
            continue

        sheet_row = sheet_by_file.get(fname)
        report_row = report_by_file.get(fname) or report_by_id.get(head["id"])

        par = sol_info["min_moves"]
        if report_row and report_row.get("min_moves"):
            try:
                par = int(report_row["min_moves"])
            except ValueError:
                pass

        level_id = (sheet_row["level_id"] if sheet_row else fname.removesuffix(".lvl"))
        title = (sheet_row["title"] if sheet_row else head["title"])
        mechanics = (sheet_row["mechanics"] if sheet_row else detect_mechanics(rows))
        designer_par = int(sheet_row["designer_par"]) if (sheet_row and sheet_row.get("designer_par")) else par
        old_order = int(sheet_row["order"]) if (sheet_row and sheet_row.get("order")) else 999

        keys_count = sum(1 for c in "rgb" if c in joined and c.upper() in joined)
        mech_count = 0 if mechanics == "basic" else len(mechanics.split("+"))
        difficulty_score = round(
            par * 1.0 + keys_count * 2.5 + mech_count * 1.2 + sol_info["states"] / 40.0,
            2,
        )

        # Normalize raw text to LF without BOM so HopRules.parseLevel handles it cleanly.
        clean_raw = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"

        item = {
            "id": level_id,
            "file": fname,
            "title": title,
            "author": head["author"],
            "mechanics": mechanics,
            "par": par,
            "designerPar": designer_par,
            "oldOrder": old_order,
            "difficultyScore": difficulty_score,
            "solution": sol_info["solution"],
            "width": len(rows[0]),
            "height": len(rows),
            "inSheet": sheet_row is not None,
            "raw": clean_raw,
        }
        entries[level_id] = item
        entries_by_file[fname] = item

    ordered: list[dict] = []
    source_desc = ""

    if PACK_ORDER_PATH.exists():
        source_desc = f"ordered by {PACK_ORDER_PATH.relative_to(ROOT)}"
        with PACK_ORDER_PATH.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                lid = row.get("level_id", "").strip()
                item = entries.get(lid) or entries_by_file.get(f"{lid}.lvl")
                if item:
                    ordered.append(item)
    else:
        source_desc = "ordered by computed difficulty (report/pack_order.csv not found)"
        sheet_items = [item for item in entries.values() if item["inSheet"]]
        skipped_extra = [item["file"] for item in entries.values() if not item["inSheet"]]
        for fn in skipped_extra:
            skipped.append((fn, "W_NOT_IN_SHEET (excluded from pack)"))
        # Gentle progression: basic/single-mechanic short levels first, then ramp up.
        def sort_key(item: dict) -> tuple:
            m = item["mechanics"]
            tier = 0 if m == "basic" else (1 if "+" not in m else (2 if len(m.split("+")) == 2 else 3))
            # Keep CH-001 first as the tutorial level, and ensure first 3 are <= 10 moves.
            intro = 0 if item["id"] == "CH-001" else (1 if item["par"] <= 10 and tier <= 1 else 2)
            return (intro, tier, item["difficultyScore"], item["par"], item["oldOrder"])

        ordered = sorted(sheet_items, key=sort_key)

    # Strip helper field `inSheet` from bundled output.
    public_levels = []
    for idx, item in enumerate(ordered, start=1):
        public_levels.append({
            "order": idx,
            "id": item["id"],
            "file": item["file"],
            "title": item["title"],
            "author": item["author"],
            "mechanics": item["mechanics"],
            "par": item["par"],
            "designerPar": item["designerPar"],
            "difficultyScore": item["difficultyScore"],
            "solution": item["solution"],
            "width": item["width"],
            "height": item["height"],
            "raw": item["raw"],
        })

    js = (
        "/* Auto-generated by scripts/bundle_levels.py — do not edit by hand.\n"
        f" * {len(public_levels)} loadable, solvable levels ({source_desc}).\n"
        " */\n"
        "window.CHHAT_LEVELS = "
        + json.dumps(public_levels, ensure_ascii=False, indent=2)
        + ";\n"
    )
    OUT_PATH.write_text(js, encoding="utf-8")

    print(f"Wrote {len(public_levels)} levels to {OUT_PATH.relative_to(ROOT)} ({source_desc}).")
    if skipped:
        print(f"Skipped {len(skipped)} file(s):")
        for fn, reason in skipped:
            print(f"  - {fn}: {reason}")
    print("First 5 levels:")
    for lv in public_levels[:5]:
        print(f"  {lv['order']:2d}. {lv['id']} — {lv['title']} (par {lv['par']}, {lv['mechanics']})")


if __name__ == "__main__":
    main()
