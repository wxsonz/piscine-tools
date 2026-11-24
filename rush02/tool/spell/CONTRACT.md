# CONTRACT: rush02/tool/spell/

## Job
Know how a number is written in letters: spell it, make the test bank, explain
wrong answers.

Kind: core, except spell_files.py

## Owns
`rush02/tool/spell/*.py`, `rush02/tool/spell/bank/`, `rush02/tests/spell/`,
`rush02/tool/numbers.dict` (the reference).

## Publishes
- `spell_parse_dict(text) -> {"entries", "errors"}`
- `spell_number(number, entries) -> text | None`; `spell_split(number, entries)`:
  the same, group by group (SHAPES say).
- `spell_make_bank(reference_text) -> {group: [bank entry]}` (pure).
- `spell_save_bank(dir, bank)`, `spell_load_bank(dir) -> [bank entry]`.
- `spell_mistakes() -> [{"id", "text"}]`, `spell_diagnose(cases, reference_entries)
  -> diagnosis`.

## Uses
Nothing (stdlib only).

## Behaviours (one test each)
- **B1** When the number is in the subject, then the text is the subject's.
- **B2** When a group is 000, then neither it nor its scale is said; 0 alone is.
- **B3** When the dictionary lacks a word that is needed, then there is no text; a word not needed doesn't matter.
- **B4** When a line is not `number : text`, then it is an error with its line number; empty lines are fine and values are trimmed.
- **B5** When the bank is made twice, then it is the same, and the files in git are it.
- **B6** When every wrong answer fits one mistake and no right one is against it, then it is named; when answers are right, then nothing is.
- **B7** When two mistakes fit the same, then none is named and both are listed.
- **B8** When a number has 39 digits, then it is spelled without any integer limit.

## Rules here
Pure, but for `spell_files.py`. Numbers are text.

## Done when
`python3 rush02/tests/run.py` passes.
