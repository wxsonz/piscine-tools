"""rush02 terminal/ behaviours."""

import contextlib
import io
import unittest

from terminal import terminal_report, terminal_say

PART = {"name": "x", "also": [], "confidence": "clear"}
REPORT = {
    "team": "t", "notice": "Provisional subject", "cross_check": [],
    "judge": {"stops": [], "built": True, "forbidden": {"names": []},
              "norm": {"ran": True, "ok": True, "errors": [], "note": ""},
              "make": None, "dict": {"note": ""}, "groups": {},
              "bonus": {"stdin": "none", "syntax": [], "dicts": [], "note": ""},
              "malloc_fail": {"ran": False}, "sanitizer": {"findings": []},
              "diagnosis": None},
    "detect": {"error": None, "parts": {
        p: PART for p in ("check", "load", "store", "convert", "print")}}}


def printed(function, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        function(*args)
    return out.getvalue()


class TestTerminal(unittest.TestCase):
    def test_b1_provisional_first(self):
        first = printed(terminal_report, REPORT).split("\n")[0]
        self.assertEqual(first, "Provisional subject")
        text = printed(terminal_report, dict(REPORT, notice=""))
        self.assertNotIn("Provisional", text)

    def test_b2_not_sayable(self):
        self.assertIn("Dict Error is right", printed(terminal_say, "1", None))
        self.assertEqual(printed(terminal_say, "1", "one"), "one\n")


if __name__ == "__main__":
    unittest.main()
