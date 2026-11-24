# CONTRACT: rush02/tool/detect/

## Job
Read a team's C source and name the approach of each part (check, load, store,
convert, print), with evidence.

Kind: edge

## Owns
`rush02/tool/detect/*.py`, `rush02/tests/detect/`.

## Publishes
- `detect_team(team_dir, ex_dir) -> detect result` (SHAPES). Never raises.
- `detect_catalog() -> [catalog entry]`.

## Uses
- `cteam/`: `cteam_read`, `cteam_ask`, `cteam_line`, `cteam_int`
- `creader/`: `creader_attach_authors`

## Behaviours (one test each)
- **B1** When a team uses an approach of the corpus, then it is named, with 2 to 5 lines of evidence.
- **B2** When functions have other names, then the verdict is the same.
- **B3** When the code is something else, then the part is `unrecognized`, with a place to look at.
- **B4** When the code can't be read, then `error` says why and every part is unrecognized.
- **B5** When a convert function calls itself, then that is said too, as a mix.
- **B6** When the integer is built from the argument, then the check is not called a digit check.
- **B7** When digits are put in front only inside one group, then it is not padding.
- **B8** When every catalog entry is listed, then it has a name, a text, questions and ratings (complexity, effectiveness, implementation).

## Rules here
Runs nothing. Structure (types, calls, loops), names never.

## Done when
`python3 rush02/tests/run.py` passes.
