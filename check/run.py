#!/usr/bin/env python3
"""The one check command of the repo (PROOF-1).

  python3 check/run.py               the rules, then every tool's tests
  python3 check/run.py --rules       only the Code Book rules (about 1 s)
  python3 check/run.py --quick       skip slow tests and the browser
  python3 check/run.py --flags       also list the review flags
"""

import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path[:] = [ROOT] + [p for p in sys.path
                        if os.path.abspath(p or ".") != ROOT + "/check"]

from check import check_flags, check_open_repo, check_rules  # noqa: E402

ROOT_TESTS = ["check", "creader", "cteam", "cview", "ctrace", "gitclone", "turnin", "teamweb"]
TOOLS = ["rush00", "rush01", "rush02"]


def run_rules(show_flags):
    print("== rules")
    repo = check_open_repo(ROOT)
    errors = check_rules(repo)
    for e in errors:
        print("  FAIL", e)
    flags = check_flags(repo)
    for text in flags if show_flags else ():
        print("  flag", text)
    print(f"  {len(repo.folders)} folders, {len(errors)} broken, "
          f"{len(flags)} review flags" + ("" if show_flags else " (--flags)"))
    return not errors


def run_root_tests():
    ok = True
    for name in ROOT_TESTS:
        print(f"== {name}")
        start = os.path.join(ROOT, "tests", name)
        suite = unittest.TestLoader().discover(start, "test_*.py", start)
        if suite.countTestCases() == 0:
            print(f"  FAIL tests/{name}: no tests")
            ok = False
        ok = unittest.TextTestRunner().run(suite).wasSuccessful() and ok
    return ok


def run_tool(name, args):
    script = os.path.join(ROOT, name, "tests", "run.py")
    if not os.path.isfile(script):
        return True
    print(f"== {name}", flush=True)
    return subprocess.run([sys.executable, script] + args).returncode == 0


def main(argv):
    results = {"rules": run_rules("--flags" in argv)}
    if "--rules" not in argv:
        results["root"] = run_root_tests()
        for name in TOOLS:
            args = ["--no-browser"] if "--quick" in argv else []
            if "--quick" in argv and name != "rush00":
                args.append("--quick")
            if "--no-teams" in argv and name == "rush00":
                args.append("--no-teams")
            results[name] = run_tool(name, args)
    failed = [name for name, ok in results.items() if not ok]
    print("\nCHECK", "FAILED: " + " ".join(failed) if failed else "PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
