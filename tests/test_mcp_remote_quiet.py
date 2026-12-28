#!/usr/bin/env python3
"""bin/mcp-remote-quiet: never opens a page, fails at once when signed out, and login finishes when the sign-in is saved."""

import hashlib, json, os, subprocess, tempfile, time, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "bin/mcp-remote-quiet"
URL = "https://mcp.example.com/mcp"


class McpRemoteQuiet(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.home = Path(self.dir.name)
        self.tokens = self.home / "mcp-remote-v1" / f"{hashlib.md5(URL.encode()).hexdigest()}_tokens.json"
        self.tokens.parent.mkdir()
        self.calls = self.home / "calls"

    def fake_npx(self, body=""):
        npx = self.home / "npx"
        npx.write_text(f'#!/bin/sh\necho "BROWSER=$BROWSER $*" >> "{self.calls}"\n{body}\n')
        npx.chmod(0o755)

    def run_it(self, *args):
        env = {**os.environ, "PATH": f"{self.home}:{os.environ['PATH']}", "MCP_REMOTE_CONFIG_DIR": str(self.home), "BROWSER": "open",
               "XDG_CACHE_HOME": str(self.home / "cache")}
        start = time.time()
        result = subprocess.run([str(SCRIPT), *args], env=env, capture_output=True, text=True, timeout=20)
        return result, time.time() - start

    def test_signed_out_fails_at_once_without_starting_mcp_remote(self):
        self.fake_npx()
        for content in [None, "", "[]", "not json", json.dumps({"access_token": "a", "expires_at": 1000})]:
            with self.subTest(content=content):
                if content is not None:
                    self.tokens.write_text(content)
                result, seconds = self.run_it(URL)
                self.assertEqual(result.returncode, 1)
                self.assertIn("don't start a sign-in", result.stderr)
                self.assertEqual(result.stdout, "")  # stdout belongs to the MCP protocol
                self.assertLess(seconds, 3)
                self.assertFalse(self.calls.exists())

    def test_signed_in_connects_and_cannot_open_a_page(self):
        self.fake_npx()
        for tokens in [{"refresh_token": "r", "expires_at": 1000}, {"access_token": "a", "expires_at": (time.time() + 3600) * 1000}, {"access_token": "a"}]:
            with self.subTest(tokens=tokens):
                self.calls.unlink(missing_ok=True)
                self.tokens.write_text(json.dumps(tokens))
                self.assertEqual(self.run_it(URL)[0].returncode, 0)
                self.assertEqual(self.calls.read_text(), f"BROWSER=true -y mcp-remote@0.16.7 {URL}\n")

    def test_the_open_command_does_nothing(self):  # macOS: mcp-remote runs `open` and ignores $BROWSER
        self.fake_npx("open https://x/authorize")
        decoy = self.home / "open"
        decoy.write_text(f'#!/bin/sh\necho "page opened" >> "{self.calls}"\n')
        decoy.chmod(0o755)
        self.tokens.write_text('{"refresh_token": "r"}')
        for _ in range(2):  # the second run finds the folder already there
            self.assertEqual(self.run_it(URL)[0].returncode, 0)
        self.assertNotIn("page opened", self.calls.read_text())

    def test_login_keeps_the_browser_shows_the_tunnel_and_ends_when_saved(self):
        self.fake_npx(f"""echo 'https://x/authorize?redirect_uri=http%3A%2F%2Flocalhost%3A33052%2Fcb&a=b' >&2
sleep 1; echo '{{"refresh_token": "r"}}' > "{self.tokens}"; exec sleep 15""")
        result, seconds = self.run_it("login", URL)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Signed in", result.stdout)
        self.assertIn("-L 33052:127.0.0.1:33052", result.stderr)
        self.assertIn("BROWSER=open", self.calls.read_text())
        self.assertLess(seconds, 10)

    def test_login_reports_failure(self):
        self.fake_npx("exit 1")
        self.assertEqual(self.run_it("login", URL)[0].returncode, 1)

    def test_status_and_usage(self):
        self.assertEqual(self.run_it("status", URL)[0].returncode, 1)
        self.tokens.write_text('{"refresh_token": "r"}')
        self.assertEqual(self.run_it("status", URL)[0].returncode, 0)
        for args in [(), ("nonsense", URL), ("ftp://x",), ("login",)]:
            self.assertEqual(self.run_it(*args)[0].returncode, 2)


if __name__ == "__main__":
    unittest.main()
