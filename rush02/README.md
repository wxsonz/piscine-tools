# rush02
Evaluator tool for the C Piscine rush02 (a number in letters, from a
dictionary): builds and judges a team's turn-in and names the approach of each
part of their code (check, load, store, convert, print), with evidence.

**Provisional:** it follows the July 2026 subject; this batch's PDF has not
been seen (`decisions/001-provisional-subject.md`).

Run: `./rush02/tool/rush02 serve --open` (dashboard, port 4244) or
`./rush02/tool/rush02 <team dir | git URL>`.
Check everything: `python3 rush02/tests/run.py` (`--quick`, `--no-browser`).

Layout:
- `tool/rush02_wiring.py`: the wiring file + CLI (`tool/rush02` launches it)
- `tool/subject/`: read subject.txt; `tool/numbers.dict`: the reference
- `tool/spell/`: spell numbers, make the test bank, explain wrong answers
- `tool/judge/`: build a team with its Makefile and judge it against the bank
- `tool/detect/`: name the approach of each part
- `tool/crosscheck/`: what the code reads as, against what the runs did
- `tool/terminal/`, `tool/web/`: show it
- `tests/corpus/`: fake teams with known approaches and bugs

Needs python3 (3.10+), cc, make; optional norminette, valgrind, ASan, node +
chromium. Team code runs on your machine with timeouts, no sandbox.
