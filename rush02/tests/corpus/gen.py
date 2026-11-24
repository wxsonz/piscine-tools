#!/usr/bin/env python3
"""Make the fake rush02 teams from parts/ (CONTRACT.md).

  python3 rush02/tests/corpus/gen.py [--out DIR]
"""

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")
RUSH02 = os.path.dirname(os.path.dirname(HERE))
REFERENCE = os.path.join(RUSH02, "tool", "numbers.dict")
DEFAULT = ("digits", "grow", "list", "groups", "build")
# team -> (check, load, store, convert, out)
TEAMS = {"c01": ("digits", "grow", "slots", "pad", "build"),
         "c02": ("digits", "byte", "list", "groups", "direct"),
         "c03": ("digits", "big", "array", "position", "build"),
         "c04": ("digits", "count", "list", "recursive", "build"),
         "c05": ("atoi", "byte", "array", "divide", "direct"),
         "c06": ("digits", "count", "slots", "groups", "direct")}
# bug team -> (file, old text, new text, how often)
BUGS = {
    # an empty group still says its scale
    "b1": ("convert.c", '!s_same(three, "000") && (!n_three',
           '(!s_same(three, "000") || *nb) && (!n_three'),
    # 11 -> ten one
    "b2": ("convert_more.c", "\tif (three[1] == '1')\n\t\tkey[1] = three[2];\n",
           ""),
    # `one` lost before hundred
    "b3": ("convert_more.c",
           "if (three[0] != '0' && (!n_key(d, out, key) || !n_key(d, out, "
           '"100")))',
           "if (three[0] != '0' && ((three[0] != '1' && !n_key(d, out, key))"
           '\n\t\t\t|| !n_key(d, out, "100")))'),
    # values not trimmed at the end
    "b4": ("store.c", "\twhile (len > start && line[len - 1] == ' ')\n"
           "\t\tlen--;\n", ""),
    # no newline at the end
    "b5": ("out.c", '\t\twrite(1, "\\n", 1);\n', ""),
    # the dictionary argument is ignored
    "b6": ("main.c", "path = argv[1];", 'path = "numbers.dict";'),
    # a malloc result never checked
    "b7": ("text.c", "\tnew = malloc(len + 1);\n\tif (new == NULL)\n"
           "\t\treturn (NULL);\n", "\tnew = malloc(len + 1);\n")}


def read(name):
    with open(os.path.join(PARTS, name), encoding="utf-8") as fh:
        return fh.read()


def team_files(approach):
    """-> {file name: text} of a team made of these five parts."""
    check, load, store, convert, out = approach
    header = read("rush.h").replace("@STORE_H@\n", read(f"store_{store}.h"))
    header = header.replace("@OUT_H@\n", read(f"out_{out}.h"))
    line = read("store_line.part").rstrip("\n")
    return {"Makefile": read("Makefile"), "rush.h": header,
            "main.c": read("main.c"), "text.c": read("text.c"),
            "check.c": read(f"check_{check}.c"),
            "load.c": read(f"load_{load}.c"),
            "store.c": read(f"store_{store}.c").replace("@LINE@", line),
            "store_more.c": read(f"store_{store}_more.c"),
            "convert.c": read(f"convert_{convert}.c"),
            "convert_more.c": read("convert_more.c"),
            "out.c": read(f"out_{out}.c")}


def bug_files(name):
    files = team_files(DEFAULT)
    path, old, new = BUGS[name]
    assert old in files[path], (name, path)
    files[path] = files[path].replace(old, new)
    return files


def day_one_files(name):
    """d1: does not build. d2: no ex00/. d3: printf. d4: no Makefile."""
    files = team_files(DEFAULT)
    if name == "d1":
        files["check.c"] = files["check.c"].replace("return (i > 0);",
                                                    "return (i > 0)")
    if name == "d3":
        files["out.c"] = files["out.c"].replace(
            "write(1, text, s_len(text));", 'printf("%s", text);').replace(
            '#include "rush.h"', '#include "rush.h"\n#include <stdio.h>')
    if name == "d4":
        del files["Makefile"]
    return files


def all_teams():
    """-> {team: {path in the team: text}}"""
    with open(REFERENCE, encoding="utf-8") as fh:
        reference = fh.read()
    teams = {name: team_files(approach) for name, approach in TEAMS.items()}
    teams.update({name: bug_files(name) for name in BUGS})
    teams.update({name: day_one_files(name)
                  for name in ("d1", "d2", "d3", "d4")})
    placed = {}
    for name, files in teams.items():
        top = "src" if name == "d2" else "ex00"
        placed[name] = {f"{top}/{path}": text for path, text in files.items()}
        placed[name][f"{top}/numbers.dict"] = reference
    return placed


def write_team(out, name, files):
    dest = os.path.join(out, name)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    for path, text in files.items():
        full = os.path.join(dest, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)
    # its own repo, two authors, fixed dates
    half = sorted(files)[:len(files) // 2]
    commit(dest, "alice", half, "first half")
    commit(dest, "bob", ["."], "the rest")


def commit(dest, who, paths, message):
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T10:00:00",
               GIT_COMMITTER_DATE="2026-01-01T10:00:00",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    git = ["git", "-C", dest, "-c", f"user.name={who}",
           "-c", f"user.email={who}@example.org"]
    subprocess.run(["git", "init", "-q", dest], check=True, env=env)
    subprocess.run(git + ["add", "--"] + paths, check=True, env=env)
    subprocess.run(git + ["commit", "-q", "-m", message], check=True, env=env)


def main(argv):
    out = os.path.join(RUSH02, "repo")
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    for name, files in sorted(all_teams().items()):
        write_team(out, name, files)
    print(f"{len(all_teams())} teams in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
