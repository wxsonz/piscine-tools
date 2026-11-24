"""Judge one run against its bank entry (SHAPES "run"), and the sums over all
runs: groups, timing, diagnosis cases. Pure.
"""

import re

SHORT_CHARS = 60
JOINERS = re.compile(r"[-,]|\band\b")
DICT_GROUPS = ("subject", "numbers", "huge", "dict", "default")


def judge_run(entry, raw, subject):
    """raw: a turnin_run result -> a run (SHAPES)."""
    stdout = raw["stdout"].decode("utf-8", "replace")
    stderr = raw["stderr"].decode("utf-8", "replace")
    run = {"id": entry["id"], "group": entry["group"], "argv": entry["argv"],
           "expect": entry["expect"], "stdout": stdout, "stderr": stderr,
           "exit": raw["exit"], "signal": raw["signal"],
           "timed_out": raw["timed_out"], "time_ms": raw["time_ms"],
           "verdict": "pass", "reasons": [], "notes": [],
           "number": entry["number"], "text": entry["text"],
           "dict_as": entry["dict"]["as"] if entry["dict"] else None,
           "note": entry["note"], "words_ok": False, "bonus_syntax": False}
    if entry["text"] is not None:
        run["words_ok"] = stdout.split() == entry["text"].split()
        run["bonus_syntax"] = (not run["words_ok"]
                               and plain(stdout) == plain(entry["text"]))
    # 1. why it failed
    if raw["error"]:
        run["reasons"].append(f"could not start the program: {raw['error']}")
    elif raw["timed_out"]:
        run["reasons"].append(f"timed out after {entry['timeout_ms']} ms "
                              "(killed)")
    elif raw["over_cap"]:
        run["reasons"].append("printed more than 1 MB: stopped")
    elif raw["signal"]:
        run["reasons"].append(f"crashed: {raw['signal']}")
    elif entry["expect"] == "text":
        judge_text(run, subject)
    elif entry["expect"] == "error":
        judge_message(run, subject["error_text"], subject)
    elif entry["expect"] == "dicterr":
        judge_message(run, subject["dict_error_text"], subject)
    if stderr and entry["expect"] in ("text", "info"):
        run["notes"].append("printed on stderr: " + short(stderr))
    # 2. the verdict
    if entry["expect"] == "info":
        judge_info(run, subject)
    elif run["reasons"]:
        run["verdict"] = "fail"
    return run


def judge_text(run, subject):
    """The words of a number, one space between, one newline at the end."""
    want, stdout = run["text"], run["stdout"]
    # 1. exact, or right but for the bonus syntax
    if stdout == want + "\n":
        return
    if run["bonus_syntax"]:
        text = "right words, with the bonus syntax: " + short(stdout)
        if subject["bonus_syntax"] == "fail":
            run["reasons"].append(text)
        else:
            run["notes"].append(text)
        return
    # 2. no words at all
    for message in (subject["error_text"], subject["dict_error_text"]):
        if stdout == message or (stdout == "" and run["stderr"] == message):
            run["reasons"].append(f"printed {message.strip()} for a number "
                                  "the dictionary can say")
            return
    if stdout == "":
        run["reasons"].append("printed nothing")
        return
    # 3. wrong words, or wrong spacing
    if not run["words_ok"]:
        run["reasons"].append(first_difference(want, stdout))
    else:
        run["reasons"] += spacing_reasons(want, stdout)


def first_difference(want, stdout):
    wants, gots = want.split(), stdout.split()
    for i, word in enumerate(wants):
        if i >= len(gots):
            return f"stops before word {i + 1}: {word[:SHORT_CHARS]!r}"
        if gots[i] != word:
            return (f"word {i + 1}: want {word[:SHORT_CHARS]!r}, "
                    f"got {gots[i][:SHORT_CHARS]!r}")
    return f"extra after the last word: {short(' '.join(gots[len(wants):]))}"


