# Chhat Hop level format and rules (v2)

Kanchabaari Games (fictional) · owner: level design team · applies to every file in `levels/`

Chhat Hop is a grid puzzle. A child hops across monsoon rooftops to reach a kite stuck on a roof. One arrow-key press is one **move**. The par for a level is the smallest number of moves that reaches the kite.

---

## 1. File structure

```
; comment lines start with a semicolon
id: CH-007
title: One-Way Stairs
author: D1
grid:
##########
#S..>...K#
##########
end
```

- **Encoding:** UTF-8. A byte-order mark (BOM) at the very start of the file is allowed and must be ignored.
- **Line endings:** LF (`\n`) or CRLF (`\r\n`). Both are valid.
- **Header lines** (before `grid:`): blank lines, comment lines starting with `;`, or `key: value` lines. Keys are case-insensitive. `id`, `title` and `author` are required. Unknown keys are ignored.
- **Grid:** every line after `grid:` up to the line `end`. Spaces at the end of a grid line are ignored (some editors add them). Nothing else is ignored.
- `id` should equal the file name without `.lvl` (for example `CH-007.lvl` has `id: CH-007`).

## 2. Glyphs

| Glyph | Name | Rule |
| --- | --- | --- |
| `#` | wall / water tank | Blocked. |
| `.` | roof | Walkable. |
| `S` | start | Walkable. Exactly one per level. |
| `K` | kite | The goal. Exactly one per level. Reaching it ends the level at once. |
| `~` | wet roof | Walkable, but you slide (rule M5). |
| `r` `g` `b` | latch keys (red, green, blue) | Walkable. Stepping on one picks it up. Keys are never used up. |
| `R` `G` `B` | gates | Blocked unless you hold the key of the same colour. With the key, a gate is like roof. |
| `^` `>` `v` `<` | one-way ramps (up, right, down, left) | See rules M3 and M4. |

Anything outside the grid counts as a wall. Upper and lower case matter (`r` is a key, `R` is a gate).

## 3. Movement rules

A move is one of `U`, `R`, `D`, `L`. Row 0 is the **top** row, so `U` makes the row number smaller.

- **M1 — Blocked moves.** If the move is not allowed, nothing happens and it does **not** count as a move.
- **M2 — Entering a tile.** You can enter a tile unless it is a wall, outside the grid, or a gate whose key you do not hold.
- **M3 — Entering a ramp.** You can enter a ramp only while moving in the ramp's direction (`>` only while moving `R`, and so on).
- **M4 — Standing on a ramp.** While standing on a ramp, the only allowed move is in the ramp's direction.
- **M5 — Sliding.** When you enter a wet tile `~`, you keep going in the same direction, tile by tile, until either the next tile cannot be entered (rules M2 and M3; you stop on the last wet tile), or you enter a tile that is not wet (you stop there). The whole slide is **one** move.
- **M6 — Pick-ups and the kite.** When you enter a key tile, you take the key. When you enter the kite tile, the level ends at once, even in the middle of a slide.

## 4. Solving

- A state is `(x, y, keys held)`.
- `min_moves` is the length of a shortest move sequence from `S` to `K`.
- A level is **unsolvable** if no sequence reaches `K`.
- The solution string lists the moves, for example `RRDDLU`. When several shortest paths exist, any one is fine.

## 5. Checks for one file

Format errors stop the parsing of a file. Report only the **first** format error found, checked in this order:

| Order | Code | Meaning |
| --- | --- | --- |
| 1 | `E_HEADER` | Missing `id`/`title`/`author`, a header line that is not `key: value`, no `grid:` line, or no `end` line. |
| 2 | `E_TAB` | A tab character anywhere in the grid. |
| 3 | `E_GLYPH` | A character in the grid that is not in the table in section 2. |
| 4 | `E_RAGGED` | Grid lines have different lengths (after removing trailing spaces). |
| 5 | `E_SIZE` | Width outside 5–15 or height outside 5–12. |

If the file loads, run every content check and report **all** that apply:

| Code | Meaning |
| --- | --- |
| `E_START` | Not exactly one `S`. |
| `E_GOAL` | Not exactly one `K`. |
| `E_NOKEY` | There is a gate of some colour but no key of that colour anywhere in the level. |
| `E_UNSOLVABLE` | Exactly one `S` and one `K`, but the kite cannot be reached. |
| `W_SPARE_KEY` | There is a key of some colour but no gate of that colour. |

Solve every level that has exactly one `S` and one `K`, even if it has other errors, and report its `min_moves`.

## 6. Checks for the whole pack

Check files in sorted file-name order.

| Code | Meaning |
| --- | --- |
| `E_DUPLICATE` | The grid is identical to the grid of a file earlier in the order. Only the later file gets the code. |
| `E_MISSING_FILE` | A file listed in `designer_sheet.csv` does not exist. Add one report row for it. |
| `W_ID_MISMATCH` | The `id` header is not the file name without `.lvl`. |
| `W_NOT_IN_SHEET` | The file exists but is not listed in `designer_sheet.csv`. |
| `W_PAR_HIGH` | `designer_par` is higher than `min_moves`: a shorter route exists that the designer did not plan. |
| `W_PAR_LOW` | `designer_par` is lower than `min_moves`: the par cannot be reached. |

Par checks apply only to levels in the sheet that have **no** `E_` code.

**Status of a row:** `ERROR` if it has any `E_` code, `WARN` if it has only `W_` codes, `OK` if it has none. The order of codes inside the `codes` column does not matter.
