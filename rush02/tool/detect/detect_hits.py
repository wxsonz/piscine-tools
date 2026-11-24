"""What a rule returns: the entry's id, how sure, and the lines that prove it."""

from cteam import cteam_line


def ev(fn, line, why):
    return {"file": fn["file"], "line": line,
            "text": cteam_line(fn["ctx"], line), "why": why}


def where(fn):
    return {"file": fn["file"], "func": fn["name"], "line": fn["line"]}


def hit(entry_id, required, support, functions):
    """required, support: evidence lists. More evidence, more score."""
    return {"id": entry_id, "score": 2 * len(required) + len(support),
            "support": len(support), "evidence": required + support,
            "where": [where(fn) for fn in functions]}


def nodes_matching(fn, pattern):
    return [node for node in fn["nodes"] if pattern.search(node["text"])]
