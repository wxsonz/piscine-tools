"""rush01 wiring: connects the folders and reads the command line. The only
file that knows every folder (SHAPE-4); no rules live here. Shapes:
tool/SHAPES.md. What each folder does: its CONTRACT.md.
"""

import datetime
import json
import os
import sys
import tempfile

from crosscheck import crosscheck_notes
from detect import detect_catalog, detect_team
from gitclone import gitclone_fetch, gitclone_is_url, gitclone_name
from judge import judge_team
from puzzle import (puzzle_load_bank, puzzle_make_bank, puzzle_save_bank,
                    puzzle_solve)
from subject import subject_read
from terminal import terminal_explain, terminal_report, terminal_solution
from web import web_serve

TOOL = os.path.dirname(os.path.abspath(__file__))
RUSH01 = os.path.dirname(TOOL)
REPO_DIR = os.path.join(RUSH01, "repo")
REPORT_DIR = os.path.join(RUSH01, "reports")
BANK_DIR = os.path.join(TOOL, "puzzle", "bank")
SUBJECT_TXT = os.path.join(TOOL, "subject.txt")

USAGE = """usage:
  rush01 serve [--port 4243] [--open]   dashboard on localhost
  rush01 <team dir | git URL>           evaluate one team, write its report
  rush01                                evaluate every team in repo/
  rush01 explain <team>                 the four verdicts + evidence
  rush01 puzzles                        regenerate the puzzle bank
  rush01 solve "4 3 2 1 ..."            reference answer(s)"""


def evaluate(team_dir_abs, subject=None, bank=None):
    """Judge + detect one team -> report (SHAPES); writes reports/<team>.json."""
    subject = subject or subject_read(SUBJECT_TXT)
    bank = bank if bank is not None else puzzle_load_bank(BANK_DIR)
    team = os.path.basename(os.path.normpath(team_dir_abs))
    # 1. build and run in a temp dir
    with tempfile.TemporaryDirectory(prefix="rush01-") as work:
        judge = judge_team(team_dir_abs, subject, bank, work)
    # 2. read the code
    detect = detect_team(team_dir_abs, judge["ex_dir"])
    # 3. the report
    report = {
        "team": team,
        "team_dir_abs": os.path.abspath(team_dir_abs),
        "made_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "subject": subject,
        "judge": judge,
        "detect": detect,
        "cross_check": crosscheck_notes(judge, detect),
    }
    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(os.path.join(REPORT_DIR, team + ".json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    return report


def clone(url, name=None):
    """git URL -> repo/<name> (pull when it exists); None on failure."""
    name = name or gitclone_name(url)
    error = gitclone_fetch(REPO_DIR, url, name)
    if error:
        print(error)
        return None
    return os.path.join(REPO_DIR, name)


def team_dirs():
    if not os.path.isdir(REPO_DIR):
        return []
    return [os.path.join(REPO_DIR, d) for d in sorted(os.listdir(REPO_DIR))
            if not d.startswith(".") and os.path.isdir(os.path.join(REPO_DIR, d))]


def resolve_team(arg):
    if os.path.isdir(arg):
        return os.path.abspath(arg)
    if os.path.isdir(os.path.join(REPO_DIR, arg)):
        return os.path.join(REPO_DIR, arg)
    return None


def main(argv):
    # 1. commands that don't evaluate
    if argv[:1] in (["-h"], ["--help"], ["help"]):
        print(USAGE)
        return 0
    if argv[:1] == ["puzzles"]:
        bank = puzzle_make_bank()
        puzzle_save_bank(BANK_DIR, bank)
        for g, entries in bank.items():
            print(f"  {g:12} {len(entries)}")
        return 0
    if argv[:1] == ["solve"] and len(argv) == 2:
        nums = [int(x) for x in argv[1].split()]
        n = len(nums) // 4
        terminal_solution(puzzle_solve(n, nums, limit=2))
        return 0
    if argv[:1] == ["serve"]:
        port = int(argv[argv.index("--port") + 1]) if "--port" in argv else 4243
        app = {"repo_dir_abs": REPO_DIR, "report_dir_abs": REPORT_DIR,
               "evaluate": evaluate, "clone": clone, "catalog": detect_catalog()}
        web_serve(app, port, "--open" in argv)
        return 0
    if argv[:1] == ["explain"] and len(argv) == 2:
        team = resolve_team(argv[1])
        if not team:
            print("no such team:", argv[1])
            return 1
        terminal_explain(evaluate(team))
        return 0
    # 2. evaluate teams
    if not argv:
        dirs = team_dirs()
    elif gitclone_is_url(argv[0]):
        dirs = [clone(argv[0])]
        if dirs[0] is None:
            print("clone failed:", argv[0])
            return 1
    else:
        team = resolve_team(argv[0])
        if not team:
            print("no such team:", argv[0], "\n" + USAGE)
            return 1
        dirs = [team]
    subject = subject_read(SUBJECT_TXT)
    bank = puzzle_load_bank(BANK_DIR)
    for d in dirs:
        terminal_report(evaluate(d, subject, bank))
    print(f"\nreports in {REPORT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
