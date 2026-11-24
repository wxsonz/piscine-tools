# rush: rules for every agent

Tools for the evaluator of the C Piscine rushes: each builds a team's turn-in,
judges it and explains the code. One folder per rush, shared jobs at the root.

## Code design
Follow the Code Book: `~/_research/software/me/code-book.md` (read it first,
then the chapters it names; cite rule IDs in plans and reports). Kind: **none**
(Python tools with plain JS/CSS pages).
Check command: `python3 check/run.py`. Only the book's rules, in a second:
`python3 check/run.py --rules`. Nothing is done or committed while it fails.
Differences from the book: one decision file each, in `decisions/` and
`rush01/decisions/`.

The rules are enforced by `check/` (PROOF-4): folder names, contracts and what
they publish, imports between folders, no printing / clock / files in the
core, no mutable globals, headers, ternaries, line length, Python 3.10, JS
style, what git holds, a test per behaviour. Breaking one on purpose needs a
decision file, never a looser rule (PROOF-6).

Every `CONTRACT.md` says the folder's **Kind** (SHAPE-5):
- `core`: values in, values out. No files, processes, clock, environment.
- `edge`: may touch files and run processes. Never prints, exits or reads the
  clock.
- `shell`: talks to the user.

## Project rules (they win over the book)
1. **Truth first.** A label, colour or picture says what the code really does.
   When a check can't tell, it says so. Never a guess shown as a fact.
2. **Stdlib only**: Python 3.10 (the 42 iMac), plain JS/CSS. No pip, no npm,
   no frameworks, no CDN.
3. **Team code is untrusted**: built and run in a temp dir, always with a
   timeout and an output cap.
4. **Never commit** `repo/`, `reports/` or a subject PDF. Commit when the user
   says so.
