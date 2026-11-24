"""The static HTML report of a team, and the index of all teams."""

import re

from creader import creader_build_graph, creader_walk
from cview import (PALETTE, cview_esc, cview_fn_anchor, cview_function_card,
                   cview_page, cview_source_html, cview_svg_graph)
from judge import PROBE, judge_crash_text, judge_file_id, judge_rows
from subject import subject_render

EXTRA_CSS = r"""
.verdict{font-size:12px;padding:5px 16px;margin-bottom:8px}
.kv{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.tabs button{font:600 12.5px var(--mono);padding:4px 12px}
.tabs button.on{background:var(--ink);color:var(--bg)}
.tabs button .s{margin-left:6px}
.tiles{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start;margin:4px 0 14px}
.tile{display:grid;grid-template-columns:repeat(3,30px);gap:3px}
.tile span{display:flex;align-items:center;justify-content:center;height:30px;background:var(--code);border:1px solid var(--line);border-radius:7px;font:700 16px var(--mono)}
.tile span.bad{background:color-mix(in srgb,var(--bad) 30%,transparent)}
.tilebox .cap{font-size:11px;color:var(--dim);margin-top:4px;text-transform:uppercase;letter-spacing:.05em}
.tests{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.tcase{background:var(--glass);border:1px solid var(--line);border-radius:14px;padding:10px 12px;min-width:0;box-shadow:inset 0 1px 0 var(--rim)}
.tcase.bad{border-color:color-mix(in srgb,var(--bad) 60%,var(--line))}
.tcase.wide{grid-column:1/-1}
.th{display:flex;gap:8px;align-items:baseline;margin-bottom:4px}
.th code{font-weight:700}
.th .cat{margin-left:auto;font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--dim)}
.why{font-size:12px;color:var(--bad);margin:2px 0 4px}
.grids{display:flex;flex-wrap:wrap;gap:12px}
.gridbox{min-width:0;max-width:100%}
.gridbox .cap{font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em}
.grid{font-size:13px;line-height:1.15;background:var(--code);border:1px solid var(--line);border-radius:8px;padding:6px 8px;overflow:auto;max-height:340px;white-space:pre}
.grid.small{font-size:6px;line-height:1}
.grid .sp{color:color-mix(in srgb,var(--dim) 45%,transparent)}
.grid .eol{color:color-mix(in srgb,var(--dim) 60%,transparent)}
.grid .b{background:color-mix(in srgb,var(--bad) 45%,transparent);color:var(--ink);border-radius:2px}
.grid .m{background:color-mix(in srgb,var(--warn) 40%,transparent);border-radius:2px}
.grid .np{color:var(--bad)}
.empty{font-size:12px;color:var(--dim);font-style:italic}
ol.qs li{margin:6px 0}
.subnote{font-size:12px;color:var(--dim);margin:6px 0}
.cons{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.cons .tilebox .cap{max-width:220px}
"""


def grid_html(text, other=None, role="got", crop=None):
    """Render text as a char grid. other: the text to compare against (marks cells)."""
    rows = judge_rows(text)
    orows = judge_rows(other) if other is not None else None
    r0, r1, c0, c1 = crop or (0, len(rows), 0, max((len(r) for r in rows), default=0))
    out = []
    for ri in range(r0, min(r1, len(rows))):
        row = rows[ri]
        orow = orows[ri] if orows is not None and ri < len(orows) else None
        cells = []
        for ci in range(c0, min(c1, len(row))):
            ch = row[ci]
            disp, cls = ch, ""
            if ch == " ":
                disp, cls = "·", "sp"
            elif not ch.isprintable():
                disp, cls = "?", "np"
            if orows is not None and (orow is None or ci >= len(orow) or orow[ci] != ch):
                cls = "b" if role == "got" else "m"
            cells.append(f'<span class="{cls}">{cview_esc(disp)}</span>' if cls else cview_esc(disp))
        last = ri == len(rows) - 1
        eol = "" if (last and not text.endswith("\n")) else '<span class="eol">$</span>'
        out.append("".join(cells) + eol)
    return "\n".join(out)


