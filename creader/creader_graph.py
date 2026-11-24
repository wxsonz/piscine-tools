"""The call graph across parsed files. See CONTRACT.md."""

from collections import Counter


def creader_build_graph(parsed_files, externals=("write",)):
    """Nodes for every function (+ external sinks it calls), edges caller->callee.
    A call to a name defined in several files links to all of them (ambiguous)."""
    funcs = [fn for P in parsed_files for fn in P.funcs]
    by_name = {}
    for fn in funcs:
        by_name.setdefault(fn.name, []).append(fn)
    nodes = {fn.id: {"id": fn.id, "name": fn.name, "file": fn.file, "fn": fn}
             for fn in funcs}
    edges = Counter()
    ambiguous = set()
    for fn in funcs:
        for callee, _ in fn.calls:
            targets = by_name.get(callee)
            if targets:
                same = [t for t in targets if t.file == fn.file]
                tg = same or targets
                for t in tg:
                    edges[(fn.id, t.id)] += 1
                    if len(tg) > 1:
                        ambiguous.add((fn.id, t.id))
            elif callee in externals or externals == "*":
                eid = "ext::" + callee
                nodes.setdefault(eid, {"id": eid, "name": callee, "file": None, "fn": None})
                edges[(fn.id, eid)] += 1
    return nodes, edges, ambiguous
