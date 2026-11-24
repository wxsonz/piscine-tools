"""Draw parsed C as HTML/SVG fragments. See CONTRACT.md."""

import html
import re
from collections import Counter

from creader import CTRL, C_KEYWORDS, IDENT

PALETTE = ["#4c8df6", "#e39b2d", "#3fb67e", "#c45fd0", "#e0584d",
           "#2fb3b3", "#9a7ff0", "#b8a83a"]


def cview_esc(s):
    return html.escape(str(s), quote=True)


def cview_svg_graph(nodes, edges, ambiguous, file_colors, roots=(), flags=None):
    """Layered left-to-right call graph. flags: {node_id: set('dead','over','entry')}."""
    flags = flags or {}
    ids = list(nodes)
    if not ids:
        return '<p class="dim">no functions found</p>'
    indeg = Counter(b for (a, b) in edges if a != b)
    layer = {n: 0 for n in ids if indeg[n] == 0 or n in roots}
    for n in ids:
        layer.setdefault(n, 0)
    for _ in range(len(ids)):
        changed = False
        for (a, b) in edges:
            if a != b and layer[a] + 1 > layer[b] and layer[a] + 1 < len(ids) \
                    and not _reaches(edges, b, a):
                layer[b] = layer[a] + 1
                changed = True
        if not changed:
            break
    cols = {}
    for n in ids:
        cols.setdefault(layer[n], []).append(n)

    def sort_key(n):
        fn = nodes[n]["fn"]
        return (nodes[n]["file"] is None, nodes[n]["file"] or "", fn.line if fn else 0)

    W, H, CG, RG, PAD = 190, 52, 86, 20, 24
    pos = {}
    ncol = max(cols) + 1
    for c in range(ncol):
        col = cols.get(c, [])
        if c == 0:
            col.sort(key=sort_key)
        else:
            def bary(n):
                ps = [pos[a][1] for (a, b) in edges if b == n and a in pos]
                return (sum(ps) / len(ps)) if ps else 1e9
            col.sort(key=lambda n: (bary(n), sort_key(n)))
        cols[c] = col
        for r, n in enumerate(col):
            pos[n] = (c, r)
    maxrows = max(len(v) for v in cols.values())
    height = PAD * 2 + maxrows * H + (maxrows - 1) * RG + 30
    width = PAD * 2 + ncol * W + (ncol - 1) * CG

    def xy(n):
        c, r = pos[n]
        colh = len(cols[c]) * H + (len(cols[c]) - 1) * RG
        top = PAD + (maxrows * H + (maxrows - 1) * RG - colh) / 2
        return PAD + c * (W + CG), top + r * (H + RG)

    out = [f'<svg class="graph" viewBox="0 0 {width} {height}" width="{width}" '
           f'height="{height}" xmlns="http://www.w3.org/2000/svg">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" '
           'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>']
    for (a, b), cnt in edges.items():
        ax, ay = xy(a)
        bx, by = xy(b)
        color = file_colors.get(nodes[a]["file"], "#888")
        dash = ' stroke-dasharray="5 4"' if (a, b) in ambiguous else ""
        if a == b:
            x0, y0 = ax + W - 30, ay
            d = f"M{x0},{y0} C{x0},{y0-34} {x0+40},{y0-34} {x0+24},{y0}"
            lx, ly = x0 + 20, y0 - 30
        elif pos[b][0] > pos[a][0]:
            x0, y0 = ax + W, ay + H / 2
            x1, y1 = bx - 2, by + H / 2
            mx = (x0 + x1) / 2
            d = f"M{x0},{y0} C{mx},{y0} {mx},{y1} {x1},{y1}"
            lx, ly = mx, (y0 + y1) / 2 - 4
        else:
            x0, y0 = ax + W / 2, ay + H
            x1, y1 = bx + W / 2, by + H + 2
            dip = max(y0, y1) + 34
            d = f"M{x0},{y0} C{x0},{dip} {x1},{dip} {x1},{y1}"
            lx, ly = (x0 + x1) / 2, dip - 6
        out.append(f'<g class="edge" data-from="{cview_esc(a)}" data-to="{cview_esc(b)}" '
                   f'style="color:{color}"><path d="{d}" fill="none" stroke="currentColor" '
                   f'stroke-width="1.8" marker-end="url(#arr)"{dash}/>')
        if cnt > 1:
            out.append(f'<text x="{lx:.0f}" y="{ly:.0f}" class="ecount" '
                       f'text-anchor="middle">×{cnt}</text>')
        out.append("</g>")
    for n in ids:
        x, y = xy(n)
        node = nodes[n]
        fn = node["fn"]
        fl = flags.get(n, set())
        color = file_colors.get(node["file"], "#8a8f98")
        cls = "node" + (" ext" if fn is None else "") + "".join(" " + f for f in sorted(fl))
        stroke = "#e0584d" if "over" in fl else color
        dash = ' stroke-dasharray="6 4"' if "dead" in fl else ""
        sub = f"{node['file']} · {fn.nlines} lines" if fn else "external"
        anchor = f"fn-{_slug(n)}" if fn else ""
        out.append(f'<g class="{cls}" data-id="{cview_esc(n)}" data-anchor="{anchor}" '
                   f'transform="translate({x:.0f},{y:.0f})">'
                   f'<rect width="{W}" height="{H}" rx="9" fill="{color}" fill-opacity="0.13" '
                   f'stroke="{stroke}" stroke-width="{2.4 if "entry" in fl else 1.5}"{dash}/>'
                   f'<text x="12" y="21" class="nname">{cview_esc(node["name"])}'
                   f'{"()" if fn else ""}</text>'
                   f'<text x="12" y="39" class="nsub">{cview_esc(sub)}</text>')
        if "forbidden" in fl:
            stroke = "#e0584d"
            out[-1] = out[-1].replace(f'stroke="{color}"', 'stroke="#e0584d"')
            out.append(f'<text x="{W-10}" y="21" class="ntag bad" text-anchor="end">FORBIDDEN</text>')
        elif "entry" in fl:
            out.append(f'<text x="{W-10}" y="21" class="ntag" text-anchor="end">ENTRY</text>')
        elif "dead" in fl:
            out.append(f'<text x="{W-10}" y="21" class="ntag bad" text-anchor="end">UNUSED</text>')
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)


