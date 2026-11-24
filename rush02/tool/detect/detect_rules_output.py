"""Rules for `convert` (number to words) and `print` (words to the screen)."""

import re

from .detect_context import in_loop, is_atoi
from .detect_hits import ev, hit, nodes_matching

MOD3 = re.compile(r"%\s*3\b")
STEP3 = re.compile(r"\+=\s*3\b|=\s*\w+\s*\+\s*3\b|-=\s*3\b|=\s*\w+\s*-\s*3\b"
                   r"|\+\s*3\s*[,)]|/\s*3\b|^\w+\s*=\s*3$")
MOD3_CASE = re.compile(r"%\s*3\s*[=!]=|%\s*3\s*\)")
PUT_ZERO = re.compile(r"\]\s*=\s*('0'|48)|\*\w+\s*=\s*('0'|48)")
DIVIDE = re.compile(r"(?<![\w'])\w+\s*[%/]=?\s*(10|100|1000|1000000"
                    r"|1000000000)\b")
ERROR_FDS = ("2", "STDERR_FILENO")
GREEDY_CMP = re.compile(r"(\w+\s*(\[[^\]]*\]\s*)?(->|\.)\s*\w+|\w+\[[^\]]*\])"
                        r"\s*<=\s*\w+|\w+\s*>=\s*(\w+\s*(\[[^\]]*\]\s*)?"
                        r"(->|\.)\s*\w+|\w+\[[^\]]*\])")


def lines_of(cx, functions, pattern, why, cap=2):
    found = []
    for fn in functions:
        for node in nodes_matching(fn, pattern):
            found.append((fn, ev(fn, node["line"], why)))
    return found[:cap]


def rule_convert_pad(cx):
    """Zeros put in front, the count from the length mod 3."""
    for fn in cx["team"]["funcs"]:
        mod = nodes_matching(fn, MOD3)
        zero = [n for n in nodes_matching(fn, PUT_ZERO)
                if is_counted_by_mod3(n, mod)]
        if not zero:
            continue
        step = lines_of(cx, cx["convert"], STEP3, "then three digits at a "
                        "time", 1)
        return hit("convert.pad",
                   [ev(fn, mod[0]["line"], "how many zeros: from the length"),
                    ev(fn, zero[0]["line"], "zeros put in front")],
                   [e for _, e in step], [fn])
    return None


def is_counted_by_mod3(node, mod_nodes):
    """Is this node in a loop whose condition uses the length mod 3, itself
    or through a variable set from it?"""
    names = [m.group(1) for n in mod_nodes
             for m in [re.match(r"(\w+)\s*=[^=]", n["text"])] if m]
    conds = [level["cond"] for level in node["stack"] if level["k"] == "loop"]
    return any(MOD3.search(cond) or any(re.search(rf"\b{name}\b", cond)
                                        for name in names)
               for cond in conds)


def rule_convert_position(cx):
    """Digit by digit: the position mod 3 says hundreds, tens or ones."""
    for fn in cx["convert"]:
        cases = [n for n in nodes_matching(fn, MOD3_CASE)
                 if n["k"] in ("if", "stmt", "loop")]
        branches = count_mod3(fn)
        if branches < 2 or rule_convert_pad(cx):
            continue
        return hit("convert.position",
                   [ev(fn, n["line"], "the position mod 3 decides")
                    for n in cases[:2]],
                   [ev(fn, fn["line"], f"{branches} cases of it")], [fn])
    return None


def count_mod3(fn):
    return len(re.findall(r"%\s*3\s*[=!]=", fn["code"]))


def rule_convert_groups(cx):
    """Three digits at a time on the text, no padding."""
    if rule_convert_pad(cx) or rule_convert_position(cx):
        return None
    mods = lines_of(cx, cx["convert"], MOD3, "the first group's size, from "
                    "the length", 1)
    steps = lines_of(cx, cx["convert"], STEP3, "three digits at a time")
    if not (mods and steps) and len(steps) < 2:
        return None
    first = (mods + steps)[0][0]
    evidence = [e for _, e in mods + steps]
    return hit("convert.groups", evidence[:2], evidence[2:3], [first])


def is_integer_work(cx):
    return any(is_atoi(fn) for fn in cx["team"]["funcs"])


def rule_convert_greedy(cx):
    """The biggest key not above the number, then the rest."""
    for fn in cx["team"]["funcs"]:
        compare = [n for n in nodes_matching(fn, GREEDY_CMP)
                   if n["k"] in ("if", "loop")]
        if not compare or not is_integer_work(cx):
            continue
        divides = [n for f in cx["team"]["funcs"] for n in f["nodes"]
                   if re.search(r"[/%]\s*\w+\s*(\[|->|\.)", n["text"])]
        if not divides:
            continue
        owner = next(f for f in cx["team"]["funcs"]
                     if divides[0] in f["nodes"])
        return hit("convert.greedy",
                   [ev(fn, compare[0]["line"], "is this key small enough?"),
                    ev(owner, divides[0]["line"], "how many times it fits, "
                       "and the rest")],
                   [ev(owner, owner["line"], "goes on with the rest")],
                   [owner])
    return None


def rule_convert_divide(cx):
    """An integer cut with / and %."""
    if rule_convert_greedy(cx) or not is_integer_work(cx):
        return None
    for fn in cx["team"]["funcs"]:
        lines = [n for n in nodes_matching(fn, DIVIDE)
                 if "'0'" not in n["text"] or "%" in n["text"]]
        if len(lines) < 2:
            continue
        return hit("convert.divide",
                   [ev(fn, n["line"], "cuts the integer") for n in lines[:2]],
                   [ev(fn, n["line"], "again") for n in lines[2:3]], [fn])
    return None


