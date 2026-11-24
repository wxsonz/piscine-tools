# CONTRACT: rush00/tool/teams/

## Job
Know the team folders: where the turn-in is, who leads it.

Kind: edge

## Owns
`rush00/tool/teams/*.py`, `rush00/tests/teams/`, `repo/teams.txt`.

## Publishes
- `teams_find_ex_dir(team, want) -> path | None`.
- `teams_load_meta(repo_dir_abs) -> {team: {"leader", "rush"}}`.
- `teams_save_meta(repo_dir_abs, name, leader, rush)`; an empty value clears it.
- `RUSH_FILE`: regex of `rushNN.c`.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When a folder holds rushNN.c, then its turn-in is found; none → None.
- **B2** When a leader or rush is saved, then loading gives it back; empty clears it.

## Rules here
The only writer of teams.txt (FLOW-1).

## Done when
`python3 rush00/tests/run.py` passes.