def _reaches(edges, src, dst):
    """True if dst is reachable from src (used to avoid layering cycles)."""
    adj = {}
    for (a, b) in edges:
        adj.setdefault(a, []).append(b)
    seen, st = set(), [src]
    while st:
        n = st.pop()
        if n == dst:
            return True
        if n in seen:
            continue
        seen.add(n)
        st.extend(adj.get(n, []))
    return False


def _slug(s):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", s)


def cview_fn_anchor(fn):
    return "fn-" + _slug(fn.id)


# --------------------------------------------------------------------------
#  Outline / cards / source
# --------------------------------------------------------------------------

def _code_inline(text, known):
    """Escape a code snippet, highlighting calls to known functions + char literals."""
    parts = re.split(r"('(?:\\.|[^'\\])+'|[A-Za-z_]\w*(?=\s*\())", text)
    res = []
    for p in parts:
        if not p:
            continue
        if p.startswith("'"):
            res.append(f'<span class="lit">{cview_esc(p)}</span>')
        elif IDENT.match(p) and p in known:
            res.append(f'<a class="call" href="#{known[p]}">{cview_esc(p)}</a>')
        elif IDENT.match(p) and p not in CTRL:
            res.append(f'<span class="ext">{cview_esc(p)}</span>')
        else:
            res.append(cview_esc(p))
    return "".join(res)


def cview_outline_html(nodes, known, line_href=None):
    out = []
    for n in nodes:
        k = n["k"]
        ln = n.get("line")
        lnk = ""
        if ln:
            lnk = f'<span class="ln">L{ln}</span>'
        if line_href and ln:
            lnk = f'<a class="ln" href="{line_href(ln)}">L{ln}</a>'
        if k == "decl":
            continue
        if k == "loop":
            out.append(f'<div class="ol loop"><div class="olh"><span class="kw">⟳ {cview_esc(n["kw"])}</span> '
                       f'<code>{_code_inline(n["cond"], known)}</code>{lnk}</div>'
                       f'<div class="olk">{cview_outline_html(n["kids"], known, line_href)}</div></div>')
        elif k == "if":
            for label, cond, kids, bl in n["branches"]:
                blnk = (f'<a class="ln" href="{line_href(bl)}">L{bl}</a>' if line_href else "")
                c = f' <code>{_code_inline(cond, known)}</code>' if cond else ""
                out.append(f'<div class="ol branch"><div class="olh"><span class="kw">◇ {cview_esc(label)}</span>'
                           f'{c}{blnk}</div><div class="olk">{cview_outline_html(kids, known, line_href)}</div></div>')
        elif k == "return":
            out.append(f'<div class="ol ret"><span class="kw">↩</span> <code>{_code_inline(n["text"], known)}</code>{lnk}</div>')
        elif k == "call":
            out.append(f'<div class="ol callst"><span class="kw">→</span> <code>{_code_inline(n["text"], known)}</code>{lnk}</div>')
        else:
            out.append(f'<div class="ol st"><code>{_code_inline(n["text"], known)}</code>{lnk}</div>')
    return "".join(out)


