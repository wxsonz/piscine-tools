"""cview/ behaviours."""

import os
import tempfile
import unittest

from creader import creader_parse_file
from cview import cview_esc, cview_page, cview_source_html, cview_svg_graph


class TestCview(unittest.TestCase):
    def test_b1_escape(self):
        self.assertEqual(cview_esc('<a & "b">'), "&lt;a &amp; &quot;b&quot;&gt;")

    def test_b2_empty_graph(self):
        self.assertIn("no functions", cview_svg_graph({}, {}, set(), {}))

    def test_b3_page_is_whole(self):
        page = cview_page("T", "<p>body</p>")
        self.assertIn("@font-face", page)  # look/skin.css is inlined
        self.assertNotIn("<link", page)
        self.assertNotIn("<script src", page)

    def test_b4_every_line_has_an_id(self):
        with tempfile.TemporaryDirectory(prefix="cview-") as tmp:
            path = os.path.join(tmp, "a.c")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("int\ta(void)\n{\n\treturn (1);\n}\n")
            html = cview_source_html(creader_parse_file(path), "f")
        for no in (1, 2, 3, 4):
            self.assertIn(f'id="f-L{no}"', html)


if __name__ == "__main__":
    unittest.main()
