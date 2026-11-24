# CONTRACT: tests/corpus/

## Job
Provide fake rush02 teams with known approaches and known bugs.

## Owns
`tests/corpus/` (`parts/`, `expect/`, `gen.py`) and what `gen.py` writes into
`rush02/repo/`.

## Publishes
- `parts/`: one C file per approach of each part; `gen.py` puts five together
  into a team, and edits a copy for the bugs. Committed: code we wrote.
- `expect/<team>.txt`: the expected labels (SHAPES).
- `python3 rush02/tests/corpus/gen.py [--out DIR]` (default `rush02/repo/`),
  each team its own git repo with two authors.

## Uses
Nothing.

## Behaviours (checked by `tests/run.py corpus`)
- **B1** Every team but `d1` builds with the subject's make commands.
- **B2** Each `c*` team has exactly the approaches its name list says.
- **B3** Each `b*` team shows its one bug: the groups, and the diagnosis when
  there is one.

## Rules here
C follows the 42 Norm. Names are short and neutral, so rules can't lean on
them.
