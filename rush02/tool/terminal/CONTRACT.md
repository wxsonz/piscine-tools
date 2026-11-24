# CONTRACT: rush02/tool/terminal/

## Job
Print to the terminal.

Kind: shell

## Owns
`rush02/tool/terminal/*.py`, `rush02/tests/terminal/`.

## Publishes
- `terminal_report(report)`, `terminal_explain(report)` (SHAPES report).
- `terminal_say(number, text)`: what `rush02 say` answers.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When the subject is provisional, then the first line says so.
- **B2** When a number can't be said, then it says Dict Error is right.

## Rules here
Only prints.

## Done when
`python3 rush02/tests/run.py` passes.
