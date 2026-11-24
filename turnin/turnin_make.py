"""Build a Makefile project: the subject's own make commands, then again with
extra compiler flags. The extra flags go through stand-ins for cc, gcc and
clang put first in PATH, so the team's Makefile runs as it is.
"""

import os
import shutil

from .turnin_build import turnin_first_error
from .turnin_process import turnin_run

MAKE_MS = 120_000
MAKE_LOG_CAP = 8000
COMPILERS = ("cc", "gcc", "clang")
STAND_IN = """#!/bin/sh
printf '%s\\n' "{name} $*" >> '{log}'
for arg in "$@"; do
	case "$arg" in
	-c|-E|-S|-M|-MM) exec '{real}' "$@" {compile_flags} ;;
	esac
done
exec '{real}' "$@" {compile_flags} {link_flags}
"""


def turnin_make(ex_abs, commands, binary, env=None):
    """Run each make command (a list of words) in ex_abs -> (built, log).
    Built: the last one exits 0 and the binary is there. A binary the team
    handed in is removed first."""
    out_abs = os.path.join(ex_abs, binary)
    logs = []
    # 1. never run a binary the team handed in
    if os.path.lexists(out_abs):
        os.remove(out_abs)
    # 2. the commands, in order; only the last one's exit counts
    done = None
    for command in commands:
        done = turnin_run(command, ex_abs, MAKE_MS, env=env)
        text = (done["stdout"] + done["stderr"]).decode("utf-8", "replace")
        logs.append("$ " + " ".join(command) + "\n" + text)
        if done["error"]:
            return False, f"could not start {command[0]}: {done['error']}"
        if done["timed_out"]:
            return False, f"{' '.join(command)} timed out"
    log = "\n".join(logs)[:MAKE_LOG_CAP]
    if done["exit"] == 0 and os.path.isfile(out_abs):
        return True, log
    # 3. why not
    if done["exit"] == 0:
        return False, f"make worked but made no {binary}\n\n" + log
    return False, (turnin_first_error(log) or "make failed") + "\n\n" + log


def turnin_make_env(work_abs, compile_flags, link_flags):
    """-> (env for turnin_make, path of the log of compiler calls). The
    flags are lists; link flags are added when a program is linked."""
    bin_abs = os.path.join(work_abs, "stand-in")
    log_abs = os.path.join(work_abs, "compiler-calls.log")
    os.makedirs(bin_abs, exist_ok=True)
    for name in COMPILERS:
        real = shutil.which(name)
        if real is None:
            continue
        path = os.path.join(bin_abs, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(STAND_IN.format(name=name, real=real, log=log_abs,
                                     compile_flags=" ".join(compile_flags),
                                     link_flags=" ".join(link_flags)))
        os.chmod(path, 0o755)
    with open(log_abs, "w", encoding="utf-8"):
        pass
    path_value = bin_abs + os.pathsep + os.environ.get("PATH", "")
    return dict(os.environ, PATH=path_value), log_abs
