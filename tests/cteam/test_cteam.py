"""cteam/ behaviours, on tiny C files in a temp folder."""

import os
import tempfile
import unittest

from cteam import cteam_ask, cteam_read

MAIN = """#define N 4

int\tg_grid[N][N];

typedef struct s_word
{
\tchar\t*key;
}\tt_word;

char\t*copy(int n)
{
\tchar\t*s;

\ts = malloc(n);
\ts[0] = 0;
\treturn (s);
}
"""


class TestCteam(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="cteam-")
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.write("ex00/main.c", MAIN.encode())

    def write(self, name, data):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)

    def test_b1_folders(self):
        self.write("ex00/srcs/b.c", b"int\tb(void)\n{\n\treturn (1);\n}\n")
        team, _ = cteam_read(self.dir, "ex00")
        self.assertEqual([f["rel"] for f in team["files"]], ["ex00/main.c"])
        team, _ = cteam_read(self.dir, "ex00", with_folders=True)
        self.assertEqual([f["rel"] for f in team["files"]],
                         ["ex00/main.c", "ex00/srcs/b.c"])

    def test_b2_problems(self):
        self.write("ex00/bin.c", b"\0\1")
        self.write("ex00/bad.c", b"int main(void) {")
        self.write("ex00/fine.h", b"")
        os.symlink("/etc/hostname", os.path.join(self.dir, "ex00", "out.c"))
        team, problems = cteam_read(self.dir, "ex00")
        self.assertEqual(len(problems), 3, problems)
        self.assertEqual([f["rel"] for f in team["files"]],
                         ["ex00/fine.h", "ex00/main.c"])

    def test_b3_project(self):
        team, _ = cteam_read(self.dir, "ex00")
        self.assertEqual(team["globals"][0]["decl"]["name"], "g_grid")
        self.assertEqual(team["structs"][0]["name"], "t_word")
        self.assertEqual(team["define_list"][0]["name"], "N")

    def test_b4_ask(self):
        team, _ = cteam_read(self.dir, "ex00")
        self.assertIn("malloc", [a["kind"] for a in cteam_ask(team)])


if __name__ == "__main__":
    unittest.main()
