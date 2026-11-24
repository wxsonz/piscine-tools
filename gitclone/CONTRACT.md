# CONTRACT: gitclone/

## Job
Get a team from a git URL.

Kind: edge

## Owns
`gitclone/*.py`, `tests/gitclone/`.

## Publishes
- `gitclone_is_url(text) -> bool`
- `gitclone_name(url) -> str`: the team name a URL stands for.
- `gitclone_fetch(repo_dir_abs, url, name) -> str`: clone, or pull what is
  there; an error text, `""` when it worked.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When the text is a path, then it is not a URL; vogsphere, ssh and https are.
- **B2** When a URL ends in `.git` or `/`, then the name has neither.
- **B3** When the repo is new, then it is cloned; when it exists, it is pulled.
- **B4** When git fails, then the error text says so and nothing is raised.

## Rules here
Never asks for a password (`GIT_TERMINAL_PROMPT=0`), always a timeout.

## Done when
`python3 check/run.py` passes.
