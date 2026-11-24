"""Teams for the judge tests: corpus teams, edited, in temp folders."""

import os
import tempfile

import gen
from judge import judge_team
from spell import spell_load_bank, spell_parse_dict
from subject import subject_read

TOOL = os.path.join(os.path.dirname(gen.RUSH02), "rush02", "tool")
with open(os.path.join(TOOL, "numbers.dict"), encoding="utf-8") as _fh:
    TEXT = _fh.read()
REFERENCE = {"text": TEXT, "entries": spell_parse_dict(TEXT)["entries"]}
BANK = spell_load_bank(os.path.join(TOOL, "spell", "bank"))


def judge_edited(edits=(), remove=(), approach=gen.DEFAULT, groups=None,
                 **subject_more):
    """Judge a corpus team after [(file, old, new)] edits. groups: only these
    bank groups are run."""
    files = gen.team_files(approach)
    files["numbers.dict"] = TEXT
    for name, old, new in edits:
        assert old in files[name], (name, old)
        files[name] = files[name].replace(old, new)
    for name in remove:
        del files[name]
    subject = subject_read(os.path.join(TOOL, "subject.txt"))
    subject.update(subject_more)
    bank = [e for e in BANK if groups is None or e["group"] in groups]
    with tempfile.TemporaryDirectory(prefix="r2-judge-") as tmp:
        team = os.path.join(tmp, "team")
        write(os.path.join(team, "ex00"), files)
        before = listing(team)
        work = os.path.join(tmp, "work")
        os.makedirs(work)
        result = judge_team(team, subject, bank, REFERENCE, work)
        assert listing(team) == before, "the team folder was changed"
    return result


def write(folder, files):
    os.makedirs(folder)
    for name, text in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(text)


def listing(folder):
    return sorted(os.path.join(d, f) for d, _, fs in os.walk(folder)
                  for f in fs)


def run_of(result, run_id):
    return next(r for r in result["runs"] if r["id"] == run_id)


def reasons(result):
    return " ".join(x for r in result["runs"] for x in r["reasons"])
