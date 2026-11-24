# 002 ctrace_gdb.py keeps module state

Status: accepted
Date: 2026-11-24

## Context
CODE-5 bans mutable globals. `ctrace/ctrace_gdb.py` is a script that gdb runs
in its own Python; gdb's breakpoint objects call back into it.

## Choice
Breaks CODE-5 on purpose, in this one file (`except ctrace_gdb.py` in the
contract's Kind). Its `global` statement is gone; its lists and dicts stay.

## Why
Nothing imports it and it lives for one trace. Threading a state object
through gdb's callbacks would be harder to read and no safer.
