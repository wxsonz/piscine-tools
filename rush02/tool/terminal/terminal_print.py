"""What rush02 says in the terminal. See CONTRACT.md."""

PARTS = ("check", "load", "store", "convert", "print")


def terminal_report(report):
    j, d = report["judge"], report["detect"]
    if report["notice"]:
        print(report["notice"])
    print(f"\n== {report['team']}")
    # 1. what stops, what to check
    for s in j["stops"]:
        head = "STOP " if s["level"] == "stop" else "check"
        print(f"  {head}  {s['text']}\n          subject: {s['sheet']}")
    # 2. build and checks
    print("  build  ", "ok" if j["built"] else "FAILED")
    names = sorted({x["name"] for x in j["forbidden"]["names"]})
    print("  forbid ", " ".join(names) or "none")
    norm = j["norm"]
    text = "skipped: " + norm["note"]
    if norm["ran"]:
        text = "ok" if norm["ok"] else f"{len(norm['errors'])} error(s)"
    print("  norm   ", text)
    if j["make"]:
        print_make(j["make"])
    if j["dict"]["note"]:
        print("  note   ", j["dict"]["note"])
    # 3. runs
    for group, c in j["groups"].items():
        info = f"  info {c['info']}" if c["info"] else ""
        print(f"  {group:9} pass {c['pass']:3}  fail {c['fail']:3}{info}")
    print_rest(j)
    # 4. the parts
    for part in PARTS:
        v = d["parts"][part]
        also = f" + {', '.join(v['also'])}" if v["also"] else ""
        print(f"  {part:8} {v['name']}{also}  [{v['confidence']}]")
    for note in report["cross_check"]:
        print("  check:  ", note)
    if d["error"]:
        print("  detect error:", d["error"])


def print_make(make):
    facts = []
    if make["relinks"]:
        facts.append("relinks for nothing")
    if make["left"]:
        facts.append("fclean leaves " + ", ".join(make["left"][:4]))
    if make["note"]:
        facts.append(make["note"])
    print("  make   ", "; ".join(facts) or "ok")


def print_rest(j):
    bonus = j["bonus"]
    found = []
    if bonus["stdin"] != "none":
        found.append("`-` " + bonus["stdin"])
    if bonus["syntax"]:
        found.append("syntax " + " ".join(bonus["syntax"]))
    if bonus["dicts"]:
        found.append("dictionaries " + " ".join(bonus["dicts"]))
    if found:
        print("  bonus  ", "; ".join(found), bonus["note"])
    m = j["malloc_fail"]
    if m["ran"] and m["mallocs"]:
        print(f"  malloc   {len(m['crashes'])} of {len(m['tries'])} made to "
              "fail broke it")
    for f in j["sanitizer"]["findings"]:
        print(f"  sanitizer: {f['case']}: {f['kind']}")
    best = (j["diagnosis"] or {}).get("best")
    if best:
        print(f"  diagnosis: {best['explains']} of {best['failures']} "
              f"failures fit: {best['text']}")


def terminal_explain(report):
    for part in PARTS:
        v = report["detect"]["parts"][part]
        print(f"\n## {part}: {v['name']}  [{v['confidence']}]")
        print("  " + v["explain"])
        for e in v["evidence"]:
            print(f"  {e['file']}:{e['line']}  {e['text']}\n      -> {e['why']}")
        for f in v["facts"]:
            print(f"  fact: {f['text']}")
        for q in v["questions"]:
            print(f"  ask: {q}")
    for a in report["detect"]["project"]["ask"]:
        print(f"  {a['kind']:9} {a['file']}:{a['line']}  {a['text']}\n"
              f"      -> {a['why']}")


def terminal_say(number, text):
    if text is None:
        print(f"{number}: the reference dictionary can't say it: "
              "Dict Error is right")
    else:
        print(text)
