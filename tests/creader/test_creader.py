"""creader/ behaviours."""

import os
import tempfile
import unittest

from creader import (creader_attach_authors, creader_build_graph,
                     creader_parse_file)

MAIN = """int\thelp(int a);

/* help(1) in a comment */
int\tmain(void)
{
\tchar\t*s;

\ts = "help(2)";
\treturn (help(3) + same());
}
"""
HELP = "int\thelp(int a)\n{\n\treturn (a);\n}\n\nint\tsame(void)\n{\n\treturn (1);\n}\n"


class TestCreader(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="creader-")
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.parsed = [self.parse("main.c", MAIN), self.parse("help.c", HELP)]

    def parse(self, name, text):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return creader_parse_file(path)

    def test_b1_functions(self):
        fn = self.parsed[1].funcs[0]
        self.assertEqual((fn.name, fn.line, len(fn.params)), ("help", 1, 1))
        self.assertEqual([f.name for f in self.parsed[0].funcs], ["main"])

    def test_b2_comments_and_strings_are_not_calls(self):
        calls = [name for name, _ in self.parsed[0].funcs[0].calls]
        self.assertEqual(calls, ["help", "same"])

    def test_b3_ambiguous_calls_link_to_all(self):
        other = self.parse("other.c", "int\tsame(void)\n{\n\treturn (2);\n}\n")
        _, edges, ambiguous = creader_build_graph(self.parsed + [other])
        to = [b for a, b in edges if b.endswith("same")]
        self.assertEqual(len(to), 2)
        self.assertEqual(len(ambiguous), 2)

    def test_b4_no_git_no_authors(self):
        self.assertIsNone(creader_attach_authors(self.parsed, self.dir))


if __name__ == "__main__":
    unittest.main()
