# 001 common/ is split by job

Status: accepted (replaces rush01/decisions/001)
Date: 2026-11-24

## Context
`common/` broke SHAPE-1 by its name and held four jobs: reading C, drawing it,
tracing it, the look. It was frozen until the Monday evaluations; those are
over.

## Choice
`creader/`, `cview/`, `ctrace/`, `look/`. Lines moved as they were; published
functions got their folder's prefix (CODE-8). `gitclone/` is new: both tools
had their own clone code and rush02 would have been the third (CODE-7).

## Why
One folder, one job. Proof (PROOF-3): the 41 rush00 reports are the same but
for a CSS comment; rush01's terminal output and its whole test suite too.
