"""ctrace/ behaviours (skipped without gdb and cc)."""

import os
import shutil
import tempfile
import unittest

from ctrace import ctrace_run

CODE = """#include <unistd.h>

void\tdraw(int n)
{
\twhile (n > 0)
\t{
\t\twrite(1, "x", 1);
\t\tn--;
\t}
}
"""


@unittest.skipUnless(shutil.which("gdb") and shutil.which("cc"),
                     "needs gdb and cc")
class TestCtrace(unittest.TestCase):
    def trace(self, code):
        with tempfile.TemporaryDirectory(prefix="ctrace-") as tmp:
            with open(os.path.join(tmp, "d.c"), "w", encoding="utf-8") as fh:
                fh.write(code)
            return ctrace_run(tmp, ["d.c"], "draw", [3])

    def test_b1_output_is_what_it_prints(self):
        res = self.trace(CODE)
        self.assertFalse(res.get("error"))
        self.assertEqual(res["output"], "xxx")

    def test_b2_no_build_is_an_error(self):
        self.assertIn("cannot compile", self.trace("void draw(int n) {{{")["error"])


if __name__ == "__main__":
    unittest.main()
