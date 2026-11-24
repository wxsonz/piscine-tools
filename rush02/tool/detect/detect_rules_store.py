"""Rules for `store`: how the dictionary's words are kept."""

import re

from cteam import cteam_line

from .detect_hits import ev, hit


def struct_context(cx, struct):
    """The reading context of the file a struct is in."""
    for item in cx["team"]["files"]:
        if item["rel"] == struct["file"]:
            return item["ctx"]
    return None


def struct_ev(cx, struct, line, why):
    ctx = struct_context(cx, struct)
    return {"file": struct["file"], "line": line,
            "text": cteam_line(ctx, line) if ctx else "", "why": why}


def char_fields(struct):
    return [f for f in struct["fields"] if f["base"] == "char"
            and f["ptr"] + len(f["dims"]) == 1]


def is_same_kind(struct, field):
    """A pointer to its own struct: `struct s_dict *next` in t_dict."""
    own = re.sub(r"^[ts]_", "", struct["name"])
    return own in {re.sub(r"^[ts]_", "", word)
                   for word in re.findall(r"\w+", field["text"])
                   if word != field["name"]}


def users(cx, struct):
    """Functions whose text names the struct."""
    name = re.compile(rf"\b{re.escape(struct['name'])}\b")
    return [f for f in cx["team"]["funcs"] if name.search(f["code"])
            or any(name.search(p["text"]) for p in f["params"])]


def rule_store_list(cx):
    """A struct with a pointer to its own kind, beside a word."""
    for struct in cx["team"]["structs"]:
        links = [f for f in struct["fields"] if f["ptr"] == 1
                 and not f["dims"] and is_same_kind(struct, f)]
        words = char_fields(struct)
        if not links or not words:
            continue
        used = users(cx, struct)
        walks = [(fn, n) for fn in cx["team"]["funcs"] for n in fn["nodes"]
                 if re.search(rf"=\s*\w+\s*->\s*{links[0]['name']}\b",
                              n["text"])]
        if not walks:
            continue
        return hit("store.list",
                   [struct_ev(cx, struct, links[0]["line"],
                              "a pointer to the next node"),
                    struct_ev(cx, struct, words[0]["line"], "the word")],
                   [ev(fn, n["line"], "walks to the next node")
                    for fn, n in walks[:1]], used[:1])
    return None


def rule_store_slots(cx):
    """Arrays of words, one array per kind of number: a digit is the index."""
    for struct in cx["team"]["structs"]:
        arrays = [f for f in struct["fields"] if f["base"] == "char"
                  and f["ptr"] == 1 and len(f["dims"]) == 1
                  or f["base"] == "char" and f["ptr"] == 2]
        indexed = index_by_digit(cx, [f["name"] for f in arrays])
        if len(arrays) < 2 or not indexed:
            continue
        return hit("store.slots",
                   [struct_ev(cx, struct, f["line"], "an array for one kind "
                              "of word") for f in arrays[:2]],
                   [ev(fn, n["line"], "the digit is the index")
                    for fn, n in indexed[:1]], [indexed[0][0]])
    return None


def index_by_digit(cx, names):
    found = []
    for name in names:
        pattern = re.compile(rf"\b{re.escape(name)}\s*\[.*-\s*('0'|48)")
        for fn in cx["team"]["funcs"]:
            found += [(fn, n) for n in fn["nodes"] if pattern.search(n["text"])]
    return found


def rule_store_array(cx):
    """A struct with a key and a word, many of them in a row."""
    for struct in cx["team"]["structs"]:
        fields = [f for f in struct["fields"]
                  if not f["dims"] or f["base"] == "char"]
        words = char_fields(struct)
        if len(fields) < 2 or not words or rule_store_list(cx):
            continue
        # 1. many: indexed, or memory for several
        many = []
        pattern = re.compile(r"\w+\s*\[[^\]]+\]\s*\.\s*(\w+)")
        names = {f["name"] for f in struct["fields"]}
        for fn in cx["team"]["funcs"]:
            for node in fn["nodes"]:
                match = pattern.search(node["text"])
                if match and match.group(1) in names:
                    many.append((fn, node))
        if not many:
            continue
        return hit("store.array",
                   [struct_ev(cx, struct, words[0]["line"],
                              "a key and a word together"),
                    ev(many[0][0], many[0][1]["line"],
                       "one of many, by its index")],
                   [struct_ev(cx, struct, words[-1]["line"],
                              "the word's field")], [many[0][0]])
    return None


def double_pointers(cx):
    """(fn, decl) of every char ** that is not argv."""
    return [(fn, d) for fn in cx["team"]["funcs"] for d in fn["decls"]
            if d["base"] == "char" and d["ptr"] + len(d["dims"]) >= 2]


def struct_words(cx):
    return [s for s in cx["team"]["structs"] if len(char_fields(s)) >= 1]


def rule_store_parallel(cx):
    """Two char ** filled at the same index."""
    if rule_store_list(cx) or rule_store_array(cx) or rule_store_slots(cx):
        return None
    fill = re.compile(r"(\w+)\s*\[\s*(\w+)\s*\]\s*=[^=]")
    for fn in cx["team"]["funcs"]:
        names = {}
        for node in fn["nodes"]:
            match = fill.search(node["text"])
            if match and node["k"] == "stmt":
                names.setdefault(match.group(2), {})[match.group(1)] = node
        texts = {p["name"] for p in fn["params"] + fn["decls"]
                 if p["base"] == "char" and p["ptr"] + len(p["dims"]) >= 2}
        for filled in names.values():
            both = [name for name in filled if name in texts]
            if len(both) >= 2:
                return hit("store.parallel",
                           [ev(fn, filled[b]["line"], "one of the two arrays, "
                               "same index") for b in both[:2]],
                           [ev(fn, fn["line"], "both are char **")], [fn])
    return None


def rule_store_lines(cx):
    """The text cut into lines; the key is looked for in each line."""
    if struct_words(cx) or rule_store_parallel(cx):
        return None
    arrays = double_pointers(cx)
    if not arrays or not cx["key"]:
        return None
    fn, decl = arrays[0]
    return hit("store.lines",
               [ev(fn, decl["line"], "an array of texts"),
                ev(cx["key"][0], cx["key"][0]["line"],
                   "looks for the key inside a line")], [], [fn])


def rule_store_raw(cx):
    """No struct, no array of texts: the file's text is searched each time."""
    if struct_words(cx) or double_pointers(cx) or not cx["key"]:
        return None
    for fn in cx["key"]:
        callers = [f for f in cx["team"]["funcs"]
                   if fn["gid"] in cx["reach"][f["gid"]]
                   and f in cx["convert"]]
        news = [lit for lit in fn["literals"] if lit["value"] == "\n"]
        if not callers:
            continue
        return hit("store.raw",
                   [ev(fn, fn["line"], "searches the text for a key"),
                    ev(callers[0], callers[0]["line"],
                       "asked again for every word")],
                   [ev(fn, lit["line"], "goes from line to line")
                    for lit in news[:1]], [fn])
    return None


RULES_STORE = [rule_store_list, rule_store_slots, rule_store_array,
               rule_store_parallel, rule_store_lines, rule_store_raw]
