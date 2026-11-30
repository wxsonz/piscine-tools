# CONTRACT: rush00/tool/judge/

## Job
Build and test one team's turn-in.

Kind: edge

## Owns
`rush00/tool/judge/*.py`, `rush00/tests/judge/`, its temp dirs.

## Publishes
- `Team(path, subject, leader, rush, norm)`: `evaluate()`, `verdict()`,
  `summary(made_at)`, `entry(file)`, `cleanup()`.
- `judge_crash_text(run)`, `judge_rows(text)`, `judge_file_id(name)`.
- `judge_helpers(ex_abs, cfiles)`: the `.c` files compiled next to a rush.
- `PROBE`: the size used to read a team's pattern.

## Uses
- `subject/`: `subject_render`, `subject_derive_pattern`, `subject_shape_ok`
- `teams/`: `RUSH_FILE`, `teams_find_ex_dir`
- `creader/`: `creader_parse_file`, `creader_attach_authors`
- `cview/`: `cview_esc` (check rows carry small HTML)

## Behaviours (one test each)
- **B1** When a team draws its rush, then it passes; a wrong one is caught (the corpus).
- **B2** When code loops forever, then it is stopped and the case fails.
- **B3** When the output differs, then the first difference is named.
- **B4** When a file has its own `main()` (e.g. `main_bonus.c`), then it is
  not a helper: it is another program, not code the rush calls.

## Rules here
Team code is untrusted: temp dir, timeout, output cap.

## Done when
`python3 rush00/tests/run.py` passes.
