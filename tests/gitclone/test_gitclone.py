"""gitclone/ behaviours. The only remote is a repo in a temp folder."""

import os
import subprocess
import tempfile
import unittest

from gitclone import gitclone_fetch, gitclone_is_url, gitclone_name


class TestGitclone(unittest.TestCase):
    def test_b1_urls(self):
        for url in ("https://x.org/a.git", "git@vogsphere.42.fr:v/a",
                    "ssh://git@x/a", "vogsphere@host.fr:a"):
            self.assertTrue(gitclone_is_url(url), url)
        for path in ("rush00/repo/a", "./a", "/tmp/a", "a"):
            self.assertFalse(gitclone_is_url(path), path)

    def test_b2_names(self):
        for url in ("https://x.org/t/a.git", "git@x:a", "https://x.org/a/"):
            self.assertEqual(gitclone_name(url), "a")

    def test_b3_clone_then_pull(self):
        with tempfile.TemporaryDirectory(prefix="gitclone-") as tmp:
            origin = os.path.join(tmp, "origin")
            commit(origin, "one")
            repo = os.path.join(tmp, "repo")
            self.assertEqual(gitclone_fetch(repo, origin, "a"), "")
            commit(origin, "two")
            self.assertEqual(gitclone_fetch(repo, origin, "a"), "")
            self.assertTrue(os.path.isfile(os.path.join(repo, "a", "two")))

    def test_b4_failure_is_text(self):
        with tempfile.TemporaryDirectory(prefix="gitclone-") as tmp:
            error = gitclone_fetch(tmp, os.path.join(tmp, "missing"), "a")
        self.assertTrue(error.startswith("git: "))


def commit(repo, name):
    git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", repo], check=True)
    with open(os.path.join(repo, name), "w", encoding="utf-8") as fh:
        fh.write(name)
    subprocess.run(git + ["add", "."], check=True)
    subprocess.run(git + ["commit", "-qm", name], check=True)


if __name__ == "__main__":
    unittest.main()
