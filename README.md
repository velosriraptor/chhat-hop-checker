# Task 2: Level Checker with a Puzzle Solver

A checker and solver for the Chhat Hop level pack (all data is fictional). Python 3.10+, no extra packages.

```
python task2.py                                   # basic steps; output in task2_output.txt
python -m unittest discover -s tests -v           # tests
python -m hoptool check levels --sheet designer_sheet.csv --out report
python -m hoptool order report/pack_report.csv
python -m hoptool solve levels/CH-005.lvl
```

My three levels are in `my_levels/`; MY-3 cannot be solved. Notes on bugs and level problems are in `NOTES.md`.

## How the search works

The solver uses breadth-first search. It starts at S and tries every move: up, right, down and left. It first looks at all states reachable in 1 move, then in 2 moves, and so on, using a queue. A state is the position plus the keys held, because the same tile is different once you have a key. States already seen are skipped, so the search never loops. Since every move costs 1, the first time the kite is reached is by a shortest way. If the queue becomes empty first, the kite cannot be reached.

## How to play

Open `viewer/index.html` by double-clicking it in your file explorer — no server, no build step, and no internet connection needed.

- **Goal:** Hop the child across monsoon rooftops to reach the swaying **kite**.
- **Controls:**
  - **Move:** Arrow keys, **WASD**, swipe on the board, tap an adjacent tile, or use the on-screen D-pad.
  - **Undo:** `Z` or the **Undo** button.
  - **Restart:** `R`, `Backspace`, or the **Restart** button.
  - **Hint:** `H` or the **Hint** button (highlights the next optimal move).
  - **Pause:** `Esc`, `P`, or the pause button.
- **Rooftop rules:**
  - **Walls / water tanks / planters** block you. Blocked moves shake and do not count.
  - **Wet puddles** make you slide in the same direction until you reach dry roof or the kite, or the next tile is blocked (a wall, a closed gate, or a ramp facing another way). The whole slide counts as **one move**.
  - **One-way ramps** can only be entered and exited in the direction of their arrows.
  - **Keys & gates** match by both **colour and shape**: Red **diamond (◆)**, Green **circle (●)**, Blue **triangle (▲)**. Keys are never used up.
- **Scoring & progress:** Earn **3 stars** at or under par, **2 stars** within 3 extra moves, or **1 star** otherwise. Progress, audio mute states, and **Reduced Motion** are saved automatically in `localStorage`.
- **Sound:** Click or press any key to start the synthesized monsoon rain, gentle tune, and sound effects. Toggle **Music & Rain** and **Effects** separately from the Title, Game, or Pause screen.
- **Custom levels & path replay:** Open **Load / Replay** from the Title, Level Select, or Pause screen to load any `.lvl` file (or paste level text) and replay a move string such as `RRDL`.
