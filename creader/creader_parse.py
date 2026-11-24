"""Read Norm-style C: functions, calls, control-flow outline. See CONTRACT.md.

Not a C compiler: Norm C is regular enough (one function per
`type name(params)` + `{` at file scope, no for/switch/ternary, <= 25 lines)
that a tokenizer with bracket matching recovers what an evaluator needs.
"""

import bisect
import os
import re
from collections import Counter, namedtuple

TOKEN = re.compile(r"[A-Za-z_]\w*|\d[\w.]*|->|\+\+|--|<=|>=|==|!=|&&|\|\||[^\s\w]")
IDENT = re.compile(r"[A-Za-z_]\w*\Z")
CHAR_LIT = re.compile(r"'(?:\\.|[^'\\\n])+'")
CTRL = {"if", "while", "for", "else", "return", "do", "switch", "sizeof",
        "case", "break", "continue", "goto", "default"}
TYPES = {"int", "char", "void", "unsigned", "signed", "long", "short", "const",
         "static", "float", "double", "struct", "enum", "union", "size_t",
         "register", "volatile", "extern", "bool"}
C_KEYWORDS = CTRL | TYPES | {"typedef", "NULL"}

Tok = namedtuple("Tok", "v s e line")


# --------------------------------------------------------------------------
#  Lexing
# --------------------------------------------------------------------------

def clean_source(src):
    """Blank out comments, string/char contents and preprocessor lines,
    keeping every offset and newline in place. Returns (clean, kinds) where
    kinds[i] is '' (code), 'c' (comment), 's' (literal) or 'p' (preproc)."""
    out = []
    kinds = []
    i, n = 0, len(src)
    line_start = True

    def emit(ch, k):
        out.append(ch)
        kinds.append(k)

    while i < n:
        c = src[i]
        if c == "\n":
            emit(c, "")
            i += 1
            line_start = True
            continue
        if line_start and c in " \t":
            emit(c, "")
            i += 1
            continue
        if line_start and c == "#":
            while i < n and src[i] != "\n":
                if src[i] == "\\" and i + 1 < n and src[i + 1] == "\n":
                    emit(" ", "p")
                    emit("\n", "p")
                    i += 2
                    continue
                emit(" ", "p")
                i += 1
            continue
        line_start = False
        if src.startswith("//", i):
            while i < n and src[i] != "\n":
                emit(" ", "c")
                i += 1
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for ch in src[i:j]:
                emit("\n" if ch == "\n" else " ", "c")
            i = j
            continue
        if c in "\"'":
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                if src[j] == "\\":
                    j += 1
                j += 1
            j = min(j + 1, n)
            seg = src[i:j]
            if c == '"':
                rep = '"' + " " * max(len(seg) - 2, 0) + ('"' if len(seg) >= 2 else "")
            else:
                rep = "0" + " " * (len(seg) - 1)
            for ch in rep:
                emit(ch, "s")
            i = j
            continue
        emit(c, "")
        i += 1
    return "".join(out), kinds


class Parsed:
    def __init__(self, path, src):
        self.path = path
        self.name = os.path.basename(path)
        self.src = src
        self.clean, self.kinds = clean_source(src)
        nl = [i for i, ch in enumerate(self.clean) if ch == "\n"]
        self.toks = [Tok(m.group(), m.start(), m.end(),
                         bisect.bisect_right(nl, m.start()) + 1)
                     for m in TOKEN.finditer(self.clean)]
        self.match = self._match()
        self.includes = re.findall(r'^\s*#\s*include\s*([<"][^>"]+[>"])', src, re.M)
        self.funcs = []
        self.protos = []
        self._scan()

    def _match(self):
        m, st = {}, []
        for i, t in enumerate(self.toks):
            if t.v in ("(", "{", "["):
                st.append(i)
            elif t.v in (")", "}", "]") and st:
                j = st.pop()
                m[i], m[j] = j, i
        return m

    def text(self, a, b):
        """Original source spanning tokens a..b inclusive, whitespace collapsed."""
        if a > b or a >= len(self.toks):
            return ""
        b = min(b, len(self.toks) - 1)
        return " ".join(self.src[self.toks[a].s:self.toks[b].e].split())

    def _scan(self):
        T, i, depth = self.toks, 0, 0
        while i < len(T):
            t = T[i]
            if t.v == "{" and depth == 0 and i > 0 and T[i - 1].v == ")" \
                    and (i - 1) in self.match:
                p = self.match[i - 1]
                if p > 0 and IDENT.match(T[p - 1].v) and T[p - 1].v not in CTRL:
                    close = self.match.get(i, len(T) - 1)
                    self.funcs.append(Func(self, p - 1, p, i, close))
                    i = close + 1
                    continue
            if depth == 0 and IDENT.match(t.v) and i + 1 < len(T) and T[i + 1].v == "(":
                q = self.match.get(i + 1)
                if q is not None and q + 1 < len(T) and T[q + 1].v == ";":
                    self.protos.append(t.v)
            if t.v == "{":
                depth += 1
            elif t.v == "}":
                depth -= 1
            i += 1