def test_card(t):
    x, y, cat = t["x"], t["y"], t["cat"]
    ok = t["ok"]
    st = '<span class="st ok">✓</span>' if ok else '<span class="st bad">✗</span>'
    if cat == "edge" and not ok:
        st = '<span class="st warn">!</span>'
    got, exp = t["got"], t["exp"]
    big = y > 30 or x > 60
    cls = "tcase" + (" bad" if not ok and cat != "edge" else "") + (" wide" if big and not ok else "")
    head = (f'<div class="th"><code>rush({x}, {y})</code>{st}'
            f'<span class="cat">{cview_esc(cat)}</span></div>')
    why = f'<div class="why">{cview_esc(t["why"])}</div>' if t["why"] else ""
    if cat == "stress":
        body = (f'<div class="subnote">{t["size"]:,} bytes printed'
                + (", matches" if ok else "") + "</div>")
        return f'<div class="{cls}">{head}{why}{body}</div>'
    if not got:
        body = '<div class="empty">(no output)</div>'
        return f'<div class="{cls}">{head}{why}{body}</div>'
    crop = None
    if big:
        if ok:
            body = (f'<div class="grid small">{grid_html(got)}</div>')
            return f'<div class="{cls}">{head}{body}</div>'
        e, g = judge_rows(exp or ""), judge_rows(got)
        fr = next((i for i in range(max(len(e), len(g)))
                   if (e[i] if i < len(e) else None) != (g[i] if i < len(g) else None)), 0)
        fc = 0
        if fr < len(e) and fr < len(g):
            fc = next((i for i in range(max(len(e[fr]), len(g[fr])))
                       if (e[fr][i:i + 1]) != (g[fr][i:i + 1])), 0)
        crop = (max(fr - 3, 0), fr + 6, max(fc - 12, 0), fc + 40)
    if ok or exp is None:
        body = f'<div class="grids"><div class="gridbox"><div class="grid">{grid_html(got, crop=crop)}</div></div></div>'
    else:
        note = (f'<div class="subnote">showing rows {crop[0] + 1}–{crop[1]}, cols {crop[2] + 1}–{crop[3]} '
                f'around the first difference</div>' if crop else "")
        eg = (f'<div class="grid">{grid_html(exp, got, "exp", crop)}</div>' if exp
              else '<div class="empty">(no output)</div>')
        body = (f'{note}<div class="grids"><div class="gridbox"><div class="cap">expected</div>{eg}</div>'
                f'<div class="gridbox"><div class="cap">got</div>'
                f'<div class="grid">{grid_html(got, exp, "got", crop)}</div></div></div>')
    return f'<div class="{cls}">{head}{why}{body}</div>'


def tile(pat, other=None, cap=""):
    if not pat:
        return ""
    cells = []
    for r in range(3):
        for k in range(3):
            ch = pat[r][k]
            bad = other is not None and other[r][k] != ch
            cells.append(f'<span class="{"bad" if bad else ""}">{cview_esc("␣" if ch == " " else ch)}</span>')
    return f'<div class="tilebox"><div class="tile">{"".join(cells)}</div><div class="cap">{cview_esc(cap)}</div></div>'


