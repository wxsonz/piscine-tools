"""Reads a team's C into facts. See CONTRACT.md."""

from .cteam_ask import cteam_ask
from .cteam_read import (IDENT, TEXT_CAP, cteam_int, cteam_line, cteam_read,
                         cteam_walk)

__all__ = ["IDENT", "TEXT_CAP", "cteam_ask", "cteam_int", "cteam_line",
           "cteam_read", "cteam_walk"]
