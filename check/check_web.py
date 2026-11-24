"""CODE-10 and project rules on our JS and CSS (rush01/decisions/003)."""

import os
import re

KNR = re.compile(r"(\)|\belse|\bdo|\btry|\bfinally|=>)\s*\{\s*(//.*)?$")
CAMEL = re.compile(r"\b(?:function|const|let|var)\s+([a-z]+[A-Z]\w*)")
REMOTE = re.compile(r"(?:src|href)=[\"']https?://|@import\s+url\(.?https?:"
                    r"|url\([\"']?https?:")
TOOLS_WITH_JS_STYLE = ("rush01/", "rush02/", "teamweb/")


def web_style(repo):
    """CODE-10: Allman, tabs, snake_case in the JS written under the book."""
    errors = []
    for path in web_files(repo, (".js",)):
        if not path.startswith(TOOLS_WITH_JS_STYLE):
            continue
        with open(os.path.join(repo.root, path), encoding="utf-8") as fh:
            for no, line in enumerate(fh, 1):
                for why in line_errors(line.rstrip("\n")):
                    errors.append(f"{path}:{no}: CODE-10: {why}")
    return errors


def line_errors(line):
    errors = []
    if KNR.search(line):
        errors.append("brace on the same line (Allman)")
    if re.match(r" {4,}\S", line):
        errors.append("spaces for indentation (tabs)")
    camel = CAMEL.search(line)
    if camel:
        errors.append(f"{camel.group(1)}: snake_case")
    return errors


def web_remote(repo):
    """SHAPE-6: no CDN; everything the pages load is in the repo."""
    errors = []
    for path in web_files(repo, (".js", ".css", ".html")):
        with open(os.path.join(repo.root, path), encoding="utf-8") as fh:
            for no, line in enumerate(fh, 1):
                if REMOTE.search(line):
                    errors.append(f"{path}:{no}: SHAPE-6: loads a remote file")
    return errors


def web_files(repo, endings):
    return [p for p in repo.tracked if p.endswith(endings)
            and ("/www/" in p or p.startswith("look/"))
            and not os.path.islink(os.path.join(repo.root, p))]
