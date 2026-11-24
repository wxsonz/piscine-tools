"""turnin/ behaviours, on tiny C projects in temp folders."""

import os
import shutil
import tempfile
import unittest

from turnin import (SANITIZE_FLAGS, turnin_list_files, turnin_make,
                    turnin_make_env, turnin_malloc_fail, turnin_malloc_shim,
                    turnin_run, turnin_sanitize, turnin_tools)

MAKEFILE = """NAME = prog
all: $(NAME)
$(NAME): srcs/main.o
\t{cc} -Wall -o $(NAME) srcs/main.o
srcs/main.o: srcs/main.c
\t{cc} -c srcs/main.c -o srcs/main.o
fclean:
\trm -f $(NAME) srcs/main.o
"""
MAIN = "int\tmain(int c, char **v)\n{\n\t(void)v;\n\treturn (c - 1);\n}\n"
MALLOC = """#include <stdlib.h>

int\tmain(void)
{
\tchar\t*s;

\ts = malloc(4);
\ts[0] = 1;
\tfree(s);
\treturn (0);
}
"""
OUT_OF_BOUNDS = """#include <stdlib.h>

int\tmain(void)
{
\tchar\t*s;
\tint\t\tn;

\ts = malloc(4);
\tn = s[4];
\tfree(s);
\treturn (n);
}
"""
MAKE = [["make", "fclean"], ["make"]]
HAS_CC = bool(shutil.which("cc") and shutil.which("make"))


@unittest.skipUnless(HAS_CC, "needs cc and make")
class TestTurnin(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="turnin-")
        self.addCleanup(tmp.cleanup)
        self.work = os.path.join(tmp.name, "work")
        self.ex = os.path.join(tmp.name, "team", "ex00")
        os.makedirs(self.work)
        os.makedirs(os.path.join(self.ex, "srcs"))
        self.team(MAIN)

    def team(self, main, cc="cc"):
        self.write("Makefile", MAKEFILE.format(cc=cc))
        self.write("srcs/main.c", main)

    def write(self, name, text):
        with open(os.path.join(self.ex, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def build_with(self, compile_flags, link_flags):
        env, log = turnin_make_env(self.work, compile_flags, link_flags)
        built, text = turnin_make(self.ex, MAKE, "prog", env)
        self.assertTrue(built, text)
        with open(log, encoding="utf-8") as fh:
            return fh.read()

    def test_b1_timeout_and_cap(self):
        done = turnin_run(["sleep", "5"], self.work, 100)
        self.assertTrue(done["timed_out"])
        done = turnin_run(["yes"], self.work, 5000, cap_bytes=100)
        self.assertEqual((len(done["stdout"]), done["over_cap"]), (100, True))
        self.assertEqual(turnin_run(["cat"], self.work, 5000)["exit"], 0)
        given = os.path.join(self.ex, "Makefile")
        done = turnin_run(["cat"], self.work, 5000, stdin_abs=given)
        self.assertIn(b"NAME = prog", done["stdout"])

    def test_b2_make(self):
        self.assertTrue(turnin_make(self.ex, MAKE, "prog")[0])
        self.write("prog", "handed in")
        self.write("Makefile", "all:\n\t@true\nfclean:\n\t@true\n")
        built, log = turnin_make(self.ex, MAKE, "prog")
        self.assertFalse(built)
        self.assertIn("made no prog", log)
        self.team("int main(void) { nope }")
        built, log = turnin_make(self.ex, MAKE, "prog")
        self.assertFalse(built)
        self.assertIn("error", log.split("\n")[0])

    def test_b3_flags_through_the_makefile(self):
        for cc in ("cc", "gcc", "clang"):
            if not shutil.which(cc):
                continue
            self.team(MAIN.replace("c - 1", "EXTRA"), cc)
            calls = self.build_with(["-DEXTRA=7"], [])
            self.assertIn(cc + " -c srcs/main.c", calls)
            done = turnin_run([os.path.join(self.ex, "prog")], self.ex, 5000)
            self.assertEqual(done["exit"], 7)

    def test_b4_folders(self):
        self.write("numbers.dict", "0: zero\n")
        self.write("notes.txt", "x")
        files = turnin_list_files(os.path.dirname(self.ex), "ex00", "ex00",
                                  ["Makefile", "*.dict"])
        self.assertEqual(files["sources"], ["ex00/srcs/main.c"])
        self.assertEqual([f["path"] for f in files["flagged"]],
                         ["ex00/notes.txt"])
        self.assertEqual(files["dicts"], ["ex00/numbers.dict"])

    def test_b5_malloc_fail(self):
        self.team(MALLOC)
        shim, flag = turnin_malloc_shim(self.work)
        self.build_with([], [flag, shim])
        res = turnin_malloc_fail(os.path.join(self.ex, "prog"), [], self.ex)
        self.assertEqual((res["mallocs"], res["crashes"]), (1, [1]))

    def test_b6_sanitizer(self):
        if not turnin_tools()["asan"]:
            self.skipTest("no ASan here")
        self.team(OUT_OF_BOUNDS)
        self.build_with(SANITIZE_FLAGS, [])
        binary = os.path.join(self.ex, "prog")
        case = {"id": "case-1", "argv": [], "timeout_ms": 2000}
        res = turnin_sanitize(binary, self.ex, self.ex, [case], binary)
        self.assertIn(("case-1", "heap-buffer-overflow"),
                      [(f["case"], f["kind"]) for f in res["findings"]])


if __name__ == "__main__":
    unittest.main()
