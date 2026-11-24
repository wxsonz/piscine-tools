# CONTRACT: rush02/tool/web/

## Job
Serve rush02's dashboard and team pages on localhost.

Kind: shell

## Owns
`rush02/tool/web/*.py`, `rush02/tool/web/www/`, `rush02/tests/web/`.

## Publishes
- `web_serve(app, port=4244, open_browser=False)`: `teamweb_serve` with
  rush02's site.

## Uses
- `teamweb/`: `teamweb_serve`, its pages; `www/tool.js` is the `TOOL` object

## Behaviours (one test each)
- **B1** When a page loads on a report, then it has no JS error, with its gates, parts and runs.
- **B2** When a run has a number, then the view shows its groups of three, the words wanted and the words printed, the first difference marked.
- **B3** When the subject is provisional, then every page says so.
- **B4** When a catalog entry is picked, then its preset demo plays, labelled as a preset; two ways to convert can race.

## Rules here
JS per rush01/decisions/003. Port 4244.

## Done when
`python3 rush02/tests/run.py` passes.
