# CONTRACT: teamweb/

## Job
Serve the dashboard, team and library pages of a rush tool on localhost.

Kind: shell

## Owns
`teamweb/*.py`, `teamweb/www/`, `tests/teamweb/`, `<reports>/.web_state.json`.

## Publishes
- `teamweb_serve(app, site, port, open_browser)`: blocks; 127.0.0.1 only.
  `app`: `{"repo_dir_abs", "report_dir_abs", "evaluate", "clone", "catalog"}`, and
  optionally `"notice"`: a line shown at the top of every page;
  `site`: `{"name", "parts", "www_dir_abs"}` (the tool's own pages win over
  the shared ones).
- The shared pages, loaded by the tool's `dash.html`, `team.html`,
  `library.html`: `page.js dash.js team.js library.js demo_play.js`, `team.css
  select.css game.css`.
- **TOOL**, the object the tool's `tool.js` defines before them: `title key
  rules{word long title group group_title test_word gate ok_text fail_text
  fail_key fail_state fail_note crash_word runs_note} group_title(group)
  parts part_label build_text allowed_text nothing_to_explain mistake_word
  show_word`; functions `run_output(run) run_why(run) can_show(run)
  show_mount(box, runs, report) show_run(view, id) timing_text(t)
  bonus_word(b) bonus_gate(judge) bonus_html(b)
  project_facts(judge) -> [{cls, text}]`; `demo`: `first compare_part
  left right sample sample_word done_word view_state() view_reset(view)
  draw{kind: (state, rec, stage, step)} stats(rec)`. The tool's `demos_gen.js`
  defines `DEMO_PUZZLES` and `demo_run(demo_id, sample_id)`.

Report shape: rush01/tool/SHAPES.md; a tool may add fields, not change them.

## Uses
- `creader/`: `creader_build_graph`, `creader_parse_file`
- `cview/`: `cview_fn_anchor`, `cview_source_html`, `cview_svg_graph`
- `look/` by symlinks in `www/`

## Behaviours (one test each; the pages are tested by rush01 and rush02)
- **B1** When the tool has a page of its own, then it wins over the shared one.
- **B2** When a path tries to leave `www/` or `repo/`, then it is refused.
- **B3** When a request comes from another host name, then it is refused.
- **B4** When a file is uploaded with a path outside the team, then it is
  refused and nothing is written.

## Rules here
JS per rush01/decisions/003. No CDN, no framework. Status words and colours
carry meaning (AGENTS.md rule 1).

## Done when
`python3 check/run.py` passes.
