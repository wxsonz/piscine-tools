"""rush01's site: its four parts and its own pages, served by teamweb/."""

import os

from teamweb import teamweb_serve

SITE = {"name": "rush01", "parts": ("parse", "data", "solve", "print"),
        "www_dir_abs": os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "www")}


def web_serve(app, port=4243, open_browser=False):
    """Serve until Ctrl-C (CONTRACT.md)."""
    teamweb_serve(app, SITE, port, open_browser)
