"""The team folders: find the turn-in, teams.txt."""

import os
import re

RUSH_FILE = re.compile(r"^rush(\d\d)\.c$")


def teams_find_ex_dir(team, want):
    cands = []
    for dp, dns, fns in os.walk(team):
        dns[:] = sorted(d for d in dns if not d.startswith("."))
        if os.path.relpath(dp, team).count(os.sep) > 3:
            dns[:] = []
            continue
        if any(RUSH_FILE.match(f) for f in fns):
            cands.append(dp)
    if not cands:
        return None
    cands.sort(key=lambda d: (os.path.basename(d) != want, d.count(os.sep), d))
    return cands[0]


def teams_save_meta(repo_dir_abs, name, leader=None, rush=None):
    """Set (or clear, with empty values) one team's leader/rush in repo/teams.txt."""
    teams_file = os.path.join(repo_dir_abs, "teams.txt")
    meta = teams_load_meta(repo_dir_abs)
    d = meta.setdefault(name, {})
    for k, v in (("leader", leader), ("rush", rush)):
        if v is None:
            continue
        if str(v).strip() == "":
            d.pop(k, None)
        else:
            d[k] = str(v).strip()
    os.makedirs(repo_dir_abs, exist_ok=True)
    with open(teams_file, "w", encoding="utf-8") as f:
        f.write("# team  leader=LOGIN  rush=N   (read by rush00)\n")
        for t, kv in sorted(meta.items()):
            if kv:
                f.write(t + "  " + "  ".join(f"{k}={v}" for k, v in sorted(kv.items())) + "\n")


def teams_load_meta(repo_dir_abs):
    """teams.txt -> {team: {"leader", "rush"}}; {} when there is none."""
    teams_file = os.path.join(repo_dir_abs, "teams.txt")
    meta = {}
    if os.path.exists(teams_file):
        for ln in open(teams_file, encoding="utf-8"):
            ln = ln.split("#")[0].split()
            if not ln:
                continue
            d = {}
            for kv in ln[1:]:
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    d[k] = v
            meta[ln[0]] = d
    return meta
