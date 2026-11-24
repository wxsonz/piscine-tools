"""rush00 web/ behaviours. B1 is the browser part of rush00/tests/run.py."""

import tempfile
import unittest
from types import SimpleNamespace

from web import WebApp


class TestWeb(unittest.TestCase):
    def test_b2_paths_are_refused(self):
        with tempfile.TemporaryDirectory(prefix="r0-web-") as tmp:
            app = WebApp(SimpleNamespace(repo_dir_abs=tmp, report_dir_abs=tmp), 0)
            for name in ("../x", "a/b", "", ".git"):
                with self.assertRaises(ValueError):
                    app.team_path(name)


if __name__ == "__main__":
    unittest.main()
