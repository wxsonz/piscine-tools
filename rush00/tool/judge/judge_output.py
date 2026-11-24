"""Compare what one rush(x, y) printed with what it should print."""

from subject import subject_shape_ok

from .judge_process import judge_crash_text

def judge_case(x, y, cat, exp, r):
    got = r["out"]
    t = {"x": x, "y": y, "cat": cat, "exp": exp, "got": got, "size": r["size"],
         "crash": judge_crash_text(r), "ok": None, "why": ""}
    if t["crash"]:
        t["ok"] = False
        t["why"] = t["crash"]
        if cat == "edge" and r["timeout"]:
            t["why"] += " — probably loops over x even when y is 0 (or vice versa)"
        return t
    if r["size"] > len(got):
        got = None
    if exp is None:
        # no reference: at least the shape must be right
        rows = got.split("\n") if got is not None else []
        if rows and rows[-1] == "":
            rows.pop()
        t["ok"] = got is not None and got.endswith("\n") and subject_shape_ok(x, y, rows)
        t["why"] = "" if t["ok"] else f"expected {y} rows of {x} chars"
        return t
    if got is None:
        t["ok"] = False
        t["why"] = f"printed {r['size']:,} bytes, expected {len(exp):,}"
        return t
    t["ok"] = got == exp
    if not t["ok"]:
        t["why"] = diff_text(exp, got)
    return t


def judge_rows(s):
    rows = s.split("\n")
    if rows and rows[-1] == "":
        rows.pop()
    return rows


def diff_text(exp, got):
    if exp == "" and got:
        return f"expected no output, got {len(got)} bytes"
    if got == "":
        return "printed nothing"
    e, g = judge_rows(exp), judge_rows(got)
    for r in range(max(len(e), len(g))):
        a = e[r] if r < len(e) else None
        b = g[r] if r < len(g) else None
        if a != b:
            if a is None:
                return f"extra row {r + 1}: {b[:40]!r}"
            if b is None:
                return f"missing row {r + 1} (got {len(g)} rows, want {len(e)})"
            for col in range(max(len(a), len(b))):
                ca = a[col] if col < len(a) else None
                cb = b[col] if col < len(b) else None
                if ca != cb:
                    return (f"row {r + 1} col {col + 1}: want {ca!r} got {cb!r}"
                            if ca and cb else f"row {r + 1}: width {len(b)}, want {len(a)}")
    if exp.endswith("\n") and not got.endswith("\n"):
        return "missing the final newline"
    return "differs"
