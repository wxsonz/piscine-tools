"""check/ behaviours: each rule is shown a violation and must catch it."""

import os
import subprocess
import tempfile
import unittest

from check import check_open_repo, check_rules

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
CONTRACT = """# CONTRACT: {name}/

## Job
Do one job.

Kind: {kind}

## Owns
x

## Publishes
- `{name}_do()`

## Uses
{uses}

## Behaviours
- **B1** When x, then y.
"""
GOOD = '"""Does it."""\n\n\ndef {name}_do():\n    return 1\n'
INIT = '"""Init."""\n\nfrom .{name}_do import {name}_do\n'


def write(root, path, text):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(text)


def add_folder(root, name, kind="core", uses="Nothing."):
    write(root, f"{name}/CONTRACT.md",
          CONTRACT.format(name=name, kind=kind, uses=uses))
    write(root, f"{name}/__init__.py", INIT.format(name=name))
    write(root, f"{name}/{name}_do.py", GOOD.format(name=name))
    write(root, f"tests/{name}/test_{name}.py", "# B1\n")


class TestCheckRules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="check-")
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        subprocess.run(["git", "init", "-q", self.root], check=True)
        add_folder(self.root, "bake")

    def errors(self):
        return "\n".join(check_rules(check_open_repo(self.root)))

    def code(self, text):
        """The errors after adding this code to bake/."""
        write(self.root, "bake/bake_do.py",
              GOOD.format(name="bake") + "\n\n" + text)
        return self.errors()

    def test_a_clean_folder_is_clean(self):
        self.assertEqual(self.errors(), "")

    def test_b1_contract_names_kind(self):
        add_folder(self.root, "utils")
        self.assertIn("utils/: SHAPE-1", self.errors())
        write(self.root, "bake/CONTRACT.md", "# nothing\n")
        self.assertIn("SHAPE-5: no `Kind", self.errors())
        os.remove(os.path.join(self.root, "bake/CONTRACT.md"))
        self.assertIn("bake/CONTRACT.md: SHAPE-2: missing", self.errors())

    def test_b2_crossings(self):
        add_folder(self.root, "eat", uses="- `bake/`: `bake_do`")
        path = "eat/eat_do.py"
        good = GOOD.format(name="eat")
        write(self.root, path, good + "\n\nfrom bake import bake_do\n")
        self.assertEqual(self.errors(), "")
        write(self.root, path, good + "\n\nfrom bake import other\n")
        self.assertIn("doesn't publish other", self.errors())
        write(self.root, path, good + "\n\nfrom bake.bake_do import bake_do\n")
        self.assertIn("imports the inside of bake/", self.errors())
        write(self.root, path, good + "\n\nimport bake\n")
        self.assertIn("`import bake`", self.errors())
        add_folder(self.root, "eat", uses="Nothing.")
        write(self.root, path, good + "\n\nfrom bake import bake_do\n")
        self.assertIn("Uses doesn't name `bake/`", self.errors())

    def test_b2_published_matches_contract(self):
        write(self.root, "bake/__init__.py",
              INIT.format(name="bake") + "from .bake_do import extra\n")
        self.assertIn("Publishes doesn't name extra", self.errors())

    def test_b3_world(self):
        for call in ('print("x")', "open('x')", "time.time()",
                     "sys.exit(1)", "subprocess.run(['x'])",
                     "datetime.datetime.now()"):
            self.assertIn("SHAPE-5", self.code(call + "\n"), call)
        self.assertIn("unseeded random", self.code("random.randint(1, 2)\n"))
        self.assertIn("unseeded random", self.code("random.Random()\n"))
        self.assertEqual(self.code("random.Random(1)\n"), "")
        add_folder(self.root, "bake", kind="edge")
        self.assertEqual(self.code("open('x')\n"), "")
        self.assertIn("SHAPE-5", self.code("print(1)\n"))
        add_folder(self.root, "bake", kind="shell")
        self.assertEqual(self.code("print(1)\n"), "")

    def test_b3_exceptions(self):
        add_folder(self.root, "bake", kind="core, except bake_do.py")
        self.assertEqual(self.code("open('x')\n"), "")
        self.assertIn("SHAPE-5", self.code("print(1)\n"))

    def test_b4_state(self):
        for text in ("def f():\n    global x\n", "def f(a=[]):\n    pass\n",
                     "@functools.lru_cache\ndef f():\n    pass\n",
                     "seen = {}\n"):
            self.assertIn("CODE-5", self.code(text), text)

    def test_b5_style(self):
        self.assertIn("nested ternary", self.code("a = 1 if b else 2 if c else 3\n"))
        self.assertIn("Python 3.10", self.code("f\"{d[\"k\"]}\"\n"))
        self.assertIn("Python 3.10", self.code("type X = int\n"))
        write(self.root, "bake/bake_do.py", "def bake_do():\n    return 1\n")
        self.assertIn("no header comment", self.errors())

    def test_b6_long_lines_ratchet(self):
        long = "x = '" + "a" * 100 + "'\n"
        self.assertIn("over 100", self.code(long))
        write(self.root, "check/ratchet.txt", "bake/bake_do.py 1\n")
        self.assertEqual(self.errors(), "")
        self.assertIn("2 line(s)", self.code(long + long))
        self.assertIn("lower its number", self.code(""))

    def test_b7_web(self):
        path = "rush01/tool/web/www/a.js"
        for text in ("if (a) {\n", "}\nelse {\n", "    x();\n",
                     "function goHome()\n"):
            write(self.root, path, text)
            self.assertIn("CODE-10", self.errors(), text)
        write(self.root, path, "function go_home()\n{\n\tx();\n}\n")
        self.assertEqual(self.errors(), "")
        write(self.root, "rush01/tool/web/www/a.html",
              '<script src="https://cdn.example/x.js"></script>\n')
        self.assertIn("SHAPE-6", self.errors())

    def test_b8_git(self):
        for path in ("rush01/repo/team/main.c", "a/reports/x.json", "b.pdf"):
            write(self.root, path, "x\n")
            self.assertIn(f"{path}: SHAPE-7", self.errors())

    def test_b9_behaviours_have_tests(self):
        write(self.root, "tests/bake/test_bake.py", "# B11 only\n")
        self.assertIn("B1 has no test", self.errors())

    def test_b10_this_repo(self):
        self.assertEqual(check_rules(check_open_repo(ROOT)), [])


if __name__ == "__main__":
    unittest.main()
