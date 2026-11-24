# CONTRACT: rush00/tool/subject/

## Job
Know the subject of the day: its settings, patterns and examples.

Kind: edge

## Owns
`rush00/tool/subject/*.py`, `rush00/tests/subject/`, `rush00/tool/subject.txt`.

## Publishes
- `Subject.load(path) -> Subject`: `cfg`, `rushes`, `derived`, `notes`, `loaded`;
  `expected_for(n)`, `assigned_rush(leader)`.
- `subject_render(pattern, x, y) -> str`: what rush(x, y) must print.
- `subject_derive_pattern(samples) -> pattern, conflicts`.
- `subject_shape_ok(x, y, rows) -> bool`.
- `subject_from_pdf(path, made_at, label) -> str`: subject.txt text; raises
  ValueError with a readable reason.
- `subject_save(path, text, stamp) -> str | None`: keeps the old one as `.bak`.
- `SUBJECT_TEMPLATE`: the blank subject.txt.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When x or y is 0 or less, then nothing is drawn.
- **B2** When x is 1, then the left column is drawn; when y is 1, the top row.
- **B3** When there is no subject.txt, then `loaded` is false and nothing is expected.
- **B4** When examples give a full pattern, then the pattern draws them back.

## Rules here
The time comes in as text (CODE-5).

## Done when
`python3 rush00/tests/run.py` passes.
