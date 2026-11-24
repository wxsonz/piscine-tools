"""SHAPE rules: folder names, contracts, crossings, what git holds."""

import ast
import os
import re

PATTERN_NAMES = {"utils", "util", "helpers", "helper", "common", "misc",
                 "shared", "shared_stuff", "manager", "managers", "services",
                 "lib2", "stuff", "core", "base"}
HEADINGS = ["Job", "Owns", "Publishes", "Uses", "Behaviours"]
CONTRACT_FLAG_LINES = 60
TRACKED_CAP_BYTES = 1_000_000
NEVER_TRACKED = re.compile(r"(^|/)(repo|reports|__pycache__|node_modules)/"
                           r"|\.(pyc|o|out|pdf)$")


def shape_names(repo):
    """SHAPE-1: a folder is named after its job."""
    return [f"{f.path}/: SHAPE-1: a pattern name; name it after its job"
            for f in repo.folders if f.name in PATTERN_NAMES]


def shape_contracts(repo):
    """SHAPE-2: every folder has a contract, with its kind."""
    errors = []
    for f in repo.folders:
        where = f"{f.path}/CONTRACT.md"
        if not f.contract:
            errors.append(f"{where}: SHAPE-2: missing")
            continue
        for head in HEADINGS:
            if not re.search(rf"^## {head}\b", f.contract, re.M):
                errors.append(f"{where}: SHAPE-2: no `## {head}`")
        if not f.kind:
            errors.append(f"{where}: SHAPE-5: no `Kind: core | edge | shell`")
        if not re.search(r"^- \*\*B1\*\*", f.contract, re.M):
            errors.append(f"{where}: SHAPE-2: no behaviour **B1**")
    return errors


def shape_crossings(repo):
    """SHAPE-3: folders meet only through what the contract publishes."""
    errors = []
    published = {f.path: published_names(f) for f in repo.folders}
    for f in repo.folders:
        near = neighbours(repo, f)
        for src in f.files:
            for node in ast.walk(src.tree):
                errors += crossing_errors(f, src, node, near, published)
    return errors


def neighbours(repo, folder):
    """The folders this one can import: {name: path}. Its own tool's folders
    hide root folders of the same name, like sys.path does."""
    tool = os.path.dirname(folder.path)
    near = {f.name: f.path for f in repo.folders
            if os.path.dirname(f.path) == ""}
    near.update({f.name: f.path for f in repo.folders
                 if os.path.dirname(f.path) == tool})
    return near


def published_names(folder):
    """The names a folder's __init__.py brings in, or None without one."""
    for src in folder.files:
        if src.name == "__init__.py":
            return {a.asname or a.name for n in ast.walk(src.tree)
                    if isinstance(n, ast.ImportFrom) for a in n.names}
    return None


def crossing_errors(folder, src, node, near, published):
    errors = []
    # 1. which folder, and which names
    if isinstance(node, ast.Import):
        targets = [(a.name, None) for a in node.names]
    elif isinstance(node, ast.ImportFrom) and node.level == 0:
        targets = [(node.module or "", [a.name for a in node.names])]
    elif isinstance(node, ast.ImportFrom) and node.level > 1:
        return [f"{src.path}:{node.lineno}: SHAPE-3: relative import "
                "out of the folder"]
    else:
        return []
    # 2. another folder: its published names only, named under Uses
    for module, names in targets:
        head = module.split(".")[0]
        if head not in near or near[head] == folder.path:
            continue
        where = f"{src.path}:{node.lineno}"
        if "." in module:
            errors.append(f"{where}: SHAPE-3: imports the inside of {head}/")
        elif names is None:
            errors.append(f"{where}: SHAPE-3: `import {head}`; use "
                          f"`from {head} import <published name>`")
        else:
            for name in names:
                if name not in (published[near[head]] or ()):
                    errors.append(f"{where}: SHAPE-3: {head}/ doesn't "
                                  f"publish {name}")
        if f"`{head}/`" not in section(folder.contract, "Uses"):
            errors.append(f"{folder.path}/CONTRACT.md: SHAPE-2: Uses doesn't "
                          f"name `{head}/` ({src.name} imports it)")
    return errors


def shape_published(repo):
    """SHAPE-2, PLAN-6: __init__.py and the contract publish the same names."""
    errors = []
    for f in repo.folders:
        listed = section(f.contract, "Publishes")
        for name in sorted(published_names(f) or ()):
            if not name.startswith("_") and name not in listed:
                errors.append(f"{f.path}/CONTRACT.md: SHAPE-2: Publishes "
                              f"doesn't name {name}")
    return errors


def section(contract, head):
    found = re.search(rf"^## {head}\b.*?(?=^## |\Z)", contract, re.M | re.S)
    return found.group(0) if found else ""


def shape_git(repo):
    """SHAPE-7: git holds only what we make."""
    errors = []
    for path in repo.tracked:
        if NEVER_TRACKED.search(path):
            errors.append(f"{path}: SHAPE-7: gathered or generated, not ours")
        size = os.lstat(os.path.join(repo.root, path)).st_size
        if size > TRACKED_CAP_BYTES:
            errors.append(f"{path}: SHAPE-7: {size} bytes in git")
    return errors


def shape_contract_flags(repo):
    """Review flag: a long contract may mean two jobs."""
    return [f"{f.path}/CONTRACT.md: {f.contract.count(chr(10))} lines"
            for f in repo.folders
            if f.contract.count("\n") > CONTRACT_FLAG_LINES]
