# CONTRACT: rush02/tool/subject/

## Job
Read subject.txt.

Kind: edge

## Owns
`rush02/tool/subject/*.py`, `rush02/tests/subject/`, `rush02/tool/subject.txt`.

## Publishes
- `subject_read(path) -> subject` (SHAPES).
- `subject_notice(subject) -> str`: the provisional line, `""` when it is not.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a key is missing, then it has its default.
- **B2** When a line has a `#`, then the rest is a comment.
- **B3** When the subject is provisional, then there is a notice; else none.

## Rules here
Nothing special.

## Done when
`python3 rush02/tests/run.py` passes.