def questions(team):
    qs = []
    funcs = [f for P in team.parsed for f in P.funcs]
    n = team.assigned
    if n is None:
        n = min(team.rush_results, default=None)
    R = team.rush_results.get(n) if n is not None else None
    entry = next((f for f in funcs if R and f.file == R["file"] and f.name == R["entry"]), None)
    if R:
        for t in [t for t in R["tests"] if t["ok"] is False and t["cat"] in ("subject", "core")][:3]:
            qs.append(f"<code>rush({t['x']}, {t['y']})</code> is wrong ({cview_esc(t['why'])}). "
                      "Ask them to trace it on paper and find the line.")
        edge = [t for t in R["tests"] if t["cat"] == "edge"]
        noisy = [t for t in edge if t["got"] or t["crash"]]
        if noisy:
            t = noisy[0]
            what = t["crash"] or f"prints {len(t['got'])} bytes"
            qs.append(f"<code>rush({t['x']}, {t['y']})</code> {cview_esc(what)}. What should happen for "
                      "x or y ≤ 0, and where does the code decide that?")
        elif entry:
            guard = [nd for nd in creader_walk(entry.outline) if nd["k"] == "if"
                     and re.search(r"(<=?\s*0|<\s*1|==\s*0)", nd["branches"][0][1])]
            if guard:
                qs.append(f"Show me the check that stops <code>rush(0, 5)</code> in "
                          f"<code>{cview_esc(entry.name)}</code> (line {guard[0]['line']}). "
                          "Why <code>" + cview_esc(guard[0]["branches"][0][1]) + "</code>?")
    loops = [(f, nd) for f in funcs for nd in creader_walk(f.outline) if nd["k"] == "loop"]
    for f, nd in loops[:3]:
        qs.append(f"In <code>{cview_esc(f.name)}</code> (line {nd['line']}): why "
                  f"<code>while ({cview_esc(nd['cond'])})</code>? What prints if the bound is off by one?")
    callers = {}
    for f in funcs:
        for cname in set(f.callees()):
            callers.setdefault(cname, set()).add(f.name)
    for f in funcs:
        cnt = sum(1 for g in funcs for cname, _ in g.calls if cname == f.name)
        if cnt >= 2 and f.name not in ("main", "ft_putchar"):
            qs.append(f"<code>{cview_esc(f.name)}</code> is called {cnt} times. What changes between those "
                      "calls, and why make it a separate function?")
            break
    for f in funcs:
        if f.name not in callers and f.name != "main" and not any(
                R2["entry"] == f.name for R2 in team.rush_results.values()):
            qs.append(f"<code>{cview_esc(f.name)}</code> ({cview_esc(f.file)}) is never called. Why is it there?")
    if any(f.authors for f in funcs):
        everyone = sorted({a for f in funcs for a in f.authors})
        asked = 0
        for f in sorted(funcs, key=lambda f: -f.nlines):
            if not f.authors or len(everyone) < 2:
                break
            top = f.authors.most_common(1)[0][0]
            other = next((a for a in everyone if a != top), None)
            if other:
                qs.append(f"Ask <b>{cview_esc(other)}</b> to explain <code>{cview_esc(f.name)}</code> "
                          f"(mostly written by {cview_esc(top)}).")
                asked += 1
            if asked >= 3:
                break
    qs.append("Edit <code>main.c</code> live to <code>rush(123, 42)</code>, then <code>rush(1, 1)</code>, and "
              f"recompile with <code>{cview_esc(' '.join(team.cfg['flags']))}</code>.")
    qs.append("How does <code>ft_putchar</code> get a char on screen? What are the 3 arguments of "
              "<code>write</code>?")
    return qs


