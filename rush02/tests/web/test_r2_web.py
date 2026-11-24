"""rush02 web/ behaviours. The browser part runs on real reports of two
corpus teams (skipped without node, playwright-core and chromium)."""

import json
import os
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request
from unittest import mock

import gen
import rush02_wiring
from detect import detect_catalog
from web import web_serve

HERE = os.path.dirname(os.path.abspath(__file__))
WWW = os.path.join(gen.RUSH02, "tool", "web", "www")


def browser_tools():
    """(node, playwright-core dir, chromium) or the reason to skip (str)."""
    if os.environ.get("RUSH02_NO_BROWSER"):
        return "RUSH02_NO_BROWSER is set"
    pw = os.environ.get("PLAYWRIGHT_CORE", os.path.expanduser(
        "~/42me/ft_blueprint/node_modules/playwright-core"))
    chrome = (shutil.which("chromium") or shutil.which("google-chrome")
              or shutil.which("chromium-browser"))
    node = shutil.which("node")
    if not (node and os.path.isdir(pw) and chrome):
        return "needs node, playwright-core (PLAYWRIGHT_CORE) and chromium"
    return node, pw, chrome


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def get_json(base, path):
    with urllib.request.urlopen(base + path, timeout=10) as res:
        return json.loads(res.read())


def wait_done(base, name):
    for _ in range(600):
        states = {t["name"]: t["status"]
                  for t in get_json(base, "/api/state")["teams"]}
        if states.get(name) == "done":
            return
        time.sleep(0.1)
    raise AssertionError(f"{name} was not evaluated: {states}")


def node(expr):
    code = (f"const D = require({json.dumps(os.path.join(WWW, 'demos_gen.js'))});"
            f"const S = require({json.dumps(os.path.join(WWW, 'say.js'))});"
            f"console.log(JSON.stringify({expr}));")
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    if done.returncode != 0:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


class TestPages(unittest.TestCase):
    def test_b1_b2_b3_b4_in_a_browser(self):
        tools = browser_tools()
        if isinstance(tools, str):
            self.skipTest(tools)
        with tempfile.TemporaryDirectory(prefix="r2-web-") as tmp:
            res = self.look(tools, tmp)
        self.assertEqual(res["errors"], [])
        facts = res["facts"]
        # b1: the dashboard, a team that builds, one that does not
        self.assertEqual(sorted(facts["dash"]["rows"]), ["b1", "d1"])
        self.assertEqual(facts["dash"]["rows"]["b1"]["parts"], 5)
        self.assertEqual(facts["b1"]["gates"], 7)
        self.assertEqual(facts["b1"]["parts"], 5)
        self.assertEqual(facts["b1"]["groups"], 10)
        self.assertEqual(facts["d1"]["parts"], 5)
        # b2: the first failing run, its difference marked; group spotlight; a picked run
        self.assertEqual(facts["b1"]["picked"], "numbers-36")
        self.assertEqual(facts["b1"]["diff"], ["thousand"])
        self.assertEqual(facts["b1"]["spot"]["active"], 1)
        self.assertGreater(facts["b1"]["spot"]["words"], 0)
        self.assertEqual(facts["b1"]["shown"], ["001", "000", "042"])
        self.assertIn("Makefile: rules fine", facts["b1"]["all_text"])
        # b3: no page speaks of a sheet, every page says provisional
        for page in (facts["dash"], facts["b1"], facts["d1"]):
            self.assertIn("Provisional subject", page["text"])
            self.assertNotIn("sheet", page["text"].lower())
        # b4: every preset plays, labelled, with 3-axis ratings; the race ends
        self.assertEqual(facts["library"]["titles"], len(detect_catalog()))
        self.assertEqual(facts["library"]["ratings"], len(detect_catalog()))
        self.assertEqual(facts["library"]["cmp_ratings"], 6)
        self.assertEqual(facts["library"]["empty"], 0)
        self.assertIn("preset", facts["library"]["tag"])
        self.assertIn("SAID", facts["library"]["vs"])

    def look(self, tools, tmp):
        repo = os.path.join(tmp, "repo")
        for name in ("b1", "d1"):
            gen.write_team(repo, name, gen.all_teams()[name])
        with mock.patch.multiple(rush02_wiring, REPO_DIR=repo,
                                 REPORT_DIR=os.path.join(tmp, "reports")):
            port = free_port()
            threading.Thread(target=web_serve, daemon=True,
                             args=(rush02_wiring.web_app(), port)).start()
            time.sleep(0.5)
            base = f"http://localhost:{port}"
            for name in ("b1", "d1"):
                wait_done(base, name)
            script = os.path.join(HERE, "browser_check.cjs")
            done = subprocess.run([tools[0], script, tools[1], tools[2], base],
                                  capture_output=True, text=True, timeout=180)
        return json.loads(done.stdout.strip().split("\n")[-1])


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestDemos(unittest.TestCase):
    def test_b4_every_entry_has_a_demo(self):
        keys = node("Object.keys(D.DEMO_GENERATORS)")
        self.assertEqual(sorted(keys),
                         sorted(e["demo"] for e in detect_catalog()))

    def test_b4_converters_say_the_truth(self):
        got = node("Object.keys(D.DEMO_GENERATORS).filter(k => k.startsWith("
                   "'convert')).map(k => D.DEMO_PUZZLES.map(p => {const r = "
                   "D.demo_run(k, p.id); return [k, p.id, r.solved, "
                   "r.steps.at(-1).said.join(' ') === D.demo_said(p.number)]}"
                   ")).flat()")
        self.assertGreater(len(got), 20)
        for demo, sample, solved, right in got:
            self.assertEqual(solved, right, (demo, sample))
            # an integer can't hold the huge one: the preset must show it
            wrong = sample == "huge" and demo in ("convert_divide",
                                                  "convert_greedy")
            self.assertEqual(right, not wrong, (demo, sample))

    def test_b2_first_difference(self):
        self.assertEqual(node("[S.say_first_difference(['a','b'],['a','c']),"
                              "S.say_first_difference(['a'],['a']),"
                              "S.say_first_difference(['a'],['a','b'])]"),
                         [1, -1, 1])


if __name__ == "__main__":
    unittest.main()
