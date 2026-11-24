"""Turn a subject PDF into subject.txt text, and save it."""

import os
import re
import shutil
import subprocess

from .subject_read import EX_HEAD, clean_rows, derive_rush

SUBJECT_TEMPLATE = """\
# rush00 subject — fill this from the REAL subject of the day.
# Anything here overrides the tool's built-in core. Without a "== rushNN"
# section a rush is checked for self-consistency against the team's own
# output, and its pattern tile is shown for you to compare with the PDF.
#
#   rush00 subject today.pdf    fills this file from the PDF (review it!)

dir      = ex00
files    = main.c ft_putchar.c rush0X.c
allowed  = write
flags    = -Wall -Wextra -Werror
function = rush
# assign = leader-mod-5    # assigned rush = (leader's first letter, a=1..z=26) % 5

# One section per rush. Paste the subject's examples as they are ("$>./a.out"
# and "$>" around them are fine), and/or give the 3x3 pattern directly:
#   'top-left top top-right' 'left fill right' 'bottom-left bottom bottom-right'
#
# == rush00
# pattern = 'ABC' 'D E' 'FGH'
# rush(5, 3)
# ABBBC
# D   E
# FGGGH
"""


def extract_from_pdf_text(text):
    """Best-effort: find 'Rush 0N' chapter titles and the rush(x, y) examples after them."""
    sections = {}
    sec = None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        m = re.fullmatch(r"(?:Chapter\s+\w+\s+)?Rush\s*0?(\d)", s)
        if m:
            sec = int(m.group(1))
            sections.setdefault(sec, [])
            i += 1
            continue
        mh = EX_HEAD.search(s)
        if mh and sec is not None:
            j = i + 1
            while j < len(lines) and j < i + 4 and "a.out" not in lines[j] \
                    and not lines[j].strip().startswith("$>"):
                j += 1
            if j < len(lines) and ("a.out" in lines[j] or lines[j].strip().startswith("$>")):
                rows, k = [], j + 1
                while k < len(lines) and not lines[k].strip().startswith("$>") and k < j + 200:
                    if lines[k].strip():
                        rows.append(lines[k].rstrip())
                    k += 1
                sections[sec].append((int(mh.group(1)), int(mh.group(2)), rows))
                i = k + 1
                continue
        i += 1
    return sections


def subject_from_pdf(path, made_at, label=None):
    """Build subject.txt text from a PDF. Raises ValueError with a readable reason."""
    if not shutil.which("pdftotext"):
        raise ValueError("pdftotext not found (poppler) — paste the examples by hand")
    text = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True,
                          text=True).stdout
    found = extract_from_pdf_text(text)
    if not found:
        raise ValueError("could not find any 'Rush 0N' sections with rush(x, y) examples in that PDF")
    label = label or os.path.basename(path)
    out = [SUBJECT_TEMPLATE.split("# One section per rush.")[0].rstrip(), "",
           f"# extracted from {label} on {made_at}"
           " — check every block below against the PDF", ""]
    for n in sorted(found):
        d = derive_rush(None, [(x, y, clean_rows(r, x)) for x, y, r in found[n]])
        out.append(f"== rush{n:02d}")
        if d["pattern"]:
            p = d["pattern"]
            out.append("pattern = " + " ".join("'" + "".join(r) + "'" for r in p)
                       + "   # " + (d["source"] or ""))
        for note in d["notes"]:
            out.append("# note: " + note)
        for x, y, rows in found[n]:
            out.append(f"rush({x}, {y})")
            out.extend(rows)
            out.append("")
        out.append("")
    return "\n".join(out)


def subject_save(path_abs, text, stamp):
    """Write subject.txt, keeping the previous one as a timestamped .bak."""
    bak = None
    if os.path.exists(path_abs):
        bak = path_abs + f".{stamp}.bak"
        shutil.copy(path_abs, bak)
    with open(path_abs, "w", encoding="utf-8") as f:
        f.write(text)
    return bak
