"""Builds and checks a C turn-in. See CONTRACT.md."""

from .turnin_build import turnin_build, turnin_first_error
from .turnin_files import turnin_copy, turnin_find_ex_dir, turnin_list_files
from .turnin_forbidden import turnin_forbidden
from .turnin_make import turnin_make, turnin_make_env
from .turnin_malloc import (turnin_malloc_fail, turnin_malloc_shim,
                            turnin_malloc_skipped)
from .turnin_norm import turnin_norm
from .turnin_probe import SANITIZE_FLAGS, turnin_tools
from .turnin_process import turnin_run, turnin_run_many
from .turnin_sanitize import turnin_sanitize, turnin_sanitize_skipped

__all__ = ["SANITIZE_FLAGS", "turnin_build", "turnin_copy",
           "turnin_find_ex_dir", "turnin_first_error", "turnin_forbidden",
           "turnin_list_files", "turnin_make", "turnin_make_env",
           "turnin_malloc_fail", "turnin_malloc_shim",
           "turnin_malloc_skipped", "turnin_norm", "turnin_run",
           "turnin_run_many", "turnin_sanitize", "turnin_sanitize_skipped",
           "turnin_tools"]
