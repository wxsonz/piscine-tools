"""What the code reads as, against what the runs did: questions, not
verdicts. See CONTRACT.md."""


def crosscheck_notes(judge, detect):
    """-> [text]"""
    notes = []
    parts = detect["parts"]
    groups = judge["groups"]
    # 1. an integer can't hold the huge numbers
    if parts["convert"]["id"] == "convert.divide" and all_pass(groups, "huge"):
        notes.append("converting reads as integer division, but every huge "
                     "number passes: check")
    # 2. words in the code can't follow an edited dictionary
    if parts["load"]["id"] == "load.code" and all_pass(groups, "default"):
        notes.append("the words read as written in the code, but an edited "
                     "numbers.dict is followed: check")
    return notes


def all_pass(groups, name):
    counts = groups.get(name)
    return bool(counts and counts["pass"] and not counts["fail"])
