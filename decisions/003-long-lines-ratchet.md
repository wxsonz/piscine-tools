# 003 Long lines: a ratchet

Status: accepted
Date: 2026-11-24

## Context
CODE-10 says 80 columns; rush01/decisions/003 allows Python 100. Code written
before the book (rush00, cview, ctrace) has lines of HTML up to 197.

## Choice
100 columns for all Python. `check/ratchet.txt` holds the old files' counts:
a count may only go down, and new files start at 0.

## Why
Rewrapping a hundred lines of HTML by hand risks the pinned reports for no
gain in meaning. The ratchet stops it growing.
