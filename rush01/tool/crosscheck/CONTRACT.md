# CONTRACT: rush01/tool/crosscheck/

## Job
Compare the measured time with the solving tier that was read.

Kind: core

## Owns
`rush01/tool/crosscheck/*.py`, `rush01/tests/crosscheck/`.

## Publishes
- `crosscheck_notes(judge, detect) -> [text]` (SHAPES judge, detect result).

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a tier 2+ solver is slow on slow4, then there is a note.
- **B2** When brute force is fast on slow4, then there is a note.
- **B3** When a time or a tier is missing, then there is none.

## Rules here
Questions to ask, never verdicts (AGENTS.md rule 1).

## Done when
`python3 rush01/tests/run.py` passes.
