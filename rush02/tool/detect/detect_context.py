"""Roles: which functions see the argument, read the file, know the words,
turn the number into words. Found by what they do and who calls whom, never
by their names.
"""

import re

from cteam import cteam_int

ARG_HOPS = 4
DIGIT_FROM = re.compile(r"'0'")
DIGIT_TO = re.compile(r"'9'")
# n = n * 10 + (c - '0'): the same name on both sides
ATOI = re.compile(r"\b(\w+)\s*=.*(\b\1\s*\*\s*10\b|\b10\s*\*\s*\1\b)"
                  r"|\b\w+\s*\*=\s*10\b")


def context_make(team):
    """-> cx: everything the rules look at."""
    mains = [f for f in team["funcs"] if f["name"] == "main"]
    cx = {"team": team, "main": mains[0] if mains else None,
          "reach": {f["gid"]: context_reach(team, f["gid"])
                    for f in team["funcs"]}}
    cx["reads"] = [f for f in team["funcs"]
                   if any(c["name"] == "read" for c in f["calls"])]
    cx["opens"] = [f for f in team["funcs"]
                   if any(c["name"] == "open" for c in f["calls"])]
    cx["arg"] = context_arg_functions(team, cx["main"])
    cx["load"] = context_load_functions(team, cx)
    cx["key"] = context_key_parsers(team, cx)
    cx["convert"] = context_convert_functions(team, cx)
    cx["outside"] = context_outside(team)
    return cx


def context_reach(team, gid):
    """Every function reached from this one, itself included."""
    seen = {gid}
    todo = [gid]
    while todo:
        for callee in team["callees"].get(todo.pop(), ()):
            if callee not in seen:
                seen.add(callee)
                todo.append(callee)
    return seen


def context_arg_functions(team, main):
    """Functions given the argument: main passes argv[...] (or a variable
    set from it), then they pass their own parameter on."""
    if main is None:
        return []
    found = []
    seen = set()
    todo = [(main, argument_names(main, argv_names(main)), 0)]
    while todo:
        fn, names, hops = todo.pop(0)
        for call in fn["calls"]:
            spots = [i for i, arg in enumerate(call["args"])
                     if mentions(arg, names)]
            if not spots or hops >= ARG_HOPS:
                continue
            for callee in callees_named(team, fn, call["name"]):
                params = [callee["params"][i]["name"] for i in spots
                          if i < len(callee["params"])]
                if callee["gid"] not in seen:
                    seen.add(callee["gid"])
                    found.append(callee)
                    todo.append((callee, argument_names(callee, params),
                                 hops + 1))
    return found


def argv_names(main):
    return {p["name"] for p in main["params"] if p["ptr"] + len(p["dims"]) > 1}


def argument_names(fn, names):
    """These names, and the variables of fn set from them."""
    names = set(names)
    for node in fn["nodes"]:
        set_from = re.match(r"\**(\w+)\s*=[^=]", node["text"])
        if set_from and mentions(node["text"][set_from.end() - 1:], names):
            names.add(set_from.group(1))
    return names


def mentions(text, names):
    return any(re.search(rf"\b{re.escape(n)}\b", text) for n in names)


def callees_named(team, fn, name):
    """The team's functions of this name that fn calls."""
    return [team["by_gid"][g] for g in sorted(team["callees"].get(fn["gid"],
                                                                  ()))
            if team["by_gid"][g]["name"] == name]


def context_load_functions(team, cx):
    """The functions between main and read(): they load the file."""
    readers = {f["gid"] for f in cx["reads"]}
    return [f for f in team["funcs"] if f["name"] != "main"
            and cx["reach"][f["gid"]] & readers]


def context_key_parsers(team, cx):
    """Functions that look for the `:` of a dictionary line."""
    return [f for f in team["funcs"]
            if any(lit["value"] == ":" and lit["text"].startswith("'")
                   for lit in f["literals"]) or "58" in numbers_of(f)]


def numbers_of(fn):
    return set(re.findall(r"\b\d+\b", fn["code"]))


CONVERT_SIGNS = [
    re.compile(r"[%/]\s*3\b"), re.compile(r"\+=?\s*3\b"),
    re.compile(r"-=?\s*3\b"), re.compile(r"[%/]=?\s*10+\b"),
    re.compile(r"==\s*'1'"), re.compile(r"!=\s*'0'|==\s*'0'")]


def context_convert_functions(team, cx):
    """Functions that cut the number: at least one sign, and not the ones
    that load the file, parse its lines or check the argument's digits."""
    skip = {f["gid"] for f in cx["reads"] + cx["key"]}
    found = []
    for fn in team["funcs"]:
        if fn["gid"] in skip or fn["name"] == "main" or is_digit_check(fn) \
                or is_atoi(fn):
            continue
        signs = sum(1 for sign in CONVERT_SIGNS if sign.search(fn["code"]))
        if signs:
            found.append((signs, fn))
    found.sort(key=lambda pair: -pair[0])
    return [fn for _, fn in found]


def is_digit_check(fn):
    """A loop over characters comparing with '0' and '9'; no arithmetic on
    the digits."""
    has_range = (DIGIT_FROM.search(fn["code"]) and DIGIT_TO.search(fn["code"])
                 or {"48", "57"} <= numbers_of(fn))
    has_loop = any(n["k"] == "loop" for n in fn["nodes"])
    return bool(has_range and has_loop and not is_atoi(fn)
                and not any(c["name"] == "malloc" for c in fn["calls"]))


def is_checked_by_helper(cx, fn):
    """A loop that asks a one-character helper ('0' to '9') each time."""
    team = cx["team"]
    if not any(n["k"] == "loop" for n in fn["nodes"]) or is_atoi(fn):
        return None
    for gid in sorted(team["callees"].get(fn["gid"], ())):
        helper = team["by_gid"][gid]
        loops = any(n["k"] == "loop" for n in helper["nodes"])
        if DIGIT_FROM.search(helper["code"]) and DIGIT_TO.search(helper["code"]) \
                and not loops and "malloc" not in helper["code"]:
            return helper
    return None


def is_atoi(fn):
    return any(ATOI.search(node["text"]) for node in fn["nodes"])


def context_outside(team):
    """{name of an outside function: [(fn, call)]}."""
    out = {}
    own = {f["name"] for f in team["funcs"]}
    for fn in team["funcs"]:
        for call in fn["calls"]:
            if call["name"] not in own:
                out.setdefault(call["name"], []).append((fn, call))
    return out


def context_int(cx, text):
    text = re.sub(r"sizeof\s*\(\s*char\s*\)", "1", text)
    return cteam_int(text, cx["team"]["defines"])


def in_loop(item):
    """Is this call or node inside a loop of its function?"""
    return any(level["k"] == "loop" for level in item["stack"])
