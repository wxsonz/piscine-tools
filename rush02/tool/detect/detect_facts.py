"""Plain facts of each part, said as facts: never a verdict."""

import re

ERROR_TEXT = re.compile(r'"(Error|Dict Error)\\n"')


def fact(key, text):
    return {"key": key, "text": text}


def facts_make(cx):
    """-> {part: [{"key", "text"}]}"""
    return {"check": facts_check(cx), "load": facts_load(cx),
            "store": facts_store(cx), "convert": facts_convert(cx),
            "print": facts_print(cx)}


def facts_check(cx):
    facts = []
    main = cx["main"]
    if main:
        counts = re.findall(r"\b\w+\s*[!=<>]=?\s*([1-9])\b",
                            " ".join(n["text"] for n in main["nodes"]
                                     if n["k"] == "if"))
        if counts:
            facts.append(fact("argc", "main compares with "
                              + ", ".join(sorted(set(counts)))))
    return facts


def facts_load(cx):
    facts = []
    team = cx["team"]
    closes = cx["outside"].get("close", [])
    if cx["opens"] and not closes:
        facts.append(fact("close", "open is called, close never is"))
    names = [lit["value"] for f in team["funcs"] for lit in f["literals"]
             if lit["text"].startswith('"') and lit["value"].endswith(".dict")]
    names += [d["value"].strip('"') for d in team["define_list"]
              if ".dict" in str(d["value"])]
    for name in sorted(set(names)):
        facts.append(fact("path", f"default dictionary: {name}"))
    return facts


def facts_store(cx):
    mallocs = len(cx["outside"].get("malloc", []))
    frees = len(cx["outside"].get("free", []))
    return [fact("memory", f"{mallocs} malloc call(s), {frees} free call(s) "
                 "in the code")]


def facts_convert(cx):
    types = set()
    for fn in cx["convert"]:
        for decl in fn["params"]:
            if decl["base"] in ("int", "long") and not decl["ptr"] \
                    and re.search(r"long|unsigned", decl["text"]):
                types.add(" ".join(decl["text"].split()[:-1]))
    return [fact("type", "a number kept in " + t) for t in sorted(types)]


def facts_print(cx):
    fds = set()
    for _, call in cx["outside"].get("write", []):
        fds.add(call["args"][0].strip() if call["args"] else "?")
    texts = set()
    for fn in cx["team"]["funcs"]:
        texts |= {m.group(1) for m in ERROR_TEXT.finditer(fn["code"])}
    facts = [fact("fd", "write to fd " + ", ".join(sorted(fds)))]
    if "Dict Error" not in texts:
        facts.append(fact("dict_error", "no \"Dict Error\\n\" text in the code"))
    return facts
