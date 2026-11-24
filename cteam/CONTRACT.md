# CONTRACT: cteam/

## Job
Read a team's C source into facts per function and per project.

Kind: edge

## Owns
`cteam/*.py`, `tests/cteam/`.

## Publishes
- `cteam_read(team_dir, ex_dir, with_folders) -> (team, problems)`. team:
  `files`, `funcs`, `globals`, `structs`, `defines`, `define_list`, `callees`,
  `ext`, `by_gid`, `by_name`, `parsed`. A func: `gid name file line lb rb
  nlines ctx nodes decls calls accs outline params`.
- `cteam_walk(nodes)`: every node of an outline. `cteam_line(ctx, line)`: one
  line of source, cut to `TEXT_CAP`. `cteam_int(text, defines)`: its value, or
  None. `IDENT`: regex.
- `cteam_ask(team) -> [{"kind", "file", "line", "text", "why"}]`: lines worth
  asking about (shifts, complex lines, recursion, unchecked malloc).

## Uses
- `creader/`: `CTRL`, `TYPES`, `Parsed`, `creader_build_graph`

## Behaviours (one test each)
- **B1** When a project has folders, then they are read only if asked.
- **B2** When a file is binary, unbalanced or points outside, then it is a
  problem, never read.
- **B3** When a file has globals, structs and defines, then they are listed.
- **B4** When a malloc result is never compared, then it is a line to ask about.

## Rules here
Reads only under the team folder; runs nothing. Moved out of rush01's detect/
at its second use, not the third (CODE-7): decisions/005.

## Done when
`python3 check/run.py` passes.
