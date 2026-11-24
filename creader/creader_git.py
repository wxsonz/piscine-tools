"""Per-line git authorship of a team's files. See CONTRACT.md."""

import os
import re
import subprocess
from collections import Counter


def git_root(path):
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return os.path.realpath(r.stdout.strip())


def blame_lines(file_path):
    """Return {line_no: author} or {} when not available."""
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(file_path) or ".", "blame",
                            "--line-porcelain", "--", os.path.basename(file_path)],
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if r.returncode != 0:
        return {}
    out, cur_line, author = {}, None, None
    for ln in r.stdout.splitlines():
        m = re.match(r"^[0-9a-f]{40} \d+ (\d+)", ln)
        if m:
            cur_line = int(m.group(1))
        elif ln.startswith("author "):
            author = ln[7:].strip()
        elif ln.startswith("\t") and cur_line is not None:
            if author == "Not Committed Yet":
                author = "(uncommitted)"
            out[cur_line] = author
    return out


def git_log_authors(root):
    try:
        r = subprocess.run(["git", "-C", root, "log", "--format=%an"],
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return Counter()
    return Counter(x for x in r.stdout.splitlines() if x.strip())


def creader_attach_authors(parsed_files, team_root):
    """Fill Func.authors from git blame when team_root is (inside) a git repo
    whose top level is not above the team folder."""
    root = git_root(team_root)
    team = os.path.realpath(team_root)
    # only trust a repo that belongs to the team (not e.g. the evaluator's own folder)
    if not root or not (root == team or root.startswith(team + os.sep)):
        return None
    for P in parsed_files:
        lines = blame_lines(P.path)
        for fn in P.funcs:
            for ln in range(fn.line, fn.close_line + 1):
                if ln in lines:
                    fn.authors[lines[ln]] += 1
    return git_log_authors(root)
