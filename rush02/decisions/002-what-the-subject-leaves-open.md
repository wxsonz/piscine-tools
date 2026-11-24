# 002 What the subject leaves open is `info`

Status: accepted
Date: 2026-11-24

## Context
The subject gives examples and a few rules. Teams differ where it is silent.

## Choice
Pass or fail: what it says ("not a valid and positive integer" → `Error`;
parsing error or no conversion → `Dict Error`; values trimmed, any order, empty
lines, more entries; numbers beyond unsigned int).
`info` (shown, never counted): `+42`, spaces around the number, leading zeros,
no argument or three, a bad number and a bad dictionary at once, a value that
is empty or not printable, a tab around the colon, the same key twice, no
newline at the end of the file, a key like `0042`, an entry for the exact
number (`42: ...`).
Notes, not failures: `Error` on stderr (`error_on_stderr`); the bonus syntax
`-`, `,`, `and` in a right answer (`bonus_syntax`).

## Why
Truth first. The evaluator and the team settle these with the subject open.
