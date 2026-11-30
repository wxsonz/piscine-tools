"""rush00 judge/ behaviours. B1 is the corpus (rush00/tests/run.py)."""

import os
import tempfile
import unittest

from judge import Team, judge_helpers
from subject import Subject

LOOP = "void\trush(int x, int y)\n{\n\twhile (x || y || 1)\n\t\t;\n}\n"
DRAW = """#include <unistd.h>

void\trush(int x, int y)
{
\t(void)x;
\t(void)y;
\twrite(1, "ab\\n", 3);
}
"""


def evaluate(code):
    with tempfile.TemporaryDirectory(prefix="r0-judge-") as tmp:
        os.makedirs(os.path.join(tmp, "ex00"))
        with open(os.path.join(tmp, "ex00", "rush00.c"), "w",
                  encoding="utf-8") as fh:
            fh.write(code)
        team = Team(tmp, Subject.load("/nonexistent"), norm=False).evaluate()
        team.cleanup()
    return team


class TestJudge(unittest.TestCase):
    def test_b2_loop_is_stopped(self):
        import judge.judge_process as process  # its limit, made short here
        limit = process.judge_run_capped.__defaults__
        process.judge_run_capped.__defaults__ = (0.2, limit[1])
        self.addCleanup(setattr, process.judge_run_capped, "__defaults__",
                        limit)
        tests = evaluate(LOOP).rush_results[0]["tests"]
        self.assertTrue(all(t["ok"] is False for t in tests))
        self.assertIn("timeout", tests[0]["crash"])

    def test_b3_first_difference_is_named(self):
        tests = evaluate(DRAW).rush_results[0]["tests"]
        wrong = [t for t in tests if t["ok"] is False]
        self.assertTrue(wrong)
        self.assertTrue(all(t["why"] for t in wrong))

    def test_b4_own_main_is_not_a_helper(self):
        files = {"rush00.c": DRAW, "main.c": "int\tmain(void)\n{\n}\n",
                 "ft_putchar.c": "", "ft_putstr.c": "void\tft_putstr(char *s)\n{\n}\n",
                 "main_bonus.c": "int\tmain(int ac, char **av)\n{\n}\n"}
        with tempfile.TemporaryDirectory(prefix="r0-judge-") as tmp:
            for name, code in files.items():
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    fh.write(code)
            self.assertEqual(judge_helpers(tmp, sorted(files)), ["ft_putstr.c"])


if __name__ == "__main__":
    unittest.main()
