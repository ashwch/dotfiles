#!/usr/bin/env python3
"""bin/kill-guard: what it refuses, what it leaves alone, and how it answers Claude Code."""

import importlib.machinery, importlib.util, json, subprocess, unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "bin/kill-guard"
loader = importlib.machinery.SourceFileLoader("kill_guard", str(GUARD))
guard = importlib.util.module_from_spec(importlib.util.spec_from_loader("kill_guard", loader))
loader.exec_module(guard)

INCIDENT = '''S=/tmp/x; for p in $(pgrep -f "sleep 1080"); do pp=$(ps -o ppid= -p $p | tr -d ' '); kill $pp $p 2>/dev/null; done; sleep 1'''


class KillGuard(unittest.TestCase):
    def test_refuses(self):
        for command in [
            INCIDENT, "kill $PPID", "kill -9 $(ps -o ppid= -p 42)", "pkill -f 'node server'", "sudo pkill -9 -f node", "killall node",
            "kill $(pgrep -f vite)", "kill -9 `pidof node`", "pgrep -f vite | xargs kill -9", "pgrep vite | sudo xargs -r kill",
            "kill -9 -1", "kill -TERM -1", "kill 1", "cd /x && kill -1", "loginctl terminate-user me", "loginctl kill-session 3",
            "systemctl --user exit", "systemctl --user start exit.target", "if true; then pkill -f x; fi",
        ]:
            with self.subTest(command=command):
                self.assertIsNotNone(guard.reason(command))

    def test_leaves_alone(self):
        for command in [
            'sleep 60 & pid=$!; kill "$pid"', "kill 4242", "kill -9 4242 4243", "kill -0 1234", "kill -s TERM 10", "kill %1", "pkill -x myserver",
            "ps -o pid,ppid,args -p 42", "pgrep -fl node", "systemctl --user restart rex", "systemctl --user stop dev-center", "loginctl list-sessions",
            "dev-center stop", "grep -rn 'pkill -f' docs", "echo 'never kill the ppid'", "git commit -m 'Kill -1 bug'", "exit 1", "kill -1 4242",
            "cat > notes.md <<'EOF'\nkill $(pgrep -f x)\nppid\nEOF\nls", "docker kill web", "npx kill-port 3000", "",
        ]:
            with self.subTest(command=command):
                self.assertIsNone(guard.reason(command))

    def test_answers_the_hook(self):
        def ask(text):
            return subprocess.run([str(GUARD)], input=text, capture_output=True, text=True)

        blocked = ask(json.dumps({"tool_name": "Bash", "tool_input": {"command": INCIDENT}}))
        self.assertEqual(blocked.returncode, 2)
        self.assertIn("Blocked", blocked.stderr)
        for text in [json.dumps({"tool_input": {"command": "ls"}}), json.dumps({"tool_input": {}}), "", "[]", json.dumps({"tool_input": {"command": 5}})]:
            self.assertEqual(ask(text).returncode, 0, text)


if __name__ == "__main__":
    unittest.main()
