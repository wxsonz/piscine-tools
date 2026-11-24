"""What rush00 says in the terminal. See CONTRACT.md."""

import os
import sys

TTY = sys.stdout.isatty()
OK, BAD, WARN, DIM, BOLD, CYAN = "32", "31", "33", "2", "1", "36"


def terminal_color(code, s):
    return f"\033[{code}m{s}\033[0m" if TTY else str(s)


def terminal_subject(s):
    for k in ("dir", "files", "allowed", "flags", "function", "assign"):
        v = s.cfg[k]
        print(f"  {k:9}= {' '.join(v) if isinstance(v, list) else (v or '-')}")
    if not s.rushes:
        print(terminal_color(WARN, "  no rush sections — every rush will be self-checked only"))
    for n in sorted(s.rushes):
        d = s.derived[n]
        pat = d["pattern"]
        tile = " ".join("".join(r) for r in pat) if pat else "?"
        flag = terminal_color(OK, "generates tests") if d["generate"] else terminal_color(WARN, "examples only")
        print(f"  rush{n:02d}  [{tile}]  {len(d['valid_examples'])} example(s)  {flag}")
        for note in d["notes"]:
            print(terminal_color(WARN, f"          ! {note}"))


def terminal_team(team, report):
    vc, vt = team.verdict()
    col = {"ok": OK, "bad": BAD, "warn": WARN}[vc]
    rel = os.path.relpath(team.ex, team.path) if team.ex else "-"
    asg = f"rush{team.assigned:02d}" if team.assigned is not None else "?"
    print(f"\n{terminal_color(BOLD, '▸ ' + team.name)}  {terminal_color(col, vt)}  {terminal_color(DIM, rel + '/ · assigned ' + asg)}"
          + (terminal_color(DIM, f" ({team.assigned_why})") if team.assigned_why else ""))
    sym = {"ok": terminal_color(OK, "✓"), "bad": terminal_color(BAD, "✗"), "warn": terminal_color(WARN, "!"), "na": terminal_color(DIM, "–")}
    for label, st, _, text in team.checks:
        print(f"  {sym[st]} {label:44} {terminal_color(DIM, text[:110])}")
    for n, R in sorted(team.rush_results.items()):
        bad = [t for t in R["tests"] if t["ok"] is False and t["cat"] in ("subject", "core")]
        for t in bad[:4]:
            print(f"      {terminal_color(BAD, f'rush{n:02d}')} rush({t['x']}, {t['y']}): {t['why']}")
        edge = [t for t in R["tests"] if t["cat"] == "edge" and (t["got"] or t["crash"])]
        if edge:
            e = ", ".join(f"({t['x']},{t['y']})" for t in edge[:5])
            print(terminal_color(DIM, f"      rush{n:02d} edge cases with output/crash (informational): {e}"))
    print(f"  {terminal_color(CYAN, 'report')} {report}")
