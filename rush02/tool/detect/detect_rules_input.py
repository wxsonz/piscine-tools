"""Rules for `check` (the argument) and `load` (reading the dictionary)."""

import re

from .detect_context import (ATOI, context_int, in_loop, is_atoi,
                             is_checked_by_helper, is_digit_check)
from .detect_hits import ev, hit, nodes_matching

DIGIT_LINE = re.compile(r"'0'|'9'|\b48\b|\b57\b")
BIG_BUFFER = 256
NUMBER_WORDS = {"zero", "one", "two", "seven", "eleven", "twelve", "twenty",
                "ninety", "hundred", "thousand", "million"}


def before_atoi(cx):
    """The functions given the argument, up to the first that builds an
    integer from it: what is checked after that is not the argument's check."""
    found = []
    for fn in cx["arg"]:
        if is_atoi(fn):
            break
        found.append(fn)
    return found


def rule_check_digits(cx):
    for fn in before_atoi(cx):
        if not is_digit_check(fn):
            continue
        lines = nodes_matching(fn, DIGIT_LINE)
        required = [ev(fn, n["line"], "compares each character with '0' "
                       "and '9'") for n in lines[:2]]
        loops = [n for n in fn["nodes"] if n["k"] == "loop"]
        support = [ev(fn, loops[0]["line"], "walks the whole argument")]
        return hit("check.digits", required, support, [fn])
    for fn in before_atoi(cx):
        helper = is_checked_by_helper(cx, fn)
        if helper is None:
            continue
        calls = [c for c in fn["calls"] if c["name"] == helper["name"]]
        return hit("check.digits",
                   [ev(fn, calls[0]["line"], "asks for each character"),
                    ev(helper, nodes_matching(helper, DIGIT_LINE)[0]["line"],
                       "is it between '0' and '9'?")],
                   [ev(fn, fn["line"], "walks the whole argument")],
                   [fn, helper])
    return None


def rule_check_atoi(cx):
    for fn in cx["arg"]:
        if not is_atoi(fn):
            continue
        lines = nodes_matching(fn, ATOI)
        required = [ev(fn, n["line"], "builds an integer digit by digit")
                    for n in lines[:1]]
        loops = [n for n in fn["nodes"] if n["k"] == "loop"]
        support = [ev(fn, n["line"], "over the argument's characters")
                   for n in loops[:1]]
        return hit("check.atoi", required, support, [fn])
    return None


def read_calls(cx):
    return [(fn, call) for fn in cx["reads"] for call in fn["calls"]
            if call["name"] == "read" and len(call["args"]) == 3]


def rule_load_byte(cx):
    for fn, call in read_calls(cx):
        if context_int(cx, call["args"][2]) == 1:
            required = [ev(fn, call["line"], "reads one byte at a time")]
            support = []
            if in_loop(call) or call["node"]["k"] == "loop":
                support = [ev(fn, call["line"], "again and again, in a loop")]
            return hit("load.byte", required, support, [fn])
    return None


def is_looped(call):
    return in_loop(call) or call["node"]["k"] == "loop"


def rule_load_grow(cx):
    """A read in a loop, and memory made again in the same loop."""
    for fn, call in read_calls(cx):
        if context_int(cx, call["args"][2]) == 1 or not is_looped(call):
            continue
        for other in fn["calls"]:
            if not in_loop(other) or not makes_memory(cx, fn, other):
                continue
            return hit("load.grow",
                       [ev(fn, call["line"], "reads a piece, in a loop"),
                        ev(fn, other["line"], "joins it to a text allocated "
                           "again")], [ev(fn, call["line"], "a fixed buffer, "
                                          "any file size")], [fn])
    return None


def makes_memory(cx, fn, call):
    if call["name"] == "malloc":
        return True
    team = cx["team"]
    return any("malloc" in reached_outside(cx, g)
               for g in team["callees"].get(fn["gid"], ())
               if team["by_gid"][g]["name"] == call["name"])


def reached_outside(cx, gid):
    """Names of the outside functions reached from a function."""
    names = set()
    for g in cx["reach"][gid]:
        names |= cx["team"]["ext"].get(g, set())
    return names


def rule_load_big(cx):
    """One read, not in a loop, into a buffer with a fixed size."""
    for fn, call in read_calls(cx):
        size = context_int(cx, call["args"][2])
        if is_looped(call) or size is None or size < BIG_BUFFER:
            continue
        return hit("load.big", [ev(fn, call["line"],
                                   f"one read of at most {size} bytes")],
                   [ev(fn, call["line"], "not in a loop")], [fn])
    return None


def rule_load_count(cx):
    """Two opens: the size is counted first, memory made from the count."""
    opens = [(fn, c) for fn in cx["opens"] for c in fn["calls"]
             if c["name"] == "open"]
    counted = []
    for fn, call in read_calls(cx):
        if is_looped(call) and counts_in_loop(fn):
            counted.append((fn, call))
    if len(opens) < 2 or not counted:
        return None
    fn, call = counted[0]
    return hit("load.count",
               [ev(fn, call["line"], "a first pass only counts"),
                ev(opens[-1][0], opens[-1][1]["line"],
                   "the file is opened again")],
               [ev(opens[0][0], opens[0][1]["line"], "opened once here")],
               [fn])


COUNT = re.compile(r"\b(\w+)\s*(\+\+|\+=)|\+\+\s*\w+")


def counts_in_loop(fn):
    """Counting only: a counter moves in the loop, nothing is stored."""
    loops = [n for n in fn["nodes"] if n["k"] == "loop"]
    has_count = any(COUNT.search(n["text"]) for n in fn["nodes"]
                    if n["k"] == "stmt" and in_loop(n))
    makes = any(c["name"] == "malloc" for c in fn["calls"])
    return bool(loops and has_count and not makes
                and "return" in {n["k"] for n in fn["nodes"]})


def rule_load_code(cx):
    """No read at all, and the words are strings in the code."""
    if read_calls(cx):
        return None
    found = []
    for fn in cx["team"]["funcs"]:
        for lit in fn["literals"]:
            if lit["text"].startswith('"') \
                    and lit["value"].strip() in NUMBER_WORDS:
                found.append((fn, lit))
    if len(found) < 3:
        return None
    return hit("load.code", [ev(fn, lit["line"], "a number word in the code")
                             for fn, lit in found[:3]],
               [ev(found[0][0], found[0][0]["line"],
                   "read() is never called")], [found[0][0]])


RULES_CHECK = [rule_check_digits, rule_check_atoi]
RULES_LOAD = [rule_load_byte, rule_load_count, rule_load_grow, rule_load_big,
              rule_load_code]
