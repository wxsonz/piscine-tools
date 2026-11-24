# 004 rush00 is split along its sections

Status: accepted
Date: 2026-11-24

## Context
`rush00/tool/rush00` was one 1,529-line script with five jobs, written before
the book: subject, judging, HTML, terminal, command line.

## Choice
`subject/ teams/ judge/ report/ terminal/ web/` + `rush00_wiring.py`, cut at
the section lines the script already had (CODE-2), as in rush01.

Not changed, and known: `judge/` puts small HTML in its check rows, so it uses
`cview/`; functions over the review flags stay whole (`check/run.py --flags`).

## Why
SHAPE-1, 2, 4, 5. Proof as in 001; 41/41 teams behave as before.
