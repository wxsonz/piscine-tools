"""The bank's files: one JSON object per line. See CONTRACT.md."""

import json
import os

GROUPS = ["subject", "numbers", "huge", "format", "edge", "dict", "default",
          "dicterr", "dictedge", "bonus"]


def spell_save_bank(bank_dir_abs, bank):
    os.makedirs(bank_dir_abs, exist_ok=True)
    for group in GROUPS:
        path = os.path.join(bank_dir_abs, group + ".jsonl")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            for entry in bank[group]:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")


def spell_load_bank(bank_dir_abs):
    """-> [bank entry], in group order."""
    entries = []
    for group in GROUPS:
        path = os.path.join(bank_dir_abs, group + ".jsonl")
        with open(path, encoding="utf-8") as fh:
            entries += [json.loads(line) for line in fh if line.strip()]
    return entries
