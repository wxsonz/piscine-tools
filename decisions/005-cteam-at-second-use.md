# 005 cteam/ is shared at its second use

Status: accepted
Date: 2026-11-24

## Context
rush02's detector needs the same C reading as rush01's: globals, structs,
defines, literals, statements. CODE-7 shares code at the third use.

## Choice
Breaks CODE-7 on purpose: `detect_read.py` and `detect_ask.py` (900 lines) move
to `cteam/` as they are, at the second use.

## Why
It holds no rule about a rush, it was written to fill creader's gaps
(rush01/decisions/001 planned that), and a 900-line copy would drift.
