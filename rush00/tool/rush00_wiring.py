"""rush00 wiring: connects the folders and reads the command line (SHAPE-4).
What each folder does: its CONTRACT.md. Manual: README.md.
"""

import json
import os
import time
import webbrowser
from types import SimpleNamespace

from ctrace import ctrace_run
from gitclone import gitclone_fetch, gitclone_is_url, gitclone_name
from judge import Team
from report import report_html, report_index_html
from subject import (SUBJECT_TEMPLATE, Subject, subject_from_pdf,
                     subject_save)
from teams import teams_find_ex_dir, teams_load_meta
from terminal import (BAD, CYAN, DIM, WARN, terminal_color, terminal_subject,
                      terminal_team)

TOOL_DIR = os.path.dirname(os.path.realpath(__file__))
BASE_DIR = os.path.dirname(TOOL_DIR)
ROOT_DIR = os.path.dirname(BASE_DIR)
REPO_DIR = os.environ.get("RUSH00_REPO", os.path.join(BASE_DIR, "repo"))
REPORT_DIR = os.environ.get("RUSH00_REPORTS", os.path.join(BASE_DIR, "reports"))
SUBJECT = os.environ.get("RUSH00_SUBJECT", os.path.join(TOOL_DIR, "subject.txt"))

USAGE = """rush00 — drop a team, get an evaluation sheet.

    rush00 serve [--port N]     the web visualizer (drop teams in the browser)
    rush00                      evaluate every team folder in rush00/repo
    rush00 <dir|git-url> ...    evaluate (and clone, for a URL) those teams
    rush00 subject <pdf|txt>    load the real subject of the day into subject.txt
    rush00 init                 write a blank subject.txt template

options:
    --leader LOGIN   team leader (picks the assigned rush if subject.txt has `assign`)
    --rush N         the assigned rush number, if you already know it
    --open           open the report in the browser when done
    --no-norm        skip norminette

The core of rush00 is fixed (rush(x, y) draws an x-wide, y-tall rectangle from
a 3x3 pattern of corner/edge/fill chars, x==1 keeps the left column, y==1
keeps the top row; files main.c ft_putchar.c rush0X.c; only write allowed).
What changes between subject versions (the chars, the examples, file names,
flags, the assignment rule) is read from subject.txt next to this script.
Without it every rush is checked for self-consistency against the team's own
output and its pattern is shown for you to compare with the PDF.
"""


def now_text():
    return time.strftime("%Y-%m-%d %H:%M")


def init():
    if os.path.exists(SUBJECT):
        print(f"{SUBJECT} already exists — not overwriting")
        return 1
    with open(SUBJECT, "w") as f:
        f.write(SUBJECT_TEMPLATE)
    print(f"wrote {SUBJECT}")
    return 0


def load_subject(path):
    if path.lower().endswith(".pdf"):
        try:
            text_out = subject_from_pdf(path, now_text())
        except ValueError as e:
            print(e)
            return 1
    else:
        with open(path, encoding="utf-8") as f:
            text_out = f.read()
    bak = subject_save(SUBJECT, text_out,
                       time.strftime("%Y%m%d-%H%M%S"))
    if bak:
        print(terminal_color(DIM, f"old subject saved as {bak}"))
    s = Subject.load(SUBJECT)
    print(f"wrote {SUBJECT}\n")
    terminal_subject(s)
    return 0


def clone(url):
    """A git URL -> its folder in repo/, or None when git fails."""
    name = gitclone_name(url)
    dest = os.path.join(REPO_DIR, name)
    if os.path.exists(dest):
        print(terminal_color(DIM, f"  {name} already cloned — pulling"))
    else:
        print(terminal_color(DIM, f"  cloning {url} → repo/{name}"))
    error = gitclone_fetch(REPO_DIR, url, name)
    if error:
        print(terminal_color(BAD, "  " + error))
    return dest if os.path.isdir(dest) else None


