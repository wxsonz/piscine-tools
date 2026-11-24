"""Build again with the team's own Makefile: with sanitizers, and with malloc
made to fail. The runs themselves are turnin/'s (CONTRACT.md B8, B9).
"""

import os

from turnin import (SANITIZE_FLAGS, turnin_first_error, turnin_make,
                    turnin_make_env, turnin_malloc_fail, turnin_malloc_shim,
                    turnin_malloc_skipped, turnin_sanitize,
                    turnin_sanitize_skipped)

from .judge_runs import copy_with_dict, find_named

MALLOC_ARGV = ["1234567"]
SANITIZED_IDS = ("subject-01", "subject-03", "numbers-37", "huge-13",
                 "format-01", "dicterr-12")


def rebuild(runs, name, compile_flags, link_flags):
    """A clean copy of the turn-in, built with extra flags -> (its folder,
    "") or (None, why). Its Makefile runs as it is."""
    place = os.path.join(runs["work_abs"], name)
    os.makedirs(place, exist_ok=True)
    ex_abs = copy_with_dict(runs, place, dict_text(runs))
    env, log_abs = turnin_make_env(place, compile_flags, link_flags)
    built, log = turnin_make(ex_abs, runs["build"], runs["binary"], env)
    # 1. the flags must have gone through: an empty log means they did not
    with open(log_abs, encoding="utf-8") as fh:
        called = bool(fh.read())
    if not called:
        return None, "the Makefile does not call cc, gcc or clang by name"
    if not built:
        return None, turnin_first_error(log)
    return ex_abs, ""


def dict_text(runs):
    paths = find_named(runs["ex_abs"], runs["dict_name"])
    with open(paths[0], encoding="utf-8", errors="replace") as fh:
        return fh.read()


def run_sanitizer(runs, bank, tools):
    """-> the "sanitizer" part of the judge result."""
    if not tools["asan"]:
        return turnin_sanitize_skipped(
            "ASan not available here (a test program did not build "
            "and run with -fsanitize=address,undefined): skipped")
    ex_abs, why = rebuild(runs, "sanitize", SANITIZE_FLAGS, [])
    if ex_abs is None:
        return turnin_sanitize_skipped("sanitizer build failed: " + why)
    cases = [e for e in bank if e["id"] in SANITIZED_IDS]
    return turnin_sanitize(os.path.join(ex_abs, runs["binary"]), ex_abs,
                           ex_abs, cases,
                           os.path.join(runs["ex_abs"], runs["binary"]))


def run_malloc_fail(runs, uses_malloc):
    """-> the "malloc_fail" part of the judge result."""
    if not uses_malloc:
        return turnin_malloc_skipped(
            "the source never calls malloc: nothing to break")
    shim_abs, link_flag = turnin_malloc_shim(runs["work_abs"])
    ex_abs, why = rebuild(runs, "malloc", [], [link_flag, shim_abs])
    if ex_abs is None:
        return turnin_malloc_skipped("malloc-fail build failed: " + why)
    return turnin_malloc_fail(os.path.join(ex_abs, runs["binary"]),
                              MALLOC_ARGV, ex_abs)
