# CONTRACT: rush00/tool/terminal/

## Job
Print to the terminal.

Kind: shell

## Owns
`rush00/tool/terminal/*.py`, `rush00/tests/terminal/`.

## Publishes
- `terminal_color(code, text)`, `BAD`, `CYAN`, `DIM`, `WARN`: colours, on a TTY only.
- `terminal_subject(subject)`, `terminal_team(team, report_path)`.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When stdout is not a terminal, then no colour codes are printed.

## Rules here
Only prints.

## Done when
`python3 rush00/tests/run.py` passes.
