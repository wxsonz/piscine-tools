# CONTRACT: rush01/tool/subject/

## Job
Read subject.txt.

Kind: edge

## Owns
`rush01/tool/subject/*.py`, `rush01/tests/subject/`, `rush01/tool/subject.txt`.

## Publishes
- `subject_read(path) -> subject` (SHAPES).

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a key is missing, then it has its default.
- **B2** When a line has a `#`, then the rest is a comment.

## Rules here
Nothing special.

## Done when
`python3 rush01/tests/run.py` passes.
