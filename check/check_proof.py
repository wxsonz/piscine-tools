"""PROOF-2: every behaviour of a contract has a test that names it."""

import os
import re

from .check_shape import section

BEHAVIOUR = re.compile(r"^- \*\*B(\d+)\*\*", re.M)


def proof_behaviours(repo):
    errors = []
    for f in repo.folders:
        numbers = BEHAVIOUR.findall(section(f.contract, "Behaviours"))
        tests = tests_text(os.path.join(repo.root, f.tests))
        for n in numbers:
            if not re.search(rf"(?<![A-Za-z])b0?{n}(?!\d)", tests, re.I):
                errors.append(f"{f.path}/CONTRACT.md: PROOF-2: B{n} has no "
                              f"test in {f.tests}/")
    return errors


def tests_text(tests_abs):
    """Names and contents of a folder's tests, as one text."""
    parts = []
    if not os.path.isdir(tests_abs):
        return ""
    for name in sorted(os.listdir(tests_abs)):
        if name.endswith((".py", ".cjs")):
            parts.append(name.replace("_", " "))
            path = os.path.join(tests_abs, name)
            with open(path, encoding="utf-8") as fh:
                parts.append(fh.read().replace("_", " "))
    return "\n".join(parts)