def evaluate(path, subject, leader, rush, norm, meta):
    name = os.path.basename(os.path.realpath(path))
    m = meta.get(name, {})
    leader = leader or m.get("leader")
    if rush is None and "rush" in m:
        rush = int(m["rush"])
    team = Team(path, subject, leader, rush, norm).evaluate()
    os.makedirs(REPORT_DIR, exist_ok=True)
    report = os.path.join(REPORT_DIR, f"{team.name}.html")
    with open(report, "w", encoding="utf-8") as f:
        f.write(report_html(team, now_text()))
    with open(os.path.join(REPORT_DIR, f"{team.name}.json"), "w", encoding="utf-8") as f:
        json.dump(team.summary(now_text()), f, indent=1)
    terminal_team(team, report)
    team.cleanup()
    return report


def write_index(subject):
    sums = []
    if os.path.isdir(REPORT_DIR):
        for f in sorted(os.listdir(REPORT_DIR)):
            if f.endswith(".json") and not f.startswith("."):
                try:
                    with open(os.path.join(REPORT_DIR, f), encoding="utf-8") as fh:
                        d = json.load(fh)
                    if isinstance(d, dict) and "team" in d:
                        sums.append(d)
                except (OSError, ValueError):
                    pass
    path = os.path.join(REPORT_DIR, "index.html")
    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(report_index_html(sums, subject))
    return path


def web_app():
    """What web/ needs from the other folders (web/CONTRACT.md)."""
    return SimpleNamespace(
        repo_dir_abs=REPO_DIR, report_dir_abs=REPORT_DIR,
        subject_path_abs=SUBJECT, tool_dir_abs=TOOL_DIR, root_dir_abs=ROOT_DIR,
        load_subject=lambda: Subject.load(SUBJECT), evaluate=evaluate,
        write_index=write_index, trace=ctrace_run)


def main(argv):
    opts = {"leader": None, "rush": None, "open": False, "norm": True, "port": 6969}
    targets = []
    it = iter(argv)
    for a in it:
        if a == "--leader":
            opts["leader"] = next(it, None)
        elif a == "--rush":
            opts["rush"] = int(next(it, "0"))
        elif a == "--open":
            opts["open"] = True
        elif a == "--port":
            opts["port"] = int(next(it, "6969"))
        elif a == "--no-norm":
            opts["norm"] = False
        elif a in ("-h", "--help"):
            print(USAGE)
            return 0
        else:
            targets.append(a)
    if targets[:1] == ["init"]:
        return init()
    if targets[:1] == ["subject"]:
        if len(targets) < 2:
            terminal_subject(Subject.load(SUBJECT))
            return 0
        return load_subject(targets[1])
    if targets[:1] == ["serve"]:
        from web import web_serve
        return web_serve(web_app(), opts["port"], opts["open"])

    S = Subject.load(SUBJECT)
    for note in S.notes:
        print(terminal_color(WARN, "subject.txt: " + note))
    if not S.loaded:
        print(terminal_color(WARN, "no subject.txt — checking against the built-in core only "
                      "(`rush00 subject today.pdf` once you have the PDF)"))
    meta = teams_load_meta(REPO_DIR)
    if not targets:
        if not os.path.isdir(REPO_DIR):
            print(f"nothing in {REPO_DIR}")
            return 1
        targets = [os.path.join(REPO_DIR, d) for d in sorted(os.listdir(REPO_DIR))
                   if os.path.isdir(os.path.join(REPO_DIR, d)) and not d.startswith(".")]
        if not targets:
            print(f"no team folders in {REPO_DIR} — drop one in, or `rush00 <git-url>`")
            return 1
    reports = []
    for t in targets:
        if gitclone_is_url(t):
            t = clone(t)
            if not t:
                continue
        elif not os.path.isdir(t) and os.path.isdir(os.path.join(REPO_DIR, t)):
            t = os.path.join(REPO_DIR, t)
        if not os.path.isdir(t):
            print(terminal_color(BAD, f"not a folder: {t}"))
            continue
        if not teams_find_ex_dir(t, S.cfg["dir"]):
            print(terminal_color(DIM, f"\n▸ {os.path.basename(t)}: no rushNN.c — skipped (not a rush00 repo?)"))
            continue
        reports.append(evaluate(t, S, opts["leader"], opts["rush"], opts["norm"], meta))
    idx = write_index(S)
    print(f"\n{terminal_color(CYAN, 'all teams')} {idx}")
    if opts["open"] and reports:
        webbrowser.open("file://" + (reports[0] if len(reports) == 1 else idx))
    return 0