def spacing_reasons(want, stdout):
    reasons = []
    if not stdout.endswith("\n"):
        reasons.append("no newline at the end")
    body = stdout.rstrip("\n")
    if stdout.endswith("\n\n"):
        reasons.append("more than one newline at the end")
    if "\n" in body:
        reasons.append("a newline between the words")
    if body.startswith(" "):
        reasons.append("a space before the first word")
    if body.endswith(" "):
        reasons.append("a space after the last word")
    if "  " in body.strip(" ") and "  " not in want:
        reasons.append("two spaces between words")
    if not reasons:
        reasons.append("spacing differs: want " + short(want)
                       + ", got " + short(stdout))
    return reasons


def judge_message(run, message, subject):
    """Exactly this message on stdout; on stderr per the subject."""
    stdout, stderr = run["stdout"], run["stderr"]
    word = message.strip()
    # 1. right
    if stdout == message:
        if stderr:
            run["notes"].append("also printed on stderr: " + short(stderr))
        return
    if stdout == "" and stderr == message:
        text = f"{word} printed on stderr (fd 2), not stdout"
        if subject["error_on_stderr"] == "fail":
            run["reasons"].append(text)
        else:
            run["notes"].append(text)
        return
    # 2. wrong: say how
    other = {subject["error_text"], subject["dict_error_text"]} - {message}
    if stdout in other or (stdout == "" and stderr in other):
        run["reasons"].append(f"printed {(stdout or stderr).strip()}, "
                              f"expected {word}")
    elif stdout == "" and stderr == "":
        run["reasons"].append(f"printed nothing, expected {word}")
    elif stdout.startswith(message):
        run["reasons"].append(f"extra output after {word}: "
                              + short(stdout[len(message):]))
    else:
        run["reasons"].append(f"printed {short(stdout or stderr)}, "
                              f"expected {word}")


def judge_info(run, subject):
    """What it did, in words: no pass, no fail."""
    stdout = run["stdout"] or run["stderr"]
    if run["reasons"]:
        said = run["reasons"]
    elif stdout in (subject["error_text"], subject["dict_error_text"]):
        said = ["printed " + stdout.strip()]
    elif run["words_ok"]:
        said = ["printed " + short(stdout) + " (a strict reading's words)"]
    elif stdout == "":
        said = ["printed nothing"]
    else:
        said = ["printed " + short(stdout)]
    run["verdict"] = "info"
    run["notes"] = said + run["notes"]
    run["reasons"] = []


def plain(text):
    """The words without `-`, `,` and `and` (the bonus syntax)."""
    return JOINERS.sub(" ", text).split()


def count_groups(runs):
    """-> {group: {"pass", "fail", "info"}} in run order."""
    groups = {}
    for run in runs:
        counts = groups.setdefault(run["group"],
                                   {"pass": 0, "fail": 0, "info": 0})
        counts[run["verdict"]] += 1
    return groups


def sum_timing(runs):
    if not runs:
        return {"slowest_id": None, "slowest_ms": None}
    slowest = max(runs, key=lambda r: r["time_ms"])
    return {"slowest_id": slowest["id"], "slowest_ms": slowest["time_ms"]}


def diagnosis_cases(runs, bank, reference_entries):
    """-> SHAPES "diagnosis case" list: finished runs that had to say a
    number. The bonus syntax and the spacing are not mistakes of this kind."""
    cases = []
    for run, entry in zip(runs, bank):
        if entry["group"] not in DICT_GROUPS or entry["expect"] != "text":
            continue
        if run["timed_out"] or run["signal"] or run["exit"] is None:
            continue
        got = " ".join(run["stdout"].split())
        want = " ".join(entry["text"].split())
        if run["bonus_syntax"]:
            got = want
        cases.append({"id": entry["id"], "number": entry["number"],
                      "as": entry["dict"]["as"] if entry["dict"] else None,
                      "entries": entry_words(entry, reference_entries),
                      "got": got, "expected": want})
    return cases


def entry_words(entry, reference_entries):
    """The dictionary of an entry, spaces inside values made single so words
    compare with split output."""
    if not entry["dict"]:
        return reference_entries
    words = {}
    for line in entry["dict"]["text"].split("\n"):
        key, colon, value = line.partition(":")
        if colon:
            words[key.strip()] = " ".join(value.split())
    return words


def short(text):
    return repr(text[:SHORT_CHARS]) + ("..." if len(text) > SHORT_CHARS else "")
