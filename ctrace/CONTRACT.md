# CONTRACT: ctrace/

## Job
Trace one call of a C function under gdb.

Kind: edge, except ctrace_gdb.py

## Owns
`ctrace/*.py`, `tests/ctrace/`, its temp dirs.

## Publishes
- `ctrace_run(ex_dir, sources, entry, args, ...) -> dict`: the timeline (steps,
  output, files, condition lines), or `{"error": text}`.

## Uses
- `creader/`: `creader_parse_file`, `creader_walk`

## Behaviours (one test each)
- **B1** When the code prints, then `output` is exactly what it prints.
- **B2** When the code does not compile, then `error` says why and nothing is raised.

## Rules here
`ctrace_gdb.py` is a script gdb runs: it lives on module state by nature, and
nothing imports it (decisions/002-gdb-script-state.md).

## Done when
`python3 check/run.py` passes.
