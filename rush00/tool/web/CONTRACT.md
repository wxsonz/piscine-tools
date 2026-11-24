# CONTRACT: rush00/tool/web/

## Job
Serve the dashboard and the visualizer on localhost.

Kind: shell

## Owns
`rush00/tool/web/*.py`, `rush00/tool/web/www/`, `rush00/tests/web/`.

## Publishes
- `web_serve(app, port, open_browser)`: blocks; 127.0.0.1 only. `app` comes
  from the wiring file: `repo_dir_abs`, `report_dir_abs`, `subject_path_abs`,
  `tool_dir_abs`, `root_dir_abs`, `load_subject`, `evaluate`, `write_index`,
  `trace`.
- `WebApp(app, port)`, `web_handler(app)`: the same without blocking (tests).

## Uses
- `creader/`: `creader_parse_file`
- `gitclone/`: `gitclone_fetch`, `gitclone_is_url`, `gitclone_name`
- `judge/`: `Team`
- `subject/`: `subject_render`
- `teams/`: `RUSH_FILE`, `teams_find_ex_dir`, `teams_load_meta`, `teams_save_meta`
- `look/` by symlinks in `www/`

## Behaviours (one test each)
- **B1** When a team page loads, then it has no JS error (browser part of tests/run.py).
- **B2** When a team name has a path in it, then it is refused.

## Rules here
No CDN.

## Done when
`python3 rush00/tests/run.py` passes.
