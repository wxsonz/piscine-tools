"""rush00 terminal/ behaviours."""

import os
import subprocess
import sys
import unittest


class TestTerminal(unittest.TestCase):
    def test_b1_no_colour_when_piped(self):
        code = "from terminal import BAD, terminal_color as c; print(c(BAD, 'x'))"
        done = subprocess.run([sys.executable, "-c", code], text=True,
                              capture_output=True,
                              env=dict(os.environ,
                                       PYTHONPATH=os.pathsep.join(sys.path)))
        self.assertEqual(done.stdout, "x\n")


if __name__ == "__main__":
    unittest.main()
