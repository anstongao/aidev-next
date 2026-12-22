#!/usr/bin/env python3
"""Unit tests for AiDev-Next CLI, hooks, and boot installer (zero external dependencies)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(SCRIPTS_DIR / "hooks"))

import aidev_tool  # noqa: E402
import install_boot  # noqa: E402
import post_tool_verify  # noqa: E402
import pre_tool_git_guard  # noqa: E402


def _make_fixture_git_repo(root: Path, skill_body: str = "Use TDD.") -> Path:
    repo = root / "upstream"
    repo.mkdir()
    subprocess.check_call(["git", "-C", str(repo), "init", "-q"])
    subprocess.check_call(["git", "-C", str(repo), "config", "user.name", "Test"])
    subprocess.check_call(["git", "-C", str(repo), "config", "user.email", "test@example.com"])
    (repo / "package.json").write_text('{"name": "mattpocock-skills", "version": "1.3.2"}\n', encoding="utf-8")
    tdd = repo / "skills" / "engineering" / "tdd"
    tdd.mkdir(parents=True)
    (tdd / "SKILL.md").write_text(
        f"---\nname: tdd\ndescription: Test-driven development.\n---\n\n{skill_body}\n",
        encoding="utf-8",
    )
    ask = repo / "skills" / "engineering" / "ask-matt"
    ask.mkdir(parents=True)
    (ask / "SKILL.md").write_text(
        "---\nname: ask-matt\ndescription: Route skills.\ndisable-model-invocation: true\n---\n\nRoute.\n",
        encoding="utf-8",
    )
    subprocess.check_call(["git", "-C", str(repo), "add", "."])
    subprocess.check_call(["git", "-C", str(repo), "commit", "-q", "-m", "init"])
    return repo


class TestAiDevTool(unittest.TestCase):
    def test_validate_live_repo(self) -> None:
        res = aidev_tool.validate_repo(REPO_ROOT)
        self.assertTrue(res["ok"], f"Validation failed: {res['errors']}")

    def test_safe_posix_path_rejects_traversal(self) -> None:
        with self.assertRaises(ValueError):
            aidev_tool.safe_posix_path("../etc/passwd")
        with self.assertRaises(ValueError):
            aidev_tool.safe_posix_path("/abs/path")

    def test_resolve_exact_skill_and_overlay(self) -> None:
        cat_path = REPO_ROOT / "registries" / "skill-catalog.json"
        res = aidev_tool.resolve_skill(cat_path, "code-review")
        self.assertTrue(res["exact_match"])
        skill = res["matches"][0]
        self.assertEqual(skill["invocation"], "model")
        self.assertEqual(skill["overlay"], "overlays/code-review/HARDENING.md")

        res_user = aidev_tool.resolve_skill(cat_path, "to-spec")
        self.assertTrue(res_user["exact_match"])
        self.assertEqual(res_user["matches"][0]["invocation"], "user")

    def test_preflight_blocks_missing_setup_even_with_scratch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / ".scratch").mkdir()
            res = aidev_tool.preflight_target(target)
            self.assertEqual(res["tracker_preflight_state"], "blocked_by_missing_prerequisite")

            (target / "docs" / "agents").mkdir(parents=True)
            (target / "docs" / "agents" / "issue-tracker.md").write_text("# Tracker\n", encoding="utf-8")
            (target / "docs" / "agents" / "domain.md").write_text("# Domain\n", encoding="utf-8")
            res2 = aidev_tool.preflight_target(target)
            self.assertEqual(res2["tracker_preflight_state"], "ready")

    def test_generate_registries_and_diff_upstream(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = _make_fixture_git_repo(base)
            reg_dir = base / "registries"
            lock, cat = aidev_tool.generate_registries(repo, reg_dir)
            self.assertEqual(lock["skill_count"], 2)
            self.assertEqual(cat["skills"][0]["name"], "ask-matt")
            self.assertEqual(cat["skills"][0]["invocation"], "user")

            same = aidev_tool.diff_upstream(reg_dir / "upstream-lock.json", repo_path=repo)
            self.assertEqual(same["status"], "NO_SOURCE_CHANGE")

            (repo / "skills" / "engineering" / "ask-matt" / "SKILL.md").write_text(
                "---\nname: ask-matt\ndescription: Route skills updated.\ndisable-model-invocation: true\n---\n\nUpdated.\n",
                encoding="utf-8",
            )
            subprocess.check_call(["git", "-C", str(repo), "add", "."])
            subprocess.check_call(["git", "-C", str(repo), "commit", "-q", "-m", "update ask-matt"])

            changed = aidev_tool.diff_upstream(reg_dir / "upstream-lock.json", repo_path=repo)
            self.assertEqual(changed["status"], "SEMANTIC_REVIEW_REQUIRED")
            self.assertIn("ask-matt", changed["affected_overlays"])
            self.assertFalse(changed["production_activated"])

    def test_pre_tool_git_guard(self) -> None:
        # Handles global git flags such as -C
        blocked_c = pre_tool_git_guard.check_payload(
            {"tool_name": "run_command", "tool_input": {"CommandLine": "git -C /tmp/repo reset --hard HEAD~1"}}
        )
        self.assertTrue(any("GIT-GUARD" in x for x in blocked_c))

        blocked_force = pre_tool_git_guard.check_payload(
            {"tool_name": "run_command", "tool_input": {"CommandLine": "git push --force origin main"}}
        )
        self.assertTrue(any("GIT-GUARD" in x for x in blocked_force))

        blocked_gh = pre_tool_git_guard.check_payload(
            {"tool_name": "run_command", "tool_input": {"CommandLine": "gh auth login"}}
        )
        self.assertTrue(any("GIT-GUARD" in x for x in blocked_gh))

        blocked_global = pre_tool_git_guard.check_payload(
            {"tool_name": "run_command", "tool_input": {"CommandLine": "git config --global user.email x@y.com"}}
        )
        self.assertTrue(any("GIT-GUARD" in x for x in blocked_global))

        blocked_account_file = pre_tool_git_guard.check_payload(
            {"tool_name": "write_file", "tool_input": {"Path": "/Users/demo/.gitconfig", "Content": "[user]"}}
        )
        self.assertTrue(any("ACCOUNT-GUARD" in x for x in blocked_account_file))

        blocked_peer = pre_tool_git_guard.check_payload(
            {"tool_name": "write_file", "tool_input": {"Path": "/Users/demo/.gemini/config/skills/pacs-boot/SKILL.md", "Content": "x"}}
        )
        self.assertTrue(any("ISOLATION-GUARD" in x for x in blocked_peer))

        # Dynamically assemble synthetic token so GitHub Push Protection is never tripped on test source
        fake_token = "ghp" + "_" + ("1234567890" * 3) + "abcdef"
        blocked_secret = pre_tool_git_guard.check_payload(
            {"tool_name": "write_file", "tool_input": {"CodeContent": f"token={fake_token}"}}
        )
        self.assertTrue(any("SECRET-GUARD" in x for x in blocked_secret))

        safe = pre_tool_git_guard.check_payload(
            {"tool_name": "run_command", "tool_input": {"CommandLine": "git status && pytest"}}
        )
        self.assertEqual(safe, [])

    def test_post_tool_verify_json_and_python_readonly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_json = Path(tmp) / "bad.json"
            bad_json.write_text("{broken", encoding="utf-8")
            self.assertTrue(post_tool_verify.verify_file(str(bad_json)))

            good_json = Path(tmp) / "good.json"
            good_json.write_text(json.dumps({"ok": True}), encoding="utf-8")
            self.assertEqual(post_tool_verify.verify_file(str(good_json)), [])

            bad_py = Path(tmp) / "bad.py"
            bad_py.write_text("def broken(:\n", encoding="utf-8")
            self.assertTrue(post_tool_verify.verify_file(str(bad_py)))

            good_py = Path(tmp) / "good.py"
            good_py.write_text("x = 1 + 2\n", encoding="utf-8")
            self.assertEqual(post_tool_verify.verify_file(str(good_py)), [])
            # Verify no __pycache__ was created
            self.assertFalse((Path(tmp) / "__pycache__").exists())

    def test_install_boot_dry_run_and_temp_dest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            dry = install_boot.install_boot(REPO_ROOT, dest, dry_run=True)
            self.assertEqual(dry["state"], "dry_run")
            self.assertFalse((dest / "aidev-boot" / "SKILL.md").exists())

            real = install_boot.install_boot(REPO_ROOT, dest, dry_run=False)
            self.assertEqual(real["state"], "installed")
            self.assertTrue((dest / "aidev-boot" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
