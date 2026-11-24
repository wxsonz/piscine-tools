"""rush02 crosscheck/ behaviours."""

import unittest

from crosscheck import crosscheck_notes

PASS = {"pass": 3, "fail": 0, "info": 0}
FAIL = {"pass": 2, "fail": 1, "info": 0}


def notes(convert=None, load=None, **groups):
    return crosscheck_notes({"groups": groups},
                            {"parts": {"convert": {"id": convert},
                                       "load": {"id": load}}})


class TestCrosscheck(unittest.TestCase):
    def test_b1_integer(self):
        self.assertEqual(len(notes("convert.divide", huge=PASS)), 1)
        self.assertEqual(notes("convert.divide", huge=FAIL), [])

    def test_b2_words_in_code(self):
        self.assertEqual(len(notes(load="load.code", default=PASS)), 1)
        self.assertEqual(notes(load="load.code", default=FAIL), [])

    def test_b3_none(self):
        self.assertEqual(notes(None, None, huge=PASS, default=PASS), [])
        self.assertEqual(notes("convert.divide", "load.code"), [])


if __name__ == "__main__":
    unittest.main()
