"""What the subject makes of the judge result: its "score of 0" stops, what
to check, the bonuses. Pure. No eval sheet has been seen (decisions/001).
"""

from .judge_verdict import JOINERS

EXAMPLES = "subject"
NOT_MANDATORY = ("edge", "dictedge", "bonus")


def judge_stops(result, subject):
    """-> [{"key", "level", "text", "sheet"}]. level "stop": the subject says
    0, or there is nothing to judge; "check": the evaluator decides."""
    stops = []
    files = result["files"]
    want = subject["turn_in_dir"]
    # 1. the turn-in
    if files["no_ex_dir"]:
        stops.append(stop("no_ex_dir", "stop", f"no {want}/ folder",
                          f"Turn-in directory: {want}/"))
    if files["no_makefile"]:
        stops.append(stop("no_makefile", "stop", "no Makefile",
                          "You must submit a Makefile, which will compile "
                          "your project using the rules $NAME, clean and "
                          "fclean."))
    if not files["sources"]:
        stops.append(stop("no_sources", "stop", "no .c file", "Files to turn "
                          "in: Makefile and all the necessary files"))
    # 2. norm
    norm = result["norm"]
    if norm["ran"] and not norm["ok"]:
        stops.append(stop("norm", "stop",
                          norm["note"] or f"{len(norm['errors'])} norm error(s)",
                          "you will receive a score of 0 if there is a norm "
                          "error."))
    # 3. files nobody asked for
    if files["flagged"]:
        names = ", ".join(f"{f['path']} ({f['why']})"
                          for f in files["flagged"][:6])
        more = len(files["flagged"]) - 6
        stops.append(stop("files", "check",
                          names + (f" and {more} more" if more > 0 else ""),
                          "Submit only the files requested by the subject of "
                          "this project."))
    # 4. it must build
    if files["sources"] and not files["no_makefile"] and not result["built"]:
        first = (result["build_log"].strip().splitlines() or ["?"])[0]
        stops.append(stop("build", "stop", "does not build: " + first[:160],
                          "If your program does not compile, you will receive "
                          "a score of 0."))
    # 5. allowed functions
    names = sorted({x["name"] for x in result["forbidden"]["names"]})
    if names:
        stops.append(stop("forbidden", "check", "calls " + ", ".join(names),
                          "Allowed functions: "
                          + ", ".join(subject["allowed"])))
    # 6. the subject's own examples
    failed = [r["id"] for r in result["runs"]
              if r["group"] == EXAMPLES and r["verdict"] == "fail"]
    if failed:
        stops.append(stop("examples", "check", "the subject's own examples "
                          "fail: " + ", ".join(failed),
                          "Example, in the subject"))
    return stops


def judge_bonus(result, subject):
    """-> the "bonus" part: what is there, and whether it can count."""
    bonus = {"stdin": "none", "syntax": [], "dicts": [], "counted": False,
             "note": ""}
    # 1. `-`: numbers on standard input
    for run in result["runs"]:
        if run["group"] == "bonus" and run["words_ok"]:
            bonus["stdin"] = "pass" if lines_ok(run) else "fail"
    # 2. `-`, `,`, `and` in right answers
    used = {m for run in result["runs"] if run["bonus_syntax"]
            for m in JOINERS.findall(run["stdout"])}
    bonus["syntax"] = sorted(used)
    # 3. other dictionaries (another language)
    bonus["dicts"] = [p for p in all_dicts(result)
                      if not p.endswith("/" + subject["dict_name"])]
    # 4. counted only when all that is mandatory passes
    stops = [s["key"] for s in result["stops"] if s["level"] == "stop"]
    failing = [r["id"] for r in result["runs"] if r["verdict"] == "fail"
               and r["group"] not in NOT_MANDATORY]
    if stops:
        bonus["note"] = "not counted: " + ", ".join(stops)
    elif failing or not result["runs"]:
        bonus["note"] = "not counted: the mandatory part does not fully pass"
    else:
        bonus["counted"] = True
    return bonus


def lines_ok(run):
    return run["stdout"] == run["text"] + "\n"


def all_dicts(result):
    return result["files"].get("dicts", [])


def stop(key, level, text, words):
    return {"key": key, "level": level, "text": text, "sheet": words}
