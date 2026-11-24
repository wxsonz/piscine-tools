"""What the Makefile does beyond building: its rules, relinking, what clean
and fclean leave behind (CONTRACT.md B10). Facts, shown as facts.
"""

import os
import shutil

from turnin import turnin_make, turnin_run

RULES = ("all", "clean", "fclean", "re")
REQUIRED = ("clean", "fclean")
RULE_MS = 60_000
# a .PHONY name without a recipe exits 0 too, and says this
NOTHING = b"Nothing to be done"


def check_make(ex_abs, subject, work_abs):
    """-> {"relinks", "rules", "left", "note"} (SHAPES)."""
    place = os.path.join(work_abs, "make")
    shutil.copytree(ex_abs, place, symlinks=True)
    result = {"relinks": None, "rules": {}, "left": [], "note": ""}
    binary_abs = os.path.join(place, subject["binary"])
    # 1. which rules there are (-n: nothing is run)
    for rule in RULES:
        done = turnin_run(["make", "-n", rule], place, RULE_MS)
        result["rules"][rule] = done["exit"] == 0 and not (
            rule in REQUIRED and NOTHING in done["stdout"])
    missing = [r for r in REQUIRED if not result["rules"][r]]
    if missing:
        result["note"] = "no rule: " + ", ".join(missing)
    # 2. make twice: the binary must not be made again
    turnin_make(place, subject["build"], subject["binary"])
    if os.path.isfile(binary_abs):
        before = os.stat(binary_abs).st_mtime_ns
        turnin_run(["make"], place, RULE_MS)
        result["relinks"] = os.stat(binary_abs).st_mtime_ns != before
    # 3. what is left after fclean
    turnin_run(["make", "fclean"], place, RULE_MS)
    for dirpath, _, filenames in os.walk(place):
        for name in sorted(filenames):
            if name.endswith(".o") or name == subject["binary"]:
                result["left"].append(os.path.relpath(
                    os.path.join(dirpath, name), place))
    return result
