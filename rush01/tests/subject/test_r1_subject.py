"""rush01 subject/ behaviours."""

import os
import tempfile
import unittest

from subject import subject_read


class TestSubject(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory(prefix="r1-subject-") as tmp:
            path = os.path.join(tmp, "subject.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return subject_read(path)

    def test_b1_defaults(self):
        s = self.read("sizes = 5 6\n")
        self.assertEqual(s["sizes"], [5, 6])
        self.assertEqual(s["turn_in_dir"], "ex00")
        self.assertEqual(s["error_text"], "Error\n")

    def test_b2_comments(self):
        self.assertEqual(self.read("binary = x # y\n")["binary"], "x")


if __name__ == "__main__":
    unittest.main()
