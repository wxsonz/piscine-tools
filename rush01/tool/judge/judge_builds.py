"""rush01's own rebuilds: with sanitizers, and with malloc made to fail.
The runs themselves are turnin/'s (CONTRACT.md B11, B12, B17).
"""

import json
import os

from turnin import (SANITIZE_FLAGS, turnin_build, turnin_first_error,
                    turnin_malloc_fail, turnin_malloc_shim,
                    turnin_malloc_skipped, turnin_sanitize,
                    turnin_sanitize_skipped)

SAN_BINARY = "rush01_sanitize"
MFAIL_BINARY = "rush01_mfail"
PDF_ARGV = ["4 3 2 1 1 2 2 2 4 3 2 1 1 2 2 2"]
SHORT_ARGVS = ([""], ["1"], ["4 3"])
SHORT_TIMEOUT_MS = 2000


def run_sanitizer(ex_abs, copy_abs, cc, sources, bank, tools, binary_abs):
    """-> the "sanitizer" part of the judge result (SHAPES)."""
    # 1. a sanitizer build, if this machine can make one
    if not tools["asan"]:
        return turnin_sanitize_skipped(
            "ASan not available here (a test program did not build "
            "and run with -fsanitize=address,undefined): skipped")
    built, log = turnin_build(ex_abs, [cc] + SANITIZE_FLAGS + ["-o", SAN_BINARY],
                              sources, SAN_BINARY)
    if not built:
        return turnin_sanitize_skipped("sanitizer build failed: "
                                       + turnin_first_error(log))
    # 2. one solvable, one impossible, and the short arguments
    return turnin_sanitize(os.path.join(ex_abs, SAN_BINARY), ex_abs, copy_abs,
                           pick_cases(bank), binary_abs)


def pick_cases(bank):
    """One ok4, one nosol4 (easy first), then "" "1" "4 3": the bank's entry
    when it has that argv, else a made-up one named after the argument."""
    ok = [e for e in bank if e["group"] == "ok4"]
    nosol = ([e for e in bank if e["group"] == "nosol4-easy"]
             or [e for e in bank if e["group"] == "nosol4-deep"])
    cases = ok[:1] + nosol[:1]
    for argv in SHORT_ARGVS:
        found = [e for e in bank if e["argv"] == argv]
        cases.append(found[0] if found else {
            "id": "arg " + json.dumps(argv[0]), "group": "", "argv": argv,
            "timeout_ms": SHORT_TIMEOUT_MS})
    return cases


def run_malloc_fail(ex_abs, work_abs, cc, sources, uses_malloc):
    """-> the "malloc_fail" part of the judge result (SHAPES)."""
    if not uses_malloc:
        return turnin_malloc_skipped(
            "the source never calls malloc: nothing to break")
    shim_abs, link_flag = turnin_malloc_shim(work_abs)
    built, log = turnin_build(ex_abs, [cc, link_flag, "-o", MFAIL_BINARY],
                              list(sources) + [shim_abs], MFAIL_BINARY)
    if not built:
        return turnin_malloc_skipped("malloc-fail build failed: "
                                     + turnin_first_error(log))
    return turnin_malloc_fail(os.path.join(ex_abs, MFAIL_BINARY), PDF_ARGV,
                              ex_abs)
