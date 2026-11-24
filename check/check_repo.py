"""What the rules look at: the folders with a job, their files and contracts.
See CONTRACT.md. Reads the working tree and `git ls-files`; changes nothing.
"""

import ast
import os
import re
import subprocess
from collections import namedtuple

# folders that hold jobs; a job folder is a direct child with a .py inside
# ("" = the repo root). Each entry: (where the jobs are, where their tests are)
JOB_ROOTS = [("", "tests"), ("rush00/tool", "rush00/tests"),
             ("rush01/tool", "rush01/tests"), ("rush02/tool", "rush02/tests")]
NOT_JOBS = {"tests", "decisions", "rush00", "rush01", "rush02", "repo",
            "reports", "www", "look"}
KIND = re.compile(r"^Kind: (core|edge|shell)(?:, except ([\w., ]+))?", re.M)

Folder = namedtuple("Folder", "name path tests contract kind exceptions files")
# path, tests: relative to the repo; files: [Source]
Source = namedtuple("Source", "path name text tree error")
Repo = namedtuple("Repo", "root folders tracked")


def check_open_repo(root_abs):
    """The repo as the rules read it."""
    folders = []
    # 1. every job folder of every root
    for where, tests in JOB_ROOTS:
        top = os.path.join(root_abs, where)
        if not os.path.isdir(top):
            continue
        for name in sorted(os.listdir(top)):
            path = os.path.join(where, name)
            if is_job(root_abs, name, path):
                folders.append(read_folder(root_abs, path,
                                           os.path.join(tests, name)))
    # 2. what git holds
    return Repo(root_abs, folders, tracked_files(root_abs))


def is_job(root_abs, name, path):
    full = os.path.join(root_abs, path)
    if name in NOT_JOBS or name.startswith(".") or not os.path.isdir(full):
        return False
    return any(f.endswith(".py") for f in os.listdir(full))


def read_folder(root_abs, path, tests):
    full = os.path.join(root_abs, path)
    contract = read_text(os.path.join(full, "CONTRACT.md"))
    kind = KIND.search(contract)
    exceptions = set()
    if kind and kind.group(2):
        exceptions = {x.strip() for x in kind.group(2).split(",")}
    files = [read_source(root_abs, os.path.join(path, f))
             for f in sorted(os.listdir(full)) if f.endswith(".py")]
    return Folder(os.path.basename(path), path, tests, contract,
                  kind.group(1) if kind else "", exceptions, files)


def read_source(root_abs, path):
    text = read_text(os.path.join(root_abs, path))
    try:
        # 42's iMac runs Python 3.10
        tree = ast.parse(text, path, feature_version=(3, 10))
    except SyntaxError as e:
        return Source(path, os.path.basename(path), text, ast.Module([], []),
                      f"{path}:{e.lineno}: {e.msg}")
    return Source(path, os.path.basename(path), text, tree, "")


def read_text(path_abs):
    if not os.path.isfile(path_abs):
        return ""
    with open(path_abs, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def tracked_files(root_abs):
    """Files git holds or would hold: tracked, plus new and not ignored."""
    done = subprocess.run(["git", "-C", root_abs, "ls-files", "-z", "--cached",
                           "--others", "--exclude-standard"],
                          capture_output=True, text=True)
    return [p for p in done.stdout.split("\0")
            if p and os.path.lexists(os.path.join(root_abs, p))]
