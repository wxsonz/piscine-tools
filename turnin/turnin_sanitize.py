"""Run a sanitizer build and read what it says. LeakSanitizer dies where
ptrace is blocked: then retry with detect_leaks=0 and look for leaks with
valgrind.
"""

import os
import re
import shutil

from .turnin_process import turnin_run, turnin_run_many

SAN_SLOWDOWN = 3
VALGRIND_SLOWDOWN = 10
VALGRIND_MIN_MS = 10_000
UB_PER_CASE_CAP = 3
LSAN_FATAL = "LeakSanitizer has encountered a fatal error"
ASAN_ERROR = re.compile(r"ERROR: AddressSanitizer: ([\w-]+)")
LSAN_ERROR = re.compile(r"ERROR: LeakSanitizer: detected memory leaks")
SUMMARY = re.compile(r"SUMMARY: (?:Address|Leak)Sanitizer: (.*)")
UB_ERROR = re.compile(r"\S*runtime error: .*")
VALGRIND_LOST = re.compile(r"definitely lost: ([\d,]+) bytes in ([\d,]+) blocks")


def turnin_sanitize(san_abs, ex_abs, copy_abs, cases, plain_abs):
    """Run the cases on a sanitizer build (made with SANITIZE_FLAGS) ->
    {"ran", "findings": [{"case", "kind", "text"}], "note"}. A case has "id",
    "argv", "timeout_ms". plain_abs: the normal build, for valgrind."""
    result = {"ran": True, "findings": [], "note": ""}
    notes = []
    leaks = []
    # 1. run the cases with LeakSanitizer on
    raws = _run_cases(san_abs, ex_abs, cases, "detect_leaks=1")
    # 2. LSan could not run here: again without it, leaks from valgrind
    if any(LSAN_FATAL in raw["stderr"].decode("utf-8", "replace") for raw in raws):
        raws = _run_cases(san_abs, ex_abs, cases, "detect_leaks=0")
        notes.append("LeakSanitizer hit a fatal error (ptrace blocked?): "
                     "re-ran with ASAN_OPTIONS=detect_leaks=0")
        if shutil.which("valgrind"):
            leaks = _valgrind_leaks(plain_abs, ex_abs, cases)
            notes.append("leaks checked with valgrind")
        else:
            notes.append("valgrind not installed: leaks not checked")
    # 3. what the sanitizers said, case by case
    for case, raw in zip(cases, raws):
        stderr = raw["stderr"].decode("utf-8", "replace")
        result["findings"] += turnin_findings(case["id"], stderr, copy_abs)
    result["findings"] += leaks
    result["note"] = "; ".join(notes)
    return result


def turnin_sanitize_skipped(note):
    """The same result when there is nothing to run."""
    return {"ran": False, "findings": [], "note": note}


def turnin_findings(case_id, stderr, copy_abs):
    """ASan errors (kind = its name), leaks, UBSan runtime errors."""
    findings = []
    lines = stderr.replace(copy_abs + os.sep, "").split("\n")
    ub_count = 0
    for i, line in enumerate(lines):
        asan = ASAN_ERROR.search(line)
        if asan or LSAN_ERROR.search(line):
            kind = asan.group(1) if asan else "memory-leak"
            summary = next((m.group(1) for m in map(SUMMARY.search, lines[i + 1:]) if m),
                           line.strip())
            findings.append({"case": case_id, "kind": kind, "text": summary})
            continue
        ub = UB_ERROR.search(line)
        if ub and ub_count < UB_PER_CASE_CAP:
            ub_count += 1
            findings.append({"case": case_id, "kind": "undefined-behavior",
                             "text": ub.group(0)})
    return findings


def _run_cases(san_abs, ex_abs, cases, leaks_option):
    env = dict(os.environ, ASAN_OPTIONS=leaks_option + ":abort_on_error=0",
               UBSAN_OPTIONS="print_stacktrace=0")
    return turnin_run_many(cases, lambda case: turnin_run(
        [san_abs] + case["argv"], ex_abs, case["timeout_ms"] * SAN_SLOWDOWN, env))


def _valgrind_leaks(binary_abs, ex_abs, cases):
    def one(case):
        timeout_ms = max(VALGRIND_MIN_MS, case["timeout_ms"] * VALGRIND_SLOWDOWN)
        return turnin_run(["valgrind", "--leak-check=full", binary_abs] + case["argv"],
                          ex_abs, timeout_ms)
    findings = []
    for case, raw in zip(cases, turnin_run_many(cases, one)):
        m = VALGRIND_LOST.search(raw["stderr"].decode("utf-8", "replace"))
        if m and m.group(1).replace(",", "") != "0":
            findings.append({"case": case["id"], "kind": "memory-leak",
                             "text": f"valgrind: definitely lost: {m.group(1)} bytes "
                                     f"in {m.group(2)} blocks"})
    return findings
