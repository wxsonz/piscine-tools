"""CODE rules on Python: the world, hidden state, style. Kinds of folder:
core = no world at all; edge = files and processes, no printing, no clock
hidden in logic; shell = talks to the user.
"""

import ast
import io
import re
import tokenize

LINE_CAP = 100  # rush01/decisions/003
WORLD = {  # call -> why a core or edge folder must not make it
    "print": "prints", "input": "asks the user", "exit": "exits",
    "quit": "exits", "sys.exit": "exits", "os._exit": "exits",
    "time.time": "reads the clock", "time.time_ns": "reads the clock",
    "time.strftime": "reads the clock", "time.localtime": "reads the clock",
    "datetime.datetime.now": "reads the clock",
    "datetime.now": "reads the clock", "datetime.date.today":
    "reads the clock", "webbrowser.open": "opens a window"}
CORE_WORLD = {"open": "opens a file", "os.system": "runs a process",
              "subprocess.run": "runs a process",
              "subprocess.Popen": "runs a process",
              "os.getenv": "reads the environment",
              "os.listdir": "reads the disk", "os.walk": "reads the disk",
              "os.remove": "changes the disk",
              "os.makedirs": "changes the disk",
              "time.monotonic": "reads the clock"}
CACHES = {"cache", "lru_cache", "cached_property"}


def code_world(repo):
    """SHAPE-5, CODE-5, CODE-11: no printing, clock, files in the core."""
    errors = []
    for f in repo.folders:
        if f.kind == "shell":
            continue
        for src in f.files:
            # 1. which calls this file may not make
            banned = dict(WORLD)
            if f.kind == "core" and src.name not in f.exceptions:
                banned.update(CORE_WORLD)
            if f.kind == "edge" and src.name in f.exceptions:
                continue
            # 2. look for them
            for node in ast.walk(src.tree):
                name = called_name(node)
                if name in banned:
                    errors.append(f"{src.path}:{node.lineno}: SHAPE-5: "
                                  f"{name} {banned[name]} in {f.kind} "
                                  f"{f.name}/")
                if is_unseeded_random(node):
                    errors.append(f"{src.path}:{node.lineno}: CODE-5: "
                                  f"{name}: unseeded random")
    return errors


def called_name(node):
    if not isinstance(node, ast.Call):
        return ""
    return ast.unparse(node.func)


def is_unseeded_random(node):
    name = called_name(node)
    if name == "random.Random":
        return not node.args
    return name.startswith("random.")


def code_state(repo):
    """CODE-5: no mutable globals, hidden caches or shared defaults."""
    errors = []
    for f in repo.folders:
        for src in f.files:
            for node in ast.walk(src.tree):
                for why in state_errors(node):
                    errors.append(f"{src.path}:{node.lineno}: CODE-5: {why}")
            if src.name in f.exceptions:
                continue
            for why, line in module_state(src.tree):
                errors.append(f"{src.path}:{line}: CODE-5: {why}")
    return errors


def state_errors(node):
    if isinstance(node, ast.Global):
        return ["`global " + ", ".join(node.names) + "`"]
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return []
    errors = []
    for value in node.args.defaults + node.args.kw_defaults:
        if isinstance(value, (ast.List, ast.Dict, ast.Set)):
            errors.append(f"{node.name}() shares a mutable default")
    for deco in node.decorator_list:
        call = deco.func if isinstance(deco, ast.Call) else deco
        if ast.unparse(call).split(".")[-1] in CACHES:
            errors.append(f"{node.name}() hides a cache")
    return errors


def module_state(tree):
    """Module-level names that hold an empty container: filled later."""
    found = []
    for node in tree.body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        value = ast.unparse(node.value) if node.value else ""
        if value in ("[]", "{}", "set()", "dict()", "list()"):
            target = getattr(node, "targets", [getattr(node, "target", None)])
            found.append((f"{ast.unparse(target[0])} = {value} at module "
                          "level: a mutable global", node.lineno))
    return found


def code_style(repo):
    """CODE-1, 9, 10 and Python 3.10: headers, ternaries, lines."""
    errors = []
    for f in repo.folders:
        for src in f.files:
            if src.error:
                errors.append(f"{src.error} (Python 3.10)")
                continue
            if src.text.strip() and not has_header(src):
                errors.append(f"{src.path}:1: CODE-9: no header comment")
            for node in ast.walk(src.tree):
                if is_nested_ternary(node):
                    errors.append(f"{src.path}:{node.lineno}: CODE-10: "
                                  "nested ternary")
            errors += [f"{src.path}:{no}: Python 3.10: {why}"
                       for no, why in new_fstrings(src.text)]
    return errors


def has_header(src):
    return bool(ast.get_docstring(src.tree)) or src.text.startswith("#")


def is_nested_ternary(node):
    return isinstance(node, ast.IfExp) and any(
        isinstance(x, ast.IfExp) for x in (node.test, node.body, node.orelse))


def new_fstrings(text):
    """f-strings that reuse their own quote inside {}: 3.12 and later only."""
    found, open_quotes = [], []
    start = getattr(tokenize, "FSTRING_START", None)
    end = getattr(tokenize, "FSTRING_END", None)
    if start is None:
        return []  # this Python can't parse them at all: read_source says so
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        quote = re.sub(r"^\w*", "", tok.string)
        if tok.type in (start, tokenize.STRING) and open_quotes:
            if quote[:len(open_quotes[-1])] == open_quotes[-1]:
                found.append((tok.start[0], "a quote reused in an f-string"))
        if tok.type == start:
            open_quotes.append(quote)
        elif tok.type == end:
            open_quotes.pop()
    return found


def code_long_lines(repo):
    """{path: lines over the cap}; rules compare it with ratchet.txt."""
    counts = {}
    for f in repo.folders:
        for src in f.files:
            long = sum(len(ln) > LINE_CAP for ln in src.text.split("\n"))
            if long:
                counts[src.path] = long
    return counts


def code_size_flags(repo):
    """CODE-2, CODE-10: review flags, never failures."""
    flags = []
    for f in repo.folders:
        for src in f.files:
            lines = src.text.count("\n")
            if lines > 500:
                flags.append(f"{src.path}: {lines} lines: still one idea?")
            for node in ast.walk(src.tree):
                if isinstance(node, ast.FunctionDef):
                    flags += function_flags(src, node)
    return flags


def function_flags(src, node):
    flags = []
    lines = node.end_lineno - node.lineno + 1
    args = [a.arg for a in node.args.args + node.args.kwonlyargs
            if a.arg not in ("self", "cls")]
    if lines > 60:
        flags.append(f"{src.path}:{node.lineno}: {node.name}() {lines} lines")
    if len(args) > 4:
        flags.append(f"{src.path}:{node.lineno}: {node.name}() "
                     f"{len(args)} parameters: a struct is missing?")
    return flags
