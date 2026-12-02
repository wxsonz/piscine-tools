# rush
Tools that evaluate C Piscine rush projects: build, judge, explain the code.

Run: `./rush00/tool/rush00 serve --open` (6969), `./rush01/tool/rush01 serve
--open` (4243),
`./rush02/tool/rush02 serve --open` (4244, provisional subject)
Check everything: `python3 check/run.py` (`--rules`, `--quick`, `--flags`; `--no-teams` skips the
rush00 team checks, which need the local, ignored `rush00/repo`: CI uses `--quick --no-teams`)

Rules before each commit (optional, once per clone):
`git config core.hooksPath .githooks`

Layout:
- `check/`: check the repo against the Code Book
- `creader/`: read Norm-style C; `cteam/`: a whole team's; `cview/`: draw it; `ctrace/`: trace it (gdb)
- `gitclone/`: get a team from a git URL; `turnin/`: build and check it
- `teamweb/`: the dashboard and team pages of rush01 and rush02
- `look/`: fonts and style sheets every tool shares
- `rush00/`, `rush01/`, `rush02/`: one tool per rush: `tool/`, `tests/`
- `tests/`: the tests of the root folders

Rules: `AGENTS.md`. Why things are the way they are: `decisions/`.

License: [MIT](LICENSE). The fonts in `look/fonts/` keep their own licenses:
Inter, JetBrains Mono, Instrument Serif and Patrick Hand under the SIL Open
Font License 1.1, Permanent Marker under the Apache License 2.0.
