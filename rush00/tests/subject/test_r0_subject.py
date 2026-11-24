"""rush00 subject/ behaviours."""

import unittest

from subject import Subject, subject_derive_pattern, subject_render

PATTERN = ["ABC", "D E", "FGH"]


class TestSubject(unittest.TestCase):
    def test_b1_nothing_for_zero(self):
        self.assertEqual(subject_render(PATTERN, 0, 3), "")
        self.assertEqual(subject_render(PATTERN, 3, -1), "")

    def test_b2_one_wide_one_tall(self):
        self.assertEqual(subject_render(PATTERN, 1, 3), "A\nD\nF\n")
        self.assertEqual(subject_render(PATTERN, 3, 1), "ABC\n")

    def test_b3_no_subject(self):
        s = Subject.load("/nonexistent/subject.txt")
        self.assertFalse(s.loaded)
        self.assertIsNone(s.expected_for(0))

    def test_b4_pattern_draws_its_examples(self):
        text = subject_render(PATTERN, 5, 4)
        rows = text.split("\n")[:-1]
        pattern, conflicts = subject_derive_pattern([(5, 4, rows)])
        self.assertEqual(conflicts, [])
        self.assertEqual(subject_render(pattern, 5, 4), text)


if __name__ == "__main__":
    unittest.main()
