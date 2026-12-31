"""Task 2: Level Checker with a Puzzle Solver (the START-HERE steps)."""
import glob

from hoptool.parser import load_level
from hoptool.solver import solve


def read_grid(path):
    """Grid lines between "grid:" and "end"."""
    with open(path, encoding="utf-8-sig") as fh:      # utf-8-sig removes a BOM
        lines = fh.read().splitlines()                # handles LF and CRLF
    start = lines.index("grid:")
    end = lines.index("end", start)
    return [line.rstrip(" ") for line in lines[start + 1:end]]


print("Grid of CH-001:")
print("\n".join(read_grid("levels/CH-001.lvl")))

print("\nWrong levels:")
for path in sorted(glob.glob("levels/*.lvl")):
    grid = read_grid(path)
    text = "".join(grid)
    problems = []
    if text.count("S") != 1:
        problems.append("%d start tiles" % text.count("S"))
    if text.count("K") != 1:
        problems.append("%d kites" % text.count("K"))
    if len({len(line) for line in grid}) != 1:
        problems.append("lines have different lengths")
    if problems:
        print(" ", path, "-", ", ".join(problems))

print("\nShortest ways:")
for path in ["levels/CH-001.lvl"] + sorted(glob.glob("my_levels/*.lvl")):
    solution = solve(load_level(path))
    answer = "not possible" if solution is None else "%d moves (%s)" % (solution.moves, solution.path)
    print(" ", path, "-", answer)
