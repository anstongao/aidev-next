#!/usr/bin/env python3
"""Deterministic stdlib CLI for AiDev-Next validation, resolution, preflight, and upstream diffing.

Never executes upstream repository scripts or hooks. All Git reads use read-only plumbing commands.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

UPSTREAM_URL = "https://github.com/mattpocock/skills.git"
UPSTREAM_REPO = "mattpocock/skills"
REQUIRED_OVERLAYS = (
    "ask-matt",
    "setup-matt-pocock-skills",
    "research",
    "prototype",
    "to-spec",
    "to-tickets",
    "code-review",
    "triage",
)
REQUIRED_FILES = (
    "GEMINI.md",
    "BOOT_PROMPT.md",
    "README.md",
    "boot/aidev-boot/SKILL.md",
    "docs/SPEC.md",
    "docs/STORAGE_BOUNDARIES.md",
    "docs/UPSTREAM_PROVENANCE.md",
    "registries/upstream-lock.json",
    "registries/upstream-files.json",
    "registries/skill-catalog.json",
    ".agents/rules/01-aidev-constitution.md",
    ".agents/rules/02-routing-and-invocation.md",
    ".agents/rules/03-preflight-and-evidence.md",
    ".agents/rules/04-storage-and-vault.md",
    ".agents/plugins/aidev-next/plugin.json",
    ".agents/skills/aidev-router/SKILL.md",
    ".agents/skills/aidev-code-review/SKILL.md",
    ".agents/skills/aidev-implement-spec/SKILL.md",
    ".agents/skills/aidev-upstream-sync/SKILL.md",
    ".agents/skills/aidev-vault-sync/SKILL.md",
    "overlays/INDEX.md",
    "templates/spec.md",
    "templates/adr.md",
    "templates/code-review-report.md",
    "templates/retro-report.md",
    "templates/handoff.md",
    "templates/upstream-learning-note.md",
    "scripts/aidev_tool.py",
    "scripts/install_boot.py",
    "scripts/hooks/pre_tool_git_guard.py",
    "scripts/hooks/post_tool_verify.py",
    "scripts/tests/test_aidev_tool.py",
)

SECRET_CHECK_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"https://drive\.google\.com/(?:drive/folders|file/d)/[A-Za-z0-9_-]{20,}"),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def safe_posix_path(path: str) -> PurePosixPath:
    p = PurePosixPath(path)
    if (
        p.is_absolute()
        or ".." in p.parts
        or not p.parts
        or "\\" in path
        or any(ord(c) < 32 for c in path)
    ):
        raise ValueError(f"Unsafe path: {path!r}")
    return p


def parse_skill_frontmatter(path: str, text: str) -> dict:
    """Zero-dependency YAML frontmatter parser for SKILL.md identity fields."""
    m = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not m:
        raise ValueError(f"Missing frontmatter: {path}")
    fm = m.group(1)

    name_m = re.search(r"^name:\s*(.+?)\s*$", fm, re.M)
    if not name_m:
        raise ValueError(f"Missing name in frontmatter: {path}")
    name = name_m.group(1).strip().strip("\"'")

    inv_m = re.search(r"^disable-model-invocation:\s*(true|false)\s*$", fm, re.M)
    invocation = "user" if (inv_m and inv_m.group(1) == "true") else "model"

    desc = ""
    lines = fm.splitlines()
    for idx, line in enumerate(lines):
        if line.startswith("description:"):
            val = line.split(":", 1)[1].strip()
            if val in (">", ">-", "|", "|-"):
                collected = []
                for nxt in lines[idx + 1 :]:
                    if nxt.startswith((" ", "\t")):
                        collected.append(nxt.strip())
                    elif nxt.strip() == "":
                        collected.append("")
                    else:
                        break
                desc = " ".join(x for x in collected if x).strip()
            else:
                if (val.startswith('"') and val.endswith('"')) or (
                    val.startswith("'") and val.endswith("'")
                ):
                    val = val[1:-1].replace('\\"', '"')
                desc = val
            break

    if not desc:
        raise ValueError(f"Missing description in frontmatter: {path}")

    parts = PurePosixPath(path).parts
    if parts[-1] == "SKILL.md" and len(parts) >= 2:
        expected_dir = parts[-2]
        if name != expected_dir:
            raise ValueError(f"Frontmatter name {name!r} != directory {expected_dir!r}: {path}")

    category = parts[1] if len(parts) >= 3 and parts[0] == "skills" else "local"
    return {
        "name": name,
        "category": category,
        "path": path,
        "invocation": invocation,
        "experimental": category == "in-progress",
        "deprecated": category == "deprecated",
        "description": desc,
    }


def git_read(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def inspect_git_repo(repo: Path, ref: str = "HEAD") -> dict:
    commit = git_read(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Invalid commit SHA: {commit!r}")

    entries = git_read(repo, "ls-tree", "-rz", commit).split(b"\0")
    files: dict[str, dict] = {}
    skills: list[dict] = []
    pkg_version = "unknown"

    for entry in entries:
        if not entry:
            continue
        meta, path_b = entry.split(b"\t", 1)
        mode, typ, blob = meta.decode().split()
        path = path_b.decode("utf-8")
        safe_posix_path(path)
        if typ != "blob" or mode not in ("100644", "100755", "120000"):
            raise ValueError(f"Unsupported Git object: {path} ({mode})")
        data = git_read(repo, "cat-file", "blob", blob)
        digest = sha256_bytes(data)
        files[path] = {"mode": mode, "git_blob": blob, "sha256": digest, "size": len(data)}

        if path == "package.json":
            pkg_version = str(json.loads(data.decode("utf-8")).get("version", "unknown"))
        if path.startswith("skills/") and path.endswith("/SKILL.md"):
            info = parse_skill_frontmatter(path, data.decode("utf-8"))
            info["sha256"] = digest
            info["git_blob"] = blob
            info["overlay"] = (
                f"overlays/{info['name']}/HARDENING.md"
                if info["name"] in REQUIRED_OVERLAYS
                else None
            )
            skills.append(info)

    skills.sort(key=lambda x: x["path"])
    if not skills or len({s["name"] for s in skills}) != len(skills):
        raise ValueError("Missing or duplicate skill names in upstream tree")

    return {
        "commit": commit,
        "upstream_version": pkg_version,
        "file_count": len(files),
        "skill_count": len(skills),
        "files": files,
        "skills": skills,
    }


def generate_registries(repo: Path, out_dir: Path, ref: str = "HEAD") -> tuple[dict, dict]:
    snap = inspect_git_repo(repo, ref)
    out_dir.mkdir(parents=True, exist_ok=True)

    catalog = {
        "schema_version": 1,
        "upstream_repo": UPSTREAM_REPO,
        "pinned_commit": snap["commit"],
        "upstream_version": snap["upstream_version"],
        "skill_count": snap["skill_count"],
        "skills": snap["skills"],
    }
    catalog_bytes = (json.dumps(catalog, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    files_map = {k: v["sha256"] for k, v in sorted(snap["files"].items())}
    files_bytes = (json.dumps(files_map, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")

    lock = {
        "schema_version": 1,
        "upstream_repo": UPSTREAM_REPO,
        "upstream_url": f"https://github.com/{UPSTREAM_REPO}",
        "license": "MIT",
        "pinned_commit": snap["commit"],
        "upstream_version": snap["upstream_version"],
        "total_tracked_files": snap["file_count"],
        "skill_count": snap["skill_count"],
        "catalog_sha256": sha256_bytes(catalog_bytes),
        "files_manifest_sha256": sha256_bytes(files_bytes),
    }
    lock_bytes = (json.dumps(lock, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    (out_dir / "skill-catalog.json").write_bytes(catalog_bytes)
    (out_dir / "upstream-files.json").write_bytes(files_bytes)
    (out_dir / "upstream-lock.json").write_bytes(lock_bytes)
    return lock, catalog


def validate_repo(repo_dir: Path) -> dict:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        if not (repo_dir / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    for name in REQUIRED_OVERLAYS:
        p = repo_dir / "overlays" / name / "HARDENING.md"
        if not p.is_file() or not p.read_text(encoding="utf-8").strip():
            errors.append(f"Missing or empty hardening overlay: overlays/{name}/HARDENING.md")

    # Validate local Antigravity skills frontmatter
    for skill_file in sorted((repo_dir / ".agents" / "skills").glob("*/SKILL.md")):
        try:
            parse_skill_frontmatter(
                skill_file.relative_to(repo_dir).as_posix(),
                skill_file.read_text(encoding="utf-8"),
            )
        except Exception as exc:
            errors.append(f"Invalid local skill {skill_file}: {exc}")

    boot_skill = repo_dir / "boot" / "aidev-boot" / "SKILL.md"
    if boot_skill.is_file():
        try:
            parse_skill_frontmatter("boot/aidev-boot/SKILL.md", boot_skill.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid boot skill: {exc}")

    # Validate registries consistency
    lock_p = repo_dir / "registries" / "upstream-lock.json"
    files_p = repo_dir / "registries" / "upstream-files.json"
    cat_p = repo_dir / "registries" / "skill-catalog.json"
    if lock_p.is_file() and files_p.is_file() and cat_p.is_file():
        try:
            lock = json.loads(lock_p.read_text(encoding="utf-8"))
            files_map = json.loads(files_p.read_text(encoding="utf-8"))
            cat = json.loads(cat_p.read_text(encoding="utf-8"))
            if not re.fullmatch(r"[0-9a-f]{40}", str(lock.get("pinned_commit", ""))):
                errors.append("upstream-lock.json pinned_commit is not a valid 40-char SHA")
            if lock.get("pinned_commit") != cat.get("pinned_commit"):
                errors.append("pinned_commit mismatch between upstream-lock.json and skill-catalog.json")
            if lock.get("catalog_sha256") != sha256_file(cat_p):
                errors.append("catalog_sha256 in upstream-lock.json does not match skill-catalog.json bytes")
            if lock.get("files_manifest_sha256") != sha256_file(files_p):
                errors.append("files_manifest_sha256 in upstream-lock.json does not match upstream-files.json bytes")
            if lock.get("total_tracked_files") != len(files_map):
                errors.append("total_tracked_files mismatch between upstream-lock.json and upstream-files.json")
            if lock.get("skill_count") != cat.get("skill_count"):
                errors.append("skill_count mismatch between upstream-lock.json and skill-catalog.json")
            if lock.get("upstream_version") != cat.get("upstream_version"):
                errors.append("upstream_version mismatch between upstream-lock.json and skill-catalog.json")
            skills = cat.get("skills", [])
            if len(skills) != cat.get("skill_count"):
                errors.append("skill_count mismatch in skill-catalog.json")
            lock_skill_paths = sorted(
                p for p in files_map if p.startswith("skills/") and p.endswith("/SKILL.md")
            )
            cat_skill_paths = sorted(s["path"] for s in skills)
            if lock_skill_paths != cat_skill_paths:
                errors.append("skills/**/SKILL.md inventory mismatch between upstream-files.json and skill-catalog.json")
            seen = set()
            for s in skills:
                if s["name"] in seen:
                    errors.append(f"Duplicate skill name in catalog: {s['name']}")
                seen.add(s["name"])
                if s["path"] not in files_map:
                    errors.append(f"Catalog skill missing from upstream-files.json: {s['path']}")
                elif files_map[s["path"]] != s["sha256"]:
                    errors.append(f"SHA mismatch between catalog and upstream-files.json for {s['path']}")
                if s.get("overlay") and not (repo_dir / s["overlay"]).is_file():
                    errors.append(f"Catalog references missing overlay: {s['overlay']}")
        except Exception as exc:
            errors.append(f"Registry parse error: {exc}")

    # Validate plugin.json
    plugin_p = repo_dir / ".agents" / "plugins" / "aidev-next" / "plugin.json"
    if plugin_p.is_file():
        try:
            plugin = json.loads(plugin_p.read_text(encoding="utf-8"))
            for field in ("skills", "rules"):
                for rel_p in plugin.get(field, []):
                    resolved = (plugin_p.parent / rel_p).resolve()
                    if not resolved.exists():
                        errors.append(f"plugin.json {field} path does not exist: {rel_p}")
        except Exception as exc:
            errors.append(f"Invalid plugin.json: {exc}")

    # Secret / Private Drive ID scan across repository text files
    for path in sorted(repo_dir.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path.name == "aidev_tool.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(repo_dir).as_posix()
        for pat in SECRET_CHECK_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential secret or hardcoded private Drive ID in {rel}")

    return {"ok": not errors, "error_count": len(errors), "errors": errors}


def resolve_skill(catalog_path: Path, query: str) -> dict:
    cat = json.loads(catalog_path.read_text(encoding="utf-8"))
    q = query.strip().lower()
    matches = [s for s in cat["skills"] if s["name"].lower() == q]
    if not matches:
        matches = [s for s in cat["skills"] if q in s["name"].lower() or q in s["description"].lower()]
    return {
        "query": query,
        "upstream_repo": cat["upstream_repo"],
        "pinned_commit": cat["pinned_commit"],
        "exact_match": len(matches) == 1 and matches[0]["name"].lower() == q,
        "matches": matches,
    }


def preflight_target(target_dir: Path) -> dict:
    agent_docs = [name for name in ("GEMINI.md", "AGENTS.md", "CLAUDE.md") if (target_dir / name).is_file()]
    glossary_docs = [name for name in ("GLOSSARY.md", "GLOSSARY-MAP.md") if (target_dir / name).is_file()]
    has_adr_dir = (target_dir / "docs" / "adr").is_dir()
    tracker_doc = (target_dir / "docs" / "agents" / "issue-tracker.md").is_file()
    triage_doc = (target_dir / "docs" / "agents" / "triage-labels.md").is_file()
    domain_doc = (target_dir / "docs" / "agents" / "domain.md").is_file()
    resolved_target = target_dir.resolve()
    has_git = any((p / ".git").exists() for p in (resolved_target, *resolved_target.parents))

    test_hints = []
    if (target_dir / "package.json").is_file():
        test_hints.append("package.json")
    if (target_dir / "pyproject.toml").is_file() or (target_dir / "pytest.ini").is_file():
        test_hints.append("python-pytest")
    if (target_dir / "scripts" / "tests").is_dir() or (target_dir / "tests").is_dir():
        test_hints.append("tests-dir")

    if tracker_doc and domain_doc:
        tracker_status = "ready"
    elif tracker_doc:
        tracker_status = "ready_with_degradation"
    else:
        tracker_status = "blocked_by_missing_prerequisite"

    return {
        "target": str(target_dir.resolve()),
        "has_git": has_git,
        "agent_docs": agent_docs,
        "glossary_docs": glossary_docs,
        "has_adr_dir": has_adr_dir,
        "setup_artifacts": {
            "issue_tracker_md": tracker_doc,
            "triage_labels_md": triage_doc,
            "domain_md": domain_doc,
        },
        "tracker_preflight_state": tracker_status,
        "test_hints": test_hints,
        "note": "Do not infer tracker setup from .scratch/ alone; require docs/agents/issue-tracker.md for tracker-dependent skills.",
    }


def diff_upstream(lock_path: Path, repo_path: Path | None = None, ref: str = "HEAD") -> dict:
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    files_path = lock_path.parent / "upstream-files.json"
    if files_path.is_file():
        old_files = json.loads(files_path.read_text(encoding="utf-8"))
    else:
        old_files = {k: v["sha256"] for k, v in lock["files"].items()}

    with tempfile.TemporaryDirectory() as tmp:
        if repo_path is None:
            clone_dir = Path(tmp) / "upstream"
            subprocess.check_call(
                ["git", "clone", "--no-checkout", "--depth", "1", "--branch", "main", UPSTREAM_URL, str(clone_dir)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            snap = inspect_git_repo(clone_dir, "HEAD")
        else:
            snap = inspect_git_repo(repo_path, ref)

    new_files = {k: v["sha256"] for k, v in snap["files"].items()}
    added = sorted(set(new_files) - set(old_files))
    removed = sorted(set(old_files) - set(new_files))
    modified = sorted(k for k in set(old_files) & set(new_files) if old_files[k] != new_files[k])
    touched = set(added + removed + modified)

    affected_overlays = sorted(
        name
        for name in REQUIRED_OVERLAYS
        if any(
            len(PurePosixPath(p).parts) >= 3
            and PurePosixPath(p).parts[0] == "skills"
            and PurePosixPath(p).parts[2] == name
            for p in touched
        )
    )
    touched_skills = sorted(p for p in touched if p.startswith("skills/") and p.endswith("/SKILL.md"))

    if not touched and snap["commit"] == lock["pinned_commit"]:
        status = "NO_SOURCE_CHANGE"
    elif touched_skills or affected_overlays or any(p in {"AGENTS.md", "SCOPE.md", "GLOSSARY.md"} for p in touched):
        status = "SEMANTIC_REVIEW_REQUIRED"
    else:
        status = "METADATA_OR_SUPPORT_CHANGE"

    return {
        "status": status,
        "pinned_commit": lock["pinned_commit"],
        "candidate_commit": snap["commit"],
        "pinned_version": lock["upstream_version"],
        "candidate_version": snap["upstream_version"],
        "changes": {"added": added, "removed": removed, "modified": modified},
        "touched_skills": touched_skills,
        "affected_overlays": affected_overlays,
        "controls_changed": False,
        "production_activated": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AiDev-Next deterministic CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate-repo", help="Validate aidev-next repository integrity")
    v.add_argument("repo_dir", type=Path, default=Path("."), nargs="?")

    r = sub.add_parser("resolve", help="Resolve an upstream skill from skill-catalog.json")
    r.add_argument("catalog", type=Path)
    r.add_argument("query")

    p = sub.add_parser("preflight", help="Run lightweight preflight on a target software repo")
    p.add_argument("target_dir", type=Path, default=Path("."), nargs="?")

    g = sub.add_parser("generate-registries", help="Generate upstream-lock.json and skill-catalog.json")
    g.add_argument("--repo", type=Path, required=True)
    g.add_argument("--out-dir", type=Path, required=True)
    g.add_argument("--ref", default="HEAD")

    d = sub.add_parser("diff-upstream", help="Compare pinned upstream-lock.json against upstream Git repo")
    d.add_argument("lock_file", type=Path)
    d.add_argument("--repo", type=Path)
    d.add_argument("--ref", default="HEAD")

    h = sub.add_parser("hash", help="Print SHA-256 checksum of a file")
    h.add_argument("file", type=Path)

    args = parser.parse_args(argv)
    if args.cmd == "validate-repo":
        res = validate_repo(args.repo_dir)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["ok"] else 1
    if args.cmd == "resolve":
        res = resolve_skill(args.catalog, args.query)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["matches"] else 1
    if args.cmd == "preflight":
        print(json.dumps(preflight_target(args.target_dir), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "generate-registries":
        lock, _ = generate_registries(args.repo, args.out_dir, args.ref)
        print(json.dumps({"commit": lock["pinned_commit"], "files": lock["total_tracked_files"], "skills": lock["skill_count"]}, indent=2))
        return 0
    if args.cmd == "diff-upstream":
        print(json.dumps(diff_upstream(args.lock_file, args.repo, args.ref), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "hash":
        print(sha256_file(args.file))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
