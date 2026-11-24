"""rush00 teams/ behaviours."""

import os
import tempfile
import unittest

from teams import teams_find_ex_dir, teams_load_meta, teams_save_meta


class TestTeams(unittest.TestCase):
    def test_b1_turn_in(self):
        with tempfile.TemporaryDirectory(prefix="r0-teams-") as tmp:
            self.assertIsNone(teams_find_ex_dir(tmp, "ex00"))
            os.makedirs(os.path.join(tmp, "ex00"))
            open(os.path.join(tmp, "ex00", "rush02.c"), "w").close()
            self.assertEqual(teams_find_ex_dir(tmp, "ex00"),
                             os.path.join(tmp, "ex00"))

    def test_b2_meta(self):
        with tempfile.TemporaryDirectory(prefix="r0-teams-") as tmp:
            teams_save_meta(tmp, "a", "jdoe", 3)
            self.assertEqual(teams_load_meta(tmp),
                             {"a": {"leader": "jdoe", "rush": "3"}})
            teams_save_meta(tmp, "a", "", "")
            self.assertEqual(teams_load_meta(tmp), {})


if __name__ == "__main__":
    unittest.main()
