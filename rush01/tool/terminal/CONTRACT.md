# CONTRACT: rush01/tool/terminal/

## Job
Print to the terminal.

Kind: shell

## Owns
`rush01/tool/terminal/*.py`, `rush01/tests/terminal/`.

## Publishes
- `terminal_report(report)`, `terminal_explain(report)` (SHAPES report).
- `terminal_solution(result)`: what `puzzle_solve` returned.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a report has a stop, then it is printed first.
- **B2** When there is no solution, then it says a correct program prints Error.

## Rules here
Only prints.

## Done when
`python3 rush01/tests/run.py` passes.
