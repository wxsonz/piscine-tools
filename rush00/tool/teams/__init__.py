"""Knows the team folders. See CONTRACT.md."""

from .teams_folder import (RUSH_FILE, teams_find_ex_dir, teams_load_meta,
                           teams_save_meta)

__all__ = ["RUSH_FILE", "teams_find_ex_dir", "teams_load_meta",
           "teams_save_meta"]
