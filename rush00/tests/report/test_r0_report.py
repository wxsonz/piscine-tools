"""rush00 report/ behaviours."""

import unittest

from report import report_index_html
from subject import Subject


class TestReport(unittest.TestCase):
    def test_b1_empty_index(self):
        page = report_index_html([], Subject.load("/nonexistent"))
        self.assertIn("nothing yet", page)


if __name__ == "__main__":
    unittest.main()
