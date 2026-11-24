"""Put the rules' hits into the detect result (SHAPES). Never raises."""

import os

from creader import creader_attach_authors
from cteam import cteam_ask, cteam_read

from .detect_catalog import PARTS, catalog_by_id, catalog_part_questions
from .detect_context import context_make
from .detect_facts import facts_make
from .detect_hits import ev, where
from .detect_rules_input import RULES_CHECK, RULES_LOAD
from .detect_rules_output import (RULES_CONVERT, RULES_CONVERT_ALSO,
                                  RULES_PRINT)
from .detect_rules_store import RULES_STORE

RULES = {"check": RULES_CHECK, "load": RULES_LOAD, "store": RULES_STORE,
         "convert": RULES_CONVERT, "print": RULES_PRINT}
EVIDENCE_CAP = 5


def detect_team(team_dir_abs, ex_dir):
    """-> detect result. A crash becomes `error`, every part unrecognized."""
    try:
        return verdict_team(team_dir_abs, ex_dir)
    except Exception as e:  # untrusted code: whatever the input, no crash
        return verdict_failed(f"detection crashed: {type(e).__name__}: {e}")


def verdict_team(team_dir_abs, ex_dir):
    # 1. read; a project with nothing readable is an error, not a guess
    team, problems = cteam_read(team_dir_abs, ex_dir, with_folders=True)
    if problems:
        return verdict_failed("; ".join(problems))
    if not team["funcs"]:
        return verdict_failed("no C function found")
    # 2. every rule of every part
    cx = context_make(team)
    facts = facts_make(cx)
    parts = {}
    for part in PARTS:
        hits = [h for h in (rule(cx) for rule in RULES[part]) if h]
        also = []
        if part == "convert":
            also = [h for h in (rule(cx) for rule in RULES_CONVERT_ALSO) if h]
        parts[part] = verdict_part(cx, part, hits, also, facts[part])
    return {"parts": parts, "project": verdict_project(team), "error": None}


def verdict_part(cx, part, hits, also, facts):
    """The best hit, the 'also' ones with it, 2-5 evidence lines."""
    # 1. the main one
    ordered = sorted(hits, key=lambda h: -h["score"])
    if not ordered and not also:
        return verdict_unrecognized(part, fallback(cx, part), facts)
    used = ordered[:1] + also
    main, others = used[0], used[1:]
    # 2. evidence and places, no line twice
    evidence = []
    places = []
    for one in used:
        for e in one["evidence"]:
            known = {(x["file"], x["line"]) for x in evidence}
            if (e["file"], e["line"]) not in known \
                    and len(evidence) < EVIDENCE_CAP:
                evidence.append(e)
        places += [w for w in one["where"] if w not in places]
    if len(evidence) < 2:
        owner = next(f for f in cx["team"]["funcs"]
                     if where(f) == places[0])
        evidence.append(ev(owner, owner["line"],
                           "the function where this happens"))
    # 3. the verdict, with the catalog's text
    entry = catalog_by_id()[main["id"]]
    confidence = "clear" if main["support"] else "likely"
    questions = list(entry["questions"])
    explain = entry["explain"]
    for one in others:
        other = catalog_by_id()[one["id"]]
        confidence = "mix"
        questions.append(other["questions"][0])
        explain += f" With: {other['name']}."
    if len(ordered) > 1 and ordered[1]["score"] == ordered[0]["score"]:
        confidence = "likely"
    return {"id": main["id"], "name": entry["name"], "tier": None,
            "confidence": confidence, "also": [h["id"] for h in others],
            "where": places, "evidence": evidence, "facts": facts,
            "explain": explain, "questions": questions}


def verdict_unrecognized(part, places, facts):
    look = "no function to point at"
    if places:
        look = f"look at {places[0]['func']}() in {places[0]['file']}"
    return {"id": None, "name": "unrecognized", "tier": None,
            "confidence": "unrecognized", "also": [], "where": places,
            "evidence": [], "facts": facts,
            "explain": f"No catalog entry matches this code: {look}.",
            "questions": catalog_part_questions(part)}


def fallback(cx, part):
    """The most likely function for a part."""
    picks = {"check": cx["arg"], "load": cx["reads"], "store": cx["key"],
             "convert": cx["convert"], "print": cx["convert"]}[part]
    if not picks:
        picks = [cx["main"]] if cx["main"] else cx["team"]["funcs"]
    return [where(picks[0])]


def verdict_failed(message):
    project = {"globals": [], "structs": [], "defines": [], "functions": 0,
               "longest": None, "never_freed": False, "bonus": False,
               "authors": None, "commits": None, "ask": []}
    return {"parts": {p: verdict_unrecognized(p, [], []) for p in PARTS},
            "project": project, "error": message}


def verdict_project(team):
    """The project strip: globals, structs, sizes, memory, authors, lines to
    ask about."""
    funcs = team["funcs"]
    longest = max(funcs, key=lambda f: f["nlines"])
    calls = {c["name"] for f in funcs for c in f["calls"]}
    authors, commits = verdict_authors(team)
    return {"globals": [{"file": g["file"], "line": g["line"],
                         "text": g["text"]} for g in team["globals"]],
            "structs": [{"file": s["file"], "line": s["line"],
                         "name": s["name"]} for s in team["structs"]],
            "defines": [{"file": d["file"], "line": d["line"],
                         "name": d["name"], "value": d["value"]}
                        for d in team["define_list"]],
            "functions": len(funcs),
            "longest": {"name": longest["name"], "file": longest["file"],
                        "lines": longest["nlines"]},
            "never_freed": "malloc" in calls and "free" not in calls,
            "bonus": False, "authors": authors, "commits": commits,
            "ask": cteam_ask(team)}


def verdict_authors(team):
    """Percent of function lines per author, and the commit count."""
    if not os.path.isdir(team["dir"]):
        return None, None
    log = creader_attach_authors(team["parsed"], team["dir"])
    if log is None:
        return None, None
    lines = {}
    for parsed in team["parsed"]:
        for fn in parsed.funcs:
            for name, count in fn.authors.items():
                lines[name] = lines.get(name, 0) + count
    total = sum(lines.values())
    shares = {name: round(100 * n / total) for name, n in sorted(lines.items())}
    return shares, sum(log.values())
