"""Reads Norm-style C and its authors. See CONTRACT.md."""

from .creader_git import creader_attach_authors
from .creader_graph import creader_build_graph
from .creader_parse import (C_KEYWORDS, CTRL, IDENT, TYPES, Func, Parsed,
                            creader_parse_file, creader_walk)

__all__ = ["C_KEYWORDS", "CTRL", "IDENT", "TYPES", "Func", "Parsed",
           "creader_attach_authors", "creader_build_graph",
           "creader_parse_file", "creader_walk"]
