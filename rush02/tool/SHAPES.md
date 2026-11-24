# SHAPES: the data that crosses folders

As `rush01/tool/SHAPES.md` (conventions, judge result, detect result, verdict,
catalog entry, report), with the differences below. All of it dumps to JSON.

## Conventions
- **number**: a string of digits, never an int in a report (it can be huge).
- **entries**: a dictionary as `{"20": "twenty"}`, keys as written.

## subject (writer: `subject/`, from `tool/subject.txt`)
```json
{"name": "rush02", "provisional": true, "source": "PDF v11.0, July 2026",
 "turn_in_dir": "ex00", "binary": "rush-02",
 "build": [["make", "fclean"], ["make"]],
 "allowed": ["write"], "error_text": "Error\n", "dict_error_text": "Dict Error\n",
 "error_on_stderr": "note", "bonus_syntax": "note", "dict_name": "numbers.dict",
 "expected_files": ["Makefile", "*.dict"], "norm_flags": []}
```

## bank entry (writer: `spell/`; one JSON object per line in `bank/<group>.jsonl`)
```json
{"id": "dict-02", "group": "dict", "argv": ["{dict}", "42"],
 "dict": {"as": "argument", "text": "0: zero\n..."}, "stdin": null,
 "expect": "text", "text": "forty two", "number": "42",
 "timeout_ms": 2000, "note": "values with spaces around them"}
```
- `argv`: after the program name; `{dict}` is replaced by the dictionary's path.
- `dict`: `null` (the team's own `numbers.dict`), or `as`: `"argument"` (a file
  with this text), `"default"` (the team's `numbers.dict` replaced by this
  text), `"missing"` (a path with no file), `"folder"` (a folder's path).
- `expect`: `"text"` (`text` + newline), `"error"`, `"dicterr"`, `"info"`
  (recorded, never pass or fail; `text` is what a strict reading gives, or null).
- `number`: the digits, when the argument is a number; else null.
- `stdin`: text given on standard input (bonus `-`), or null.
- Groups: `subject numbers huge format edge dict default dicterr dictedge bonus`.

## run (writer: `judge/`)
rush01's run without `grid` and `broken`, plus:
```json
{"number": "42", "text": "forty two", "dict_as": "argument", "note": "...",
 "words_ok": true, "bonus_syntax": false}
```
`text`: what the bank expects. `words_ok`: the right words, spacing aside.
`bonus_syntax`: right once `-`, `,` and `and` are taken out.

## judge result (writer: `judge/`)
rush01's, with:
- `timing`: `{"slowest_id", "slowest_ms"}`.
- `stops`: `key`: `no_ex_dir no_makefile no_sources norm files build forbidden
  examples`. `level` `"stop"` = the subject's "score of 0" or nothing to judge;
  `"check"` = the evaluator decides. `sheet` holds the subject's words.
- `bonus`: `{"stdin": "pass" | "fail" | "none", "syntax": ["-", "and"],
  "dicts": ["ex00/fr.dict"], "counted": false, "note": ""}`.
- `make`: `{"relinks": false, "rules": {"all": true, "clean": true,
  "fclean": true, "re": true}, "left": ["ex00/main.o"], "note": ""}`.
- `dict`: `{"paths": ["ex00/numbers.dict"], "note": ""}`: the team's own
  `numbers.dict` files; empty = the reference was put in for the runs.

## diagnosis case (writer: `judge/`, input of `spell_diagnose`)
```json
{"id": "numbers-07", "number": "1000042", "entries": {"0": "zero"},
 "as": null, "got": "one million thousand forty two", "expected": "one million forty two"}
```
Output: rush01's diagnosis.

## detect result
Parts: `check load store convert print`. `project` as in rush01.

## report
rush01's, plus `notice` (the provisional line, or `""`) and `say`.

## say (in the report: writer `spell/`)
`report["say"]`: `{"<run id>": [{"digits": "042", "scale": "", "words":
["forty", "two"]}]}` for the runs with a number: how the number splits.

## corpus expect (`expect/<team>.txt`)
rush01's, with the keys `check load store convert print built ex_dir forbidden
group.<name> diagnosis sanitizer norm`.
