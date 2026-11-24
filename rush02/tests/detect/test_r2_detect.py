"""rush02 detect/ behaviours, on corpus teams in temp folders."""

import os
import re
import tempfile
import unittest

import gen
from detect import detect_catalog, detect_team


def detect(files):
    with tempfile.TemporaryDirectory(prefix="r2-detect-") as tmp:
        folder = os.path.join(tmp, "ex00")
        os.makedirs(folder)
        for name, text in files.items():
            with open(os.path.join(folder, name), "wb") as fh:
                fh.write(text if isinstance(text, bytes) else text.encode())
        return detect_team(tmp, "ex00")


def names(result):
    return [v["id"] for v in result["parts"].values()]


class TestDetect(unittest.TestCase):
    def test_b1_corpus_approaches(self):
        for team, approach in gen.TEAMS.items():
            res = detect(gen.team_files(approach))
            check, load, store, convert, out = approach
            self.assertEqual(names(res), [
                f"check.{check}", f"load.{load}", f"store.{store}",
                f"convert.{convert}", f"print.{out}"], team)
            for part, v in res["parts"].items():
                self.assertTrue(2 <= len(v["evidence"]) <= 5, (team, part))
                self.assertTrue(v["where"] and v["questions"], (team, part))

    def test_b1_join_evidence_is_a_join(self):
        files = gen.team_files(("digits", "grow", "list", "groups", "build"))
        lines = [e["text"] for e in
                 detect(files)["parts"]["print"]["evidence"]]
        self.assertIn("new[i++] = b[j++];", lines)
        self.assertNotIn("nb[i]", " ".join(lines))

    def test_b2_other_names(self):
        own = {}
        for approach in gen.TEAMS.values():
            files = gen.team_files(approach)
            text = "\n".join(files.values())
            found = re.findall(r"^\w[\w ]*\t\**(\w+)\(", text, re.M)
            own = {n: f"f{i}" for i, n in enumerate(sorted(set(found)))
                   if n != "main"}
            pattern = re.compile(r"\b(" + "|".join(own) + r")\b")
            renamed = {k: pattern.sub(lambda m: own[m.group(1)], v)
                       for k, v in files.items()}
            self.assertEqual(names(detect(renamed)), names(detect(files)))
        self.assertGreater(len(own), 10)

    def test_b3_something_else(self):
        res = detect({"main.c": "#include <unistd.h>\n\nint\tmain(void)\n{\n"
                      '\twrite(1, "hi\\n", 3);\n\treturn (0);\n}\n'})
        self.assertIsNone(res["error"])
        for part, v in res["parts"].items():
            self.assertEqual(v["confidence"], "unrecognized", part)
            self.assertTrue(v["where"], part)

    def test_b4_not_readable(self):
        for files in ({"main.c": "int main(void) {"}, {"main.c": b"\0\1"},
                      {"notes.txt": "x"}):
            res = detect(files)
            self.assertTrue(res["error"])
            self.assertEqual(names(res), [None] * 5)

    def test_b5_recursion(self):
        files = gen.team_files(("digits", "grow", "list", "groups", "build"))
        files["convert.c"] = files["convert.c"].replace(
            "\twhile (*nb)\n\t{\n\t\tn_copy(three, nb, size);\n\t\tnb += size;"
            "\n\t\tsize = 3;\n", "\tn_copy(three, nb, size);\n\tnb += size;\n"
            "\tif (*nb)\n\t{\n\t\tsize = 3;\n\t\treturn (n_say(d, out, nb + 3));\n")
        res = detect(files)["parts"]["convert"]
        self.assertIn("convert.recursive", [res["id"]] + res["also"])

    def test_b6_integer_check(self):
        files = gen.team_files(("atoi", "grow", "list", "groups", "build"))
        self.assertEqual(detect(files)["parts"]["check"]["id"], "check.atoi")

    def test_b7_zeros_in_one_group(self):
        files = gen.team_files(("digits", "grow", "list", "groups", "build"))
        self.assertIn("three[0] = '0'", files["convert.c"])
        self.assertEqual(detect(files)["parts"]["convert"]["id"],
                         "convert.groups")

    def test_b8_catalog(self):
        ids = [e["id"] for e in detect_catalog()]
        self.assertEqual(len(ids), len(set(ids)))
        for e in detect_catalog():
            self.assertTrue(e["name"] and e["explain"] and e["questions"])
            self.assertEqual(e["part"], e["id"].split(".")[0])
            rating = e["rating"]
            for axis in ("complexity", "effectiveness", "implementation"):
                self.assertIn(axis, rating, e["id"])
                self.assertIn(rating[axis]["score"], (1, 2, 3, 4, 5), e["id"])
                self.assertTrue(rating[axis]["label"] and rating[axis]["why"],
                                (e["id"], axis))


if __name__ == "__main__":
    unittest.main()