def report_html(team, made_at):
    v_cls, v_txt = team.verdict()
    files = sorted({P.name for P in team.parsed})
    colors = {f: PALETTE[i % len(PALETTE)] for i, f in enumerate(files)}
    funcs = [f for P in team.parsed for f in P.funcs]
    known = {}
    for f in funcs:
        known.setdefault(f.name, cview_fn_anchor(f))
    entries = {(R["file"], R["entry"]) for R in team.rush_results.values() if R["entry"]}
    called = {cname for f in funcs for cname in f.callees()}
    flags = {}
    for f in funcs:
        fl = set()
        if (f.file, f.name) in entries or f.name == "main":
            fl.add("entry")
        elif f.name not in called:
            fl.add("dead")
        if f.nlines > 25:
            fl.add("over")
        flags[f.id] = fl

    parts = []
    assigned = (f"rush{team.assigned:02d} <span class=dim>({cview_esc(team.assigned_why)})</span>"
                if team.assigned is not None else
                '<span class="st warn">unknown</span> <span class=dim>— pass --rush N or --leader LOGIN</span>')
    parts.append(f'<header class="top"><h1>{cview_esc(team.name)}</h1>'
                 f'<span class="pill verdict {v_cls}">{cview_esc(v_txt)}</span>'
                 f'<div class="kv"><span>assigned: {assigned}</span>'
                 f'<span class="dim">{cview_esc(team.path)}</span>'
                 f'<span class="dim">{made_at}</span>'
                 f'<span class="dim">subject: {"subject.txt" if team.S.loaded else "built-in core only"}</span></div>'
                 f'<button class="themebtn" type="button">◐ theme</button></header>')
    parts.append('<nav class="toc"><a href="#checks">Checklist</a><a href="#output">Output</a>'
                 '<a href="#structure">Structure</a><a href="#main">Their main</a>'
                 '<a href="#questions">Defense questions</a><a href="#source">Source</a>'
                 '<a href="index.html">← all teams</a></nav>')

    # checklist
    rows = []
    for label, st, html_, text in team.checks:
        sym = {"ok": "✓ OK", "bad": "✗ FAIL", "warn": "! CHECK", "na": "– n/a"}[st]
        rows.append(f'<tr><td class="st {st}">{sym}</td><td><b>{cview_esc(label)}</b></td>'
                    f'<td>{html_ or cview_esc(text)}</td></tr>')
    if team.git_authors:
        tot = sum(team.git_authors.values())
        rows.append('<tr><td class="st na">git</td><td><b>Commits</b></td><td>' +
                    ", ".join(f"{cview_esc(a)} <span class=dim>{k}</span>" for a, k in
                              team.git_authors.most_common()) + f" <span class=dim>({tot} total)</span></td></tr>")
    parts.append(f'<section id="checks"><h2>Checklist</h2><div class="panel"><table class="checks">'
                 f'{"".join(rows)}</table></div></section>')

    # output
    if team.rush_results:
        order = sorted(team.rush_results, key=lambda n: (n != team.assigned, n))
        btns, panes = [], []
        for i, n in enumerate(order):
            R = team.rush_results[n]
            core = [t for t in R["tests"] if t["cat"] in ("subject", "core") and t["ok"] is not None]
            good = all(t["ok"] for t in core) and core
            mark = "✓" if good else "✗"
            lbl = f"rush{n:02d}" + (" ★" if n == team.assigned else "")
            btns.append(f'<button type="button" data-tab="r{n}" class="{"on" if i == 0 else ""}">{lbl}'
                        f'<span class="s">{mark}</span></button>')
            tiles = []
            spec = team.S.expected_for(n)
            if spec and spec["pattern"]:
                tiles.append(tile(spec["pattern"], None, "subject"))
            if R.get("theirs"):
                tiles.append(tile(R["theirs"], spec["pattern"] if spec and spec["pattern"] else None,
                                  f"theirs (from rush{PROBE})"))
            mode = {"subject": "Compared with subject.txt.",
                    "self": "No subject for this rush: compared with their own pattern (from the 6×5 "
                            "probe). <b>Check the tile against the PDF.</b>",
                    "shape": "No subject and no readable pattern: checking the shape only.",
                    None: ""}[R["mode"]]
            notes = "".join(f'<div class="subnote">⚠ {nt}</div>' for nt in R["notes"])
            cards = "".join(test_card(t) for t in R["tests"])
            if not R["tests"]:
                h = R.get("harness") or {}
                cards = f'<pre class="log">{cview_esc(h.get("log", ""))}</pre>'
            panes.append(f'<div data-pane="r{n}" {"" if i == 0 else "hidden"}>'
                         f'<div class="tiles">{"".join(tiles)}<div class="subnote" style="max-width:560px">'
                         f'{mode}<br>entry: <code>{cview_esc(R["entry"] or "?")}</code> in '
                         f'<code>{cview_esc(R["file"])}</code>. Edge cases (x or y ≤ 0, huge) are '
                         f'informational: the subject does not define them.</div></div>{notes}'
                         f'<div class="tests">{cards}</div></div>')
        parts.append(f'<section id="output"><h2>Output</h2><div data-tabs><div class="tabs">{"".join(btns)}</div>'
                     f'{"".join(panes)}</div></section>')

    # structure
    nodes, edges, amb = creader_build_graph(team.parsed, externals="*")
    for nid, nd in nodes.items():
        if nd["fn"] is None and nd["name"] not in team.cfg["allowed"]:
            flags.setdefault(nid, set()).add("forbidden")
    roots = [f.id for f in funcs if f.name == "main"]
    legend = "".join(f'<span><i style="background:{colors[f]}"></i>{cview_esc(f)}</span>' for f in files)
    legend += ('<span>thick border = entry · dashed = never called · red = over 25 lines · '
               'dashed arrow = name defined in several files</span>')
    fn_lines = {}
    cards = []
    for P in team.parsed:
        for f in P.funcs:
            fid = judge_file_id(P.name)
            cards.append(cview_function_card(f, known, colors[P.name], flags.get(f.id, ()),
                                          line_href=lambda ln, fid=fid: f"#{fid}-L{ln}"))
    per_file = []
    for P in team.parsed:
        nf = len(P.funcs)
        per_file.append(f'<span><i style="background:{colors[P.name]}"></i><code>{cview_esc(P.name)}</code> '
                        f'{nf} fn{"s" if nf != 1 else ""}{" ⚠ >5" if nf > 5 else ""}</span>')
    parts.append(f'<section id="structure"><h2>Structure</h2>'
                 f'<div class="legend">{"".join(per_file)}</div>'
                 f'<div class="graphwrap">{cview_svg_graph(nodes, edges, amb, colors, roots, flags)}</div>'
                 f'<div class="legend">{legend}</div>'
                 f'<div class="cards">{"".join(cards)}</div></section>')

    # their main
    mains = []
    for n in sorted(team.rush_results):
        R = team.rush_results[n]
        own = R.get("own")
        if not own:
            continue
        r = own["run"]
        pat = R["pattern"]
        exp = "".join(subject_render(pat, x, y) for x, y in own["calls"]) if pat and own["calls"] else None
        calls = ", ".join(f"<code>{cview_esc(R['entry'])}({x}, {y})</code>" for x, y in own["calls"]) or "(no literal calls found)"
        res = ""
        if exp is not None:
            res = (' <span class="st ok">✓ matches</span>' if exp == r["out"]
                   else ' <span class="st bad">✗ differs</span>')
        crash = judge_crash_text(r)
        g = (f'<div class="grid">{grid_html(r["out"], exp)}</div>' if r["out"]
             else '<div class="empty">(no output)</div>')
        mains.append(f'<div class="panel" style="margin-bottom:10px"><b>rush{n:02d}</b> · calls {calls}{res}'
                     f'{"<div class=why>" + cview_esc(crash) + "</div>" if crash else ""}'
                     f'<div style="margin-top:6px">{g}</div></div>')
    parts.append(f'<section id="main"><h2>Their main.c, as turned in</h2>'
                 f'{"".join(mains) or "<p class=dim>not built</p>"}</section>')

    # questions
    parts.append('<section id="questions"><h2>Defense questions</h2><div class="panel"><ol class="qs">'
                 + "".join(f"<li>{q}</li>" for q in questions(team)) + "</ol></div></section>")

    # source
    srcs = []
    for P in team.parsed:
        fid = judge_file_id(P.name)
        bad = {}
        for l, col, code, msg in team.norm.get(P.name, {}).get("errors", []):
            if l:
                bad[l] = (bad.get(l, "") + f"{code}: {msg} ").strip()
        fl = {f.line: cview_fn_anchor(f) for f in P.funcs}
        nerr = len(team.norm.get(P.name, {}).get("errors", []))
        srcs.append(f'<details open id="{fid}"><summary><code>{cview_esc(P.name)}</code> '
                    f'<span class=dim>{P.src.count(chr(10))} lines'
                    f'{f" · {nerr} norm error(s)" if nerr else ""}</span></summary>'
                    f'{cview_source_html(P, fid, fl, bad)}</details>')
    parts.append(f'<section id="source"><h2>Source</h2>{"".join(srcs)}</section>')
    return cview_page(f"{team.name} · rush00", "".join(parts), EXTRA_CSS)


