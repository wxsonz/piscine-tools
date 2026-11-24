# CONTRACT: creader/

## Job
Read Norm-style C source into functions, calls and control flow.

Kind: edge

## Owns
`creader/*.py`, `tests/creader/`.

## Publishes
- `creader_parse_file(path) -> Parsed`: one file; `Parsed.funcs` are `Func`.
- `Parsed(path, src)`, `Func`: names, params, lines, calls, outline, authors.
- `creader_walk(outline)`: every node of a control-flow outline.
- `creader_build_graph(parsed, externals=("write",)) -> nodes, edges, ambiguous`.
- `creader_attach_authors(parsed, team_root) -> Counter | None`: git authors.
- `CTRL`, `TYPES`, `C_KEYWORDS`: C word sets; `IDENT`: regex.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a file defines functions, then each has its name, params, lines and calls.
- **B2** When C sits in a comment or a string, then it is not a call.
- **B3** When a name is defined in two files, then the call is ambiguous and the graph links to all of them.
- **B4** When the folder is not a git repo, then the authors are `None`.

## Rules here
Not a C compiler: Norm C only. Its known gaps are worked around in
`rush01/tool/detect/` (rush01/PLAN.md §7.1).

## Done when
`python3 check/run.py` passes.