def cview_function_card(fn, known, color, flags=(), line_href=None, max_lines=25):
    over = fn.nlines > max_lines
    pct = min(fn.nlines / max_lines, 1.0) * 100
    badges = []
    if "entry" in flags:
        badges.append('<span class="badge entry">entry</span>')
    if "dead" in flags:
        badges.append('<span class="badge bad">never called</span>')
    if fn.name in fn.callees():
        badges.append('<span class="badge">recursive</span>')
    if over:
        badges.append(f'<span class="badge bad">{fn.nlines} &gt; {max_lines} lines</span>')
    if len(fn.params) > 4:
        badges.append('<span class="badge bad">&gt; 4 params</span>')
    authors = ""
    if fn.authors:
        tot = sum(fn.authors.values())
        authors = '<div class="authors">' + "".join(
            f'<span class="author">{cview_esc(a)} {round(100 * c / tot)}%</span>'
            for a, c in fn.authors.most_common()) + "</div>"
    chars = ""
    if fn.chars:
        chars = '<div class="chips"><span class="lbl">chars</span>' + "".join(
            f'<span class="chip lit">{cview_esc(c)}</span>' for c in fn.chars) + "</div>"
    locs = ""
    if fn.locals:
        locs = '<div class="chips"><span class="lbl">locals</span>' + "".join(
            f'<span class="chip">{cview_esc(l)}</span>' for l in fn.locals) + "</div>"
    head_href = line_href(fn.line) if line_href else "#"
    return (f'<div class="card" id="{cview_fn_anchor(fn)}" style="--fc:{color}">'
            f'<div class="cardh"><a class="fname" href="{head_href}">{cview_esc(fn.name)}</a>'
            f'<span class="sig">({cview_esc(", ".join(fn.params) or "void")}) → {cview_esc(fn.ret)}</span>'
            f'{"".join(badges)}</div>'
            f'<div class="meta"><span class="file" style="color:{color}">{cview_esc(fn.file)}:{fn.line}</span>'
            f'<span class="bar{" over" if over else ""}"><i style="width:{pct:.0f}%"></i></span>'
            f'<span class="dim">{fn.nlines}/{max_lines} lines · {fn.loops} loop · {fn.branches} if</span></div>'
            f'{authors}{chars}{locs}'
            f'<div class="outline">{cview_outline_html(fn.outline, known, line_href) or "<span class=dim>(empty)</span>"}</div>'
            f'</div>')


_HL = re.compile(r"\b(" + "|".join(sorted(C_KEYWORDS)) + r")\b")


def cview_source_html(P, file_id, fn_lines=None, bad_lines=None):
    """Line-numbered source with light highlighting. fn_lines: {line: anchor}."""
    fn_lines = fn_lines or {}
    bad_lines = bad_lines or {}
    lines, cur, kinds = [], [], []
    start = 0
    for i, ch in enumerate(P.src + "\n"):
        if ch == "\n":
            lines.append((P.src[start:i], P.kinds[start:i]))
            start = i + 1
    if lines and lines[-1] == ("", []):
        lines.pop()
    rows = []
    for no, (text, ks) in enumerate(lines, 1):
        segs, buf, bk = [], "", None
        for ch, k in zip(text, ks + [""] * (len(text) - len(ks))):
            if k != bk and buf:
                segs.append((buf, bk))
                buf = ""
            buf += ch
            bk = k
        if buf:
            segs.append((buf, bk))
        h = []
        for s, k in segs:
            if k == "c":
                h.append(f'<span class="cm">{cview_esc(s)}</span>')
            elif k == "s":
                h.append(f'<span class="lit">{cview_esc(s)}</span>')
            elif k == "p":
                h.append(f'<span class="pp">{cview_esc(s)}</span>')
            else:
                h.append(_HL.sub(lambda m: f'<span class="kw">{m.group(1)}</span>', cview_esc(s)))
        cls = "sl"
        title = ""
        if no in bad_lines:
            cls += " badl"
            title = f' title="{cview_esc(bad_lines[no])}"'
        aid = f' id="{fn_lines[no]}-src"' if no in fn_lines else ""
        rows.append(f'<div class="{cls}" id="{file_id}-L{no}"{title}{aid}><span class="no">{no}</span>'
                    f'<span class="tx">{"".join(h) or " "}</span></div>')
    return '<div class="src">' + "".join(rows) + "</div>"
