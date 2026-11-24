# CONTRACT: rush02/tool/crosscheck/

## Job
Compare what the code reads as with what the runs did.

Kind: core

## Owns
`rush02/tool/crosscheck/*.py`, `rush02/tests/crosscheck/`.

## Publishes
- `crosscheck_notes(judge, detect) -> [text]`.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When the code reads as an integer but the huge numbers pass, then there is a note.
- **B2** When the words read as in the code but an edited numbers.dict is followed, then there is a note.
- **B3** When they agree, or a part is unrecognized, then there is none.

## Rules here
Questions to ask, never verdicts.

## Done when
`python3 rush02/tests/run.py` passes.
