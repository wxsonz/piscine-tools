# CONTRACT: check/

## Job
Check the repo against the Code Book.

Kind: edge, except run.py

## Owns
`check/*.py`, `check/ratchet.txt`, `tests/check/`.

## Publishes
- `check_open_repo(root_abs) -> Repo`: folders, contracts, files git holds.
- `check_rules(repo) -> [text]`: every broken rule; `RULES` is the list.
- `check_flags(repo) -> [text]`: review flags, never failures (CODE-2).
- `Repo`: `root`, `folders`, `tracked`.
- `python3 check/run.py`: the one check command (PROOF-1).

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a folder has no contract, a pattern name or no Kind, then it is reported.
- **B2** When a folder imports what another does not publish, or its inside, then it is reported.
- **B3** When a core or edge folder prints, exits or reads the clock, then it is reported; a core folder also for files, processes and environment.
- **B4** When there is a `global`, a mutable global, a shared default or a hidden cache, then it is reported.
- **B5** When a file has no header, a nested ternary, or syntax Python 3.10 lacks, then it is reported.
- **B6** When a file gains a line over 100 columns, then it is reported; when it loses one, the ratchet must go down.
- **B7** When JS has K&R braces, space indentation or camelCase, or a page loads a remote file, then it is reported.
- **B8** When git holds gathered or generated files, then it is reported.
- **B9** When a behaviour of a contract has no test naming it, then it is reported.
- **B10** When this repo is checked, then no rule is broken.

## Rules here
A rule is added the second time it is broken (PROOF-4). Never loosen a rule
to pass; write a decision (SHAPE-8).

## Done when
`python3 check/run.py` passes.