class Func:
    def __init__(self, P, name_i, lp, lb, rb):
        T = P.toks
        self.file = P.name
        self.name = T[name_i].v
        k = name_i - 1
        while k >= 0 and T[k].v not in (";", "}", "{"):
            k -= 1
        self.ret = P.text(k + 1, name_i - 1)
        ptxt = P.text(lp + 1, self.match_close(P, lp) - 1)
        self.params = [] if ptxt in ("", "void") else [x.strip() for x in ptxt.split(",")]
        self.line = T[name_i].line
        self.open_line = T[lb].line
        self.close_line = T[rb].line
        self.nlines = max(self.close_line - self.open_line - 1, 0)
        body_s, body_e = T[lb].e, T[rb].s
        self.chars = []
        for m in CHAR_LIT.finditer(P.src[body_s:body_e]):
            if m.group() not in self.chars:
                self.chars.append(m.group())
        self.calls = []          # (name, line)
        for j in range(lb + 1, rb):
            if IDENT.match(T[j].v) and T[j].v not in CTRL and T[j].v not in TYPES \
                    and j + 1 < rb and T[j + 1].v == "(":
                self.calls.append((T[j].v, T[j].line))
        self.outline = _block(P, lb + 1, rb)
        self.locals = [n["text"] for n in self.outline if n["k"] == "decl"]
        self.loops = _count(self.outline, "loop")
        self.branches = _count(self.outline, "if")
        self.id = f"{self.file}::{self.name}"
        self.authors = Counter()

    @staticmethod
    def match_close(P, lp):
        return P.match.get(lp, lp)

    def callees(self):
        return [c for c, _ in self.calls]


def _kids(node):
    if node is None:
        return []
    return node["kids"] if node["k"] == "block" else [node]


def _block(P, a, b):
    nodes, i = [], a
    while i < b:
        node, i = _stmt(P, i, b)
        if node is None:
            continue
        nodes.extend(_kids(node))
    return nodes


def _stmt(P, i, b):
    T = P.toks
    v = T[i].v
    if v == ";":
        return None, i + 1
    if v == "{":
        j = P.match.get(i, b - 1)
        return {"k": "block", "kids": _block(P, i + 1, j)}, j + 1
    if v in ("if", "while", "for") and i + 1 < b and T[i + 1].v == "(" and (i + 1) in P.match:
        q = P.match[i + 1]
        cond = P.text(i + 2, q - 1)
        body, k = _stmt(P, q + 1, b) if q + 1 < b else (None, q + 1)
        if v != "if":
            return {"k": "loop", "kw": v, "cond": cond, "kids": _kids(body),
                    "line": T[i].line}, k
        node = {"k": "if", "line": T[i].line,
                "branches": [("if", cond, _kids(body), T[i].line)]}
        while k < b and T[k].v == "else":
            line = T[k].line
            if k + 2 < b and T[k + 1].v == "if" and T[k + 2].v == "(" and (k + 2) in P.match:
                q2 = P.match[k + 2]
                cond2 = P.text(k + 3, q2 - 1)
                body2, k = _stmt(P, q2 + 1, b)
                node["branches"].append(("else if", cond2, _kids(body2), line))
            else:
                body2, k = _stmt(P, k + 1, b)
                node["branches"].append(("else", "", _kids(body2), line))
                break
        return node, k
    if v == "else":
        return None, i + 1
    j, d = i, 0
    while j < b:
        tv = T[j].v
        if tv in ("(", "[", "{"):
            d += 1
        elif tv in (")", "]", "}"):
            d -= 1
        elif tv == ";" and d <= 0:
            break
        j += 1
    text = P.text(i, j - 1)
    calls = [T[x].v for x in range(i, j) if IDENT.match(T[x].v) and T[x].v not in CTRL
             and T[x].v not in TYPES and x + 1 < j and T[x + 1].v == "("]
    if v == "return":
        kind = "return"
    elif v in TYPES or (v.startswith("t_") and i + 1 < j and IDENT.match(T[i + 1].v)):
        kind = "decl"
    elif calls:
        kind = "call"
    else:
        kind = "stmt"
    return {"k": kind, "text": text, "calls": calls, "line": T[i].line}, j + 1


def _count(nodes, kind):
    n = 0
    for node in nodes:
        if node["k"] == kind:
            n += 1
        if node["k"] == "if":
            for _, _, kids, _ in node["branches"]:
                n += _count(kids, kind)
        elif "kids" in node:
            n += _count(node["kids"], kind)
    return n


def creader_walk(nodes):
    """Yield every outline node, depth first."""
    for node in nodes:
        yield node
        if node["k"] == "if":
            for _, _, kids, _ in node["branches"]:
                yield from creader_walk(kids)
        elif "kids" in node:
            yield from creader_walk(node["kids"])


def creader_parse_file(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return Parsed(path, f.read())
