"""rush01 crosscheck/ behaviours."""

import unittest

from crosscheck import crosscheck_notes


def notes(tier, ratio, solve_id="solve.x"):
    return crosscheck_notes({"timing": {"slow4_over_ok4": ratio}},
                            {"parts": {"solve": {"tier": tier,
                                                 "id": solve_id}}})


class TestCrosscheck(unittest.TestCase):
    def test_b1_slow_smart(self):
        self.assertEqual(len(notes(2, 51)), 1)
        self.assertEqual(notes(2, 50), [])

    def test_b2_fast_brute(self):
        self.assertEqual(len(notes(0, 1.5)), 1)
        self.assertEqual(notes(0, 2), [])
        self.assertEqual(notes(0, 1.5, "solve.hardcode"), [])

    def test_b3_missing(self):
        self.assertEqual(notes(None, 99), [])
        self.assertEqual(notes(2, None), [])


if __name__ == "__main__":
    unittest.main()
