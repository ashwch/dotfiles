#!/usr/bin/env python3
"""Happy-path and adversarial unhappy-path tests for dotfiles agent hardening."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import shutil
import struct
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent


def load_script(name: str):
    path = REPO / "bin" / name
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    __import__("sys").modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


def minimal_png(width: int, height: int) -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


class SettingsJsonTests(unittest.TestCase):
    def test_claude_settings_clean_and_safe(self):
        settings = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertNotIn("autoMode", settings)
        self.assertFalse((REPO / ".claude" / "settings.json.bak").exists())
        raw_hooks = json.dumps(settings.get("hooks", {}))
        self.assertNotIn("ORCA_AGENT_HOOK_PORT", raw_hooks)
        self.assertNotIn(".orca/agent-hooks", raw_hooks)
        self.assertNotIn("claude-docs-helper.sh", raw_hooks)
        ms = settings.get("modelSettings", {})
        self.assertEqual(ms.get("claude-opus-5-6", {}).get("autoCompactWindow"), 1000000)
        self.assertEqual(ms.get("claude-fable-5-2", {}).get("autoCompactWindow"), 1000000)
        ep = settings.get("enabledPlugins", {})
        for dead in (
            "swift-lsp@claude-plugins-official",
            "ralph-wiggum@claude-plugins-official",
            "session-review-notes@diversiotech",
            "crafting-sandboxes@diversiotech",
            "clickup-ticket@diversiotech",
            "login-cta-attribution-skill@diversiotech",
        ):
            self.assertNotIn(dead, ep)


class ZshenvNonomatchTests(unittest.TestCase):
    def test_noninteractive_agent_zsh_survives_unmatched_glob(self):
        with tempfile.TemporaryDirectory() as td:
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": td,
                "ZDOTDIR": td,
                "CLAUDECODE": "1",
                "TD": td,
            }
            res = subprocess.run(
                ["zsh", "-u", "-c", f'source "{REPO / ".zshenv"}" && printf "%s" "$TD"/*.nonexistent'],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout, f"{td}/*.nonexistent")

    def test_non_agent_zsh_keeps_default_nomatch(self):
        with tempfile.TemporaryDirectory() as td:
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": td,
                "ZDOTDIR": td,
                "TD": td,
            }
            res = subprocess.run(
                ["zsh", "-c", f'source "{REPO / ".zshenv"}" && printf "%s" "$TD"/*.nonexistent'],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertNotEqual(res.returncode, 0)


class RuffHookTests(unittest.TestCase):
    def setUp(self):
        self.hook = REPO / "bin" / "ruff_hook.sh"

    def test_never_mutates_python_file_even_with_fix_true_and_logs_warn(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            # Explicitly enable fix = true in pyproject.toml to verify --no-fix is enforced
            (p / "pyproject.toml").write_text("[project]\nname = 'demo'\n[tool.ruff]\nfix = true\n", encoding="utf-8")
            original = "import os,sys\nx=1+2\n"
            py_file = p / "bad file.py"
            py_file.write_text(original, encoding="utf-8")
            log_dir = p / "logs"
            payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(py_file)}})
            env = {**os.environ, "RUFF_HOOK_LOG_DIR": str(log_dir)}
            res = subprocess.run(["bash", str(self.hook)], input=payload, text=True, capture_output=True, env=env)
            self.assertEqual(res.returncode, 0)
            self.assertEqual(py_file.read_text(encoding="utf-8"), original)
            if shutil.which("jq") and (shutil.which("ruff") or shutil.which("uv")):
                log_text = (log_dir / "ruff-hook.log").read_text(encoding="utf-8")
                self.assertIn("warn ", log_text)

    def test_relative_python_path_outside_project_does_not_loop(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "foo.py").write_text("x = 1\n", encoding="utf-8")
            payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "foo.py"}})
            env = {**os.environ, "RUFF_HOOK_LOG_DIR": str(p / "logs")}
            res = subprocess.run(["bash", str(self.hook)], input=payload, text=True, capture_output=True, cwd=td, env=env, timeout=5)
            self.assertEqual(res.returncode, 0)

    def test_unhappy_paths_invalid_json_and_non_python_exit_zero(self):
        with tempfile.TemporaryDirectory() as td:
            log_dir = Path(td) / "logs"
            env = {**os.environ, "RUFF_HOOK_LOG_DIR": str(log_dir)}
            for bad_input in (
                "not json at all",
                "{}",
                json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "/nonexistent/x.py"}}),
                json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/tmp/a.md"}}),
            ):
                res = subprocess.run(["bash", str(self.hook)], input=bad_input, text=True, capture_output=True, env=env)
                self.assertEqual(res.returncode, 0)

    def test_log_rotation_bounds_file_size(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            log_dir = p / "logs"
            log_dir.mkdir()
            (log_dir / "ruff-hook.log").write_text("x" * 2048, encoding="utf-8")
            env = {**os.environ, "RUFF_HOOK_LOG_DIR": str(log_dir), "RUFF_HOOK_MAX_LOG_BYTES": "512"}
            res = subprocess.run(["bash", str(self.hook)], input="not-json", text=True, capture_output=True, env=env)
            self.assertEqual(res.returncode, 0)
            self.assertTrue((log_dir / "ruff-hook.log.1").exists())
            self.assertLess((log_dir / "ruff-hook.log").stat().st_size, 512)


class AgentReclaimTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_script("agent-reclaim")

    def _touch_age(self, path: Path, days_ago: float, content: bytes = b"hello world\n"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        ts = time.time() - days_ago * 86400.0
        os.utime(path, (ts, ts))

    def test_dry_run_never_deletes_and_respects_age_floor(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            old_f = src / "old.jsonl"
            new_f = src / "new.jsonl"
            sym_f = src / "link.jsonl"
            self._touch_age(old_f, 20)
            self._touch_age(new_f, 0.2)
            sym_f.symlink_to(old_f)

            rc = self.mod.main(["--source", f"claude:{src}:**/*.jsonl", "--days", "14", "--skip-lsof", "--json"])
            self.assertEqual(rc, 0)
            self.assertTrue(old_f.exists())
            self.assertTrue(new_f.exists())

            cands = self.mod.find_candidates([("claude", str(src), "**/*.jsonl")], older_than_days=14, min_age_hours=24)
            self.assertEqual([c.rel_path for c in cands], ["old.jsonl"])

    def test_happy_path_local_archive_sets_0600_and_prevents_collision(self):
        with tempfile.TemporaryDirectory() as td:
            src1 = Path(td) / "src1"
            src2 = Path(td) / "src2"
            dst = Path(td) / "archive"
            self._touch_age(src1 / "sess.jsonl", 30, b'{"a":1}\n' * 20)
            self._touch_age(src2 / "sess.jsonl", 30, b'{"b":2}\n' * 20)
            rc1 = self.mod.main(["--source", f"claude:{src1}:**/*.jsonl", "--days", "14", "--archive-to", str(dst), "--apply", "--skip-lsof"])
            rc2 = self.mod.main(["--source", f"claude:{src2}:**/*.jsonl", "--days", "14", "--archive-to", str(dst), "--apply", "--skip-lsof"])
            self.assertEqual(rc1, 0)
            self.assertEqual(rc2, 0)
            archives = sorted(dst.glob("agent-transcripts-*.tar.*"))
            self.assertEqual(len(archives), 2)
            for a in archives:
                self.assertEqual(a.stat().st_mode & 0o077, 0)

    def test_lsof_parses_open_file_even_on_exit_code_1_and_fails_closed_when_missing(self):
        with tempfile.TemporaryDirectory() as td:
            f1 = Path(td) / "open.jsonl"
            f2 = Path(td) / "closed.jsonl"
            f1.write_text("open\n", encoding="utf-8")
            f2.write_text("closed\n", encoding="utf-8")
            fake_res = subprocess.CompletedProcess(["lsof"], returncode=1, stdout=f"p123\nn{os.path.realpath(f1)}\n", stderr="")
            with mock.patch.object(self.mod.shutil, "which", return_value="/usr/sbin/lsof"), \
                 mock.patch.object(self.mod.subprocess, "run", return_value=fake_res):
                opened = self.mod.open_paths_via_lsof([str(f1), str(f2)])
            self.assertIn(os.path.realpath(f1), opened)
            self.assertNotIn(os.path.realpath(f2), opened)

            with mock.patch.object(self.mod.shutil, "which", return_value=None):
                with self.assertRaises(RuntimeError):
                    self.mod.open_paths_via_lsof([str(f1)])

    def test_rejects_ssh_option_and_empty_path_injection(self):
        for bad in ("-oProxyCommand=id:dest", "xonix:", "xonix:~", "xonix:~/a\nb", ""):
            with self.assertRaises(ValueError, msg=bad):
                self.mod.parse_archive_target(bad)

    def test_unhappy_path_hash_mismatch_and_mid_run_modification_preserve_source(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            dst = Path(td) / "archive"
            old_f = src / "sess.jsonl"
            self._touch_age(old_f, 30, b"precious transcript")
            cands = self.mod.find_candidates([("claude", str(src), "**/*.jsonl")], 14, 24)
            with mock.patch.object(self.mod, "sha256_file", side_effect=["aaa", "bbb"]):
                with self.assertRaises(RuntimeError):
                    self.mod.archive_batch_local(cands, dst, "test-bundle", skip_lsof=True)
            self.assertTrue(old_f.exists())
            self.assertEqual(list(dst.rglob("*.part")), [])

            real_build = self.mod.build_compressed_tar_bundle

            def mutate_during_build(cs, td_path, stem, allow_zstd=True):
                out = real_build(cs, td_path, stem, allow_zstd=allow_zstd)
                with open(old_f, "ab") as fh:
                    fh.write(b"\nmore data")
                return out

            with mock.patch.object(self.mod, "build_compressed_tar_bundle", side_effect=mutate_during_build):
                res = self.mod.archive_batch_local(cands, dst, "test-bundle-2", skip_lsof=True)
            self.assertEqual(res["skipped_modified_or_open"], 1)
            self.assertEqual(res["unlinked_count"], 0)
            self.assertTrue(old_f.exists())

    def test_worktree_audit_marks_non_git_dir_unknown_not_clean(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "monolith-broken").mkdir()
            rows = self.mod.report_worktrees(Path(td))
            self.assertEqual(len(rows), 1)
            self.assertIsNone(rows[0]["dirty_files"])

    def test_mid_member_tar_write_failure_aborts_and_preserves_all_sources(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            dst = Path(td) / "archive"
            a = src / "a.jsonl"
            b = src / "b.jsonl"
            self._touch_age(a, 30, b"first\n" * 10)
            self._touch_age(b, 30, b"second\n" * 10)
            cands = self.mod.find_candidates([("claude", str(src), "**/*.jsonl")], 14, 24)
            with mock.patch.object(self.mod.tarfile.TarFile, "addfile", side_effect=[None, OSError("truncated")]):
                with self.assertRaises(RuntimeError):
                    self.mod.archive_batch_local(cands, dst, "abort-bundle", skip_lsof=True)
            self.assertTrue(a.exists())
            self.assertTrue(b.exists())
            self.assertEqual(list(dst.glob("*.tar.*")), [])

    def test_symlinked_subdirectory_escaping_root_is_excluded(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            outside = Path(td) / "outside"
            src.mkdir()
            self._touch_age(outside / "secret.jsonl", 30, b"outside")
            (src / "escape").symlink_to(outside)
            cands = self.mod.find_candidates([("claude", str(src), "*/*.jsonl")], 14, 24)
            self.assertEqual(cands, [])


class BlindDiffPackTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_script("blind-diff-pack")

    def test_excludes_worktree_git_file_preserves_github_and_blocks_symlinks(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "wt"
            root.mkdir()
            # Worktree .git is a regular FILE, not a dir — must still be excluded!
            (root / ".git").write_text("gitdir: /some/real/.git/worktrees/wt\n", encoding="utf-8")
            # .github MUST be preserved (not dropped by startswith(".git"))
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
            (root / ".envrc").write_text("export SECRET=1\n", encoding="utf-8")
            (root / "screen.png").write_bytes(minimal_png(1440, 900))
            outside = Path(td) / "outside_dir"
            outside.mkdir()
            (outside / "leak.txt").write_text("leak", encoding="utf-8")
            sym_dir = Path(td) / "sym_dir"
            sym_dir.symlink_to(outside)

            out = Path(td) / "bundle"
            rc = self.mod.main(["--input", str(root), "--input", str(sym_dir), "--out", str(out)])
            self.assertEqual(rc, 0)
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            rels = [f["rel_path"] for f in manifest["files"]]
            self.assertEqual(rels, ["wt/.github/workflows/ci.yml", "wt/screen.png"])
            # Refuses non-empty --out on second run
            self.assertEqual(self.mod.main(["--input", str(root), "--out", str(out)]), 2)

    def test_verify_review_requires_exact_rel_for_duplicate_basenames_and_catches_markdown_blocked(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "a"
            b = Path(td) / "b"
            a.mkdir(); b.mkdir()
            (a / "README.md").write_text("A doc", encoding="utf-8")
            (b / "README.md").write_text("B doc", encoding="utf-8")
            out = Path(td) / "bundle"
            self.assertEqual(self.mod.main(["--input", str(a), "--input", str(b), "--out", str(out)]), 0)
            m = out / "manifest.json"

            # Mentioning only bare README.md must NOT pass when two README.md files exist
            weak = Path(td) / "weak.md"
            weak.write_text("Reviewed README.md.", encoding="utf-8")
            self.assertEqual(self.mod.main(["--verify-review", str(m), str(weak)]), 1)

            strong = Path(td) / "strong.md"
            strong.write_text("Reviewed a/README.md and b/README.md.", encoding="utf-8")
            self.assertEqual(self.mod.main(["--verify-review", str(m), str(strong)]), 0)

            md_blocked = Path(td) / "blocked.md"
            md_blocked.write_text("> - `BLOCKED: b/README.md`\nReviewed a/README.md and b/README.md.", encoding="utf-8")
            self.assertEqual(self.mod.main(["--verify-review", str(m), str(md_blocked)]), 1)

    def test_git_diff_from_subdirectory_exports_nonempty_filtered_diff(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            sub = repo / "scripts"
            sub.mkdir(parents=True)
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
            (sub / "tool.py").write_text("x = 1\n", encoding="utf-8")
            (repo / ".env").write_text("SECRET=old\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "init"], check=True)
            (sub / "tool.py").write_text("x = 2\n", encoding="utf-8")
            (repo / ".env").write_text("SECRET=new\n", encoding="utf-8")
            out = Path(td) / "bundle"
            # Pass subdirectory `sub` (not repo root!) to --git-diff
            rc = self.mod.main(["--git-diff", str(sub), "HEAD", "--out", str(out)])
            self.assertEqual(rc, 0)
            diff_txt = (out / "files" / "CHANGES.diff").read_text(encoding="utf-8")
            self.assertIn("x = 2", diff_txt)
            self.assertNotIn("SECRET=new", diff_txt)


if __name__ == "__main__":
    unittest.main()
