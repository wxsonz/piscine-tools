"""judge_team: build one team's turn-in in the work dir and judge it against
the bank (CONTRACT.md, SHAPES "judge result"). Never raises for the team's
fault: failures are in the result.
"""

import os

from spell import spell_diagnose
from turnin import (turnin_copy, turnin_find_ex_dir, turnin_forbidden,
                    turnin_list_files, turnin_make, turnin_norm,
                    turnin_run_many, turnin_tools)

from .judge_builds import run_malloc_fail, run_sanitizer
from .judge_make import check_make
from .judge_rules import judge_bonus, judge_stops
from .judge_runs import prepare_runs, run_entry
from .judge_verdict import (count_groups, diagnosis_cases, judge_run,
                            sum_timing)


def judge_team(team_dir_abs, subject, bank, reference, work_dir_abs):
    """reference: {"text", "entries"} of the reference dictionary -> judge
    result. The team folder is only read; all runs in copies under work."""
    result = {"ex_dir": ".", "built": False, "build_log": "", "files": None,
              "forbidden": None, "norm": None, "make": None,
              "sanitizer": {"ran": False, "findings": [],
                            "note": "build failed: skipped"},
              "malloc_fail": {"ran": False, "mallocs": None, "tries": [],
                              "crashes": [], "note": "build failed: skipped"},
              "runs": [], "groups": {}, "timing": sum_timing([]),
              "diagnosis": None, "stops": [], "bonus": None,
              "dict": {"paths": [], "note": ""}, "tools": turnin_tools()}
    want = subject["turn_in_dir"]
    # 1. find ex00/, list and flag the files
    ex_dir, no_ex_dir = turnin_find_ex_dir(team_dir_abs, want)
    result["ex_dir"] = ex_dir
    result["files"] = turnin_list_files(team_dir_abs, ex_dir, want,
                                        subject["expected_files"])
    result["files"]["no_ex_dir"] = no_ex_dir
    # 2. copy the team; build the copy with the subject's make commands
    copy_abs = turnin_copy(team_dir_abs, work_dir_abs)
    ex_abs = os.path.normpath(os.path.join(copy_abs, ex_dir))
    has_makefile = any(os.path.isfile(os.path.join(ex_abs, n))
                       for n in ("Makefile", "makefile", "GNUmakefile"))
    result["files"]["no_makefile"] = not has_makefile
    if has_makefile:
        result["built"], result["build_log"] = turnin_make(
            ex_abs, subject["build"], subject["binary"])
    else:
        result["build_log"] = "no Makefile in " + ex_dir
    binary_abs = os.path.join(ex_abs, subject["binary"])
    # 3. allowed functions, norm
    result["forbidden"] = turnin_forbidden(
        copy_abs, result["files"], binary_abs if result["built"] else None,
        subject["allowed"])
    result["norm"] = turnin_norm(ex_abs, ex_dir, result["files"],
                                 subject["norm_flags"])
    # 4. the runs, each judged
    if result["built"]:
        runs = prepare_runs(ex_abs, copy_abs, subject, reference["text"],
                            work_dir_abs)
        result["dict"] = runs["dict"]
        raws = turnin_run_many(bank, lambda e: run_entry(runs, e))
        result["runs"] = [judge_run(entry, raw, subject)
                          for entry, raw in zip(bank, raws)]
        result["groups"] = count_groups(result["runs"])
        result["timing"] = sum_timing(result["runs"])
        result["diagnosis"] = spell_diagnose(
            diagnosis_cases(result["runs"], bank, reference["entries"]),
            reference["entries"])
        # 5. again with sanitizers, with malloc failing; then the Makefile
        result["sanitizer"] = run_sanitizer(runs, bank, result["tools"])
        result["malloc_fail"] = run_malloc_fail(
            runs, mentions(copy_abs, result["files"]["sources"], "malloc"))
        result["make"] = check_make(ex_abs, subject, work_dir_abs)
    # 6. what the subject makes of it
    result["stops"] = judge_stops(result, subject)
    result["bonus"] = judge_bonus(result, subject)
    return result


def mentions(copy_abs, sources, word):
    for rel in sources:
        path = os.path.join(copy_abs, rel)
        if os.path.islink(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            if word in fh.read():
                return True
    return False
