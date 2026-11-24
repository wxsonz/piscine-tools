"""Run one bank entry: its dictionary, its standard input, its own folder
when numbers.dict has to change (CONTRACT.md B4, B5).
"""

import os
import shutil

from turnin import turnin_run


def prepare_runs(ex_abs, copy_abs, subject, reference_text, work_abs):
    """What every run needs -> a dict (read-only after this). Without a
    numbers.dict of their own, the reference is put in the turn-in copy."""
    runs = {"ex_abs": ex_abs, "copy_abs": copy_abs, "work_abs": work_abs,
            "binary": subject["binary"], "build": subject["build"],
            "dict_name": subject["dict_name"],
            "dict": {"paths": [], "note": ""}}
    # 1. their dictionaries
    found = find_named(ex_abs, subject["dict_name"])
    runs["dict"]["paths"] = [os.path.relpath(p, copy_abs) for p in found]
    # 2. none: the reference, at the root of the turn-in
    if not found:
        path = os.path.join(ex_abs, subject["dict_name"])
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(reference_text)
        runs["dict"]["note"] = (f"no {subject['dict_name']} turned in: the "
                                "reference was put in for the runs")
    return runs


def find_named(top_abs, name):
    found = []
    for dirpath, dirnames, filenames in os.walk(top_abs):
        dirnames[:] = sorted(d for d in dirnames if d != ".git")
        if name in filenames:
            found.append(os.path.join(dirpath, name))
    return found


def run_entry(runs, entry):
    """-> turnin_run's result for this entry."""
    place = os.path.join(runs["work_abs"], "runs", entry["id"])
    os.makedirs(place, exist_ok=True)
    cwd = runs["ex_abs"]
    how = entry["dict"]["as"] if entry["dict"] else ""
    path = os.path.join(place, "given.dict")
    # 1. the dictionary the entry asks for
    if how == "argument":
        write(path, entry["dict"]["text"])
    elif how == "folder":
        os.makedirs(path, exist_ok=True)
    elif how == "default":
        cwd = copy_with_dict(runs, place, entry["dict"]["text"])
    # 2. its standard input
    stdin_abs = None
    if entry["stdin"] is not None:
        stdin_abs = os.path.join(place, "stdin")
        write(stdin_abs, entry["stdin"])
    # 3. run
    argv = [path if arg == "{dict}" else arg for arg in entry["argv"]]
    return turnin_run([os.path.join(cwd, runs["binary"])] + argv, cwd,
                      entry["timeout_ms"], stdin_abs=stdin_abs)


def copy_with_dict(runs, place, text):
    """A copy of the turn-in whose every numbers.dict has this text."""
    cwd = os.path.join(place, "ex")
    shutil.copytree(runs["ex_abs"], cwd, symlinks=True)
    for path in find_named(cwd, runs["dict_name"]):
        if os.path.islink(path):
            os.remove(path)
        write(path, text)
    return cwd


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
