"""rush02 subject/ behaviours."""

import os
import tempfile
import unittest

from subject import subject_notice, subject_read


class TestSubject(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory(prefix="r2-subject-") as tmp:
            path = os.path.join(tmp, "subject.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return subject_read(path)

    def test_b1_defaults(self):
        s = self.read("binary = x\n")
        self.assertEqual(s["binary"], "x")
        self.assertEqual(s["build"], [["make", "fclean"], ["make"]])
        self.assertEqual(s["dict_error_text"], "Dict Error\n")

    def test_b2_comments(self):
        self.assertEqual(self.read("binary = x # y\n")["binary"], "x")

    def test_b3_notice(self):
        self.assertIn("not been seen", subject_notice(self.read("")))
        self.assertEqual(subject_notice(self.read("provisional = no\n")), "")


if __name__ == "__main__":
    unittest.main()
