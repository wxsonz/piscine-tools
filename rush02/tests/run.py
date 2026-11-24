#!/usr/bin/env python3
"""The one check command for rush02 (PROOF-1, AGENTS.md).

  python3 rush02/tests/run.py                 everything
  python3 rush02/tests/run.py spell judge     some folders (+ the rules)
  --quick       fewer corpus teams (tests read RUSH02_QUICK=1)
  --no-browser  skip browser tests (tests read RUSH02_NO_BROWSER=1)
"""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RUSH02 = os.path.dirname(HERE)
TOOL = os.path.join(RUSH02, "tool")
ROOT = os.path.dirname(RUSH02)
FOLDERS = ["subject", "spell", "judge", "detect", "crosscheck", "terminal",
           "web"]
ALL = ["structure"] + FOLDERS + ["corpus"]
QUICK_TEAMS = ("c01", "c05", "b1", "d1")

sys.path[:0] = [TOOL, ROOT, os.path.join(HERE, "corpus")]

from check import check_open_repo, check_rules  # noqa: E402


def run_unittests(folder):
    start = os.path.join(HERE, folder)
    suite = unittest.TestLoader().discover(start, "test_*.py", start)
    if suite.countTestCases() == 0:
        return [f"tests/{folder}: no tests"]
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    if res.wasSuccessful():
        return []
    return [f"tests/{folder}: {len(res.failures)} failed, "
            f"{len(res.errors)} errors"]


def read_expect(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                key, value = line.split("=", 1)
                out[key.strip()] = value.strip()
    return out


def actual_labels(judge, detect):
    """The report, reduced to the keys of an expect file (SHAPES)."""
    got = {}
    for part, v in detect["parts"].items():
        got[part] = " + ".join([v["id"] or "unrecognized"] + v["also"])
    got["built"] = "yes" if judge["built"] else "no"
    got["ex_dir"] = "no" if judge["files"]["no_ex_dir"] else "yes"
    names = sorted({x["name"] for x in judge["forbidden"]["names"]})
    got["forbidden"] = " ".join(names) or "none"
    for group, c in judge["groups"].items():
        got[f"group.{group}"] = "fail" if c["fail"] else "pass"
    best = (judge["diagnosis"] or {}).get("best")
    got["diagnosis"] = best["id"] if best else "none"
    got["sanitizer"] = ("finding" if judge["sanitizer"]["findings"]
                        else "clean")
    got["malloc"] = "breaks" if judge["malloc_fail"]["crashes"] else "holds"
    return got


def check_corpus():
    import gen
    from detect import detect_team
    from judge import judge_team
    from spell import spell_load_bank, spell_parse_dict
    from subject import subject_read
    errors = []
    # 1. what the judge needs
    with open(os.path.join(TOOL, "numbers.dict"), encoding="utf-8") as fh:
        text = fh.read()
    reference = {"text": text, "entries": spell_parse_dict(text)["entries"]}
    subject = subject_read(os.path.join(TOOL, "subject.txt"))
    bank = spell_load_bank(os.path.join(TOOL, "spell", "bank"))
    # 2. every team against its expect file
    with tempfile.TemporaryDirectory(prefix="rush02-corpus-") as tmp:
        for team, files in sorted(gen.all_teams().items()):
            if os.environ.get("RUSH02_QUICK") and team not in QUICK_TEAMS:
                continue
            gen.write_team(tmp, team, files)
            work = os.path.join(tmp, "work-" + team)
            os.makedirs(work)
            team_dir = os.path.join(tmp, team)
            j = judge_team(team_dir, subject, bank, reference, work)
            d = detect_team(team_dir, j["ex_dir"])
            got = actual_labels(j, d)
            want = read_expect(os.path.join(HERE, "corpus", "expect",
                                            team + ".txt"))
            bad = [f"{k}: want {v!r}, got {got.get(k)!r}"
                   for k, v in want.items() if got.get(k) != v]
            print(f"  corpus {team:6} {'ok' if not bad else 'MISMATCH'}")
            errors += [f"corpus {team}: {b}" for b in bad]
    return errors


def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    picked = [a for a in argv if not a.startswith("--")] or list(ALL)
    unknown = [p for p in picked if p not in ALL]
    if unknown:
        print("unknown folder(s):", " ".join(unknown), "| known:", *ALL)
        return 2
    if "--quick" in flags:
        os.environ["RUSH02_QUICK"] = "1"
    if "--no-browser" in flags:
        os.environ["RUSH02_NO_BROWSER"] = "1"
    if "structure" not in picked:
        picked = ["structure"] + picked
    errors = []
    for name in picked:
        print(f"== {name}", flush=True)
        if name == "structure":
            errs = check_rules(check_open_repo(ROOT))
        elif name == "corpus":
            errs = check_corpus()
        else:
            errs = run_unittests(name)
        for e in errs:
            print("  FAIL", e)
        errors += errs
    print("\nCHECK", f"FAILED: {len(errors)} problem(s)" if errors else "PASSED",
          "(" + " ".join(picked) + ")")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
