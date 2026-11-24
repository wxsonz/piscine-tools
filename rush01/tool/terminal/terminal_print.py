"""What rush01 says in the terminal. See CONTRACT.md."""

GROUP_LABELS = {"evalsheet": "eliminatory"}


def terminal_report(r):
    j, d = r["judge"], r["detect"]
    print(f"\n== {r['team']}")
    # 0. the eval sheet's stops come first
    for s in j.get("stops", []):
        head = "STOP " if s["level"] == "stop" else "check"
        print(f"  {head}  {s['text']}\n          sheet: {s['sheet']}")
    # 1. build and checks
    if not j["built"]:
        print("  build   FAILED:", (j["build_log"].strip().splitlines() or ["?"])[0])
    else:
        print("  build   ok")
    names = sorted({x["name"] for x in j["forbidden"]["names"]})
    print("  forbid ", " ".join(names) if names else "none",
          *(f"\n          note: {n}" for n in j["forbidden"]["notes"]))
    nm = j["norm"]
    norm_text = "skipped: " + nm["note"]
    if nm["ran"]:
        norm_text = "ok" if nm["ok"] else f"{len(nm['errors'])} error(s)"
    print("  norm   ", norm_text,
          f"({nm['note']})" if nm["ran"] and nm["note"] else "")
    # 2. runs
    groups = sorted(j["groups"].items(), key=lambda gc: gc[0] != "evalsheet")
    for g, c in groups:
        print(f"  {GROUP_LABELS.get(g, g):12} pass {c.get('pass', 0):3}  fail {c.get('fail', 0):3}"
              + (f"  info {c['info']}" if c.get("info") else ""))
    b = j.get("bonus")
    if b and b["sizes"]:
        size = f"up to {b['largest_n']}x{b['largest_n']}" if b["largest_n"] else "none"
        print(f"  bonus        {size}" + (f"  ({b['note']})" if b["note"] else ""))
    m = j.get("malloc_fail") or {}
    if m.get("ran") and m.get("mallocs"):
        tried = len(m["tries"])
        print(f"  malloc fail  {len(m['crashes'])} of {tried} broke"
              + (f" (malloc #{', #'.join(map(str, m['crashes']))}): Crash (sheet)"
                 if m["crashes"] else ""))
    elif m.get("note"):
        print(f"  malloc fail  {m['note']}")
    best = (j.get("diagnosis") or {}).get("best")
    if best:
        print(f"  diagnosis: {best['explains']} of {best['failures']} failures fit: {best['text']}")
    for f in j["sanitizer"]["findings"]:
        print(f"  sanitizer: {f['case']}: {f['kind']}")
    # 3. the four parts
    for part in ("parse", "data", "solve", "print"):
        v = d["parts"][part]
        tier = f" (tier {v['tier']})" if v.get("tier") is not None else ""
        also = f" + {', '.join(v['also'])}" if v.get("also") else ""
        print(f"  {part:6} {v['name']}{tier}{also}  [{v['confidence']}]")
    for n in r["cross_check"]:
        print("  check: ", n)
    if d.get("error"):
        print("  detect error:", d["error"])
    sub = r["subject"]
    if sub.get("sheet_binary") and sub["sheet_binary"] != sub["binary"]:
        print(f"  note: the sheet runs ./{sub['sheet_binary']}; the subject "
              f"builds {sub['binary']} (used here)")


def terminal_explain(r):
    for part in ("parse", "data", "solve", "print"):
        v = r["detect"]["parts"][part]
        print(f"\n## {part}: {v['name']}  [{v['confidence']}]")
        if v.get("explain"):
            print("  " + v["explain"])
        for w in v["where"]:
            print(f"  where: {w['func']}() in {w['file']}:{w['line']}")
        for e in v["evidence"]:
            print(f"  {e['file']}:{e['line']}  {e['text']}\n      -> {e['why']}")
        for f in v["facts"]:
            print(f"  fact: {f['text']}")
        for q in v["questions"]:
            print(f"  ask: {q}")
    ask = r["detect"]["project"].get("ask") or []
    if ask:
        print("\n## lines to ask about (eval sheet: Explanation)")
    for a in ask:
        print(f"  {a['kind']:9} {a['file']}:{a['line']}  {a['text']}\n      -> {a['why']}")


def terminal_solution(res):
    """The reference answer(s) of `rush01 solve`."""
    many = len(res["solutions"]) > 1
    if not res["solutions"]:
        print("no solution (a correct program prints Error)")
    for i, g in enumerate(res["solutions"]):
        print(f"solution {i + 1}:" if many else "solution:")
        print("\n".join(" ".join(map(str, row)) for row in g))
    print(f"({res['nodes']} nodes{', more than one solution' if many else ''})")
