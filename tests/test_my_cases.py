"""My own tests. Grid positions are (x, y), starting at (0, 0) in the top-left corner."""
import os
import unittest

from hoptool.moves import move
from hoptool.parser import load_level, parse_text
from hoptool.solver import solve
from hoptool.validate import check_pack

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def level(*grid):
    return parse_text("id: T\ntitle: t\nauthor: me\ngrid:\n" + "\n".join(grid) + "\nend\n")


class MyCases(unittest.TestCase):
    def test_slide_stops_before_ramp_pointing_the_other_way(self):
        # S is at (1,1). Moving R slides over (2,1), (3,1), (4,1). The next tile is "<",
        # which cannot be entered moving R, so we stop on the last wet tile (4,1).
        lv = level("########", "#S~~~<.#", "#......#", "#.....K#", "########")
        self.assertEqual(move(lv, 1, 1, frozenset(), "R")[:2], (4, 1))

    def test_slide_crosses_open_gate(self):
        # With key r the gate at (4,1) is like roof. The slide goes (2,1), (3,1) and
        # enters the gate. The gate is not wet, so the slide stops there.
        lv = level("########", "#S~~R~.#", "#r.....#", "#.....K#", "########")
        self.assertEqual(move(lv, 1, 1, frozenset("r"), "R")[:2], (4, 1))

    def test_two_keys_needed(self):
        # One corridor: S at x=1, key r at 2, roof at 3, gate R at 4, key g at 5,
        # gate G at 6, kite at 7. No other route, so 7 - 1 = 6 moves.
        lv = level("##########", "#Sr.RgGK.#", "##########", "##########", "##########")
        self.assertEqual(solve(lv).moves, 6)

    def test_ramp_makes_path_longer(self):
        # S (1,1) and K (3,1) are 2 apart, but "<" at (2,1) cannot be entered moving R.
        # Go D, R, R, U instead: 4 moves.
        lv = level("#####", "#S<K#", "#...#", "#...#", "#####")
        self.assertEqual(solve(lv).moves, 4)

    def test_par_that_is_too_high_is_reported(self):
        # CH-006 has par 17 in the sheet. The solver finds 13, so it must warn.
        rows = check_pack(os.path.join(ROOT, "levels"), os.path.join(ROOT, "designer_sheet.csv"))
        row = next(r for r in rows if r.file == "CH-006.lvl")
        self.assertIn("W_PAR_HIGH", row.codes.split(";"))

    def test_real_level_ch001(self):
        # S is at (1,6) and K at (3,2): at least 2 right + 4 up = 6 moves.
        # R, R, U, U, U, U only crosses roof tiles, so 6 is reachable.
        lv = load_level(os.path.join(ROOT, "levels", "CH-001.lvl"))
        self.assertEqual(solve(lv).moves, 6)


if __name__ == "__main__":
    unittest.main()
