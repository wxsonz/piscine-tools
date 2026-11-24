"""rush02 judge/ behaviours, on edited corpus teams (needs cc and make)."""

import shutil
import unittest

from judge_teams import judge_edited, reasons, run_of

END = '\t\twrite(1, "\\n", 1);\n'
TEXT_OUT = "\twrite(1, text, s_len(text));\n"


@unittest.skipUnless(shutil.which("cc") and shutil.which("make"),
                     "needs cc and make")
class TestJudge(unittest.TestCase):
    def test_b1_a_right_team(self):
        res = judge_edited(approach=("digits", "grow", "slots", "pad", "build"))
        self.assertEqual([r["id"] for r in res["runs"] if r["verdict"] == "fail"],
                         [])
        self.assertEqual([s["key"] for s in res["stops"]
                          if s["key"] not in ("norm",)], [])

    def test_b2_stops(self):
        res = judge_edited(remove=["Makefile"])
        self.assertIn("no_makefile", [s["key"] for s in res["stops"]])
        self.assertFalse(res["built"])
        self.assertTrue(res["norm"]["errors"] or not res["norm"]["ran"])
        res = judge_edited([("check.c", "return (0);", "return (0)")])
        stop = next(s for s in res["stops"] if s["key"] == "build")
        self.assertIn("error", stop["text"])
        self.assertEqual(res["runs"], [])
        self.assertIn("build failed", res["sanitizer"]["note"])

    def test_b3_spacing(self):
        groups = ("numbers",)
        res = judge_edited([("out.c", END, "")], groups=groups)
        self.assertIn("no newline at the end", reasons(res))
        res = judge_edited([("out.c", END, '\t\twrite(1, " \\n", 2);\n')],
                           groups=groups)
        self.assertIn("a space after the last word", reasons(res))
        res = judge_edited([("out.c", 's_join(old, " ")', 's_join(old, "  ")')],
                           groups=groups)
        self.assertIn("two spaces between words", reasons(res))
        self.assertTrue(run_of(res, "numbers-09")["words_ok"])

    def test_b4_numbers_dict_edited(self):
        res = judge_edited(groups=("default",))
        self.assertEqual(res["groups"]["default"]["pass"], 3)
        cases = {r["stdout"] for r in res["runs"]}
        self.assertIn("nothing\n", cases)

    def test_b5_no_dictionary(self):
        res = judge_edited(remove=["numbers.dict"], groups=("subject",))
        self.assertEqual(res["dict"]["paths"], [])
        self.assertIn("the reference was put in", res["dict"]["note"])
        self.assertEqual(res["groups"]["subject"]["fail"], 0)

    def test_b6_messages(self):
        res = judge_edited([("main.c", 'o_error("Dict Error\\n")',
                             'o_error("Error\\n")')], groups=("dicterr",))
        self.assertIn("printed Error, expected Dict Error", reasons(res))
        res = judge_edited([("out.c", TEXT_OUT,
                             "\twrite(2, text, s_len(text));\n")],
                           groups=("format", "dicterr"))
        self.assertEqual(reasons(res), "")
        self.assertIn("stderr", run_of(res, "format-01")["notes"][0])
        res = judge_edited([("out.c", TEXT_OUT,
                             "\twrite(2, text, s_len(text));\n")],
                           groups=("format",), error_on_stderr="fail")
        self.assertIn("printed on stderr", reasons(res))

    def test_b7_info(self):
        res = judge_edited(groups=("edge", "dictedge", "bonus"))
        self.assertEqual({r["verdict"] for r in res["runs"]}, {"info"})
        self.assertTrue(all(r["notes"] for r in res["runs"]))

    def test_b8_sanitizer(self):
        res = judge_edited([("main.c", "\td_clear(&dict);\n", "")],
                           groups=("subject",))
        if not res["sanitizer"]["ran"]:
            self.skipTest(res["sanitizer"]["note"])
        self.assertIn(("subject-01", "memory-leak"),
                      [(f["case"], f["kind"])
                       for f in res["sanitizer"]["findings"]])

    def test_b9_malloc_fail(self):
        res = judge_edited(groups=("subject",))
        self.assertTrue(res["malloc_fail"]["ran"], res["malloc_fail"]["note"])
        self.assertEqual(res["malloc_fail"]["crashes"], [])
        res = judge_edited([("text.c", "\tif (new == NULL)\n\t\treturn (NULL);"
                             "\n\ti = 0;\n\twhile (i < len)",
                             "\ti = 0;\n\twhile (i < len)")],
                           groups=("subject",))
        self.assertTrue(res["malloc_fail"]["crashes"])

    def test_b10_make(self):
        res = judge_edited(groups=("subject",))
        self.assertEqual((res["make"]["relinks"], res["make"]["left"],
                          res["make"]["note"]), (False, [], ""))
        res = judge_edited([("Makefile", "$(NAME): $(OBJS)",
                             ".PHONY: $(NAME)\n$(NAME): $(OBJS)"),
                            ("Makefile", "\trm -f $(OBJS)\n", "\t@true\n")],
                           groups=("subject",))
        self.assertTrue(res["make"]["relinks"])
        self.assertIn("main.o", res["make"]["left"])
        res = judge_edited([("Makefile", "clean:\n\trm -f $(OBJS)\n\nfclean: "
                             "clean\n", "fclean:\n")], groups=("subject",))
        self.assertIn("no rule: clean", res["make"]["note"])

    def test_b11_bonus_syntax(self):
        edit = ("out.c", 's_join(old, " ")', 's_join(old, "-")')
        res = judge_edited([edit], groups=("numbers",))
        self.assertEqual(res["groups"]["numbers"]["fail"], 0)
        self.assertEqual(res["bonus"]["syntax"], ["-"])
        self.assertIn("bonus syntax", run_of(res, "numbers-09")["notes"][0])
        res = judge_edited([edit], groups=("numbers",), bonus_syntax="fail")
        self.assertGreater(res["groups"]["numbers"]["fail"], 0)

    def test_b12_bonus_stdin(self):
        # a stand-in that answers `-` by copying what the bank wants
        edit = ("main.c", "\tif (argc < 2", "\tif (argc == 2 && s_same(argv[1],"
                ' "-"))\n\t{\n\t\twrite(1, "forty two\\nzero\\none hundred '
                'thousand\\n", 36);\n\t\treturn (0);\n\t}\n\tif (argc < 2')
        res = judge_edited([edit], groups=("subject", "bonus"))
        self.assertEqual(res["bonus"]["stdin"], "pass")
        self.assertEqual(judge_edited(groups=("bonus",))["bonus"]["stdin"],
                         "none")


if __name__ == "__main__":
    unittest.main()
