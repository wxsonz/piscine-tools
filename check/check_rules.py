"""Every rule, in one list (the check's table of contents). See CONTRACT.md."""

import os

from .check_code import (code_long_lines, code_size_flags, code_state,
                         code_style, code_world)
from .check_proof import proof_behaviours
from .check_repo import read_text
from .check_shape import (shape_contract_flags, shape_contracts,
                          shape_crossings, shape_git, shape_names,
                          shape_published)
from .check_web import web_remote, web_style

RATCHET = "check/ratchet.txt"


def rule_long_lines(repo):
    """CODE-10: no new long lines. ratchet.txt holds the old ones; a count
    may only go down (decisions/003-long-lines-ratchet.md)."""
    errors = []
    allowed = read_ratchet(repo.root)
    now = code_long_lines(repo)
    # 1. more than allowed
    for path, count in sorted(now.items()):
        if count > allowed.get(path, 0):
            errors.append(f"{path}: CODE-10: {count} line(s) over 100 "
                          f"columns, {allowed.get(path, 0)} allowed")
    # 2. fewer than allowed: the ratchet turns
    for path, count in sorted(allowed.items()):
        if now.get(path, 0) < count:
            errors.append(f"{RATCHET}: {path} is down to {now.get(path, 0)}: "
                          "lower its number")
    return errors


def read_ratchet(root_abs):
    allowed = {}
    for line in read_text(os.path.join(root_abs, RATCHET)).split("\n"):
        parts = line.split("#")[0].split()
        if len(parts) == 2:
            allowed[parts[0]] = int(parts[1])
    return allowed


RULES = [shape_names, shape_contracts, shape_crossings, shape_published,
         shape_git, code_world, code_state, code_style, rule_long_lines,
         web_style, web_remote, proof_behaviours]


def check_rules(repo):
    """[error text], every broken rule; empty when the repo follows the book."""
    errors = []
    for rule in RULES:
        errors += rule(repo)
    return sorted(set(errors))


def check_flags(repo):
    """[text]: things to look at in review, never failures (CODE-2)."""
    return code_size_flags(repo) + shape_contract_flags(repo)
