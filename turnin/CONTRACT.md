# CONTRACT: turnin/

## Job
Build, run and check one C turn-in, whatever the project.

Kind: edge

## Owns
`turnin/*.py`, `tests/turnin/`, what it writes in the work dirs it is given.

## Publishes
- `turnin_run(cmd, cwd, timeout_ms, env, cap_bytes,
  stdin_abs) -> {"stdout", "stderr"
  (bytes), "exit", "signal", "timed_out", "over_cap", "time_ms", "error"}`;
  `turnin_run_many(jobs, worker)`: the same for many, 4 at a time.
- `turnin_find_ex_dir(team, want) -> (dir, no_ex_dir)`, `turnin_copy(team,
  work)`, `turnin_list_files(team, ex_dir, want, extra_names)`: None = `cc *.c`
  project, a list = Makefile project (those names are expected too).
- `turnin_build(ex, cmd_head, sources, binary) -> (built, log)`,
  `turnin_first_error(log)`.
- `turnin_make(ex, commands, binary, env) -> (built, log)`;
  `turnin_make_env(work, compile_flags, link_flags) -> (env, calls_log)`:
  the team's own Makefile with extra flags.
- `turnin_forbidden(copy, files, binary, allowed)`, `turnin_norm(ex, ex_dir,
  files, flags)`, `turnin_tools(cc)`.
- `turnin_sanitize(san_binary, ex, copy, cases, plain_binary)`,
  `turnin_sanitize_skipped(note)`, `SANITIZE_FLAGS`.
- `turnin_malloc_shim(work) -> (path, link_flag)`, `turnin_malloc_fail(binary,
  argv, ex)`, `turnin_malloc_skipped(note)`.

Result shapes: rush01/tool/SHAPES.md "judge result" (same names there).

## Uses
- `creader/`: `creader_parse_file`

## Behaviours (one test each)
- **B1** When a program loops, then it is killed at its timeout; its output is
  capped; its stdin is empty
  or the file it was given.
- **B2** When make works, then the binary is there; a handed-in binary is never
  run; a make that makes no binary is not built.
- **B3** When flags are given to `turnin_make_env`, then the team's Makefile
  builds with them, whichever of cc, gcc, clang it names.
- **B4** When a Makefile project has folders, then its sources are found, and
  what is not expected is flagged.
- **B5** When a malloc result is not checked, then making it fail shows a crash.
- **B6** When the code reads out of bounds, then the sanitizer finding has the
  case id.

## Rules here
Team code is untrusted: a copy in a work dir, a timeout, an output cap.
A missing tool is a note, never a failure.

## Done when
`python3 check/run.py` passes.
