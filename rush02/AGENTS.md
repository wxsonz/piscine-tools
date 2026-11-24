# rush02: rules for every agent

A tool for the evaluator of the C Piscine rush02 (a number as an argument,
written in letters from a dictionary). It builds and judges a team's turn-in
and names the approach of each part of their code. Like rush01, part by part.

## Code design
The root `AGENTS.md` (Code Book, `check/`). Check command:
`python3 rush02/tests/run.py` (`--quick`, `--no-browser`); one folder:
`python3 rush02/tests/run.py <folder>`. Data between folders: `tool/SHAPES.md`.
Differences from the book: as rush01 (`rush01/decisions/003`), and
`decisions/`.

## Project rules (they win over the book)
1. **The subject is provisional** (`decisions/001`): this batch's PDF has not
   been seen. Everything it says is in `tool/subject.txt` and `tool/numbers.dict`;
   the pages and the terminal say so. No eval sheet has been seen either: a
   "STOP" is the subject's own "score of 0", never the sheet's.
2. **Truth first** (root rule 1). What the subject doesn't settle is run and
   shown as `info`, never pass or fail.
3. Contract first (PLAN-5): change `tool/SHAPES.md` or a `CONTRACT.md` before
   the code.
4. C in `tests/corpus/` imitates student code: it follows the 42 Norm, not the
   book.
5. Never commit `repo/`, `reports/` or a PDF.