def report_index_html(summaries, subject):
    rows = []
    for s in sorted(summaries, key=lambda s: s["team"]):
        vc, vt = s["verdict"]
        rcells = []
        for n, r in sorted(s["rushes"].items(), key=lambda kv: int(kv[0])):
            n = int(n)
            p, t = r["core"]
            good = p == t and t
            star = " ★" if s["assigned"] == n else ""
            rcells.append(f'<span class="st {"ok" if good else "bad"}">rush{n:02d}{star} {p}/{t}</span>')
        norm = {True: '<span class="st ok">✓</span>', False: '<span class="st bad">✗</span>',
                None: '<span class="st na">–</span>'}[s["norm_ok"]]
        forb = (f'<span class="st bad">{cview_esc(", ".join(s["forbidden"]))}</span>' if s["forbidden"]
                else '<span class="st ok">✓</span>')
        rows.append(f'<tr><td><a href="{cview_esc(s["team"])}.html"><b>{cview_esc(s["team"])}</b></a></td>'
                    f'<td><span class="pill {vc}">{cview_esc(vt)}</span></td>'
                    f'<td>{"rush%02d" % s["assigned"] if s["assigned"] is not None else "?"}</td>'
                    f'<td>{norm}</td><td>{forb}</td><td>{" ".join(rcells)}</td>'
                    f'<td class="dim">{cview_esc(s["time"])}</td></tr>')
    # pattern consensus: what each team's code draws, per rush number
    cons = {}
    for s in summaries:
        for n, r in s["rushes"].items():
            if r.get("theirs"):
                cons.setdefault(int(n), {}).setdefault(tuple(r["theirs"]), []).append(s["team"])
    blocks = []
    for n in sorted(cons):
        spec = subject.expected_for(n)
        sp = spec["pattern"] if spec else None
        items = []
        if sp:
            items.append(tile(sp, None, "subject"))
        for pat, teams in sorted(cons[n].items(), key=lambda kv: -len(kv[1])):
            p3 = [list(x) for x in pat]
            items.append(tile(p3, sp, f"{len(teams)} team(s): " + ", ".join(teams)))
        blocks.append(f'<div class="panel"><b>rush{n:02d}</b>'
                      f'<div class="tiles" style="margin-top:8px">{"".join(items)}</div></div>')
    body = (f'<header class="top"><h1>Rush00 · evaluations</h1><span class="dim">{len(summaries)} team(s) · '
            f'subject: {"subject.txt" if subject.loaded else "built-in core only"}</span>'
            f'<button class="themebtn" type="button">◐ theme</button></header>'
            f'<section><div class="panel" style="overflow:auto"><table class="checks"><tr class=dim>'
            f'<td>team</td><td>verdict</td><td>assigned</td><td>norm</td><td>forbidden</td>'
            f'<td>core cases per rush (★ = assigned)</td><td>evaluated</td></tr>{"".join(rows)}</table></div></section>'
            f'<section><h2>What each team draws</h2><p class="dim">Each team\'s pattern, read from its own '
            f'rush(6, 5). Red cells disagree with subject.txt. With no subject loaded, the odd one out is '
            f'the one to check against the PDF.</p><div class="cons">{"".join(blocks) or "<p class=dim>nothing yet</p>"}</div></section>')
    return cview_page("Rush00 evaluations", body, EXTRA_CSS)
