"""B9: the headline is the eval sheet's outcome (page_sheet, run in node)."""

import json
import os
import shutil
import subprocess
import unittest

RUSH01 = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
TOOL_JS = os.path.join(RUSH01, "tool", "web", "www", "tool.js")
PAGE_JS = os.path.join(os.path.dirname(RUSH01), "teamweb", "www", "page.js")
RUN = """
const vm = require("vm");
const read = (p) => require("fs").readFileSync(p, "utf8");
const src = read(process.argv[1]) + read(process.argv[2]);
const box = {document: {addEventListener() {}, documentElement: {dataset: {}},
	querySelector() { return null; }, querySelectorAll() { return []; }},
	localStorage: {getItem() { return null; }, setItem() {}},
	matchMedia() { return {matches: false, addEventListener() {}}; }};
box.window = box;
vm.createContext(box);
vm.runInContext(src + "; globalThis.sheet = page_sheet;", box);
console.log(JSON.stringify(JSON.parse(process.argv[3]).map(box.sheet)));
"""
SHEET = {"pass": 6, "fail": 0}


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestB9Sheet(unittest.TestCase):
    def test_outcomes(self):
        cases = [
            {"built": True, "stops": [{"level": "stop", "key": "norm"}],
             "groups": {"evalsheet": SHEET}},
            {"built": False, "stops": [], "groups": {}},
            {"built": True, "stops": [],
             "groups": {"evalsheet": {"pass": 5, "fail": 1}}},
            {"built": True, "stops": [], "groups": {}},
            {"built": True, "stops": [{"level": "check", "key": "files"}],
             "groups": {"evalsheet": SHEET, "ok4": {"pass": 0, "fail": 9}}}]
        done = subprocess.run(["node", "-e", RUN, TOOL_JS, PAGE_JS,
                               json.dumps(cases)],
                              capture_output=True, text=True)
        self.assertEqual(done.stderr, "")
        texts = [x["text"] for x in json.loads(done.stdout)]
        self.assertEqual(texts, ["STOP norm", "STOP build",
                                 "STOP eliminatory", "no sheet runs",
                                 "sheet OK"])


if __name__ == "__main__":
    unittest.main()
