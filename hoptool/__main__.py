"""Command line entry point. 

  python -m hoptool check levels --sheet designer_sheet.csv --out report
  python -m hoptool solve levels/CH-005.lvl
  python -m hoptool order report/pack_report.csv --out report/pack_order.csv
"""
import argparse
import csv
import os
import sys

from .order import write_order
from .parser import load_level
from .solver import solve
from .validate import check_pack

REPORT_COLUMNS = ["file", "level_id", "title", "status", "codes", "min_moves", "solution",
                  "states_explored", "designer_par", "sheet_order"]


def cmd_check(args) -> int:
    rows = check_pack(args.levels, args.sheet)
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, "pack_report.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(REPORT_COLUMNS)
        for r in rows:
            w.writerow([r.file, r.level_id, r.title, r.status, r.codes,
                        "" if r.min_moves is None else r.min_moves, r.solution,
                        "" if r.states_explored is None else r.states_explored,
                        "" if r.designer_par is None else r.designer_par,
                        "" if r.sheet_order is None else r.sheet_order])
    counts = {s: sum(1 for r in rows if r.status == s) for s in ("OK", "WARN", "ERROR")}
    print("rows=%d ok=%d warn=%d error=%d -> %s" % (len(rows), counts["OK"], counts["WARN"],
                                                     counts["ERROR"], out_path))
    return 0


def cmd_solve(args) -> int:
    level = load_level(args.file)
    sol = solve(level)
    if sol is None:
        print("%s: no solution" % level.level_id)
        return 1
    print("%s: %d moves %s (states explored: %d)" % (level.level_id, sol.moves, sol.path,
                                                     sol.states_explored))
    return 0


def cmd_order(args) -> int:
    count = write_order(args.report, args.sheet, args.levels, args.out)
    print("ordered %d levels -> %s" % (count, args.out))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="hoptool", description="Chhat Hop level-pack checker")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check every .lvl file and write pack_report.csv")
    c.add_argument("levels")
    c.add_argument("--sheet", default="designer_sheet.csv")
    c.add_argument("--out", default="report")
    s = sub.add_parser("solve", help="print the shortest solution of one level")
    s.add_argument("file")
    o = sub.add_parser("order", help="propose a play order for the pack")
    o.add_argument("report")
    o.add_argument("--out", default=os.path.join("report", "pack_order.csv"))
    o.add_argument("--sheet", default="designer_sheet.csv")
    o.add_argument("--levels", default="levels")
    args = p.parse_args(argv)
    return {"check": cmd_check, "solve": cmd_solve, "order": cmd_order}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