def rule_convert_recursive(cx):
    """A convert function that calls itself on a smaller piece."""
    for fn in cx["team"]["funcs"]:
        own = [c for c in fn["calls"] if c["name"] == fn["name"]]
        cuts = [c for c in own if any(
            re.search(r"[-+/%]", a) for a in c["args"])]
        if not cuts or not (fn in cx["convert"] or is_cutting(fn)):
            continue
        return hit("convert.recursive",
                   [ev(fn, c["line"], "calls itself on a smaller piece")
                    for c in cuts[:2]],
                   [ev(fn, fn["line"], "the function that does")], [fn])
    return None


def is_cutting(fn):
    return bool(DIVIDE.search(fn["code"]) or re.search(r"[/%]\s*\w+", fn["code"]))


# ------------------------------------------------------------------- print

def writes_in(cx, gid):
    """(fn, call) of every write reached from a function."""
    found = []
    for g in sorted(cx["reach"][gid]):
        fn = cx["team"]["by_gid"][g]
        found += [(fn, c) for c in fn["calls"] if c["name"] == "write"]
    return found


def word_writes(cx, gid):
    """Writes that are not an error message: no string literal, or only
    spaces and newlines."""
    out = []
    for fn, call in writes_in(cx, gid):
        literal = re.match(r'"((?:[^"\\]|\\.)*)"', call["args"][1]
                           if len(call["args"]) > 1 else "")
        if literal is None:
            out.append((fn, call))
    # words on fd 2 only count when nothing at all goes to another fd
    others = [pair for pair in out if not is_to_error(pair[1])]
    if others or any(not is_to_error(call)
                     for _, call in cx["outside"].get("write", [])):
        return others
    return out


def spaces_in(cx, gid):
    return [(fn, c) for fn, c in writes_in(cx, gid)
            if len(c["args"]) > 1 and c["args"][1].strip() == '" "']


def is_to_error(call):
    return bool(call["args"]) and call["args"][0].strip() in ERROR_FDS


def rule_print_direct(cx):
    """The functions that cut the number reach write themselves."""
    for fn in cx["convert"]:
        writes = word_writes(cx, fn["gid"])
        if not writes:
            continue
        writer, call = writes[0]
        return hit("print.direct",
                   [ev(fn, fn["line"], "cuts the number and reaches write"),
                    ev(writer, call["line"], "each word written here")],
                   [ev(w, c["line"], "and here")
                    for w, c in (writes[1:] + spaces_in(cx, fn["gid"]))[:1]],
                   [fn])
    return None


JOIN = re.compile(r"(\w+)\s*\[[^\]]*\]\s*=\s*\w+\s*\[|\*\w+\+?\+?\s*=\s*\*")


def rule_print_build(cx):
    """No write under the cutting functions; texts are joined there."""
    if rule_print_direct(cx):
        return None
    for fn in cx["convert"]:
        joins = []
        for g in sorted(cx["reach"][fn["gid"]]):
            other = cx["team"]["by_gid"][g]
            nodes = [n for n in nodes_matching(other, JOIN) if in_loop(n)]
            if nodes and is_join(other, nodes):
                joins.append((other, nodes[-1]))
        if not joins or not collects_text(fn):
            continue
        other, node = joins[0]
        ends = cx["outside"].get("write", [])
        return hit("print.build",
                   [ev(fn, fn["line"], "cuts the number, writes nothing"),
                    ev(other, node["line"], "copies texts together")],
                   [ev(f, c["line"], "written at the end")
                    for f, c in ends[:1]], [fn])
    return None


def is_join(fn, copies):
    """Two texts put one after the other: two copy loops, or one that adds
    to a text (two texts in, nothing else). Copying digits is neither."""
    if len(copies) >= 2:
        return True
    texts = [p for p in fn["params"] if p["base"] == "char" and p["ptr"] == 1]
    return len(texts) == 2 and len(fn["params"]) == 2


def collects_text(fn):
    """Does it hand a text on: returns char *, or fills a char * it got?"""
    if "char" in fn["ret"] and "*" in fn["ret"]:
        return True
    return any(p["base"] == "char" and p["ptr"] == 1 for p in fn["params"])


def rule_print_words(cx):
    """Words put in an array, the array written after."""
    if rule_print_direct(cx) or rule_print_build(cx):
        return None
    pattern = re.compile(r"\w+\s*\[[^\]]*\]\s*=[^=]")
    for fn in cx["convert"]:
        arrays = {p["name"] for p in fn["params"] + fn["decls"]
                  if p["base"] == "char" and p["ptr"] + len(p["dims"]) >= 2}
        for node in nodes_matching(fn, pattern):
            if node["text"].split("[")[0].strip() in arrays:
                return hit("print.words",
                           [ev(fn, node["line"], "a word put in the array")],
                           [ev(fn, fn["line"], "nothing written here")], [fn])
    return None


RULES_CONVERT = [rule_convert_pad, rule_convert_position, rule_convert_groups,
                 rule_convert_greedy, rule_convert_divide]
RULES_CONVERT_ALSO = [rule_convert_recursive]
RULES_PRINT = [rule_print_direct, rule_print_build, rule_print_words]
