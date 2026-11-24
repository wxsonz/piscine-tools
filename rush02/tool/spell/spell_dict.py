"""Read a dictionary as the subject describes it. See CONTRACT.md."""

import re

LINE = re.compile(r"([0-9]+) *: *([ -~]*)")


def spell_parse_dict(text):
    """-> {"entries": {key: value}, "errors": [text]}. Grammar (subject):
    [a number][0 to n spaces]:[0 to n spaces][any printable characters]\\n"""
    entries = {}
    errors = []
    for no, line in enumerate(text.split("\n"), 1):
        if line == "":
            continue
        match = LINE.fullmatch(line)
        if match is None:
            errors.append(f"line {no}: not `number : text`: {line[:40]!r}")
            continue
        entries[match.group(1)] = match.group(2).strip(" ")
    return {"entries": entries, "errors": errors}
