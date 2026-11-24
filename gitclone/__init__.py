"""Gets a team from a git URL. See CONTRACT.md."""

from .gitclone_fetch import gitclone_fetch, gitclone_is_url, gitclone_name

__all__ = ["gitclone_fetch", "gitclone_is_url", "gitclone_name"]
