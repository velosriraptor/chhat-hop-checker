# Notes

## Starter bugs and fixes

1. **BOM not removed** (CH-003 failed): read with `utf-8-sig`.
2. **Line endings:** `parse_text` split only on `\n`, leaving `\r` in CRLF text. It now splits on CRLF, LF or CR.
3. **Last grid row dropped:** the slice ended at `end_index - 1`; now `end_index`.
4. **Tabs** were reported as unknown glyphs: `E_TAB` is now checked first.
5. **Empty grid** would crash: it now gives `E_SIZE`.
6. **Up and down swapped:** row 0 is the top, so up is `(0, -1)`.

Missing features added: ramps (M3, M4), sliding (M5), solver, remaining checks, `order` command.

## Difficulty formula

`score = min_moves + 4*keys + 2*slides + 2*ramps + states_explored/20`

Length is the base. Keys force detours and planning, so they weigh most. Slides and ramps make moves harder to predict. States explored shows how much there is to explore. The weights are my judgement and are not yet tested with players.

## Fix first

1. **CH-038** (finale): in the sheet but the file is missing. Restore it.
2. **CH-017**: cannot be finished. Check the red gates; turning the one at column 6, row 3 into roof gives a 17-move solution.
3. **CH-033**: cannot be finished. Ramps were flipped; changing the `<` at column 9, row 4 to `>` gives 7 moves (par is 14, so review the layout).
4. **CH-014**: does not load. Replace the `o` at column 5, row 3 with a valid tile.
5. **CH-035**: does not load. Replace the tab at column 10, row 5 with a valid tile.

Also broken: CH-019 (uneven rows), CH-022 (start tile), CH-026 (kite), CH-028 (copy of CH-009), CH-030 (gate without key), CH-037 (too wide). `CH-024.lvl` has id CH-042, and `CH-021_old.lvl` should be removed. See the report for par warnings.

Grid rows and columns are counted from 1.
