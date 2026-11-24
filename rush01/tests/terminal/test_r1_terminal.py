"""rush01 terminal/ behaviours, on the web tests' report fixture."""

import contextlib
import io
import json
import os
import unittest

from terminal import terminal_report, terminal_solution

FIXTURE = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "web", "fixture_report.json")


def printed(function, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        function(*args)
    return out.getvalue()


class TestTerminal(unittest.TestCase):
    def test_b1_stops_first(self):
        with open(FIXTURE, encoding="utf-8") as fh:
            lines = printed(terminal_report, json.load(fh)).split("\n")
        self.assertIn("STOP", lines[2])

    def test_b2_no_solution(self):
        text = printed(terminal_solution, {"solutions": [], "nodes": 4})
        self.assertIn("a correct program prints Error", text)


if __name__ == "__main__":
    unittest.main()
