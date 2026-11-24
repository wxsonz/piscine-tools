"""teamweb/ behaviours, over HTTP on a temp repo."""

import http.client
import json
import os
import socket
import tempfile
import threading
import time
import unittest

from teamweb import teamweb_serve


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestTeamweb(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="teamweb-")
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        www = os.path.join(tmp.name, "www")
        os.makedirs(www)
        os.makedirs(os.path.join(tmp.name, "repo", "t1"))
        for name in ("select.css", "dash.html"):
            with open(os.path.join(www, name), "w", encoding="utf-8") as fh:
                fh.write("mine")
        app = {"repo_dir_abs": os.path.join(tmp.name, "repo"),
               "report_dir_abs": os.path.join(tmp.name, "reports"),
               "evaluate": lambda path: None, "clone": None, "catalog": []}
        site = {"name": "t", "parts": ("a",), "www_dir_abs": www}
        self.port = free_port()
        threading.Thread(target=teamweb_serve, daemon=True,
                         args=(app, site, self.port)).start()
        for _ in range(100):
            try:
                self.get("/")
                break
            except OSError:
                time.sleep(0.02)

    def get(self, path, host=None, body=None):
        con = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {"Host": host or f"localhost:{self.port}"}
        if body is None:
            con.request("GET", path, headers=headers)
        else:
            headers["Content-Type"] = "application/json"
            con.request("POST", path, json.dumps(body), headers)
        res = con.getresponse()
        data = res.read()
        con.close()
        return res.status, data

    def test_b1_own_page_wins(self):
        self.assertEqual(self.get("/www/select.css"), (200, b"mine"))
        code, data = self.get("/www/page.js")
        self.assertEqual(code, 200)
        self.assertIn(b"page_esc", data)

    def test_b2_paths(self):
        for path in ("/www/../teamweb_server.py", "/www/%2e%2e/__init__.py",
                     "/www/fonts/../../CONTRACT.md", "/team/..",
                     "/api/team/..%2f..", "/api/source/nope"):
            self.assertIn(self.get(path)[0], (400, 404), path)
        self.assertEqual(self.get("/api/team/t1")[0], 200)

    def test_b3_other_host(self):
        self.assertEqual(self.get("/", host="evil.example")[0], 403)
        self.assertEqual(self.get("/api/rerun", "evil.example", {})[0], 403)

    def test_b4_upload_stays_inside(self):
        body = {"team": "t2", "files": [{"path": "../../x", "b64": "eA=="}]}
        self.assertEqual(self.get("/api/upload", body=body)[0], 400)
        self.assertFalse(os.path.exists(os.path.join(self.root, "x")))
        self.assertFalse(os.path.exists(os.path.join(self.root, "repo", "t2")))


if __name__ == "__main__":
    unittest.main()
