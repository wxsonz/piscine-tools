# CONTRACT: rush02/tool/judge/

## Job
Build a team with its Makefile and judge it against the bank.

Kind: edge

## Owns
`rush02/tool/judge/*.py`, `rush02/tests/judge/`, its work dirs.

## Publishes
- `judge_team(team_dir, subject, bank, reference, work_dir) -> judge result`
  (SHAPES); `reference`: `{"text", "entries"}`. Never raises for a team's fault.

## Uses
- `spell/`: `spell_diagnose`
- `turnin/`: building, running, the checks

## Behaviours (one test each)
- **B1** When a team is right, then every run passes and nothing stops it.
- **B2** When there is no Makefile, no ex00/ or it does not build, then that is a stop, and the rest is still filled.
- **B3** When the words are right but the spacing is not, then the reason says which spacing.
- **B4** When a run edits numbers.dict, then the team's program sees the edit, in a copy.
- **B5** When no numbers.dict is turned in, then the reference is used and a note says so.
- **B6** When `Error` is printed for a dictionary error (or the other way), then the reason says so; on stderr it is a note.
- **B7** When the subject is silent, then the run is `info`, whatever is printed.
- **B8** When memory is read out of bounds or leaked, then there is a finding with the case id.
- **B9** When a malloc result is not checked, then making it fail shows it.
- **B10** When make makes the binary again for nothing, or fclean leaves files, then `make` says so.
- **B11** When an answer is right but for `-`, `,`, `and`, then it passes with a note.
- **B12** When `-` reads numbers from standard input, then the bonus is seen; counted only when the mandatory part passes.

## Rules here
The team folder is only read. Every process: timeout, cap, a copy.

## Done when
`python3 rush02/tests/run.py` passes.
