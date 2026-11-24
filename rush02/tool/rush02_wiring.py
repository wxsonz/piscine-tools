"""rush02 wiring: connects the folders and reads the command line. The only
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
from spell import (spell_load_bank, spell_make_bank, spell_number,
                   spell_parse_dict, spell_save_bank, spell_split)
from subject import subject_notice, subject_read
from terminal import terminal_explain, terminal_report, terminal_say
from web import web_serve

TOOL = os.path.dirname(os.path.abspath(__file__))
RUSH02 = os.path.dirname(TOOL)
REPO_DIR = os.path.join(RUSH02, "repo")
REPORT_DIR = os.path.join(RUSH02, "reports")
BANK_DIR = os.path.join(TOOL, "spell", "bank")
SUBJECT_TXT = os.path.join(TOOL, "subject.txt")
REFERENCE_DICT = os.path.join(TOOL, "numbers.dict")

USAGE = """usage:
  rush02 serve [--port 4244] [--open]   dashboard on localhost
  rush02 <team dir | git URL>           evaluate one team, write its report
  rush02                                evaluate every team in repo/
  rush02 explain <team>                 the five verdicts + evidence
  rush02 bank                           regenerate the test bank
  rush02 say 12345                      the reference answer"""


def read_reference():
    with open(REFERENCE_DICT, encoding="utf-8") as fh:
        text = fh.read()
    return {"text": text, "entries": spell_parse_dict(text)["entries"]}


def evaluate(team_dir_abs, subject=None, bank=None):
    """Judge + detect one team -> report (SHAPES); writes reports/<team>.json."""
    subject = subject or subject_read(SUBJECT_TXT)
    bank = bank if bank is not None else spell_load_bank(BANK_DIR)
    reference = read_reference()
    team = os.path.basename(os.path.normpath(team_dir_abs))
    # 1. build and run in a temp dir
    with tempfile.TemporaryDirectory(prefix="rush02-") as work:
        judge = judge_team(team_dir_abs, subject, bank, reference, work)
    # 2. read the code
    detect = detect_team(team_dir_abs, judge["ex_dir"])
    # 3. the report
    report = {
        "team": team,
        "team_dir_abs": os.path.abspath(team_dir_abs),
        "made_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "subject": subject,
        "notice": subject_notice(subject),
        "judge": judge,
        "detect": detect,
        "cross_check": crosscheck_notes(judge, detect),
        "say": say_runs(judge["runs"], bank, reference["entries"]),
    }
    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(os.path.join(REPORT_DIR, team + ".json"), "w",
              encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    return report


def say_runs(runs, bank, reference_entries):
    """{run id: the number, group by group} for runs with a number."""
    by_id = {entry["id"]: entry for entry in bank}
    say = {}
    for run in runs:
        entry = by_id[run["id"]]
        if entry["number"] is None:
            continue
        entries = reference_entries
        if entry["dict"]:
            entries = spell_parse_dict(entry["dict"]["text"])["entries"]
        say[run["id"]] = spell_split(entry["number"], entries)
    return say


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


def web_app():
    subject = subject_read(SUBJECT_TXT)
    return {"repo_dir_abs": REPO_DIR, "report_dir_abs": REPORT_DIR,
            "evaluate": evaluate, "clone": clone, "catalog": detect_catalog(),
            "notice": subject_notice(subject)}


def main(argv):
    # 1. commands that don't evaluate
    if argv[:1] in (["-h"], ["--help"], ["help"]):
        print(USAGE)
        return 0
    if argv[:1] == ["bank"]:
        bank = spell_make_bank(read_reference()["text"])
        spell_save_bank(BANK_DIR, bank)
        for group, entries in bank.items():
            print(f"  {group:9} {len(entries)}")
        return 0
    if argv[:1] == ["say"] and len(argv) == 2 and argv[1].isdecimal():
        terminal_say(argv[1], spell_number(argv[1],
                                           read_reference()["entries"]))
        return 0
    if argv[:1] == ["serve"]:
        port = int(argv[argv.index("--port") + 1]) if "--port" in argv else 4244
        web_serve(web_app(), port, "--open" in argv)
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
    bank = spell_load_bank(BANK_DIR)
    for team_dir in dirs:
        terminal_report(evaluate(team_dir, subject, bank))
    print(f"\nreports in {REPORT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
