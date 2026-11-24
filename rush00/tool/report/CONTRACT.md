# CONTRACT: rush00/tool/report/

## Job
Write the HTML report of a team, and the index of all teams.

Kind: core

## Owns
`rush00/tool/report/*.py`, `rush00/tests/report/`.

## Publishes
- `report_html(team, made_at) -> str`
- `report_index_html(summaries, subject) -> str`

## Uses
- `creader/`: `creader_build_graph`, `creader_walk`
- `cview/`: the fragments and the page
- `judge/`: `PROBE`, `judge_crash_text`, `judge_file_id`, `judge_rows`
- `subject/`: `subject_render`

## Behaviours (one test each)
- **B1** When there are no teams, then the index still opens and says so.

## Rules here
Text in, text out.

## Done when
`python3 rush00/tests/run.py` passes.
