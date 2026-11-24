"""Clone or pull one git URL into a folder of teams. See CONTRACT.md."""

import os
import re
import subprocess

CLONE_TIMEOUT_S = 300
URL = re.compile(r"^(https?://|git@|ssh://|[\w.-]+@[\w.-]+:)")


def gitclone_is_url(text):
    return bool(URL.match(text))


def gitclone_name(url):
    """The team name a git URL stands for."""
    last = url.rstrip("/").split("/")[-1].split(":")[-1]
    return re.sub(r"\.git$", "", last)


def gitclone_fetch(repo_dir_abs, url, name):
    """Clone (or pull, when it exists) into repo_dir_abs/name -> an error
    text, "" when it worked. Never asks for a password."""
    # 1. clone, or pull what is already there
    dest = os.path.join(repo_dir_abs, name)
    os.makedirs(repo_dir_abs, exist_ok=True)
    cmd = ["git", "clone", "-q", "--", url, dest]
    if os.path.exists(dest):
        cmd = ["git", "-C", dest, "pull", "--ff-only", "-q"]
    # 2. run it, without a prompt
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=CLONE_TIMEOUT_S, errors="replace",
                              env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    except subprocess.TimeoutExpired:
        return "git: timed out"
    if done.returncode != 0:
        return "git: " + (done.stderr or done.stdout).strip()
    return ""
